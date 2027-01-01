# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                ".."))
import boxes as b

Q = [1, -1, 0, 1] * 16
def rows(split="t1"):
    return [b.row(p, Q, 1000, split) for p in b.PLANES]

class T(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(set(b.BOXES), set(b.KINDS))
        self.assertEqual(len(b.KINDS), 6)
    def test_each_box_seals(self):
        for kind in b.KINDS:
            env = b.inference(kind, Q, rows(), "t1")
            self.assertTrue(b.verify_box(env), kind)
            self.assertEqual(env["kind"], kind)
            self.assertEqual(env["record"]["schema"],
                             b.RECORD)
            self.assertFalse(env["train"])
            self.assertEqual(env["junior_svd"], 0)
    def test_clone_identical_then_diverge(self):
        box = b.GlassBox("t1"); fork = box.clone()
        a = box(Q, rows()); c = fork(Q, rows())
        self.assertEqual(a["close_256"], c["close_256"])
        a2 = box(Q, rows())
        self.assertEqual(a2["step"], 1)
        self.assertEqual(a2["prev"], a["record"]["close"])
        self.assertNotEqual(a2["close_256"],
                            c["close_256"])
    def test_absent_null(self):
        env = b.inference("glass", Q, rows()[:2], "t1")
        rec = env["record"]
        self.assertIsNone(rec["scores"]["stock"])
        self.assertEqual(rec["present_mask"], 0b000011)
    def test_gaia_ms(self):
        pos, neg = b.masks([0, 1, -1, 0] + [0] * 60)
        self.assertEqual(b.pack_masks(pos, neg)[:2], "24")
        self.assertEqual(
            b.pack_masks(pos, neg, "ms")[:2], "49")
    def test_score_gate_tie(self):
        # identical vec: A=48,O=0,Z=0 -> 528 etched;
        # inverted: O=48 -> -1392 passed
        pos, neg = b.masks(Q)
        self.assertEqual(b._score(pos, neg, pos, neg), 528)
        self.assertEqual(b._score(pos, neg, neg, pos), -1392)
        self.assertEqual(b._class(-320), "photon")
    def test_float_bool_refused(self):
        with self.assertRaises(ValueError):
            b.row("os", [1.0] * 64, 0, "t1")
        with self.assertRaises(ValueError):
            b.row("os", [True] * 64, 0, "t1")
        with self.assertRaises(ValueError):
            b.GlassBox("t1")(Q, rows(), query_mag_milli=1.5)
    def test_split_and_tamper_refused(self):
        with self.assertRaises(ValueError):
            b.inference("mem", Q, rows("other"), "t1")
        r = rows(); r[0] = dict(r[0], pos=999)
        with self.assertRaises(ValueError):
            b.inference("mem", Q, r, "t1")
    def test_summary_not_record(self):
        box = b.VaultBox("t1")
        qp, qn = b.masks(Q)
        s = box.summary(qp, qn,
                        b.prepare(rows(), "t1"))
        self.assertIsNone(s["close"])
        self.assertFalse(s["record"])
        self.assertEqual(box.receipt()["step"], 0)
    def test_horizon_held(self):
        box = b.HorizonBox("t1", state=(1000, 500, 0))
        env = box(Q, rows())  # radius == r_s tie
        self.assertEqual(env["decision"], "held")
        self.assertEqual(env["record"]["diag"]["class"],
                         "horizon_tie_held")
    def test_rain_tie_held(self):
        env = b.inference("rain", Q, rows(), "t1")
        self.assertEqual(
            env["record"]["diag"]["tie_held"], 1)
        self.assertEqual(env["decision"], "held")
    def test_mem_abstain_counted(self):
        box = b.MemBox("t1")
        inv = [-t for t in Q]
        env = box(inv, rows())
        d = env["record"]["diag"]
        self.assertEqual(d["abstained"], 1)
        self.assertEqual(d["held_unetched"], 1)
        self.assertEqual(d["denominator"], 1)
    def test_octants_sum(self):
        qp, qn = b.masks(Q)
        octs = b._oct_scores(qp, qn, qp, qn)
        self.assertEqual(sum(octs),
                         b._score(qp, qn, qp, qn))
    def test_audit_bench(self):
        a = b.audit(); self.assertTrue(b.verify(a))
        self.assertEqual(a["flag_mask"], 0)
        r1 = b.bench(40); r2 = b.bench(40)
        self.assertEqual(r1["close_256"], r2["close_256"])
        self.assertEqual(r1["clone_identical"], 240)
        self.assertEqual(r1["denominator"], 240)

if __name__ == "__main__":
    unittest.main()
