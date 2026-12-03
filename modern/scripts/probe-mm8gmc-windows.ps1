param([Parameter(Mandatory=$true,Position=0)][string]$Bin)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
if(-not (Test-Path $Bin)){ throw "BIN not found: $Bin" }
$resolved=(Resolve-Path $Bin).Path
& powershell -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\doctor-windows.ps1" -Quiet
if($LASTEXITCODE -ne 0){ throw "Build environment is incomplete. Run BOOTSTRAP_WINDOWS.bat first." }
Write-Host "Running native MM8GMC probe on $resolved"
cargo run --manifest-path src-tauri/Cargo.toml --example mm8gmc_probe -- "$resolved"
exit $LASTEXITCODE
