"""Trit z-score commit for web3node. Pure math: rolling z-score band trits per port, then side_commit.

Each port feeds a real-valued signal. For every step t >= k the prior window x[t-k..t-1] has mean m and
population std s. The z-score is z = (x[t] - m) / s. The trit is +1 when z > z_band, -1 when z < -z_band,
else 0. A flat window (s == 0) is 0 unless x[t] differs from m, which counts as a break in that direction.
The lane is packed with the shared 2-bit i2s layout (0->0, 1->1, -1->2) and closed with
sha256(prev || pack || text)[:16], chained port to port in PORTS order. A tilt score
(net high minus low per step) is rate-locked at RATE.
Does not call a chain, open a socket, or mint.
"""
from __future__ import annotations

import hashlib
import math

RATE = 0.05
MINT = False
SOCKET = False
LAYER_ONE = False
FETCH = False
UE5_LAUNCH = False
BIND = "127.0.0.1"
PORTS = ("Home", "OSai", "FieldCore", "Flagstaff", "JuniorLLM")
GENESIS = "0" * 16

_ENC = {0: 0, 1: 1, -1: 2}
_DEC = {0: 0, 1: 1, 2: -1}


def pack(trits) -> bytes:
    """Balanced trits (-1/0/1) as 2-bit i2s codes (0->0, 1->1, -1->2), MSB first, zero-padded."""
    acc = bits = 0
    out = bytearray()
    for t in trits:
        if t not in _ENC:
            raise ValueError("trit must be -1, 0 or 1")
        acc = (acc << 2) | _ENC[t]
        bits += 2
        if bits == 8:
            out.append(acc)
            acc = bits = 0
    if bits:
        out.append(acc << (8 - bits))
    return bytes(out)


def unpack(data: bytes, n: int) -> list[int]:
    out = []
    for b in data:
        for s in (6, 4, 2, 0):
            out.append(_DEC[(b >> s) & 3])
    return out[:n]


def side_commit(prev: str, pk: bytes, text: str) -> str:
    """sha256(prev || pack || text)[:16]. Matches juniors_trit_side and side_commit_rate_lock."""
    return hashlib.sha256(prev.encode() + pk + text.encode()).hexdigest()[:16]


def rate_step(x: float) -> float:
    return x * RATE


def zscore_trits(signal, k: int, z_band: float) -> list[int]:
    """Rolling z-score of x[t] against the prior k-window. k >= 2, z_band >= 0. Lane length is max(len - k, 0)."""
    if int(k) != k or k < 2:
        raise ValueError("k must be an integer >= 2")
    if not z_band >= 0:
        raise ValueError("z_band must be >= 0")
    xs = [float(x) for x in signal]
    out = []
    for t in range(k, len(xs)):
        w = xs[t - k:t]
        m = sum(w) / k
        s = math.sqrt(sum((v - m) ** 2 for v in w) / k)
        d = xs[t] - m
        if s == 0.0:
            out.append(1 if d > 0 else (-1 if d < 0 else 0))
        else:
            z = d / s
            out.append(1 if z > z_band else (-1 if z < -z_band else 0))
    return out


def tilt(lane) -> float:
    """(high - low) / steps, rate-locked at RATE. In [-RATE, RATE]; 0 for an empty lane."""
    lane = list(lane)
    if not lane:
        return 0.0
    return rate_step(sum(lane) / len(lane))


def zscore_commit(port_signals, k: int, z_band: float, prev: str = GENESIS) -> list[dict]:
    """port_signals: mapping port -> signal. Ports run in PORTS order; each tip feeds the next prev."""
    unknown = set(port_signals) - set(PORTS)
    if unknown:
        raise ValueError(f"unknown ports: {sorted(unknown)}")
    out = []
    for port in PORTS:
        if port not in port_signals:
            continue
        lane = zscore_trits(port_signals[port], k, z_band)
        pk = pack(lane)
        c = side_commit(prev, pk, port)
        out.append({
            "port": port,
            "prev": prev,
            "lane": lane,
            "pack": pk.hex(),
            "text": port,
            "commit": c,
            "tilt": tilt(lane),
        })
        prev = c
    return out


def verify(rows, prev: str = GENESIS) -> dict:
    for i, r in enumerate(rows):
        if r["prev"] != prev:
            return {"ok": False, "at": i, "reason": "prev"}
        if side_commit(prev, pack(r["lane"]), r["text"]) != r["commit"]:
            return {"ok": False, "at": i, "reason": "commit"}
        prev = r["commit"]
    return {"ok": True, "n": len(rows), "tip": prev}


def self_check() -> dict:
    assert BIND == "127.0.0.1"
    assert PORTS == ("Home", "OSai", "FieldCore", "Flagstaff", "JuniorLLM")
    assert not (MINT or SOCKET or LAYER_ONE or FETCH or UE5_LAUNCH)
    assert abs(RATE - 0.05) < 1e-12 and abs(rate_step(1.0) - 0.05) < 1e-12
    ref = [1, 0, -1, -1, 1, 0, 1]
    rp = pack(ref)
    assert rp.hex() == "4a44" and unpack(rp, 7) == ref
    assert side_commit(GENESIS, rp, "ladder") == "17094da0816dfd3a"
    # window [1,3] m=2 s=1: 10 -> z=8 up; window [3,10] m=6.5 s=3.5: 0 -> z=-1.857 down; [10,0] m=5 s=5: 5 -> 0
    lane = zscore_trits([1.0, 3.0, 10.0, 0.0, 5.0], k=2, z_band=1.5)
    assert lane == [1, -1, 0], lane
    assert zscore_trits([2.0, 2.0, 3.0], 2, 1.0) == [1] and zscore_trits([2.0, 2.0, 1.0], 2, 1.0) == [-1]
    assert zscore_trits([2.0, 2.0, 2.0], 2, 1.0) == [0]
    assert zscore_trits([1.0, 2.0], 3, 1.0) == [] and zscore_trits([], 2, 0.0) == []
    assert tilt([]) == 0.0 and abs(tilt([1, 1]) - RATE) < 1e-12 and abs(tilt([-1]) + RATE) < 1e-12
    sigs = {
        "Home": [1.0, 3.0, 10.0, 0.0, 5.0],
        "OSai": [0.0, 1.0, 2.0, 3.0, 4.0],
        "FieldCore": [4.0, 3.0, 2.0, 1.0],
        "Flagstaff": [1.0] * 5,
        "JuniorLLM": [1.0, -1.0, 1.0, 5.0],
    }
    rows = zscore_commit(sigs, 2, 1.0)
    assert [r["port"] for r in rows] == list(PORTS)
    assert rows[0]["commit"] == side_commit(GENESIS, pack(rows[0]["lane"]), "Home")
    assert all(len(r["commit"]) == 16 and -RATE <= r["tilt"] <= RATE for r in rows)
    v = verify(rows)
    assert v["ok"] and v["n"] == 5 and v["tip"] == rows[-1]["commit"]
    bad = [dict(r) for r in rows]
    bad[1]["lane"] = [0] * len(bad[1]["lane"])
    assert verify(bad) == {"ok": False, "at": 1, "reason": "commit"}
    for fn in (lambda: zscore_trits([0.0, 1.0, 2.0], 1, 1.0), lambda: zscore_trits([0.0, 1.0, 2.0], 2, -0.1),
               lambda: zscore_commit({"Mainnet": [0.0]}, 2, 1.0)):
        try:
            fn()
        except ValueError:
            pass
        else:
            raise AssertionError("bad input accepted")
    return {"ok": True, "rate": RATE, "close": "sha256(prev || pack || text)[:16]", "bind": BIND,
            "ports": list(PORTS), "home_lane": lane, "home_pack": pack(lane).hex(), "tip": v["tip"]}


if __name__ == "__main__":
    print(self_check())
