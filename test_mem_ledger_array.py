#!/usr/bin/env python3
# filepath: test_mem_ledger_array.py
# SPDX-License-Identifier: MIT
"""Stage137 close-linked memory tests: chain, custody, registry."""
import copy, os, sys, unittest
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import mem_ledger_array as M
import inference_ledger_pipeline as P


class MemLedgerArray(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bench = os.environ.get("WEB3NODE_BENCH_ROOT", ROOT)
        try:
            cls.records, cls.summary, cls.close, cls.close256 = \
                M.evaluate(bench)
        except (FileNotFoundError, OSError):
            raise unittest.SkipTest("corpus absent")
        cls.bench = bench

    def test_registry_extended_controlled(self):
        self.assertEqual(len(M.REGISTRY), 32)
        self.assertEqual(len(M.MEM_REGISTRY), 8)
        snap = M.resolve_vars({"mem_context_topk": 16})
        self.assertEqual(snap["mem_context_topk"], 16)
        self.assertFalse(snap["train"])

    def test_unknown_sealed_range_raise(self):
        with self.assertRaises(P.VariableViolation):
            M.resolve_vars({"nope": 1})
        with self.assertRaises(P.VariableViolation):
            M.resolve_vars({"train": True})
        with self.assertRaises(P.VariableViolation):
            M.resolve_vars({"mem_context_topk": 999})

    def test_chain_linked_and_tamper_raises(self):
        s = self.summary
        self.assertEqual(s["anchor_entries"], 32)
        self.assertEqual(s["chain_records"], 5)
        self.assertTrue(s["chain_verified"])
        self.assertEqual(self.records[0]["prev_close"],
                         s["anchor_tip_close"])
        tip = M.verify_chain(self.records, s["anchor_tip_close"])
        self.assertEqual(tip, s["chain_tip_close"])
        bad = copy.deepcopy(self.records)
        bad[2]["metrics_milli"]["cumulative"] += 1
        with self.assertRaises(M.ChainViolation):
            M.verify_chain(bad, s["anchor_tip_close"])

    def test_fusion_beats_vault_baseline(self):
        s = self.summary
        self.assertEqual(s["tile_acc_milli"], 579)
        self.assertEqual(s["vault_baseline_milli"], 579)
        self.assertGreater(s["fused_acc_milli"], s["tile_acc_milli"])
        self.assertEqual(s["lambda_source"],
                         "inner_validation_max_acc")

    def test_memory_and_polyp_context(self):
        s = self.summary
        self.assertGreater(s["memory_only_acc_milli"], 500)
        self.assertGreaterEqual(s["polyp_open_fused_acc_milli"],
                                s["polyp_open_tile_acc_milli"])
        self.assertGreater(s["longform_context_share_milli"], 0)

    def test_records_ledger_shape(self):
        for r in self.records:
            self.assertEqual(r["schema"], "juniorllm-inference-run/1")
            self.assertEqual(r["source"], "mem_ledger_array")
            self.assertFalse(r["train"])
            self.assertEqual(r["weights_state"], "weights_absent")
            self.assertIn("mem_context_topk", r["variables"])
            self.assertIn("prev_close", r)

    def test_deterministic_close(self):
        _r, _s, close2, close256_2 = M.evaluate(self.bench)
        self.assertEqual(self.close, close2)
        self.assertEqual(self.close256, close256_2)
        self.assertTrue(self.close256.startswith(self.close))


if __name__ == "__main__":
    unittest.main(verbosity=1)
