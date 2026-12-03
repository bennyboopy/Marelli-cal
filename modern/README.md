# MarelliCal 8GM

Independent GPL-3.0 ECU calibration editor fork based on ZedSuite v1.2.4.

## Current milestone: v0.5.0 — dedicated MM8GMC usability workflow

Steps 1–4.5 established the fork, native MM8GMC detector, frontend support, build tooling, fail-closed Flash Manager, and MPPS V18 discovery path. v0.5.0 makes the verified HW550 / 55236518 workflow explicit in the main editor with an **8GMC Tools** card: labeled checksum Verify/Correct controls, checksum-verified Flash BIN export, Compare to Ori, the exact-record MM8GMC DTC Mask Manager, Rear O2 + Catalyst preset, MPPS Flash Manager access, and an in-app workflow guide.

See `MM8GMC_TOOLS_GUIDE.md`, `STEP5_0_USABILITY_STATUS.md`, and `V0_5_0_RELEASE_NOTES.md`.

### Verified MM8GMC target

- ECU: Magneti Marelli MM8GMC / HW550
- software: `55236518`
- image size: 2 MiB
- processor: MPC5565 / e200z6 VLE
- calibration set: REV14, 46 native objects
- byte order: big-endian

Detection remains intentionally strict: fixed boot/header signatures must agree before fixed-address REV14 definitions are emitted.


### Step-4.5A Flash Manager

The editor now exposes an **MPPS V18 Flash Manager** for the verified MM8GMC target. It provides strict HW/SW/boot signature checks, the validated MM8GMC checksum algorithm, support-voltage and original-backup interlocks, simulated Micro read/write, byte-for-byte read-back verification, and session logging.

**Physical MPPS V18 USB access is intentionally disabled in this milestone.** Real ECU Identify/Read/Write belongs to Step 4.5B after the exact user's V18 interface protocol is captured and verified. See `MPPS_V18_INTEGRATION.md`.

### Step-4 build entry points

On Windows:

- `DOCTOR_WINDOWS.bat` — diagnose Node/Rust/MSVC/WebView2 prerequisites
- `BOOTSTRAP_WINDOWS.bat` — install/initialize supported build prerequisites and run `npm ci`
- `TEST_WINDOWS.bat` — compile/run the native MM8GMC Rust test gate
- `PROBE_MM8GMC_WINDOWS.bat` — drag/drop a BIN to the native `mm8gmc_probe`
- `RUN_DEV_WINDOWS.bat` — launch the Next.js + Tauri development application
- `BUILD_WINDOWS.bat` — run tests, build the Tauri/NSIS release, collect artifacts, and generate SHA-256 hashes
- `MPPS_DIAG_WINDOWS.bat` — basic read-only USB/driver diagnostics for the MPPS V18 interface
- `MPPS_DISCOVERY_WINDOWS.bat` — extended read-only installed-file, process-module, driver, VID/PID, and transport-library discovery; creates an analysis ZIP excluding `.Key` files

See `BUILDING.md` and `STEP4_BUILD_SCRIPTS_STATUS.md` for details.

### Included 8GMC assets

- REV14 XDF and engineering notes
- resolved MM8GMC DTC registration-mask catalog
- 46-map native-map manifest
- native Rust detector and `mm8gmc_probe`
- verified-target frontend profile
- Step 1–4 status/self-test material

## Milestone boundary

Step 4.5B discovery still does **not** perform physical MPPS/ECU traffic and does not enable real erase/program. The next transport milestone is read-only physical interface identification and ECU Identify/Read after the installed `C:\MPPS` software tree and device report are captured. The compiled release remains Step 5.

The original upstream README is retained as `UPSTREAM_README.md`.

## Upstream

Based on ZedSuite by LeZed97/ZedPerf, licensed GPL-3.0-only. MarelliCal 8GM is an independent derivative and does not use the ZedSuite product identity as its distributed identity.
