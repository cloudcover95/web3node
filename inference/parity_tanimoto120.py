# SPDX-License-Identifier: MIT
"""parity_tanimoto120: dual-parity signed-ternary Tanimoto proof,
codified from Cloud's ParityTanim-circmodelproof docx (2026-12-30).

Injects into web3node inference the verified proof surface:
  counts(q, r) -> (a, d, E_q, E_r, U) exact integers from bit-planes;
  J(q, r) = (a - d) / U as an exact Fraction in [-1, 1];
  parity: J(-q, -r) = +J, J(q, -r) = -J (lossless polarity);
  zero-non: a = d = 0 -> J = 0, never passes a positive gate;
  zero-FN energy window: |J| >= p/q only if
    ceil(p/q * E_q) <= E_r <= floor(q/p * E_q);
  exact gate by integer cross-multiplication, zero floats;
  legacy key equivalence key = 20(a - d) - 9U and its two defects
  (single-flip parity break, disjoint false positive at gate -320).
AMIGA circumference/via numbers are the article's float heuristic,
reproduced in the bench as labelled contrast only -- never in the
scoring path. Protocol goldend-osai-omega/1 rate0.05 loopback,
flags false, JUNIOR_SVD=0, trit-only.
"""
from __future__ import annotations
from fractions import Fraction

PROTOCOL = "goldend-osai-omega/1"
GATE = -320

def counts(q, r):
    if len(q) != len(r):
        raise ValueError("axis contract: dim mismatch")
    a = d = eq = er = 0
    for x, y in zip(q, r):
        if x: eq += 1
        if y: er += 1
        if x and y:
            if x == y: a += 1
            else: d += 1
    return a, d, eq, er, eq + er - a - d

def tanimoto(q, r) -> Fraction:
    a, d, eq, er, u = counts(q, r)
    if u == 0:
        return Fraction(0, 1)
    return Fraction(a - d, u)

def gate_pass(q, r, p, qn):
    """Exact zero-float gate |J| >= p/qn via cross-multiplication."""
    a, d, eq, er, u = counts(q, r)
    return qn * abs(a - d) >= p * u

def energy_window(eq, p, qn):
    """Zero-FN window for E_r given E_q and rational gate p/qn."""
    lo = -(-p * eq // qn)          # ceil(p*eq/qn)
    hi = (qn * eq) // p            # floor(qn*eq/p)
    return lo, hi

def legacy_key(q, r):
    dot = sum(x * y for x, y in zip(q, r))
    ham = sum(abs(x - y) for x, y in zip(q, r))
    return 11 * dot - 9 * ham

def legacy_key_from_counts(q, r):
    a, d, eq, er, u = counts(q, r)
    return 20 * (a - d) - 9 * u

def pure_distance(q, r):
    """Pack77 pure distance D = 11*E_q - 2*key (doc identity)."""
    a, d, eq, er, u = counts(q, r)
    return 11 * eq - 2 * legacy_key_from_counts(q, r)
