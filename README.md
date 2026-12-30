![Synthetic Legion](assets/synthetic-legion-logo.png)

# BioMod Lab (open-core) v1.0

Owner: Alexander Padalka / Synthetic Legion Corp.

BioMod Lab is the public open-core companion to the private BioMod OS.
It contains only safe, public material:

- BioMod IR v1 protocol format, JSON Schema, and strict validator
- Assay telemetry schema and public proto contracts
  (`liquid_transfer`, `assay_telemetry`)
- Deterministic, seeded simulation workcell (simulation only)
- Example enzyme-stability protocol, tests, and governance docs

It does **not** contain the private BioMod OS kernel, optimizer, audit
ledger, or safety core, and it contains no Legion OS or defense material.
Simulation here is explicit and seeded; it is never hardware control and
never a substitute for hardware or wet-lab validation.

## Projects

Six branches, each simulation only with its own docs, schemas,
example, code, and tests under `projects/`:

- Enzyme stability — the core above (IR, validator, simulation workcell).
- `projects/protein-expression/` — expression condition search over host/temperature/induction. See its [README](projects/protein-expression/README.md).
- `projects/assay-quality/` — plate QC: Z-prime, CV, edge effects, pass/fail gates. See its [README](projects/assay-quality/README.md).
- `projects/lab-automation-adapters/` — simulated liquid-handler/plate-reader adapters, interlocks, hash-chained telemetry. See its [README](projects/lab-automation-adapters/README.md).
- `projects/biosensor-design/` — dose-response design: LOD, dynamic range, specificity panel. See its [README](projects/biosensor-design/README.md).
- `projects/fermentation-optimization/` — fed-batch condition search over temperature/pH/oxygen/feed. See its [README](projects/fermentation-optimization/README.md).

## Run

```sh
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m biomod_lab.cli validate examples/enzyme_stability_protocol.json
PYTHONPATH=src python -m biomod_lab.cli simulate examples/enzyme_stability_protocol.json --seed 42
PYTHONPATH=src:projects/protein-expression/src:projects/assay-quality/src:projects/lab-automation-adapters/src:projects/biosensor-design/src:projects/fermentation-optimization/src python -m unittest discover -s projects/protein-expression/tests -v
PYTHONPATH=src:projects/protein-expression/src:projects/assay-quality/src:projects/lab-automation-adapters/src:projects/biosensor-design/src:projects/fermentation-optimization/src python -m unittest discover -s projects/assay-quality/tests -v
PYTHONPATH=src:projects/protein-expression/src:projects/assay-quality/src:projects/lab-automation-adapters/src:projects/biosensor-design/src:projects/fermentation-optimization/src python -m unittest discover -s projects/lab-automation-adapters/tests -v
PYTHONPATH=src:projects/protein-expression/src:projects/assay-quality/src:projects/lab-automation-adapters/src:projects/biosensor-design/src:projects/fermentation-optimization/src python -m unittest discover -s projects/biosensor-design/tests -v
PYTHONPATH=src:projects/protein-expression/src:projects/assay-quality/src:projects/lab-automation-adapters/src:projects/biosensor-design/src:projects/fermentation-optimization/src python -m unittest discover -s projects/fermentation-optimization/tests -v
```

## Status / license

Version 1.0.0, prepared 2026-12-30. Licensed under the Apache License,
Version 2.0 (approved by Alexander on 2026-12-30) — see `LICENSE` and
`NOTICE`. Copyright 2026 Alexander Padalka / Synthetic Legion Corp.
See `PATENTS.md` for the careful patent notice.
