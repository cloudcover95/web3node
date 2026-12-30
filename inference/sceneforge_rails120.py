"""sceneforge_rails120 — web3node x SceneForge rails, codified.

Rail: web3node observations (rain-mesh style events carrying
x/y/value) -> StoneField 96-cell binning (12x8, mean per cell,
empty cells labelled coverage, never invented) -> SceneForge
filter (goldend junior_absmean verbatim on the mean-centred
anomaly; parity with JuniorDrive winsor_p95_i2s is proven in
goldend sceneforge.filter_parity and re-verified against this
module by bench sceneforge_rails120) -> LOD trit scaling
(-1: 6x4, 0: 12x8, +1: 24x16, resolution only) -> scene gate
(coverage >= 0.5 and filter active > 0) -> scene receipt with
mesh hash over the canonical cell list.

Alignment: goldend sceneforge.py is byte-identical between the
local bench and Google Drive (24,384 B, MD5 dc8f26193f56,
verified 2026-12-30 via the Drive connector). Drive carries
duplicate copies from upload batches (same size/hash) plus
JUNIOR_STONEFIELD.md drafts — canonical pick is Cloud's, nothing
deleted. Stdlib only, JUNIOR_SVD=0, fetch=false, model_pull=false.
FrameForge arena untouched; this is the generative surface.
"""
from __future__ import annotations
import hashlib, json

GRID_W, GRID_H = 12, 8
CELLS = GRID_W * GRID_H
LOD_GRIDS = {-1: (6, 4), 0: (12, 8), 1: (24, 16)}

def stonefield_bin(events):
    """events: iterable of (x, y, value) with x,y in [0,1).
    Returns (cells[96] mean values, coverage mask[96])."""
    sums = [0.0] * CELLS; counts = [0] * CELLS
    for x, y, v in events:
        cx = min(GRID_W - 1, max(0, int(x * GRID_W)))
        cy = min(GRID_H - 1, max(0, int(y * GRID_H)))
        i = cy * GRID_W + cx
        sums[i] += float(v); counts[i] += 1
    cells = [sums[i] / counts[i] if counts[i] else 0.0 for i in range(CELLS)]
    return cells, [1 if c else 0 for c in counts]

def junior_absmean(values):
    """goldend core semantics verbatim (Winsor p95, mean|.|,
    0.5 threshold, strict). Input here is already centred."""
    ws = [float(v) for v in values]; n = len(ws)
    if n == 0:
        return {"scale": 0.0, "trits": [], "active": 0}
    s = sorted(abs(w) for w in ws); cap = s[int((n - 1) * 0.95)]
    clipped = [max(-cap, min(cap, w)) for w in ws]
    scale = sum(abs(w) for w in clipped) / n
    if scale < 1e-12:
        return {"scale": 0.0, "trits": [0] * n, "active": 0}
    th = 0.5 * scale
    trits = [1 if w > th else (-1 if w < -th else 0) for w in clipped]
    return {"scale": scale, "trits": trits,
            "active": sum(1 for t in trits if t != 0)}

def scene_filter(cells):
    mean = sum(cells) / len(cells)
    return junior_absmean([c - mean for c in cells])

def lod_resample(trits, lod):
    w, h = LOD_GRIDS[lod]
    out = []
    for gy in range(h):
        sy = min(GRID_H - 1, gy * GRID_H // h)
        for gx in range(w):
            sx = min(GRID_W - 1, gx * GRID_W // w)
            out.append(trits[sy * GRID_W + sx])
    return out

def scene_gate(coverage, filt):
    cov = sum(coverage) / CELLS
    return {"coverage": round(cov, 4), "active": filt["active"],
            "accept": cov >= 0.5 and filt["active"] > 0}

def build_scene_receipt(events, lod_trit=0):
    cells, coverage = stonefield_bin(events)
    filt = scene_filter(cells)
    gate = scene_gate(coverage, filt)
    mesh = lod_resample(filt["trits"], lod_trit)
    mesh_hash = hashlib.sha256(json.dumps(
        {"cells": [round(c, 6) for c in cells], "lod": lod_trit,
         "mesh": mesh}, sort_keys=True).encode()).hexdigest()[:16]
    return {"rail": "web3node->stonefield96->sceneforge",
            "cells": CELLS, "coverage": gate["coverage"],
            "scale": filt["scale"], "active": filt["active"],
            "lod": lod_trit, "mesh_n": len(mesh),
            "mesh_hash": mesh_hash, "accept": gate["accept"],
            "flags": {"fetch": False, "model_pull": False,
                      "glb_claim": False, "ue5_launch": False}}
