# SPDX-License-Identifier: MIT
"""pulse231 - mask-native optimization of pulse230 box.

Cloud: bool is not optimal on Metal; optimize as the
previous iteratives (opt220 glass, opt222 web3 glass).
Right: a bool array is a byte/object per element, no
packing, divergent branches; a uint32/uint64 mask is
one register, AND/OR/popcount do the whole vector.
Same in Python: bool dicts + deepcopy per call were
the pulse230 hot path. Here booleans exist only at
the record boundary, expanded from integer masks so
the sealed record is byte-identical to pulse230.

Hot path, all integer:
  vote_mask   6 bits, pore_allow = vote_mask == 63
  state_mask  in_beam/glitch/ignite/held/recurrent/
              burst/abstain/pore bits
  flag_mask   0, FLAG_NAMES expanded only in records
  present_mask, pos/neg masks (already mask-native)
  decision    int code, name only at boundary
  state       immutable int tuples, clone = shallow
              fork, zero deepcopy
  rows        prepare() validates once; infer_masks /
              infer_batch reuse; summary_masks() skips
              dicts, pack and seal (close=None, not a
              record, labelled)
  fold        bit-sliced counters over pos/neg masks,
              no 64 x planes loop
  pack        nibble table, 16 lookups, Gaia I2_S
              0x24 internal / MS 0x49 export-labelled
  variables   resolved once, cached snapshot + close

Metal rung, candidate not wired: uint64 pos/neg +
uint32 vote/state/present masks + popcount scorer,
probe skip_absent, native only after bit-exact parity
vs this Python oracle; watts/Metal unmeasured here.
Physics analogue_only, no sky data, no accuracy
claim, custody overlap185/split198 unchanged.
web3node slot13; goldend slot28 consumed, never
forked; registry 28/22; gate-320 tie photon-held;
JUNIOR_SVD=0; flags false sealed; train=false;
weights absent; Track C. MIT, stdlib, pure, no I/O,
no import of pulse/pulse_infer/pulse_box. Copy it
anywhere:  python3 pulse_opt.py
           python3 -m unittest test_pulse_opt
AS IS, not responsible.
"""
from __future__ import annotations
import hashlib, json
SCHEMA = "web3-pulse-infer/1"; OPT = "web3-pulse-opt/1"
DIM = 64; GATE = -320; FULL = (1 << DIM) - 1
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
FLAG_NAMES = ("actuate", "advice", "etch", "executed",
 "fetch", "laser", "mint", "ml_kem", "model_pull",
 "parquet", "render", "socket", "spawn", "train",
 "ue5_launch")
FLAG_MASK = 0
VOTE_NAMES = ("present", "best_etched", "margin",
              "phase", "accretion", "horizon_pass")
VOTE_ALL = (1 << len(VOTE_NAMES)) - 1
STATE_NAMES = ("in_beam", "glitch", "ignite",
               "horizon_held", "recurrent", "burst",
               "abstain", "pore_allow")
DECISIONS = ("etched", "photon", "passed", "held")
REGISTRY = {
 "gate320": (-320, (-320, -320), "sealed"),
 "horizon_mz": (2000, (2000, 2000), "sealed"),
 "scorer": ("legacy_11dot_9ham", ("legacy_11dot_9ham",),
            "sealed"),
 "margin_thr": (40, (0, 2560), "candidate"),
 "present_min": (3, (1, 6), "candidate"),
 "duty_floor_milli": (1, (0, 1000), "candidate"),
 "glitch_abstain": (1, (1,), "sealed"),
 "nova_critical_milli": (1000, (1, 100000), "candidate"),
 "fill_min_milli": (500, (0, 1000), "candidate"),
 "pore": ("candidate_not_wired",
          ("candidate_not_wired",), "candidate"),
 "train": (0, (0,), "sealed"),
 "model_pull": (0, (0,), "sealed"),
}
# record-boundary snapshot keeps pulse230 bool shape
_SNAP_BOOL = {"glitch_abstain": True, "train": False,
              "model_pull": False}

class VariableViolation(RuntimeError): pass

def _int(v, n, lo=None, hi=None):
    if type(v) is not int:
        raise ValueError(n + " integer only")
    if lo is not None and v < lo:
        raise ValueError(n + " below floor")
    if hi is not None and v > hi:
        raise ValueError(n + " above cap")
    return v

def _mask(v, n):
    return _int(v, n, 0, FULL)

def _split(s):
    if not isinstance(s, str) or not s:
        raise ValueError("split_id")
    return s

def seal(body):
    raw = json.dumps(body, sort_keys=True,
                     separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()

def _sealed(body):
    h = seal(body)
    return dict(body, close=h[:16], close_256=h)

_VAR_CACHE = {}
def resolve_vars(overrides=None):
    """Cached: returns (snapshot, close16, dials tuple).
    dials = (margin_thr, present_min, duty_floor,
    fill_min) ints for the hot path."""
    key = tuple(sorted((overrides or {}).items()))
    hit = _VAR_CACHE.get(key)
    if hit is not None:
        return hit
    snap = {k: REGISTRY[k][0] for k in sorted(REGISTRY)}
    for k, val in key:
        if k not in REGISTRY:
            raise VariableViolation("unknown " + str(k))
        default, allowed, label = REGISTRY[k]
        # bool overrides accepted at boundary, stored int
        if type(val) is bool:
            val = int(val)
        if label == "sealed" and val != default:
            raise VariableViolation(k + " sealed")
        if (isinstance(allowed, tuple) and len(allowed) == 2
                and all(type(x) is int for x in allowed)):
            if type(val) is not int or not (
                    allowed[0] <= val <= allowed[1]):
                raise VariableViolation(k + " range")
        elif val not in allowed:
            raise VariableViolation(k + " allowed")
        snap[k] = val
    snap.update(_SNAP_BOOL)
    dials = (snap["margin_thr"], snap["present_min"],
             snap["duty_floor_milli"],
             snap["fill_min_milli"])
    out = (snap, seal(snap)[:16], dials)
    _VAR_CACHE[key] = out
    return out

def masks(vec):
    if not isinstance(vec, (list, tuple)) or len(vec) != DIM:
        raise ValueError("dim64")
    pos = neg = 0; bit = 1
    for x in vec:
        if type(x) is not int or x not in (-1, 0, 1):
            raise ValueError("trit")
        if x == 1: pos |= bit
        elif x == -1: neg |= bit
        bit <<= 1
    return pos, neg

def _pack_table(pos_code, neg_code, zero_code):
    tab = []
    for key in range(256):
        p, n = key & 15, key >> 4
        if p & n:
            tab.append(0); continue
        b = 0
        for j in range(4):
            c = (pos_code if p >> j & 1 else
                 neg_code if n >> j & 1 else zero_code)
            b |= c << (2 * j)
        tab.append(b)
    return tuple(tab)
_GAIA = _pack_table(1, 2, 0)   # [0,1,-1,0] -> 0x24
_MS = _pack_table(2, 0, 1)     # export only -> 0x49

def pack_masks(pos, neg, mode="gaia"):
    _mask(pos, "pos"); _mask(neg, "neg")
    if pos & neg: raise ValueError("overlap")
    tab = _GAIA if mode == "gaia" else \
        _MS if mode == "ms" else None
    if tab is None: raise ValueError("mode")
    return bytes(tab[((pos >> (4 * i)) & 15) |
                     (((neg >> (4 * i)) & 15) << 4)]
                 for i in range(16)).hex()

def _score(pa, na, pb, nb):
    a = ((pa & pb) | (na & nb)).bit_count()
    o = ((pa & nb) | (na & pb)).bit_count()
    z = ((pa | na) ^ (pb | nb)).bit_count()
    return a - o, z + 2 * o, 11 * a - 29 * o - 9 * z

def _class(s):
    return ("etched" if s > GATE else
            "photon" if s == GATE else "passed")

def row(plane, vec, mag_milli, split_id):
    if plane not in PLANES: raise ValueError("plane")
    _int(mag_milli, "mag_milli", 0)
    pos, neg = masks(vec)
    return {"plane": plane, "pos_mask": pos,
            "neg_mask": neg, "mag_milli": mag_milli,
            "split_id": _split(split_id)}

def prepare(rows, split_id):
    """Validate once. Returns (split_id, present_mask,
    entries) entries = tuple of (plane_idx, pos, neg,
    mag) in plane order, present rows only."""
    _split(split_id)
    seen = [None] * 6
    for r in rows:
        p = r["plane"]
        if p not in PLANES: raise ValueError("plane")
        i = PLANES.index(p)
        if seen[i] is not None:
            raise ValueError("duplicate plane")
        if r["split_id"] != split_id:
            raise ValueError("split mismatch")
        pos = _mask(r["pos_mask"], "pos")
        neg = _mask(r["neg_mask"], "neg")
        if pos & neg: raise ValueError("overlap")
        seen[i] = (i, pos, neg, _int(r["mag_milli"],
                                     "mag_milli", 0))
    entries = tuple(e for e in seen if e is not None)
    present = 0
    for e in entries: present |= 1 << e[0]
    return (split_id, present, entries)

def _prepared(split_id, entries):
    present = 0
    for e in entries: present |= 1 << e[0]
    return (split_id, present, tuple(entries))

def _count_bits(m6):
    """Bit-sliced count of up to 6 masks -> (ones, twos,
    fours) mask planes. Integer ops only."""
    a, b, c, d, e, f = (m6 + (0,) * 6)[:6]
    s1 = a ^ b ^ c; c1 = (a & b) | (c & (a ^ b))
    s2 = d ^ e ^ f; c2 = (d & e) | (f & (d ^ e))
    ones = s1 ^ s2; carry = s1 & s2
    twos = c1 ^ c2 ^ carry
    fours = (c1 & c2) | (carry & (c1 ^ c2))
    return ones, twos, fours

def _gt_bits(p, n):
    """Mask of columns where count p > count n, from
    bit-sliced planes. Borrow chain, integer only."""
    borrow = 0; diff = 0
    for i in range(3):
        pb, nb = p[i], n[i]
        diff |= pb ^ nb ^ borrow
        borrow = ((~pb & nb) | (borrow & ~(pb ^ nb))) & FULL
    return (~borrow & diff) & FULL

def fold_masks(entries):
    """Column fold sign-sum: pos_count vs neg_count per
    column, tie 0. Bit-sliced, no per-column loop."""
    if not entries: return 0, 0
    pos = _count_bits(tuple(e[1] for e in entries))
    neg = _count_bits(tuple(e[2] for e in entries))
    return _gt_bits(pos, neg), _gt_bits(neg, pos)

# raw state tuples, ints only:
# pulse  (period_us, pdot_e18, duty, phase, glitch,
#         energy_in_milli)
# nova   (accreted, critical, eruptions_in)
# horizon (mass, radius)
def pulse_raw(period_us, pdot_e18, duty_milli=50,
              phase_milli=0, glitch_milli=0,
              energy_milli=1000):
    return (_int(period_us, "period_us", 1),
            _int(pdot_e18, "pdot_e18", 0),
            _int(duty_milli, "duty_milli", 0, 1000),
            _int(phase_milli, "phase_milli", 0, 999),
            _int(glitch_milli, "glitch_milli", 0),
            _int(energy_milli, "energy_milli", 0))

def nova_raw(accreted_milli, critical_milli=1000,
             eruptions=0):
    return (_int(accreted_milli, "accreted_milli", 0),
            _int(critical_milli, "critical_milli", 1),
            _int(eruptions, "eruptions", 0))

def horizon_raw(mass_milli, radius_milli):
    return (_int(mass_milli, "mass_milli", 1),
            _int(radius_milli, "radius_milli", 0))

def _pulse_dict(t):
    period, pdot, duty, phase, glitch, energy = t
    decay = min(energy, pdot // 10)
    return {
        "kind": "pulsar", "period_us": period,
        "pdot_e18": pdot,
        "class": ("millisecond" if period < 10000 else
                  "normal" if period < 10000000
                  else "slow"),
        "duty_milli": duty, "phase_milli": phase,
        "in_beam": phase < duty,
        "age_milli_years": (period * 10**12
                            // (2 * pdot * 3156)
                            if pdot else None),
        "age_underflow": pdot == 0,
        "energy_milli": energy - decay,
        "decay_milli": decay, "glitch": glitch > 0,
        "action": ("abstain_resync" if glitch > 0
                   else "phase_scan"),
        "event_horizon": False, "surface": True,
        "analogue_only": True}

def _nova_dict(t):
    acc, crit, eruptions = t
    ignite = acc >= crit
    return {
        "kind": "nova", "accreted_milli": acc,
        "critical_milli": crit,
        "fill_milli": acc * 1000 // crit,
        "state": "ignition_eject" if ignite
        else "accreting",
        "core_intact": True, "recurrent": eruptions > 0,
        "eruptions": eruptions + (1 if ignite else 0),
        "event_horizon": False, "surface": True,
        "analogue_only": True}

def _horizon_dict(t):
    mass, radius = t; rs = 2 * mass
    if radius == 0: cls = "singularity_abstain"
    elif radius < rs: cls = "inside_horizon"
    elif radius == rs: cls = "horizon_tie_held"
    elif 2 * radius < 3 * rs: cls = "photon_sphere"
    elif radius < 3 * rs: cls = "accretion"
    else: cls = "escaped"
    held = cls in ("singularity_abstain", "inside_horizon",
                   "horizon_tie_held", "photon_sphere")
    return {
        "kind": "horizon", "mass_milli": mass,
        "radius_milli": radius, "rs_milli": rs,
        "photon_milli": 3 * rs // 2, "isco_milli": 3 * rs,
        "class": cls, "action": "held" if held else "pass",
        "event_horizon": True, "surface": False,
        "analogue_only": True}

def pulsar_state(*a, **k): return _pulse_dict(pulse_raw(*a, **k))
def nova_state(*a, **k): return _nova_dict(nova_raw(*a, **k))
def horizon_state(*a, **k):
    return _horizon_dict(horizon_raw(*a, **k))

def _pulse_from_dict(d):
    return pulse_raw(d["period_us"], d["pdot_e18"],
                     d["duty_milli"], d["phase_milli"],
                     1 if d["glitch"] else 0,
                     d["energy_milli"] + d["decay_milli"])

def _nova_from_dict(d):
    ignite = 1 if d["state"] == "ignition_eject" else 0
    return nova_raw(d["accreted_milli"],
                    d["critical_milli"],
                    d["eruptions"] - ignite)

def _horizon_from_dict(d):
    return horizon_raw(d["mass_milli"], d["radius_milli"])

def _core(qp, qn, prepared, pulse, nova, horizon, dials):
    """Integer core. Returns tuple of ints/None only:
    (decision_code, vote_mask, state_mask, best_idx,
    best_score, margin, fold_score, per_plane_scores)
    per_plane_scores = tuple of (idx, score, dot, ham,
    mag) present rows only."""
    margin_thr, present_min, duty_floor, fill_min = dials
    entries = prepared[2]
    scores = []
    best_idx = -1; best = None; second = None
    for i, pos, neg, mag in entries:
        dot, ham, s = _score(qp, qn, pos, neg)
        scores.append((i, s, dot, ham, mag))
        # pulse230 tie-break: sorted (score, plane)
        # descending, tied best = alphabetical-last plane
        if best is None or s > best:
            second = best; best = s; best_idx = i
        elif s == best:
            second = s
            if PLANES[i] > PLANES[best_idx]:
                best_idx = i
        elif second is None or s > second:
            second = s
    margin = best - second if second is not None else None
    if entries:
        fp, fn = fold_masks(entries)
        fold = _score(qp, qn, fp, fn)[2]
    else:
        fold = None
    period, pdot, duty, phase, glitch, energy = pulse
    acc, crit, eruptions = nova
    mass, radius = horizon; rs = 2 * mass
    horizon_held = radius < 3 * rs // 2 or radius == 0
    # radius<1.5rs covers inside/tie/photon; 0 < rs too
    in_beam = phase < duty
    ignite = acc >= crit
    vote = 0
    if len(entries) >= present_min: vote |= 1
    if best is not None and best > GATE: vote |= 2
    if margin is not None and margin >= margin_thr:
        vote |= 4
    if in_beam and duty >= duty_floor and not glitch:
        vote |= 8
    if acc * 1000 // crit >= fill_min: vote |= 16
    if not horizon_held: vote |= 32
    pore = vote == VOTE_ALL
    if glitch: code = 3
    elif best is not None and best == GATE: code = 1
    elif pore: code = 0
    elif best is not None and best > GATE: code = 3
    else: code = 2
    burst = ignite and code == 0
    state = ((1 if in_beam else 0) | (2 if glitch else 0)
             | (4 if ignite else 0)
             | (8 if horizon_held else 0)
             | (16 if eruptions > 0 else 0)
             | (32 if burst else 0)
             | (64 if code in (1, 3) else 0)
             | (128 if pore else 0))
    return (code, vote, state, best_idx, best, margin,
            fold, tuple(scores))

def summary_masks(qp, qn, prepared, pulse, nova, horizon,
                  overrides=None):
    """Screening path: ints only, no dicts/pack/seal.
    close=None, summary_only=1, not a record."""
    _mask(qp, "pos"); _mask(qn, "neg")
    if qp & qn: raise ValueError("overlap")
    snap, close16, dials = resolve_vars(overrides)
    code, vote, state, best_idx, best, margin, fold, _ = \
        _core(qp, qn, prepared, pulse, nova, horizon,
              dials)
    return {"schema": OPT, "summary_only": 1,
            "close": None, "decision_code": code,
            "vote_mask": vote, "state_mask": state,
            "flag_mask": FLAG_MASK,
            "present_mask": prepared[1],
            "best_plane_idx": best_idx,
            "best_score": best, "margin": margin,
            "fold_score": fold, "junior_svd": 0,
            "train": 0, "weights_absent": 1,
            "analogue_only": 1}

def infer_masks(qp, qn, prepared, pulse, nova, horizon,
                query_mag_milli=0, overrides=None):
    """Full record, byte-identical to pulse230 infer()
    for *_state-built inputs. Bools expanded here, at
    the boundary, from vote/state/flag masks."""
    _mask(qp, "pos"); _mask(qn, "neg")
    if qp & qn: raise ValueError("overlap")
    _int(query_mag_milli, "query_mag_milli", 0)
    split_id, present_mask, entries = prepared
    snap, vars_close, dials = resolve_vars(overrides)
    code, vote, state, best_idx, best, margin, fold, \
        scores = _core(qp, qn, prepared, pulse, nova,
                       horizon, dials)
    per_plane = {p: None for p in PLANES}
    for i, s, dot, ham, mag in scores:
        per_plane[PLANES[i]] = {
            "score": s, "dot": dot, "ham": ham,
            "class": _class(s), "mag_milli": mag}
    reason = ("glitch_abstain_resync" if state & 2 else
              "gate320_tie" if code == 1 else
              "pore_candidate_and" if code == 0 else
              "pore_candidate_deny" if code == 3 else
              "below_gate")
    burst = bool(state & 32)
    body = {
        "schema": "juniorllm-inference-run/1",
        "source": SCHEMA, "split_id": split_id,
        "plane": PLANES[best_idx] if best_idx >= 0
        else None,
        "present_mask": present_mask,
        "present": [PLANES[e[0]] for e in entries],
        "absent": [p for i, p in enumerate(PLANES)
                   if not present_mask >> i & 1],
        "per_plane": per_plane,
        "best_score": best, "margin": margin,
        "fold_score": fold,
        "fold_class": _class(fold) if fold is not None
        else None,
        "query_pos_mask": qp, "query_neg_mask": qn,
        "query_mag_milli": query_mag_milli,
        "gaia_hex": pack_masks(qp, qn),
        "ms_export_only": True,
        "pulse": _pulse_dict(pulse),
        "nova": _nova_dict(nova),
        "horizon": _horizon_dict(horizon),
        "nova_burst": burst,
        "nova_reset_milli": 0 if burst else nova[0],
        "votes": {n: bool(vote >> i & 1)
                  for i, n in enumerate(VOTE_NAMES)},
        "pore_allow": bool(state & 128),
        "pore": "candidate_not_wired",
        "decision": DECISIONS[code], "reason": reason,
        "abstain": bool(state & 64),
        "variables": dict(snap),
        "variables_close": vars_close,
        "flags": {n: bool(FLAG_MASK >> i & 1)
                  for i, n in enumerate(FLAG_NAMES)},
        "junior_svd": 0, "train": False,
        "weights_absent": True, "analogue_only": True,
        "hardware_present": False,
    }
    # present list in pulse230 is sorted(seen)
    body["present"] = sorted(body["present"])
    return _sealed(body)

def infer(query, rows, split_id, pulse, nova, horizon,
          query_mag_milli=0, overrides=None):
    qp, qn = masks(query)
    return infer_masks(qp, qn, prepare(rows, split_id),
                       _pulse_from_dict(pulse),
                       _nova_from_dict(nova),
                       _horizon_from_dict(horizon),
                       query_mag_milli, overrides)

def infer_batch(items, pulse, nova, horizon,
                overrides=None):
    """items: iterable of (qp, qn, prepared). Summary
    ints per item, prepared rows reused across calls."""
    snap, close16, dials = resolve_vars(overrides)
    out = []
    for qp, qn, prepared in items:
        code, vote, state, best_idx, best, margin, \
            fold, _ = _core(qp, qn, prepared, pulse,
                            nova, horizon, dials)
        out.append((code, vote, state, best_idx, best,
                    margin, fold))
    return out

def verify(rec):
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256")}
    h = seal(body)
    return h[:16] == rec.get("close") and \
        h == rec.get("close_256")

class PulseOptBox:
    """Blackbox clone, tuple state. clone() is a shallow
    fork of immutable ints: no deepcopy, clones diverge
    only through their own calls."""
    def __init__(self, split_id, pulse, nova, horizon,
                 overrides=None):
        self._init(_split(split_id),
                   _pulse_from_dict(pulse),
                   _nova_from_dict(nova),
                   _horizon_from_dict(horizon), overrides)
    def _init(self, split_id, pulse, nova, horizon,
              overrides):
        resolve_vars(overrides)
        self._split_id = split_id; self._pulse = pulse
        self._nova = nova; self._horizon = horizon
        self._overrides = overrides
        self._step = 0; self._prev = "0" * 16
        return self
    @classmethod
    def from_raw(cls, split_id, pulse, nova, horizon,
                 overrides=None):
        return cls.__new__(cls)._init(
            _split(split_id), pulse, nova, horizon,
            overrides)
    def clone(self):
        fork = PulseOptBox.__new__(PulseOptBox)
        fork.__dict__.update(self.__dict__)
        return fork
    def _advance(self, rec):
        period, pdot, duty, phase, glitch, energy = \
            self._pulse
        decay = min(energy, pdot // 10)
        self._pulse = (period, pdot, duty,
                       (phase + max(duty, 1)) % 1000, 0,
                       energy - decay)
        acc, crit, eruptions = self._nova
        self._nova = (rec["nova_reset_milli"], crit,
                      eruptions + (1 if acc >= crit
                                   else 0))
        self._prev = rec["close"]; self._step += 1
    def __call__(self, query, rows, query_mag_milli=0):
        qp, qn = masks(query)
        return self.call_masks(qp, qn,
                               prepare(rows,
                                       self._split_id),
                               query_mag_milli)
    def call_masks(self, qp, qn, prepared,
                   query_mag_milli=0):
        rec = infer_masks(qp, qn, prepared, self._pulse,
                          self._nova, self._horizon,
                          query_mag_milli, self._overrides)
        env = _sealed({
            "schema": "web3-pulse-box/1",
            "step": self._step, "prev": self._prev,
            "record": rec, "decision": rec["decision"],
            "abstain": rec["abstain"],
            "flags": {n: False for n in FLAG_NAMES},
            "junior_svd": 0, "train": False,
            "weights_absent": True,
            "analogue_only": True,
            "hardware_present": False})
        self._advance(rec)
        return env
    def summary(self, qp, qn, prepared):
        return summary_masks(qp, qn, prepared,
                             self._pulse, self._nova,
                             self._horizon,
                             self._overrides)
    def receipt(self):
        return _sealed({
            "schema": "web3-pulse-box/1",
            "step": self._step, "prev": self._prev,
            "split_id": self._split_id,
            "flags": {n: False for n in FLAG_NAMES},
            "junior_svd": 0, "train": False,
            "weights_absent": True,
            "analogue_only": True})

def inference(query, rows, split_id, pulse, nova, horizon,
              query_mag_milli=0, overrides=None):
    box = PulseOptBox(split_id, pulse, nova, horizon,
                      overrides)
    return box(query, rows, query_mag_milli)

def verify_box(env):
    body = {k: v for k, v in env.items()
            if k not in ("close", "close_256")}
    h = seal(body)
    return (h[:16] == env.get("close")
            and h == env.get("close_256")
            and verify(env["record"]))

def audit():
    return _sealed({
        "schema": OPT, "kind": "audit",
        "vote_bits": {n: 1 << i for i, n in
                      enumerate(VOTE_NAMES)},
        "state_bits": {n: 1 << i for i, n in
                       enumerate(STATE_NAMES)},
        "flag_mask": FLAG_MASK,
        "flag_names": list(FLAG_NAMES),
        "decision_codes": {n: i for i, n in
                           enumerate(DECISIONS)},
        "bool_hot_path": 0, "deepcopy_per_call": 0,
        "metal": {"mask_types": "uint32/uint64",
                  "bool_arrays": 0, "popcount": 1,
                  "probe": "skip_absent",
                  "parity_required": 1,
                  "measured": 0},
        "stack": [
            {"surface": "glass221/222", "status":
             "already_mask_native"},
            {"surface": "pulse228/229/230", "status":
             "bool_dicts_to_masks231"},
            {"surface": "desktop216 telemetry",
             "status": "int_rows"},
            {"surface": "quant226 ledger", "status":
             "int_milli"}],
        "planes": list(PLANES), "gate": GATE,
        "flags": {n: False for n in FLAG_NAMES},
        "junior_svd": 0, "train": False,
        "weights_absent": True, "analogue_only": True})

def _gen(n, seed, split_id):
    """Same RNG sequence as pulse229/230 benches."""
    x = seed
    def rnd(m):
        nonlocal x
        x = (1103515245 * x + 12345) % (2**31)
        return x % m
    for trial in range(n):
        step = 7 if seed == 229 else 5
        query = [((j * step + rnd(3)) % 3) - 1
                 for j in range(DIM)]
        entries = []
        for i, p in enumerate(PLANES):
            if rnd(4) == 0: continue
            vec = list(query)
            for _ in range(i * 4 + rnd(3)):
                vec[rnd(DIM)] = ((vec[rnd(DIM)] + 1) % 3) - 1
            pos, neg = masks(vec)
            entries.append((i, pos, neg, rnd(1000)))
        if seed == 229:
            pulse = pulse_raw(1000 + rnd(2000000),
                              rnd(2000), 50 + rnd(200),
                              rnd(200),
                              1 if rnd(100) < 5 else 0)
        else:
            pulse = pulse_raw(5000, rnd(2000),
                              50 + rnd(200), rnd(200), 0)
        nova = nova_raw(rnd(1600), 1000, rnd(3))
        horizon = horizon_raw(500, 1200 + rnd(2800))
        yield query, _prepared(split_id, entries), \
            pulse, nova, horizon

def bench(n=400):
    _int(n, "n", 1)
    counts = {"etched": 0, "photon": 0, "passed": 0,
              "held": 0, "burst": 0, "glitch": 0,
              "ignition": 0}
    for query, prepared, pulse, nova, horizon in \
            _gen(n, 229, "bench229"):
        qp, qn = masks(query)
        rec = infer_masks(qp, qn, prepared, pulse, nova,
                          horizon)
        counts[rec["decision"]] += 1
        counts["burst"] += rec["nova_burst"]
        counts["glitch"] += pulse[4] > 0
        counts["ignition"] += nova[0] >= nova[1]
    return _sealed({
        "schema": SCHEMA, "n": n, "counts": counts,
        "denominator": n, "synthetic": True,
        "flags": {nm: False for nm in FLAG_NAMES},
        "junior_svd": 0, "train": False,
        "weights_absent": True, "analogue_only": True})

def box_bench(n=400):
    _int(n, "n", 1)
    core = bench(n)
    counts = {"etched": 0, "photon": 0, "passed": 0,
              "held": 0}
    identical = 0
    for query, prepared, pulse, nova, horizon in \
            _gen(n, 230, "box230"):
        qp, qn = masks(query)
        box = PulseOptBox.from_raw("box230", pulse, nova,
                                   horizon)
        fork = box.clone()
        a = box.call_masks(qp, qn, prepared)
        b = fork.call_masks(qp, qn, prepared)
        identical += a["close_256"] == b["close_256"]
        counts[a["decision"]] += 1
    return _sealed({
        "schema": "web3-pulse-box/1", "n": n,
        "counts": counts, "denominator": n,
        "clone_identical": identical,
        "core_close": core["close"],
        "core_counts": core["counts"],
        "synthetic": True,
        "flags": {nm: False for nm in FLAG_NAMES},
        "junior_svd": 0, "train": False,
        "weights_absent": True, "analogue_only": True})

if __name__ == "__main__":
    print(json.dumps(box_bench(), sort_keys=True))
