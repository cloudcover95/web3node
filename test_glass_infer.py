# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(
    os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glass_infer as G

def rows_all(vec, split="t"):
    return [G.row_vec(p, vec, 1000, split) for p in G.PLANES]

class T(unittest.TestCase):
    def test_identity_etched(self):
        q = []
        for j in range(64):
            q.append(1 if j % 3 == 0 else -1 if j % 5 == 0 else 0)
        r = G.infer(q, rows_all(q), "t")
        self.assertEqual(r["best_score"], 11 * sum(1 for x in q if x))
        self.assertEqual(r["etched_planes"], 6)
        self.assertTrue(G.verify(r))
    def test_decomp_sums(self):
        q = [1] * 32 + [-1] * 32
        row = [1 if j % 2 else -1 for j in range(64)]
        r = G.infer(q, [G.row_vec("notes", row, 5, "t")], "t")
        p = [x for x in r["planes"] if x["present"]][0]
        self.assertEqual(sum(o["score"] for o in p["octants"]),
                         p["score"])
        self.assertEqual(sum(o["score"] for o in p["shells"]),
                         p["score"])
        self.assertEqual(p["polyps_extended"]
                         + p["polyps_retracted"], 8)
    def test_absent_not_zero(self):
        r = G.infer([0] * 64, [], "t")
        self.assertEqual(r["decision"], "absent")
        self.assertEqual(len(r["absent"]), 6)
        self.assertTrue(all(p["score"] is None
                            for p in r["planes"]))
        self.assertEqual(r["addresses"], 768)
    def test_photon_tie(self):
        # agree3 opposite10 one-zero7: 33-290-63=-320
        q = [0] * 64; row = [0] * 64
        for j in range(3): q[j] = row[j] = 1
        for j in range(3, 13): q[j] = 1; row[j] = -1
        for j in range(13, 20): row[j] = 1
        r = G.infer(q, [G.row_vec("os", row, 1, "t")], "t")
        self.assertEqual(r["best_score"], -320)
        self.assertEqual(r["decision"], "photon")
        self.assertEqual(r["abstention"], "gate_tie_photon_held")
    def test_pack_gaia_ms(self):
        pos, neg = G.masks([0, 1, -1, 0] + [0] * 60)
        self.assertEqual(G.pack_masks(pos, neg)[:2], "24")
        self.assertEqual(G.pack_masks(pos, neg, "ms")[:2], "49")
        self.assertEqual(G.unpack_masks(G.pack_masks(pos, neg)),
                         (pos, neg))
        self.assertEqual(G.unpack_masks(
            G.pack_masks(pos, neg, "ms"), "ms"), (pos, neg))
        with self.assertRaises(ValueError):
            G.unpack_masks("ff" * 16)
    def test_refuse(self):
        with self.assertRaises(ValueError): G.masks([0.0] * 64)
        with self.assertRaises(ValueError): G.masks([0] * 63)
        bad = G.row_vec("os", [1] * 64, 1, "t"); bad["pos"] = 1
        with self.assertRaises(ValueError):
            G.infer([1] * 64, [bad], "t")
        with self.assertRaises(ValueError):
            G.infer([1] * 64, rows_all([1] * 64, "x"), "t")
        with self.assertRaises(G.VariableViolation):
            G.resolve_vars({"gate320": 0})
        with self.assertRaises(G.VariableViolation):
            G.resolve_vars({"train": True})
        with self.assertRaises(G.VariableViolation):
            G.resolve_vars({"nope": 1})
        with self.assertRaises(G.VariableViolation):
            G.resolve_vars({"margin_thr": 9999})
    def test_fold_reflect(self):
        pos, neg = G.masks([1] + [0] * 63)
        p2, _ = G.transform_masks(pos, neg, "reflect_x")
        self.assertEqual(p2, 1 << 3)
        p3, n3 = G.transform_masks(pos, neg, "invert")
        self.assertEqual((p3, n3), (neg, pos))
    def test_skeleton_bleach(self):
        q = [1] * 64
        r = G.infer(q, rows_all(q), "t")
        self.assertEqual(r["skeleton"]["b0"], 1)
        self.assertEqual(r["skeleton"]["b1"], 15 - 6 + 1)
        self.assertTrue(r["bleach"]["etched_after"])
        self.assertEqual(r["bleach"]["decay"], 0)
    def test_pore_held_margin(self):
        # identical planes: margin 0 < thr -> held, not etched
        q = [1] * 64
        r = G.infer(q, rows_all(q), "t")
        self.assertFalse(r["pore"]["votes"]["v3_margin"])
        self.assertEqual(r["decision"], "held")
        r2 = G.infer(q, rows_all(q), "t",
                     overrides={"margin_thr": 0})
        self.assertEqual(r2["decision"], "etched")
    def test_bench_flags(self):
        b = G.bench(); self.assertEqual(b, G.bench())
        self.assertEqual(b["n"], 400)
        self.assertEqual(sum(b[k] for k in
            ("etched", "held", "photon", "passed", "absent")), 400)
        self.assertEqual(b["plane_total"], 2400)
        self.assertFalse(any(G.FLAGS.values()))
        with open(G.__file__) as f: src = f.read()
        for bad in ("import numpy", "import torch", "linalg"):
            self.assertNotIn(bad, src)
if __name__ == "__main__":
    unittest.main()
