import copy, json, pathlib, unittest
from biomod_lab import validate_protocol, protocol_digest, simulate_protocol
from biomod_lab.errors import IRValidationError

EX = pathlib.Path(__file__).resolve().parents[1] / "examples" / "enzyme_stability_protocol.json"

class TestIR(unittest.TestCase):
    def setUp(self):
        self.proto = json.loads(EX.read_text())
    def test_example_validates(self):
        validate_protocol(self.proto)
    def test_digest_stable_and_sensitive(self):
        d1 = protocol_digest(self.proto)
        self.assertEqual(d1, protocol_digest(copy.deepcopy(self.proto)))
        p = copy.deepcopy(self.proto); p["steps"][0]["volume_ul"] = 26
        self.assertNotEqual(d1, protocol_digest(p))
    def test_rejects_unknown_op(self):
        p = copy.deepcopy(self.proto); p["steps"][0]["op"] = "explode"
        with self.assertRaises(IRValidationError): validate_protocol(p)
    def test_rejects_out_of_range_volume(self):
        p = copy.deepcopy(self.proto); p["steps"][0]["volume_ul"] = 5000
        with self.assertRaises(IRValidationError): validate_protocol(p)
    def test_rejects_duplicate_step_id(self):
        p = copy.deepcopy(self.proto); p["steps"][1]["step_id"] = p["steps"][0]["step_id"]
        with self.assertRaises(IRValidationError): validate_protocol(p)
    def test_rejects_unmapped_reagent(self):
        p = copy.deepcopy(self.proto); p["steps"][0]["reagent_id"] = "nope"
        with self.assertRaises(IRValidationError): validate_protocol(p)

class TestSim(unittest.TestCase):
    def setUp(self):
        self.proto = json.loads(EX.read_text())
    def test_deterministic(self):
        self.assertEqual(simulate_protocol(self.proto, seed=42),
                         simulate_protocol(self.proto, seed=42))
    def test_simulation_only_and_wells(self):
        r = simulate_protocol(self.proto, seed=42)
        self.assertTrue(r["simulation_only"])
        self.assertEqual(r["wells"]["B1"], 100)
        self.assertEqual(r["protocol_digest"], protocol_digest(self.proto))
    def test_sim_rejects_invalid(self):
        p = copy.deepcopy(self.proto); p["steps"][0]["volume_ul"] = -1
        with self.assertRaises(IRValidationError): simulate_protocol(p)

if __name__ == "__main__":
    unittest.main()
