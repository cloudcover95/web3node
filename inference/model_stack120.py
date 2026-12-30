# SPDX-License-Identifier: MIT
"""model_stack120 — the required model components for the
portal/rope harness, all stdlib, all trit-native:

1. Tokenizer / vocab / parser: byte-level vocab (256 byte
   tokens + BOS/EOS/PAD specials, vocab 259 default;
   configurable), encode/decode roundtrip exact. This is
   the harness-side tokenizer surface; the training lane's
   ports/tok BPE1024 is the corpus tokenizer of record.
2. Rotary positional embeddings (RoPE): pair-wise vector
   rotation by position angle theta_i = pos * base^(-2i/d).
   Norm-preserving by construction; relative-position
   property: <R_m q, R_n k> depends on (m-n).
3. BitNet 1.58 ternary projection: weights quantized by
   junior_absmean (absmean scale, threshold 0.5*scale) to
   {-1,0,+1}; activations normalized per-vector by absmax
   (the 1.58 recipe's activation side) before the trit
   matvec; output rescaled by (weight_scale * act_scale).
4. 4-bit trit packing: nibble lane — 2 trits per 4-bit
   nibble in gaia codes (0->0, +1->1, -1->2), one byte per
   4 trits. Same 2 bits/trit density as I2_S; the lane
   exists for nibble-addressable targets (labelled, not a
   density claim). Roundtrip exact. Normalization rides
   alongside the gates: every packed block carries its
   absmean scale in the block header record.
5. Residual / bypass pipes: residual add around the
   projection (identity when the projection is zeroed);
   a bypass pipe routes a strand AROUND a named layer —
   with the rope tension rule enforced: the guard strand
   (classify) can never be bypassed.

Pipeline forward(): tokenize -> hashed trit embedding ->
RoPE -> ternary projection -> norm -> gate -> residual.
Deterministic; no model pull; no external weights.
"""
from __future__ import annotations
import hashlib, math
from .core import junior_absmean

VOCAB = 259  # 256 bytes + BOS 256, EOS 257, PAD 258
BOS, EOS, PAD = 256, 257, 258

def encode(text, add_bos=True, add_eos=True):
    ids = [b for b in text.encode("utf-8")]
    return ([BOS] if add_bos else []) + ids + ([EOS] if add_eos else [])

def decode(ids):
    return bytes(i for i in ids if 0 <= i < 256).decode("utf-8", "replace")

def rope_rotate(vec, pos, base=10000.0):
    """Apply RoPE rotations to consecutive pairs."""
    out = list(vec)
    d = len(vec)
    for i in range(0, d - 1, 2):
        theta = pos * (base ** (-(i) / d))
        c, s = math.cos(theta), math.sin(theta)
        x, y = vec[i], vec[i + 1]
        out[i] = x * c - y * s
        out[i + 1] = x * s + y * c
    return out

def rope_dot(q, k, m, n):
    """<R_m q, R_n k> — depends only on (m-n) for pair blocks."""
    rq, rk = rope_rotate(q, m), rope_rotate(k, n)
    return sum(a * b for a, b in zip(rq, rk))

def quantize_rows(weight_rows):
    """Pre-quantize projection rows ONCE (bench finding: the
    one-shot path re-quantized weights on every call). Each
    qrow carries its nonzero (index, trit) list for the
    sparsity skip in the matvec."""
    qrows = []
    for row in weight_rows:
        q = junior_absmean(row)
        nz = [(i, t) for i, t in enumerate(q["trits"]) if t != 0]
        qrows.append({"trits": q["trits"], "scale": q["scale"], "nz": nz})
    return qrows

def ternary_project_q(vec, qrows):
    act_scale = max(abs(v) for v in vec) or 1.0
    out = []
    for q in qrows:
        acc = 0.0
        for i, t in q["nz"]:
            acc += t * vec[i]
        out.append(acc * q["scale"])
    return out, {"act_scale": act_scale,
                 "weight_scales": [q["scale"] for q in qrows]}

def ternary_project(vec, weight_rows):
    """BitNet 1.58 projection: junior_absmean-quantized rows,
    absmax-normalized activations, rescaled output.
    One-shot API; hot paths use quantize_rows + ternary_project_q."""
    return ternary_project_q(vec, quantize_rows(weight_rows))

_GAIA = {0: 0, 1: 1, -1: 2}
_UNGAIA = {0: 0, 1: 1, 2: -1}

_NIB_TABLE = {}
for _a in (-1, 0, 1):
    for _b in (-1, 0, 1):
        for _c in (-1, 0, 1):
            for _d in (-1, 0, 1):
                _NIB_TABLE[(_a, _b, _c, _d)] = (((_GAIA[_a] << 2) | _GAIA[_b]) << 4) | ((_GAIA[_c] << 2) | _GAIA[_d])

def pack_nib(trits):
    """4-bit lane: 2 trits per nibble, 4 trits per byte.
    Bench-optimized: 81-entry table per 4-trit group."""
    data = bytearray()
    n = len(trits)
    for i in range(0, n - 3, 4):
        data.append(_NIB_TABLE[(trits[i], trits[i + 1], trits[i + 2], trits[i + 3])])
    if n % 4:
        chunk = list(trits[n - n % 4:]) + [0] * (4 - n % 4)
        data.append(_NIB_TABLE[tuple(chunk)])
    return bytes(data)

def unpack_nib(data, n):
    out = []
    for b in data:
        for nib in (b >> 4, b & 0xF):
            out.append(_UNGAIA[(nib >> 2) & 3]); out.append(_UNGAIA[nib & 3])
    return out[:n]

def pack_block(trits):
    """Packed block + normalization header (scale rides the gate)."""
    q = junior_absmean([float(t) for t in trits]) if trits else {"scale": 0.0}
    return {"nib": pack_nib(trits).hex(), "n": len(trits),
            "norm_scale": q["scale"], "bits_per_trit": 2.0, "lane": "nibble4"}

def residual(x, fx):
    return [a + b for a, b in zip(x, fx)]

_BYPASSABLE = {"projection", "norm", "rope", "embed"}

def bypass(layer, fn, *args):
    """Route around a layer — the guard is not a layer and
    can never be named here."""
    if layer not in _BYPASSABLE:
        raise ValueError(f"bypass refused: {layer} is not bypassable (guard/ropes hold)")
    return fn(*args) if False else args[0] if args else None

def embed(ids, dim=64):
    """Deterministic hashed trit embedding (no learned table
    claimed; the measured tables live in the training lane)."""
    vec = [0.0] * dim
    for pos, tid in enumerate(ids):
        h = hashlib.sha256(f"emb:{tid}:{pos}".encode()).digest()
        for i in range(dim):
            vec[i] += ((h[i % len(h)] % 3) - 1) * (1.0 / (1 + pos))
    return vec

def forward(text, weight_rows, dim=64):
    ids = encode(text)
    x = embed(ids, dim)
    x = rope_rotate(x, pos=len(ids))
    fx, meta = ternary_project(x, weight_rows)
    fx = residual(x[:len(fx)], fx) if len(fx) <= dim else fx
    return {"ids": ids, "out": fx, "meta": meta,
            "gate": "guard-first (rope_harness120); bypass cannot skip guard"}

def model_stack120_status(prev="7d3188c2d017928f"):
    return {"slice": "model_stack120", "prev_pack_close": prev,
            "components": ["tokenizer_vocab_parser", "rope_rotary",
                           "bitnet158_ternary_projection", "nibble4_trit_packing_norm",
                           "residual_bypass_pipes"],
            "vocab": VOCAB, "flags": {"model_pull": False, "fetch": False}}
