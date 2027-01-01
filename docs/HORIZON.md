# horizon — event horizons across black boxes

MIT. Single file `horizon.py`, stdlib only, no I/O.
Copy it anywhere; it runs alone, beside `boxes.py`
and `pulse_opt.py`, importing neither.

    python3 horizon.py
    python3 -m unittest test_horizon

One boundary vocabulary for every web3node box —
glass, vault, coral, mem, rain, horizon, pulse:

- `singularity_abstain` — no present plane / `r <= 0`
- `inside_horizon` — best below gate-320 / `r < r_s`
- `horizon_tie_held` — best at gate, margin0 tie,
  or `r == r_s`
- `photon_sphere` — etched inside the margin band,
  or `r == 1.5 r_s`
- `accretion` — etched, margin clear, pore vote
  incomplete / `r < 3 r_s` (ISCO)
- `escaped` — etched, vote complete / `r >= 3 r_s`

Physics is labelled analogue only: an event horizon
belongs to a black hole (`r_s = 2m`, black_hole117
units). Pulsar and nova have surfaces and no
horizon; pulse records align by gate/margin/vote
only. Box accretion/escaped are vote-state
analogues, not radii. Redshift analogue abstains
inside and at the tie, capped at `horizon_mz`,
never inf.

Alignment never flips a box decision — it is carried
verbatim, class derived beside it, held stays held.
Class counts sum to the denominator, abstentions in
it. Split or gate mismatch, unknown kind/decision,
personal keys, float/bool input: refused.

Bounds: codified arithmetic, no accuracy claim;
custody overlap185/split198 unchanged.
`JUNIOR_SVD=0`, flags false sealed, `train=false`,
weights absent. AS IS, not responsible.
