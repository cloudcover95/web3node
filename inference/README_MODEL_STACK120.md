# MODEL_STACK120 — required model components, benched + optimized
Components (goldend canonical, ecosystem 122, suite 527/527):
tokenizer/vocab/parser (byte vocab 259, roundtrip exact
incl. unicode), RoPE rotary embeddings (norm error 0.0,
relative-position error 0.0 at dim64), BitNet 1.58 ternary
projection (junior_absmean weights, absmax activations),
4-bit nibble trit packing (2 trits/nibble, gaia codes,
roundtrip exact at n=5445 dense + sparse; norm scale rides
the block header), residual + bypass pipes (guard strand
can never be bypassed).
Bench (x86 VM, Python stdlib, labelled — not M4):
pack_nib 5445 trits 1,147us -> 412us (81-entry table, 2.78x);
projection 32x64 one-shot 4,621us vs pre-quantized rows
128us (36x; quantize_rows is one-time 4,582us; parity 0.0).
forward() = tokenize -> hashed trit embed -> RoPE ->
projection -> norm/gate -> residual.
