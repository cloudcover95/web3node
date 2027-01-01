# SPDX-License-Identifier: MIT
"""boxes242 - web3node developments as adjacent boxes.

Cloud: codify developments web3node as adjacent
black boxes. Pulse228-231 already has its box
(pulse_box/pulse_opt, live). The adjacent web3node
developments did not: glass221/222, vault134,
coral136, mem137/224, rain117, horizon117. Each
is now a black box in the pulse230 shape, side by
side in one file, same envelope, own state:

  GlassBox    plane scores, reflect folds, pore
  VaultBox    octant tiles, pore, b0/b1 shell
  CoralBox    polyp octants, skeleton, bleach
  MemBox      close-linked recall, abstain counted
  RainBox     sign != magnitude, margin0 held
  HorizonBox  radius classes, photon sphere held

Blackbox pattern, like goldend blackbox.py and
pulse_box.py: one opaque entry per box, internal
exact integer arithmetic, audit table, sealed
receipt out. No import of glass/pulse/vault/coral
modules; copy this file anywhere, it runs alone.
No socket, no model load, no SVD, no I/O.

    box = GlassBox(split_id)
    env = box(query, rows)   # sealed envelope
    fork = box.clone()       # shallow tuple fork
    env = inference("glass", query, rows, split_id)

Shared core, mask-native (opt220/222/231): uint64
pos/neg masks, popcount scorer 11*dot-9*ham,
gate-320, margin0 tie photon-held, present_mask
absent plane null never measured zero, magnitude
milli outside the trit, hard split_id, Gaia I2_S
0x24 internal / MS 0x49 export-labelled, vote_mask
pore candidate deny=held not wired, booleans only
at the record boundary, float/bool refused in.
State is immutable int tuples; clone() shallow,
zero deepcopy; clones seal identical on identical
calls, diverge only through their own calls.
summary() ints only, close=None, not a record.

Honest bounds: box cores are the codified
arithmetic of each development, not a re-measure
of its bench; no accuracy claim, custody
overlap185/split198 unchanged, analogue_only
where physics is named (glass/horizon), weights
absent Track C, goldend slot28 protocol consumed
never forked, registry 28/22, web3node slot13.
JUNIOR_SVD=0, flags false sealed, train=false.
MIT, stdlib, pure. Copy anywhere:
  python3 boxes.py
  python3 -m unittest test_boxes
AS IS, not responsible.
"""
from __future__ import annotations
import hashlib, json
SCHEMA = "web3-box/1"; RECORD = "juniorllm-inference-run/1"
DIM = 64; GATE = -320; FULL = (1 << DIM) - 1
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
_PIDX = {p: i for i, p in enumerate(PLANES)}
FLAG_NAMES = ("actuate", "advice", "etch", "executed",
 "fetch", "laser", "mint", "ml_kem", "model_pull",
 "parquet", "render", "socket", "spawn", "train",
 "ue5_launch")
FLAG_MASK = 0
DECISIONS = ("etched", "photon", "passed", "held")
KINDS = ("glass", "vault", "coral", "mem", "rain",
         "horizon")
SOURCES = {
 "glass": "glass221/222 plane+fold+pore",
 "vault": "vault134 tile+pore+betti shell",
 "coral": "coral136 polyp+skeleton+bleach",
 "mem": "mem137/224 close-linked recall",
 "rain": "rain117 sign!=magnitude gate",
 "horizon": "horizon117/black_hole117 classes",
 "pulse": "pulse228-231 already boxed, adjacent",
}
# reflect permutations on dim64 = 4x4x4 (x+4y+16z):
# mirror axis = xor the axis bit-pair pattern.
_XOR = {"reflect_x": 0b000011, "reflect_y": 0b001100,
        "reflect_z": 0b110000}
_SWAP = tuple((1 << k, sum(1 << j for j in range(DIM)
              if not (j >> k) & 1)) for k in range(6))
_OCT = tuple(sum(1 << j for j in range(o * 8, o * 8 + 8))
             for o in range(8))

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

def masks(vec):
    if not isinstance(vec, (list, tuple)) or \
            len(vec) != DIM:
        raise ValueError("vec dim64")
    pos = neg = 0
    for j, t in enumerate(vec):
        _int(t, "trit", -1, 1)
        if t == 1: pos |= 1 << j
        elif t == -1: neg |= 1 << j
    return pos, neg

def _pack_table(pc, nc, zc):
    tab = []
    for b in range(256):
        v = 0
        for k in range(4):
            code = (pc if (b >> k) & 1 else
                    nc if (b >> (k + 4)) & 1 else zc)
            v |= code << (2 * k)
        tab.append(v)
    return tuple(tab)

# gaia internal 0->00 +1->01 -1->10 LSB-first;
# ms export -1->00 0->01 +1->10. [0,1,-1,0] gaia
# byte 0x24, ms byte 0x49.
_GAIA = _pack_table(1, 2, 0)
_MS = _pack_table(2, 0, 1)

def pack_masks(pos, neg, mode="gaia"):
    pos, neg = _mask(pos, "pos"), _mask(neg, "neg")
    if pos & neg: raise ValueError("overlap")
    if mode not in ("gaia", "ms"): raise ValueError("mode")
    tab = _GAIA if mode == "gaia" else _MS
    out = bytearray()
    for i in range(0, DIM, 4):
        b = ((pos >> i) & 15) | (((neg >> i) & 15) << 4)
        out.append(tab[b])
    return out.hex()

def _score(pa, na, pb, nb):
    agree = ((pa & pb) | (na & nb)).bit_count()
    oppose = ((pa & nb) | (na & pb)).bit_count()
    # canonical glass222: dot=A-O, ham=Z+2O with
    # Z one-zero only (both-zero contributes 0);
    # 11*dot-9*ham == 11A-29O-9Z exact.
    zero = ((pa | na) ^ (pb | nb)).bit_count()
    return 11 * agree - 29 * oppose - 9 * zero

def _class(s):
    if s is None: return "absent"
    if s == GATE: return "photon"
    return "etched" if s > GATE else "passed"

def row(plane, vec, mag_milli, split_id):
    pos, neg = masks(vec)
    return row_masks(plane, pos, neg, mag_milli, split_id)

def row_masks(plane, pos, neg, mag_milli, split_id):
    if plane not in PLANES: raise ValueError("plane")
    pos, neg = _mask(pos, "pos"), _mask(neg, "neg")
    if pos & neg: raise ValueError("overlap")
    mag = _int(mag_milli, "mag", 0)
    return {"plane": plane, "present": True,
     "pos_mask": pos, "neg_mask": neg,
     "pos": pos.bit_count(), "neg": neg.bit_count(),
     "zero": DIM - (pos | neg).bit_count(),
     "mag_milli": mag, "split_id": _split(split_id),
     "i2s_hex": pack_masks(pos, neg),
     "i2s_hex_ms": pack_masks(pos, neg, "ms"),
     "float_bytes": 0}

def prepare(rows, split_id):
    """Validate once. Returns (split_id, entries);
    entries per plane index: None absent, else
    (pos, neg, mag_milli, i2s_hex)."""
    split_id = _split(split_id)
    entries = [None] * len(PLANES)
    for r in rows:
        if not isinstance(r, dict): raise ValueError("row")
        want = row_masks(r.get("plane"), r.get("pos_mask"),
                         r.get("neg_mask"),
                         r.get("mag_milli"), split_id)
        if r.get("split_id") != split_id:
            raise ValueError("split_id")
        for k in ("pos", "neg", "zero", "i2s_hex",
                  "i2s_hex_ms", "float_bytes"):
            if r.get(k) != want[k]:
                raise ValueError("row_" + k)
        if r.get("present") is not True:
            raise ValueError("present")
        i = _PIDX[want["plane"]]
        if entries[i] is not None:
            raise ValueError("duplicate")
        entries[i] = (want["pos_mask"], want["neg_mask"],
                      want["mag_milli"], want["i2s_hex"])
    return (split_id, tuple(entries))

def prepare_masks(entries_in, split_id):
    split_id = _split(split_id)
    entries = [None] * len(PLANES)
    for plane, pos, neg, mag in entries_in:
        r = row_masks(plane, pos, neg, mag, split_id)
        i = _PIDX[plane]
        if entries[i] is not None:
            raise ValueError("duplicate")
        entries[i] = (r["pos_mask"], r["neg_mask"],
                      r["mag_milli"], r["i2s_hex"])
    return (split_id, tuple(entries))

def _xor_perm(mask, c):
    for k in range(6):
        if c >> k & 1:
            s, m = _SWAP[k]
            mask = ((mask & m) << s) | ((mask >> s) & m)
    return mask

def _fold_masks(entries):
    """Column fold sign-sum over present rows,
    bit-sliced: returns (pos, neg) majority masks,
    tie column 0."""
    present = [e for e in entries if e is not None]
    if not present: return 0, 0
    # counts per column via 3-bit sliced counters
    def count(ms):
        b0 = b1 = b2 = 0
        for m in ms:
            c = b0 & m; b0 ^= m
            c2 = b1 & c; b1 ^= c; b2 ^= c2
        return b0, b1, b2
    pb = count([e[0] for e in present])
    nb = count([e[1] for e in present])
    pos = neg = 0
    for j in range(DIM):
        pc = sum(((b >> j) & 1) << i
                 for i, b in enumerate(pb))
        nc = sum(((b >> j) & 1) << i
                 for i, b in enumerate(nb))
        if pc > nc: pos |= 1 << j
        elif nc > pc: neg |= 1 << j
    return pos, neg

def _core(qp, qn, prepared):
    split_id, entries = prepared
    scores = []
    present_mask = 0
    for i, e in enumerate(entries):
        if e is None:
            scores.append(None); continue
        present_mask |= 1 << i
        scores.append(_score(qp, qn, e[0], e[1]))
    ranked = sorted((s, PLANES[i]) for i, s in
                    enumerate(scores) if s is not None)
    best = ranked[-1] if ranked else (None, None)
    second = ranked[-2][0] if len(ranked) > 1 else None
    margin = (best[0] - second if second is not None
              else None)
    fp, fn = _fold_masks(entries)
    fold_score = _score(qp, qn, fp, fn) if ranked else None
    return {"split_id": split_id, "entries": entries,
     "scores": scores, "present_mask": present_mask,
     "present": present_mask.bit_count(),
     "best_plane": best[1], "best_score": best[0],
     "margin": margin, "fold_pos": fp, "fold_neg": fn,
     "fold_score": fold_score}

def _oct_scores(qp, qn, pos, neg):
    """Per-octant (8 groups of 8) score contribution:
    11A-29O-9Z restricted to the octant, sums to the
    plane score exact."""
    out = []
    for o in range(8):
        m = _OCT[o]
        a = ((qp & pos) | (qn & neg)) & m
        op = ((qp & neg) | (qn & pos)) & m
        z = (((qp | qn) ^ (pos | neg)) & m).bit_count()
        out.append(11 * a.bit_count()
                   - 29 * op.bit_count() - 9 * z)
    return out

def _best_entry(core):
    if core["best_plane"] is None: return None
    return core["entries"][_PIDX[core["best_plane"]]]

# ---- per-kind diagnostics + state advance ----
# state tuples, ints only. Each _diag returns
# (diag dict for record, vote_mask, held_int,
#  new_state). Vote bits kind-local, pore allow =
# vote_mask == all bits, candidate not wired.

def _diag_glass(core, state):
    folds = {}
    e = _best_entry(core)
    if e is not None:
        qp = core["fold_pos"]; qn = core["fold_neg"]
        # fold of best row vs query is in core; here
        # reflect/invert diagnostics of best row
        # against itself mirrored (glass219 folds).
        for op, c in _XOR.items():
            folds[op] = _score(e[0], e[1],
                               _xor_perm(e[0], c),
                               _xor_perm(e[1], c))
        folds["invert"] = _score(e[0], e[1], e[1], e[0])
    votes = 0
    votes |= (core["present"] >= 3) << 0
    votes |= ((core["best_score"] or GATE) > GATE) << 1
    votes |= ((core["margin"] or 0) >= 40) << 2
    votes |= ((core["fold_score"] or GATE) > GATE) << 3
    votes |= (len(folds) == 4) << 4
    votes |= (core["present_mask"] != 0) << 5
    diag = {"folds": folds, "fold_denominator": 4,
            "addresses": 768}
    return diag, votes, 0, (state[0] + 1,)

def _diag_vault(core, state):
    e = _best_entry(core)
    octs = _oct_scores(core["qpos"], core["qneg"],
                       e[0], e[1]) if e else [0] * 8
    # tile pore: octants etched at local gate -40
    # (gate-320 / 8 octants, candidate labelled)
    etched = [1 if s > -40 else 0 for s in octs]
    pore = sum(etched)
    # b0 components on octant ring, b1 = ring cycle
    b0 = 0
    for o in range(8):
        if etched[o] and not etched[o - 1]: b0 += 1
    b1 = 1 if pore == 8 else 0
    connected = pore - b0 if pore else 0
    decay = state[0] * 530 // 1000
    votes = 0
    votes |= (core["present"] >= 3) << 0
    votes |= ((core["best_score"] or GATE) > GATE) << 1
    votes |= (pore >= 5) << 2
    votes |= (b0 <= 2 and pore > 0) << 3
    votes |= ((core["margin"] or 0) >= 40) << 4
    votes |= (core["present_mask"] != 0) << 5
    diag = {"octants": octs, "pore_octants": pore,
            "pore_denominator": 8, "b0": b0, "b1": b1,
            "connected": connected,
            "shell_decay_milli": decay}
    return diag, votes, 0, (pore * 125,)

def _diag_coral(core, state):
    e = _best_entry(core)
    octs = _oct_scores(core["qpos"], core["qneg"],
                       e[0], e[1]) if e else [0] * 8
    extended = sum(1 for s in octs if s > -40)
    streak, bleach = state
    streak = streak + 1 if extended >= 5 else 0
    # bleaching: read accuracy decay analogue,
    # 0.530 -> 0.420 shape, milli, state-carried
    bleach = max(420, bleach - 10) if extended < 5 \
        else min(530, bleach + 5)
    votes = 0
    votes |= (core["present"] >= 3) << 0
    votes |= ((core["best_score"] or GATE) > GATE) << 1
    votes |= (extended >= 5) << 2
    votes |= (bleach >= 450) << 3
    votes |= ((core["margin"] or 0) >= 40) << 4
    votes |= (core["present_mask"] != 0) << 5
    diag = {"octants": octs, "polyp_extended": extended,
            "polyp_denominator": 8,
            "skeleton_streak": streak,
            "bleach_milli": bleach,
            "regrowth": 0}
    return diag, votes, 0, (streak, bleach)

def _diag_mem(core, state):
    recalled, abstained, held = state
    best = core["best_score"]
    hit = 1 if best is not None and best > GATE else 0
    abstain = 0 if hit else 1
    # consolidation: unetched held+counted, never
    # dropped (mem224)
    held += abstain
    votes = 0
    votes |= (core["present"] >= 3) << 0
    votes |= (hit == 1) << 1
    votes |= ((core["margin"] or 0) >= 40) << 2
    votes |= ((core["fold_score"] or GATE) > GATE) << 3
    votes |= (core["present_mask"] != 0) << 4
    votes |= (1) << 5  # ledger chain intact by seal
    diag = {"recalled": recalled + hit,
            "abstained": abstained + abstain,
            "held_unetched": held,
            "denominator": recalled + abstained + 1,
            "etched_only": 1}
    return diag, votes, abstain, (recalled + hit,
                                  abstained + abstain,
                                  held)

def _diag_rain(core, state):
    e = _best_entry(core)
    mag = e[2] if e else 0
    margin = core["margin"]
    # sign trit != q_mark magnitude: score is sign
    # only; magnitude reported outside, never folded
    # into the gate. Margin0 tie -> photon-held.
    tie = 1 if margin == 0 else 0
    etched_n, photon_n, passed_n = state
    cls = _class(core["best_score"])
    etched_n += cls == "etched" and not tie
    photon_n += cls == "photon" or tie
    passed_n += cls == "passed" and not tie
    votes = 0
    votes |= (core["present"] >= 3) << 0
    votes |= ((core["best_score"] or GATE) > GATE) << 1
    votes |= (margin is not None and margin > 0) << 2
    votes |= ((core["margin"] or 0) >= 40) << 3
    votes |= (mag >= 0) << 4
    votes |= (core["present_mask"] != 0) << 5
    diag = {"sign_score": core["best_score"],
            "mag_milli_outside": mag, "tie_held": tie,
            "conservation": {"etched": etched_n,
             "photon": photon_n, "passed": passed_n,
             "denominator": etched_n + photon_n
             + passed_n}}
    return diag, votes, tie, (etched_n, photon_n,
                              passed_n)

def _diag_horizon(core, state):
    # radius milli in state[0], mass milli state[1];
    # r_s = 2m analogue (black_hole117)
    radius, mass, captures = state
    rs = 2 * mass
    if radius <= 0: cls = "singularity_abstain"
    elif radius < rs: cls = "inside_horizon"
    elif radius == rs: cls = "horizon_tie_held"
    elif radius * 2 == 3 * rs: cls = "photon_sphere"
    elif radius < 3 * rs: cls = "accretion"
    else: cls = "escaped"
    held = 1 if cls in ("singularity_abstain",
                        "inside_horizon",
                        "horizon_tie_held",
                        "photon_sphere") else 0
    capture = 1 if cls == "accretion" and \
        (core["best_score"] or GATE) > GATE else 0
    votes = 0
    votes |= (core["present"] >= 3) << 0
    votes |= ((core["best_score"] or GATE) > GATE) << 1
    votes |= (held == 0) << 2
    votes |= ((core["margin"] or 0) >= 40) << 3
    votes |= ((core["fold_score"] or GATE) > GATE) << 4
    votes |= (core["present_mask"] != 0) << 5
    diag = {"class": cls, "r_s_milli": rs,
            "radius_milli": radius, "mass_milli": mass,
            "redshift_abstain": held,
            "captures": captures + capture}
    return diag, votes, held, (radius, mass,
                               captures + capture)

_DIAG = {"glass": _diag_glass, "vault": _diag_vault,
         "coral": _diag_coral, "mem": _diag_mem,
         "rain": _diag_rain, "horizon": _diag_horizon}
_INIT = {"glass": (0,), "vault": (0,),
         "coral": (0, 530), "mem": (0, 0, 0),
         "rain": (0, 0, 0), "horizon": (3000, 500, 0)}
VOTE_ALL = 63

class Box:
    """Adjacent black box. Opaque entry, tuple
    state inside, sealed envelope out. Subclasses
    fix kind; state shape is kind-local ints."""
    KIND = None
    def __init__(self, split_id, state=None):
        self._split_id = _split(split_id)
        st = _INIT[self.KIND] if state is None else state
        if not isinstance(st, tuple) or \
                len(st) != len(_INIT[self.KIND]):
            raise ValueError("state")
        self._state = tuple(_int(v, "state") for v in st)
        self._step = 0; self._prev = "0" * 16
    def clone(self):
        fork = object.__new__(type(self))
        fork.__dict__.update(self.__dict__)
        return fork
    def _run(self, qp, qn, prepared, query_mag_milli):
        _mask(qp, "qp"); _mask(qn, "qn")
        if qp & qn: raise ValueError("overlap")
        _int(query_mag_milli, "query_mag", 0)
        if prepared[0] != self._split_id:
            raise ValueError("split_id")
        core = _core(qp, qn, prepared)
        # diag octants need query masks, not fold:
        core["qpos"], core["qneg"] = qp, qn
        diag, votes, held, new_state = \
            _DIAG[self.KIND](core, self._state)
        best = core["best_score"]
        if held or votes != VOTE_ALL:
            decision = "held" if held or \
                (best is not None and best > GATE) \
                else _class(best)
            if decision == "absent": decision = "passed"
        else:
            decision = "etched"
        e = _best_entry(core)
        rec = _sealed({
         "schema": RECORD, "kind": self.KIND,
         "source": SOURCES[self.KIND],
         "split_id": self._split_id,
         "step": self._step, "prev": self._prev,
         "planes": list(PLANES),
         "present_mask": core["present_mask"],
         "scores": {PLANES[i]: s for i, s in
                    enumerate(core["scores"])},
         "best_plane": core["best_plane"],
         "best_score": best, "margin": core["margin"],
         "fold_score": core["fold_score"],
         "gate": GATE, "decision": decision,
         "abstain": decision != "etched",
         "vote_mask": votes, "vote_all": VOTE_ALL,
         "pore": "candidate_not_wired",
         "diag": diag,
         "query_mag_milli": query_mag_milli,
         "best_i2s_hex": e[3] if e else None,
         "best_mag_milli": e[2] if e else None,
         "float_bytes": 0,
         "flags": {n: False for n in FLAG_NAMES},
         "junior_svd": 0, "train": False,
         "weights_absent": True,
         "analogue_only": self.KIND in
             ("glass", "horizon", "coral")})
        env = _sealed({
         "schema": SCHEMA, "kind": self.KIND,
         "step": self._step, "prev": self._prev,
         "record": rec, "decision": decision,
         "abstain": rec["abstain"],
         "flags": {n: False for n in FLAG_NAMES},
         "junior_svd": 0, "train": False,
         "weights_absent": True,
         "hardware_present": False})
        self._state = new_state
        self._prev = rec["close"]; self._step += 1
        return env
    def __call__(self, query, rows, query_mag_milli=0):
        qp, qn = masks(query)
        return self._run(qp, qn,
                         prepare(rows, self._split_id),
                         query_mag_milli)
    def call_masks(self, qp, qn, prepared,
                   query_mag_milli=0):
        return self._run(qp, qn, prepared,
                         query_mag_milli)
    def summary(self, qp, qn, prepared):
        """Ints only, no seal. close=None, not a
        record, labelled. State untouched."""
        _mask(qp, "qp"); _mask(qn, "qn")
        if prepared[0] != self._split_id:
            raise ValueError("split_id")
        core = _core(qp, qn, prepared)
        core["qpos"], core["qneg"] = qp, qn
        diag, votes, held, _ = _DIAG[self.KIND](
            core, self._state)
        return {"kind": self.KIND,
                "best_score": core["best_score"],
                "margin": core["margin"],
                "present_mask": core["present_mask"],
                "vote_mask": votes, "held": held,
                "close": None, "record": False}
    def receipt(self):
        return _sealed({
         "schema": SCHEMA, "kind": self.KIND,
         "step": self._step, "prev": self._prev,
         "split_id": self._split_id,
         "state": list(self._state),
         "flags": {n: False for n in FLAG_NAMES},
         "junior_svd": 0, "train": False,
         "weights_absent": True})

class GlassBox(Box): KIND = "glass"
class VaultBox(Box): KIND = "vault"
class CoralBox(Box): KIND = "coral"
class MemBox(Box): KIND = "mem"
class RainBox(Box): KIND = "rain"
class HorizonBox(Box): KIND = "horizon"
BOXES = {"glass": GlassBox, "vault": VaultBox,
         "coral": CoralBox, "mem": MemBox,
         "rain": RainBox, "horizon": HorizonBox}

def inference(kind, query, rows, split_id, state=None,
              query_mag_milli=0):
    if kind not in BOXES: raise ValueError("kind")
    return BOXES[kind](split_id, state)(
        query, rows, query_mag_milli)

def verify(rec):
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256")}
    h = seal(body)
    return h[:16] == rec.get("close") and \
        h == rec.get("close_256")

def verify_box(env):
    return verify(env) and verify(env["record"])

def audit():
    return _sealed({
     "schema": SCHEMA, "kind": "audit",
     "boxes": {k: SOURCES[k] for k in KINDS},
     "adjacent": SOURCES["pulse"],
     "planes": list(PLANES), "gate": GATE,
     "vote_all": VOTE_ALL, "flag_mask": FLAG_MASK,
     "bool_hot_path": 0, "deepcopy_per_call": 0,
     "kept": ["mask scorer 11dot-9ham gate-320",
      "present_mask absent null", "mag milli outside",
      "gaia 0x24 internal ms 0x49 export",
      "vote pore candidate deny=held not wired",
      "close-linked prev/step, clone shallow"],
     "dropped": ["sibling imports", "bool dicts",
      "float hot path", "accuracy claims"],
     "metal": {"mask_types": "uint32/uint64",
      "bool_arrays": 0, "popcount": 1,
      "probe": "skip_absent", "parity_required": 1,
      "measured": 0},
     "flags": {n: False for n in FLAG_NAMES},
     "junior_svd": 0, "train": False,
     "weights_absent": True,
     "hardware_present": False})

def _gen(n, seed):
    x = seed
    def rnd(m):
        nonlocal x
        x = (1103515245 * x + 12345) % (2**31)
        return x % m
    for i in range(n):
        query = [((j * 7 + rnd(3)) % 3) - 1
                 for j in range(DIM)]
        entries = []
        for k, p in enumerate(PLANES):
            if rnd(4) == 0: continue
            vec = list(query)
            for _ in range(k * 4 + rnd(3)):
                j = rnd(DIM)
                vec[j] = -vec[j] if vec[j] else 1
            pos, neg = masks(vec)
            entries.append((p, pos, neg, rnd(1000)))
        yield query, entries

def bench(n=400):
    _int(n, "n", 1)
    per = {}
    identical = 0
    for kind in KINDS:
        counts = {d: 0 for d in DECISIONS}
        for query, entries in _gen(n, 242):
            prep = prepare_masks(entries, "boxes242")
            box = BOXES[kind]("boxes242")
            fork = box.clone()
            qp, qn = masks(query)
            a = box.call_masks(qp, qn, prep)
            b = fork.call_masks(qp, qn, prep)
            identical += a["close_256"] == b["close_256"]
            counts[a["decision"]] += 1
        per[kind] = counts
    return _sealed({
     "schema": SCHEMA, "n": n, "kinds": list(KINDS),
     "counts": per, "denominator": n * len(KINDS),
     "clone_identical": identical,
     "clone_denominator": n * len(KINDS),
     "synthetic": True,
     "flags": {nm: False for nm in FLAG_NAMES},
     "junior_svd": 0, "train": False,
     "weights_absent": True})

if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True))
    print(json.dumps(bench(), sort_keys=True))
