# MarelliCal Classic v1.8.2 — Discovery + Compare Workflow

v1.8.2 continues the WinOLS-inspired workflow work without changing the MM8GMC shared calibration core.

## Added

- **Finder → axis assignment**: drag-select the exact raw X or Y axis span in 2D Finder and assign it directly to the currently open map. MarelliCal requires the selected value count to exactly match map columns/rows; it never silently truncates or invents a stride.
- **Ranked map-pattern scanner**: scans the calibration region using monotonic-axis evidence, common calibration geometries, table smoothness, uniqueness and nearby-axis structure. Results appear as `Potential / Map candidates` and are explicitly structural only.
- **Similar/parallel map search**: in addition to byte-identical copies, search same-length blocks by raw-shape correlation and affine fit. Results report correlation, scale, offset, RMSE and score. A similarity hit is not treated as proof of common ECU function.
- **Side-by-side comparison workspace**: compare current version against Ori, another saved project version or an external compare BIN. Table, 2D and 3D views show the two sources side-by-side and mark differing cells/vertices.
- **Selective merge/revert**: select cells in the Current comparison table and copy those cells from the comparison source, or revert only those cells to Ori.
- `ProjectModel.version_data()` supplies detached version bytes for comparison without switching the active project version.

## Safety / evidence behavior retained

- `Ori` remains immutable.
- Imported `import_review` definitions remain write-locked.
- Research/protected maps retain warning gates.
- Automatic scanners never assign a functional ECU label.
- MM8GMC strict target, checksum, DTC fail-closed and 54-map REV15 definitions are unchanged.

## Validation

- 21/21 Python unit tests PASS.
- Python source compilation PASS.
- Virtual GUI smoke PASS with the supplied 55236518 stock image.
- Finder direct X-axis assignment smoke-tested on native map 0x5000.
- Ranked map scanner completed on the real stock calibration region.
- Base Hot Lambda similarity search found the related lambda/VVA structures without requiring exact byte identity.
- Side-by-side comparison workspace created and refreshed against Ori successfully.
