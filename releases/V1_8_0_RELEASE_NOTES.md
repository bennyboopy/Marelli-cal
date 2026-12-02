# MarelliCal Classic v1.8.0 Release Notes

## Expert Desktop / WinOLS-style workflow pass

This release is a major GUI/workflow update on top of v1.7.2's native 54-map REV15 catalog.

### Project and versions
- `.mcalproj` project format.
- Original BIN SHA-256 validation on project reopen.
- Immutable Ori.
- Working and named tune versions.
- Compact contiguous byte-delta storage instead of full duplicate 2 MiB images.
- Project metadata: project name, vehicle, ECU and notes.
- Undo/redo patch history.

### Data / hexdump
- 8, 16 or 32-bit interpretation.
- signed or unsigned.
- DEC or HEX.
- BE or LE display.
- direct address jump and raw value editing.
- address bookmarks.

### Raw map discovery
- new 2D Finder.
- adjustable row width 4..64 values.
- page navigation.
- calibration-region monotonic axis candidate scan.
- manual map creation from current address or a candidate.
- exact parallel-block search.

### Map workspace
- matrix-style map table.
- engineering or raw display.
- rectangular Shift-click cell selection.
- double-click raw cell edit.
- Set, Add Raw, Percent and Multiply operations.
- project-local map properties and documentation.
- transpose display.
- native 2D graph.
- native pseudo-3D wireframe.
- affine conversion display supports forms such as `X*0.1+2` and `X/10-3`.

### Compare
- compare current version to Ori.
- optional external compare BIN.
- map-level changed-cell and changed-byte counts.
- raw changed-run browser.

### MM8GMC safeguards retained
- strict 2 MiB HW550 / SW55236518 / 8GMCC232 target recognition.
- validated checksum algorithm and checksum-aware export prompt.
- exact-record rear-O2/catalyst DTC mask with mismatch fail-closed behavior.
- native 54-map REV15 catalog, signedness and evidence/write-policy labels.

### Validation
- Python compile: PASS.
- core + project/scanner unit tests: 14/14 PASS.
- GUI instantiation / real-stock smoke test under virtual X display: PASS.
- strict target + checksum: PASS on stock and modified supplied BINs.
- native 54-map decode: PASS.
- stock/mod map delta remains the expected eight native objects.
- real calibration-region axis scan: 250 top candidates returned in ~0.1 s in this environment.

This is source-level validated. A packaged Windows EXE has not been produced in this environment.
