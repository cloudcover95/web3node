# SPDX-License-Identifier: MIT
import pathlib, random, sys, unittest
_here = pathlib.Path(__file__).resolve().parent
_cands = [_here, _here.parent, _here.parent / "web3230"]
if len(_here.parents) > 3:
    _cands.append(_here.parents[2] / "exports" / "web3230")
for _p in _cands:
    sys.path.insert(0, str(_p))
import pulse_opt as O
try:
    import pulse_box as B
except ImportError:
    B = None

def fixture():
    q = [1, -1, 0, 1] * 16
    rows = [O.row(p, list(q), 500, "t231") for p in O.PLANES]
    rows[1] = O.row("vault", [0] * 64, 500, "t231")
    return q, rows

def box():
    return O.PulseOptBox("t231", O.pulsar_state(5000, 10, 200, 0),
                         O.nova_state(900, 1000, 1),
                         O.horizon_state(500, 4000))

class T(unittest.TestCase):
    def test_bench_parity_close(self):
        b = O.bench()
        self.assertEqual(b["close"], "c18ddb3beb01d1e9")
        self.assertEqual(b["counts"]["etched"], 137)
        self.assertEqual(b["counts"]["held"], 263)
    def test_box_bench_parity_close(self):
        b = O.box_bench()
        self.assertEqual(b["close"], "eefe1883abc191ea")
        self.assertEqual(b["clone_identical"], 400)
        self.assertEqual(b["core_close"], "c18ddb3beb01d1e9")
    @unittest.skipUnless(B, "pulse_box not beside")
    def test_record_envelope_parity(self):
        rng = random.Random(231)
        for _ in range(200):
            q = [rng.choice((-1, 0, 1)) for _ in range(64)]
            rows = []
            for p in B.PLANES:
                if rng.random() < 0.25: continue
                rows.append(B.row(p, [rng.choice((-1, 0, 1))
                                      for _ in range(64)],
                                  rng.randrange(1000), "x"))
            pulse = B.pulsar_state(rng.randrange(1, 2000000),
                                   rng.randrange(2000),
                                   rng.randrange(1000),
                                   rng.randrange(1000),
                                   rng.choice((0, 1, 5)),
                                   rng.randrange(2000))
            nova = B.nova_state(rng.randrange(2000), 1000,
                                rng.randrange(3))
            hor = B.horizon_state(rng.randrange(1, 1000),
                                  rng.randrange(4000))
            self.assertEqual(B.infer(q, rows, "x", pulse,
                                     nova, hor),
                             O.infer(q, rows, "x", pulse,
                                     nova, hor))
            ba = B.PulseBlackbox("x", pulse, nova, hor)
            bb = O.PulseOptBox("x", pulse, nova, hor)
            for _ in range(3):
                self.assertEqual(ba(q, rows), bb(q, rows))
    def test_vote_state_flag_masks(self):
        q, rows = fixture()
        qp, qn = O.masks(q)
        s = box().summary(qp, qn, O.prepare(rows, "t231"))
        self.assertEqual(s["flag_mask"], 0)
        self.assertEqual(s["close"], None)
        self.assertEqual(s["summary_only"], 1)
        self.assertTrue(0 <= s["vote_mask"] <= 63)
        self.assertEqual(s["decision_code"] == 0,
                         s["vote_mask"] == 63)
        for v in s.values():
            self.assertIsNot(type(v), bool)
    def test_fold_bit_sliced(self):
        rng = random.Random(7)
        for _ in range(200):
            entries = []
            for i in range(rng.randrange(7)):
                pos = neg = 0
                for j in range(64):
                    v = rng.choice((-1, 0, 1))
                    if v == 1: pos |= 1 << j
                    elif v == -1: neg |= 1 << j
                entries.append((i, pos, neg, 0))
            fp, fn = O.fold_masks(entries)
            np_ = nn = 0
            for j in range(64):
                c = sum((1 if e[1] >> j & 1 else
                         -1 if e[2] >> j & 1 else 0)
                        for e in entries)
                if c > 0: np_ |= 1 << j
                elif c < 0: nn |= 1 << j
            self.assertEqual((fp, fn), (np_, nn))
    def test_pack_table(self):
        self.assertEqual(O.pack_masks(0b1010, 0b0101),
                         O.pack_masks(0b1010, 0b0101))
        pos, neg = O.masks([0, 1, -1, 0] + [0] * 60)
        self.assertTrue(O.pack_masks(pos, neg)
                        .startswith("24"))
        self.assertTrue(O.pack_masks(pos, neg, "ms")
                        .startswith("49"))
        with self.assertRaises(ValueError):
            O.pack_masks(1, 1)
    def test_clone_tuple_state(self):
        q, rows = fixture(); a = box(); f = a.clone()
        self.assertEqual(a(q, rows)["close_256"],
                         f(q, rows)["close_256"])
        a(q, rows)
        self.assertNotEqual(a.receipt()["close"],
                            f.receipt()["close"])
        self.assertIs(type(a._pulse), tuple)
    def test_batch_summary_matches_full(self):
        q, rows = fixture()
        qp, qn = O.masks(q)
        prepared = O.prepare(rows, "t231")
        pulse = O.pulse_raw(5000, 10, 200, 0)
        nova = O.nova_raw(900, 1000, 1)
        hor = O.horizon_raw(500, 4000)
        out = O.infer_batch([(qp, qn, prepared)] * 4,
                            pulse, nova, hor)
        rec = O.infer_masks(qp, qn, prepared, pulse,
                            nova, hor)
        self.assertEqual(len(out), 4)
        self.assertEqual(O.DECISIONS[out[0][0]],
                         rec["decision"])
        self.assertEqual(out[0][4], rec["best_score"])
    def test_audit_no_bool_hot_path(self):
        a = O.audit()
        self.assertEqual(a["bool_hot_path"], 0)
        self.assertEqual(a["flag_mask"], 0)
        self.assertEqual(a["metal"]["bool_arrays"], 0)
        self.assertEqual(a["metal"]["measured"], 0)
        self.assertTrue(all(v is False
                            for v in a["flags"].values()))
    def test_standalone_source(self):
        src = pathlib.Path(O.__file__).read_text()
        self.assertNotIn("import pulse", src)
        self.assertNotIn("copy.deepcopy", src)
        self.assertNotIn("import copy", src)
        for bad in ("import numpy", "import torch",
                    "linalg", "import socket"):
            self.assertNotIn(bad, src)
    def test_sealed_and_float_refused(self):
        with self.assertRaises(Exception):
            O.resolve_vars({"gate320": 0})
        with self.assertRaises(Exception):
            O.resolve_vars({"train": True})
        with self.assertRaises(Exception):
            O.pulse_raw(5000.0, 10)
        snap, _, dials = O.resolve_vars()
        self.assertIs(snap["train"], False)
        self.assertEqual(dials, (40, 3, 1, 500))

if __name__ == "__main__":
    unittest.main()
