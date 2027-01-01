#!/usr/bin/env python3
# filepath: coral_array.py
# SPDX-License-Identifier: MIT
"""Coral inference logic 136 for web3node vault-array (candidate).

Coral logic -- polyp, skeleton, admin
bleaching -- extending vault_array + inference_ledger_pipeline.
 (1) POLYP: living node unit. Each tile position in the two offset
     arrays is a polyp in a domain cup. A polyp is EXTENDED when its
     pattern is attested for the predicted domain and its milli-log
     contribution beats the runner-up domain; RETRACTED when the
     pattern is unattested (miss) or contribution is negative --
     the polyp withdraws through its pore. Retracted fraction over
     the colony is the polyp gate: above the inner-validation median
     the colony retracts and routing abstains labelled.
 (2) SKELETON: trabecular strut graph, the persistent structure the
     polyps secrete. Domain-level struts weighted by co-survivor
     co-occurrence across query passes; skeleton built on the
     inner-validation pass, persistence measured on heldout pass
     (strut Jaccard + weight correlation shape), skeleton Betti
     b0/b1 readout. Structure persists when polyps cycle.
 (3) ADMIN BLEACHING: node-loss administration. Deterministic
     polyp loss (drop top-ranked survivors at loss fractions)
     fragments the survivor shell: b0 splits, connected-shell
     coverage and legacy top1 accuracy decay from the 0.715
     connected / 0.411 fragmented separation of stage134.
     Bleaching index = fragmented fraction; admin alert levels
     labelled. RECOVERY/REGROWTH candidate: recruit next-ranked
     survivors beyond top32 (larval settlement) and measure b0=1
     restoration + accuracy recovery. Candidate, never default.
Variable registry: pipeline135 REGISTRY extended with coral entries,
all controlled (unknown/out-of-range/sealed raise). Custody imported:
heldout788 eval-only sha-verified never fitted/tuned, candidate6097/
WikiText refused, seed4 sealed NOT_RUN. train=false HARD,
weights_absent, Track C deterministic labelled, trit-only no SVD,
goldend-osai-omega/1 rate0.05 loopback, watts_measured=false.
Labels scorer cross-consistency, not ground truth.
"""
from __future__ import annotations
import collections, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_ledger_feed as C  # noqa: E402
import vault_array as V  # noqa: E402
import inference_ledger_pipeline as P  # noqa: E402

AUDIT_DATE = "2026-12-31"
FLAGS = C.FLAGS
LOSS_FRACTIONS = (0, 125, 250, 500)  # milli of survivors lost

# coral registry extension: name -> (default, allowed, label, source)
CORAL_REGISTRY = {
    "polyp_gate_mode": ("inner_median_retracted", ("inner_median_retracted",),
                        "candidate", "retract thr inner-validation only"),
    "polyp_unit": ("tile_position", ("tile_position",), "candidate",
                   "one polyp per tile position per offset array"),
    "skeleton_strut_min_weight": (8, (1, 128), "candidate",
                                  "co-survivor strut kept at weight>=min"),
    "skeleton_passes": ("inner_then_heldout", ("inner_then_heldout",),
                        "candidate", "skeleton secreted inner, read heldout"),
    "bleach_loss_milli": (250, (0, 500), "candidate",
                          "admin node-loss fraction simulated"),
    "bleach_alert_milli": (700, (0, 1000), "candidate",
                           "fragmented fraction alert threshold"),
    "regrowth_recruit": (32, (0, 64), "candidate",
                         "larval recruits beyond top32 survivors"),
    "coral_policy": ("coral_candidate", ("coral_candidate",), "candidate",
                     "candidate labelled, never default"),
}
REGISTRY = dict(P.REGISTRY, **CORAL_REGISTRY)


def resolve_vars(overrides=None):
    """Full snapshot: pipeline135 vars + coral vars, all controlled."""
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


def polyp_states(model, trits, pred, runner):
    """Per-tile-position polyp readout for one query colony."""
    extended = retracted = 0
    for o in V.OFFSETS:
        for si, st in enumerate(model.starts[o]):
            pat = tuple(trits[st:st + V.TILE])
            a = model.table[pred][o][si].get(pat)
            if a is None:
                retracted += 1  # unattested pattern: polyp withdraws
                continue
            b = model.table[runner][o][si].get(pat, model.miss)
            if a - b > 0:
                extended += 1
            else:
                retracted += 1
    total = extended + retracted
    return {"polyps": total, "extended": extended,
            "retracted": retracted,
            "retracted_milli": int(round(1000 * retracted / total))}


def _components(nodes, edge_pairs):
    parent = {i: i for i in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    edges = 0
    for a, b in edge_pairs:
        if a in parent and b in parent:
            edges += 1
            parent[find(a)] = find(b)
    b0 = len({find(i) for i in nodes}) if nodes else 0
    return b0, edges - len(nodes) + b0, edges


def survivor_ranking(query_masks, pool_masks):
    return sorted(range(len(pool_masks)),
                  key=lambda i: (C.key(query_masks, pool_masks[i]), -i),
                  reverse=True)


def shell_readout(surv, pool_masks):
    pairs = [(surv[a], surv[b]) for a in range(len(surv))
             for b in range(a + 1, len(surv))
             if C.key(pool_masks[surv[a]], pool_masks[surv[b]]) > V.EDGE_THR]
    b0, b1, edges = _components(surv, pairs)
    return {"b0": b0, "b1": b1, "edges": edges}


def skeleton_struts(rankings, pool_dom, topn=V.SURVIVORS):
    """Domain strut weights from co-survivor co-occurrence per pass."""
    w = collections.Counter()
    for ranked in rankings:
        doms = sorted({pool_dom[i] for i in ranked[:topn]})
        for a in range(len(doms)):
            for b in range(a + 1, len(doms)):
                w[(doms[a], doms[b])] += 1
    return w


def evaluate(bench_root, overrides=None):
    snap = resolve_vars(overrides)
    rows, held, elig = C.load_canonical(bench_root)

    def inner(r):
        return int(hashlib.sha256(
            ("vault134-inner:" + r["sha256"]).encode()).hexdigest(),
            16) % 7 == 0
    itr = [r for r in elig if not inner(r)]
    iva = [r for r in elig if inner(r)]

    # polyp retract threshold: inner-validation ONLY
    va = V.VaultArray(itr)
    retr = []
    for r in iva:
        qt = C.decode(r["i2s_hex"])
        pred, _m, sc = va.predict(qt)
        runner = sorted(sc.items(), key=lambda kv: (-kv[1], kv[0]))[1][0]
        retr.append(polyp_states(va, qt, pred, runner)["retracted_milli"])
    retr.sort()
    retract_thr = retr[len(retr) // 2]

    model = V.VaultArray(elig)
    pool = [C.masks(r["i2s_hex"]) for r in elig]
    pool_dom = [r["domain"] for r in elig]
    domains = model.domains

    # skeleton secreted on inner pass (iva queries vs elig pool,
    # self excluded by sha), persistence read on heldout pass
    elig_sha = {r["sha256"]: i for i, r in enumerate(elig)}
    inner_rankings, held_rankings = [], []
    for r in iva:
        ranked = survivor_ranking(C.masks(r["i2s_hex"]), pool)
        ranked = [i for i in ranked if i != elig_sha[r["sha256"]]]
        inner_rankings.append(ranked)
    skel_inner = skeleton_struts(inner_rankings, pool_dom)
    strut_min = snap["skeleton_strut_min_weight"]
    struts_inner = {k for k, v in skel_inner.items() if v >= strut_min}
    b0_s, b1_s, _e = _components(domains, sorted(struts_inner))

    n = tile_ok = 0
    polyp_open = polyp_open_ok = polyp_shut = polyp_shut_ok = 0
    retr_sum = 0
    # bleaching admin: per loss fraction, fragmented + top1 acc;
    # regrowth at the registry loss level with recruits
    bleach = {f: {"frag": 0, "top1_ok": 0, "conn": 0, "conn_ok": 0}
              for f in LOSS_FRACTIONS}
    regrow = {"conn": 0, "top1_ok": 0}
    loss_level = snap["bleach_loss_milli"]
    recruit = snap["regrowth_recruit"]
    for r in held:
        qt = C.decode(r["i2s_hex"]); qv = C.masks(r["i2s_hex"])
        qd = r["domain"]; n += 1
        pred, _margin, sc = model.predict(qt)
        runner = sorted(sc.items(), key=lambda kv: (-kv[1], kv[0]))[1][0]
        tile_ok += pred == qd
        ps = polyp_states(model, qt, pred, runner)
        retr_sum += ps["retracted_milli"]
        if ps["retracted_milli"] <= retract_thr:
            polyp_open += 1; polyp_open_ok += pred == qd
        else:
            polyp_shut += 1; polyp_shut_ok += pred == qd
        ranked = survivor_ranking(qv, pool)
        held_rankings.append(ranked)
        for f in LOSS_FRACTIONS:
            drop = V.SURVIVORS * f // 1000
            surv = ranked[drop:V.SURVIVORS]
            sh = shell_readout(surv, pool)
            top1_ok = pool_dom[surv[0]] == qd
            bleach[f]["top1_ok"] += top1_ok
            if sh["b0"] == 1:
                bleach[f]["conn"] += 1
                bleach[f]["conn_ok"] += top1_ok
            else:
                bleach[f]["frag"] += 1
        # regrowth: lose registry fraction, recruit next-ranked larvae
        drop = V.SURVIVORS * loss_level // 1000
        surv = ranked[drop:V.SURVIVORS] + \
            ranked[V.SURVIVORS:V.SURVIVORS + recruit]
        sh = shell_readout(surv, pool)
        regrow["conn"] += sh["b0"] == 1
        regrow["top1_ok"] += pool_dom[surv[0]] == qd

    skel_held = skeleton_struts(held_rankings, pool_dom)
    struts_held = {k for k, v in skel_held.items() if v >= strut_min}
    # strut set saturates (complete domain graph both passes), so
    # persistence is read on weights: rank agreement + mean
    # normalized weight delta, inner pass vs heldout pass
    keys = sorted(set(skel_inner) | set(skel_held))
    ri = {k: i for i, k in enumerate(sorted(
        keys, key=lambda k: (-skel_inner.get(k, 0), k)))}
    rh = {k: i for i, k in enumerate(sorted(
        keys, key=lambda k: (-skel_held.get(k, 0), k)))}
    rank_agree = int(round(1000 * (1 - sum(
        abs(ri[k] - rh[k]) for k in keys) /
        max(1, len(keys) * (len(keys) - 1) / 2))))
    wdelta = int(round(1000 * sum(
        abs(skel_inner.get(k, 0) / max(1, len(iva)) -
            skel_held.get(k, 0) / max(1, n)) for k in keys) / len(keys)))
    union = struts_inner | struts_held
    jaccard = int(round(1000 * len(struts_inner & struts_held) /
                        len(union))) if union else 0
    milli = lambda a, b: int(round(1000 * a / b)) if b else 0
    bleach_rows = {}
    for f in LOSS_FRACTIONS:
        b = bleach[f]
        bleach_rows[str(f)] = {
            "fragmented_milli": milli(b["frag"], n),
            "connected_milli": milli(b["conn"], n),
            "legacy_top1_acc_milli": milli(b["top1_ok"], n),
            "connected_top1_acc_milli": milli(b["conn_ok"], b["conn"])}
    base_frag = bleach_rows["0"]["fragmented_milli"]
    alert = bleach_rows[str(loss_level)]["fragmented_milli"] >= \
        snap["bleach_alert_milli"]
    summary = {
        "n_heldout": n, "n_train_eligible": len(elig),
        "inner_validation": len(iva),
        "retract_thr_milli": retract_thr,
        "mean_retracted_milli": int(round(retr_sum / n)),
        "tile_acc_milli": milli(tile_ok, n),
        "polyp_open_coverage_milli": milli(polyp_open, n),
        "polyp_open_acc_milli": milli(polyp_open_ok, polyp_open),
        "polyp_retracted_acc_milli": milli(polyp_shut_ok, polyp_shut),
        "skeleton_struts_inner": len(struts_inner),
        "skeleton_struts_heldout": len(struts_held),
        "skeleton_strut_jaccard_milli": jaccard,
        "skeleton_b0": b0_s, "skeleton_b1": b1_s,
        "skeleton_weight_rank_agreement_milli": rank_agree,
        "skeleton_weight_delta_milli": wdelta,
        "bleaching_by_loss_milli": bleach_rows,
        "bleaching_index_delta_milli":
            bleach_rows[str(loss_level)]["fragmented_milli"] - base_frag,
        "bleach_alert_at_registry_loss": alert,
        "regrowth_connected_milli": milli(regrow["conn"], n),
        "regrowth_top1_acc_milli": milli(regrow["top1_ok"], n),
        "variables": snap, "variables_close": P.snapshot_close(snap),
        "registry_size": len(REGISTRY),
        "coral_registry_size": len(CORAL_REGISTRY),
    }
    records = [
        P._record(1, "coral_polyp_retract_gate_candidate",
                  "polyp per tile position; retracted fraction gate "
                  "thr inner-validation only; abstain labelled",
                  {"open_coverage": summary["polyp_open_coverage_milli"],
                   "open_acc": summary["polyp_open_acc_milli"],
                   "retracted_acc": summary["polyp_retracted_acc_milli"],
                   "retract_thr_milli": retract_thr},
                  V.SURVIVORS, "abstain_labelled_fallback", snap),
        P._record(2, "coral_skeleton_persistence_candidate",
                  "domain strut skeleton secreted inner pass, "
                  "persistence read heldout pass; b0/b1 readout",
                  {"strut_jaccard": jaccard,
                   "struts_inner": len(struts_inner),
                   "struts_heldout": len(struts_held),
                   "skeleton_b0": b0_s, "skeleton_b1": b1_s,
                   "weight_rank_agreement": rank_agree,
                   "weight_delta": wdelta},
                  len(domains), "weights_absent", snap),
        P._record(3, "coral_admin_bleaching_candidate",
                  "deterministic survivor node loss; b0 fragmentation "
                  "admin index + alert; regrowth recruitment candidate",
                  {"bleach_delta": summary["bleaching_index_delta_milli"],
                   "frag_at_loss":
                       bleach_rows[str(loss_level)]["fragmented_milli"],
                   "regrowth_connected":
                       summary["regrowth_connected_milli"],
                   "regrowth_top1": summary["regrowth_top1_acc_milli"]},
                  V.SURVIVORS, "weights_absent", snap),
    ]
    # records carry pipeline source; restamp coral source + reseal
    for rec in records:
        rec["source"] = "coral_array136"
        rec.pop("close", None)
        C.validate(rec)
        rec["close"] = hashlib.sha256(json.dumps(
            rec, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()[:16]
    seal = dict(summary)
    seal["record_closes"] = [r["close"] for r in records]
    close256 = hashlib.sha256(json.dumps(
        seal, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return records, summary, close256[:16], close256
