"""Fermentation optimization simulation (BioMod Lab project, sim only).

Fed-batch process model over temperature / pH / dissolved oxygen /
feed rate for a generic production culture. Seeded mathematics
only: no organism, strain, or recipe content.
"""
from __future__ import annotations
import hashlib, json, random

BOUNDS = {"temperature_c": (25.0, 40.0), "ph": (5.0, 8.0),
          "dissolved_oxygen_pct": (10.0, 80.0), "feed_rate": (0.0, 2.0)}
OPTIMUM = {"temperature_c": 32.0, "ph": 6.8, "dissolved_oxygen_pct": 40.0, "feed_rate": 1.0}

def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

class Run:
    def __init__(self, temperature_c, ph, dissolved_oxygen_pct, feed_rate):
        values = {"temperature_c": temperature_c, "ph": ph,
                  "dissolved_oxygen_pct": dissolved_oxygen_pct, "feed_rate": feed_rate}
        for key, value in values.items():
            lo, hi = BOUNDS[key]
            if not lo <= value <= hi:
                raise ValueError(f"{key} outside simulated safe bounds [{lo}, {hi}]")
        self.values = {k: float(v) for k, v in values.items()}
    def as_dict(self): return dict(self.values)

def simulate_run(run, seed=42, hours=48):
    """Seeded yield model: Gaussian falloff from the simulated optimum,
    with an oxygen-starvation penalty at high feed + low DO."""
    rng = random.Random(seed + int(hashlib.sha256(repr(sorted(run.values.items())).encode()).hexdigest()[:8], 16) % 10000)
    factor = 1.0
    for key, opt in OPTIMUM.items():
        span = BOUNDS[key][1] - BOUNDS[key][0]
        factor *= max(0.05, 1.0 - ((run.values[key] - opt) / (0.45 * span)) ** 2)
    if run.values["feed_rate"] > 1.4 and run.values["dissolved_oxygen_pct"] < 25.0:
        factor *= 0.55  # simulated oxygen starvation
    titre = round(80.0 * factor * rng.uniform(0.96, 1.04), 4)
    byproduct = round(max(0.0, (run.values["feed_rate"] - 1.0)) * 6.0
                      + abs(run.values["ph"] - OPTIMUM["ph"]) * 2.0, 4)
    return {**run.as_dict(), "hours": hours, "titre_g_l": titre,
            "byproduct_g_l": byproduct,
            "score": round(titre - 0.5 * byproduct, 4), "simulation_only": True}

def search_runs(seed=42):
    results = []
    for temp in (28.0, 32.0, 36.0):
        for ph in (6.0, 6.8, 7.4):
            for do in (20.0, 40.0, 60.0):
                for feed in (0.5, 1.0, 1.6):
                    results.append(simulate_run(Run(temp, ph, do, feed), seed))
    results.sort(key=lambda r: (-r["score"], r["temperature_c"], r["ph"],
                                r["dissolved_oxygen_pct"], r["feed_rate"]))
    return results

def run_fermentation(seed=42):
    ranked = search_runs(seed)
    report = {"project": "fermentation-optimization", "seed": seed, "status": "COMPLETE",
              "simulation_only": True, "runs_tested": len(ranked),
              "best": ranked[0], "top5": ranked[:5]}
    report["digest"] = _digest(report)
    return report
