# MarelliCal 8GM Step 4.5A — MPPS V18 Flash Manager

## Status

Implemented as a safe flashing framework with an in-memory MPPS V18 simulator transport.
Physical MPPS V18 USB access is deliberately disabled until the exact command protocol of the user's interface is captured and verified.

## Implemented

- Tauri/Rust Flash Manager state and command API.
- Strict MM8GMC HW550 / 55236518 / 8GMCC232 target guard.
- Native verified MM8GMC checksum analysis and correction at `0x1F0016`.
- Support-voltage guard (12.2 V engineering minimum in this framework; not represented as an MPPS vendor specification).
- Mandatory same-session Micro read/backup before write.
- Write-image 2 MiB size check.
- Exact connected-target and write-image target verification.
- Optional checksum correction before write.
- Simulated erase/program/read-back sequence.
- Byte-for-byte read-back verification.
- Session operation/protocol log.
- Backup Save-As from the frontend.
- Frontend MPPS V18 Flash Manager modal and editor-toolbar entry point.
- Existing general checksum/export path now recognizes MM8GMC.
- Physical transport abstraction reserved in `flash/mpps_transport.rs`.
- Read-only Windows MPPS device/driver diagnostics collector.
- Real USB connect command fails closed by design.

## Deliberately not implemented yet

- USB enumeration/driver binding for the user's MPPS V18 interface.
- Real MPPS command framing/session security.
- Physical CAN/OBD ECU Identify.
- Physical Micro/EEPROM read.
- Physical erase/program/write.
- Recovery/bootstrap protocol.

Those belong to Step 4.5B after the user's actual MPPS V18 software/driver package and hardware IDs are available for protocol characterization.

## Safety behavior

A simulated write cannot run until every blocking preflight check passes. The same preflight layer is intended to sit in front of the future physical transport, so transport work cannot bypass target, voltage, backup, or checksum checks.
