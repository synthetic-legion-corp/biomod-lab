"""BioMod Lab IR v1: JSON protocol format and validator.

A protocol declares deck layout, labware, tip/reagent mapping, ordered steps,
QC gates, stop conditions, and lineage IDs (execution doc Workstream 1).
Validation is strict and total: unknown ops, out-of-range volumes/temperatures,
unmapped reagents, malformed wells, and duplicate step IDs are all rejected
before anything reaches an adapter. The same protocol must run
unchanged against the sim workcell today and a real adapter later.
"""
import hashlib
import json
import re

from .errors import IRValidationError

__all__ = ["IRValidationError", "OPS", "validate_protocol", "protocol_digest",
           "MAX_VOLUME_UL", "TEMP_RANGE_C", "PH_RANGE"]

OPS = {"liquid_transfer", "incubate", "assay_read", "mix", "wash"}
MAX_VOLUME_UL = 1000.0
MIN_VOLUME_UL = 0.1
TEMP_RANGE_C = (4.0, 60.0)
PH_RANGE = (4.0, 10.0)
MAX_DURATION_S = 7 * 24 * 3600
WELL_RE = re.compile(r"^[A-P](?:[1-9]|1[0-9]|2[0-4])$")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
QC_METRICS = {"stability_score", "temperature_celsius", "ph", "volume_ul"}
STOP_KINDS = {"max_cycles", "target_score", "no_improvement_cycles", "max_duration_s"}


def _fail(msg):
    raise IRValidationError(msg)


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _check_id(value, field):
    if not isinstance(value, str) or not ID_RE.match(value):
        _fail(f"{field} must be an id string [A-Za-z0-9._-], got {value!r}")


def _check_well(value, field):
    if not isinstance(value, str) or not WELL_RE.match(value):
        _fail(f"{field} must be a well like 'A1'..'P24', got {value!r}")


def _validate_deck(p):
    deck = p.get("deck")
    if deck is None:
        return {}
    if not isinstance(deck, dict):
        _fail("deck must be an object")
    labware = deck.get("labware", {})
    if not isinstance(labware, dict):
        _fail("deck.labware must be an object mapping slot -> labware id")
    for slot, lw in labware.items():
        _check_id(slot, "deck.labware slot")
        _check_id(lw, f"deck.labware[{slot}]")
    reagents = deck.get("reagents", {})
    if not isinstance(reagents, dict):
        _fail("deck.reagents must be an object mapping reagent id -> well")
    for rid, well in reagents.items():
        _check_id(rid, "deck.reagents id")
        _check_well(well, f"deck.reagents[{rid}]")
    tips = deck.get("tip_racks", [])
    if not isinstance(tips, list) or not all(isinstance(t, str) and ID_RE.match(t) for t in tips):
        _fail("deck.tip_racks must be a list of labware ids")
    return reagents


def _validate_cycles(i, s, hi):
    cycles = s.get("cycles", 1)
    if not isinstance(cycles, int) or isinstance(cycles, bool) or not (1 <= cycles <= hi):
        _fail(f"step {i}: cycles must be int 1..{hi}")


def _validate_step(i, s, reagents):
    if not isinstance(s, dict):
        _fail(f"step {i}: must be an object")
    op = s.get("op")
    if op not in OPS:
        _fail(f"step {i}: invalid op {op!r}")
    if "step_id" in s:
        _check_id(s["step_id"], f"step {i} step_id")
    if op == "liquid_transfer":
        _check_well(s.get("source_well"), f"step {i} source_well")
        _check_well(s.get("dest_well"), f"step {i} dest_well")
        if s["source_well"] == s["dest_well"]:
            _fail(f"step {i}: source_well and dest_well must differ")
        v = s.get("volume_ul")
        if not _is_num(v) or not (MIN_VOLUME_UL <= v <= MAX_VOLUME_UL):
            _fail(f"step {i}: volume_ul must be {MIN_VOLUME_UL}..{MAX_VOLUME_UL}")
        rid = s.get("reagent_id")
        if rid is not None:
            _check_id(rid, f"step {i} reagent_id")
            if reagents and rid not in reagents:
                _fail(f"step {i}: reagent_id {rid!r} not mapped in deck.reagents")
            if reagents and reagents[rid] != s["source_well"]:
                _fail(f"step {i}: reagent {rid!r} is mapped to {reagents[rid]}, "
                      f"not source_well {s['source_well']}")
    elif op == "incubate":
        d = s.get("duration_s")
        if not _is_num(d) or not (0 < d <= MAX_DURATION_S):
            _fail(f"step {i}: duration_s must be 0..{MAX_DURATION_S}")
        t = s.get("temperature_celsius")
        if t is not None and (not _is_num(t) or not (TEMP_RANGE_C[0] <= t <= TEMP_RANGE_C[1])):
            _fail(f"step {i}: temperature_celsius out of range {TEMP_RANGE_C}")
    elif op == "assay_read":
        if "well" in s:
            _check_well(s["well"], f"step {i} well")
        if s.get("channel") is not None:
            _check_id(s["channel"], f"step {i} channel")
    elif op == "mix":
        _check_well(s.get("well"), f"step {i} well")
        v = s.get("volume_ul")
        if not _is_num(v) or not (MIN_VOLUME_UL <= v <= MAX_VOLUME_UL):
            _fail(f"step {i}: volume_ul must be {MIN_VOLUME_UL}..{MAX_VOLUME_UL}")
        _validate_cycles(i, s, 100)
    elif op == "wash":
        _check_well(s.get("well"), f"step {i} well")
        _validate_cycles(i, s, 20)


def _validate_qc_gates(p):
    gates = p.get("qc_gates", [])
    if not isinstance(gates, list):
        _fail("qc_gates must be a list")
    for i, g in enumerate(gates):
        if not isinstance(g, dict):
            _fail(f"qc_gate {i}: must be an object")
        if g.get("metric") not in QC_METRICS:
            _fail(f"qc_gate {i}: metric must be one of {sorted(QC_METRICS)}")
        lo, hi = g.get("min"), g.get("max")
        if lo is None and hi is None:
            _fail(f"qc_gate {i}: at least one of min/max required")
        for name, v in (("min", lo), ("max", hi)):
            if v is not None and not _is_num(v):
                _fail(f"qc_gate {i}: {name} must be a number")
        if lo is not None and hi is not None and lo > hi:
            _fail(f"qc_gate {i}: min > max")
        if g.get("on_fail", "hold") not in ("hold", "abort", "continue"):
            _fail(f"qc_gate {i}: on_fail must be hold|abort|continue")


def _validate_stop_conditions(p):
    stops = p.get("stop_conditions", [])
    if not isinstance(stops, list):
        _fail("stop_conditions must be a list")
    for i, s in enumerate(stops):
        if not isinstance(s, dict) or s.get("kind") not in STOP_KINDS:
            _fail(f"stop_condition {i}: kind must be one of {sorted(STOP_KINDS)}")
        v = s.get("value")
        if not _is_num(v) or v <= 0:
            _fail(f"stop_condition {i}: value must be a positive number")
        if s["kind"] == "target_score" and v > 1:
            _fail(f"stop_condition {i}: target_score value must be <= 1")


def validate_protocol(p):
    """Validate a BioMod Lab IR v1 protocol dict. Returns True or raises IRValidationError."""
    if not isinstance(p, dict):
        _fail("protocol must be object")
    if p.get("schema_version") != "1.0.0":
        _fail("schema_version must be 1.0.0")
    _check_id(p.get("protocol_id"), "protocol_id")
    if "assay_type" in p:
        _check_id(p["assay_type"], "assay_type")
    lineage = p.get("lineage", {})
    if not isinstance(lineage, dict):
        _fail("lineage must be an object")
    for field in ("parent_protocol_id", "sample_id", "campaign_id"):
        if field in lineage:
            _check_id(lineage[field], f"lineage.{field}")
    reagents = _validate_deck(p)
    steps = p.get("steps")
    if not isinstance(steps, list) or not steps:
        _fail("steps required")
    seen_ids, dest_totals = set(), {}
    for i, s in enumerate(steps):
        _validate_step(i, s, reagents)
        sid = s.get("step_id")
        if sid is not None:
            if sid in seen_ids:
                _fail(f"step {i}: duplicate step_id {sid!r}")
            seen_ids.add(sid)
        if s.get("op") == "liquid_transfer":
            dest_totals[s["dest_well"]] = dest_totals.get(s["dest_well"], 0.0) + s["volume_ul"]
            if dest_totals[s["dest_well"]] > MAX_VOLUME_UL:
                _fail(f"step {i}: cumulative volume into {s['dest_well']} exceeds "
                      f"{MAX_VOLUME_UL} uL well capacity")
    _validate_qc_gates(p)
    _validate_stop_conditions(p)
    return True


def protocol_digest(p):
    """Canonical SHA-256 of a validated protocol; pins a run to exact inputs."""
    validate_protocol(p)
    canonical = json.dumps(p, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(canonical).hexdigest()
