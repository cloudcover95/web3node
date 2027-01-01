#!/usr/bin/env python3
# filepath: vault_array.py
# SPDX-License-Identifier: MIT
"""Vault-array web3node inference math 134 (candidate, never default).

Three-ways combination array building, codified from the vault
manifold read (Cloud 2026-12-31):
 (1) one repeated unit tiled -- dim64 trit vector as an array of
     identical 4-trit units (81 patterns/unit), two offset arrays
     (offset 0 and 2, the two-halves analogue), per-domain pattern
     counts fit on train-eligible ONLY, integer milli-log scoring;
 (2) shell topology integrity -- survivor graph (top32 legacy
     11dot-9ham neighbours, edge key>0) Betti readout b0 components,
     b1=E-V+b0 cycles; b0=1 is the connected-shell gate;
 (3) container gated routing -- Flagstaff-style 6-vote AND pore:
     b0=1, b1>=threshold, tile margin>=threshold, legacy top1 agrees,
     Tanimoto top1 agrees, gate-320 passes. All six -> routed;
     else abstain-labelled with tile prediction as labelled fallback,
     never silent.
Custody: corpus_ledger_feed133 rules imported (heldout788 eval-only
sha-verified, candidate6097/WikiText refused, seed4 sealed).
train=false HARD, weights_absent, Track C deterministic labelled,
goldend-osai-omega/1 rate0.05 loopback, trit-only no SVD,
watts_measured=false. Labels scorer cross-consistency, not ground
truth. Candidate only; adoption/default is Cloud's word.
"""
from __future__ import annotations
import collections, hashlib, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_ledger_feed as C  # noqa: E402

AUDIT_DATE = "2026-12-31"
TILE, OFFSETS, ALPHA = 4, (0, 2), 1
SURVIVORS, EDGE_THR = 32, 0
FLAGS = C.FLAGS


def _milli_log(num, den):
    return int(round(1000 * math.log(num / den)))


class VaultArray:
    """Repeated-unit tile array; fit on train-eligible records only."""

    def __init__(self, train_records):
        C.guard_flags()
        self.domains = sorted({r["domain"] for r in train_records})
        self.totals = collections.Counter(r["domain"]
                                          for r in train_records)
        self.starts = {o: list(range(o, 64 - TILE + 1, TILE))
                       for o in OFFSETS}
        counts = {d: {o: [collections.Counter() for _ in self.starts[o]]
                      for o in OFFSETS} for d in self.domains}
        for r in train_records:
            tr = C.decode(r["i2s_hex"])
            for o in OFFSETS:
                for si, s in enumerate(self.starts[o]):
                    counts[r["domain"]][o][si][tuple(tr[s:s + TILE])] += 1
        vocab = 3 ** TILE
        n = sum(self.totals.values())
        # integer milli-log tables: deterministic seal, no float scores
        self.prior = {d: _milli_log(self.totals[d], n)
                      for d in self.domains}
        self.table = {}
        for d in self.domains:
            den = self.totals[d] + ALPHA * vocab
            self.table[d] = {
                o: [{pat: _milli_log(c + ALPHA, den)
                     for pat, c in counts[d][o][si].items()}
                    for si in range(len(self.starts[o]))]
                for o in OFFSETS}
            self.miss = _milli_log(ALPHA, den)

    def scores(self, trits):
        out = {}
        for d in self.domains:
            s = self.prior[d]
            for o in OFFSETS:
                for si, st in enumerate(self.starts[o]):
                    s += self.table[d][o][si].get(
                        tuple(trits[st:st + TILE]), self.miss)
            out[d] = s
        return out

    def predict(self, trits):
        sc = self.scores(trits)
        ranked = sorted(sc.items(), key=lambda kv: (-kv[1], kv[0]))
        return ranked[0][0], ranked[0][1] - ranked[1][1], sc


def betti_survivors(query_masks, pool_masks, pool_domains):
    """Shell topology of the survivor graph; returns readout dict."""
    ranked = sorted(range(len(pool_masks)),
                    key=lambda i: (C.key(query_masks, pool_masks[i]), -i),
                    reverse=True)
    surv = ranked[:SURVIVORS]
    parent = list(range(SURVIVORS))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    edges = 0
    for a in range(SURVIVORS):
        for b in range(a + 1, SURVIVORS):
            if C.key(pool_masks[surv[a]], pool_masks[surv[b]]) > EDGE_THR:
                edges += 1
                parent[find(a)] = find(b)
    b0 = len({find(i) for i in range(SURVIVORS)})
    return {"survivors": surv, "edges": edges, "b0": b0,
            "b1": edges - SURVIVORS + b0,
            "legacy_top1_domain": pool_domains[surv[0]],
            "legacy_top1_key": C.key(query_masks, pool_masks[surv[0]])}


def route(votes):
    """6-vote AND pore; abstention labelled, fallback never silent."""
    if len(votes) != 6:
        raise ValueError("Flagstaff pore needs exactly 6 votes")
    return "routed" if all(votes) else "abstain_labelled_fallback"


def evaluate(bench_root):
    """Inner split selects gate thresholds; heldout788 evaluated once."""
    rows, held, elig = C.load_canonical(bench_root)

    def inner(r):
        return int(hashlib.sha256(
            ("vault134-inner:" + r["sha256"]).encode()).hexdigest(),
            16) % 7 == 0

    itr = [r for r in elig if inner(r) is False]
    iva = [r for r in elig if inner(r)]
    # thresholds from inner-validation only (heldout never tuned on)
    va_model = VaultArray(itr)
    va_pool = [C.masks(r["i2s_hex"]) for r in itr]
    va_dom = [r["domain"] for r in itr]
    margins, b1s = [], []
    for r in iva:
        _, m, _ = va_model.predict(C.decode(r["i2s_hex"]))
        margins.append(m)
        b1s.append(betti_survivors(C.masks(r["i2s_hex"]),
                                   va_pool, va_dom)["b1"])
    margins.sort(); b1s.sort()
    margin_thr = margins[len(margins) // 2]
    b1_thr = b1s[len(b1s) // 2]

    model = VaultArray(elig)
    pool = [C.masks(r["i2s_hex"]) for r in elig]
    pool_trits = [C.decode(r["i2s_hex"]) for r in elig]
    pool_dom = [r["domain"] for r in elig]
    domains = model.domains
    cent = {d: [sum(pool_trits[i][j] for i in range(len(elig))
                    if pool_dom[i] == d) / pool_dom.count(d)
                for j in range(64)] for d in domains}

    n = tile_ok = soft_ok = routed = routed_ok = abst_ok = 0
    b0_one = b0_one_top1_ok = frag_top1_ok = frag = 0
    per_dom = collections.Counter(); per_dom_ok = collections.Counter()
    for r in held:
        qt = C.decode(r["i2s_hex"]); qv = C.masks(r["i2s_hex"])
        qd = r["domain"]; n += 1
        pred, margin, _ = model.predict(qt)
        tile_ok += pred == qd
        per_dom[qd] += 1; per_dom_ok[qd] += pred == qd
        soft = max(domains, key=lambda d: sum(qt[j] * cent[d][j]
                                              for j in range(64)))
        soft_ok += soft == qd
        bt = betti_survivors(qv, pool, pool_dom)
        if bt["b0"] == 1:
            b0_one += 1
            b0_one_top1_ok += bt["legacy_top1_domain"] == qd
        else:
            frag += 1
            frag_top1_ok += bt["legacy_top1_domain"] == qd
        tan_top = max(bt["survivors"],
                      key=lambda i: C.tanimoto(qt, pool_trits[i]))
        votes = [bt["b0"] == 1, bt["b1"] >= b1_thr, margin >= margin_thr,
                 bt["legacy_top1_domain"] == pred,
                 pool_dom[tan_top] == pred,
                 bt["legacy_top1_key"] >= -320]
        if route(votes) == "routed":
            routed += 1; routed_ok += pred == qd
        else:
            abst_ok += pred == qd
    milli = lambda a, b: int(round(1000 * a / b)) if b else 0
    summary = {
        "n_heldout": n, "n_train_eligible": len(elig),
        "inner_validation": len(iva),
        "margin_thr_milli": margin_thr, "b1_thr": b1_thr,
        "tile_array_acc_milli": milli(tile_ok, n),
        "soft_meteor_baseline_milli": milli(soft_ok, n),
        "b0_one_coverage_milli": milli(b0_one, n),
        "b0_one_legacy_top1_milli": milli(b0_one_top1_ok, b0_one),
        "fragmented_legacy_top1_milli": milli(frag_top1_ok, frag),
        "routed_coverage_milli": milli(routed, n),
        "routed_acc_milli": milli(routed_ok, routed),
        "abstain_fallback_acc_milli": milli(abst_ok, n - routed),
        "per_domain_heldout": dict(sorted(per_dom.items())),
        "per_domain_tile_ok": dict(sorted(per_dom_ok.items())),
    }
    records = [
        C.record(1, "vault_array134", "tile4_offset02_array_candidate",
                 "repeated 4-trit unit tiled, offsets 0+2, integer "
                 "milli-log, fit train-eligible only eval heldout788; "
                 "candidate never default",
                 {"tile_array_acc": summary["tile_array_acc_milli"],
                  "soft_meteor_baseline":
                      summary["soft_meteor_baseline_milli"]},
                 len(elig), "weights_absent"),
        C.record(2, "vault_array134", "betti_shell_gate_candidate",
                 "survivor graph top32 edge key>0; b0=1 connected "
                 "shell vs fragmented legacy top1",
                 {"b0_one_coverage": summary["b0_one_coverage_milli"],
                  "b0_one_top1": summary["b0_one_legacy_top1_milli"],
                  "fragmented_top1":
                      summary["fragmented_legacy_top1_milli"]},
                 SURVIVORS, "weights_absent"),
        C.record(3, "vault_array134", "flagstaff6_pore_routing_candidate",
                 "6-vote AND pore, thresholds inner-validation only; "
                 "abstain labelled fallback never silent",
                 {"routed_coverage": summary["routed_coverage_milli"],
                  "routed_acc": summary["routed_acc_milli"],
                  "abstain_fallback_acc":
                      summary["abstain_fallback_acc_milli"]},
                 6, "abstain_labelled_fallback"),
    ]
    seal = {k: v for k, v in summary.items()}
    seal["record_closes"] = [r["close"] for r in records]
    close = hashlib.sha256(json.dumps(
        seal, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return records, summary, close[:16], close
