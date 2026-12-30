"""Protein expression simulation (BioMod Lab project, sim only).

Synthetic design-of-experiments over host / temperature / induction
conditions for a generic recombinant protein. No sequences, no real
organism work: yields are a seeded mathematical model only.
"""
from __future__ import annotations
import hashlib, json, random

HOSTS = {"ecoli": 1.0, "yeast": 0.8, "cell_free": 0.55}
TEMP_RANGE_C = (16.0, 37.0)
INDUCTION_RANGE = (0.0, 1.0)  # relative inducer level

def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

class Condition:
    def __init__(self, host, temperature_c, induction):
        if host not in HOSTS: raise ValueError(f"unknown host {host}")
        if not TEMP_RANGE_C[0] <= temperature_c <= TEMP_RANGE_C[1]:
            raise ValueError("temperature outside simulated safe range")
        if not INDUCTION_RANGE[0] <= induction <= INDUCTION_RANGE[1]:
            raise ValueError("induction outside [0,1]")
        self.host, self.temperature_c, self.induction = host, float(temperature_c), float(induction)
    def as_dict(self):
        return {"host": self.host, "temperature_c": self.temperature_c, "induction": self.induction}

def simulate_condition(cond, seed=42):
    """Seeded yield/solubility model: cooler + moderate induction favours solubility."""
    rng = random.Random(seed + int(hashlib.sha256(repr((cond.host, cond.temperature_c, cond.induction)).encode()).hexdigest()[:8], 16) % 10000)
    temp_factor = 1.0 - abs(cond.temperature_c - 25.0) / 40.0
    induction_factor = 1.0 - abs(cond.induction - 0.5) * 0.8
    yield_mg_l = round(120.0 * HOSTS[cond.host] * temp_factor * induction_factor
                       * rng.uniform(0.95, 1.05), 4)
    solubility = round(max(0.0, min(1.0, 0.9 - (cond.temperature_c - 16.0) / 60.0
                                    - max(0.0, cond.induction - 0.6) * 0.5
                                    + rng.uniform(-0.02, 0.02))), 4)
    return {**cond.as_dict(), "yield_mg_l": yield_mg_l, "soluble_fraction": solubility,
            "usable_yield_mg_l": round(yield_mg_l * solubility, 4), "simulation_only": True}

def search_conditions(seed=42):
    """Deterministic grid search over the simulated condition space."""
    results = []
    for host in sorted(HOSTS):
        for temp in (16.0, 20.0, 25.0, 30.0, 37.0):
            for ind in (0.1, 0.3, 0.5, 0.8, 1.0):
                results.append(simulate_condition(Condition(host, temp, ind), seed))
    results.sort(key=lambda r: (-r["usable_yield_mg_l"], r["host"], r["temperature_c"], r["induction"]))
    return results

def run_expression(seed=42):
    ranked = search_conditions(seed)
    report = {"project": "protein-expression", "seed": seed, "status": "COMPLETE",
              "simulation_only": True, "conditions_tested": len(ranked),
              "best": ranked[0], "top5": ranked[:5]}
    report["digest"] = _digest(report)
    return report
