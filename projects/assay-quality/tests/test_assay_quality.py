import json, pathlib, unittest
from assay_quality import cv_pct, plate_qc, run_qc, z_prime
ROOT = pathlib.Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
    def test_good_plate_passes(self):
        r = run_qc(42, "good"); self.assertEqual(r["status"], "PASS")
        self.assertGreaterEqual(r["z_prime"], 0.5)
    def test_poor_plate_fails_with_reasons(self):
        r = run_qc(42, "poor"); self.assertEqual(r["status"], "FAIL")
        self.assertTrue(r["fail_reasons"])
    def test_deterministic_digest(self):
        self.assertEqual(run_qc(42)["digest"], run_qc(42)["digest"])
    def test_z_prime_math(self):
        self.assertAlmostEqual(z_prime([100,100,100], [0,0,0]), 1.0)
        with self.assertRaises(ValueError): z_prime([5,5], [5,5])
    def test_cv_math(self):
        self.assertAlmostEqual(cv_pct([100,100,100]), 0.0)
        with self.assertRaises(ValueError): cv_pct([100])
    def test_edge_effect_flagged(self):
        qc = plate_qc([1000,1010,990,1005], [100,102,98,101],
                      edge_wells=[1300,1310], interior_wells=[1000,1005])
        self.assertIn("edge_effect", qc["fail_reasons"]); self.assertFalse(qc["passed"])
    def test_example_and_schemas_parse(self):
        json.loads((ROOT/"examples/plate_qc.json").read_text())
        for s in (ROOT/"schemas").rglob("*.json"): json.loads(s.read_text())
if __name__ == "__main__": unittest.main()
