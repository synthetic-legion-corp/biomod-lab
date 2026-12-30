import json, pathlib, unittest
from lab_automation_adapters import SimulatedLiquidHandler, SimulatedPlateReader, run_workcell
from lab_automation_adapters.sim import AdapterError
ROOT = pathlib.Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
    def test_workcell_complete(self):
        r = run_workcell(42); self.assertEqual(r["status"], "COMPLETE")
        self.assertEqual(len(r["readings"]), 4)
    def test_deterministic_digest(self):
        self.assertEqual(run_workcell(42)["digest"], run_workcell(42)["digest"])
    def test_volume_limit_refused(self):
        h = SimulatedLiquidHandler()
        with self.assertRaises(AdapterError): h.transfer("r", "A1", 5000.0)
        with self.assertRaises(AdapterError): h.transfer("r", "A1", 0.0)
    def test_door_interlock_aborts(self):
        r = run_workcell(42, fault="door")
        self.assertEqual(r["status"], "ABORTED_SAFETY"); self.assertIsNone(r["workcell_result"])
    def test_estop_latches_and_reset_rules(self):
        h = SimulatedLiquidHandler(); h.estop()
        with self.assertRaises(AdapterError): h.transfer("r", "A1", 10.0)
        with self.assertRaises(AdapterError): h.reset(acknowledged=False, operator="op-1")
        h.reset(acknowledged=True, operator="op-1")
        self.assertEqual(h.transfer("r", "A1", 10.0), 10.0)
    def test_reader_temperature_range(self):
        with self.assertRaises(AdapterError): SimulatedPlateReader().read("A1", temperature_c=200.0)
    def test_telemetry_hash_chain(self):
        h = SimulatedLiquidHandler(); h.transfer("r", "A1", 10.0); h.transfer("r", "A2", 10.0)
        self.assertEqual(h.telemetry[1]["prev"], h.telemetry[0]["digest"])
        self.assertTrue(all(f["simulation_only"] for f in h.telemetry))
    def test_example_and_schemas_parse(self):
        json.loads((ROOT/"examples/workcell.json").read_text())
        for s in (ROOT/"schemas").rglob("*.json"): json.loads(s.read_text())
if __name__ == "__main__": unittest.main()
