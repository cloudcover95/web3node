#!/usr/bin/env python3
# filepath: test_inference_ledger_pipeline.py
# SPDX-License-Identifier: MIT
"""Variable-control + custody tests; corpus pass skips if absent.

Set WEB3NODE_BENCH_ROOT to a bench dir containing corpus/corpus.jsonl
to run the full calibrated pipeline test; registry/sealed tests run
anywhere with no corpus and no weights (train=false hard).
"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inference_ledger_pipeline as P
import corpus_ledger_feed as C
import vault_array as V

BENCH = os.environ.get("WEB3NODE_BENCH_ROOT", "")

class VariableControl(unittest.TestCase):
    def test_registry_rejects_unknown_and_out_of_range(self):
        for bad in ({"nope": 1}, {"tile_size": 99},
                    {"scorer_policy": "silent_flip"}):
            with self.assertRaises(P.VariableViolation):
                P.resolve_vars(bad)
    def test_sealed_vars_locked(self):
        for bad in ({"train": True}, {"model_pull": True},
                    {"jepa_lambda_milli": 750}, {"seed4_status": "RUN"},
                    {"gate320": 0}, {"pore_votes": 5}):
            with self.assertRaises(P.VariableViolation):
                P.resolve_vars(bad)
    def test_defaults_snapshot_close_stable(self):
        snap = P.resolve_vars()
        self.assertEqual(snap["tile_size"], 4)
        self.assertIs(snap["train"], False)
        self.assertEqual(len(P.snapshot_close(snap)), 16)
    def test_pore_route_six_votes(self):
        self.assertEqual(V.route([True] * 6), "routed")
        self.assertEqual(V.route([True] * 5 + [False]),
                         "abstain_labelled_fallback")
        with self.assertRaises(ValueError):
            V.route([True] * 5)
    def test_custody_refusals(self):
        with self.assertRaises(C.CustodyViolation):
            C.guard_corpus("wikitext")
        with self.assertRaises(C.CustodyViolation):
            C.guard_corpus("candidate6097")
        with self.assertRaises(C.CustodyViolation):
            C.run_seed4()
        self.assertTrue(all(v is False for v in C.FLAGS.values()))

@unittest.skipUnless(BENCH and os.path.exists(
    os.path.join(BENCH, "corpus/corpus.jsonl")), "corpus absent")
class CalibratedPipeline(unittest.TestCase):
    def test_pipeline_records_and_calibration(self):
        records, summary, close, close256 = P.run_pipeline(BENCH)
        self.assertLess(summary["calibrated"]["ece_milli"],
                        summary["uncalibrated_t1000"]["ece_milli"])
        for r in records:
            self.assertEqual(r["variables"], summary["variables"])
            self.assertIs(r["train"], False)
        self.assertTrue(close256.startswith(close))

if __name__ == "__main__":
    unittest.main()
