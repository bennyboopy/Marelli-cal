# MarelliCal 8GM build guide — v0.4.5

## Windows (primary release path)

Supported target: 64-bit Windows 10/11, MSVC Rust toolchain.

### Fast path

1. Extract the source tree to a normal writable folder (avoid `Program Files`).
2. Right-click **BOOTSTRAP_WINDOWS.bat** and run it from an Administrator terminal if prerequisites are missing.
3. Run **DOCTOR_WINDOWS.bat**. It should end with `BUILD ENVIRONMENT READY`.
4. Run **TEST_WINDOWS.bat** to compile/test the native MM8GMC detector and Flash Manager preflight/checksum layer.
5. Optionally drag a known BIN onto **PROBE_MM8GMC_WINDOWS.bat** to run the native detector probe.
6. For development, run **RUN_DEV_WINDOWS.bat**.
7. For a release installer, run **BUILD_WINDOWS.bat**.
8. Finished artifacts are copied to `dist/windows/` with SHA-256 hashes in `BUILD_ARTIFACTS.json`.

The bootstrap uses `winget` only when a prerequisite is absent. It installs Node.js LTS, Rustup/stable-msvc, and the Visual Studio 2022 C++ Build Tools workload. It then runs the lockfile-pinned `npm ci`.

### Manual prerequisites

If automatic installation is undesirable, install these yourself and then run the Doctor:

- Node.js 22 LTS + npm
- Rustup with the stable MSVC toolchain
- `x86_64-pc-windows-msvc` Rust target
- Visual Studio 2022 Build Tools with **Desktop development with C++ / VCTools** and a Windows SDK
- Microsoft Edge WebView2 Runtime (normally already present on current Windows)

Commands after prerequisites are installed:

```powershell
rustup default stable-msvc
rustup target add x86_64-pc-windows-msvc
npm ci
npm run app:dev
# or
npm run app:build
```

## Build-script roles

- `DOCTOR_WINDOWS.bat`: read-only environment diagnostics.
- `BOOTSTRAP_WINDOWS.bat`: install/initialize prerequisites and npm dependencies.
- `TEST_WINDOWS.bat`: compile/run the native MM8GMC Rust tests plus Flash Manager checksum/preflight tests.
- `PROBE_MM8GMC_WINDOWS.bat`: run `mm8gmc_probe` against a BIN supplied as argument/drag-and-drop.
- `RUN_DEV_WINDOWS.bat`: start Next.js + Tauri development mode.
- `BUILD_WINDOWS.bat`: clean frontend outputs, reproduce npm dependencies, run the MM8GMC Rust test gate, build Tauri/NSIS, and collect/hash artifacts.

The build script itself does **not** flash an ECU. The built v0.4.5 application contains the Step-4.5A Flash Manager simulator; physical MPPS V18 USB transport remains disabled.

## macOS / Linux

`scripts/bootstrap-unix.sh` installs the user Rust toolchain when absent and runs `npm ci`. Tauri still requires platform packages supplied by the OS/package manager. `scripts/build-unix.sh` runs the release build after those packages exist.

The Windows route is the v0.4 validated/recommended release path for this project. Platform-native packaging can be hardened later.

## Offline builds

A truly offline first build requires caches/vendor material for both ecosystems:

- npm package cache or pre-populated `node_modules`
- Cargo registry/git cache or vendored crates

This source package does not embed third-party npm/crate dependencies. Once a machine has completed a normal online bootstrap, later builds can often use local caches, but that is not guaranteed as a formal offline bundle yet.

## Bench CAN logging

See [the J2534 bench logging guide](BENCH_CAN_LOGGING.md) for capturing classic
CAN frames and opening the log in CANExplorer.
