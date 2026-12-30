# BioMod Lab project: Fermentation Optimization

Fermentation **process optimization in simulation only** (temperature, pH, dissolved oxygen, feed rate), a BioMod Lab project beside the enzyme-stability core.

**Civilian, simulation only.** Synthetic data only; passing these tests
does not prove any real system is safe or effective, and nothing here
can drive real hardware or run a real laboratory process.

## What it simulates
- Seeded fed-batch titre/byproduct model with a simulated optimum and oxygen-starvation penalty.
- Deterministic grid search (81 runs) ranked by titre minus byproduct penalty.
- Conditions outside simulated safe bounds are refused before simulation.

## Honest limits
- Generic production culture only — no organism, strain, media, or recipe content.
- Titres are a mathematical model, not process measurements or scale-up claims.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/fermentation-optimization/src python3 -m fermentation_optimization.cli --seed 42
PYTHONPATH=src:projects/fermentation-optimization/src python3 -m unittest discover -s projects/fermentation-optimization/tests -v
```

See `docs/DESIGN.md` and `docs/ALGORITHMS.md`.
