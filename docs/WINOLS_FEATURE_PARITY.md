# WinOLS-style Feature Parity — MarelliCal Classic v1.8.0

| Workflow / feature | v1.8.0 | Notes |
|---|---|---|
| Project/object tree | Yes | Versions, categorized maps, candidates, bookmarks |
| Immutable original | Yes | `Ori` is read-only |
| Named tune versions | Yes | Compact byte-delta snapshots |
| Project metadata/comments | Yes | `.mcalproj` |
| Hex/data view | Yes | 8/16/32-bit |
| Decimal / hexadecimal | Yes | Toolbar switch |
| Signed / unsigned | Yes | Toolbar switch |
| Big / little endian view | Yes | MM8GMC writes still use defined BE map types |
| Raw 2D map-finding view | Yes | Adjustable row width 4–64; `W`/`Shift+W` while Finder is active |
| Map table/text view | Yes | Engineering/raw display |
| 2D map graph | Yes | Built-in Tk canvas |
| 3D map graph | Yes | Built-in pseudo-3D wireframe |
| Create manual map | Yes | Address, geometry, type, axes, units/equations |
| Edit map properties | Yes | Project-local overrides; shared core unchanged |
| Axis address/factor/offset | Yes | Equation supports common affine forms |
| Parallel/duplicate map search | Yes | Exact raw-block search |
| Automatic/potential map search | Partial | Structural monotonic-axis candidates only; no semantic auto-labeling |
| Compare Ori/current | Yes | Map-level + raw-run changes |
| External file compare | Yes | Load compare BIN |
| Undo/redo | Yes | Byte-patch history |
| Bookmarks | Yes | Address bookmarks in project tree |
| Bulk cell Set/Add/%/Multiply | Yes | Rectangular Shift-click selection |
| Transpose map display | Yes | Non-destructive display transpose |
| XDF import | Yes | Includes REV15 scalar/signed special handling |
| Native REV15 catalog | Yes | 54 definitions without XDF |
| MM8GMC checksum | Yes | Verify/correct + export prompt |
| Exact DTC mask tools | Yes | Project MM8GMC rules; fail closed |
| DAMOS/A2L import | Not yet | Candidate for later Classic release |
| Script/plugin ecosystem | Not yet | No attempt to reproduce proprietary EVC infrastructure |
| Pixel-identical WinOLS skin | No | Deliberately independent branding/icons |

## v1.8.1 workflow parity additions

| Workflow behavior | v1.8.1 status |
| --- | --- |
| Select raw structure directly in 2D finder | Implemented: click-drag exact contiguous value span |
| Create map from raw selection | Implemented: address/type/endian/geometry prefilled; no invented stride |
| Multiple independent map windows | Implemented: detachable live Table / 2D / 3D windows |
| External ASAP2/A2L definitions | First-pass conservative importer with review lock |
| Little-endian imported/custom maps | Implemented at map and axis level |
| DAMOS/vendor extensions | Not claimed; requires later format-specific work |
| Full dock/re-dock window manager | Not yet; windows detach but do not re-dock |

## v1.8.2 workflow parity additions

| Workflow behavior | v1.8.2 status |
| --- | --- |
| Assign raw Finder selection directly as X/Y axis | Implemented; exact dimension match required |
| Ranked likely-map search | Implemented structurally; no automatic semantic labels |
| Similar/parallel map search with different values | Implemented using correlation + affine-fit metrics |
| Side-by-side saved-version compare | Implemented for Ori / saved version / external BIN vs current |
| Changed-cell highlighting in table | Implemented |
| Changed vertices in 2D / 3D | Implemented |
| Copy selected cells from comparison | Implemented |
| Revert selected cells to Ori | Implemented |
| Automatic functional naming from pattern | Deliberately not implemented |
