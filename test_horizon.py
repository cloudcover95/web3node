# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.dirname(__file__))
import horizon as hz

def rec(kind="glass", best=100, margin=80, vote=63,
        present=63, decision="etched"):
    return {"kind": kind, "split_id": "s1",
            "decision": decision, "best_score": best,
            "margin": margin, "vote_mask": vote,
            "present_mask": present, "gate": -320}

class T(unittest.TestCase):
    def test_classes(self):
        self.assertEqual(hz.classify_box(None, None, 0, 0)[0],
                         "singularity_abstain")
        self.assertEqual(hz.classify_box(-321, 9, 63, 1)[0],
                         "inside_horizon")
        self.assertEqual(hz.classify_box(-320, 9, 63, 1)[0],
                         "horizon_tie_held")
        self.assertEqual(hz.classify_box(0, 0, 63, 1)[0],
                         "horizon_tie_held")
        self.assertEqual(hz.classify_box(0, 39, 63, 1)[0],
                         "photon_sphere")
        self.assertEqual(hz.classify_box(0, 40, 62, 1)[0],
                         "accretion")
        self.assertEqual(hz.classify_box(0, 40, 63, 1)[0],
                         "escaped")
    def test_physical(self):
        self.assertEqual(hz.classify_physical(500, 0)[0],
                         "singularity_abstain")
        self.assertEqual(hz.classify_physical(500, 999)[0],
                         "inside_horizon")
        self.assertEqual(hz.classify_physical(500, 1000)[0],
                         "horizon_tie_held")
        self.assertEqual(hz.classify_physical(500, 1500)[0],
                         "photon_sphere")
        self.assertEqual(hz.classify_physical(500, 2999)[0],
                         "accretion")
        self.assertEqual(hz.classify_physical(500, 3000)[0],
                         "escaped")
        self.assertIsNone(hz.classify_physical(500, 1000)[2])
        self.assertLessEqual(
            hz.classify_physical(500, 1001)[2], 2000)
    def test_all_kinds_same_class(self):
        for k in hz.KINDS:
            r = hz.align_record(rec(kind=k))
            self.assertEqual(r["class"], "escaped")
            self.assertTrue(hz.verify(r))
    def test_pulse_surface_no_horizon(self):
        r = hz.align_record(rec(kind="pulse"))
        self.assertTrue(r["surface"])
        self.assertFalse(r["event_horizon"])
        r = hz.align_record(rec(kind="horizon"))
        self.assertTrue(r["event_horizon"])
    def test_pulse_unlabelled_record(self):
        p = rec(); del p["kind"]
        self.assertEqual(hz.align_record(p)["kind"], "pulse")
    def test_decision_never_flipped(self):
        r = hz.align_record(rec(decision="held"))
        self.assertEqual(r["decision"], "held")
        self.assertEqual(r["held"], 1)
        self.assertFalse(r["decision_flipped"])
    def test_envelope_unwrap(self):
        r = hz.align_envelope({"record": rec()})
        self.assertEqual(r["kind"], "glass")
    def test_conservation(self):
        out = hz.align_many([rec(kind=k) for k in hz.KINDS])
        self.assertEqual(sum(out["counts"].values()), 7)
        self.assertEqual(out["denominator"], 7)
        self.assertTrue(hz.verify(out))
    def test_refusals(self):
        for bad in (rec(kind="nope"), rec(best=1.5),
                    rec(best=True), rec(decision="x")):
            with self.assertRaises(ValueError):
                hz.align_record(bad)
        bad = rec(); bad["gate"] = -319
        with self.assertRaises(ValueError):
            hz.align_record(bad)
        bad = rec(); bad["email"] = "x"
        with self.assertRaises(ValueError):
            hz.align_record(bad)
        a, b = rec(), rec(); b["split_id"] = "s2"
        with self.assertRaises(ValueError):
            hz.align_many([a, b])
    def test_bench_rerun(self):
        a, b = hz.bench(), hz.bench()
        self.assertEqual(a["close_256"], b["close_256"])
        self.assertEqual(a["denominator"], 2800)
        self.assertEqual(sum(a["counts"].values()), 2800)
    def test_audit(self):
        a = hz.audit()
        self.assertTrue(hz.verify(a))
        self.assertEqual(a["variables"]["gate"]["state"],
                         "sealed")
        self.assertFalse(a["train"])

if __name__ == "__main__":
    unittest.main()
