# SPDX-License-Identifier: MIT
"""horizon249 - event horizons aligned across boxes.

Cloud: align event horizons x web3node black
boxes. HorizonBox (boxes242) carried radius
classes alone; glass/vault/coral/mem/rain and
pulse228-231 each implied a boundary (gate-320,
margin tie, pore) without naming it the same
way. This file is the one alignment layer beside
them: every box record maps to one horizon class,
same names, same held set, same denominator.

  singularity_abstain  no present plane / r <= 0
  inside_horizon       best < gate-320 / r < r_s
  horizon_tie_held     best == gate, margin0 tie,
                       or r == r_s
  photon_sphere        etched, margin < 40 band,
                       or r == 1.5 r_s
  accretion            etched, margin >= 40, pore
                       vote incomplete / r < 3 r_s
  escaped              etched, vote_all / r >= 3 r_s

Physics, labelled analogue_only: an event horizon
belongs to a black hole, r_s = 2m in black_hole117
units, photon sphere 1.5 r_s, ISCO 3 r_s. Pulsar
and nova have surfaces, no horizon (pulse228);
their box records align by gate/margin/vote only,
never by claiming a surface is a horizon. Box
accretion/escaped are vote-state analogues, not
radii. Redshift analogue abstains inside/at the
tie, capped at horizon_mz, never inf.

Alignment never flips a box decision: decision is
carried verbatim, class is derived beside it, a
held decision stays held whatever the class.
Conservation: class counts sum to the denominator,
abstentions stay in it. Split mismatch, gate
mismatch, unknown kind/decision, personal keys,
float/bool in: refused, never repaired.

    env = GlassBox(split)(query, rows)  # boxes242
    row = align_envelope(env)
    out = align_many([env, pulse_env, ...])

MIT, stdlib, pure, no I/O, no sibling import;
copy anywhere, runs alone. JUNIOR_SVD=0, flags
false sealed, train=false, weights absent,
goldend slot28 consumed never forked, registry
28/22, web3node slot13. No accuracy claim;
custody overlap185/split198 unchanged.
  python3 horizon.py
  python3 -m unittest test_horizon
AS IS, not responsible.
"""
from __future__ import annotations
import hashlib, json
SCHEMA = "web3-horizon/1"
GATE = -320; HORIZON_MZ = 2000; MARGIN_CAND = 40
VOTE_ALL = 63
KINDS = ("glass", "vault", "coral", "mem", "rain",
         "horizon", "pulse")
CLASSES = ("singularity_abstain", "inside_horizon",
 "horizon_tie_held", "photon_sphere", "accretion",
 "escaped")
HELD = frozenset(CLASSES[:4])
DECISIONS = ("etched", "photon", "passed", "held")
FLAG_NAMES = ("actuate", "advice", "etch", "executed",
 "fetch", "laser", "mint", "ml_kem", "model_pull",
 "parquet", "render", "socket", "spawn", "train",
 "ue5_launch")
PERSONAL = frozenset(("name", "email", "phone",
 "address", "owner", "driver", "plate", "vin"))
# what the boundary is, per box; analogue rows only
ALIGN = {
 "glass": "gate320 fold boundary, margin band",
 "vault": "gate320 tile pore boundary",
 "coral": "gate320 polyp boundary, bleach decay",
 "mem": "gate320 recall boundary, abstain counted",
 "rain": "gate320 sign boundary, margin0 tie held",
 "horizon": "r_s=2m radius classes, tie/photon held",
 "pulse": "surface, no horizon; gate/margin/vote",
}
VARIABLES = {
 "gate": (GATE, "sealed"),
 "horizon_mz": (HORIZON_MZ, "sealed"),
 "margin_band": (MARGIN_CAND, "candidate"),
 "vote_all": (VOTE_ALL, "candidate"),
 "train": (0, "sealed"),
}

def _int(v, n, lo=None, hi=None):
    if type(v) is not int:
        raise ValueError(n + " integer only")
    if lo is not None and v < lo:
        raise ValueError(n + " below floor")
    if hi is not None and v > hi:
        raise ValueError(n + " above cap")
    return v

def seal(body):
    raw = json.dumps(body, sort_keys=True,
                     separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()

def _sealed(body):
    h = seal(body)
    return dict(body, close=h[:16], close_256=h)

def classify_physical(mass_milli, radius_milli):
    """black_hole117 units r_s=2m. Returns
    (class, r_s_milli, redshift_milli or None).
    Inside/at tie: redshift abstains, never inf."""
    mass = _int(mass_milli, "mass", 1)
    radius = _int(radius_milli, "radius")
    rs = 2 * mass
    if radius <= 0: cls = "singularity_abstain"
    elif radius < rs: cls = "inside_horizon"
    elif radius == rs: cls = "horizon_tie_held"
    elif radius * 2 == 3 * rs: cls = "photon_sphere"
    elif radius < 3 * rs: cls = "accretion"
    else: cls = "escaped"
    if radius <= rs:
        red = None
    else:
        red = min(HORIZON_MZ, rs * 1000 // (radius - rs))
    return cls, rs, red

def classify_box(best_score, margin, vote_mask,
                 present_mask):
    """One class for every box kind. best/margin may
    be None only when no plane is present (absent
    never measured zero). Returns (class,
    redshift_milli or None); distance past the gate
    is the analogue radius offset, capped."""
    present = _int(present_mask, "present_mask", 0, 63)
    vote = _int(vote_mask, "vote_mask", 0, VOTE_ALL)
    if present == 0:
        if best_score is not None:
            raise ValueError("absent best_score")
        return "singularity_abstain", None
    best = _int(best_score, "best_score")
    if margin is not None:
        _int(margin, "margin", 0)
    if best < GATE:
        return "inside_horizon", None
    if best == GATE or margin == 0:
        return "horizon_tie_held", None
    dist = best - GATE
    red = min(HORIZON_MZ, 1000 * 320 // dist) \
        if dist else None
    if margin is None or margin < MARGIN_CAND:
        return "photon_sphere", red
    if vote != VOTE_ALL:
        return "accretion", red
    return "escaped", red

def _record(env):
    if not isinstance(env, dict):
        raise ValueError("envelope")
    rec = env.get("record", env)
    if not isinstance(rec, dict):
        raise ValueError("record")
    if PERSONAL & set(rec):
        raise ValueError("personal key")
    return rec

def align_record(rec):
    """Align one box/pulse record. Decision carried
    verbatim, never flipped; held decision or held
    class => abstain. Pulse records name no kind
    field for the box: kind pulse is read from
    source/schema shape, else refused."""
    rec = _record(rec)
    kind = rec.get("kind")
    if kind not in KINDS:
        # pulse_opt record: decision+vote+present,
        # no box kind; label pulse, never guess more.
        # A named unknown kind is refused, not pulse.
        if kind is None and \
                rec.get("decision") in DECISIONS and \
                "vote_mask" in rec and \
                "best_score" in rec:
            kind = "pulse"
        else:
            raise ValueError("kind")
    decision = rec.get("decision")
    if decision not in DECISIONS:
        raise ValueError("decision")
    if rec.get("gate", GATE) != GATE:
        raise ValueError("gate")
    split_id = rec.get("split_id")
    if not isinstance(split_id, str) or not split_id:
        raise ValueError("split_id")
    cls, red = classify_box(rec.get("best_score"),
                            rec.get("margin"),
                            rec.get("vote_mask", 0),
                            rec.get("present_mask", 0))
    held = 1 if cls in HELD or decision == "held" \
        else 0
    return _sealed({
     "schema": SCHEMA, "kind": kind,
     "align": ALIGN[kind], "split_id": split_id,
     "class": cls, "class_code": CLASSES.index(cls),
     "held": held, "abstain": held == 1,
     "decision": decision,
     "decision_flipped": False,
     "best_score": rec.get("best_score"),
     "margin": rec.get("margin"),
     "vote_mask": rec.get("vote_mask", 0),
     "present_mask": rec.get("present_mask", 0),
     "gate": GATE, "horizon_mz": HORIZON_MZ,
     "redshift_milli": red,
     "redshift_abstain": red is None,
     "event_horizon": kind == "horizon",
     "surface": kind == "pulse",
     "analogue_only": True,
     "flags": {n: False for n in FLAG_NAMES},
     "junior_svd": 0, "train": False,
     "weights_absent": True})

def align_envelope(env):
    return align_record(_record(env))

def align_many(envs):
    """Conservation across kinds: class counts and
    per-kind counts sum to one denominator,
    abstentions in it. One split_id only."""
    rows = [align_envelope(e) for e in envs]
    if not rows:
        raise ValueError("empty")
    if len({r["split_id"] for r in rows}) != 1:
        raise ValueError("split_id")
    counts = {c: 0 for c in CLASSES}
    per = {k: 0 for k in KINDS}
    abstain = 0
    for r in rows:
        counts[r["class"]] += 1
        per[r["kind"]] += 1
        abstain += r["held"]
    return _sealed({
     "schema": SCHEMA, "kind": "align_many",
     "split_id": rows[0]["split_id"],
     "counts": counts, "per_kind": per,
     "denominator": len(rows),
     "abstained": abstain,
     "escaped": counts["escaped"],
     "rows_close": [r["close"] for r in rows],
     "gate": GATE, "analogue_only": True,
     "flags": {n: False for n in FLAG_NAMES},
     "junior_svd": 0, "train": False,
     "weights_absent": True})

def audit():
    return _sealed({
     "schema": SCHEMA, "kind": "audit",
     "kinds": list(KINDS), "classes": list(CLASSES),
     "held": sorted(HELD), "align": ALIGN,
     "variables": {k: {"value": v, "state": s}
                   for k, (v, s) in VARIABLES.items()},
     "kept": ["gate-320 tie photon-held",
      "margin0 tie held", "absent null never zero",
      "decision verbatim never flipped",
      "abstentions in denominator",
      "redshift abstain never inf, capped mz"],
     "dropped": ["surface claimed as horizon",
      "per-box boundary names", "accuracy claims"],
     "flags": {n: False for n in FLAG_NAMES},
     "junior_svd": 0, "train": False,
     "weights_absent": True,
     "hardware_present": False})

def _gen(n, seed):
    x = seed
    def rnd(m):
        nonlocal x
        x = (1103515245 * x + 12345) % (2**31)
        return (x >> 16) % m  # high bits; low lock
    for kind in KINDS:
        for _ in range(n):
            present = rnd(64)
            if present == 0:
                best, margin = None, None
            else:
                best = GATE - 200 + rnd(900)
                margin = rnd(120)
            yield {"kind": kind, "split_id": "horizon249",
             "decision": "etched" if best is not None
                 and best > GATE and margin >= 40
                 else "held",
             "best_score": best, "margin": margin,
             "vote_mask": rnd(64),
             "present_mask": present, "gate": GATE}

def bench(n=400):
    _int(n, "n", 1)
    out = align_many(list(_gen(n, 249)))
    return _sealed({
     "schema": SCHEMA, "n": n,
     "denominator": out["denominator"],
     "counts": out["counts"],
     "per_kind": out["per_kind"],
     "abstained": out["abstained"],
     "escaped": out["escaped"],
     "synthetic": True,
     "flags": {nm: False for nm in FLAG_NAMES},
     "junior_svd": 0, "train": False,
     "weights_absent": True})

def verify(rec):
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256")}
    h = seal(body)
    return h[:16] == rec.get("close") and \
        h == rec.get("close_256")

if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True))
    print(json.dumps(bench(), sort_keys=True))
