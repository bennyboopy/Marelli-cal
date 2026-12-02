# MarelliCal Classic v1.8.2 — Expert Workflow

This release intentionally moves the Classic track toward the **workflow density** of WinOLS while retaining MarelliCal branding and MM8GMC safeguards.

## v1.8.2 workflow additions

- Assign a drag-selected Finder span directly as the current map X or Y axis; value count must exactly match map geometry.
- Ranked structural map-pattern scanner using axis proximity, common dimensions and table smoothness.
- Parallel search now includes correlation/affine-fit similar blocks, not only byte-identical copies.
- Side-by-side comparison workspace for Ori/saved version/external BIN vs current, with changed-cell markers in Table/2D/3D.
- Selectively copy source cells into current or revert selected cells to Ori.

## Retained v1.8.1 additions

- Drag-select a continuous region directly in **2D Finder**.
- Create a manual map from that selection with address, value count, data width, signedness and endian prefilled.
- Whole-row selections preserve Finder geometry; irregular spans intentionally fall back to 1×N so MarelliCal never invents a hidden stride.
- Detach the current map into an independent live Table / 2D / 3D window; multiple detached maps can stay open together.
- Import a conservative subset of **ASAP2/A2L** CHARACTERISTIC definitions, including RECORD_LAYOUT data types, MATRIX_DIM, COMPU_METHOD linear scaling, AXIS_PTS references and BYTE_ORDER.
- Unresolved A2L datatype/geometry imports are marked `import_review` and are write-locked until the user validates them in Map Properties.
- Custom/imported maps now persist byte order in `.mcalproj`.

## Retained from v1.8.0 and v1.8.1

- WinOLS-style project/object tree: Versions, Maps, Potential/axis candidates, Bookmarks.
- `.mcalproj` project files with SHA-256 bound original BIN and compact delta versions.
- Immutable **Ori** plus named tune versions.
- Undo/redo patch history.
- 8/16/32-bit data view; signed/unsigned; DEC/HEX; BE/LE interpretation.
- Data/Hexdump, **2D Finder**, Map/Text, 2D Map, 3D Map and Differences workspaces.
- Raw 2D Finder with adjustable row width (4–64 values) for manual pattern alignment/map discovery.
- Native Tk 2D graph and pseudo-3D wireframe (no plotting dependency required).
- Rectangular map-cell selection with Set, Add Raw, Percent and Multiply edits.
- Double-click cell raw editing.
- Project-local map Properties editor: title, category, address, geometry, type, units, equation and description.
- Manual map creation from a current address or structural candidate.
- Exact parallel-map/block finder.
- Monotonic 16-bit axis candidate scanner across the MM8GMC calibration region.
- Address bookmarks and jump navigation.
- Map-level difference browser against Ori or an external compare BIN.
- Existing strict target detection, MM8GMC checksum, DTC fail-closed rules and native REV15 54-map catalog retained.

Candidate scanning is deliberately **structural only**. MarelliCal does not turn a visual pattern into a named engine function without evidence.

Run `RUN_CLASSIC_WINDOWS.bat` with Python 3. Tkinter is included with standard python.org Windows installers.
