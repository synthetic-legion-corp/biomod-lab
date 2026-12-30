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

## Run

```sh
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m biomod_lab.cli validate examples/enzyme_stability_protocol.json
PYTHONPATH=src python -m biomod_lab.cli simulate examples/enzyme_stability_protocol.json --seed 42
```

## Status / license

Version 1.0.0, prepared 2026-12-30. Licensed under the Apache License,
Version 2.0 (approved by Alexander on 2026-12-30) — see `LICENSE` and
`NOTICE`. Copyright 2026 Alexander Padalka / Synthetic Legion Corp.
See `PATENTS.md` for the careful patent notice.
