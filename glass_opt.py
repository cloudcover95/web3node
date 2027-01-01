# SPDX-License-Identifier: MIT
"""glass_opt222 - optimized web3node glass inference.

Same JuniorCloud architecture as glass221, faster hot
path, record byte-identical: schema web3-glass-infer/1,
source web3_glass221, close/close_256 parity proven
against stage221 golden closes in tests. web3node
slot13; goldend slot28 protocol consumed, never forked;
registry 28 slots / 22 pin:live; planes canonical
os/vault/notes/media/cad/stock x Descartes 4x4x4 x
bitplane pos/neg = 768 addresses, absent plane score
null, never a measured zero. Scorer 11*dot-9*ham
gate-320, tie photon-held, below gate passed, pore
candidate 6-vote deny=held, not wired, candidate never
default.

Optimizations, all parity-exact:
- score identity 11|A|-29|O|-9|Z| over agree/oppose/
  one-zero masks computed once per plane; octant/shell
  decomposition is 3 popcounts per group off A/O/Z.
- query reflect transforms computed once, reused all
  planes; invert fold derived 11|O|-29|A|-9|Z|.
- column fold bit-sliced counters, no 64xN loop.
- Gaia I2_S pack/unpack Morton bit-spread, no chunk
  loop; gaia 0x24 internal, MS 0x49 export-labelled.
- prepare() validates rows once; infer_masks() /
  infer_batch() reuse across queries. prepare_masks()
  boundary for mask-native callers, pack optional.
- summary_masks() screening path: decision/best/margin/
  votes parity, no decomposition/skeleton/seal; it is
  not a record and carries close=None labelled.
- record dicts built in sorted-key order, seal skips
  sort_keys; verify() still canonical sort_keys, so
  stage221 records verify here and vice versa.
- variables snapshot seal cached per margin_thr.

Open source: MIT, stdlib only, zero deps/CDN/Docker/
socket/account, pure, no I/O. Clone/run/test:
  python3 glass_opt.py
  python3 -m unittest test_glass_opt
Apache/noncommercial culled, GPL operator-separate
(none here). C11 scorer-popcount rung candidate only
after bit-exact parity vs this Python oracle + probe,
absent=skip_absent; watts unmeasured, timings host-only
never sealed. Integer only, float refused, JUNIOR_SVD=0,
flags false sealed, train=false, weights absent, Track C
deterministic labelled, analogue_only (no laser/etch/
glass hardware). AS IS, not responsible.
"""
from __future__ import annotations
import hashlib, json
SCHEMA = "web3-glass-infer/1"; OPT_SCHEMA = "web3-glass-opt/1"
DIM = 64; SIDE = 4; GATE = -320
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
_PLANE_IDX = {p: i for i, p in enumerate(PLANES)}
# sorted-key order: record seal is pre-sorted (see docstring)
FLAGS = {k: False for k in ("actuate", "advice", "etch",
 "executed", "fetch", "laser", "mint", "ml_kem",
 "model_pull", "parquet", "render", "socket", "spawn",
 "train", "ue5_launch")}
FULL = (1 << DIM) - 1
_COORDS = tuple((j % SIDE, (j // SIDE) % SIDE, j // 16)
                for j in range(DIM))
def _mask_of(pred):
    m = 0
    for j in range(DIM):
        if pred(_COORDS[j]): m |= 1 << j
    return m
_OCTANTS = tuple((o, _mask_of(lambda c, o=o:
    sum(1 << i for i, x in enumerate(c) if x >= 2) == o))
    for o in range(8))
_shells = {}
for _j in range(DIM):
    _r2 = sum((2 * c - 3) ** 2 for c in _COORDS[_j])
    _shells[_r2] = _shells.get(_r2, 0) | (1 << _j)
_SHELLS = tuple(sorted(_shells.items()))
def _block_mask(shift, bits=128):
    m, period = 0, 2 * shift
    for start in range(0, bits, period):
        m |= ((1 << shift) - 1) << start
    return m
_M32, _M16, _M8, _M4, _M2, _M1 = (
    _block_mask(s) for s in (32, 16, 8, 4, 2, 1))
def _spread(x):
    x = (x | x << 32) & _M32; x = (x | x << 16) & _M16
    x = (x | x << 8) & _M8; x = (x | x << 4) & _M4
    x = (x | x << 2) & _M2; x = (x | x << 1) & _M1
    return x
def _compact(x):
    x &= _M1; x = (x | x >> 1) & _M2; x = (x | x >> 2) & _M4
    x = (x | x >> 4) & _M8; x = (x | x >> 8) & _M16
    x = (x | x >> 16) & _M32; return (x | x >> 32) & FULL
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
    snap = {k: REGISTRY[k][0] for k in sorted(REGISTRY)}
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
_var_seal_cache = {}
def _vars_close(snap):
    key = snap["margin_thr"]  # sole non-sealed variable
    hit = _var_seal_cache.get(key)
    if hit is None:
        hit = seal(snap)[:16]; _var_seal_cache[key] = hit
    return hit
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
    return (_spread(lo) | _spread(hi) << 1).to_bytes(
        16, "little").hex()
def unpack_masks(hexs, mode="gaia"):
    if mode not in ("gaia", "ms"): raise ValueError("mode")
    try: raw = bytes.fromhex(hexs)
    except (TypeError, ValueError): raise ValueError("hex")
    if len(raw) != DIM // 4: raise ValueError("dim64")
    w = int.from_bytes(raw, "little")
    lo, hi = _compact(w), _compact(w >> 1)
    if lo & hi: raise ValueError("code3")
    if mode == "gaia": return lo, hi
    return hi, FULL ^ (lo | hi)
def _aoz(pa, na, pb, nb):
    """Agree/oppose/one-zero masks; score=11|A|-29|O|-9|Z|
    is exactly 11*dot-9*ham (dot=|A|-|O|, ham=|Z|+2|O|)."""
    return ((pa & pb) | (na & nb), (pa & nb) | (na & pb),
            (pa | na) ^ (pb | nb))
def _score(pa, na, pb, nb):
    a, o, z = _aoz(pa, na, pb, nb)
    ac, oc, zc = a.bit_count(), o.bit_count(), z.bit_count()
    return ac - oc, zc + 2 * oc, 11 * ac - 29 * oc - 9 * zc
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
    """Stage221 row validation, same refusals."""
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
def _seal_sorted(body):
    """Body built in sorted-key order at every level;
    bytes identical to seal(body), proven by golden
    close parity tests. Never call on external dicts."""
    raw = json.dumps(body, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()
# prepared = (split_id, entries) entries: tuple per plane
# index of None (absent) or (pos, neg, mag_milli, i2s_hex)
# with i2s_hex None only when pack=False (summary-only).
def prepare(rows, split_id):
    split_id = _split(split_id)
    entries = [None] * len(PLANES)
    for r in rows:
        c = _check(r, split_id)
        i = _PLANE_IDX[c["plane"]]
        if entries[i] is not None: raise ValueError("duplicate")
        entries[i] = (c["pos_mask"], c["neg_mask"],
                      c["mag_milli"], c["i2s_hex"])
    return (split_id, tuple(entries))
def prepare_masks(entries_in, split_id, pack=True):
    """Mask-native boundary: (plane,pos,neg,mag) entries.
    Validates plane/masks/mag/duplicate; record parity
    with prepare(), but no i2s_hex_ms tamper check --
    there is no row dict to tamper with. pack=False is
    summary-only; infer_masks then refuses."""
    split_id = _split(split_id)
    entries = [None] * len(PLANES)
    for plane, pos, neg, mag in entries_in:
        if plane not in PLANES: raise ValueError("plane")
        pos, neg = _mask(pos, "pos"), _mask(neg, "neg")
        if pos & neg: raise ValueError("overlap")
        mag = _int(mag, "mag")
        if mag < 0: raise ValueError("mag")
        i = _PLANE_IDX[plane]
        if entries[i] is not None: raise ValueError("duplicate")
        entries[i] = (pos, neg, mag,
                      pack_masks(pos, neg) if pack else None)
    return (split_id, tuple(entries))
def _count_planes(ms):
    b0 = b1 = b2 = 0
    for m in ms:
        c = b0 & m; b0 ^= m
        c2 = b1 & c; b1 ^= c; b2 ^= c2
    return b0, b1, b2
def _gt(a, b):
    a0, a1, a2 = a; b0, b1, b2 = b  # count planes low->high
    return ((a2 & ~b2) | (~(a2 ^ b2) &
            ((a1 & ~b1) | (~(a1 ^ b1) & (a0 & ~b0))))) & FULL
def _column_fold(present):
    """Sign-sum over present rows, tie/conflict 0,
    bit-sliced: fp = columns pos_count > neg_count."""
    pc = _count_planes([e[0] for e in present])
    nc = _count_planes([e[1] for e in present])
    return _gt(pc, nc), _gt(nc, pc)
def _decomp(a, o, z, groups):
    out = []
    for name, g in groups:
        ac = (a & g).bit_count(); oc = (o & g).bit_count()
        zc = (z & g).bit_count()
        out.append({"dot": ac - oc, "ham": zc + 2 * oc,
                    "id": name,
                    "score": 11 * ac - 29 * oc - 9 * zc})
    return out
def _ranked(scores):
    """scores: list per plane idx of score-or-None.
    Returns [(score, idx)] best first, plane order ties."""
    return sorted(((s, i) for i, s in enumerate(scores)
                   if s is not None), key=lambda t: (-t[0], t[1]))
def _decision(best_score, allow):
    if best_score is None: return "absent", "no_present_plane"
    if best_score == GATE: return "photon", "gate_tie_photon_held"
    if best_score < GATE: return "passed", "below_gate"
    if not allow: return "held", "pore_candidate_deny"
    return "etched", None
def _votes(n_scored, best_score, margin, fold_score,
           best_polyps, etched_after, margin_thr):
    return {
     "v1_present": n_scored >= 3,
     "v2_best_etched": bool(best_score is not None
                            and best_score > GATE),
     "v3_margin": bool(margin is not None
                       and margin >= margin_thr),
     "v4_fold_consensus": bool(fold_score is not None
                               and fold_score > GATE),
     "v5_polyp_support": bool(best_polyps is not None
                              and best_polyps >= 5),
     "v6_bleach_resilient": etched_after}
def infer_masks(qp, qn, prepared, query_mag_milli=0,
                overrides=None, seq=0):
    qp, qn = _mask(qp, "qp"), _mask(qn, "qn")
    if qp & qn: raise ValueError("overlap")
    split_id, entries = prepared
    snap = resolve_vars(overrides)
    qmag = _int(query_mag_milli, "query_mag")
    if qmag < 0: raise ValueError("query_mag")
    seq = _int(seq, "seq")
    # query transforms once, reused across planes
    refl = {op: transform_masks(qp, qn, op) for op in
            ("reflect_x", "reflect_y", "reflect_z")}
    qsup = qp | qn
    planes = []; present = []; scores = [None] * len(PLANES)
    for i, p in enumerate(PLANES):
        e = entries[i]
        if e is None:
            planes.append({"class": "absent", "i2s_hex": None,
                           "plane": p, "present": False,
                           "score": None})
            continue
        rp, rn, mag, i2s = e
        if i2s is None: raise ValueError("prepared_no_pack")
        present.append(e)
        a, o, z = _aoz(qp, qn, rp, rn)
        ac, oc, zc = (a.bit_count(), o.bit_count(),
                      z.bit_count())
        s = 11 * ac - 29 * oc - 9 * zc
        scores[i] = s
        octs = _decomp(a, o, z, _OCTANTS)
        folds = {"invert": 11 * oc - 29 * ac - 9 * zc}
        for op in ("reflect_x", "reflect_y", "reflect_z"):
            fp, fn = refl[op]
            folds[op] = _score(fp, fn, rp, rn)[2]
        rsup = rp | rn
        ext = sum(1 for x in octs if x["score"] > 0)
        planes.append({
         "bitplane": {
          "neg_agree": (qn & rn).bit_count(), "oppose": oc,
          "pos_agree": (qp & rp).bit_count(),
          "query_only": (qsup & ~rsup).bit_count(),
          "row_only": (rsup & ~qsup).bit_count()},
         "class": _class(s), "dot": ac - oc, "folds": folds,
         "ham": zc + 2 * oc, "i2s_hex": i2s,
         "mag_milli": mag, "neg_mask": rn, "octants": octs,
         "plane": p, "polyps_extended": ext,
         "polyps_retracted": 8 - ext, "pos_mask": rp,
         "present": True, "score": s,
         "shells": _decomp(a, o, z, _SHELLS)})
    ranked = _ranked(scores)
    best = ranked[0] if ranked else None
    second = ranked[1] if len(ranked) > 1 else None
    margin = best[0] - second[0] if best and second else None
    etched = sum(1 for s, _ in ranked if s > GATE)
    consensus = len(ranked) and etched * 1000 // len(ranked)
    fp, fn = _column_fold(present)
    fold_score = _score(qp, qn, fp, fn)[2] if present else None
    # plane graph skeleton: edge when pair score etches
    idxs = [i for i, e in enumerate(entries) if e is not None]
    edges = []
    for x, i in enumerate(idxs):
        for j in idxs[x + 1:]:
            s = _score(entries[i][0], entries[i][1],
                       entries[j][0], entries[j][1])[2]
            if s > GATE:
                edges.append({"pair": [PLANES[i], PLANES[j]],
                              "score": s})
    parent = {i: i for i in idxs}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for e in edges:
        parent[find(_PLANE_IDX[e["pair"][0]])] = \
            find(_PLANE_IDX[e["pair"][1]])
    b0 = len({find(i) for i in parent}) if parent else 0
    b1 = len(edges) - len(parent) + b0 if parent else 0
    stable = 0
    if best:
        for op in ("reflect_x", "reflect_y", "reflect_z"):
            top = max(idxs, key=lambda i: (
                planes[i]["folds"][op], -i))
            if top == best[1]: stable += 1
    rest = ranked[1:]
    bleach = {
     "best_after": PLANES[rest[0][1]] if rest else None,
     "decay": best[0] - rest[0][0] if best and rest else None,
     "dropped": PLANES[best[1]] if best else None,
     "etched_after": bool(rest and rest[0][0] > GATE),
     "score_after": rest[0][0] if rest else None,
     "simulated": True}
    votes = _votes(len(ranked), best[0] if best else None,
                   margin, fold_score,
                   planes[best[1]]["polyps_extended"]
                   if best else None,
                   bleach["etched_after"], snap["margin_thr"])
    allow = all(votes.values())
    decision, abstain = _decision(best[0] if best else None,
                                  allow)
    # sorted-key order at every level: _seal_sorted parity
    body = {
     "absent": [PLANES[i] for i, e in enumerate(entries)
                if e is None],
     "abstention": abstain,
     "addresses": len(PLANES) * DIM * 2,
     "analogue_only": True,
     "best_plane": PLANES[best[1]] if best else None,
     "best_score": best[0] if best else None,
     "bleach": bleach, "candidate_never_default": True,
     "column_fold_i2s_hex": pack_masks(fp, fn)
        if present else None,
     "column_fold_score": fold_score,
     "consensus_milli": consensus, "decision": decision,
     "etched_planes": etched, "evidence": "measured-here",
     "flags": dict(FLAGS), "float_bytes": 0,
     "fold_stable_axes": stable, "glass_schema": SCHEMA,
     "hardware_present": False, "junior_svd": 0,
     "margin": margin, "planes": planes,
     "polyps_extended": sum(planes[i]["polyps_extended"]
                            for i in idxs),
     "polyps_retracted": sum(planes[i]["polyps_retracted"]
                             for i in idxs),
     "pore": {"allow": allow, "candidate_not_wired": True,
              "votes": votes},
     "present": [PLANES[i] for i in idxs],
     "present_mask": sum(1 << i for i in idxs),
     "query_i2s_hex": pack_masks(qp, qn),
     "query_i2s_hex_ms": pack_masks(qp, qn, "ms"),
     "query_mag_milli": qmag, "query_neg_mask": qn,
     "query_pos_mask": qp, "query_shape": "dim64_trit",
     "schema": "juniorllm-inference-run/1",
     "scored_planes": len(ranked),
     "second_plane": PLANES[second[1]] if second else None,
     "seq": seq,
     "skeleton": {"b0": b0, "b1": b1, "edges": edges},
     "source": "web3_glass221", "split_id": split_id,
     "track": "C_deterministic_labelled", "train": False,
     "variables": snap, "variables_close": _vars_close(snap),
     "weights_state": "weights_absent"}
    close = _seal_sorted(body)
    return {**body, "close": close[:16], "close_256": close}
def infer(query, rows, split_id, query_mag_milli=0,
          overrides=None, seq=0):
    """Drop-in stage221 infer(): same record, same refusals."""
    qp, qn = masks(query)
    return infer_masks(qp, qn, prepare(rows, split_id),
                       query_mag_milli, overrides, seq)
def infer_batch(queries, prepared, query_mags=None,
                overrides=None, seq0=0):
    """queries: iterable of (pos,neg) masks, prepared once."""
    mags = query_mags or [0] * len(queries)
    return [infer_masks(qp, qn, prepared, mag, overrides,
                        seq0 + i)
            for i, ((qp, qn), mag) in
            enumerate(zip(queries, mags))]
def summary_masks(qp, qn, prepared, overrides=None):
    """Screening path, decision parity with infer_masks.
    Not a record: no decomposition/skeleton/seal."""
    qp, qn = _mask(qp, "qp"), _mask(qn, "qn")
    if qp & qn: raise ValueError("overlap")
    split_id, entries = prepared
    snap = resolve_vars(overrides)
    scores = [None] * len(PLANES); present = []
    for i, e in enumerate(entries):
        if e is None: continue
        present.append(e)
        scores[i] = _score(qp, qn, e[0], e[1])[2]
    ranked = _ranked(scores)
    best = ranked[0] if ranked else None
    second = ranked[1] if len(ranked) > 1 else None
    margin = best[0] - second[0] if best and second else None
    etched = sum(1 for s, _ in ranked if s > GATE)
    fp, fn = _column_fold(present)
    fold_score = _score(qp, qn, fp, fn)[2] if present else None
    polyps = None
    if best:
        e = entries[best[1]]
        a, o, z = _aoz(qp, qn, e[0], e[1])
        polyps = sum(1 for x in _decomp(a, o, z, _OCTANTS)
                     if x["score"] > 0)
    votes = _votes(len(ranked), best[0] if best else None,
                   margin, fold_score, polyps,
                   bool(second and second[0] > GATE),
                   snap["margin_thr"])
    allow = all(votes.values())
    decision, abstain = _decision(best[0] if best else None,
                                  allow)
    return {"schema": OPT_SCHEMA, "summary_not_record": True,
     "close": None, "split_id": split_id,
     "decision": decision, "abstention": abstain,
     "best_plane": PLANES[best[1]] if best else None,
     "best_score": best[0] if best else None,
     "second_plane": PLANES[second[1]] if second else None,
     "margin": margin, "etched_planes": etched,
     "scored_planes": len(ranked),
     "consensus_milli": len(ranked)
        and etched * 1000 // len(ranked),
     "column_fold_score": fold_score,
     "best_polyps_extended": polyps,
     "pore": {"votes": votes, "allow": allow,
              "candidate_not_wired": True},
     "flags": dict(FLAGS), "junior_svd": 0, "train": False,
     "weights_state": "weights_absent", "float_bytes": 0}
def summary_batch(queries, prepared, overrides=None):
    return [summary_masks(qp, qn, prepared, overrides)
            for qp, qn in queries]
def verify(rec):
    if not isinstance(rec, dict): return False
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256")}
    c = seal(body)
    return rec.get("close_256") == c and rec.get("close") == c[:16]
def audit():
    return {"schema": OPT_SCHEMA, "record_schema": SCHEMA,
     "planes": list(PLANES),
     "addresses": len(PLANES) * DIM * 2,
     "architecture": ["web3node slot13, goldend slot28 "
      "protocol consumed never forked, registry 28/22",
      "record juniorllm-inference-run/1 byte-identical "
      "to glass221, pore candidate not wired",
      "plane/vector/masks in record (plane217 fix)"],
     "optimizations": ["score 11|A|-29|O|-9|Z| A/O/Z once "
      "per plane, decomp 3 popcounts/group",
      "query transforms once, invert fold derived",
      "column fold bit-sliced counters",
      "Morton pack/unpack, gaia 0x24 MS 0x49 labelled",
      "prepare once, infer_masks/infer_batch reuse",
      "summary_masks screening, close=None not a record",
      "pre-sorted seal, variables seal cached"],
     "open_source": ["MIT SPDX, stdlib only, zero deps/"
      "CDN/Docker/socket/account, pure no I/O",
      "clone/run/test: python3 glass_opt.py; python3 "
      "-m unittest test_glass_opt",
      "Apache/noncommercial culled, GPL operator-"
      "separate (none here)",
      "C11 scorer-popcount rung after bit-exact parity "
      "+ probe absent=skip_absent, watts unmeasured"],
     "divergences": ["summary is not a record, no close",
      "prepare_masks has no row dict, so no i2s_hex_ms "
      "tamper check; record parity holds",
      "logical glass analogue_only, no laser/etch "
      "hardware", "weights absent, no accuracy claim; "
      "heldout custody overlap185/split198 unchanged",
      "timings host-only, never sealed"],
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
def bench(n=400, summary=False):
    """Synthetic labelled; same body/close as glass221
    bench() in both full-record and summary modes."""
    n = _int(n, "n")
    counts = {"etched": 0, "held": 0, "photon": 0,
              "passed": 0, "absent": 0}
    plain_etched = pore_allow = absent_planes = 0
    for i in range(n):
        qp, qn = _PAT[(i % 3, i % 5)]
        entries = []
        for k, p in enumerate(PLANES):
            if (i + k) % 4 == 0:
                absent_planes += 1; continue
            pos, neg = qp, qn
            for t in range(2 * k):
                j = (i * 7 + k * 11 + t * 13) % DIM
                if pos >> j & 1:
                    pos &= ~(1 << j); neg |= 1 << j
                elif neg >> j & 1:
                    neg &= ~(1 << j); pos |= 1 << j
                else:
                    pos |= 1 << j
            entries.append((p, pos, neg, 1000 + i + k))
        prep = prepare_masks(entries, "glass221-synth",
                             pack=not summary)
        if summary:
            rec = summary_masks(qp, qn, prep)
            best_score, allow = (rec["best_score"],
                                 rec["pore"]["allow"])
        else:
            rec = infer_masks(qp, qn, prep,
                              query_mag_milli=1000 + i, seq=i)
            best_score, allow = (rec["best_score"],
                                 rec["pore"]["allow"])
        counts[rec["decision"]] += 1
        if best_score is not None and best_score > GATE:
            plain_etched += 1
        if allow: pore_allow += 1
    body = {"schema": SCHEMA, "n": n, "synthetic": True,
            **counts, "plain_best_etched": plain_etched,
            "pore_allow": pore_allow,
            "absent_planes": absent_planes,
            "plane_total": len(PLANES) * n, "train": False}
    return {**body, "close": seal(body)[:16]}
if __name__ == "__main__":
    print(json.dumps(audit(), indent=1, sort_keys=True))
    print(json.dumps(bench(), sort_keys=True))
    print(json.dumps(bench(summary=True), sort_keys=True))
