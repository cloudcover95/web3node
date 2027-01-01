#!/usr/bin/env python3
# filepath: mem_ledger_array.py
# SPDX-License-Identifier: MIT
"""Close-linked long-form memory training tied to vault/coral 137.

Cloud 2026-12-31: tie close-linked long-form mem train to the new
vault/coral inference. Three ties, candidate never default:
 (1) LONG CHAIN: training-alignment passes emit close-linked
     juniorllm-inference-run/1 records -- each record carries
     prev_close, genesis anchored at the canonical ledger tip
     (canonical_ledger126, 32 entries; 32v33 drift after pack122
     is expected and labelled, rebuild is its own slice). Chain
     verify recomputes every link; tamper/gap raises. Passes:
     3 sequential train-eligible chunks (sha order) -> inner
     validation pass -> heldout eval pass. No history rewritten.
 (2) LONG-FORM MEMORY: MemSys two-stage retrieval (legacy
     11dot-9ham top50 STARS surface -> Tanimoto rerank topK,
     candidate 0.5315 same-domain@5 memsys_bitnet120) over the
     train-eligible pool only; retrieved records vote by rank
     decay x long-form factor (tokens_est, capped 2048), giving
     a memory domain-share context for tile/polyp inference.
 (3) FUSION: tile confidence share (softmax milli-log, T=8000
     calibrated pipeline135) + lambda x memory share. Lambda
     selected on inner-validation ONLY; heldout788 measured once.
     Polyp-open subset read from coral136 gate (inner median).
Custody imported: heldout788 eval-only sha-verified never fitted
or tuned, candidate6097/WikiText refused, seed4 sealed NOT_RUN.
train=false HARD -- alignment + ledgering only, no weight
updates. weights_absent, Track C deterministic labelled,
trit-only no SVD, goldend-osai-omega/1 rate0.05 loopback,
watts_measured=false. Labels scorer cross-consistency.
"""
from __future__ import annotations
import collections, hashlib, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_ledger_feed as C  # noqa: E402
import vault_array as V  # noqa: E402
import inference_ledger_pipeline as P  # noqa: E402
import coral_array as K  # noqa: E402

AUDIT_DATE = "2026-12-31"
FLAGS = C.FLAGS
TEMP_MILLI = 8000
LAMBDA_GRID = (0, 250, 500, 1000, 2000, 4000)

MEM_REGISTRY = {
    "mem_chain_passes": (3, (1, 8), "candidate",
                         "sequential train-eligible chain chunks"),
    "mem_context_topk": (8, (1, 32), "candidate",
                         "MemSys rerank context size"),
    "mem_rerank_pool": (50, (8, 128), "candidate",
                        "legacy STARS topN before Tanimoto rerank"),
    "mem_longform_min_tokens": (1024, (0, 2048), "candidate",
                                "long-form record threshold tokens_est"),
    "mem_fusion_lambda_milli": (0, (0, 4000), "candidate",
                                "0=select inner-val; else fixed lambda"),
    "mem_retrieval_policy": ("two_stage_tanimoto_candidate",
                             ("two_stage_tanimoto_candidate",),
                             "candidate",
                             "MemSys 0.5315 candidate, never default"),
    "mem_chain_anchor": ("canonical_ledger126_tip",
                         ("canonical_ledger126_tip",), "candidate",
                         "genesis prev_close anchor, drift labelled"),
    "mem_policy": ("mem_ledger_array_candidate",
                   ("mem_ledger_array_candidate",), "candidate",
                   "candidate labelled, never default"),
}
REGISTRY = dict(K.REGISTRY, **MEM_REGISTRY)


class ChainViolation(RuntimeError):
    pass


def resolve_vars(overrides=None):
    snap = {k: v[0] for k, v in REGISTRY.items()}
    for k, val in (overrides or {}).items():
        if k not in REGISTRY:
            raise P.VariableViolation(f"unknown inference variable {k!r}")
        default, allowed, label, _src = REGISTRY[k]
        if label == "sealed" and val != default:
            raise P.VariableViolation(
                f"{k} sealed at {default!r}; change needs Cloud word")
        if isinstance(allowed, tuple) and len(allowed) == 2 and \
                all(isinstance(x, int) for x in allowed) and \
                not isinstance(val, bool):
            if not isinstance(val, int) or not allowed[0] <= val <= allowed[1]:
                raise P.VariableViolation(f"{k}={val!r} outside {allowed}")
        elif val not in allowed:
            raise P.VariableViolation(f"{k}={val!r} not in {allowed}")
        snap[k] = val
    C.guard_flags()
    return snap


def ledger_anchor(bench_root):
    path = os.path.join(bench_root, "results/canonical_ledger126.jsonl")
    lines = [l for l in open(path).read().splitlines() if l.strip()]
    tip = json.loads(lines[-1])
    return {"entries": len(lines), "tip_close_256": tip["close_256"],
            "tip_close": tip["close_256"][:16]}


def _seal(rec):
    C.validate(rec)
    rec["close_256"] = hashlib.sha256(json.dumps(
        rec, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    rec["close"] = rec["close_256"][:16]
    return rec


def chain_record(seq, prev_close, policy_id, detail, metrics, survivors,
                 snap):
    rec = {"schema": "juniorllm-inference-run/1", "seq": seq,
           "source": "mem_ledger_array", "policy_id": policy_id,
           "query_shape": "corpus_pass_dim64_trit",
           "weights_state": "weights_absent",
           "track": "C_deterministic_labelled",
           "train": False, "model_pull": False,
           "abstention": "weights_absent", "survivors": survivors,
           "metrics_milli": metrics, "detail": detail,
           "prev_close": prev_close,
           "variables": snap, "variables_close": P.snapshot_close(snap),
           "candidate_never_default": True,
           "hardware_label": "x86_vm_watts_unmeasured",
           "audit_date": AUDIT_DATE, "evidence": "measured-here"}
    return _seal(rec)


def verify_chain(records, anchor_close):
    prev = anchor_close
    for rec in records:
        if rec.get("prev_close") != prev:
            raise ChainViolation(
                f"chain gap seq{rec.get('seq')}: prev_close "
                f"{rec.get('prev_close')} != {prev}")
        body = {k: v for k, v in rec.items()
                if k not in ("close", "close_256")}
        digest = hashlib.sha256(json.dumps(
            body, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        if digest != rec.get("close_256") or \
                rec.get("close") != digest[:16]:
            raise ChainViolation(f"chain seal mismatch seq{rec.get('seq')}")
        prev = rec["close"]
    return prev


def memory_context(qt, qv, pool, pool_trits, pool_dom, pool_tokens,
                   domains, snap):
    """Two-stage retrieval vote: legacy topN -> Tanimoto topK."""
    ranked = sorted(range(len(pool)),
                    key=lambda i: (C.key(qv, pool[i]), -i), reverse=True)
    rerank = sorted(ranked[:snap["mem_rerank_pool"]],
                    key=lambda i: C.tanimoto(qt, pool_trits[i]),
                    reverse=True)
    topk = rerank[:snap["mem_context_topk"]]
    vote = {d: 0 for d in domains}
    longform = 0
    for rank, i in enumerate(topk):
        decay = 1000 // (rank + 1)
        factor = 500 + min(pool_tokens[i], 2048) * 1000 // 2048
        vote[pool_dom[i]] += decay * factor // 1000
        longform += pool_tokens[i] >= snap["mem_longform_min_tokens"]
    total = sum(vote.values()) or 1
    share = {d: vote[d] * 1000 // total for d in domains}
    pred = max(domains, key=lambda d: (share[d], d))
    return pred, share, longform, len(topk)


def tile_share(scores, domains):
    mx = max(scores.values())
    exps = {d: math.exp((scores[d] - mx) / TEMP_MILLI) for d in domains}
    tot = sum(exps.values())
    return {d: int(round(1000 * exps[d] / tot)) for d in domains}


def fused_pred(tile_sc, mem_share, domains, lambda_milli):
    comb = {d: tile_sc[d] * 1000 + lambda_milli * mem_share[d]
            for d in domains}
    return max(domains, key=lambda d: (comb[d], d))


def evaluate(bench_root, overrides=None):
    snap = resolve_vars(overrides)
    rows, held, elig = C.load_canonical(bench_root)
    anchor = ledger_anchor(bench_root)

    def inner(r):
        return int(hashlib.sha256(
            ("vault134-inner:" + r["sha256"]).encode()).hexdigest(),
            16) % 7 == 0
    itr = [r for r in elig if not inner(r)]
    iva = [r for r in elig if inner(r)]

    # --- long chain: train-alignment chunk passes (ledger only) ---
    records = []
    prev = anchor["tip_close"]
    ordered = sorted(elig, key=lambda r: r["sha256"])
    passes = snap["mem_chain_passes"]
    chunk = (len(ordered) + passes - 1) // passes
    cumulative = 0
    for p in range(passes):
        part = ordered[p * chunk:(p + 1) * chunk]
        cumulative += len(part)
        longform = sum(1 for r in part
                       if r["tokens_est"] >=
                       snap["mem_longform_min_tokens"])
        rec = chain_record(
            len(records) + 1, prev,
            "mem_ledger_array_train_alignment_candidate",
            f"chain pass {p + 1}/{passes} train-eligible chunk "
            f"sha-ordered, cumulative {cumulative}, ledger alignment "
            "only train=false no weight updates",
            {"chunk_records": len(part), "cumulative": cumulative,
             "longform_records": longform,
             "chunk_sha_list16": int(C.list_hash(
                 [r["sha256"] for r in part])[:8], 16) % 100000},
            len(part), snap)
        records.append(rec); prev = rec["close"]

    # --- inner pass: lambda + polyp threshold selected here only ---
    va = V.VaultArray(itr)
    va_pool = [C.masks(r["i2s_hex"]) for r in itr]
    va_trits = [C.decode(r["i2s_hex"]) for r in itr]
    va_dom = [r["domain"] for r in itr]
    va_tok = [r["tokens_est"] for r in itr]
    domains = va.domains
    inner_rows, retr = [], []
    for r in iva:
        qt = C.decode(r["i2s_hex"]); qv = C.masks(r["i2s_hex"])
        pred, _m, sc = va.predict(qt)
        runner = sorted(sc.items(), key=lambda kv: (-kv[1], kv[0]))[1][0]
        retr.append(K.polyp_states(va, qt, pred, runner)
                    ["retracted_milli"])
        _mp, share, _lf, _k = memory_context(
            qt, qv, va_pool, va_trits, va_dom, va_tok, domains, snap)
        inner_rows.append((tile_share(sc, domains), share, r["domain"],
                           pred))
    retr.sort()
    retract_thr = retr[len(retr) // 2]
    if snap["mem_fusion_lambda_milli"]:
        lam, lam_source = snap["mem_fusion_lambda_milli"], "operator_fixed"
    else:
        scored = []
        for cand in LAMBDA_GRID:
            ok = sum(1 for ts, ms, y, _p in inner_rows
                     if fused_pred(ts, ms, domains, cand) == y)
            scored.append((-ok, cand))
        lam = min(scored)[1]
        lam_source = "inner_validation_max_acc"
    inner_tile = sum(1 for _t, _m, y, p in inner_rows if p == y)
    inner_fused = sum(1 for ts, ms, y, _p in inner_rows
                      if fused_pred(ts, ms, domains, lam) == y)
    milli = lambda a, b: int(round(1000 * a / b)) if b else 0
    rec = chain_record(
        len(records) + 1, prev, "mem_ledger_array_inner_validation",
        "lambda + polyp retract threshold selected inner-validation "
        "only; heldout never tuned",
        {"inner_n": len(iva), "lambda_milli": lam,
         "inner_tile_acc": milli(inner_tile, len(iva)),
         "inner_fused_acc": milli(inner_fused, len(iva)),
         "retract_thr_milli": retract_thr},
        len(itr), snap)
    records.append(rec); prev = rec["close"]
    snap = dict(snap, mem_fusion_lambda_milli=lam)

    # --- heldout pass: measured once ---
    model = V.VaultArray(elig)
    pool = [C.masks(r["i2s_hex"]) for r in elig]
    pool_trits = [C.decode(r["i2s_hex"]) for r in elig]
    pool_dom = [r["domain"] for r in elig]
    pool_tok = [r["tokens_est"] for r in elig]
    n = tile_ok = mem_ok = fused_ok = agree = 0
    open_n = open_tile = open_fused = 0
    longform_ctx = ctx_slots = 0
    per_dom = collections.Counter(); per_dom_fused = collections.Counter()
    for r in held:
        qt = C.decode(r["i2s_hex"]); qv = C.masks(r["i2s_hex"])
        qd = r["domain"]; n += 1
        pred, _m, sc = model.predict(qt)
        runner = sorted(sc.items(), key=lambda kv: (-kv[1], kv[0]))[1][0]
        mpred, share, lf, k = memory_context(
            qt, qv, pool, pool_trits, pool_dom, pool_tok, domains, snap)
        fpred = fused_pred(tile_share(sc, domains), share, domains, lam)
        tile_ok += pred == qd; mem_ok += mpred == qd
        fused_ok += fpred == qd; agree += mpred == pred
        longform_ctx += lf; ctx_slots += k
        per_dom[qd] += 1; per_dom_fused[qd] += fpred == qd
        ps = K.polyp_states(model, qt, pred, runner)
        if ps["retracted_milli"] <= retract_thr:
            open_n += 1; open_tile += pred == qd
            open_fused += fpred == qd
    rec = chain_record(
        len(records) + 1, prev, "mem_ledger_array_heldout_eval_candidate",
        "heldout788 measured once; memory context train-eligible "
        "pool only; candidate never default",
        {"tile_acc": milli(tile_ok, n), "memory_acc": milli(mem_ok, n),
         "fused_acc": milli(fused_ok, n), "lambda_milli": lam,
         "context_agreement": milli(agree, n),
         "longform_context_share": milli(longform_ctx, ctx_slots)},
        len(elig), snap)
    records.append(rec); prev = rec["close"]
    tip = verify_chain(records, anchor["tip_close"])

    summary = {
        "n_heldout": n, "n_train_eligible": len(elig),
        "inner_validation": len(iva),
        "anchor_entries": anchor["entries"],
        "anchor_tip_close": anchor["tip_close"],
        "chain_records": len(records), "chain_tip_close": tip,
        "chain_verified": tip == records[-1]["close"],
        "lambda_milli": lam, "lambda_source": lam_source,
        "retract_thr_milli": retract_thr,
        "tile_acc_milli": milli(tile_ok, n),
        "vault_baseline_milli": 579,
        "memory_only_acc_milli": milli(mem_ok, n),
        "fused_acc_milli": milli(fused_ok, n),
        "fused_delta_vs_tile_milli": milli(fused_ok, n) -
        milli(tile_ok, n),
        "context_agreement_milli": milli(agree, n),
        "longform_context_share_milli": milli(longform_ctx, ctx_slots),
        "polyp_open_coverage_milli": milli(open_n, n),
        "polyp_open_tile_acc_milli": milli(open_tile, open_n),
        "polyp_open_fused_acc_milli": milli(open_fused, open_n),
        "inner_tile_acc_milli": milli(inner_tile, len(iva)),
        "inner_fused_acc_milli": milli(inner_fused, len(iva)),
        "per_domain_heldout": dict(sorted(per_dom.items())),
        "per_domain_fused_ok": dict(sorted(per_dom_fused.items())),
        "variables": snap, "variables_close": P.snapshot_close(snap),
        "registry_size": len(REGISTRY),
        "mem_registry_size": len(MEM_REGISTRY),
    }
    seal = dict(summary)
    seal["record_closes"] = [r["close"] for r in records]
    close256 = hashlib.sha256(json.dumps(
        seal, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return records, summary, close256[:16], close256
