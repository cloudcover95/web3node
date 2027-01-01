# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pulse_infer as pi

Q = [1, 0, -1, 0] + [((j * 7) % 3) - 1 for j in range(4, 64)]

def rows(n=6, split="s1"):
    return [pi.row(p, Q, 500, split)
            for p in pi.PLANES[:n]]

def states(**kw):
    pulse = pi.pulsar_state(kw.get("period", 5000),
                            kw.get("pdot", 100),
                            kw.get("duty", 200),
                            kw.get("phase", 10),
                            kw.get("glitch", 0))
    nova = pi.nova_state(kw.get("acc", 1200), 1000, 1)
    horizon = pi.horizon_state(500, kw.get("radius", 3500))
    return pulse, nova, horizon

class T(unittest.TestCase):
    def test_gaia_ms(self):
        pos, neg = pi.masks([0, 1, -1, 0] + [0] * 60)
        self.assertEqual(pi.pack_masks(pos, neg)[:2], "24")
        self.assertEqual(
            pi.pack_masks(pos, neg, "ms")[:2], "49")
    def test_vars_sealed(self):
        self.assertEqual(pi.resolve_vars()["gate320"], -320)
        for bad in ({"gate320": 0}, {"train": True},
                    {"nope": 1}, {"margin_thr": -1},
                    {"margin_thr": 1.5}):
            with self.assertRaises(pi.VariableViolation):
                pi.resolve_vars(bad)
    def test_float_refused(self):
        with self.assertRaises(ValueError):
            pi.pulsar_state(1.5, 0)
        with self.assertRaises(ValueError):
            pi.nova_state(0.5)
        with self.assertRaises(ValueError):
            pi.horizon_state(500, 1.0)
    def test_pulsar(self):
        p = pi.pulsar_state(5000, 100, 200, 10)
        self.assertEqual(p["class"], "millisecond")
        self.assertTrue(p["in_beam"])
        self.assertFalse(p["event_horizon"])
        self.assertEqual(p["energy_milli"], 990)
        g = pi.pulsar_state(5000, 0, 200, 10, 5)
        self.assertEqual(g["action"], "abstain_resync")
        self.assertTrue(g["age_underflow"])
    def test_nova_horizon(self):
        n = pi.nova_state(1000, 1000, 2)
        self.assertEqual(n["state"], "ignition_eject")
        self.assertTrue(n["core_intact"] and n["recurrent"])
        self.assertFalse(n["event_horizon"])
        self.assertEqual(pi.horizon_state(500, 1000)["class"],
                         "horizon_tie_held")
        self.assertEqual(pi.horizon_state(500, 0)["class"],
                         "singularity_abstain")
        self.assertEqual(pi.horizon_state(500, 3500)["action"],
                         "pass")
    def test_infer_etched_burst(self):
        # identical rows: margin 0, so relax candidate
        rec = pi.infer(Q, rows(), "s1", *states(),
                       overrides={"margin_thr": 0})
        self.assertEqual(rec["decision"], "etched")
        self.assertTrue(rec["nova_burst"])
        self.assertEqual(rec["nova_reset_milli"], 0)
        self.assertEqual(rec["present_mask"], 63)
        self.assertTrue(pi.verify(rec))
    def test_glitch_held(self):
        rec = pi.infer(Q, rows(), "s1", *states(glitch=3),
                       overrides={"margin_thr": 0})
        self.assertEqual(rec["decision"], "held")
        self.assertTrue(rec["abstain"])
        self.assertFalse(rec["nova_burst"])
    def test_absent_null(self):
        rec = pi.infer(Q, rows(2), "s1", *states())
        self.assertIsNone(rec["per_plane"]["stock"])
        self.assertEqual(rec["absent"],
                         ["notes", "media", "cad", "stock"])
        self.assertFalse(rec["votes"]["present"])
    def test_split_dup_refused(self):
        with self.assertRaises(ValueError):
            pi.infer(Q, rows(1, "other"), "s1", *states())
        with self.assertRaises(ValueError):
            pi.infer(Q, rows(1) + rows(1), "s1", *states())
    def test_bench_audit(self):
        b = pi.bench(400)
        c = b["counts"]
        self.assertEqual(c["etched"] + c["photon"]
                         + c["passed"] + c["held"], 400)
        self.assertEqual(b["denominator"], 400)
        self.assertEqual(pi.bench(400)["close"], b["close"])
        self.assertFalse(any(b["flags"].values()))
        a = pi.audit()
        self.assertEqual(len(a["align"]), 10)
        self.assertTrue(all(r["analogue_only"]
                            for r in a["align"]))

if __name__ == "__main__":
    unittest.main()
