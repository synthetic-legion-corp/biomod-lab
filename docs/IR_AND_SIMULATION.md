# BioMod IR v1 and simulation

A protocol declares deck layout, labware, tip/reagent mapping, ordered
steps (`liquid_transfer`, `incubate`, `assay_read`, `mix`, `wash`), QC
gates, stop conditions, and lineage IDs. Validation is strict and total:
unknown ops, out-of-range volumes/temperatures/pH, unmapped reagents,
malformed wells, and duplicate step IDs are rejected. `protocol_digest`
pins a canonical SHA-256 digest of the protocol.

`simulate_protocol(protocol, seed=42)` runs the validated protocol against
a deterministic simulated workcell: well volumes accumulate, assay reads
produce seeded synthetic stability scores. Same protocol + same seed =
same result. Simulation is explicit, has no hardware path, and makes no
wet-lab or hardware claim.
