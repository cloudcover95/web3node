# SPDX-License-Identifier: MIT
"""pulse228 - pulsar / nova / event-horizon research
against web3node inference. Staged, candidate only.

Physics, plain: a pulsar is a rotating magnetized
neutron star; beams sweep past the observer, period P
lengthens as rotational energy spins down, glitches are
sudden spin-ups. A nova is a thermonuclear runaway in
hydrogen accreted onto a white dwarf; the envelope is
ejected, the white dwarf survives, so novae recur. A
supernova is a different event. Neither a pulsar nor a
nova has an event horizon: both have surfaces. An event
horizon belongs to a black hole (Schwarzschild radius
r_s=2GM/c^2; photon sphere 1.5 r_s; ISCO 3 r_s), or to
cosmology. Collapse of either object past its compactness
limit can form one; until then, no horizon.

So nothing here is "aligned" with an event horizon in
the physics sense. What exists in this stack already:
goldend black_hole117 (r_s=2m analogue units, photon
sphere, ISCO, redshift divergence -> abstain, Hawking,
accretion, classes conserve) and web3node
event_horizon_fold (7-feature polarity fold) plus
kinematic meteor capture. Pulsar and nova surfaces were
absent from the codebase (grep: zero hits outside legacy
extracts). This module adds them as labelled analogues
mapped onto web3node inference surfaces, never as
physics claims:

  pulsar beacon sweep   -> phase/clock scan, duty cycle
  spin-down Pdot        -> energy-budget decay, ageing
  glitch                -> phase jump -> abstain, resync
  millisecond recycling -> accretion-spun fast lane
  nova accretion        -> evidence pile-up toward gate
  nova ignition/eject   -> etch burst, envelope reset,
                           core (ledger) intact, recur
  event horizon         -> gate-320 boundary, tie and
                           inside held, never etched
  photon sphere         -> margin band, photon-held
  redshift divergence   -> abstention, never inf

web3node slot13; goldend slot28 protocol consumed,
never forked; registry 28 slots / 22 pin:live. Integer
milli only, float refused, scorer 11*dot-9*ham gate-320
tie photon-held, Gaia I2_S 0x24 internal / MS 0x49
export-labelled, close256-v1, JUNIOR_SVD=0, flags false
sealed, train=false, weights absent, Track C
deterministic labelled, analogue_only=true,
hardware_present=false. MIT stdlib pure no I/O.
Clone/run/test:
  python3 pulse.py
  python3 -m unittest test_pulse
AS IS, not responsible.
"""
from __future__ import annotations
import hashlib, json
SCHEMA = "web3-pulse/1"; DIM = 64; GATE = -320
FLAGS = {k: False for k in ("actuate", "advice", "etch",
 "executed", "fetch", "laser", "mint", "ml_kem",
 "model_pull", "parquet", "render", "socket", "spawn",
 "train", "ue5_launch")}
# alignment rows: physics -> web3node surface, status.
# analogue_only everywhere; horizon rows name the 117
# surface that already exists. No row claims physics.
ALIGN = (
 ("pulsar_beacon", "phase_clock_scan", "candidate"),
 ("pulsar_spindown", "energy_decay_ageing", "candidate"),
 ("pulsar_glitch", "phase_jump_abstain", "candidate"),
 ("pulsar_recycled_ms", "accretion_fast_lane", "candidate"),
 ("nova_accretion", "evidence_pileup_gate", "candidate"),
 ("nova_ignition", "etch_burst_reset_recur", "candidate"),
 ("event_horizon", "gate320_boundary_held", "black_hole117"),
 ("photon_sphere", "margin_band_photon_held", "black_hole117"),
 ("redshift_divergence", "abstain_never_inf", "black_hole117"),
 ("isco_accretion", "accretion_splash_viscosity", "black_hole117"),
)

def _int(name, v, lo=None):
    if isinstance(v, bool) or not isinstance(v, int):
        raise ValueError(name + " integer only")
    if lo is not None and v < lo:
        raise ValueError(name + " below floor")
    return v

def _seal(body):
    raw = json.dumps(body, sort_keys=True,
                     separators=(",", ":")).encode()
    h = hashlib.sha256(raw).hexdigest()
    return dict(body, close=h[:16], close_256=h)

def pulsar(period_us, pdot_e18, duty_milli=50,
           glitch_milli=0):
    """Rotating neutron star analogue. period_us integer
    microseconds; pdot_e18 = dP/dt in 1e-18 s/s units
    (typical normal pulsar ~1e3, millisecond ~1e-3 -> 0
    here, labelled underflow). Characteristic age
    tau = P/(2 Pdot), returned milli-years. No horizon:
    surface present."""
    _int("period_us", period_us, 1)
    _int("pdot_e18", pdot_e18, 0)
    _int("duty_milli", duty_milli, 0)
    _int("glitch_milli", glitch_milli, 0)
    if duty_milli > 1000:
        raise ValueError("duty_milli above 1000")
    cls = ("millisecond" if period_us < 10000 else
           "normal" if period_us < 10000000 else "slow")
    # tau_years = P_s / (2*pdot) / 3.156e7
    # milli-years = period_us*1e12 / (2*pdot_e18*3156)
    age = (period_us * 10**12 // (2 * pdot_e18 * 3156)
           if pdot_e18 else None)
    return _seal({
        "schema": SCHEMA, "kind": "pulsar",
        "period_us": period_us, "pdot_e18": pdot_e18,
        "class": cls, "duty_milli": duty_milli,
        "age_milli_years": age,
        "age_underflow": pdot_e18 == 0,
        "glitch": glitch_milli > 0,
        "action": ("abstain_resync" if glitch_milli > 0
                   else "phase_scan"),
        "event_horizon": False, "surface": True,
        "analogue_only": True})

def nova(accreted_milli, critical_milli=1000,
         eruptions=0):
    """White-dwarf accretion analogue. Evidence piles up
    toward a critical envelope; at/above it, ignition
    ejects the envelope and resets the pile, core intact,
    so the cycle recurs. Below: hold. No horizon."""
    _int("accreted_milli", accreted_milli, 0)
    _int("critical_milli", critical_milli, 1)
    _int("eruptions", eruptions, 0)
    fill = accreted_milli * 1000 // critical_milli
    ignite = accreted_milli >= critical_milli
    return _seal({
        "schema": SCHEMA, "kind": "nova",
        "accreted_milli": accreted_milli,
        "critical_milli": critical_milli,
        "fill_milli": fill,
        "state": "ignition_eject" if ignite else "accreting",
        "action": "etch_burst_reset" if ignite else "hold",
        "core_intact": True, "recurrent": eruptions > 0,
        "eruptions": eruptions + (1 if ignite else 0),
        "event_horizon": False, "surface": True,
        "analogue_only": True})

def horizon(mass_milli, radius_milli):
    """Black-hole boundary analogue, black_hole117 units
    r_s=2m. Classes conserve; inside/tie held, redshift
    divergence abstains, never inf. This is the only
    event horizon in the module."""
    _int("mass_milli", mass_milli, 1)
    _int("radius_milli", radius_milli, 0)
    rs = 2 * mass_milli
    if radius_milli == 0:
        cls = "singularity_abstain"
    elif radius_milli < rs:
        cls = "inside_horizon"
    elif radius_milli == rs:
        cls = "horizon_tie_held"
    elif 2 * radius_milli < 3 * rs:
        cls = "photon_sphere"
    elif radius_milli < 3 * rs:
        cls = "accretion"
    else:
        cls = "escaped"
    held = cls in ("singularity_abstain", "inside_horizon",
                   "horizon_tie_held", "photon_sphere")
    return _seal({
        "schema": SCHEMA, "kind": "horizon",
        "mass_milli": mass_milli, "radius_milli": radius_milli,
        "rs_milli": rs, "photon_milli": 3 * rs // 2,
        "isco_milli": 3 * rs, "class": cls,
        "action": "held" if held else "pass",
        "event_horizon": True, "surface": False,
        "analogue_only": True})

def score(a, b):
    """11*dot-9*ham_L1 over dim64 trits, gate-320."""
    for v in (a, b):
        if len(v) != DIM or any(
                isinstance(t, bool) or t not in (-1, 0, 1)
                for t in v):
            raise ValueError("dim64 trit only")
    dot = sum(x * y for x, y in zip(a, b))
    ham = sum(abs(x - y) for x, y in zip(a, b))
    s = 11 * dot - 9 * ham
    return s, ("etched" if s > GATE else
               "photon" if s == GATE else "passed")

def packet(p, n, h):
    """Trit dim64 packet from the three records: sign
    from class/state, magnitude milli outside. Gaia I2_S
    0x24 internal ([0,1,-1,0] -> 0x24), MS export-only."""
    vec = [0] * DIM
    vec[0] = 1 if p["action"] == "phase_scan" else -1
    vec[1] = 1 if n["state"] == "ignition_eject" else 0
    vec[2] = -1 if h["action"] == "held" else 1
    vec[3] = 1 if p["class"] == "millisecond" else 0
    vec[4] = 1 if n["recurrent"] else 0
    vec[5] = 1 if h["class"] == "escaped" else -1 \
        if h["class"] == "inside_horizon" else 0
    shift = ((p["class"] == "millisecond")
             + (n["state"] == "ignition_eject")
             + (h["action"] == "held"))
    for j in range(6, DIM):
        vec[j] = ((j * 7 + shift) % 3) - 1
    pos = sum(1 << j for j, t in enumerate(vec) if t == 1)
    neg = sum(1 << j for j, t in enumerate(vec) if t == -1)
    gaia = bytes(sum({0: 0, 1: 1, -1: 2}[vec[4 * i + k]]
                     << (2 * k) for k in range(4))
                 for i in range(16))
    return _seal({
        "schema": SCHEMA, "kind": "packet", "vec": vec,
        "pos_mask": pos, "neg_mask": neg,
        "mag_milli": min(1000, n["fill_milli"]),
        "gaia_hex": gaia.hex(), "ms_export_only": True,
        "flags": dict(FLAGS), "junior_svd": 0,
        "train": False, "weights_absent": True,
        "analogue_only": True, "hardware_present": False})

def align():
    return [{"physics": a, "web3node": b, "status": c,
             "analogue_only": True} for a, b, c in ALIGN]

def bench(n=400):
    """Deterministic synthetic bench. Counts conserve
    against n; no accuracy claim, no real sky data."""
    _int("n", n, 1)
    x = 228
    def rnd(m):
        nonlocal x
        x = (1103515245 * x + 12345) % (2**31)
        return x % m
    counts = {"etched": 0, "photon": 0, "passed": 0,
              "held": 0, "ignition": 0, "glitch": 0}
    ref = [1, 0, 1, 0, 0, 1] + [((j * 7) % 3) - 1
                                 for j in range(6, DIM)]
    for _ in range(n):
        p = pulsar(1000 + rnd(2000000), rnd(2000),
                   rnd(200), 1 if rnd(20) == 0 else 0)
        nv = nova(rnd(1600), 1000, rnd(3))
        hz = horizon(500, rnd(4000))
        pk = packet(p, nv, hz)
        _, cls = score(pk["vec"], ref)
        counts[cls] += 1
        counts["held"] += hz["action"] == "held"
        counts["ignition"] += nv["state"] == "ignition_eject"
        counts["glitch"] += p["glitch"]
    body = {"schema": SCHEMA, "n": n, "counts": counts,
            "denominator": n, "synthetic": True,
            "flags": dict(FLAGS), "junior_svd": 0,
            "train": False, "weights_absent": True,
            "analogue_only": True}
    return _seal(body)

if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
