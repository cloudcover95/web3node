# SPDX-License-Identifier: MIT
# juniorosai_base120 — web3node inference application of the
# juniorosai base cores (goldend juniorosai_base120 registry).
# The unslotted mcp.toml toggles juniorastra / juniornavmesh /
# juniorxr get function here as inference, pin:probe-only —
# no registry slots granted. Stdlib only, JUNIOR_SVD=0.
# Ports discipline: F16 comparison only, F32 accumulator only,
# F64 audit/reference only; dim64 canonical; I2_S gaia internal.
import hashlib, json
from collections import deque

def astra_stonefield(samples):
    """juniorastra: terrain samples (lat, lon, elev) -> StoneField
    12x8 mean-elevation cells + coverage. usgs_fetch=false: the
    samples are supplied, never fetched."""
    W, H = 12, 8
    sums, counts = [0.0] * (W * H), [0] * (W * H)
    for lat, lon, elev in samples:
        cx = min(W - 1, max(0, int((lon + 180) / 360 * W)))
        cy = min(H - 1, max(0, int((lat + 90) / 180 * H)))
        i = cy * W + cx; sums[i] += elev; counts[i] += 1
    cells = [sums[i] / counts[i] if counts[i] else 0.0 for i in range(W * H)]
    return {"cells": cells, "coverage": sum(1 for c in counts if c) / (W * H)}

def navmesh_path(cost, start, goal):
    """juniornavmesh: deterministic BFS over a trit cost grid
    (list of lists; -1 blocked, 0/1 passable with cost 1/2).
    Returns (path, total_cost) or (None, None). Tie-breaking is
    fixed N/E/S/W order — same grid, same path, every run."""
    H, W = len(cost), len(cost[0])
    def ok(x, y): return 0 <= x < W and 0 <= y < H and cost[y][x] >= 0
    if not ok(*start) or not ok(*goal): return None, None
    prev = {start: None}; dist = {start: 0}
    q = deque([start])
    while q:
        x, y = q.popleft()
        if (x, y) == goal: break
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            nx, ny = x + dx, y + dy
            if ok(nx, ny) and (nx, ny) not in prev:
                prev[(nx, ny)] = (x, y)
                dist[(nx, ny)] = dist[(x, y)] + (1 if cost[ny][nx] == 0 else 2)
                q.append((nx, ny))
    if goal not in prev: return None, None
    path, cur = [], goal
    while cur is not None:
        path.append(cur); cur = prev[cur]
    return path[::-1], dist[goal]

def xr_trit_frame(values):
    """juniorxr: a sensing frame (floats) -> trits via the
    junior_absmean rule (winsor p95, scale=mean|clipped|,
    threshold 0.5*scale strict), reimplemented on the web3node
    surface per the pylibs->stdlibs direction."""
    if not values: return {"trits": [], "scale": 0.0, "active": 0}
    srt = sorted(values, key=abs)
    cap = abs(srt[min(len(srt) - 1, int(0.95 * len(srt)))])
    clipped = [max(-cap, min(cap, v)) for v in values]
    scale = sum(abs(v) for v in clipped) / len(clipped)
    trits = [0 if scale == 0 else (1 if v > 0.5 * scale else
             (-1 if v < -0.5 * scale else 0)) for v in clipped]
    return {"trits": trits, "scale": scale,
            "active": sum(1 for t in trits if t != 0)}

def base_receipt():
    body = {"slice": "juniorosai_base120", "applied_in": "web3node/inference",
            "bases": ["juniorastra", "juniornavmesh", "juniorxr"],
            "pin": "probe-only", "slots_granted": 0}
    body["close16"] = hashlib.sha256(
        json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]
    return body

if __name__ == "__main__":
    grid = [[0, 0, -1, 0], [0, -1, -1, 0], [0, 0, 0, 0]]
    print(navmesh_path(grid, (0, 0), (3, 0)))
    print(base_receipt())
