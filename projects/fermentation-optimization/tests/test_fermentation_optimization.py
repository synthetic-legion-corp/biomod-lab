import json, pathlib, unittest
from fermentation_optimization import Run, run_fermentation, search_runs, simulate_run
ROOT = pathlib.Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
    def test_search_covers_grid_and_ranks(self):
        ranked = search_runs(42); self.assertEqual(len(ranked), 81)
        self.assertGreaterEqual(ranked[0]["score"], ranked[-1]["score"])
    def test_best_near_optimum(self):
        best = run_fermentation(42)["best"]
        self.assertEqual(best["temperature_c"], 32.0); self.assertEqual(best["ph"], 6.8)
    def test_bounds_refused(self):
        with self.assertRaises(ValueError): Run(60, 6.8, 40, 1.0)
        with self.assertRaises(ValueError): Run(32, 2.0, 40, 1.0)
        with self.assertRaises(ValueError): Run(32, 6.8, 40, 9.0)
    def test_oxygen_starvation_penalty(self):
        starved = simulate_run(Run(32, 6.8, 15, 1.8), 42)
        fed = simulate_run(Run(32, 6.8, 40, 1.0), 42)
        self.assertLess(starved["titre_g_l"], fed["titre_g_l"])
    def test_report_deterministic(self):
        self.assertEqual(run_fermentation(42)["digest"], run_fermentation(42)["digest"])
    def test_example_and_schemas_parse(self):
        json.loads((ROOT/"examples/fermentation_doe.json").read_text())
        for s in (ROOT/"schemas").rglob("*.json"): json.loads(s.read_text())
if __name__ == "__main__": unittest.main()
