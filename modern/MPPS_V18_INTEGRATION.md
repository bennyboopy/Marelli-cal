# MPPS V18 integration plan

Step 4.5A intentionally separates ECU safety logic from the physical MPPS interface protocol.

## Current transport

`MPPS V18 simulator` is the only enabled transport. It exercises:

1. strict ECU target recognition;
2. Micro read and backup creation;
3. write preflight;
4. validated MM8GMC checksum correction when selected;
5. simulated erase/program;
6. byte-for-byte read-back verification;
7. operation logging.

## Required inputs for Step 4.5B

Provide the exact MPPS V18 software installation used with the interface, preferably as an installation-folder ZIP. Useful files include the application executable, DLLs, driver `.inf/.sys/.cat` files, configuration/resource/protocol databases, and interface firmware resources.

Also capture the Windows Device Manager Hardware IDs for the USB interface.

The first physical milestone is ECU Identify. The second is a read-only Micro read whose output is compared byte-for-byte with the existing MPPS application. Physical erase/write stays disabled until both pass.

## Device diagnostics helper

Run `MPPS_DIAG_WINDOWS.bat` with the interface connected. It creates `dist/diagnostics/MPPS_V18_DEVICE_REPORT.txt` containing likely MPPS/FTDI USB hardware IDs and driver metadata. The script is read-only and sends no ECU/interface commands.

## Step 4.5B package analysis (18.12.3.8)

The supplied `MPPS V18.12.3.8.exe` has now been statically identified as an Astrum InstallWizard package. Its decoded installer metadata specifies `C:\MPPS`, `Mpps.exe`, `MultiBoot.exe`, `Tricore Boot.exe`, and internal display version `18.39`. The separate license SFX also targets `C:\MPPS`.

See `MPPS_V18_PACKAGE_ANALYSIS_18.12.3.8.md` for hashes and the offline metadata-decoding result.

Run `MPPS_DISCOVERY_WINDOWS.bat` after installation. For best evidence, run it once while `Mpps.exe` is open and the MPPS interface is connected. The collector only enumerates files/modules/devices; it does not open the interface or transmit ECU traffic.
