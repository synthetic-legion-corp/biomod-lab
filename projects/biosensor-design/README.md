# BioMod Lab project: Biosensor Design

Biosensor **dose-response design mathematics in simulation only** for a generic environmental / food-quality analyte, a BioMod Lab project beside the enzyme-stability core.

**Civilian, simulation only.** Synthetic data only; passing these tests
does not prove any real system is safe or effective, and nothing here
can drive real hardware or run a real laboratory process.

## What it simulates
- Hill-curve response model with validated design parameters (EC50, Hill coefficient, background, max signal).
- Limit of detection and EC10–EC90 dynamic range computed from the curve, not asserted.
- Synthetic specificity panel: off-target responses scored against the target signal.
- Deterministic design search ranked by LOD then specificity, digest-pinned report.

## Honest limits
- Abstract analyte only — no organism, sequence, or detection-target content.
- Simulated curves are not sensor measurements or performance claims.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/biosensor-design/src python3 -m biosensor_design.cli --seed 42
PYTHONPATH=src:projects/biosensor-design/src python3 -m unittest discover -s projects/biosensor-design/tests -v
```

See `docs/DESIGN.md` and `docs/ALGORITHMS.md`.
