$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
& powershell -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\doctor-windows.ps1" -Quiet
if($LASTEXITCODE -ne 0){ throw "Build environment is incomplete. Run BOOTSTRAP_WINDOWS.bat first." }
if(-not (Test-Path "node_modules")){ npm ci; if($LASTEXITCODE -ne 0){ throw "npm ci failed" } }
Write-Host "Starting MarelliCal 8GM development build..."
npm run app:dev
exit $LASTEXITCODE
