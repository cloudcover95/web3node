# SPDX-License-Identifier: MIT
"""glass221 - web3node inference across the 5D glass.

Query dim64 trit vector (rain/meteor sign; magnitude milli
outside, sign != magnitude) scored mask-native against the
align218 6-plane array expanded as glass219/opt220: planes
os/vault/notes/media/cad/stock x Descartes 4x4x4 x bitplane
pos/neg = 768 addresses, absent plane never a measured zero.

Enhancement over identity-only scorer: per-plane score with
octant + shell + bitplane decomposition (contributions sum
to the plane score exactly), reflect/invert fold diagnostics,
column-fold consensus, plane-graph Betti b0/b1 skeleton,
coral polyp extended/retracted per octant, admin bleaching
(drop best plane, decay measured), and a Flagstaff-shaped
6-vote pore CANDIDATE (deny = held, not wired). Decision
etched only when best plane etches, margin clears, and pore
allows; gate-320 tie photon-held, below gate passed.
Record fixes plane217 loss: plane, vector id, packed Gaia
I2_S row, pos/neg masks ride in juniorllm-inference-run/1.

Integer only, float refused, JUNIOR_SVD=0, flags false
sealed, train=false, weights absent, Track C deterministic
labelled, analogue_only (no laser/etch/glass hardware),
goldend protocol consumed never forked, candidate never
default. Pure, no I/O. MIT, AS IS, not responsible.
"""
from __future__ import annotations
import hashlib, json
SCHEMA = "web3-glass-infer/1"; DIM = 64; SIDE = 4; GATE = -320
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
FLAGS = {k: False for k in ("mint", "socket", "fetch",
 "model_pull", "ue5_launch", "ml_kem", "train", "parquet",
 "render", "spawn", "advice", "executed", "actuate",
 "etch", "laser")}
FULL = (1 << DIM) - 1
_COORDS = tuple((j % SIDE, (j // SIDE) % SIDE, j // 16)
                for j in range(DIM))
def _mask_of(pred):
    m = 0
    for j in range(DIM):
        if pred(_COORDS[j]): m |= 1 << j
    return m
_OCTANTS = tuple(_mask_of(lambda c, o=o:
    sum(1 << i for i, x in enumerate(c) if x >= 2) == o)
    for o in range(8))
_SHELLS = {}
for _j in range(DIM):
    _r2 = sum((2 * c - 3) ** 2 for c in _COORDS[_j])
    _SHELLS[_r2] = _SHELLS.get(_r2, 0) | (1 << _j)
_SPREAD = tuple(sum(((v >> k) & 1) << (2 * k)
                for k in range(8)) for v in range(256))
# name -> (default, allowed-or-(lo,hi), label)
REGISTRY = {
 "gate320": (-320, (-320, -320), "sealed"),
 "horizon_mz": (2000, (2000, 2000), "sealed"),
 "scorer": ("legacy_11dot_9ham", ("legacy_11dot_9ham",), "sealed"),
 "margin_thr": (40, (0, 2560), "candidate"),
 "fold_consensus": ("column_fold_etched",
  ("column_fold_etched",), "candidate"),
 "pore": ("candidate_not_wired", ("candidate_not_wired",), "candidate"),
 "train": (False, (False,), "sealed"),
 "model_pull": (False, (False,), "sealed"),
}
class VariableViolation(RuntimeError): pass
def resolve_vars(overrides=None):
    snap = {k: v[0] for k, v in REGISTRY.items()}
    for k, val in (overrides or {}).items():
        if k not in REGISTRY:
            raise VariableViolation("unknown " + str(k))
        default, allowed, label = REGISTRY[k]
        if label == "sealed" and val != default:
            raise VariableViolation(k + " sealed")
        if (isinstance(allowed, tuple) and len(allowed) == 2
                and all(type(x) is int for x in allowed)):
            if type(val) is not int or not allowed[0] <= val <= allowed[1]:
                raise VariableViolation(k + " range")
        elif val not in allowed:
            raise VariableViolation(k + " allowed")
        snap[k] = val
    return snap
def _int(v, n):
    if type(v) is not int: raise ValueError(n)
    return v
def _mask(v, n):
    v = _int(v, n)
    if v < 0 or v > FULL: raise ValueError(n)
    return v
def _split(s):
    if not isinstance(s, str) or not s: raise ValueError("split_id")
    return s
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
def vec_of(pos, neg):
    pos, neg = _mask(pos, "pos"), _mask(neg, "neg")
    if pos & neg: raise ValueError("overlap")
    return [1 if pos >> j & 1 else -1 if neg >> j & 1 else 0
            for j in range(DIM)]
def pack_masks(pos, neg, mode="gaia"):
    """Gaia I2_S internal 0x24; MS export-only 0x49."""
    pos, neg = _mask(pos, "pos"), _mask(neg, "neg")
    if pos & neg: raise ValueError("overlap")
    if mode == "gaia": lo, hi = pos, neg
    elif mode == "ms": lo, hi = FULL ^ (pos | neg), pos
    else: raise ValueError("mode")
    out = bytearray()
    for c in range(8):
        w = _SPREAD[lo >> (8 * c) & 255] | _SPREAD[hi >> (8 * c) & 255] << 1
        out += w.to_bytes(2, "little")
    return out.hex()
def unpack_masks(hexs, mode="gaia"):
    if mode not in ("gaia", "ms"): raise ValueError("mode")
    try: raw = bytes.fromhex(hexs)
    except (TypeError, ValueError): raise ValueError("hex")
    if len(raw) != DIM // 4: raise ValueError("dim64")
    lo = hi = 0
    for c in range(8):
        w = int.from_bytes(raw[2 * c:2 * c + 2], "little")
        for k in range(8):
            lo |= ((w >> (2 * k)) & 1) << (8 * c + k)
            hi |= ((w >> (2 * k + 1)) & 1) << (8 * c + k)
    if lo & hi: raise ValueError("code3")
    if mode == "gaia": return lo, hi
    return hi, FULL ^ (lo | hi)
def _score(pa, na, pb, nb):
    dot = ((pa & pb).bit_count() + (na & nb).bit_count()
           - (pa & nb).bit_count() - (na & pb).bit_count())
    ham = (((pa | na) ^ (pb | nb)).bit_count()
           + 2 * ((pa & nb) | (na & pb)).bit_count())
    return dot, ham, 11 * dot - 9 * ham
def _class(s):
    return "etched" if s > GATE else "photon" if s == GATE else "passed"
def score_masks(pa, na, pb, nb):
    pa, na, pb, nb = (_mask(pa, "pa"), _mask(na, "na"),
                      _mask(pb, "pb"), _mask(nb, "nb"))
    if pa & na or pb & nb: raise ValueError("overlap")
    dot, ham, s = _score(pa, na, pb, nb)
    return {"score": s, "dot": dot, "ham": ham, "gate": GATE,
            "class": _class(s)}
_XOR = {"reflect_x": 3, "reflect_y": 12, "reflect_z": 48}
_SWAP = {}
for _k in range(6):
    _m = 0
    for _j in range(DIM):
        if not _j >> _k & 1: _m |= 1 << _j
    _SWAP[_k] = (1 << _k, _m)
def _xor_perm(mask, c):
    for k in range(6):
        if c >> k & 1:
            s, m = _SWAP[k]
            mask = ((mask & m) << s) | ((mask >> s) & m)
    return mask
def transform_masks(pos, neg, op):
    pos, neg = _mask(pos, "pos"), _mask(neg, "neg")
    if pos & neg: raise ValueError("overlap")
    if op == "invert": return neg, pos
    if op not in _XOR: raise ValueError("op")
    return _xor_perm(pos, _XOR[op]), _xor_perm(neg, _XOR[op])
def row_masks(plane, pos, neg, mag_milli, split_id):
    if plane not in PLANES: raise ValueError("plane")
    pos, neg = _mask(pos, "pos"), _mask(neg, "neg")
    if pos & neg: raise ValueError("overlap")
    mag = _int(mag_milli, "mag")
    if mag < 0: raise ValueError("mag")
    return {"plane": plane, "present": True, "pos_mask": pos,
     "neg_mask": neg, "pos": pos.bit_count(),
     "neg": neg.bit_count(), "zero": DIM - (pos | neg).bit_count(),
     "mag_milli": mag, "split_id": _split(split_id),
     "i2s_hex": pack_masks(pos, neg),
     "i2s_hex_ms": pack_masks(pos, neg, "ms"), "float_bytes": 0}
def row_vec(plane, vec, mag_milli, split_id):
    pos, neg = masks(vec)
    return row_masks(plane, pos, neg, mag_milli, split_id)
def _check(r, split_id):
    if not isinstance(r, dict): raise ValueError("row")
    want = row_masks(r.get("plane"), r.get("pos_mask"),
                     r.get("neg_mask"), r.get("mag_milli"), split_id)
    if r.get("split_id") != split_id: raise ValueError("split_id")
    for k in ("pos", "neg", "zero", "i2s_hex", "i2s_hex_ms",
              "float_bytes"):
        if r.get(k) != want[k]: raise ValueError("row_" + k)
    if r.get("present") is not True: raise ValueError("present")
    return want
def seal(body):
    raw = json.dumps(body, sort_keys=True,
                     separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()
def _decomp(qp, qn, rp, rn, groups):
    out = []
    for name, g in groups:
        dot, ham, s = _score(qp & g, qn & g, rp & g, rn & g)
        out.append({"id": name, "dot": dot, "ham": ham, "score": s})
    return out
def infer(query, rows, split_id, query_mag_milli=0,
          overrides=None, seq=0):
    split_id = _split(split_id); snap = resolve_vars(overrides)
    qp, qn = masks(query)
    qmag = _int(query_mag_milli, "query_mag")
    if qmag < 0: raise ValueError("query_mag")
    seq = _int(seq, "seq")
    by = {}
    for r in rows:
        c = _check(r, split_id)
        if c["plane"] in by: raise ValueError("duplicate")
        by[c["plane"]] = c
    planes = []; present = []
    for p in PLANES:
        if p not in by:
            planes.append({"plane": p, "present": False,
             "score": None, "class": "absent", "i2s_hex": None})
            continue
        r = by[p]; present.append(r)
        dot, ham, s = _score(qp, qn, r["pos_mask"], r["neg_mask"])
        octs = _decomp(qp, qn, r["pos_mask"], r["neg_mask"],
                       [(o, _OCTANTS[o]) for o in range(8)])
        shells = _decomp(qp, qn, r["pos_mask"], r["neg_mask"],
                         [(r2, _SHELLS[r2]) for r2 in sorted(_SHELLS)])
        folds = {}
        for op in ("reflect_x", "reflect_y", "reflect_z", "invert"):
            fp, fn = transform_masks(qp, qn, op)
            folds[op] = _score(fp, fn, r["pos_mask"],
                               r["neg_mask"])[2]
        planes.append({"plane": p, "present": True, "score": s,
         "dot": dot, "ham": ham, "class": _class(s),
         "mag_milli": r["mag_milli"], "i2s_hex": r["i2s_hex"],
         "pos_mask": r["pos_mask"], "neg_mask": r["neg_mask"],
         "octants": octs, "shells": shells, "folds": folds,
         "bitplane": {
          "pos_agree": (qp & r["pos_mask"]).bit_count(),
          "neg_agree": (qn & r["neg_mask"]).bit_count(),
          "oppose": ((qp & r["neg_mask"])
                     | (qn & r["pos_mask"])).bit_count(),
          "query_only": ((qp | qn)
                         & ~(r["pos_mask"] | r["neg_mask"])
                         & FULL).bit_count(),
          "row_only": ((r["pos_mask"] | r["neg_mask"])
                       & ~(qp | qn) & FULL).bit_count()},
         "polyps_extended": sum(1 for o in octs if o["score"] > 0),
         "polyps_retracted": sum(1 for o in octs if o["score"] <= 0)})
    scored = [p for p in planes if p["present"]]
    ranked = sorted(scored, key=lambda p: (-p["score"],
                    PLANES.index(p["plane"])))
    best = ranked[0] if ranked else None
    second = ranked[1] if len(ranked) > 1 else None
    margin = (best["score"] - second["score"]
              if best and second else None)
    etched = [p for p in scored if p["class"] == "etched"]
    consensus = (len(etched) * 1000 // len(scored)) if scored else 0
    # column fold: sign-sum over present rows, tie/conflict 0
    fp = fn = 0
    for j in range(DIM):
        t = sum(1 if r["pos_mask"] >> j & 1 else
                -1 if r["neg_mask"] >> j & 1 else 0
                for r in present)
        if t > 0: fp |= 1 << j
        elif t < 0: fn |= 1 << j
    fold_score = _score(qp, qn, fp, fn)[2] if present else None
    # plane graph skeleton: edge when pair score etches
    edges = []
    for i, a in enumerate(present):
        for b in present[i + 1:]:
            s = _score(a["pos_mask"], a["neg_mask"],
                       b["pos_mask"], b["neg_mask"])[2]
            if s > GATE:
                edges.append({"pair": [a["plane"], b["plane"]],
                              "score": s})
    parent = {r["plane"]: r["plane"] for r in present}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for e in edges:
        parent[find(e["pair"][0])] = find(e["pair"][1])
    b0 = len({find(p) for p in parent}) if parent else 0
    b1 = len(edges) - len(parent) + b0 if parent else 0
    # fold diagnostic: reflected query keeps identity best plane
    # (recorded, not a pore vote: reflection destroys near rows)
    stable = 0
    if best:
        for op in ("reflect_x", "reflect_y", "reflect_z"):
            top = max(scored, key=lambda p: (p["folds"][op],
                      -PLANES.index(p["plane"])))
            if top["plane"] == best["plane"]: stable += 1
    # admin bleaching: drop best plane, measure decay
    rest = ranked[1:]
    bleach = {"dropped": best["plane"] if best else None,
     "best_after": rest[0]["plane"] if rest else None,
     "score_after": rest[0]["score"] if rest else None,
     "decay": (best["score"] - rest[0]["score"]
               if best and rest else None),
     "etched_after": bool(rest and rest[0]["class"] == "etched"),
     "simulated": True}
    votes = {
     "v1_present": len(scored) >= 3,
     "v2_best_etched": bool(best and best["class"] == "etched"),
     "v3_margin": bool(margin is not None
                       and margin >= snap["margin_thr"]),
     "v4_fold_consensus": bool(fold_score is not None
                       and fold_score > GATE),
     "v5_polyp_support": bool(best
                       and best["polyps_extended"] >= 5),
     "v6_bleach_resilient": bleach["etched_after"]}
    allow = all(votes.values())
    if not best: decision, abstain = "absent", "no_present_plane"
    elif best["class"] == "photon":
        decision, abstain = "photon", "gate_tie_photon_held"
    elif best["class"] == "passed":
        decision, abstain = "passed", "below_gate"
    elif not allow: decision, abstain = "held", "pore_candidate_deny"
    else: decision, abstain = "etched", None
    body = {"schema": "juniorllm-inference-run/1",
     "glass_schema": SCHEMA, "seq": seq,
     "source": "web3_glass221", "split_id": split_id,
     "query_shape": "dim64_trit", "query_mag_milli": qmag,
     "query_pos_mask": qp, "query_neg_mask": qn,
     "query_i2s_hex": pack_masks(qp, qn),
     "query_i2s_hex_ms": pack_masks(qp, qn, "ms"),
     "planes": planes, "present": [r["plane"] for r in present],
     "absent": [p for p in PLANES if p not in by],
     "present_mask": sum(1 << PLANES.index(r["plane"])
                         for r in present),
     "addresses": len(PLANES) * DIM * 2,
     "best_plane": best["plane"] if best else None,
     "best_score": best["score"] if best else None,
     "second_plane": second["plane"] if second else None,
     "margin": margin, "etched_planes": len(etched),
     "scored_planes": len(scored), "consensus_milli": consensus,
     "column_fold_score": fold_score,
     "column_fold_i2s_hex": pack_masks(fp, fn) if present else None,
     "skeleton": {"edges": edges, "b0": b0, "b1": b1},
     "polyps_extended": sum(p["polyps_extended"] for p in scored),
     "polyps_retracted": sum(p["polyps_retracted"] for p in scored),
     "fold_stable_axes": stable, "bleach": bleach,
     "pore": {"votes": votes, "allow": allow,
              "candidate_not_wired": True},
     "decision": decision, "abstention": abstain,
     "variables": snap,
     "variables_close": seal(snap)[:16],
     "weights_state": "weights_absent",
     "track": "C_deterministic_labelled",
     "candidate_never_default": True, "analogue_only": True,
     "hardware_present": False, "flags": dict(FLAGS),
     "junior_svd": 0, "train": False, "float_bytes": 0,
     "evidence": "measured-here"}
    close = seal(body)
    return {**body, "close": close[:16], "close_256": close}
def verify(rec):
    if not isinstance(rec, dict): return False
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256")}
    c = seal(body)
    return rec.get("close_256") == c and rec.get("close") == c[:16]
def audit():
    return {"schema": SCHEMA, "planes": list(PLANES),
     "addresses": len(PLANES) * DIM * 2,
     "enhancements": ["octant/shell/bitplane decomposition sums "
      "exact", "reflect/invert fold diagnostics",
      "column-fold consensus", "plane-graph Betti skeleton",
      "coral polyp per octant", "bleach drop-best decay",
      "pore candidate 6-vote deny=held not wired",
      "plane/vector/masks in run record (plane217 fix)"],
     "divergences": ["logical glass, analogue_only, no "
      "laser/etch hardware", "pore/margin/consensus candidate, "
      "never default", "weights absent, no accuracy claim; "
      "heldout custody overlap185/split198 unchanged"],
     "flags": dict(FLAGS), "junior_svd": 0, "train": False,
     "weights_absent": True, "hardware_present": False}
_PAT = {}
for _a in range(3):
    for _b in range(5):
        _p = _n = 0
        for _j in range(DIM):
            if (_j + _a) % 3 == 0: _p |= 1 << _j
            elif (_j + _b) % 5 == 0: _n |= 1 << _j
        _PAT[(_a, _b)] = (_p, _n)
def bench(n=400):
    """Synthetic labelled; glass decision vs plain best-plane."""
    n = _int(n, "n")
    counts = {"etched": 0, "held": 0, "photon": 0,
              "passed": 0, "absent": 0}
    plain_etched = pore_allow = absent_planes = 0
    for i in range(n):
        qp, qn = _PAT[(i % 3, i % 5)]
        rows = []
        for k, p in enumerate(PLANES):
            if (i + k) % 4 == 0:
                absent_planes += 1; continue
            # row = query with 2k deterministic trit flips:
            # plane0 exact, later planes progressively farther
            pos, neg = qp, qn
            for t in range(2 * k):
                j = (i * 7 + k * 11 + t * 13) % DIM
                if pos >> j & 1:
                    pos &= ~(1 << j); neg |= 1 << j
                elif neg >> j & 1:
                    neg &= ~(1 << j); pos |= 1 << j
                else:
                    pos |= 1 << j
            rows.append(row_masks(p, pos, neg, 1000 + i + k,
                                  "glass221-synth"))
        rec = infer(vec_of(qp, qn), rows, "glass221-synth",
                    query_mag_milli=1000 + i, seq=i)
        counts[rec["decision"]] += 1
        if rec["best_score"] is not None and rec["best_score"] > GATE:
            plain_etched += 1
        if rec["pore"]["allow"]: pore_allow += 1
    body = {"schema": SCHEMA, "n": n, "synthetic": True,
            **counts, "plain_best_etched": plain_etched,
            "pore_allow": pore_allow,
            "absent_planes": absent_planes,
            "plane_total": len(PLANES) * n, "train": False}
    return {**body, "close": seal(body)[:16]}
if __name__ == "__main__":
    print(json.dumps(audit(), indent=1, sort_keys=True))
    print(json.dumps(bench(), sort_keys=True))
