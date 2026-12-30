import json, pathlib, unittest
from protein_expression import Condition, run_expression, search_conditions, simulate_condition
ROOT = pathlib.Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
    def test_search_covers_grid_and_ranks(self):
        ranked = search_conditions(42); self.assertEqual(len(ranked), 75)
        self.assertGreaterEqual(ranked[0]["usable_yield_mg_l"], ranked[-1]["usable_yield_mg_l"])
    def test_report_deterministic(self):
        self.assertEqual(run_expression(42)["digest"], run_expression(42)["digest"])
        self.assertEqual(run_expression(42)["best"], search_conditions(42)[0])
    def test_condition_validation(self):
        with self.assertRaises(ValueError): Condition("mars", 25, 0.5)
        with self.assertRaises(ValueError): Condition("ecoli", 60, 0.5)
        with self.assertRaises(ValueError): Condition("ecoli", 25, 2.0)
    def test_cooler_more_soluble(self):
        cool = simulate_condition(Condition("ecoli", 16, 0.5), 42)
        hot = simulate_condition(Condition("ecoli", 37, 0.5), 42)
        self.assertGreater(cool["soluble_fraction"], hot["soluble_fraction"])
    def test_bounds(self):
        for r in search_conditions(1):
            self.assertTrue(0.0 <= r["soluble_fraction"] <= 1.0)
            self.assertGreater(r["yield_mg_l"], 0.0); self.assertTrue(r["simulation_only"])
    def test_example_and_schemas_parse(self):
        json.loads((ROOT/"examples/expression_doe.json").read_text())
        for s in (ROOT/"schemas").rglob("*.json"): json.loads(s.read_text())
if __name__ == "__main__": unittest.main()
