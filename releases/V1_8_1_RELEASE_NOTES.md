# MarelliCal Classic v1.8.1 Release Notes

## Raw discovery -> defined map

The 2D Finder is now interactive rather than view-only. Click-drag selects an exact continuous value range in the displayed raw page. **Create map from selection** carries the selection address, 8/16/32-bit width, signedness and endian into the map-definition dialog.

Geometry is deliberately conservative:

- one-row selection -> `1 x N`;
- complete Finder rows -> `R x FinderWidth`;
- any irregular multi-row span -> `1 x N` contiguous fallback.

MarelliCal does not invent an implicit row stride.

## Detached map windows

The selected map can be opened in a separate live window with independent Table, 2D and 3D tabs. Multiple windows can remain open for side-by-side calibration work. Edits/version changes refresh detached views from the same project working image.

## ASAP2/A2L definition import

`File -> Import ASAP2/A2L definitions` implements a conservative dependency-free subset of the standard text format:

- `CHARACTERISTIC`;
- `RECORD_LAYOUT` / `FNC_VALUES`;
- `MATRIX_DIM`;
- `COMPU_METHOD` with `COEFFS_LINEAR`;
- `AXIS_PTS` and `AXIS_PTS_REF`;
- `AXIS_DESCR`;
- `BYTE_ORDER`;
- UBYTE/SBYTE/UWORD/SWORD/ULONG/SLONG data types.

Unresolved layouts default to a review-only UWORD presentation and generate an import warning. Floating-point record types are also review-only because raw floating-point editing is not implemented. Imported definitions are persisted as project custom maps.

The importer is not a claim of complete A2L/DAMOS compatibility. Complex record layouts, lookup tables, RAT_FUNC conversion algebra, memory-segment relocation, bit operations and vendor extensions still require manual review.

## Endian support

`MapDef` and `AxisDef` now carry explicit byte order. Native MM8GMC maps remain big-endian; imported/user-defined maps can be little-endian where required.

## Validation

- unit tests: **18/18 PASS**;
- Python compileall: PASS;
- generated shared-core sync: PASS in Classic-only package;
- virtual GUI smoke: PASS;
- raw Finder selection smoke: exact `2 x 16` geometry PASS;
- detached map window smoke: PASS;
- native REV15 catalog remains 54 maps;
- stock/modified MM8GMC target/checksum regression unchanged.

No ECU programming behavior was changed in this release.
