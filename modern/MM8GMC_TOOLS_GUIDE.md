# MarelliCal 8GM — MM8GMC Tools Guide

This guide describes the dedicated **8GMC Tools** workflow for the verified Marelli MM8GMC HW550 / SW 55236518 target.

## 1. Start with Ori, then create a tune Version

Load the 2 MiB MM8GMC image and create/open the project. The strict verified target must identify as:

- ECU: MM8GMC
- Hardware: MM8GMCHW550
- Software: 55236518
- Variant: 8GMCC232
- Definition set: REV14 / 46 native maps

Keep **Ori** untouched. Create a new Version before applying tuning or DTC changes. MM8GMC DTC write controls are disabled while Ori is selected.

## 2. 8GMC Tools panel

For the verified target the normal editor sidebar contains a dedicated **8GMC Tools** card.

### Verify Checksum

Read-only. Builds the current version image including unsaved editor changes and verifies the validated MM8GMC checksum at `0x1F0016..0x1F0019`.

- `CK VALID` — image integrity is correct.
- `CK INVALID` — current edits changed the image and checksum correction is required before programming.
- `CK CHECKING` — validation is in progress.

### Correct Checksum

Corrects only the validated MM8GMC integrity field. If the current bytes already validate, no bytes are changed. If correction is required, it becomes part of the current tune version rather than altering Ori.

### Export Flash BIN

Preferred route for a programming file. MarelliCal:

1. assembles the current version including current edits;
2. verifies the strict HW550 / 55236518 / 8GMCC232 image signature;
3. applies the validated MM8GMC checksum correction when required;
4. verifies the resulting checksum again;
5. exports a `*_FlashReady.bin` without changing the immutable original image.

This local MM8GMC export path does not depend on upstream ZedSuite mappack/account unlock state.

### Compare to Ori

Opens the normal compare workflow with the current tune version against Ori so that calibration/DTC differences can be reviewed before export.

## 3. MM8GMC DTC Mask Manager

The MM8GMC button uses exact registration records for this software, not the inherited Bosch DTC implementation.

Built-in verified records:

| DTC | Address | Purpose | Confidence |
| --- | ---: | --- | --- |
| P0420 | `0x1C232C` | Catalyst efficiency | VERY HIGH |
| P0137 | `0x1C2398` | Downstream O2 low voltage | HIGH |
| P0138 | `0x1C2248` | Downstream O2 high voltage | HIGH |
| P0139 | `0x1C23A4` | Downstream O2 slow response | HIGH |
| P0140 | `0x1C23B0` | Downstream O2 no activity | HIGH |
| P0141 | `0x1C23C8` | Downstream O2 heater | HIGH |

Two quick selections are supplied:

- **P0420 only**
- **Rear O2 + Catalyst** — P0420/P0137/P0138/P0139/P0140/P0141

Masking uses the resolved 12-byte registration grammar: zero the first four registration/DTC bytes and preserve the remaining eight metadata bytes. The operation fails closed if a record does not exactly match the verified stock or already-masked pattern.

The preset intentionally preserves upstream/B1S1 P0131/P0132/P0133/P0135. P0136 is not auto-masked because its canonical registration record remains unresolved.

**Restore selected from Ori** is allowed only when the immutable project original exactly contains the verified stock registration bytes.

Run **Correct Checksum** or **Export Flash BIN** after any DTC changes.

## 4. Rear O2 + Catalyst shortcut

The dedicated **Rear O2 + Catalyst** button opens the DTC manager with the six-code package preselected. Nothing is written until the race/off-road acknowledgement is checked and **Mask selected** is pressed.

## 5. MPPS Flash Manager

The Flash Manager performs the MM8GMC programming preflight and currently supports the simulator/discovery path. Physical MPPS V18 programming remains hard-disabled until the FTDI/CDM device transport is identified and validated through read-only ECU Identify/Micro Read work.

The intended eventual path is:

`Export Flash BIN -> MPPS preflight -> original Micro backup -> write -> readback verification`

## 6. Effect Tuner

The 8GMC Tools panel reserves an **Effect Tuner** position. In v0.5.0 it remains disabled because the older Python MarelliCal Effect Tuner has not yet been ported to the ZedSuite map/version model. The button is deliberately labelled **Port scheduled next** rather than silently routing to uncertain behavior.

## Recommended workflow

1. Load stock image / open project.
2. Keep Ori untouched and create a tune Version.
3. Edit REV14 maps and/or use a verified DTC preset.
4. Compare current version to Ori.
5. Verify checksum.
6. Correct checksum if required.
7. Export Flash BIN.
8. Run MPPS Flash Manager preflight before physical programming is eventually enabled.
