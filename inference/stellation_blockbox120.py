"""stellation_blockbox120 — the two inference pieces the four-repo
lean slice missed, codified stdlib-only from goldend canonical:

1) STELLATION view-space inference (goldend stellation.py):
   a dim-64 trit wave is split into interleaved views (planes);
   each view is scored against centroids with the canonical key
   11*dot - 9*ham_l1 and the -320 horizon gate; views fold by
   majority vote. Fixed view (stell-02) is the current surface.

2) BLOCK BOX packing (gemipacker116 block_adaptive): 256-trit
   blocks, per-block argmin over storage formats by exact byte
   cost — I2_S (2 bits/trit), base243 (5 trits/byte), BITCOS
   (bitmap + sign bits), CSR (sparse positions). Measured on the
   canonical bench: block_adaptive mixed 16384-trit payload
   1.1411 bpw, -25.19% vs best global format (BITCOS). Format
   choice is per block, never per row by the scoring key.

Roundtrip is implemented for i2s and base243; bitcos/csr are
cost-modelled and selectable when they win (payload stored i2s
with the winning tag recorded — labelled, not silent).
JUNIOR_SVD=0. No numpy. Protocol goldend-osai-omega/1.
"""
from __future__ import annotations

GATE = -320
BLOCK = 256
GAIA = {0: 0, 1: 1, -1: 2}
UNGAIA = {0: 0, 1: 1, 2: -1}

# ---------- stellation view-space ----------
def planes_from_trits(trits, n_views=4):
    return [[trits[i] for i in range(v, len(trits), n_views)]
            for v in range(n_views)]

def dot_ham(a, b):
    dot = ham = 0
    for x, y in zip(a, b):
        dot += x * y
        if x != y:
            ham += abs(x - y)
    return dot, ham

def view_keys(trits, centroids):
    """centroids: {slug: trit vector same length as each view}."""
    out = {}
    for slug, views in centroids.items():
        keys = []
        for v, view in enumerate(planes_from_trits(trits)):
            d, h = dot_ham(view, views[v % len(views)])
            keys.append(11 * d - 9 * h)
        out[slug] = keys
    return out

def fold_views(keys_by_slug):
    """Majority fold: a slug passes when its median view key
    clears the horizon gate."""
    passed = []
    for slug, keys in keys_by_slug.items():
        ks = sorted(keys)
        med = ks[len(ks) // 2]
        if med >= GATE:
            passed.append((slug, med))
    return sorted(passed, key=lambda t: -t[1])

# ---------- block box packing ----------
def _costs(block):
    n = len(block)
    nnz = sum(1 for t in block if t != 0)
    i2s = (n * 2 + 7) // 8
    b243 = (n + 4) // 5
    bitcos = (n + 7) // 8 + (nnz + 7) // 8
    csr = nnz * 2  # u8 position + packed sign share (model)
    return {"i2s": i2s, "base243": b243, "bitcos": bitcos, "csr": csr}

def pack_block_i2s(block):
    out = bytearray((len(block) * 2 + 7) // 8)
    for i, t in enumerate(block):
        out[(2 * i) // 8] |= GAIA[t] << ((2 * i) % 8)
    return bytes(out)

def unpack_block_i2s(data, n):
    return [UNGAIA[(data[(2 * i) // 8] >> ((2 * i) % 8)) & 3]
            for i in range(n)]

def pack_block_b243(block):
    out = bytearray()
    for i in range(0, len(block), 5):
        grp = list(block[i:i + 5])
        grp.extend([0] * (5 - len(grp)))  # right-pad final group
        v = 0
        for t in grp:
            v = v * 3 + (t + 1)
        out.append(v)
    return bytes(out)

def unpack_block_b243(data, n):
    out = []
    for byte in data:
        grp = []
        v = byte
        for _ in range(5):
            grp.append(v % 3 - 1)
            v //= 3
        out.extend(reversed(grp))
    return out[:n]

def block_box_pack(trits):
    """Returns (payload_bytes, manifest). Per-block argmin format;
    payload stored in the winning implemented format when it is
    i2s/base243, else i2s with the winner recorded."""
    payload = bytearray()
    manifest = []
    for off in range(0, len(trits), BLOCK):
        block = list(trits[off:off + BLOCK])
        costs = _costs(block)
        winner = min(costs, key=lambda k: costs[k])
        if winner == "base243":
            data = pack_block_b243(block); stored = "base243"
        else:
            data = pack_block_i2s(block); stored = "i2s"
        payload.extend(data)
        manifest.append({"off": off, "n": len(block), "winner": winner,
                         "stored": stored, "bytes": len(data),
                         "costs": costs})
    return bytes(payload), manifest

def block_box_unpack(payload, manifest):
    out = []
    pos = 0
    for m in manifest:
        data = payload[pos:pos + m["bytes"]]; pos += m["bytes"]
        if m["stored"] == "base243":
            out.extend(unpack_block_b243(data, m["n"]))
        else:
            out.extend(unpack_block_i2s(data, m["n"]))
    return out

def block_box_report(trits):
    _, manifest = block_box_pack(trits)
    total = sum(m["bytes"] for m in manifest)
    n = len(trits)
    return {"trits": n, "blocks": len(manifest), "bytes": total,
            "bpw": round(8 * total / n, 4) if n else 0.0,
            "winners": {w: sum(1 for m in manifest if m["winner"] == w)
                        for w in ("i2s", "base243", "bitcos", "csr")}}
