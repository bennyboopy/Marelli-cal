# Parallel update status — v0.6.5 / 2026-10-27

## Completed in this step

The old `46 REV14 + 8 REV15 delta` presentation has been replaced by a single **native 54-map REV15 catalog** shared by both interfaces.

### Classic v1.7.2

- boots with all 54 maps natively; XDF is optional rather than required
- category/map tree now shows address, geometry, data type, current-vs-Ori delta marker, and edit policy
- research/protected definitions require an explicit Classic expert override
- XDF importer handles the unusual `0x5025` X-axis-only stoich scalar
- XDF importer has explicit signed handling for known S16 objects

### Modern core v0.6.5

- `REV15_NATIVE[54]` replaces the eight-only descriptor array
- geometry/axis/equation/signedness are part of the Rust descriptor contract
- native 54-map Tauri adapter added
- detector invariant is strict target + exactly 54 maps or fail closed
- no separate stoich insertion is required

## Full-catalog parity result on supplied images

Eight native objects differ between stock and modified BINs:

`0x5001, 0x5003, 0x5010, 0x5011, 0x5013, 0x501C, 0x501F, 0x5039`

This is a map-level observation, not an assertion that every difference is safe or intentional calibration strategy.

## Important corrections

- `0x5025` = stoich AFR scalar @ `0x1CA3B6`, 14.950 stock
- `0x5026` signed ignition state offsets includes `-160`
- `0x502D` signed MAP input offset
- `0x5036` signed injector voltage correction includes `-25, -50`
- `0x5020` and `0x5027` are U8

## Remaining boundary

Modern v0.6.5 is the validated Rust core/adapter layer. It is not claimed as a rebuilt Tauri desktop executable until the integrated v0.6.2 source tree is raw-accessible.
