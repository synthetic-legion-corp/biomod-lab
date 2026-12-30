import json, pathlib, unittest
from biosensor_design import Design, evaluate_design, response, run_design, search_designs
ROOT = pathlib.Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
    def test_response_monotonic_and_midpoint(self):
        d = Design(1.0, 2.0, 0.0, 1.0)
        self.assertAlmostEqual(response(d, 1.0), 0.5)
        self.assertLess(response(d, 0.1), response(d, 1.0))
        self.assertLess(response(d, 1.0), response(d, 10.0))
        self.assertEqual(response(d, 0.0), 0.0)
    def test_design_validation(self):
        with self.assertRaises(ValueError): Design(0, 2, 0, 1)
        with self.assertRaises(ValueError): Design(1, 9, 0, 1)
        with self.assertRaises(ValueError): Design(1, 2, 0.5, 0.5)
        with self.assertRaises(ValueError): response(Design(1,2,0,1), -1)
    def test_lod_and_specificity(self):
        ev = evaluate_design(Design(1.0, 2.0, 0.01, 1.0), 42)
        self.assertIsNotNone(ev["lod"]); self.assertLess(ev["lod"], 1.0)
        self.assertGreater(ev["specificity"], 0.8)
    def test_search_ranks_lowest_lod_first(self):
        ranked = search_designs(42); self.assertEqual(len(ranked), 24)
        self.assertLessEqual(ranked[0]["lod"], ranked[-1]["lod"])
    def test_report_deterministic(self):
        self.assertEqual(run_design(42)["digest"], run_design(42)["digest"])
    def test_example_and_schemas_parse(self):
        json.loads((ROOT/"examples/sensor_design.json").read_text())
        for s in (ROOT/"schemas").rglob("*.json"): json.loads(s.read_text())
if __name__ == "__main__": unittest.main()
