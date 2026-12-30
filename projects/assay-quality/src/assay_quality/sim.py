"""Assay quality simulation (BioMod Lab project, sim only).

Plate QC mathematics: Z-prime, coefficient of variation, signal
window, edge-effect detection, and pass/fail gates on synthetic
control wells.
"""
from __future__ import annotations
import hashlib, json, math, random, statistics

ZPRIME_PASS = 0.5
CV_PASS_PCT = 15.0
EDGE_EFFECT_FLAG_PCT = 20.0

def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def _mean_sd(values):
    if len(values) < 2: raise ValueError("need at least 2 wells")
    return statistics.fmean(values), statistics.pstdev(values)

def z_prime(positive, negative):
    mp, sp = _mean_sd(positive); mn, sn = _mean_sd(negative)
    if mp == mn: raise ValueError("controls have identical means")
    return round(1.0 - 3.0 * (sp + sn) / abs(mp - mn), 6)

def cv_pct(values):
    m, s = _mean_sd(values)
    if m == 0: raise ValueError("mean is zero")
    return round(100.0 * s / abs(m), 6)

def plate_qc(positive, negative, edge_wells=None, interior_wells=None):
    zp = z_prime(positive, negative)
    cvp, cvn = cv_pct(positive), cv_pct(negative)
    edge_pct = None
    if edge_wells and interior_wells:
        me, mi = statistics.fmean(edge_wells), statistics.fmean(interior_wells)
        edge_pct = round(100.0 * (me - mi) / mi, 4) if mi else None
    reasons = []
    if zp < ZPRIME_PASS: reasons.append("z_prime_below_threshold")
    if cvp > CV_PASS_PCT: reasons.append("positive_cv_too_high")
    if cvn > CV_PASS_PCT: reasons.append("negative_cv_too_high")
    if edge_pct is not None and abs(edge_pct) > EDGE_EFFECT_FLAG_PCT:
        reasons.append("edge_effect")
    return {"z_prime": zp, "positive_cv_pct": cvp, "negative_cv_pct": cvn,
            "signal_window": round(abs(statistics.fmean(positive) - statistics.fmean(negative)), 4),
            "edge_effect_pct": edge_pct, "passed": not reasons, "fail_reasons": reasons,
            "simulation_only": True}

def simulate_plate(seed=42, quality="good"):
    rng = random.Random(seed)
    if quality == "good":
        pos = [rng.gauss(1000, 40) for _ in range(16)]
        neg = [rng.gauss(100, 8) for _ in range(16)]
        edge = [rng.gauss(1000, 40) for _ in range(12)]
        interior = [rng.gauss(1000, 40) for _ in range(12)]
    elif quality == "poor":
        pos = [rng.gauss(600, 180) for _ in range(16)]
        neg = [rng.gauss(300, 120) for _ in range(16)]
        edge = [rng.gauss(750, 60) for _ in range(12)]
        interior = [rng.gauss(600, 60) for _ in range(12)]
    else:
        raise ValueError("quality must be good or poor")
    return pos, neg, edge, interior

def run_qc(seed=42, quality="good"):
    qc = plate_qc(*simulate_plate(seed, quality))
    report = {"project": "assay-quality", "seed": seed,
              "status": "PASS" if qc["passed"] else "FAIL",
              "simulation_only": True, "quality_scenario": quality, **qc}
    report["digest"] = _digest(report)
    return report
