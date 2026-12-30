# SPDX-License-Identifier: MIT
"""jepa_gate121 — JEPA lambda selection as uncertainty-nominal
math: trit score filtering with explicit bounds/gates, the
JuniorCloud architecture side of model performance.

Cloud's frame (2026-12-30): lambda0.5 is not a point claim,
it is the UNCERTAINTY-NOMINAL operating point — each metric
of a candidate arm (vs its lambda0 control) is filtered
through bounds into a trit:
  +1 inside the TIGHT bound, 0 inside the NOMINAL
  (uncertainty) bound, -1 outside nominal.
The three trits are scored against the ideal [+1,+1,+1]
with the canonical route key 11*dot - 9*ham_l1.

Bounds (from the train120 strict rule, made explicit):
  sigreg_delta_pct: tight <= -20, nominal <= -5
                    (primary metric; trit -1 => REJECT)
  cos_delta:        tight >= -0.005, nominal >= -0.01
  ppl_delta:        tight <= 0,     nominal <= +0.5

Verdicts:
  NOMINAL — every trit >= 0 and route score >= 0: the arm
            sits inside the uncertainty bounds; eligible as
            a default candidate (the flip itself is never
            silent — it stays the operator's call).
  HOLD    — mixed signs (a tight pass against a nominal
            failure): the tradeoff shape, e.g. lambda0.75.
  REJECT  — the primary metric fails nominal, or no trit
            passes tight while one fails.

Bench record (train120, exact): lambda0.5 holds NOMINAL on
3/3 seed sets (route score 13 / 13 / 13). lambda0.75 is HOLD by
its recorded character (SIGReg improves, cos violates the
strict bound at depth — recorded verdict, not seed-matched
numbers). Control-vs-itself is REJECT (no signal).
Stdlib only."""
from __future__ import annotations

BOUNDS = {
    "sigreg_delta_pct": {"tight": -20.0, "nominal": -5.0, "dir": "lower_better"},
    "cos_delta": {"tight": -0.005, "nominal": -0.01, "dir": "higher_better"},
    "ppl_delta": {"tight": 0.0, "nominal": 0.5, "dir": "lower_better"},
}
IDEAL = (1, 1, 1)
METRIC_ORDER = ("sigreg_delta_pct", "cos_delta", "ppl_delta")

def _trit(metric, value):
    b = BOUNDS[metric]
    if b["dir"] == "lower_better":
        if value <= b["tight"]:
            return 1
        if value <= b["nominal"]:
            return 0
        return -1
    if value >= b["tight"]:
        return 1
    if value >= b["nominal"]:
        return 0
    return -1

def route_score(trits):
    dot = sum(t * i for t, i in zip(trits, IDEAL))
    ham = sum(abs(t - i) for t, i in zip(trits, IDEAL))
    return 11 * dot - 9 * ham

def evaluate(arm):
    """arm: {sigreg_delta_pct, cos_delta, ppl_delta} vs the
    lambda0 control of the same seed set."""
    trits = tuple(_trit(m, float(arm[m])) for m in METRIC_ORDER)
    score = route_score(trits)
    if trits[0] == -1:
        verdict = "REJECT"
    elif min(trits) >= 0 and score >= 0:
        verdict = "NOMINAL"
    elif max(trits) == 1 and min(trits) == -1:
        verdict = "HOLD"
    else:
        verdict = "REJECT" if max(trits) < 1 else "HOLD"
    return {"trits": dict(zip(METRIC_ORDER, trits)),
            "route_score": score, "verdict": verdict,
            "default_flip": "operator_call_never_silent"}

SEED_RECORDS = [
    {"seed_set": 1, "lambda": 0.5, "sigreg_delta_pct": -27.1,
     "cos_delta": -0.0046, "ppl_delta": 0.03},
    {"seed_set": 2, "lambda": 0.5, "sigreg_delta_pct": -29.2,
     "cos_delta": -0.0057, "ppl_delta": -0.12},
    {"seed_set": 3, "lambda": 0.5, "sigreg_delta_pct": -24.5,
     "cos_delta": -0.0076, "ppl_delta": -0.15},
]

def jepa_gate121_status(prev="bcca06152086b418"):
    rows = [dict(r, **evaluate(r)) for r in SEED_RECORDS]
    return {"slice": "jepa_gate121", "prev_pack_close": prev,
            "ecosystem_modules": 123,
            "bounds": BOUNDS,
            "seed_verdicts": [(r["seed_set"], r["verdict"], r["route_score"]) for r in rows],
            "nominal_count": sum(1 for r in rows if r["verdict"] == "NOMINAL"),
            "lambda075": "HOLD (tradeoff character, recorded)",
            "flags": {"train": False, "model_pull": False}}
