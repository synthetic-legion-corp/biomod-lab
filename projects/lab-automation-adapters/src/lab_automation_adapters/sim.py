"""Lab automation adapter simulation (BioMod Lab project, sim only).

Generic simulated device adapters (liquid handler + plate reader)
behind a small command interface: validated commands, volume and
temperature limits, door interlock, latching E-stop with
acknowledged reset, and hash-chained telemetry. No vendor API,
no real device control.
"""
from __future__ import annotations
import hashlib, json, random

MAX_VOLUME_UL = 1000.0
TEMP_RANGE_C = (4.0, 60.0)

def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

class AdapterError(ValueError):
    """Command refused by a simulated adapter safety rule."""

class _Base:
    kind = "device"
    def __init__(self, device_id):
        self.device_id = device_id; self.state = "IDLE"
        self.door_closed = True; self.estop_latched = False
        self.telemetry = []; self._chain = "0" * 64
    def _emit(self, event, detail=None):
        frame = {"schema_version": "lab-automation-telemetry/v1", "simulation_only": True,
                 "device_id": self.device_id, "kind": self.kind, "event": event,
                 "state": self.state, "detail": detail or {}, "prev": self._chain}
        frame["digest"] = _digest(frame); self._chain = frame["digest"]
        self.telemetry.append(frame); return frame
    def _guard(self):
        if self.estop_latched or self.state == "SAFE_HOLD":
            raise AdapterError("device in SAFE_HOLD")
        if not self.door_closed:
            self.state = "SAFE_HOLD"; self._emit("interlock_trip", {"reason": "door_open"})
            raise AdapterError("door interlock open")
    def estop(self):
        self.estop_latched = True; self.state = "SAFE_HOLD"; self._emit("estop")
    def reset(self, *, acknowledged, operator):
        if self.state != "SAFE_HOLD": raise AdapterError("reset only from SAFE_HOLD")
        if not acknowledged or not str(operator).strip():
            raise AdapterError("reset requires acknowledgement and named operator")
        self.estop_latched = False; self.state = "IDLE"; self._emit("reset", {"operator": operator})

class SimulatedLiquidHandler(_Base):
    kind = "liquid_handler"
    def __init__(self, device_id="handler-sim-01"):
        super().__init__(device_id); self.wells = {}
    def transfer(self, source, dest, volume_ul):
        self._guard()
        if not 0 < volume_ul <= MAX_VOLUME_UL:
            raise AdapterError("volume outside simulated limit")
        self.state = "RUNNING"
        self.wells[dest] = round(self.wells.get(dest, 0.0) + volume_ul, 4)
        self._emit("transfer", {"source": source, "dest": dest, "volume_ul": volume_ul})
        self.state = "IDLE"
        return self.wells[dest]

class SimulatedPlateReader(_Base):
    kind = "plate_reader"
    def __init__(self, device_id="reader-sim-01"):
        super().__init__(device_id)
    def read(self, well, temperature_c=25.0, seed=42):
        self._guard()
        if not TEMP_RANGE_C[0] <= temperature_c <= TEMP_RANGE_C[1]:
            raise AdapterError("temperature outside simulated range")
        self.state = "RUNNING"
        rng = random.Random(seed + int(hashlib.sha256(well.encode()).hexdigest()[:8], 16) % 1000)
        value = round(rng.uniform(0.5, 0.95), 6)
        self._emit("read", {"well": well, "temperature_c": temperature_c, "value": value})
        self.state = "IDLE"
        return value

def run_workcell(seed=42, fault=None):
    handler, reader = SimulatedLiquidHandler(), SimulatedPlateReader()
    readings = {}
    try:
        for i, well in enumerate(["A1", "A2", "A3", "A4"]):
            if fault == "door" and i == 2: handler.door_closed = False
            if fault == "estop" and i == 2: handler.estop()
            handler.transfer("reservoir", well, 50.0)
            readings[well] = reader.read(well, seed=seed)
    except AdapterError as exc:
        report = {"project": "lab-automation-adapters", "seed": seed,
                  "status": "ABORTED_SAFETY", "simulation_only": True,
                  "readings": readings, "fault": str(exc), "workcell_result": None}
        report["digest"] = _digest({**report, "telemetry": handler.telemetry + reader.telemetry})
        return report
    report = {"project": "lab-automation-adapters", "seed": seed, "status": "COMPLETE",
              "simulation_only": True, "readings": readings,
              "telemetry_frames": len(handler.telemetry) + len(reader.telemetry)}
    report["digest"] = _digest({**report, "telemetry": handler.telemetry + reader.telemetry})
    return report
