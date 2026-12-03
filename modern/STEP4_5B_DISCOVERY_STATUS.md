# MarelliCal 8GM Step 4.5B — MPPS V18 discovery

## Status

The supplied MPPS V18.12.3.8 package has been statically characterized without executing the Windows binaries. Real MPPS USB traffic remains disabled.

## Confirmed from the supplied package

- Main package SHA-256: `1e03e3a2aa4572c0143913fdef1fe03b7100033385c959d4af43412c142860f5`
- Main package is a 32-bit Astrum InstallWizard installer.
- The Astrum package overlay begins at file offset `0x32C00`.
- The package metadata was decoded offline.
- Product: `MPPS`
- Publisher metadata: `Amt-Cartech Ltd`
- Installer internal display version: `18.39`
- Default install path: `C:\MPPS`
- Installed-program references include `Mpps.exe`, `MultiBoot.exe`, and `Tricore Boot.exe`.
- Separate license SFX also targets `C:\MPPS` and contains `MultiBoot.Key`, `TPBoot.Key`, `Tricore.Cfg`, and `41363130.Key`.
- No physical MPPS interface command was sent during analysis.

## New discovery tooling

`MPPS_DISCOVERY_WINDOWS.bat` runs a read-only PowerShell collector that records:

- installed `C:\MPPS` file inventory, size, SHA-256 and PE version metadata;
- candidate EXE/DLL/driver/config transport files;
- USB PnP Hardware IDs, service, provider and driver version;
- signed-driver/INF metadata;
- COM-port enumeration;
- loaded modules when `Mpps.exe`, `MultiBoot.exe`, or `Tricore Boot.exe` is already running.

With `-CollectAnalysisFiles` (enabled by the BAT wrapper), the collector creates a ZIP of candidate EXE/DLL/SYS/INF/CAT/CFG files for offline API analysis. `.Key` files are excluded from that ZIP.

## Still required before real transport

1. Install this exact package on the Windows machine used with the MPPS interface.
2. Connect the MPPS interface.
3. Open `Mpps.exe` but do not start a write operation.
4. Run `MPPS_DISCOVERY_WINDOWS.bat`.
5. Return the JSON report and analysis ZIP.
6. Identify the actual USB API boundary from those files/modules.
7. Implement ECU Identify first, then read-only Micro read.
8. Compare the MarelliCal read byte-for-byte with the MPPS application read.
9. Only after read validation consider physical write support.

Physical write remains fail-closed in `RealMppsV18UsbTransport`.
