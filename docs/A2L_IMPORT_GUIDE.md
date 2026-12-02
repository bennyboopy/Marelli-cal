# MarelliCal Classic v1.8.1 — ASAP2/A2L Import Guide

Use **File -> Import ASAP2/A2L definitions...** after opening the target BIN/project. MarelliCal range-checks imported addresses against the open image and saves accepted definitions into the `.mcalproj` as custom maps.

## Resolved automatically when present

- CHARACTERISTIC name, description, type and address;
- VALUE / CURVE / MAP geometry plus MATRIX_DIM;
- RECORD_LAYOUT FNC_VALUES integer type;
- signed/unsigned 8/16/32-bit integer data;
- module/object BYTE_ORDER;
- COMPU_METHOD identity or COEFFS_LINEAR conversion;
- unit string;
- AXIS_PTS address/count;
- AXIS_DESCR count plus AXIS_PTS_REF linkage.

## Review-required cases

MarelliCal marks the object `import_review` when a record layout cannot establish the function-value datatype, when geometry is missing, or when a floating-point datatype is encountered. `import_review` objects can be inspected but not edited.

After validating address, geometry, data width, signedness, byte order, axes and scaling, open **Map Properties** and explicitly change **Edit policy** to `expert_raw` if you want to enable writes.

## Deliberately not inferred

The importer does not guess OEM function semantics, missing axes, memory relocation, complex RAT_FUNC formulas, bit masks, vendor-specific DAMOS extensions or hidden row strides. A definition file can be wrong even when it parses successfully.
