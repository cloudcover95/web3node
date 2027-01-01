# SPDX-License-Identifier: MIT
"""step243 - test bench step functions, web3node.

Cloud: codify test bench JuniorCloud architecture
optimized step functions aligning web3node
inference and across planes.

One inference pass as six pure step functions,
each (work) -> work, ints/tuples on the hot path,
dict/bool only at the record boundary:

  1 ingest  validate packet shape, masks disjoint
  2 score   per-plane 11dot-9ham, best, margin
  3 fold    column fold + glass reflect folds
  4 pore    vote_mask 6 votes, allow == 63
  5 decide  etched/photon/passed/held code
  6 record  seal once, advance ledger state

Optimized per opt220/222/231, mask232, lean233:
uint64 pos/neg masks + popcount scorer
(11A-29O-9Z, Z one-zero only), prepare once /
batch reuse, summary path steps 1-5 with no dict,
no pack, no seal (close=None, not a record),
seal once per run never per step, bit-sliced
column fold, nibble-table Gaia pack, tuple state
fork shallow zero deepcopy, float/bool refused.

Across planes: os/vault/notes/media/cad/stock
6 x dim64, present_mask, absent plane score null
never measured zero, magnitude milli outside the
trit, hard split_id, Gaia I2_S 0x24 internal /
MS 0x49 export-labelled, gate-320 margin0 tie
photon-held, pore candidate deny=held not wired.
Record juniorllm-inference-run/1 carries plane,
packed row, pos/neg masks, split_id, step trace
(plane217 record loss fixed). Adjacent to
boxes242 / pulse230: same envelope arithmetic,
steps exposed individually for the test bench.

Honest bounds: codified arithmetic, synthetic
bench labelled, no accuracy claim, custody
overlap185/split198 unchanged, analogue_only
glass folds, weights absent Track C, goldend
slot28 protocol consumed never forked, registry
28/22, web3node slot13. JUNIOR_SVD=0, flags
false sealed, train=false. MIT, stdlib, pure.
Copy anywhere:
  python3 step.py
  python3 -m unittest test_step
AS IS, not responsible.
"""
from __future__ import annotations
import hashlib, json
from collections import namedtuple
SCHEMA = "web3-step/1"; RECORD = "juniorllm-inference-run/1"
DIM = 64; GATE = -320; FULL = (1 << DIM) - 1
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
_PIDX = {p: i for i, p in enumerate(PLANES)}
FLAG_NAMES = ("actuate", "advice", "etch", "executed",
 "fetch", "laser", "mint", "ml_kem", "model_pull",
 "parquet", "render", "socket", "spawn", "train",
 "ue5_launch")
FLAG_MASK = 0
DECISIONS = ("etched", "photon", "passed", "held")
VOTE_ALL = 63
# reflect permutations dim64 = 4x4x4 (x+4y+16z)
_XOR = (0b000011, 0b001100, 0b110000)
_SWAP = tuple((1 << k, sum(1 << j for j in range(DIM)
              if not (j >> k) & 1)) for k in range(6))
# nibble pack table: (pos4, neg4) -> byte, 2 bits/trit
def _pack_table(pc, nc, zc):
    t = [0] * 256
    for p in range(16):
        for n in range(16):
            if p & n: continue
            b = 0
            for j in range(4):
                c = pc if p >> j & 1 else \
                    nc if n >> j & 1 else zc
                b |= c << (2 * j)
            t[p | n << 4] = b
    return tuple(t)
_GAIA = _pack_table(1, 2, 0)   # 0->00 +1->01 -1->10
_MS = _pack_table(2, 0, 1)     # export only, labelled
Work = namedtuple("Work", "qp qn qmag present_mask "
 "entries scores best_idx best_score margin fold_pos "
 "fold_neg fold_score reflect vote_mask decision")
State = namedtuple("State",
 "seq prev_close etched photon passed held")
def _int(v, n, lo=None, hi=None):
    if type(v) is not int: raise ValueError(n)
    if lo is not None and v < lo: raise ValueError(n)
    if hi is not None and v > hi: raise ValueError(n)
    return v
def _mask(v, n):
    _int(v, n, 0, FULL); return v
def _split(s):
    if not isinstance(s, str) or not s:
        raise ValueError("split_id")
    return s
def seal(body):
    return hashlib.sha256(json.dumps(
        body, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
def _sealed(body):
    h = seal(body)
    return {**body, "close": h[:16], "close_256": h}
def masks(vec):
    if len(vec) != DIM: raise ValueError("dim")
    pos = neg = 0
    for j, v in enumerate(vec):
        _int(v, "trit", -1, 1)
        if v == 1: pos |= 1 << j
        elif v == -1: neg |= 1 << j
    return pos, neg
def pack_masks(pos, neg, mode="gaia"):
    _mask(pos, "pos"); _mask(neg, "neg")
    if pos & neg: raise ValueError("overlap")
    t = _GAIA if mode == "gaia" else \
        _MS if mode == "ms" else None
    if t is None: raise ValueError("mode")
    return bytes(t[((pos >> 4 * i) & 15) |
                   (((neg >> 4 * i) & 15) << 4)]
                 for i in range(16)).hex()
def score(pa, na, pb, nb):
    """11dot-9ham by popcount identity."""
    a = ((pa & pb) | (na & nb)).bit_count()
    o = ((pa & nb) | (na & pb)).bit_count()
    z = ((pa | na) ^ (pb | nb)).bit_count()
    return 11 * a - 29 * o - 9 * z
def class_code(s):
    return 0 if s > GATE else 1 if s == GATE else 2
# ---- prepare once, batch reuse ----
def prepare_case(query, entries_in, split_id, qmag=0):
    qp, qn = masks(query)
    return prepare_masks_case(qp, qn, qmag,
                              entries_in, split_id)
def prepare_masks_case(qp, qn, qmag, entries_in,
                       split_id):
    _mask(qp, "qp"); _mask(qn, "qn")
    if qp & qn: raise ValueError("overlap")
    _int(qmag, "qmag", 0)
    split_id = _split(split_id)
    entries = [None] * 6
    for plane, pos, neg, mag in entries_in:
        if plane not in _PIDX: raise ValueError("plane")
        _mask(pos, "pos"); _mask(neg, "neg")
        if pos & neg: raise ValueError("overlap")
        _int(mag, "mag_milli", 0)
        i = _PIDX[plane]
        if entries[i] is not None:
            raise ValueError("duplicate")
        entries[i] = (pos, neg, mag)
    return (split_id, qp, qn, qmag, tuple(entries))
def initial_state():
    return State(0, None, 0, 0, 0, 0)
def fork(state):
    """Shallow tuple fork, zero deepcopy."""
    return State(*state)
# ---- step functions: pure, work -> work ----
def step_ingest(packet):
    split_id, qp, qn, qmag, entries = packet
    _split(split_id); _mask(qp, "qp"); _mask(qn, "qn")
    if qp & qn: raise ValueError("overlap")
    if len(entries) != 6: raise ValueError("planes")
    pm = 0
    for i, e in enumerate(entries):
        if e is None: continue
        _mask(e[0], "pos"); _mask(e[1], "neg")
        if e[0] & e[1]: raise ValueError("overlap")
        _int(e[2], "mag_milli", 0)
        pm |= 1 << i
    return Work(qp, qn, qmag, pm, entries,
                (None,) * 6, -1, None, None,
                0, 0, None, (), 0, -1)
def step_score(w):
    scores = tuple(
        None if e is None else
        score(w.qp, w.qn, e[0], e[1])
        for e in w.entries)
    ranked = sorted((s, i) for i, s in
                    enumerate(scores) if s is not None)
    if not ranked:
        return w._replace(scores=scores)
    best_s, best_i = ranked[-1]
    margin = best_s - ranked[-2][0] \
        if len(ranked) > 1 else None
    return w._replace(scores=scores, best_idx=best_i,
                      best_score=best_s, margin=margin)
def _xor_perm(mask, c):
    for k in range(6):
        if c >> k & 1:
            s, m = _SWAP[k]
            mask = ((mask & m) << s) | ((mask >> s) & m)
    return mask
def _fold_masks(entries):
    present = [e for e in entries if e is not None]
    if not present: return 0, 0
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
def step_fold(w):
    if w.best_idx < 0: return w
    fp, fn = _fold_masks(w.entries)
    e = w.entries[w.best_idx]
    reflect = tuple(
        score(e[0], e[1], _xor_perm(e[0], c),
              _xor_perm(e[1], c)) for c in _XOR) + \
        (score(e[0], e[1], e[1], e[0]),)
    return w._replace(fold_pos=fp, fold_neg=fn,
        fold_score=score(w.qp, w.qn, fp, fn),
        reflect=reflect)
def step_pore(w, margin_thr=40, present_min=3):
    _int(margin_thr, "margin_thr", 0)
    _int(present_min, "present_min", 0, 6)
    v = 0
    v |= (w.present_mask.bit_count()
          >= present_min) << 0
    v |= (w.best_score is not None
          and w.best_score > GATE) << 1
    v |= (w.margin is not None
          and w.margin >= margin_thr) << 2
    v |= (w.fold_score is not None
          and w.fold_score > GATE) << 3
    v |= (len(w.reflect) == 4) << 4
    v |= (w.present_mask != 0) << 5
    return w._replace(vote_mask=v)
def step_decide(w):
    if w.best_score is None: d = 2
    elif w.best_score == GATE: d = 1
    elif w.best_score < GATE: d = 2
    elif w.vote_mask == VOTE_ALL: d = 0
    else: d = 3
    return w._replace(decision=d)
def step_record(state, packet, w):
    """Boundary step: dict/bool here only, seal once."""
    split_id = packet[0]
    e = w.entries[w.best_idx] if w.best_idx >= 0 \
        else None
    rec = _sealed({
     "schema": RECORD, "kind": "step",
     "source": SCHEMA, "split_id": split_id,
     "seq": state.seq, "prev_close": state.prev_close,
     "plane": PLANES[w.best_idx]
              if w.best_idx >= 0 else None,
     "scores": {PLANES[i]: w.scores[i]
                for i in range(6)},
     "present_mask": w.present_mask,
     "best_score": w.best_score, "margin": w.margin,
     "fold_score": w.fold_score,
     "reflect": list(w.reflect),
     "reflect_denominator": 4,
     "vote_mask": w.vote_mask,
     "votes": [bool(w.vote_mask >> i & 1)
               for i in range(6)],
     "decision": DECISIONS[w.decision],
     "gate": GATE, "horizon_mz": 2000,
     "pos_mask": e[0] if e else None,
     "neg_mask": e[1] if e else None,
     "mag_milli": e[2] if e else None,
     "i2s_hex": pack_masks(e[0], e[1]) if e else None,
     "i2s_hex_ms": pack_masks(e[0], e[1], "ms")
                   if e else None,
     "float_bytes": 0,
     "steps": [s[1] for s in STEPS],
     "step_denominator": len(STEPS),
     "variables": variables(),
     "flags": {n: False for n in FLAG_NAMES},
     "junior_svd": 0, "train": False,
     "weights_absent": True,
     "analogue_only": True})
    counts = [state.etched, state.photon,
              state.passed, state.held]
    counts[w.decision] += 1
    return State(state.seq + 1, rec["close"],
                 *counts), rec
STEPS = ((1, "ingest", step_ingest),
         (2, "score", step_score),
         (3, "fold", step_fold),
         (4, "pore", step_pore),
         (5, "decide", step_decide),
         (6, "record", step_record))
SOURCES = {
 "ingest": "plane217/align218 present_mask split_id",
 "score": "web3 glass221 scorer gate-320",
 "fold": "glass219/opt220 column+reflect folds",
 "pore": "pulse229/boxes242 vote_mask candidate",
 "decide": "rain117 tie photon-held conservation",
 "record": "inference_arch128 run record, seal once",
}
def variables(overrides=None):
    sealed = {"gate": GATE, "horizon_mz": 2000,
     "scorer": "11dot-9ham", "train": False,
     "model_pull": False, "junior_svd": 0}
    cand = {"margin_thr": 40, "present_min": 3,
            "pore": "candidate_not_wired"}
    if overrides:
        for k, v in overrides.items():
            if k in sealed: raise ValueError("sealed")
            if k not in cand: raise ValueError("unknown")
            cand[k] = v
    return {"sealed": sealed, "candidate": cand}
def run_steps(packet, upto=5):
    """Steps 1..upto (hot path), returns work."""
    _int(upto, "upto", 1, 5)
    w = step_ingest(packet)
    for _, _, fn in STEPS[1:upto]:
        w = fn(w)
    return w
def summary(packet):
    """Ints only, no dict/pack/seal, not a record."""
    w = run_steps(packet, 5)
    return {"decision": DECISIONS[w.decision],
     "decision_code": w.decision,
     "best_plane": PLANES[w.best_idx]
                   if w.best_idx >= 0 else None,
     "best_score": w.best_score, "margin": w.margin,
     "fold_score": w.fold_score,
     "present_mask": w.present_mask,
     "vote_mask": w.vote_mask, "close": None,
     "record": False}
def run(state, packet):
    w = run_steps(packet, 5)
    return step_record(state, packet, w)
def run_batch(state, packets):
    counts = [0, 0, 0, 0]; last = None
    for p in packets:
        state, last = run(state, p)
        counts[DECISIONS.index(last["decision"])] += 1
    return state, tuple(counts), last
def verify(rec):
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256")}
    h = seal(body)
    return h[:16] == rec.get("close") and \
        h == rec.get("close_256")
def audit():
    return _sealed({
     "schema": SCHEMA, "kind": "audit",
     "steps": {name: SOURCES[name]
               for _, name, _ in STEPS},
     "step_denominator": len(STEPS),
     "planes": list(PLANES), "gate": GATE,
     "vote_all": VOTE_ALL, "flag_mask": FLAG_MASK,
     "bool_hot_path": 0, "deepcopy_per_call": 0,
     "seal_per_step": 0, "seal_per_run": 1,
     "kept": ["mask scorer 11dot-9ham gate-320",
      "present_mask absent null", "mag milli outside",
      "gaia 0x24 internal ms 0x49 export",
      "prepare once batch reuse summary no seal",
      "tuple state fork shallow"],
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
        yield prepare_case(query, entries, "step243")
def bench(n=400):
    _int(n, "n", 1)
    packets = list(_gen(n, 243))
    counts = [0, 0, 0, 0]; identical = 0
    sum_counts = [0, 0, 0, 0]
    for p in packets:
        s0 = initial_state()
        _, a = run(s0, p)
        _, b = run(fork(s0), p)
        identical += a["close_256"] == b["close_256"]
        counts[DECISIONS.index(a["decision"])] += 1
        sum_counts[summary(p)["decision_code"]] += 1
    return _sealed({
     "schema": SCHEMA, "n": n,
     "counts": {DECISIONS[i]: counts[i]
                for i in range(4)},
     "summary_counts": {DECISIONS[i]: sum_counts[i]
                        for i in range(4)},
     "summary_parity": counts == sum_counts,
     "denominator": n,
     "step_denominator": n * len(STEPS),
     "clone_identical": identical,
     "clone_denominator": n,
     "synthetic": True,
     "flags": {nm: False for nm in FLAG_NAMES},
     "junior_svd": 0, "train": False,
     "weights_absent": True})
if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True))
    print(json.dumps(bench(), sort_keys=True))
