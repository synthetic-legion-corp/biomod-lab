# BioMod Lab project: Assay Quality

Assay-quality **plate QC mathematics in simulation only**, a BioMod Lab project beside the enzyme-stability core.

**Civilian, simulation only.** Synthetic data only; passing these tests
does not prove any real system is safe or effective, and nothing here
can drive real hardware or run a real laboratory process.

## What it simulates
- Z-prime, coefficient of variation, and signal window from synthetic positive/negative control wells.
- Edge-effect detection comparing edge vs interior wells.
- Explicit pass/fail gates with named fail reasons — a failing plate is never silently accepted.
- Seeded good/poor plate scenarios, digest-pinned report.

## Honest limits
- Synthetic control data only; thresholds are simulation defaults, not a validated assay specification.
- No real plate, reader, or wet-lab claim.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/assay-quality/src python3 -m assay_quality.cli --seed 42
PYTHONPATH=src:projects/assay-quality/src python3 -m unittest discover -s projects/assay-quality/tests -v
```

See `docs/DESIGN.md` and `docs/ALGORITHMS.md`.
