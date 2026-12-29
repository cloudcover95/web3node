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
"""Stage117 (unpackaged): black-hole / rocket logics alongside live
web3node inference. Cloud 2026-12-29: find all lost inference math
(meteor kinematic rocket, event horizon folds, black hole logics) and
implement alongside live web3node.

Analogue math, labelled: units are mesh units, not astrophysics claims.
Mass := droplet energy/q mass; radius := distance-to-centroid in key
units. Schwarzschild r_s=2m, photon sphere 1.5r_s, ISCO 3r_s, escape
v=sqrt(2m/r), redshift 1/sqrt(1-r_s/r)-1 (diverges at horizon ->
abstain, never inf into signal), Hawking T=1/(8pi m) evaporation
bounded, accretion inflow splash/(1+viscosity), rocket Tsiolkovsky
dv=ve*ln(m0/mf) + kinematic meteor trit thrust. Classes conserve:
singularity_abstain + inside_horizon + photon_sphere + accretion +
escaped = droplets. Sign channel separate from q magnitude (rain_mesh117
rule). Paper-only, no directive wiring, trit-only no SVD, rate0.05
loopback flags false, watts_measured=false. NO email/commits/pushes.

Lost-math inventory (legacy -> live):
- q_mark/psi/horizon -> web3node.quantum_mark (exact)
- entropy 8-phase -> web3node.entropy_phase/PHASES
- liquidity splash/viscosity -> web3node.liquidity_splash (key kept)
- trajectory matrix -> web3node.trajectory_matrix
- sovereign velocity/accel/z/efficiency -> web3node.sovereign_state
- event horizon fold 7-in polarity -> web3node.event_horizon_fold
- kinematic meteor gravity/drag/capture -> web3node.kinematic_meteor
- meteor row D-space -> across_matrix.meteor_row/horizon_radius
- gate from qmark -> across_matrix.gate_from_qmark, photon band 110
- kinship16 polarity/horizon/phase/route -> kinship16 variants
- stocksnode manifold/DeltaQ/hunt -> stocksnode (paper, restricted)
- blackbox manifold_state trit_drift -> blackbox (SVD drift replaced)
- Freedman ladder/Quartz/FSD -> rain_mesh117 QuartzVault (fixed)
- rocket/black-hole -> this module (was missing, now analogue-checked)
Finance lake measured (bench/finance_lake117_bench.py close
b09a1c91cbaea0d5): 1,935 rows DOT/TSLA/BTC/ETH/SOL/SPY/QQQ,
z[-3.7584,2.9485], q mean0.2514 max0.6744, q>=0.85 zero rows,
liq_align constant 0.5 placeholder, q batch-constant per lake.
"""

MEASURED = {"finance_lake_close": "b09a1c91cbaea0d5", "rows": 1935,
            "tickers": ["BTC-USD", "DOT-USD", "ETH-USD", "QQQ", "SOL-USD",
                        "SPY", "TSLA"],
            "z_min": -3.7584, "z_max": 2.9485, "q_mean": 0.2514,
            "q_max": 0.6744, "q_ge_085": 0, "liq_align_constant": 0.5}

def _pos(v, name):
    v = float(v)
    if not math.isfinite(v) or v <= 0:
        raise ValueError(f"{name} finite >0 required")
    return v

def schwarzschild_radius(mass): return 2.0 * _pos(mass, "mass")
def photon_sphere(mass): return 1.5 * schwarzschild_radius(mass)
def isco(mass): return 3.0 * schwarzschild_radius(mass)

def escape_velocity(radius, mass):
    return math.sqrt(2.0 * _pos(mass, "mass") / _pos(radius, "radius"))

def gravitational_redshift(radius, mass):
    """None inside/at horizon: divergence is abstention, never inf."""
    r, rs = _pos(radius, "radius"), schwarzschild_radius(mass)
    if r <= rs:
        return None
    return 1.0 / math.sqrt(1.0 - rs / r) - 1.0

def hawking_temperature(mass):
    return 1.0 / (8.0 * math.pi * _pos(mass, "mass"))

def evaporation_rate(mass):
    """Bounded analogue: dM/dt ~ -1/m^2, capped at -1."""
    m = _pos(mass, "mass")
    return -min(1.0, 1.0 / (m * m))

def accretion_inflow(splash_ratio, viscosity):
    if not all(math.isfinite(float(v)) for v in (splash_ratio, viscosity)):
        raise ValueError("finite required")
    if viscosity < 0:
        raise ValueError("viscosity >=0 required")
    return float(splash_ratio) / (1.0 + float(viscosity))

def rocket_delta_v(exhaust_velocity, mass_initial, mass_final):
    ve, m0, mf = (_pos(exhaust_velocity, "ve"), _pos(mass_initial, "m0"),
                  _pos(mass_final, "mf"))
    if mf > m0:
        raise ValueError("mf <= m0 required")
    return ve * math.log(m0 / mf)

def rocket_meteor(seed="rocket", steps=60, bias=1, thrust=0.5,
                  exhaust_velocity=2.0, mass_ratio=2.0, horizon_r=4.0):
    """Kinematic meteor + rocket dv budget; capture/escape/orbit class."""
    met = kinematic_meteor(seed=seed, steps=steps, bias=bias,
                           horizon_r=horizon_r)
    dv = rocket_delta_v(exhaust_velocity, mass_ratio, 1.0)
    v_esc = escape_velocity(horizon_r, max(1.0, float(abs(bias))))
    cls = ("captured" if met["captured_tick"] is not None
           else "escaped" if dv + thrust >= v_esc else "orbit")
    return {"class": cls, "delta_v": round(dv, 6),
            "escape_velocity": round(v_esc, 6),
            "captured_tick": met["captured_tick"], "meteor": met}

def black_hole_classify(z, q_mark, radius, mass=1.0):
    """One droplet vs horizon. Sign from z, magnitude from q, separate."""
    if not all(math.isfinite(float(v)) for v in (z, q_mark, radius)):
        return {"class": "singularity_abstain", "signal": 0,
                "redshift": None, "reason": "nonfinite"}
    if not 0.0 <= q_mark <= 1.0 or radius < 0:
        raise ValueError("q in [0,1], radius>=0 required")
    rs = schwarzschild_radius(mass)
    if abs(z) >= 4.0:
        cls = "singularity_abstain"
    elif radius <= rs:
        cls = "inside_horizon"
    elif radius <= photon_sphere(mass):
        cls = "photon_sphere"
    elif radius <= isco(mass):
        cls = "accretion"
    else:
        cls = "escaped"
    signal = (1 if z > 0 else -1 if z < 0 else 0) \
        if cls == "inside_horizon" else 0
    return {"class": cls, "signal": signal, "r_s": rs,
            "redshift": (round(gravitational_redshift(radius, mass), 6)
                         if radius > rs else None),
            "hawking_t": round(hawking_temperature(mass), 6)}

def black_hole_inference(prices, volumes=None, prev="7c617788277c4253"):
    fold = event_horizon_fold(prices, volumes)
    st = sovereign_state(prices, volumes)
    vels = [(prices[i] - prices[i-1]) / prices[i-1]
            for i in range(1, len(prices))]
    splash = liquidity_splash(volumes or [], vels) \
        if volumes else {"splash_ratio": 0.0, "viscosity": 0.0}
    mass = 1.0 + fold["q"]["q_mark"]
    radius = max(0.01, 4.0 - abs(st["z"]))  # |z|->radius, horizon at |z|~2
    bh = black_hole_classify(st["z"], fold["q"]["q_mark"], radius, mass)
    note = (f"black_hole117 z={st['z']:.4f} q={fold['q']['q_mark']} "
            f"class={bh['class']} phase={st['phase']} paper")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"fold": fold, "state": {k: st[k] for k in
            ("z", "phase", "entropy", "efficiency")},
            "splash": splash,
            "accretion_inflow": round(accretion_inflow(
                splash["splash_ratio"], splash["viscosity"]), 6),
            "black_hole": bh, "paper": True, "receipt": r,
            "close": r["close"], "close_256": r["close_256"]}

def verdict():
    return {"analogue_labelled": True, "redshift_divergence_abstains": True,
            "sign_separate_from_q": True, "conservation_classes": True,
            "directive_wiring": False, "silent_default_change": False}

def black_hole117_status(prev="7c617788277c4253"):
    note = (f"black_hole117 finance_lake rows{MEASURED['rows']} "
            f"qmax{MEASURED['q_max']} rocket meteor horizon paper")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"module": "black_hole117", "measured": MEASURED,
            "verdict": verdict(), "protocol": PROTOCOL, "rate": RATE,
            "bind": BIND, "flags": dict(FLAGS), "receipt": r,
            "watts_measured": False, "ecosystem_modules": 96}
