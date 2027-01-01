# pulse box — blackbox clone

MIT. Single file `pulse_box.py`, stdlib only, no I/O.
Copy it anywhere; it runs alone. No import of
`pulse.py` / `pulse_infer.py`.

    python3 pulse_box.py
    python3 -m unittest test_pulse_box

Blackbox pattern, like goldend `blackbox.py`: one opaque
entry, internalized exact arithmetic, audit table,
receipt out. No socket, no model load, no SVD.

    box = PulseBlackbox(split_id, pulse, nova, horizon)
    env = box(query, rows)   # sealed envelope + record
    fork = box.clone()       # deep state fork
    env = inference(query, rows, split_id, pulse, nova,
                    horizon) # one-shot

State lives inside: phase, energy, accretion, eruptions,
step, prev close. Clones seal identical on identical
calls and diverge only through their own calls.

Core pass is pulse229 cloned exact — same
`juniorllm-inference-run/1` record, same bench close
`c18ddb3beb01d1e9`, parity tested. Scorer
`11*dot-9*ham`, gate-320, tie photon-held, pore
candidate deny=held not wired. Gaia I2_S `0x24`
internal, MS `0x49` export-labelled.

Physics `analogue_only`: pulsar/nova surfaces, no event
horizon; horizon is black-hole boundary `r_s=2m`. No sky
data, no accuracy claim. `JUNIOR_SVD=0`, flags false
sealed, `train=false`, weights absent. AS IS, not
responsible.
