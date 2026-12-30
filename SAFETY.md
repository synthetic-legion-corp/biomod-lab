# Safety scope — BioMod Lab

BioMod Lab and its projects are **simulation only**. Nothing here can
control real laboratory hardware or run a real biological process, and
passing these tests does not validate any assay, device, or product.

## Fail-safe rules implemented and tested

1. Enzyme-stability core: strict IR validation; simulation is explicit
   and seeded, never hardware control.
2. Protein expression / fermentation: conditions outside simulated
   safe bounds are refused before simulation; generic models only, no
   organism, strain, sequence, or recipe content.
3. Assay quality: pass/fail gates report every fail reason; a failing
   plate is never silently accepted.
4. Lab automation adapters: volume/temperature limits, door interlock,
   and latching E-stop drive `SAFE_HOLD`; reset requires
   acknowledgement and a named operator. Telemetry is hash-chained.
5. Biosensor design: abstract analyte only; simulated curves are not
   measurements or performance claims.

## Merge-blocking

A pull request that weakens or removes a safety test, interlock, or
fail-safe behavior is rejected unless the owner personally approves it
with a written rationale. Safety files are listed in `CODEOWNERS`.

## Beyond simulation

Any move to real hardware or wet-lab work is a separate owner-gated
step requiring risk assessment, partner agreements, and validation.
None of that is claimed or implied here.
