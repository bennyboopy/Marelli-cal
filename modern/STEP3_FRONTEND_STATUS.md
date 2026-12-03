# MarelliCal 8GM — Step 3 Frontend Integration

Status: **COMPLETE (source-level frontend integration)**

Step 3 wires the native Step-2 MM8GMC detector into the TypeScript/Next.js user interface without adding new checksum or DTC write logic.

## Implemented

- `MM8GMC` added to the frontend supported-ECU gate.
- MM8GMC/8GMC aliases recognized as Magneti Marelli in client formatting.
- MM8GMC treated as big-endian for map data and ROM-backed axes.
- Added `src/lib/mm8gmc-profile.ts` with the verified target profile:
  - MM8GMC
  - MM8GMCHW550
  - 55236518
  - 8GMCC232
  - MPC5565 / e200z6 VLE
  - REV14
  - 46 native maps
- Project creation shows a verified-target REV14 card after strict Rust identification.
- Exact MM8GMC target auto-fills Fiat / 500 / 1.4 MultiAir project metadata when those fields are blank.
- Editor sidebar shows REV14 verified-target status and map-count/endianness summary.
- Visible dashboard/editor/roadmap identity changed to MarelliCal 8GM.
- App metadata and application icon updated for the fork.

## Deliberately not part of Step 3

- MM8GMC checksum correction in TypeScript/export path.
- MM8GMC DTC enable/disable UI/backend integration.
- Effect Tuner.
- Bootstrap/build scripts.
- Compiled executable.

Those remain later milestones so the port stays auditable.

## Validation

- All 97 non-declaration TypeScript/TSX files parse/transpile without syntax diagnostics using TypeScript 5.8.3.
- Pure MM8GMC frontend helpers compile and execute successfully.
- Exact target profile accepts HW `MM8GMCHW550` + SW `55236518` and rejects a near-match SW.
- `isBigEndianEcu("MM8GMC")` returns true.
- `formatEcuWithManufacturer("MM8GMC")` returns `Magneti Marelli MM8GMC`.
- Real stock binary sanity checks with big-endian decoding:
  - `0x1CA6B4` -> 1013 pressure normalizer.
  - `0x1CA3B6` -> 14950 stoichiometric AFR scalar.
  - Little-endian interpretation would incorrectly yield 62723 and 26170.
- `src-tauri/src/` detector implementation is byte-for-byte unchanged from Step 2.

A full Next.js/Tauri build is not claimed in this environment because the repository does not contain `node_modules` and the sandbox cannot fetch the missing npm dependency set.
