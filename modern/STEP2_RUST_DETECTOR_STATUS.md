# MarelliCal 8GM — Step 2 Native Rust Detector

Status: source implementation complete; Rust compilation pending a machine with the Rust toolchain.

## Added
- `ECUType::MM8GMC`
- strict target identification for 2 MiB HW550 / SW 55236518 / 8GMCC232
- MPC5565 RCHW `0x015A` and reset vector `0x00000734` guards
- `detector/ecu/magneti/mm8gmc` native detector module
- compile-time bundled REV14 definition source
- native emission of 46 `DetectedMap` objects in REV14 order
- SmartDetector routing
- forced ECU aliases `MM8GMC`, `8GMC`, `M8GMC`
- backend `ecus.json` entry
- detector version 50
- REV14 completeness response (46 expected)
- Rust unit tests and `mm8gmc_probe` example

## Deliberately not in Step 2
- TypeScript/frontend MM8GMC enablement (Step 3)
- bootstrap/build scripts (Step 4)
- compiled executable/installer (Step 5)
- generic support for other MM8GMC software versions

## Target signatures
The detector requires all of these at once:
- image size `0x200000`
- `0x4000`: RCHW starts `01 5A`
- `0x4004`: reset vector `00 00 07 34`
- `0x1F0032`: `AA 55 CC 33`
- `0x1F0036`: ASCII `55236518`
- `0x1F004A`: ASCII `MM8GMCHW550`
- `0x1F005A`: ASCII `8GMCC232`

This intentionally rejects near-match 8GMC software until separately validated.
