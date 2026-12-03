# MarelliCal 8GM v0.5.0 — MM8GMC Usability Status

## Milestone

A dedicated MM8GMC workflow now replaces hidden/generic controls for the verified HW550 / 55236518 target.

## Added

- 8GMC Tools card in the normal editor sidebar.
- Explicit Verify Checksum / Correct Checksum controls.
- Strict **Export Flash BIN** route with target and checksum preflight.
- Direct Compare to Ori action.
- Dedicated MM8GMC DTC Mask Manager.
- One-click Rear O2 + Catalyst preset selection.
- Compact 8GMC actions in collapsed-sidebar mode.
- In-app help expander documenting the normal MM8GMC workflow.
- Verified MM8GMC projects bypass the inherited remote mappack unlock gate for built-in REV14 maps/version operations.
- Corrected MM8GMC checksum-result contract: an already-valid image reports `fixed=0`; correction reports `fixed=1` only when bytes are actually changed.

## DTC scope

Built-in exact records: P0420, P0137, P0138, P0139, P0140, P0141. The combined package changes 18 bytes from the verified stock image. P0136 remains intentionally unresolved/not automated. Upstream P0131/P0132/P0133/P0135 are preserved.

## Effect Tuner

UI position is reserved but disabled in this milestone. Porting the older MarelliCal Effect Tuner into the native ZedSuite map/version representation is the next tuning-layer task.

## Validation completed in this environment

- npm/package-lock direct dependency consistency: PASS.
- Step-4.5 source/config verifier: PASS.
- TypeScript/TSX syntax transpile: 103 files, 0 syntax errors.
- Strict target identification on supplied stock and tuned 2 MiB images: PASS.
- Stock MM8GMC checksum validation: PASS.
- Already-valid checksum correction reports `fixed=0`: PASS.
- Deliberate checksum corruption detected/corrected: PASS.
- Six stock DTC registrations detected ACTIVE: PASS.
- supplied tuned image P0420 detected MASKED: PASS.
- six-code Rear O2 + Catalyst package: 18 byte changes, all MASKED: PASS.
- restore from immutable Ori reproduces original image byte-for-byte: PASS.
- unexpected DTC-record byte pattern fails closed: PASS.

## Not claimed

A full Next/Tauri/Rust Windows release build was not executed in this sandbox. The source-level and logic tests above do not replace a Windows build/run regression. Physical MPPS V18 ECU programming also remains disabled pending verified FTDI/CDM transport work.
