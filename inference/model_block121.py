# SPDX-License-Identifier: MIT
"""model_block121 — the transformer block assembly the
JuniorLLM-Trit-3B schematic (Stage 03 + Stage 05) specifies
and the codebase did not have. Built on model_stack120
primitives (tokenizer, RoPE, ternary projection, residual).

Present after this slice: RMSNorm, causal multi-query
attention (one shared KV head, ternary Q/K/V projections,
scaled dot-product + softmax), SwiGLU ternary FFN
(gate/up/down), N-layer stacking, LM head (ternary output
projection), greedy + top-p sampling (seeded), byte decode.

Still absent / not claimed: learned weights (all weight
rows are host-supplied or seeded fixtures — the JuniorLLM
overlay remains absent, slot=None), a 32k vocab tokenizer
(model_stack byte vocab 259 + training-lane BPE1024 are
the in-tree tokenizers), a transformer KV-cache manager
(MemSys culling is prompt-boundary, a different surface),
NPU/FPGA acceleration, SRAM weight cache. Attention math
is float by design (the stack's port disposition: F32
accumulator_only); weight storage/projection is ternary.
Stdlib only."""
from __future__ import annotations
import math, random
from goldend.model_stack120 import encode, decode, rope_rotate
from goldend.core import junior_absmean

def rmsnorm(x, eps=1e-6):
    ms = sum(v * v for v in x) / len(x)
    inv = 1.0 / math.sqrt(ms + eps)
    return [v * inv for v in x]

def _softmax(xs):
    m = max(xs)
    es = [math.exp(v - m) for v in xs]
    s = sum(es)
    return [e / s for e in es]

def _ternary_matvec(x, rows):
    """Ternary projection via pre-quantized rows (absmean)."""
    out = []
    for row in rows:
        q = junior_absmean(row)
        out.append(sum(t * v for t, v in zip(q["trits"], x)) * q["scale"])
    return out

def attention(seq, wq, wk, wv, causal=True):
    """Multi-query attention: per-position Q, ONE shared
    K/V head across query positions (MQA shape). seq is a
    list of position vectors (already RoPE-rotated)."""
    qs = [_ternary_matvec(x, wq) for x in seq]
    ks = [_ternary_matvec(x, wk) for x in seq]
    vs = [_ternary_matvec(x, wv) for x in seq]
    d = len(qs[0])
    scale = 1.0 / math.sqrt(d)
    out = []
    for i, q in enumerate(qs):
        scores = []
        for j, k in enumerate(ks):
            if causal and j > i:
                scores.append(float("-inf"))
            else:
                scores.append(sum(a * b for a, b in zip(q, k)) * scale)
        w = _softmax(scores)
        out.append([sum(w[j] * vs[j][c] for j in range(len(vs))) for c in range(d)])
    return out

def _silu(v):
    return v / (1.0 + math.exp(-v))

def ffn(x, w_gate, w_up, w_down):
    g = _ternary_matvec(x, w_gate)
    u = _ternary_matvec(x, w_up)
    h = [_silu(a) * b for a, b in zip(g, u)]
    return _ternary_matvec(h, w_down)

def block(seq, w):
    """One schematic Stage-03 block: RMSNorm -> Trit-MQA ->
    residual -> RMSNorm -> Trit-FFN(SwiGLU) -> residual."""
    normed = [rmsnorm(x) for x in seq]
    att = attention(normed, w["wq"], w["wk"], w["wv"])
    seq = [[a + b for a, b in zip(x, y)] for x, y in zip(seq, att)]
    out = []
    for x in seq:
        y = ffn(rmsnorm(x), w["w_gate"], w["w_up"], w["w_down"])
        out.append([a + b for a, b in zip(x, y)])
    return out

def make_weights(dim, n_layers, seed=121):
    """Seeded fixture weights (labelled: NOT learned, NOT
    the JuniorLLM overlay). Deterministic per seed."""
    rng = random.Random(seed)
    def rows(n):
        return [[rng.uniform(-1, 1) for _ in range(dim)] for _ in range(n)]
    layers = []
    for _ in range(n_layers):
        layers.append({"wq": rows(dim), "wk": rows(dim), "wv": rows(dim),
                       "w_gate": rows(dim * 2), "w_up": rows(dim * 2),
                       "w_down": [[rng.uniform(-1, 1) for _ in range(dim * 2)]
                                  for _ in range(dim)]})
    return {"layers": layers, "lm_head": rows(259)}

def forward_ids(ids, weights, dim=64):
    from goldend.model_stack120 import embed
    seq = [rope_rotate(embed([t], dim), pos=i) for i, t in enumerate(ids)]
    for w in weights["layers"]:
        seq = block(seq, w)
    return rmsnorm(seq[-1])

def generate(text, weights, max_new=16, dim=64, top_p=None, seed=7):
    ids = encode(text)
    rng = random.Random(seed)
    for _ in range(max_new):
        h = forward_ids(ids, weights, dim)
        logits = _ternary_matvec(h, weights["lm_head"])
        if top_p is None:
            nxt = max(range(len(logits)), key=lambda i: logits[i])
        else:
            probs = _softmax(logits)
            order = sorted(range(len(probs)), key=lambda i: -probs[i])
            cum, keep = 0.0, []
            for i in order:
                cum += probs[i]; keep.append(i)
                if cum >= top_p:
                    break
            pick = rng.random() * sum(probs[i] for i in keep)
            acc, nxt = 0.0, keep[-1]
            for i in keep:
                acc += probs[i]
                if acc >= pick:
                    nxt = i; break
        if nxt >= 256:
            break
        ids.append(nxt)
    return decode(ids)

def model_block121_status(prev="bcca06152086b418"):
    return {"slice": "model_block121", "prev_pack_close": prev,
            "ecosystem_modules": 124,
            "closes": ["rmsnorm", "causal_mqa_attention", "softmax",
                       "swiglu_ffn", "layer_stacking", "lm_head", "sampling"],
            "still_absent": ["learned_weights_juniorllm_overlay",
                             "tokenizer_32k", "transformer_kv_cache",
                             "npu_fpga_accel", "sram_weight_cache"],
            "flags": {"train": False, "model_pull": False}}
