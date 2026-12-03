# MarelliCal Classic v1.8.2 — Expert Workflow

MarelliCal Classic is the dense, WinOLS-style interface for the Fiat/Marelli MM8GMC HW550 / SW 55236518 reverse-engineering project.

v1.8.0 established the playlist-informed workflow and v1.8.1 added raw selection, detachable windows and conservative A2L import. v1.8.2 closes the next expert loop: Finder selections can become X/Y axes directly, likely map structures can be ranked automatically, parallel search now finds structurally similar maps as well as exact copies, and a side-by-side comparison workspace supports selective cell copy/revert. The original reference remains the linked **“101: WinOLS Guide - EDC15 Basic Map Finding”** playlist. The goal is functional familiarity — project tree, raw map discovery, representation changes, map properties, axes, parallel maps, versions, compare and multiple visualization modes — while retaining MarelliCal branding and MM8GMC-specific evidence/safety rules.

## Launch on Windows

Open [RUN_MARELLICAL_WINDOWS.bat](RUN_MARELLICAL_WINDOWS.bat) and choose **Classic** or **Modern**.

- **Classic v1.8.2** uses Python 3 with Tkinter. You can also open [the Classic launcher](classic/RUN_CLASSIC_WINDOWS.bat) directly.
- **Modern v0.5.0** uses the Rust/Tauri and Next.js desktop source in [modern/](modern/). For first-time setup, see [the Modern build guide](modern/BUILDING.md). The selector starts the Modern development build using its existing Windows launcher.

Each mode opens as a separate application. Modern runs its bundled v0.5.0 calibration backend.

## Core workflow

1. Open a BIN; MarelliCal creates a project with immutable `Ori` and editable `Working`.
2. Use the Data view to switch 8/16/32-bit, signed/unsigned, decimal/hex and BE/LE interpretation.
3. Use **2D Finder** and change row width to visually align raw data structures. Drag across a contiguous region and choose **Create map from selection** to carry its address/type/geometry into the map-definition dialog.
4. Open one of the 54 native REV15 maps, scan for monotonic axis candidates, import reviewed ASAP2/A2L definitions, or create a manual map from an address.
5. Define/adjust map title, category, address, geometry, signedness, units and conversion equation in Properties.
6. Use **Parallel/Similar** search for exact copies or same-shape calibration candidates. Structural similarity reports correlation/affine fit but does not assert ECU semantics.
7. Open the **Compare Workspace** to view Ori/another version/external BIN beside the active version in table/2D/3D form, then selectively copy or revert cells.
8. Select map cells and apply Set, Add Raw, Percent or Multiply edits. Undo/redo is patch-based.
9. Save named tune versions.
10. Verify/correct the validated MM8GMC checksum before export.

## Files

- `classic/classic_app.py` — Expert Desktop GUI.
- `classic/project_model.py` — version/project/undo model.
- `classic/map_scanner.py` — structural axis, parallel-block finder and raw-selection geometry.
- `classic/definition_importer.py` — conservative ASAP2/A2L CHARACTERISTIC importer.
- `classic/mm8gmc_core.py` — MM8GMC decoding/checksum/DTC/native-map logic.
- `shared/mm8gmc_core_v3.json` — shared calibration source of truth.
- [`WINOLS_PLAYLIST_REVIEW.md`](docs/WINOLS_PLAYLIST_REVIEW.md) — playlist workflow review and implementation mapping.
- [`V1_8_0_RELEASE_NOTES.md`](releases/V1_8_0_RELEASE_NOTES.md) — previous workflow release.
- [`V1_8_1_RELEASE_NOTES.md`](releases/V1_8_1_RELEASE_NOTES.md) — raw-selection, detached-window and A2L update.
- [`V1_8_2_RELEASE_NOTES.md`](releases/V1_8_2_RELEASE_NOTES.md) — direct axis assignment, structural map scanner, similarity search and comparison workspace.
- [`MARELLICAL_CLASSIC_PROJECT_TEXTBOOK.md`](docs/MARELLICAL_CLASSIC_PROJECT_TEXTBOOK.md) — consolidated Classic architecture/workflow chapters.
- [`A2L_IMPORT_GUIDE.md`](docs/A2L_IMPORT_GUIDE.md) — supported ASAP2/A2L subset and review rules.

Structural map/axis candidates are never automatically assigned ECU semantics. Research/protected REV15 maps remain visibly marked and require an expert warning before raw writes.

## Repository layout

- [classic/](classic/) contains the Python/Tkinter application, Windows launcher, and tests.
- [modern/](modern/) contains the Modern desktop app and its build scripts.
- [shared/](shared/) contains the calibration catalog, shared data, and audit reports.
- [tools/](tools/) contains the generation and verification scripts.
- [docs/](docs/) contains guides, reference material, and screenshots.
- [releases/](releases/) contains release notes, historical patches, and the packaged self-test report.
- [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json) records the imported Classic release files and their checksums.

From the repository root, run the Classic checks with Python 3:

```sh
python -m unittest discover -s classic/tests
python tools/verify_generated_sync.py
```

The core tests require two ECU binary fixtures at `/mnt/data/55236518 original(1).bin` and `/mnt/data/55236518(1).Bin`. The archive did not include them. To run the tests that do not need those fixtures, use `python -m unittest discover -s classic/tests -p test_definition_importer.py` and `python -m unittest discover -s classic/tests -p test_project_model.py`.

The Rust static verifier requires a Rust source tree, which was absent from the Classic archive.
