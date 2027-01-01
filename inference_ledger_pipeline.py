#!/usr/bin/env python3
# filepath: inference_ledger_pipeline.py
# SPDX-License-Identifier: MIT
"""Training/inference data ledger pipeline 135 + variable control.

Integrates corpus_ledger_feed133 (custody/records), vault_array134
(tile array + Betti shell + Flagstaff pore) and the Deck console
ledger shape into one pipeline where EVERY web3node inference
variable is registry-controlled: name, range/allowed set, current
value, label (default|candidate|sealed), source. Unknown variables,
out-of-range values, sealed-variable changes and train=true attempts
raise; candidate values run per-run labelled, never become defaults
without Cloud's word. Every emitted juniorllm-inference-run/1 record
carries the full variable snapshot + snapshot close + record close.

Tile confidences: softmax over integer milli-log tile scores with a
temperature selected on inner-validation ONLY (min ECE, NLL
tie-break); heldout788 is measured once for reliability (10-bin ECE,
Brier, log-loss, mean confidence vs accuracy), never tuned on.
Custody imported: heldout eval-only sha-verified, candidate6097 /
WikiText refused, seed4 sealed NOT_RUN. train=false HARD,
weights_absent, Track C deterministic labelled, trit-only no SVD,
goldend-osai-omega/1 rate0.05 loopback, watts_measured=false.
Labels scorer cross-consistency, not ground truth.
"""
from __future__ import annotations
import collections, hashlib, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_ledger_feed as C  # noqa: E402
import vault_array as V  # noqa: E402

AUDIT_DATE = "2026-12-31"
FLAGS = C.FLAGS

# name -> (default, allowed-or-(lo,hi), label, source)
REGISTRY = {
    "tile_size": (4, (2, 8), "candidate", "vault_array134 tile4 robust"),
    "tile_offsets": ("0,2", ("0", "0,2", "0,1,2,3"), "candidate",
                     "two-halves analogue offsets"),
    "tile_alpha": (1, (1, 10), "candidate", "Laplace smoothing count"),
    "survivors": (32, (8, 128), "candidate", "Betti survivor graph topN"),
    "edge_key_thr": (0, (-320, 320), "candidate", "survivor edge key>thr"),
    "b1_thr_mode": ("inner_median", ("inner_median",), "candidate",
                    "threshold from inner-validation only"),
    "margin_thr_mode": ("inner_median", ("inner_median",), "candidate",
                        "threshold from inner-validation only"),
    "gate320": (-320, (-320, -320), "default",
                "legacy scorer gate dim64, frozen"),
    "scorer_policy": ("legacy_11dot_9ham",
                      ("legacy_11dot_9ham", "tanimoto_rerank_candidate",
                       "soft_meteor_candidate", "tile_array_candidate"),
                      "default", "candidates labelled, never default"),
    "pore_votes": (6, (6, 6), "default", "Flagstaff 6-vote AND frozen"),
    "confidence_temp_milli": (0, (0, 32000), "candidate",
                              "0=calibrate inner-val; else fixed T"),
    "confidence_bins": (10, (5, 20), "candidate", "ECE reliability bins"),
    "jepa_lambda_milli": (500, (500, 500), "sealed",
                          "lambda0.5 candidate, seed4 NOT_RUN sealed"),
    "seed4_status": ("NOT_RUN_SEALED", ("NOT_RUN_SEALED",), "sealed",
                     "execution needs Cloud explicit word"),
    "train": (False, (False,), "sealed", "train=false HARD"),
    "model_pull": (False, (False,), "sealed", "model_pull=false HARD"),
}


class VariableViolation(RuntimeError):
    pass


def resolve_vars(overrides=None):
    """Validate overrides against registry; return full snapshot."""
    snap = {k: v[0] for k, v in REGISTRY.items()}
    for k, val in (overrides or {}).items():
        if k not in REGISTRY:
            raise VariableViolation(f"unknown inference variable {k!r}")
        default, allowed, label, _src = REGISTRY[k]
        if label == "sealed" and val != default:
            raise VariableViolation(
                f"{k} sealed at {default!r}; change needs Cloud word")
        if isinstance(allowed, tuple) and len(allowed) == 2 and \
                all(isinstance(x, int) for x in allowed) and \
                not isinstance(val, bool):
            if not isinstance(val, int) or not allowed[0] <= val <= allowed[1]:
                raise VariableViolation(
                    f"{k}={val!r} outside range {allowed}")
        elif val not in allowed:
            raise VariableViolation(f"{k}={val!r} not in {allowed}")
        snap[k] = val
    C.guard_flags()
    return snap


def snapshot_close(snap):
    return hashlib.sha256(json.dumps(
        snap, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()[:16]


def _record(seq, policy_id, detail, metrics, survivors, abstention, snap):
    rec = {"schema": "juniorllm-inference-run/1", "seq": seq,
           "source": "inference_ledger_pipeline135",
           "policy_id": policy_id,
           "query_shape": "corpus_pass_dim64_trit",
           "weights_state": "weights_absent",
           "track": "C_deterministic_labelled",
           "train": False, "model_pull": False,
           "abstention": abstention, "survivors": survivors,
           "metrics_milli": metrics, "detail": detail,
           "variables": snap, "variables_close": snapshot_close(snap),
           "candidate_never_default": True,
           "hardware_label": "x86_vm_watts_unmeasured",
           "audit_date": AUDIT_DATE, "evidence": "measured-here"}
    C.validate(rec)
    rec["close"] = hashlib.sha256(json.dumps(
        rec, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()[:16]
    return rec


def _softmax_conf(scores, pred, temp_milli):
    mx = max(scores.values())
    exps = {d: math.exp((s - mx) / temp_milli) for d, s in scores.items()}
    return exps[pred] / sum(exps.values())


def _reliability(pairs, bins):
    """pairs=(conf,pred,truth); returns ECE/Brier/logloss milli + bins."""
    n = len(pairs)
    buckets = [[] for _ in range(bins)]
    brier = logloss = conf_sum = ok = 0.0
    for conf, pred, truth in pairs:
        buckets[min(bins - 1, int(conf * bins))].append((conf, pred == truth))
        brier += (conf - (1.0 if pred == truth else 0.0)) ** 2
        logloss += -math.log(max(conf, 1e-12)) if pred == truth else \
            -math.log(max(1.0 - conf, 1e-12))
        conf_sum += conf; ok += pred == truth
    ece = 0.0; rows = []
    for i, b in enumerate(buckets):
        if not b:
            rows.append({"bin": i, "n": 0, "conf_milli": 0, "acc_milli": 0})
            continue
        mc = sum(c for c, _ in b) / len(b)
        ma = sum(1 for _, y in b if y) / len(b)
        ece += len(b) / n * abs(mc - ma)
        rows.append({"bin": i, "n": len(b),
                     "conf_milli": int(round(1000 * mc)),
                     "acc_milli": int(round(1000 * ma))})
    milli = lambda x: int(round(1000 * x))
    return {"n": n, "ece_milli": milli(ece), "brier_milli": milli(brier / n),
            "logloss_milli": milli(logloss / n),
            "mean_conf_milli": milli(conf_sum / n),
            "acc_milli": milli(ok / n), "bins": rows}


TEMP_GRID = (250, 500, 1000, 2000, 4000, 8000, 16000, 32000)


def run_pipeline(bench_root, overrides=None):
    snap = resolve_vars(overrides)
    if snap["tile_size"] != V.TILE or snap["tile_offsets"] != "0,2" or \
            snap["survivors"] != V.SURVIVORS:
        raise VariableViolation(
            "non-134 tile/survivor geometry is registry-controlled but "
            "not yet wired; refusing silent divergence from bench")
    rows, held, elig = C.load_canonical(bench_root)

    def inner(r):
        return int(hashlib.sha256(
            ("vault134-inner:" + r["sha256"]).encode()).hexdigest(),
            16) % 7 == 0
    itr = [r for r in elig if not inner(r)]
    iva = [r for r in elig if inner(r)]

    # calibration + gate thresholds: inner-validation ONLY
    va = V.VaultArray(itr)
    va_pairs_raw = []
    margins, b1s = [], []
    va_pool = [C.masks(r["i2s_hex"]) for r in itr]
    va_dom = [r["domain"] for r in itr]
    for r in iva:
        pred, margin, sc = va.predict(C.decode(r["i2s_hex"]))
        va_pairs_raw.append((sc, pred, r["domain"]))
        margins.append(margin)
        b1s.append(V.betti_survivors(C.masks(r["i2s_hex"]),
                                     va_pool, va_dom)["b1"])
    margins.sort(); b1s.sort()
    margin_thr, b1_thr = margins[len(margins) // 2], b1s[len(b1s) // 2]
    if snap["confidence_temp_milli"]:
        temp = snap["confidence_temp_milli"]; temp_source = "operator_fixed"
    else:
        scored = []
        for t in TEMP_GRID:
            rel = _reliability(
                [(_softmax_conf(sc, p, t), p, y) for sc, p, y in va_pairs_raw],
                snap["confidence_bins"])
            scored.append((rel["ece_milli"], rel["logloss_milli"], t))
        temp = min(scored)[2]; temp_source = "inner_validation_min_ece"
    snap = dict(snap, confidence_temp_milli=temp)

    # final fit train-eligible only; heldout measured once
    model = V.VaultArray(elig)
    pool = [C.masks(r["i2s_hex"]) for r in elig]
    pool_trits = [C.decode(r["i2s_hex"]) for r in elig]
    pool_dom = [r["domain"] for r in elig]
    pairs, pairs_raw_temp = [], []
    routed = routed_ok = abst_ok = 0
    routed_pairs = []
    for r in held:
        qt = C.decode(r["i2s_hex"]); qv = C.masks(r["i2s_hex"])
        pred, margin, sc = model.predict(qt)
        conf = _softmax_conf(sc, pred, temp)
        pairs.append((conf, pred, r["domain"]))
        pairs_raw_temp.append((_softmax_conf(sc, pred, 1000), pred,
                               r["domain"]))
        bt = V.betti_survivors(qv, pool, pool_dom)
        tan_top = max(bt["survivors"],
                      key=lambda i: C.tanimoto(qt, pool_trits[i]))
        votes = [bt["b0"] == 1, bt["b1"] >= b1_thr, margin >= margin_thr,
                 bt["legacy_top1_domain"] == pred,
                 pool_dom[tan_top] == pred,
                 bt["legacy_top1_key"] >= snap["gate320"]]
        if V.route(votes) == "routed":
            routed += 1; routed_ok += pred == r["domain"]
            routed_pairs.append((conf, pred, r["domain"]))
        else:
            abst_ok += pred == r["domain"]
    rel = _reliability(pairs, snap["confidence_bins"])
    rel_raw = _reliability(pairs_raw_temp, snap["confidence_bins"])
    rel_routed = _reliability(routed_pairs, snap["confidence_bins"]) \
        if routed_pairs else {"ece_milli": 0, "mean_conf_milli": 0,
                              "acc_milli": 0}
    milli = lambda a, b: int(round(1000 * a / b)) if b else 0
    summary = {
        "n_heldout": len(held), "n_train_eligible": len(elig),
        "inner_validation": len(iva),
        "confidence_temp_milli": temp, "temp_source": temp_source,
        "margin_thr_milli": margin_thr, "b1_thr": b1_thr,
        "tile_acc_milli": rel["acc_milli"],
        "calibrated": {k: rel[k] for k in
                       ("ece_milli", "brier_milli", "logloss_milli",
                        "mean_conf_milli")},
        "uncalibrated_t1000": {k: rel_raw[k] for k in
                               ("ece_milli", "brier_milli", "logloss_milli",
                                "mean_conf_milli")},
        "reliability_bins": rel["bins"],
        "routed_coverage_milli": milli(routed, len(held)),
        "routed_acc_milli": milli(routed_ok, routed),
        "routed_mean_conf_milli": rel_routed["mean_conf_milli"],
        "routed_ece_milli": rel_routed["ece_milli"],
        "abstain_fallback_acc_milli": milli(abst_ok, len(held) - routed),
        "variables": snap, "variables_close": snapshot_close(snap),
        "registry_size": len(REGISTRY),
    }
    records = [
        _record(1, "tile_confidence_calibrated_candidate",
                "softmax milli-log tile scores, temperature inner-val "
                "only, heldout reliability measured once never tuned",
                {"ece": rel["ece_milli"], "brier": rel["brier_milli"],
                 "logloss": rel["logloss_milli"],
                 "mean_conf": rel["mean_conf_milli"],
                 "acc": rel["acc_milli"],
                 "uncal_ece": rel_raw["ece_milli"]},
                len(elig), "weights_absent", snap),
        _record(2, "flagstaff6_pore_routing_candidate",
                "pore routing under full variable snapshot; abstain "
                "labelled fallback never silent",
                {"routed_coverage": summary["routed_coverage_milli"],
                 "routed_acc": summary["routed_acc_milli"],
                 "routed_mean_conf": rel_routed["mean_conf_milli"],
                 "abstain_fallback_acc":
                     summary["abstain_fallback_acc_milli"]},
                snap["pore_votes"], "abstain_labelled_fallback", snap),
        _record(3, "variable_registry_control",
                "all web3node inference variables registry-controlled; "
                "sealed lambda/seed4/train, candidates never defaults",
                {"registry_size": len(REGISTRY),
                 "confidence_temp_milli": temp,
                 "margin_thr_milli": margin_thr, "b1_thr": b1_thr},
                len(REGISTRY), "weights_absent", snap),
    ]
    seal = dict(summary)
    seal["record_closes"] = [r["close"] for r in records]
    close256 = hashlib.sha256(json.dumps(
        seal, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return records, summary, close256[:16], close256
