# SPDX-License-Identifier: MIT
import copy, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pulse_box as B

def fixture():
    q = [1, -1, 0, 1] * 16
    rows = [B.row(p, list(q), 500, "t230") for p in B.PLANES]
    rows[1] = B.row("vault", [0] * 64, 500, "t230")
    return q, rows

def box():
    return B.PulseBlackbox("t230", B.pulsar_state(5000, 10, 200, 0),
                           B.nova_state(900, 1000, 1),
                           B.horizon_state(500, 4000))

class T(unittest.TestCase):
    def test_core_parity(self):
        self.assertEqual(B.bench()["close"], "c18ddb3beb01d1e9")
        self.assertEqual(B.bench()["counts"]["etched"], 137)
    def test_record_parity(self):
        q, rows = fixture()
        env = box()(q, rows)
        rec = B.infer(q, rows, "t230", B.pulsar_state(5000, 10, 200, 0),
                      B.nova_state(900, 1000, 1), B.horizon_state(500, 4000))
        self.assertEqual(env["record"], rec)
    def test_clone_identical(self):
        q, rows = fixture(); a = box(); f = a.clone()
        self.assertEqual(a(q, rows)["close_256"], f(q, rows)["close_256"])
    def test_clone_diverges(self):
        q, rows = fixture(); a = box(); f = a.clone()
        a(q, rows)
        self.assertNotEqual(a.receipt()["close"], f.receipt()["close"])
        self.assertEqual(f.receipt()["step"], 0)
    def test_clone_independent(self):
        a = box(); f = a.clone(); f._nova["accreted_milli"] = 1
        self.assertEqual(a._nova["accreted_milli"], 900)
    def test_envelope_verify_tamper(self):
        q, rows = fixture(); env = box()(q, rows)
        self.assertTrue(B.verify_box(env))
        bad = copy.deepcopy(env); bad["decision"] = "etchedX"
        self.assertFalse(B.verify_box(bad))
    def test_one_shot(self):
        q, rows = fixture()
        env = B.inference(q, rows, "t230", B.pulsar_state(5000, 10, 200, 0),
                          B.nova_state(900, 1000, 1), B.horizon_state(500, 4000))
        self.assertTrue(B.verify_box(env)); self.assertEqual(env["step"], 0)
    def test_state_advances(self):
        q, rows = fixture(); a = box(); e1 = a(q, rows); e2 = a(q, rows)
        self.assertEqual((e1["step"], e2["step"]), (0, 1))
        self.assertEqual(e2["prev"], e1["record"]["close"])
    def test_audit_flags(self):
        a = B.box_audit()
        self.assertTrue(all(v is False for v in a["flags"].values()))
        self.assertEqual(a["junior_svd"], 0); self.assertFalse(a["train"])
    def test_bench_clone(self):
        b = B.box_bench(); self.assertEqual(b["clone_identical"], 400)
        self.assertEqual(sum(b["counts"].values()), 400)
        self.assertEqual(b["core_close"], "c18ddb3beb01d1e9")
        self.assertEqual(b["close"], B.box_bench()["close"])
    def test_standalone_source(self):
        src = pathlib.Path(B.__file__).read_text()
        self.assertNotIn("import pulse", src)
        self.assertNotIn("from pulse", src)
    def test_sealed_and_float_refused(self):
        with self.assertRaises(Exception):
            B.PulseBlackbox("t230", B.pulsar_state(5000, 10),
                            B.nova_state(1), B.horizon_state(500, 4000),
                            {"gate320": 0})
        with self.assertRaises(Exception):
            B.pulsar_state(5000.0, 10)

if __name__ == "__main__":
    unittest.main()
