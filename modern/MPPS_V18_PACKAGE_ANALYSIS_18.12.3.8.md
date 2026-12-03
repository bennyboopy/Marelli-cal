# MPPS V18.12.3.8 package analysis

Source archive supplied by the project user:

`MPPS 18.12.3.8 OKY DOKY.zip`

This analysis is static/offline. None of the supplied Windows executables were executed.

## Outer archive

The ZIP contains three files:

| File | Size | SHA-256 |
|---|---:|---|
| `MPPS V18.12.3.8.exe` | 20,678,432 | `1e03e3a2aa4572c0143913fdef1fe03b7100033385c959d4af43412c142860f5` |
| `MPPS V18.12.3.8 License.exe` | 311,775 | `0cc25dbbbc28fb7bbde33c04a2293c062138a9081a291d4b679dc7bfa8254b1d` |
| `MPPS_carlist 18.12.3.8.pdf` | 137,538 | `10c3a2b58a23c113207f24ff852c71c95ad17a3acf1e3cf2224646a4ef309a60` |

## Main installer

`MPPS V18.12.3.8.exe` is a 32-bit PE installer built with **Astrum InstallWizard**.

PE structure:

- `.text` raw end: `0x2B000`
- `.rdata` raw end: `0x2D600`
- `.data` raw end: `0x30C00`
- `.rsrc` raw end: `0x32C00`
- Astrum package overlay begins at file offset `0x32C00`
- Authenticode security directory begins at file offset `0x13B7020`

The embedded certificate chain contains an end-entity subject identifying:

`C=GB, ST=Northants, L=Silverstone, O=Amt-Cartech Ltd, OU=Unit 22, CN=Amt-Cartech Ltd`

This records what is embedded in the file. It is **not** a statement that current Windows trust/revocation validation has been performed.

### Astrum metadata decoding

The outer Astrum package applies a simple byte transform to the package overlay. For byte index `i` relative to `0x32C00`, the decoded byte is:

```text
key  = (0xF8 + 0x24 * (i mod 32)) mod 256
bias = 0x80 when floor(i / 32) is odd, otherwise 0
plain[i] = (cipher[i] - key - bias) mod 256
```

Applying that transform exposes the installer configuration without executing the package.

Recovered metadata includes:

- Product: `MPPS`
- Publisher: `Amt-Cartech Ltd`
- Internal installer version: `18.39`
- Default install directory: `C:\MPPS`
- Registry branch: `Software\Amt-Cartech Ltd\MPPS`
- Primary executable: `<InstallDir>\Mpps.exe`
- Additional executables:
  - `<InstallDir>\MultiBoot.exe`
  - `<InstallDir>\Tricore Boot.exe`
- AutoUpdater path:
  - `<CommonFiles>\Thraex Software\AutoUpdator\AutoUpdator.exe`
- Update metadata URL:
  - `http://update.amtcartech.com/Update/Mpps.xml`

The filename `18.12.3.8` and the decoded installer `DisplayVersion=18.39` are therefore two separate version labels in this package.

## License SFX

`MPPS V18.12.3.8 License.exe` is a RAR self-extracting archive.

Its embedded SFX script specifies:

```text
Path=C:\MPPS\
Overwrite=1
Title=MPPS V18.12.3.8 Licenses
```

Payload inventory:

- `MultiBoot.Key` — 312 bytes
- `TPBoot.Key` — 312 bytes
- `Tricore.Cfg` — 136 bytes
- `41363130.Key` — 312 bytes

The `.Key` payload is deliberately **not** bundled into MarelliCal 8GM. Step 4.5B only records filename/hash metadata when examining an installed MPPS directory.

## What this does and does not prove about USB transport

The Astrum installer stub imports Win32 APIs including `CreateFileA`, `ReadFile`, `WriteFile`, and `DeviceIoControl`. Those calls are part of the installer executable and **must not be attributed to the MPPS interface protocol**.

No standalone `.inf`, `.sys`, or `.cat` driver file is directly visible in the outer ZIP. The actual USB boundary must therefore be established from the installed `C:\MPPS` tree and/or the Windows device/driver state.

The high-value next evidence is:

1. installed `C:\MPPS` executable/DLL/config inventory;
2. Windows USB Hardware IDs and driver service/provider/version;
3. loaded modules while `Mpps.exe` is running;
4. only after the device API boundary is known, a read-only interface/ECU-identify capture.

## MarelliCal 8GM status

Step 4.5A remains fail-closed for physical USB writes. This package analysis does **not** enable real erase/program operations.

Use `MPPS_DISCOVERY_WINDOWS.bat` after installing MPPS. It performs read-only discovery and creates:

- `dist\diagnostics\MPPS_V18_DISCOVERY_REPORT.txt`
- `dist\diagnostics\MPPS_V18_DISCOVERY_REPORT.json`
- `dist\diagnostics\MPPS_V18_ANALYSIS_FILES.zip`

The analysis ZIP excludes `.Key` files.
