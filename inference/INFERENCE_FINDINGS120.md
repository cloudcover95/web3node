# INFERENCE_FINDINGS120 — web3node inference test bench findings
Compiled 2026-12-30 by Phoenix from bench data on this VM, the
Antigravity session context relayed by Cloud, and Cloud-run M4
data. Every figure carries its source label. Nothing here is a
silent default; candidates are marked candidate.

## 1. web3node inference slices (all on web3node main)
| slice | commit | bench result |
|---|---|---|
| rain_mesh117 | 29d032ca | sign trit != q_mark magnitude; gate-320 etched146/photon8/passed7; acc 0.5068 @ coverage 0.9068 on corpus5445; margin-0 ties photon-held, never etched |
| black_hole117 | 29d032ca | paper-only labelled analogues (r_s/photon sphere/ISCO/redshift-abstain); classes conserve |
| omni_legacy117 | 29d032ca | robust-Z (MAD), bounded AR2, exact ProfitOracle consensus; gravity_well/mesh_fold are LABELLED analogues (v134 originals absent) |
| parity_tanimoto120 | 06f9fc28 | proof claims exhaustive: dim6 all 531,441 pairs parity exact; legacy key = 20(a-d) - 9U exact; pure-distance identity D(q,r)-D(r,q) = 11(E_q-E_r) exact; disjoint counterexample E=15/15 key -270 passes gate-320 (legacy defect reproduced), J=0 rejected; zero-FN window 48,000 seeded dim64 checks, 0 violations |
| stellation_blockbox120 | 8002d48a | stellation view keys + majority fold; block-box 256-trit per-block argmin (i2s/base243/bitcos/csr cost models); roundtrip exact n in {1,255,256,5000,5445}; dense blocks base243 1.625 bpw; sparse seeded 2.0 bpw csr/bitcos winners |
| sceneforge_rails120 | 030adcf0 | web3node events -> StoneField96 -> SceneForge filter; trit+scale parity vs goldend filter_parity 5/5 seeded fields exact; seeded receipt coverage 0.9792, active 66, LOD+1 mesh 384, mesh_hash d3c16c5fbe0553a4, gate accept |

## 2. Cross-cutting bench data (Phoenix-measured, x86 VM)
- MemSys two-stage: trit scan top-50 -> Tanimoto rerank @5
  0.5315 vs canonical 0.5209 (+0.0106) on corpus5445 stride-17
  LOO (321 queries). CANDIDATE — needs held-out confirmation;
  Tanimoto lane orders below sym at model scale (0.5115 < 0.5154
  < 0.5346), not a quality default.
- Circumference rerank 0.4798: FALSIFIED as rerank; viewport
  diagnostic only.
- Embedding storage at 4B config: FP16 201,326,592B vs I2_S
  25,165,824B = exactly 8x; base243 ~20,132,659B.
- Quant monitor (quant_monitor120): tensor stdlib deterministic,
  goldend junior_absmean parity exact on scale AND trits after
  the winsor-p95 fix; gaia vector 0x24, MS 0x49 labelled.
- juniorctl120 (goldend, ecosystem111): live juniorctl
  pack_i2s_hex is MS map mislabelled I2_S; gaia cross-decode
  flips 23 trit signs; fix candidate translate at boundary,
  byte-exact 6/6. Adoption is Cloud's call.

## 3. Antigravity context (reported, NOT Phoenix-measured)
Source: Antigravity session on Cloud's M4, quota-cut mid-work
(individual quota, ~147h reset at first report). Treated as
reported context, reconciled in CROSS_REPORT_ANTIGRAVITY120:
- goldend gate 144 tests, Tanimoto M4 median 23.708us: their
  figures, unverified here.
- Their open items: JuniorHome L1 scan_raw/return_hits=False fix
  (testbench only, not on GitHub main), C11 dual_parity_dim64 in
  JuniorHome-live tree (not verified on main), SwiftApp SwiftUI
  package (not landed), JuniorDeck full publication (repo still
  spec-only d9f4192), JuniorJEPA residual-fork port (mid-flight,
  NOT the goldend formation JEPA line — do not conflate).
- Drive was never connected in Antigravity; Drive context in
  this report comes from the Phoenix-side connector.

## 4. Model training so far — the ~1B question, honestly
No 1B-parameter training run has been measured anywhere in this
ecosystem. What exists:
- STE ternary small model: 856,160 params, ppl 1042 -> 181.45,
  398.7 tok/s CPU (Phoenix-measured 2026-12-27). This is the
  largest COMPLETED training measurement.
- 3.322B CPU NumPy attempt: unreachable (recorded, not retried).
- Scaling table (THEORETICAL, from the internalized flip model):
  6M 0.0029GiB 37,994 tok/s BW-ceiling; 4B 1.032GiB 108 tok/s;
  12B 3.486GiB 32 tok/s; 24B+ 6.674GiB 16.8 tok/s. The wall is
  GOPS, not residency. A 1B model interpolates to roughly
  0.26GiB resident and a few hundred tok/s theoretical — an
  interpolation, NOT a measurement, and it is labelled as such
  wherever it appears.
- JEPA formation (not LM training): lambda0.5 strict two seeds
  (ppl 42.53 / 43.14, SIGReg -27.1% / -29.2%); MathForge masked
  acc 0.7232 base, 0.8101 at scale115 (data-scale +0.0641 is the
  measured win); Land/Sea held-out cos 0.8145 / 0.8140.
- Training data state: WikiText shard0 duplicated in Drive,
  shard1 MISSING (900,675 rows, 35.3% empty in shard0) — no
  full-corpus training claim can be made until shard1 is
  resolved. train=false flag stands.
- JuniorLLM overlay: absent (slot=None). The Trit-3B schematic
  is a blueprint; its footprint/latency figures are claims.

## 5. Protocol invariants on every figure above
goldend-osai-omega/1, rate 0.05, loopback only, JUNIOR_SVD=0,
flags mint/socket/fetch/model_pull/ue5_launch/ml_kem/train all
false, gate -320, ham_L1 canonical, watts unmeasured (x86 VM).

## 6. Appendix 2026-12-30 02:10 EST — corpus inclusion audit
Asked by Cloud: is all current corpus data included? Checked
against pack119's actual archive listing (791 entries):
- Included: corpus manifest.json, index_manifest.json,
  corpus119_delta.jsonl (+183 candidate records, 760,865B),
  corpus benches and results.
- NOT included: bench/corpus/corpus.jsonl — the canonical 5,445
  records themselves (16,103,682B) — and corpus117_delta.jsonl
  (2,117,787B). The builder extras named only manifests and the
  119 delta. Same omission in packs 116, 117, 118: no recent
  pack was self-contained for corpus reconstruction.
- Fix (Cloud-approved 02:10 EST): builder extras now include
  corpus.jsonl + corpus117_delta.jsonl. Pack120 will be the
  first self-contained corpus pack (canonical + both deltas +
  manifests). Pack119 was NOT rebuilt — its close 7d3188c2d017928f
  is chained and Drive-verified; amending would fork the chain.

## 7. Training cycle 2026-12-30 (train-4b lane, seed set 3)
JEPA lambda robustness, pre-registered third seed set (seeds
jepa 211+r / ste 221+r / eval rng205, head seed7 labelled).
Protocol: 12 rounds x (JEPA300 + STE40) = 480 STE steps/arm,
245,760 tokens/arm, 426,624 params, continuous cosine,
persistent AdamW, elapsed 1,230.3s rc0 on the bench VM
(x86, labelled; STE chunks ~386-551 tok/s — NOT a 4B
projection).
- const lambda0.5: val ppl 51.87 -> 44.40; JEPA cos 0.5886;
  SIGReg 0.102744; persistence 0.5340; checkpoint best
  1,711,464B sha256 ea93bf7e99f42e0a...
- control lambda0: val ppl 51.87 -> 44.55; cos 0.5962;
  SIGReg 0.136115; ckpt sha256 7c6c675da9706148...
- Verdict: SIGReg -24.5% vs control (seed1 -27.1%, seed2
  -29.2%); cos -0.0076, inside the -0.01 strict bound;
  ppl -0.15; strict=True, tradeoff=True. Strict rule now
  holds 3/3 seed sets. STILL candidate — no silent default
  flip; adoption is Cloud's call, now at n=3.
- Checkpoint seal: close d9ea61c21ed39cf2, close_256
  d9ea61c21ed39cf2a0a0e2e5e9186e971d7608116c70ff0ef34b6
  bd59299f3ea, prev pack119 close 7d3188c2d017928f.
- Corpus held canonical: train 5,162,415 / val 293,965
  tokens (ports/tok BPE1024), 5,445 records. corpus117 and
  corpus119 delta candidates NOT adopted into training
  (candidate6097 full@5 0.5148 < canonical 0.5209).
- JEPA synthetic cycle (bench/results/jepa_train.jsonl,
  +2 rows, synthetic labelled): cos 0.0375 -> 0.4901,
  sigreg_pred 0.067861 (target 0.008075, collapsed 0.18813,
  isotropic 0.005), two-stage recall@5 0.925, predictor
  BITCOS 1.5742 bpw / 51B vs fp16 512B.
- Scaling label unchanged: small-config measured only;
  4B TQ2_0 budget 3.322B params / 1.032 GiB theoretical;
  GOPS wall not residency; watts_measured=false.
- Guard note: bench/pack_delivery_guard.py still parses
  highest pack as 118 — the pack119 ledger entry uses an
  alternate schema (pack as filename string). The ledger
  itself records pack119 Drive-verified (2,108,344B, MD5
  e420ef58a48c10bd201b1d2f39f3f0cd, close 7d3188c2d017928f);
  guard rc0/ok=true. Parsing gap is pack-chain lane scope.
