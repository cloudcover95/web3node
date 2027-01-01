# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import step as S
def packet(rows=None, query=None, split="t243"):
    q = query if query is not None else [1] * 64
    if rows is None:
        rows = []
        for k, p in enumerate(S.PLANES):
            flip = (1 << (k * 8)) - 1
            rows.append((p, ((1 << 64) - 1) ^ flip,
                         flip, 500))
    return S.prepare_case(q, rows, split)
class T(unittest.TestCase):
    def test_score_identity(self):
        a = [1, -1, 0, 1] + [0] * 60
        b = [1, 1, 0, -1] + [0] * 60
        pa, na = S.masks(a); pb, nb = S.masks(b)
        dot = sum(x * y for x, y in zip(a, b))
        ham = sum(abs(x - y) for x, y in zip(a, b))
        self.assertEqual(S.score(pa, na, pb, nb),
                         11 * dot - 9 * ham)
    def test_pack_gaia_ms(self):
        pos, neg = S.masks([0, 1, -1, 0] + [0] * 60)
        self.assertTrue(S.pack_masks(pos, neg)
                        .startswith("24"))
        self.assertTrue(S.pack_masks(pos, neg, "ms")
                        .startswith("49"))
    def test_etched_full(self):
        st, rec = S.run(S.initial_state(), packet())
        self.assertEqual(rec["decision"], "etched")
        self.assertEqual(rec["vote_mask"], 63)
        self.assertEqual(rec["present_mask"], 63)
        self.assertTrue(S.verify(rec))
        self.assertEqual(st.seq, 1); self.assertEqual(
            st.prev_close, rec["close"])
    def test_absent_null(self):
        p = packet(rows=[("os", (1 << 64) - 1, 0, 1)])
        _, rec = S.run(S.initial_state(), p)
        self.assertIsNone(rec["scores"]["vault"])
        self.assertEqual(rec["present_mask"], 1)
        self.assertEqual(rec["decision"], "held")
    def test_no_present_passed(self):
        _, rec = S.run(S.initial_state(),
                       packet(rows=[]))
        self.assertEqual(rec["decision"], "passed")
        self.assertIsNone(rec["plane"])
        self.assertIsNone(rec["i2s_hex"])
    def test_gate_tie_photon(self):
        # score == -320: construct via class_code and
        # a work tuple directly at decide step
        w = S.run_steps(packet(), 4)
        w = w._replace(best_score=-320)
        self.assertEqual(S.step_decide(w).decision, 1)
        self.assertEqual(S.class_code(-320), 1)
    def test_pore_deny_held(self):
        rows = [("os", (1 << 64) - 1, 0, 1),
                ("vault", (1 << 64) - 1, 0, 1)]
        _, rec = S.run(S.initial_state(),
                       packet(rows=rows))
        self.assertEqual(rec["decision"], "held")
        self.assertNotEqual(rec["vote_mask"], 63)
    def test_refusals(self):
        with self.assertRaises(ValueError):
            S.prepare_case([1.0] * 64, [], "t")
        with self.assertRaises(ValueError):
            S.prepare_case([True] * 64, [], "t")
        with self.assertRaises(ValueError):
            packet(rows=[("os", 1, 1, 0)])
        with self.assertRaises(ValueError):
            packet(rows=[("os", 1, 0, 0),
                         ("os", 2, 0, 0)])
        with self.assertRaises(ValueError):
            packet(rows=[("nope", 1, 0, 0)])
        with self.assertRaises(ValueError):
            S.variables({"gate": 0})
        with self.assertRaises(ValueError):
            S.variables({"nope": 1})
    def test_steps_individual(self):
        p = packet()
        w = S.step_ingest(p)
        self.assertEqual(w.decision, -1)
        w = S.step_score(w)
        self.assertEqual(w.best_score, 11 * 64)
        w = S.step_fold(w)
        self.assertEqual(len(w.reflect), 4)
        w = S.step_pore(w)
        self.assertEqual(w.vote_mask, 63)
        w = S.step_decide(w)
        self.assertEqual(w.decision, 0)
        self.assertEqual([s[1] for s in S.STEPS],
            ["ingest", "score", "fold", "pore",
             "decide", "record"])
    def test_summary_no_record(self):
        s = S.summary(packet())
        self.assertIsNone(s["close"])
        self.assertFalse(s["record"])
        self.assertEqual(s["decision"], "etched")
    def test_chain_and_fork(self):
        p = packet(); s0 = S.initial_state()
        s1, a = S.run(s0, p)
        _, b = S.run(S.fork(s0), p)
        self.assertEqual(a["close_256"], b["close_256"])
        s2, c = S.run(s1, p)
        self.assertEqual(c["prev_close"], a["close"])
        self.assertEqual(c["seq"], 1)
        self.assertEqual(s2.etched, 2)
    def test_batch(self):
        st, counts, last = S.run_batch(
            S.initial_state(), [packet()] * 3)
        self.assertEqual(counts, (3, 0, 0, 0))
        self.assertEqual(st.seq, 3)
        self.assertTrue(S.verify(last))
    def test_bench(self):
        b = S.bench(400)
        self.assertEqual(b["denominator"], 400)
        self.assertEqual(b["step_denominator"], 2400)
        self.assertEqual(b["clone_identical"], 400)
        self.assertTrue(b["summary_parity"])
        self.assertEqual(sum(b["counts"].values()), 400)
        self.assertEqual(b["close"], S.bench(400)["close"])
    def test_audit(self):
        a = S.audit()
        self.assertEqual(a["step_denominator"], 6)
        self.assertEqual(a["bool_hot_path"], 0)
        self.assertEqual(a["seal_per_step"], 0)
        self.assertFalse(any(a["flags"].values()))
        self.assertEqual(a["junior_svd"], 0)
if __name__ == "__main__":
    unittest.main()
