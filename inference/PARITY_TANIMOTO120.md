# parity_tanimoto120 — dual-parity Tanimoto proof, codified

Source: Cloud's ParityTanim-circmodelproof docx (2026-12-30),
injected into web3node inference as goldend parity_tanimoto120
(ecosystem110, goldend 490/490).

Verified by exhaustive bench (bench/parity_tanimoto120_bench.py):
- dim6 exhaustive 531,441 pairs: parity exact 531,441/531,441
  (J(-q,-r)=+J, J(q,-r)=-J); legacy key equivalence
  key = 20(a-d) - 9U exact 531,441/531,441; pure-distance identity
  D(q,r)-D(r,q) = 11(E_q-E_r) exact 531,441/531,441.
- Zero-non: disjoint example E_q=E_r=15, a=d=0 -> legacy key -270
  passes gate -320 (defect reproduced), Tanimoto J = 0 rejected.
- Zero-FN energy window: 48,000 seeded dim64 checks across gates
  1/4, 1/2, 3/4, 1/1: 0 FN violations, 0 cross-multiplication
  mismatches vs exact Fraction gate.
- AMIGA circumference contrast: C = pi*25 = 78.54 mils, eighth
  9.82, exits B/C/D/E = 10/20/29/39 mils — article float heuristic
  reproduced exactly, labelled contrast only, never in scoring path.
- Two-stage MemSys composition (stage120): trit scan top50 ->
  Tanimoto rerank @5 0.5315 > canonical 0.5209 (candidate).

M4 figures in the source doc (22.75 us top-8, 69.29x vs Python L0)
remain Cloud/M4-measured labels, not Phoenix-measured.
