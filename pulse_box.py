# SPDX-License-Identifier: MIT
"""pulse230 - blackbox clone of pulse229 inference.

Cloud correction: pulse inference should clone like the
blackbox implementations, not sit as a two-file scripted
surface. Blackbox pattern (goldend blackbox.py): one
opaque entry, internalized exact arithmetic, audit table
of kept/dropped surfaces, receipt out, no socket client,
no model load, no SVD.

This file is that clone: single file, stdlib only, zero
deps/CDN/Docker/socket/account, pure, no I/O, no import
of pulse.py / pulse_infer.py. Copy it anywhere and it
runs:  python3 pulse_box.py
       python3 -m unittest test_pulse_box

Surface, opaque by design:
  box = PulseBlackbox(split_id, pulse, nova, horizon)
  env = box(query, rows)        # sealed envelope+record
  fork = box.clone()            # deep state fork
  env = inference(query, rows, split_id, pulse, nova,
                  horizon)      # one-shot, goldend shape
State (phase, energy, accretion, eruptions, step, prev
close) lives inside the box; clones diverge only through
their own calls. Core pass is pulse229 cloned exact:
same record, same bench close, parity tested. Physics
labelled analogue_only: pulsar/nova surfaces, no event
horizon; horizon is black-hole boundary r_s=2m. No sky
data, no accuracy claim, custody overlap185/split198
unchanged. web3node slot13; goldend slot28 consumed,
never forked; registry 28/22. Gaia I2_S 0x24 internal,
MS 0x49 export-labelled. gate-320 tie photon-held,
JUNIOR_SVD=0, flags false sealed, train=false, weights
absent, Track C deterministic. Apache culled. AS IS.
"""
from __future__ import annotations
import copy, hashlib, json
SCHEMA = "web3-pulse-infer/1"; DIM = 64; GATE = -320
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
FLAGS = {k: False for k in ("actuate", "advice", "etch",
 "executed", "fetch", "laser", "mint", "ml_kem",
 "model_pull", "parquet", "render", "socket", "spawn",
 "train", "ue5_launch")}
FULL = (1 << DIM) - 1
# name -> (default, allowed-or-(lo,hi), label)
REGISTRY = {
 "gate320": (-320, (-320, -320), "sealed"),
 "horizon_mz": (2000, (2000, 2000), "sealed"),
 "scorer": ("legacy_11dot_9ham", ("legacy_11dot_9ham",),
            "sealed"),
 "margin_thr": (40, (0, 2560), "candidate"),
 "present_min": (3, (1, 6), "candidate"),
 "duty_floor_milli": (1, (0, 1000), "candidate"),
 "glitch_abstain": (True, (True,), "sealed"),
 "nova_critical_milli": (1000, (1, 100000), "candidate"),
 "fill_min_milli": (500, (0, 1000), "candidate"),
 "pore": ("candidate_not_wired",
          ("candidate_not_wired",), "candidate"),
 "train": (False, (False,), "sealed"),
 "model_pull": (False, (False,), "sealed"),
}
ALIGN = (
 ("pulsar_beacon", "phase_clock_scan", "wired229"),
 ("pulsar_spindown", "energy_decay_ageing", "wired229"),
 ("pulsar_glitch", "phase_jump_abstain", "wired229"),
 ("pulsar_recycled_ms", "accretion_fast_lane", "wired229"),
 ("nova_accretion", "evidence_pileup_gate", "wired229"),
 ("nova_ignition", "etch_burst_reset_recur", "wired229"),
 ("event_horizon", "gate320_boundary_held",
  "black_hole117"),
 ("photon_sphere", "margin_band_photon_held",
  "black_hole117"),
 ("redshift_divergence", "abstain_never_inf",
  "black_hole117"),
 ("isco_accretion", "accretion_splash_viscosity",
  "black_hole117"),
)

class VariableViolation(RuntimeError): pass

def resolve_vars(overrides=None):
    snap = {k: REGISTRY[k][0] for k in sorted(REGISTRY)}
    for k, val in (overrides or {}).items():
        if k not in REGISTRY:
            raise VariableViolation("unknown " + str(k))
        default, allowed, label = REGISTRY[k]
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
    return snap

def _int(v, n, lo=None, hi=None):
    if type(v) is not int:
        raise ValueError(n + " integer only")
    if lo is not None and v < lo:
        raise ValueError(n + " below floor")
    if hi is not None and v > hi:
        raise ValueError(n + " above cap")
    return v

def _mask(v, n):
    _int(v, n, 0, FULL)
    return v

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
    if not isinstance(vec, (list, tuple)) or len(vec) != DIM:
        raise ValueError("dim64")
    pos = neg = 0
    for j, x in enumerate(vec):
        if type(x) is not int or x not in (-1, 0, 1):
            raise ValueError("trit")
        if x == 1: pos |= 1 << j
        elif x == -1: neg |= 1 << j
    return pos, neg

def pack_masks(pos, neg, mode="gaia"):
    """Gaia I2_S internal 0x24; MS export-only 0x49."""
    pos, neg = _mask(pos, "pos"), _mask(neg, "neg")
    if pos & neg: raise ValueError("overlap")
    code = {0: 0, 1: 1, -1: 2} if mode == "gaia" else \
        {0: 1, 1: 2, -1: 0} if mode == "ms" else None
    if code is None: raise ValueError("mode")
    out = bytearray(16)
    for j in range(DIM):
        t = 1 if pos >> j & 1 else -1 if neg >> j & 1 else 0
        out[j // 4] |= code[t] << (2 * (j % 4))
    return bytes(out).hex()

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

def pulsar_state(period_us, pdot_e18, duty_milli=50,
                 phase_milli=0, glitch_milli=0,
                 energy_milli=1000):
    """Phase scan: in_beam while phase inside the duty
    window. Spin-down decays the energy budget by pdot
    (integer milli, floored at 0, never negative).
    Glitch abstains for resync. Surface, no horizon."""
    _int(period_us, "period_us", 1)
    _int(pdot_e18, "pdot_e18", 0)
    _int(duty_milli, "duty_milli", 0, 1000)
    _int(phase_milli, "phase_milli", 0, 999)
    _int(glitch_milli, "glitch_milli", 0)
    _int(energy_milli, "energy_milli", 0)
    cls = ("millisecond" if period_us < 10000 else
           "normal" if period_us < 10000000 else "slow")
    age = (period_us * 10**12 // (2 * pdot_e18 * 3156)
           if pdot_e18 else None)
    decay = min(energy_milli, pdot_e18 // 10)
    return {
        "kind": "pulsar", "period_us": period_us,
        "pdot_e18": pdot_e18, "class": cls,
        "duty_milli": duty_milli,
        "phase_milli": phase_milli,
        "in_beam": phase_milli < duty_milli,
        "age_milli_years": age,
        "age_underflow": pdot_e18 == 0,
        "energy_milli": energy_milli - decay,
        "decay_milli": decay,
        "glitch": glitch_milli > 0,
        "action": ("abstain_resync" if glitch_milli > 0
                   else "phase_scan"),
        "event_horizon": False, "surface": True,
        "analogue_only": True}

def nova_state(accreted_milli, critical_milli=1000,
               eruptions=0):
    """Evidence pile-up; ignition at/above critical
    ejects the envelope, core intact, recurs."""
    _int(accreted_milli, "accreted_milli", 0)
    _int(critical_milli, "critical_milli", 1)
    _int(eruptions, "eruptions", 0)
    ignite = accreted_milli >= critical_milli
    return {
        "kind": "nova",
        "accreted_milli": accreted_milli,
        "critical_milli": critical_milli,
        "fill_milli": accreted_milli * 1000
        // critical_milli,
        "state": "ignition_eject" if ignite else "accreting",
        "core_intact": True, "recurrent": eruptions > 0,
        "eruptions": eruptions + (1 if ignite else 0),
        "event_horizon": False, "surface": True,
        "analogue_only": True}

def horizon_state(mass_milli, radius_milli):
    """black_hole117 units r_s=2m; inside/tie/photon
    held, classes conserve, never inf."""
    _int(mass_milli, "mass_milli", 1)
    _int(radius_milli, "radius_milli", 0)
    rs = 2 * mass_milli
    if radius_milli == 0: cls = "singularity_abstain"
    elif radius_milli < rs: cls = "inside_horizon"
    elif radius_milli == rs: cls = "horizon_tie_held"
    elif 2 * radius_milli < 3 * rs: cls = "photon_sphere"
    elif radius_milli < 3 * rs: cls = "accretion"
    else: cls = "escaped"
    held = cls in ("singularity_abstain", "inside_horizon",
                   "horizon_tie_held", "photon_sphere")
    return {
        "kind": "horizon", "mass_milli": mass_milli,
        "radius_milli": radius_milli, "rs_milli": rs,
        "photon_milli": 3 * rs // 2, "isco_milli": 3 * rs,
        "class": cls, "action": "held" if held else "pass",
        "event_horizon": True, "surface": False,
        "analogue_only": True}

def infer(query, rows, split_id, pulse, nova, horizon,
          query_mag_milli=0, overrides=None):
    """One full pass. rows: row() dicts, at most one per
    plane, split must match. pulse/nova/horizon are
    *_state dicts. Decision etched only when the pore
    candidate ANDs; photon tie stays photon; deny=held
    counts as abstention in the denominator."""
    _split(split_id)
    _int(query_mag_milli, "query_mag_milli", 0)
    snap = resolve_vars(overrides)
    qp, qn = masks(query)
    seen = {}
    for r in rows:
        if r["plane"] not in PLANES:
            raise ValueError("plane")
        if r["plane"] in seen:
            raise ValueError("duplicate plane")
        if r["split_id"] != split_id:
            raise ValueError("split mismatch")
        _mask(r["pos_mask"], "pos")
        _mask(r["neg_mask"], "neg")
        if r["pos_mask"] & r["neg_mask"]:
            raise ValueError("overlap")
        seen[r["plane"]] = r
    present_mask = sum(1 << i for i, p in enumerate(PLANES)
                       if p in seen)
    per_plane, scored = {}, []
    for p in PLANES:
        if p not in seen:
            per_plane[p] = None
            continue
        r = seen[p]
        dot, ham, s = _score(qp, qn, r["pos_mask"],
                             r["neg_mask"])
        per_plane[p] = {"score": s, "dot": dot, "ham": ham,
                        "class": _class(s),
                        "mag_milli": r["mag_milli"]}
        scored.append((s, p))
    scored.sort(reverse=True)
    best_score, best_plane = scored[0] if scored else \
        (None, None)
    margin = (best_score - scored[1][0]
              if len(scored) > 1 else None)
    # column fold: sign-sum over present rows, tie 0
    fold_pos = fold_neg = 0
    for j in range(DIM):
        c = sum((1 if seen[p]["pos_mask"] >> j & 1 else
                 -1 if seen[p]["neg_mask"] >> j & 1 else 0)
                for p in seen)
        if c > 0: fold_pos |= 1 << j
        elif c < 0: fold_neg |= 1 << j
    fold_score = _score(qp, qn, fold_pos, fold_neg)[2] \
        if seen else None
    ignite = nova["state"] == "ignition_eject"
    votes = {
        "present": len(seen) >= snap["present_min"],
        "best_etched": best_score is not None
        and best_score > GATE,
        "margin": margin is not None
        and margin >= snap["margin_thr"],
        "phase": pulse["in_beam"]
        and pulse["duty_milli"] >= snap["duty_floor_milli"]
        and not pulse["glitch"],
        "accretion": nova["fill_milli"]
        >= snap["fill_min_milli"],
        "horizon_pass": horizon["action"] == "pass",
    }
    pore_allow = all(votes.values())
    if pulse["glitch"]:
        decision, reason = "held", "glitch_abstain_resync"
    elif best_score is not None and best_score == GATE:
        decision, reason = "photon", "gate320_tie"
    elif pore_allow:
        decision, reason = "etched", "pore_candidate_and"
    elif best_score is not None and best_score > GATE:
        decision, reason = "held", "pore_candidate_deny"
    else:
        decision, reason = "passed", "below_gate"
    burst = bool(ignite and decision == "etched")
    body = {
        "schema": "juniorllm-inference-run/1",
        "source": SCHEMA, "split_id": split_id,
        "plane": best_plane,
        "present_mask": present_mask,
        "present": sorted(seen),
        "absent": [p for p in PLANES if p not in seen],
        "per_plane": per_plane,
        "best_score": best_score, "margin": margin,
        "fold_score": fold_score,
        "fold_class": _class(fold_score)
        if fold_score is not None else None,
        "query_pos_mask": qp, "query_neg_mask": qn,
        "query_mag_milli": query_mag_milli,
        "gaia_hex": pack_masks(qp, qn),
        "ms_export_only": True,
        "pulse": pulse, "nova": nova, "horizon": horizon,
        "nova_burst": burst,
        "nova_reset_milli": 0 if burst
        else nova["accreted_milli"],
        "votes": votes, "pore_allow": pore_allow,
        "pore": "candidate_not_wired",
        "decision": decision, "reason": reason,
        "abstain": decision in ("held", "photon"),
        "variables": snap,
        "variables_close": seal(snap)[:16],
        "flags": dict(FLAGS), "junior_svd": 0,
        "train": False, "weights_absent": True,
        "analogue_only": True, "hardware_present": False,
    }
    return _sealed(body)

def verify(rec):
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256")}
    h = seal(body)
    return h[:16] == rec.get("close") and \
        h == rec.get("close_256")

def align():
    return [{"physics": a, "web3node": b, "status": c,
             "analogue_only": True} for a, b, c in ALIGN]

def audit():
    return _sealed({
        "schema": SCHEMA, "kind": "audit",
        "align": align(), "registry": {
            k: {"default": v[0], "label": v[2]}
            for k, v in sorted(REGISTRY.items())},
        "planes": list(PLANES), "gate": GATE,
        "flags": dict(FLAGS), "junior_svd": 0,
        "train": False, "weights_absent": True,
        "analogue_only": True})

def bench(n=400):
    """Deterministic synthetic bench; counts conserve
    against n, abstentions in denominator, no accuracy
    claim, no sky data."""
    _int(n, "n", 1)
    x = 229
    def rnd(m):
        nonlocal x
        x = (1103515245 * x + 12345) % (2**31)
        return x % m
    counts = {"etched": 0, "photon": 0, "passed": 0,
              "held": 0, "burst": 0, "glitch": 0,
              "ignition": 0}
    for _ in range(n):
        query = [((j * 7 + rnd(3)) % 3) - 1
                 for j in range(DIM)]
        rows = []
        for i, p in enumerate(PLANES):
            if rnd(4) == 0: continue
            flips = i * 4 + rnd(3)
            vec = list(query)
            for _ in range(flips):
                vec[rnd(DIM)] = ((vec[rnd(DIM)] + 1) % 3) - 1
            rows.append(row(p, vec, rnd(1000), "bench229"))
        pulse = pulsar_state(1000 + rnd(2000000), rnd(2000),
                             50 + rnd(200), rnd(200),
                             1 if rnd(100) < 5 else 0)
        nova = nova_state(rnd(1600), 1000, rnd(3))
        horizon = horizon_state(500, 1200 + rnd(2800))
        rec = infer(query, rows, "bench229", pulse, nova,
                    horizon)
        counts[rec["decision"]] += 1
        counts["burst"] += rec["nova_burst"]
        counts["glitch"] += pulse["glitch"]
        counts["ignition"] += \
            nova["state"] == "ignition_eject"
    return _sealed({
        "schema": SCHEMA, "n": n, "counts": counts,
        "denominator": n, "synthetic": True,
        "flags": dict(FLAGS), "junior_svd": 0,
        "train": False, "weights_absent": True,
        "analogue_only": True})


BOX_SCHEMA = "web3-pulse-box/1"
BOX_AUDIT = [
 {"surface": "pulse229 infer core", "status": "cloned_exact_parity"},
 {"surface": "pulse228 variables", "status": "cloned_exact"},
 {"surface": "goldend blackbox inference()", "status": "pattern_one_entry_receipt"},
 {"surface": "GraphBlackbox state", "status": "pattern_cloneable_state"},
 {"surface": "cross-file pulse import", "status": "dropped_single_file"},
 {"surface": "socket client", "status": "dropped_no_socket"},
 {"surface": "model load/generate", "status": "dropped_model_pull_false"},
 {"surface": "SVD/eigen", "status": "dropped_junior_svd_0"},
]

class PulseBlackbox:
    """Opaque cloneable box. State in, sealed envelope out.
    Transition per call, labelled candidate: phase advances
    one duty width, energy carries spin-down decay, nova
    accretion carries reset value (burst ejects to 0, else
    unchanged), eruptions carry forward, prev=record close."""
    def __init__(self, split_id, pulse, nova, horizon,
                 overrides=None):
        _split(split_id); resolve_vars(overrides)
        self._split_id = split_id
        self._pulse = copy.deepcopy(pulse)
        self._nova = copy.deepcopy(nova)
        self._horizon = copy.deepcopy(horizon)
        self._overrides = copy.deepcopy(overrides)
        self._step = 0; self._prev = "0" * 16
    def clone(self):
        fork = PulseBlackbox.__new__(PulseBlackbox)
        fork._split_id = self._split_id
        fork._pulse = copy.deepcopy(self._pulse)
        fork._nova = copy.deepcopy(self._nova)
        fork._horizon = copy.deepcopy(self._horizon)
        fork._overrides = copy.deepcopy(self._overrides)
        fork._step = self._step; fork._prev = self._prev
        return fork
    def __call__(self, query, rows, query_mag_milli=0):
        rec = infer(query, rows, self._split_id,
                    copy.deepcopy(self._pulse),
                    copy.deepcopy(self._nova),
                    copy.deepcopy(self._horizon),
                    query_mag_milli, self._overrides)
        env = _sealed({
            "schema": BOX_SCHEMA, "step": self._step,
            "prev": self._prev, "record": rec,
            "decision": rec["decision"],
            "abstain": rec["abstain"],
            "flags": dict(FLAGS), "junior_svd": 0,
            "train": False, "weights_absent": True,
            "analogue_only": True,
            "hardware_present": False})
        # advance internal state from the sealed record
        p, n = rec["pulse"], rec["nova"]
        self._pulse = pulsar_state(
            p["period_us"], p["pdot_e18"], p["duty_milli"],
            (p["phase_milli"] + max(p["duty_milli"], 1)) % 1000,
            0, p["energy_milli"])
        self._nova = nova_state(rec["nova_reset_milli"],
                                n["critical_milli"],
                                n["eruptions"])
        self._prev = rec["close"]; self._step += 1
        return env
    def receipt(self):
        return _sealed({"schema": BOX_SCHEMA,
                        "step": self._step,
                        "prev": self._prev,
                        "split_id": self._split_id,
                        "flags": dict(FLAGS),
                        "junior_svd": 0, "train": False,
                        "weights_absent": True,
                        "analogue_only": True})

def inference(query, rows, split_id, pulse, nova, horizon,
              query_mag_milli=0, overrides=None):
    """One-shot blackbox entry, goldend shape."""
    box = PulseBlackbox(split_id, pulse, nova, horizon,
                        overrides)
    return box(query, rows, query_mag_milli)

def verify_box(env):
    body = {k: v for k, v in env.items()
            if k not in ("close", "close_256")}
    h = seal(body)
    return (h[:16] == env.get("close")
            and h == env.get("close_256")
            and verify(env["record"]))

def box_audit():
    return _sealed({"schema": BOX_SCHEMA, "kind": "audit",
                    "audit": BOX_AUDIT,
                    "core_schema": SCHEMA,
                    "planes": list(PLANES), "gate": GATE,
                    "flags": dict(FLAGS),
                    "junior_svd": 0, "train": False,
                    "weights_absent": True,
                    "analogue_only": True})

def box_bench(n=400):
    """Clone parity bench: fork every step, both calls must
    seal identical; counts conserve against n."""
    _int(n, "n", 1)
    core = bench(n)
    x = 230
    def rnd(m):
        nonlocal x
        x = (1103515245 * x + 12345) % (2**31)
        return x % m
    counts = {"etched": 0, "photon": 0, "passed": 0,
              "held": 0}
    identical = 0
    for _ in range(n):
        query = [((j * 5 + rnd(3)) % 3) - 1
                 for j in range(DIM)]
        rows = []
        for i, p in enumerate(PLANES):
            if rnd(4) == 0: continue
            vec = list(query)
            for _ in range(i * 4 + rnd(3)):
                vec[rnd(DIM)] = ((vec[rnd(DIM)] + 1) % 3) - 1
            rows.append(row(p, vec, rnd(1000), "box230"))
        box = PulseBlackbox(
            "box230",
            pulsar_state(5000, rnd(2000), 50 + rnd(200),
                         rnd(200), 0),
            nova_state(rnd(1600), 1000, rnd(3)),
            horizon_state(500, 1200 + rnd(2800)))
        fork = box.clone()
        a = box(query, rows); b = fork(query, rows)
        identical += a["close_256"] == b["close_256"]
        counts[a["decision"]] += 1
    return _sealed({
        "schema": BOX_SCHEMA, "n": n, "counts": counts,
        "denominator": n, "clone_identical": identical,
        "core_close": core["close"],
        "core_counts": core["counts"],
        "synthetic": True, "flags": dict(FLAGS),
        "junior_svd": 0, "train": False,
        "weights_absent": True, "analogue_only": True})

if __name__ == "__main__":
    print(json.dumps(box_bench(), sort_keys=True))
