$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
& powershell -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\doctor-windows.ps1" -Quiet
if($LASTEXITCODE -ne 0){ throw "Build environment is incomplete. Run BOOTSTRAP_WINDOWS.bat first." }
node scripts/verify-step4.mjs
node scripts/verify-step4-5.mjs
if($LASTEXITCODE -ne 0){ throw "Step-4 source/config verification failed" }
Write-Host "Running native MM8GMC Rust tests..."
cargo test --manifest-path src-tauri/Cargo.toml mm8gmc
if($LASTEXITCODE -ne 0){ throw "MM8GMC Rust tests failed" }
Write-Host "Running Flash Manager Rust tests..."
cargo test --manifest-path src-tauri/Cargo.toml flash::
if($LASTEXITCODE -ne 0){ throw "Flash Manager Rust tests failed" }
Write-Host "MM8GMC + Flash Manager test gates passed."
