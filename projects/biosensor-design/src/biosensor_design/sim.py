"""Biosensor design simulation (BioMod Lab project, sim only).

Dose-response design mathematics for a generic environmental /
food-quality analyte sensor: Hill-curve response, limit of
detection, dynamic range, and a synthetic specificity panel.
Abstract analyte only; no organism or sequence content.
"""
from __future__ import annotations
import hashlib, json, math, random

def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

class Design:
    def __init__(self, ec50, hill, background, max_signal):
        if ec50 <= 0: raise ValueError("ec50 must be positive")
        if not 0.5 <= hill <= 4.0: raise ValueError("hill coefficient outside [0.5, 4]")
        if background < 0 or max_signal <= background:
            raise ValueError("need 0 <= background < max_signal")
        self.ec50, self.hill = float(ec50), float(hill)
        self.background, self.max_signal = float(background), float(max_signal)
    def as_dict(self):
        return {"ec50": self.ec50, "hill": self.hill,
                "background": self.background, "max_signal": self.max_signal}

def response(design, concentration):
    if concentration < 0: raise ValueError("concentration negative")
    if concentration == 0: return design.background
    frac = concentration ** design.hill / (design.ec50 ** design.hill + concentration ** design.hill)
    return design.background + (design.max_signal - design.background) * frac

def evaluate_design(design, seed=42, noise_sd=0.01):
    rng = random.Random(seed)
    # LOD: lowest concentration whose signal exceeds background + 3*noise
    lod = None
    conc = design.ec50 / 1000.0
    while conc <= design.ec50 * 1000.0:
        if response(design, conc) > design.background + 3 * noise_sd * design.max_signal:
            lod = conc; break
        conc *= 1.5
    # dynamic range: EC10..EC90 ratio for a Hill curve
    ec10 = design.ec50 * (0.1 / 0.9) ** (1.0 / design.hill)
    ec90 = design.ec50 * (0.9 / 0.1) ** (1.0 / design.hill)
    # synthetic specificity: off-target analytes respond at a fraction
    off_target = {name: round(response(design, design.ec50) * frac
                              + rng.uniform(0, 0.005), 6)
                  for name, frac in (("analyte_b", 0.05), ("analyte_c", 0.12), ("matrix_blank", 0.01))}
    specificity = round(1.0 - max(off_target.values()) / response(design, design.ec50), 6)
    return {**design.as_dict(), "lod": round(lod, 8) if lod else None,
            "dynamic_range_ratio": round(ec90 / ec10, 4),
            "off_target": off_target, "specificity": specificity,
            "simulation_only": True}

def search_designs(seed=42):
    results = []
    for ec50 in (0.1, 1.0, 10.0):
        for hill in (1.0, 1.5, 2.0, 3.0):
            for background in (0.01, 0.05):
                results.append(evaluate_design(Design(ec50, hill, background, 1.0), seed))
    results.sort(key=lambda r: (r["lod"] is None, r["lod"] or 0, -r["specificity"]))
    return results

def run_design(seed=42):
    ranked = search_designs(seed)
    report = {"project": "biosensor-design", "seed": seed, "status": "COMPLETE",
              "simulation_only": True, "designs_tested": len(ranked),
              "best": ranked[0], "top5": ranked[:5]}
    report["digest"] = _digest(report)
    return report
