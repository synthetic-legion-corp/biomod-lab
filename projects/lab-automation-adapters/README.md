# BioMod Lab project: Lab Automation Adapters

Generic lab-automation **device adapters in simulation only** (liquid handler + plate reader), a BioMod Lab project beside the enzyme-stability core.

**Civilian, simulation only.** Synthetic data only; passing these tests
does not prove any real system is safe or effective, and nothing here
can drive real hardware or run a real laboratory process.

## What it simulates
- Small validated command interface: transfer and read commands with volume/temperature limits refused out of range.
- Door interlock and latching E-stop drive `SAFE_HOLD`; reset needs acknowledgement and a named operator, never auto-restart.
- Hash-chained telemetry frames, so a tampered or reordered log breaks the chain.
- Seeded workcell run (dispense then read) with digest-pinned report; faults abort with no result claimed.

## Honest limits
- No vendor API, firmware, or real device; simulated limits are design targets, not device specifications.
- Passing these tests does not qualify any real instrument.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/lab-automation-adapters/src python3 -m lab_automation_adapters.cli --seed 42
PYTHONPATH=src:projects/lab-automation-adapters/src python3 -m unittest discover -s projects/lab-automation-adapters/tests -v
```

See `docs/DESIGN.md` and `docs/ALGORITHMS.md`.
