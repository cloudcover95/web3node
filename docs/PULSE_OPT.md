# pulse opt — mask-native, no bool hot path

MIT. Single file `pulse_opt.py`, stdlib only, no I/O.
Copy it anywhere; it runs alone. No import of
`pulse.py` / `pulse_infer.py` / `pulse_box.py`.

    python3 pulse_opt.py
    python3 -m unittest test_pulse_opt

Bool is not optimal on Metal: a bool array is a
byte per element, unpacked, branchy. A uint32/uint64
mask is one register; AND/OR/popcount work the whole
vector at once. Pulse230 already had pos/neg masks
but kept bool dicts (votes, flags), deepcopy per
call, a 64 x planes fold loop and a per-trit pack
loop. Stage231 removes all of that, same iterative
shape as opt220/opt222:

- `vote_mask` 6 bits; pore allow = mask == 63
- `state_mask` in_beam/glitch/ignite/held/recurrent/
  burst/abstain/pore bits
- `flag_mask` = 0; flag names expanded only in the
  sealed record
- decision as int code, name at the boundary
- state as immutable int tuples; `clone()` shallow
  fork, zero deepcopy
- `prepare()` validates rows once; `infer_masks` /
  `infer_batch` reuse; `summary_masks()` ints only,
  no dicts/pack/seal, `close=None`, not a record
- column fold bit-sliced counters, integer ops only
- pack via nibble table, 16 lookups; Gaia I2_S
  `0x24` internal, MS `0x49` export-labelled
- variables resolved once, cached snapshot + close

Booleans exist only at the record boundary, expanded
from masks, so the sealed
`juniorllm-inference-run/1` record and box envelope
are byte-identical to pulse230 — including its
tie-break: tied best plane is alphabetical-last.
Bench close `c18ddb3beb01d1e9`, box close
`eefe1883abc191ea`, parity tested.

Measured here (host Python, synthetic, best of 5,
unsealed; watts/Metal unmeasured): bench400
0.1184s -> 0.0761s, box400 0.4054s -> 0.2232s,
batch400 prepared rows full 0.0302s -> summary
0.0048s. Seal JSON dominates the full path.

Metal rung candidate, not wired: uint64 pos/neg +
uint32 vote/state/present masks + popcount scorer,
probe `skip_absent`, native only after bit-exact
parity vs this Python oracle.

Physics `analogue_only`: pulsar/nova surfaces, no
event horizon; horizon is black-hole `r_s=2m`. No
sky data, no accuracy claim. Scorer `11*dot-9*ham`,
gate-320 tie photon-held, pore candidate deny=held
not wired. `JUNIOR_SVD=0`, flags false sealed,
`train=false`, weights absent. AS IS, not
responsible.
