# OPT — web3node glass inference, optimized

`glass_opt.py`, MIT, stdlib, pure, no I/O. Candidate,
never default; staged for web3node beside `glass_infer.py`
(stage221) on Cloud's word. Same JuniorCloud architecture:
web3node slot13, goldend slot28 protocol consumed never
forked, registry 28/22, planes os/vault/notes/media/cad/
stock, Descartes 4x4x4, bitplane pos/neg, 768 addresses,
absent null never zero, scorer `11*dot-9*ham` gate-320
tie photon-held, pore candidate 6-vote deny=held not wired.

Record byte-identical to stage221 (`juniorllm-inference-
run/1`, source `web3_glass221`): golden closes in tests,
bench close `5b16ee73b1e030e0` both modes, random parity
500/500 exact incl. close_256 measured here. Optimizations:
score identity `11|A|-29|O|-9|Z|` (agree/oppose/one-zero
masks once per plane, decomposition 3 popcounts/group),
query reflect transforms once (invert fold derived),
column fold bit-sliced counters, Morton Gaia I2_S pack/
unpack (0x24 internal, MS 0x49 export-labelled),
`prepare()` validate-once + `infer_masks`/`infer_batch`
reuse, `summary_masks()` screening path (decision parity,
`close=None`, not a record), pre-sorted seal, variables
seal cached. `prepare_masks(pack=False)` is summary-only;
`infer_masks` refuses it labelled. No row dict there, so
no `i2s_hex_ms` tamper check — record parity still holds.

Measured here, host Python synthetic best-of-5, timings
never sealed, watts unmeasured: bench400 stage221 0.2293s
vs full 0.1021s (2.24x) vs summary 0.0171s (13.38x);
batch400 same rows 0.2712s vs full 0.1069s (2.54x) vs
summary 0.0098s (27.74x); one-infer peak tracemalloc
33304B vs 28153B, summary 1932B.

Open source: MIT SPDX, zero deps/CDN/Docker/socket/
account. Clone/run/test: `python3 glass_opt.py`,
`python3 -m unittest test_glass_opt`. Apache/noncommercial
culled, GPL operator-separate (none here). C11 scorer-
popcount rung only after bit-exact parity vs this Python
oracle + capability probe, absent=`skip_absent`.

Synthetic only, no accuracy claim; heldout custody
overlap185/split198 unchanged, weights absent, train=false,
JUNIOR_SVD=0, flags false sealed, analogue_only, no
laser/etch hardware. AS IS, not responsible.
