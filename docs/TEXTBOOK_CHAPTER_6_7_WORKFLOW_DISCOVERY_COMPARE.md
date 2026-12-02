# Chapter 6.7 — Discovery, Structural Similarity, and Selective Calibration Compare

## 6.7.1 Workflow objective

Classic is intended to support the expert calibration loop rather than imitate WinOLS cosmetically:

`raw ROM → visually align → select data/axis → define object → search relatives → compare versions → selectively merge/revert → checksum/export`

v1.8.2 closes three missing links in that loop: direct axis assignment from raw Finder, ranked structural map discovery, and a cell-level version comparison/merge workspace.

## 6.7.2 Axis assignment is explicit

A Finder selection can be assigned to the current map's X or Y axis. The selected raw value count must exactly equal the map's corresponding dimension. MarelliCal records address, width, signedness and byte order from the Finder selection, while preserving user-defined units/conversion. A count mismatch is rejected instead of being coerced.

## 6.7.3 Candidate search is evidence, not semantics

The automatic map scanner ranks likely table regions using monotonic-axis candidates, common table dimensions, local axis proximity, uniqueness and raw-data smoothness. It produces an address, proposed geometry and evidence score only. The scanner intentionally does not call a region "spark", "fuel", "boost", etc.

This mirrors the project evidence discipline: structure can justify *where to investigate* without proving *what the calibration means*.

## 6.7.4 Similarity search goes beyond exact duplicates

Exact byte-copy search remains available. v1.8.2 adds a same-length structural search using correlation and least-squares affine fit. This can surface related calibration banks whose shapes are similar but whose absolute values differ, such as Normal/Sport or alternate operating-mode families.

A high correlation is treated as a relationship candidate only. It does not establish shared runtime ownership or units.

## 6.7.5 Comparison becomes an editing workspace

The comparison workspace displays one selected map from a source (Ori, saved version, or external BIN) next to the active working version in Table, 2D and 3D form. Differing table cells are shaded and plot vertices are marked.

Selected cells can be copied from the comparison source into the active version, or selectively reverted to Ori. This permits controlled calibration merges without replacing an entire map or file.

## 6.7.6 MM8GMC evidence boundary

No MM8GMC functional interpretation changed in this release. The shared REV15 54-map core, strict target signatures, checksum invariant, DTC registration grammar, and research/write-policy labels remain authoritative. v1.8.2 is an expert-workflow release, not a new tune or reverse-engineering conclusion.
