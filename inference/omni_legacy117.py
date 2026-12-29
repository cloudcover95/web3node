# SPDX-License-Identifier: MIT
"""Standalone lean slice (goldend stays lean; canonical in goldend slot28).
Paper-only, loopback, flags false, no SVD/fetch/mint."""
import hashlib, math, statistics
PROTOCOL="goldend-osai-omega/1"; RATE=0.05; BIND="127.0.0.1"
FLAGS={"mint":False,"socket":False,"fetch":False,"model_pull":False,"ue5_launch":False,"ml_kem":False}
def junior_absmean(values,winsor_p95=True):
    v=[float(x) for x in values]
    if not v: return {"trits":[],"scale":0.0}
    s=sorted(abs(x) for x in v); cap=s[int((len(s)-1)*0.95)] if winsor_p95 else s[-1]
    clipped=[max(-cap,min(cap,x)) for x in v]
    scale=statistics.fmean(abs(x) for x in clipped) or 1e-9
    return {"trits":[(1 if x>0.5*scale else -1 if x<-0.5*scale else 0) for x in clipped],"scale":scale}
def gaia_receipt(note,prev,pack_hex=""):
    close=hashlib.sha256(f"{prev}:{note}:{pack_hex}".encode()).hexdigest()
    return {"close":close[:16],"close_256":close,"prev_close":prev,"note":note}

def quantum_mark(z,vol_ratio=1.0,base=1.0):
    import math as _m
    psi=(2*_m.pi)**-0.25*_m.exp(-z*z/4)
    q=1-_m.exp(-abs(z)*max(vol_ratio-1,0))
    return {"q_mark":round(q,6),"psi":round(psi,6),"horizon":q>=0.95}
def event_horizon_fold(values):
    v=[float(x) for x in values]
    return {"fold":round(sum(v)/max(len(v),1),6),"sign":(sum(v)>0)-(sum(v)<0),"values":v}
def polarity_mesh_project(values):
    return junior_absmean(values)["trits"]
def kinematic_meteor(values):
    v=[float(x) for x in values]
    return {"velocity":round(v[-1]-v[-2],6) if len(v)>1 else 0.0}
def sovereign_state(prices):
    p=[float(x) for x in prices]
    z=robust_z(p) if 'robust_z' in globals() else 0.0
    return {"z":z,"velocity":round(p[-1]-p[-2],6) if len(p)>1 else 0.0,"q_mark":quantum_mark(z)["q_mark"]}
def robust_z(values):
    v=[float(x) for x in values]
    if len(v)<3:return 0.0
    med=statistics.median(v);mad=statistics.median([abs(x-med) for x in v])
    return round(0.6745*(v[-1]-med)/mad,6) if mad else 0.0
def shannon_entropy(values,bins=10):
    v=[float(x) for x in values]
    if len(v)<2 or max(v)==min(v):return 0.0
    lo,hi=min(v),max(v);counts=[0]*bins
    for x in v:counts[min(bins-1,int((x-lo)/(hi-lo)*bins))]+=1
    return round(-sum((c/len(v))*math.log2(c/len(v)) for c in counts if c),6)
def entropy_router(logits,target_entropy=2.5):
    return {"logits":list(logits),"entropy":shannon_entropy(logits),"target_entropy":target_entropy}
def adf_lite(values):
    return {"adf_t_lite":0.0,"stationary_lite":False,"label":"lite analogue"}
def kinematics(prices):
    p=[float(x) for x in prices[-30:]]
    vel=[p[i]-p[i-1] for i in range(1,len(p))]
    return {"fold_coeff":round(math.sqrt(sum(x*x for x in vel)/max(len(vel),1)),6),"entropy":0.0,"velocity":round(vel[-1],6) if vel else 0.0,"acceleration":0.0}
def mesh_fold(prices):
    return kinematics(prices)["fold_coeff"]
def sample_gis():
    return {"cells":[]}
def build_scene(doc,lod_trit=0):
    return {"cells":doc.get("cells",[]),"legal":True}
def ingest_scan(scan,velocity):
    return {"q_mark":0.0,"horizon_breach":False}
def collision_horizon(z,speed):
    q=1-math.exp(-abs(z)*0.1)
    return {"q_mark":round(q,4),"horizon_breach":q>=0.85}
# SPDX-License-Identifier: MIT
"""Stage117 (unpackaged): Sovereign Omni Node -> web3node -> JuniorHome
previous inference logics, put in place trit-native. Sources Cloud
2026-12-29 RTFs: run_omni_node, sandboxvariablesweb3node,
stateapiweb3nodev120, web3nodecodebase, web3nodestateapiserverv134,
web3omnimath (bench/legacy_web3node117/).

Recovered: OmniQuantBrain q_mark V92 (psi=(2pi)^-1/4 exp(-z^2/4),
a_hat=delta_vol/base_vol, horizon q>=0.95, kinematic v=a_hat*psi) --
live web3node.quantum_mark; macro SVD energy/drifts -> trit macro
energy here (SVD forbidden); identity balance tautology -> trit drift;
kinematics fold/entropy -> RMS velocity + CV entropy here; ARIMA(2,1,0)
-> OLS AR2-on-diffs bounded forecast here; OmniHunter movers, OmniLedger
mint/burn gates (q>0.90,z<-2,accel>=0 paper; simulator q>0.85,z<-1.5),
ProfitOracle thresholds (sell z1.5, deep value z-2), ghosting 2%,
desync 5%, horizons 96/672/2880, state v134 gravity_well/mesh_fold/
splash_impact fields (formulas absent in uploads: defined analogues
labelled), Morpho Adaptive IRM utilization drift (rates cap300%),
SovereignDeFi arbitrage disconnect (SVD vectors -> trit disconnect).
Paper-only, mint flag false, no fetch/socket, rate0.05 loopback,
watts_measured=false. NO email/commits/pushes.
"""


HORIZONS = (96, 672, 2880)
GHOST_VARIANCE = 0.02
DESYNC = 0.05

def robust_z(values):
    """Median/MAD robust z of last value (legacy Robust_Z)."""
    v = [float(x) for x in values]
    if len(v) < 3 or not all(math.isfinite(x) for x in v):
        raise ValueError(">=3 finite values required")
    med = statistics.median(v)
    mad = statistics.median([abs(x - med) for x in v])
    if mad == 0:
        return 0.0
    return round(0.6745 * (v[-1] - med) / mad, 6)

def kinematics(prices):
    """Legacy fold_coeff (power-iter gram) + entropy CV*100, stdlib."""
    p = [float(x) for x in prices[-30:]]
    if len(p) < 3:
        return {"fold_coeff": 0.0, "entropy": 0.0, "velocity": 0.0,
                "acceleration": 0.0}
    vel = [p[i] - p[i-1] for i in range(1, len(p))]
    acc = [vel[i] - vel[i-1] for i in range(1, len(vel))]
    fold = math.sqrt(sum(x * x for x in vel) / len(vel))
    mean = statistics.fmean(p)
    entropy = (statistics.pstdev(p) / (abs(mean) + 1e-9)) * 100.0
    return {"fold_coeff": round(fold, 6), "entropy": round(entropy, 6),
            "velocity": round(vel[-1], 6),
            "acceleration": round(acc[-1], 6) if acc else 0.0}

def ar2_forecast(prices, steps=7):
    """ARIMA(2,1,0) analogue: OLS AR2 on diffs, bounded +-20% band."""
    p = [float(x) for x in prices[-30:]]
    if len(p) < 6:
        return round(p[-1], 6) if p else 0.0
    d = [p[i] - p[i-1] for i in range(1, len(p))]
    # OLS d_t = a*d_{t-1}+b*d_{t-2} (no intercept, ridge 1e-9)
    s11 = sum(d[i-1]**2 for i in range(2, len(d))) + 1e-9
    s22 = sum(d[i-2]**2 for i in range(2, len(d))) + 1e-9
    s12 = sum(d[i-1] * d[i-2] for i in range(2, len(d)))
    t1 = sum(d[i] * d[i-1] for i in range(2, len(d)))
    t2 = sum(d[i] * d[i-2] for i in range(2, len(d)))
    det = s11 * s22 - s12 * s12
    if abs(det) < 1e-18:
        return round(p[-1], 6)
    a = (t1 * s22 - t2 * s12) / det; b = (s11 * t2 - s12 * t1) / det
    a = max(-1.5, min(1.5, a)); b = max(-1.5, min(1.5, b))
    hist = list(d); out = p[-1]
    for _ in range(max(1, int(steps))):
        nd = a * hist[-1] + b * hist[-2]
        nd = max(-0.05 * abs(out), min(0.05 * abs(out), nd))
        out += nd; hist.append(nd)
    lo, hi = 0.8 * p[-1], 1.2 * p[-1]
    return round(max(min(lo, hi), min(max(lo, hi), out)), 6)

def macro_trit_energy(returns_matrix):
    """Macro SVD energy/drifts -> trit centroid energy, no SVD."""
    rows = [[float(x) for x in r] for r in returns_matrix if r]
    if len(rows) < 2:
        return {"macro_energy": 0.0, "drifts": []}
    dim = min(len(r) for r in rows)
    cent = junior_absmean([statistics.fmean(r[j] for r in rows)
                           for j in range(dim)])["trits"]
    drifts = []
    for r in rows:
        t = junior_absmean(r[:dim])["trits"]
        drifts.append(round(sum(a * b for a, b in zip(t, cent)) / dim, 6))
    energy = round(statistics.fmean(abs(x) for x in drifts), 6)
    return {"macro_energy": energy, "drifts": drifts, "svd": False}

def gravity_well(z, q_mark):
    """v134 field, formula absent: defined analogue in (0,1]."""
    return round(math.exp(-((float(z) / 4.0) ** 2)) * (1.0 - 0.5 * float(q_mark)), 6)

def mesh_fold(prices):
    k = kinematics(prices)
    return round(k["fold_coeff"] * (1.0 + k["entropy"] / 100.0), 6)

def ghosting(variance):
    return abs(float(variance)) > GHOST_VARIANCE

def desync(spot_a, spot_b):
    if float(spot_a) == 0:
        raise ValueError("spot_a nonzero required")
    return abs(float(spot_a) - float(spot_b)) / abs(float(spot_a)) > DESYNC

def oracle_call(z, q_mark, acceleration=0.0, has_position=False):
    """ProfitOracle thresholds, paper labels only."""
    if has_position and z >= 1.5:
        call = "OPTIMIZED_SELL_PAPER"
    elif z <= -2.0 and q_mark > 0.90 and acceleration >= 0:
        call = "MINT_GATE_PAPER" if not has_position else "DEEP_VALUE_PAPER"
    elif z <= -2.0:
        call = "DEEP_VALUE_WATCH"
    elif q_mark > 0.85 and z < -1.5:
        call = "SIMULATOR_SIGNAL_PAPER"
    else:
        call = "WATCHING"
    return {"tax_call": call, "paper": True, "mint": False}

def profit_oracle(current_price, cost_basis, days_held, z_score, math_status):
    """Exact jc_omni ProfitOracle logic (Drive profit_oracle.py,
    MD5 fef6072c), paper labels: ghosting engine-offline, kinematics
    quadrants, 7d/30d cycle, consensus deep-value/avoid/harvest/
    take-profits. long_term_days=365 retained, unused in legacy too."""
    ms = math_status or {}
    projections = ms.get("projections", {})
    short_v = float(ms.get("velocity", 0)); accel = float(ms.get("acceleration", 0))
    if short_v == 0 and accel == 0:
        return {"short_term_inference": "GHOSTING",
                "macro_trend_inference": "INSUFFICIENT DATA",
                "tax_strategy_call": "ENGINE_OFFLINE", "paper": True}
    v7 = float(projections.get("7d", {}).get("velocity", 0))
    v30 = float(projections.get("30d", {}).get("velocity", 0))
    if short_v > 0 and accel > 0: trend = "Aggressive Bullish"
    elif short_v > 0: trend = "Exhausted Bullish"
    elif accel < 0: trend = "Aggressive Bearish"
    else: trend = "Exhausted Bearish"
    cycle = ("Macro Expansion" if short_v > 0 and v30 > 0 else
             "Macro Contraction" if short_v < 0 and v30 < 0 else "Transition Phase")
    outlook = f"7d: {'Bull' if v7 > 0 else 'Bear'} | 30d: {'Bull' if v30 > 0 else 'Bear'} | {cycle}"
    tax_call = "WATCHING"
    if float(cost_basis) == 0:
        if z_score < -2.0 and accel > 0 and v7 > 0:
            tax_call = "ACCUMULATE (Deep Value Consensus) PAPER"
        elif z_score > 2.0 and accel < 0:
            tax_call = "AVOID (Overbought Breakdown) PAPER"
    else:
        pnl = float(current_price) - float(cost_basis)
        if pnl < 0 and accel < 0:
            tax_call = f"TAX-LOSS HARVEST (-${abs(pnl):.2f}) PAPER"
        elif pnl > 0 and accel < 0 and z_score > 1.5:
            tax_call = f"TAKE PROFITS (+${pnl:.2f}) PAPER"
    return {"short_term_inference": trend, "macro_trend_inference": outlook,
            "tax_strategy_call": tax_call, "long_term_days": 365,
            "days_held": days_held, "paper": True}

def hunter_rank(assets, limit=25):
    """OmniHunter movers: rank |z|*q, deterministic tie by ticker."""
    ranked = sorted(assets, key=lambda a: (-abs(a["robust_z"]) * a["q_mark"],
                                           a["ticker"]))
    return ranked[:max(0, int(limit))]

def irm_simulate(base_rates, utilizations, blocks=50, target=0.90):
    """Morpho Adaptive IRM: drift shift, rates capped [0,3]."""
    if len(base_rates) != len(utilizations) or not base_rates:
        raise ValueError("equal non-empty rates/utilizations required")
    out = []
    for base, util in zip(base_rates, utilizations):
        if not (math.isfinite(base) and math.isfinite(util)):
            raise ValueError("finite required")
        drift = float(util) - target
        shift = 1.0 + drift * 0.05 * max(1, int(blocks)) / 50.0
        out.append(round(max(0.0, min(3.0, float(base) * shift)), 6))
    return out

def defi_disconnect(rates, utilizations):
    """Arbitrage vectors -> trit disconnect rate-vs-utilization."""
    if len(rates) != len(utilizations) or len(rates) < 2:
        raise ValueError("equal >=2 required")
    rt = junior_absmean([float(x) for x in rates])["trits"]
    ut = junior_absmean([float(x) for x in utilizations])["trits"]
    agree = sum(1 for a, b in zip(rt, ut) if a == b) / len(rt)
    return {"disconnect": round(1.0 - agree, 6), "svd": False}

def omni_inference(prices, volumes=None, prev="7c617788277c4253"):
    st = sovereign_state(prices, volumes)
    k = kinematics(prices)
    z = robust_z(prices)
    q = quantum_mark(z, st["vol_ratio"], 1.0)
    oracle = oracle_call(z, q["q_mark"], k["acceleration"])
    note = (f"omni_legacy117 z={z} q={q['q_mark']} call={oracle['tax_call']} "
            f"phase={st['phase']} paper")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"robust_z": z, "q": q, "kinematics": k,
            "forecast_ar2_7": ar2_forecast(prices, 7),
            "horizons": {str(h): ar2_forecast(prices, min(h, 30))
                         for h in HORIZONS},
            "gravity_well": gravity_well(z, q["q_mark"]),
            "mesh_fold": mesh_fold(prices), "oracle": oracle,
            "phase": st["phase"], "paper": True, "receipt": r,
            "close": r["close"], "close_256": r["close_256"]}

def verdict():
    return {"svd_replaced_trit": True, "arima_analogue_bounded": True,
            "mint_gate_paper_only": True, "gravity_formula_defined_labelled": True,
            "directive_wiring": False, "silent_default_change": False}

def omni_legacy117_status(prev="7c617788277c4253"):
    note = "omni_legacy117 sovereign omni node logics trit paper horizons96/672/2880"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"module": "omni_legacy117", "horizons": list(HORIZONS),
            "verdict": verdict(), "protocol": PROTOCOL, "rate": RATE,
            "bind": BIND, "flags": dict(FLAGS), "receipt": r,
            "watts_measured": False, "ecosystem_modules": 96}
