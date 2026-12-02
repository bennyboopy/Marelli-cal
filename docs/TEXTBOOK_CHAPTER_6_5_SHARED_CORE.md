# Chapter 6.5 — Dual Interfaces, Single Calibration Truth

MarelliCal now deliberately separates **calibration truth** from **operator interface**. The Classic interface serves expert binary/map workflows similar to WinOLS. The Modern interface serves guided MM8GMC workflows such as Effect Tuner, Injector Studio, DTC management, checksum/export, and MPPS preflight. They are not allowed to maintain independent calibration constants.

The authoritative machine-readable layer is `mm8gmc_core_v3.json`. It records strict target signatures, project checksum locations/algorithm, the six resolved DTC registration records, and the REV15 delta definitions with address, data type, confidence, and write policy. A generator emits both Python and Rust representations. A sync test regenerates both and requires byte-identical output before release.

This architecture matters because MM8GMC reverse engineering evolves continuously. A correction such as signed S16 injector voltage handling, a DTC address, or a map confidence downgrade must change once and propagate to both interfaces. It also permits the interfaces to diverge productively: Classic can remain dense and expert-oriented while Modern can stay guarded and guided without changing what is known about the ECU.

Current real-image parity remains: the supplied stock and modified 55236518 images share the REV15 injector-family values through 0x5038, including the signed voltage tail -25/-50; 0x5039 differs 6500→6800 and remains research-only rather than being promoted to a proven rev limiter.
