# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(
    os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glass_opt as O

def rows_all(vec, split="t"):
    return [O.row_vec(p, vec, 1000, split) for p in O.PLANES]
PAT = [1 if j % 3 == 0 else -1 if j % 5 == 0 else 0
       for j in range(64)]

class T(unittest.TestCase):
    def test_golden_parity221(self):
        # golden closes measured from stage221 glass_infer
        r = O.infer(PAT, rows_all(PAT), "t")
        self.assertEqual(r["close"], "e4701e4c4b8a13e5")
        self.assertEqual(r["close_256"],
            "e4701e4c4b8a13e50eb698ce5568af61127f9bcd6b"
            "077036b69fd6da37f28896")
        self.assertEqual(r["decision"], "held")
        self.assertTrue(O.verify(r))
        q2 = [1] * 32 + [-1] * 32
        rows = [O.row_vec(p, [1 if j % 2 else -1
                for j in range(64)], 5, "t")
                for p in ("os", "notes", "stock")]
        r2 = O.infer(q2, rows, "t", query_mag_milli=7, seq=3)
        self.assertEqual(r2["close"], "9b9318ffb4ee609f")
        self.assertEqual(r2["skeleton"]["b1"], 1)
    def test_bench_golden_both_modes(self):
        for summary in (False, True):
            b = O.bench(summary=summary)
            self.assertEqual(b["close"], "5b16ee73b1e030e0")
            self.assertEqual((b["etched"], b["held"],
                              b["plain_best_etched"],
                              b["absent_planes"]),
                             (310, 90, 400, 600))
            self.assertEqual(b, O.bench(summary=summary))
    def test_decomp_sums(self):
        q = [1] * 32 + [-1] * 32
        row = [1 if j % 2 else -1 for j in range(64)]
        r = O.infer(q, [O.row_vec("notes", row, 5, "t")], "t")
        p = [x for x in r["planes"] if x["present"]][0]
        self.assertEqual(sum(o["score"] for o in p["octants"]),
                         p["score"])
        self.assertEqual(sum(o["score"] for o in p["shells"]),
                         p["score"])
        self.assertEqual(p["polyps_extended"]
                         + p["polyps_retracted"], 8)
        # invert fold identity vs explicit transform score
        qp, qn = O.masks(q); rp, rn = O.masks(row)
        self.assertEqual(p["folds"]["invert"],
                         O.score_masks(qn, qp, rp, rn)["score"])
    def test_absent_photon(self):
        r = O.infer([0] * 64, [], "t")
        self.assertEqual(r["decision"], "absent")
        self.assertTrue(all(p["score"] is None
                            for p in r["planes"]))
        self.assertEqual(r["addresses"], 768)
        q = [0] * 64; row = [0] * 64
        for j in range(3): q[j] = row[j] = 1
        for j in range(3, 13): q[j] = 1; row[j] = -1
        for j in range(13, 20): row[j] = 1
        r = O.infer(q, [O.row_vec("os", row, 1, "t")], "t")
        self.assertEqual((r["best_score"], r["decision"]),
                         (-320, "photon"))
    def test_pack_morton(self):
        pos, neg = O.masks([0, 1, -1, 0] + [0] * 60)
        self.assertEqual(O.pack_masks(pos, neg)[:2], "24")
        self.assertEqual(O.pack_masks(pos, neg, "ms")[:2], "49")
        self.assertEqual(
            O.pack_masks(*O.masks(PAT)),
            "41182441100649108441120461900441")
        self.assertEqual(
            O.pack_masks(*O.masks(PAT), "ms"),
            "96614996655892651996645986255996")
        self.assertEqual(O.unpack_masks(O.pack_masks(pos, neg)),
                         (pos, neg))
        self.assertEqual(O.unpack_masks(
            O.pack_masks(pos, neg, "ms"), "ms"), (pos, neg))
        with self.assertRaises(ValueError):
            O.unpack_masks("ff" * 16)
    def test_refuse(self):
        with self.assertRaises(ValueError): O.masks([0.0] * 64)
        with self.assertRaises(ValueError): O.masks([0] * 63)
        bad = O.row_vec("os", [1] * 64, 1, "t"); bad["pos"] = 1
        with self.assertRaises(ValueError):
            O.infer([1] * 64, [bad], "t")
        bad2 = O.row_vec("os", [1] * 64, 1, "t")
        bad2["i2s_hex_ms"] = "00" * 16
        with self.assertRaises(ValueError):
            O.infer([1] * 64, [bad2], "t")
        with self.assertRaises(ValueError):
            O.infer([1] * 64, rows_all([1] * 64, "x"), "t")
        with self.assertRaises(ValueError):
            O.prepare_masks([("os", 1, 1, 0)], "t")
        with self.assertRaises(ValueError):
            O.prepare_masks([("os", 1, 0, 0),
                             ("os", 2, 0, 0)], "t")
        with self.assertRaises(O.VariableViolation):
            O.resolve_vars({"gate320": 0})
        with self.assertRaises(O.VariableViolation):
            O.resolve_vars({"train": True})
        with self.assertRaises(O.VariableViolation):
            O.resolve_vars({"nope": 1})
    def test_prepare_batch_summary_parity(self):
        rows = rows_all(PAT)
        prep = O.prepare(rows, "t")
        recs = O.infer_batch([O.masks(PAT)] * 3, prep, seq0=5)
        self.assertEqual([r["seq"] for r in recs], [5, 6, 7])
        self.assertTrue(all(O.verify(r) for r in recs))
        self.assertEqual(recs[0]["close"],
                         O.infer(PAT, rows, "t", seq=5)["close"])
        sm = O.summary_masks(*O.masks(PAT), prep)
        self.assertEqual((sm["decision"], sm["best_score"],
                          sm["margin"], sm["close"]),
                         ("held", 330, 0, None))
        self.assertTrue(sm["summary_not_record"])
        # summary-only prep: no pack, infer refuses labelled
        prep_np = O.prepare_masks(
            [(r["plane"], r["pos_mask"], r["neg_mask"],
              r["mag_milli"]) for r in rows], "t", pack=False)
        self.assertEqual(O.summary_masks(*O.masks(PAT),
                                         prep_np)["decision"],
                         "held")
        with self.assertRaises(ValueError):
            O.infer_masks(*O.masks(PAT), prep_np)
    def test_column_fold(self):
        # pos counts [2,1,0] vs neg [0,1,2] -> fp bit0 fn bit2
        present = [(0b011, 0b100), (0b001, 0b110)]
        self.assertEqual(O._column_fold(present), (0b001, 0b100))
        self.assertEqual(O._column_fold([]), (0, 0))
    def test_skeleton_bleach_pore(self):
        q = [1] * 64
        r = O.infer(q, rows_all(q), "t")
        self.assertEqual(r["skeleton"]["b0"], 1)
        self.assertEqual(r["skeleton"]["b1"], 15 - 6 + 1)
        self.assertTrue(r["bleach"]["etched_after"])
        self.assertEqual(r["decision"], "held")
        r2 = O.infer(q, rows_all(q), "t",
                     overrides={"margin_thr": 0})
        self.assertEqual(r2["decision"], "etched")
    def test_audit_flags_source(self):
        a = O.audit()
        self.assertFalse(any(O.FLAGS.values()))
        self.assertEqual(a["junior_svd"], 0)
        self.assertTrue(a["weights_absent"])
        with open(O.__file__) as f: src = f.read()
        for bad in ("import numpy", "import torch", "linalg",
                    "import socket", "urllib"):
            self.assertNotIn(bad, src)
if __name__ == "__main__":
    unittest.main()
