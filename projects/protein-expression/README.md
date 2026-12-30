# BioMod Lab project: Protein Expression

Protein-expression **design-of-experiments in simulation only**, a BioMod Lab project beside the enzyme-stability core.

**Civilian, simulation only.** Synthetic data only; passing these tests
does not prove any real system is safe or effective, and nothing here
can drive real hardware or run a real laboratory process.

## What it simulates
- Seeded yield/solubility model over host, temperature, and induction level for a generic recombinant protein.
- Deterministic grid search (75 conditions) ranked by usable (soluble) yield.
- Out-of-range conditions are refused; cooler, moderate-induction conditions favour solubility in the model.

## Honest limits
- No sequences, no real organism or wet-lab work; yields are a mathematical model, not measurements.
- Host factors are illustrative simulation parameters, not vendor or strain data.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/protein-expression/src python3 -m protein_expression.cli --seed 42
PYTHONPATH=src:projects/protein-expression/src python3 -m unittest discover -s projects/protein-expression/tests -v
```

See `docs/DESIGN.md` and `docs/ALGORITHMS.md`.
