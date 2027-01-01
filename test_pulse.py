# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pulse

class Pulse228(unittest.TestCase):
    def test_pulsar_no_horizon(self):
        p = pulse.pulsar(714000, 4000)
        self.assertFalse(p["event_horizon"]); self.assertTrue(p["surface"])
        self.assertEqual(p["class"], "normal")
    def test_millisecond_and_age(self):
        p = pulse.pulsar(3000, 0)
        self.assertEqual(p["class"], "millisecond")
        self.assertTrue(p["age_underflow"]); self.assertIsNone(p["age_milli_years"])
        q = pulse.pulsar(1000000, 1000)  # P=1s pdot=1e-15
        self.assertGreater(q["age_milli_years"], 10**7)
    def test_glitch_abstains(self):
        self.assertEqual(pulse.pulsar(500000, 10, 50, 1)["action"],
                         "abstain_resync")
    def test_nova_ignition_core_intact(self):
        n = pulse.nova(1200, 1000, 2)
        self.assertEqual(n["state"], "ignition_eject")
        self.assertTrue(n["core_intact"]); self.assertTrue(n["recurrent"])
        self.assertEqual(n["eruptions"], 3); self.assertFalse(n["event_horizon"])
    def test_nova_accreting_holds(self):
        n = pulse.nova(400)
        self.assertEqual(n["action"], "hold"); self.assertEqual(n["fill_milli"], 400)
    def test_horizon_classes(self):
        self.assertEqual(pulse.horizon(500, 0)["class"], "singularity_abstain")
        self.assertEqual(pulse.horizon(500, 500)["class"], "inside_horizon")
        self.assertEqual(pulse.horizon(500, 1000)["class"], "horizon_tie_held")
        self.assertEqual(pulse.horizon(500, 1400)["class"], "photon_sphere")
        self.assertEqual(pulse.horizon(500, 2000)["class"], "accretion")
        h = pulse.horizon(500, 4000)
        self.assertEqual(h["class"], "escaped"); self.assertTrue(h["event_horizon"])
    def test_float_refused(self):
        for fn in (lambda: pulse.pulsar(1.5, 1),
                   lambda: pulse.nova(1.0),
                   lambda: pulse.horizon(500, True)):
            self.assertRaises(ValueError, fn)
    def test_score_gate_tie_photon(self):
        a = [1] * 64
        s, cls = pulse.score(a, a); self.assertEqual(cls, "etched")
        # construct exact gate tie: dot/ham solving 11d-9h=-320
        b = [1] * 64
        for j in range(20): b[j] = -1   # dot 24 ham 40 -> 264-360=-96
        s, cls = pulse.score(a, b); self.assertEqual(s, -96)
        self.assertRaises(ValueError, lambda: pulse.score([2] * 64, a))
    def test_packet_gaia_and_flags(self):
        pk = pulse.packet(pulse.pulsar(3000, 0), pulse.nova(1200),
                          pulse.horizon(500, 4000))
        self.assertEqual(len(pk["vec"]), 64)
        self.assertEqual(len(bytes.fromhex(pk["gaia_hex"])), 16)
        self.assertFalse(any(pk["flags"].values()))
        self.assertEqual(pk["junior_svd"], 0); self.assertFalse(pk["train"])
    def test_align_analogue_only_and_bench(self):
        rows = pulse.align()
        self.assertEqual(len(rows), 10)
        self.assertTrue(all(r["analogue_only"] for r in rows))
        b1, b2 = pulse.bench(), pulse.bench()
        self.assertEqual(b1, b2)
        c = b1["counts"]
        self.assertEqual(c["etched"] + c["photon"] + c["passed"], 400)

if __name__ == "__main__":
    unittest.main()
