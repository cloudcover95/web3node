# Prototype Bench Note

Protocol: goldend-osai-omega/1

The unified prototype test bench (consensus + math + training phase gate) lives in:

**cloudcover95/JuniorHome** → `kernel/bench/prototype_test_bench.py`

web3node math inference (ternary / dynamical) is called as a local stub from that bench. Replace the stub with the real local entry point when ready. No model pull. Loopback only.
