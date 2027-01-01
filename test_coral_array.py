#!/usr/bin/env python3
# filepath: test_coral_array.py
# SPDX-License-Identifier: MIT
"""Stage136 coral tests: custody, registry control, determinism."""
import os, sys, unittest
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import coral_array as K
import inference_ledger_pipeline as P


class Coral136(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bench = os.environ.get("WEB3NODE_BENCH_ROOT", ROOT)
        if not os.path.exists(os.path.join(bench, "corpus5445.jsonl")) and \
           not any(os.path.exists(os.path.join(bench, p)) for p in
                   ("results",)):
            raise unittest.SkipTest("corpus absent")
        try:
            cls.records, cls.summary, cls.close, cls.close256 = \
                K.evaluate(bench)
        except (FileNotFoundError, OSError):
            raise unittest.SkipTest("corpus absent")

    def test_registry_extended_controlled(self):
        self.assertEqual(len(K.REGISTRY), 24)
        self.assertEqual(len(K.CORAL_REGISTRY), 8)
        snap = K.resolve_vars({"bleach_loss_milli": 125})
        self.assertEqual(snap["bleach_loss_milli"], 125)
        self.assertFalse(snap["train"])

    def test_unknown_and_sealed_raise(self):
        with self.assertRaises(P.VariableViolation):
            K.resolve_vars({"nope": 1})
        with self.assertRaises(P.VariableViolation):
            K.resolve_vars({"train": True})
        with self.assertRaises(P.VariableViolation):
            K.resolve_vars({"bleach_loss_milli": 999})

    def test_polyp_gate_separates(self):
        s = self.summary
        self.assertGreater(s["polyp_open_acc_milli"],
                           s["polyp_retracted_acc_milli"] + 100)
        self.assertEqual(s["tile_acc_milli"], 579)

    def test_skeleton_persists(self):
        s = self.summary
        self.assertEqual(s["skeleton_b0"], 1)
        self.assertGreaterEqual(
            s["skeleton_weight_rank_agreement_milli"], 900)

    def test_bleaching_decay_admin(self):
        b = self.summary["bleaching_by_loss_milli"]
        self.assertGreater(b["0"]["legacy_top1_acc_milli"],
                           b["500"]["legacy_top1_acc_milli"])
        self.assertGreaterEqual(b["500"]["fragmented_milli"],
                                b["0"]["fragmented_milli"])
        self.assertEqual(b["0"]["connected_top1_acc_milli"], 715)

    def test_records_ledger_shape(self):
        self.assertEqual(len(self.records), 3)
        for r in self.records:
            self.assertEqual(r["schema"], "juniorllm-inference-run/1")
            self.assertEqual(r["source"], "coral_array136")
            self.assertFalse(r["train"])
            self.assertEqual(r["weights_state"], "weights_absent")
            self.assertIn("bleach_loss_milli", r["variables"])

    def test_deterministic_close(self):
        _r, _s, close2, close256_2 = K.evaluate(os.environ.get("WEB3NODE_BENCH_ROOT", ROOT))
        self.assertEqual(self.close, close2)
        self.assertEqual(self.close256, close256_2)
        self.assertTrue(self.close256.startswith(self.close))


if __name__ == "__main__":
    unittest.main(verbosity=1)
