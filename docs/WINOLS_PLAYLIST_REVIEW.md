# WinOLS Playlist Review -> MarelliCal Classic v1.8.0

Reference playlist supplied by the project user:

**101: WinOLS Guide - EDC15 Basic Map Finding**

The playlist is primarily a *working-method* tutorial rather than a UI feature catalogue. The transferable value for MarelliCal is the repeated sequence used to identify and document unknown calibration structures.

## Observed workflow patterns

### 1. Project first, then interpretation
The beginner workflow creates/saves a project before most editing work, and project/vehicle metadata can be retained with the file. MarelliCal v1.8.0 now has `.mcalproj` files, vehicle/ECU/notes fields, SHA-256 binding to the original BIN, immutable Ori and named tune versions.

### 2. Numeric representation is a first-class tool
The videos deliberately change representation because the same bytes can become understandable or misleading depending on 8/16-bit interpretation, decimal/hex display and scaling. The beginner material specifically favors 16-bit decimal as a useful starting point.

MarelliCal now exposes 8/16/32-bit, signed/unsigned, DEC/HEX and BE/LE controls in the main toolbar.

### 3. Raw 2D shape finding before a map is known
The tutorials repeatedly inspect the raw binary in 2D, change the effective row width until repeating structures line up, and only then infer map geometry. This is the main reason for the new **2D Finder** view. It renders raw interpreted data in stacked rows and lets the user change width from 4 to 64 values.

### 4. Maps are manually defined and documented
The playlist demonstrates creating a map from a suspected block, choosing row/column counts, identifying axis starts, setting factors/offsets, then renaming and commenting the map.

MarelliCal now supports manual maps with address, rows, columns, bit width, signedness, units, conversion equation, X-axis address and Y-axis address. Existing map properties can be overridden locally in the project without modifying the authoritative shared MM8GMC schema.

### 5. Axes are investigated independently
The tutorials find likely axis data, verify RPM/pedal/airflow-like patterns, and warn against confusing an axis with table data. MarelliCal's axis candidate scanner therefore reports only monotonic structural candidates: address, count, range and direction. It never names the physical quantity automatically.

### 6. Map properties/comments matter
Renaming, descriptions, units and comments are used as the working notebook. MarelliCal's right-side inspector plus project-local Properties dialog provides the same role, while the shared REV15 confidence/evidence labels remain visible.

### 7. Parallel maps are useful evidence
The playlist searches nearby/parallel maps and uses repeated structure as corroborating evidence. MarelliCal's **Parallel** command searches the full image for exact copies of the selected map block and provides jump-to-address results.

### 8. View switching is constant
The workflow moves between raw/text, 2D and 3D rather than treating one representation as authoritative. MarelliCal now has dedicated Data/Hexdump, 2D Finder, Map/Text, 2D Map, 3D Map and Differences workspaces.

### 9. Compare before changing conclusions
The wider vagecumap training set includes comparisons between related ECU files/maps. MarelliCal now shows map-level and raw-run differences against Ori or an external compare BIN, and the project model keeps named tune snapshots.

### 10. Visual pattern recognition is not semantic proof
The videos repeatedly rely on recognizable shapes but also caution that a tuner should understand why a limiter/map exists before arbitrarily changing it. MarelliCal keeps this distinction explicit: native evidence levels and research warnings are retained, and structural scan results are never promoted to named functions automatically.

## Implemented in v1.8.0

- WinOLS-like dense menu + toolbar + project tree layout.
- Project metadata and `.mcalproj` files.
- Ori + named versions using compact byte-delta snapshots.
- Undo/redo.
- 8/16/32-bit interpretation.
- Signed/unsigned, decimal/hex, big/little endian display.
- Raw 2D Finder with adjustable row width.
- Hex/data view and address navigation.
- Map/text matrix with rectangular selection.
- Set/Add/%/Multiply edit operations.
- Native 2D and pseudo-3D visualization without external plotting libraries.
- Editable project-local map properties.
- Manual map creation.
- Structural monotonic axis scanner.
- Exact parallel-map search.
- Bookmarks.
- External BIN compare plus Ori compare.
- Map-level changed-cell counts and raw byte-run differences.
- Checksum verify/correct and checksum-aware export prompt.
- Existing strict MM8GMC target/DTC safeguards and native REV15 54-map catalog.

## Deliberately not cloned

MarelliCal does **not** copy WinOLS branding, logos, proprietary icons, source code or proprietary database formats. The interface is an independent implementation of common calibration-editor workflows. EVC-specific licensing, plugin infrastructure and proprietary DAMOS/A2L services are outside this release.

## Follow-up implementation — v1.8.1

The next pass closes the manual-discovery loop observed throughout the tutorial workflow. The raw 2D Finder is no longer only a visualization: a user can drag a contiguous raw region and create a new map definition directly from that selection. Finder row width is preserved only when the selected span forms complete rows; otherwise the definition deliberately falls back to one contiguous row instead of inventing a stride.

Maps can now remain open in separate live Table/2D/3D windows for side-by-side work. A conservative ASAP2/A2L CHARACTERISTIC importer was also added so external definitions can enter the same project tree. Any unresolved datatype or geometry is write-locked behind an explicit review step.
