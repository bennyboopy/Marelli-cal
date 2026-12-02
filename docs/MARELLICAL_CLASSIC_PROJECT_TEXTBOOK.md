# MarelliCal Classic Project Textbook

This document consolidates the current architectural/workflow chapters carried with the Classic track. Calibration evidence itself remains sourced from the shared MM8GMC core and the larger Fiat ECU textbook/evidence register.

---

# Chapter 6.5 — Dual Interfaces, Single Calibration Truth

MarelliCal now deliberately separates **calibration truth** from **operator interface**. The Classic interface serves expert binary/map workflows similar to WinOLS. The Modern interface serves guided MM8GMC workflows such as Effect Tuner, Injector Studio, DTC management, checksum/export, and MPPS preflight. They are not allowed to maintain independent calibration constants.

The authoritative machine-readable layer is `mm8gmc_core_v3.json`. It records strict target signatures, project checksum locations/algorithm, the six resolved DTC registration records, and the REV15 delta definitions with address, data type, confidence, and write policy. A generator emits both Python and Rust representations. A sync test regenerates both and requires byte-identical output before release.

This architecture matters because MM8GMC reverse engineering evolves continuously. A correction such as signed S16 injector voltage handling, a DTC address, or a map confidence downgrade must change once and propagate to both interfaces. It also permits the interfaces to diverge productively: Classic can remain dense and expert-oriented while Modern can stay guarded and guided without changing what is known about the ECU.

Current real-image parity remains: the supplied stock and modified 55236518 images share the REV15 injector-family values through 0x5038, including the signed voltage tail -25/-50; 0x5039 differs 6500→6800 and remains research-only rather than being promoted to a proven rev limiter.


---

# Chapter 6.6 — One Native REV15 Catalog for Both MarelliCal Interfaces

## Objective

Eliminate the architectural distinction between a 46-map REV14 base and an eight-map REV15 add-on. Both MarelliCal interfaces now consume one normalized 54-object catalog.

## Why normalization was required

The source REV15 XDF contains useful evidence but is not a perfect application-internal schema. In particular, the stoichiometric AFR constant is represented as an X-axis-only one-cell table, while some signed objects require semantic handling beyond a naive generic importer. Native normalization makes these properties explicit once.

## Result

Classic v1.7.2 uses the 54-object shared catalog as its default map tree. Modern core v0.6.5 generates `REV15_NATIVE[54]` from the same schema and exposes a fail-closed detector adapter.

The application layers therefore no longer need to remember that stoich was the historical 46th-map special case or that REV15 began life as eight appended research definitions.

## Evidence boundary

Native visibility does not elevate research semantics. Objects marked unresolved/provisional remain so. Modern write policy remains conservative, while Classic exposes expert raw access only after warnings for protected/research objects.


---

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
