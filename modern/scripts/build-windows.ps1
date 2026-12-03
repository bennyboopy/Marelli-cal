param([switch]$SkipClean,[switch]$SkipNpmCi,[switch]$SkipTests)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
& powershell -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\doctor-windows.ps1" -Quiet
if($LASTEXITCODE -ne 0){ throw "Build environment is incomplete. Run BOOTSTRAP_WINDOWS.bat first." }
if(-not $SkipClean){
  Remove-Item -Recurse -Force ".next","out" -ErrorAction SilentlyContinue
}
node "$PSScriptRoot\verify-npm-lock.js"
if($LASTEXITCODE -ne 0){ throw "package.json / package-lock.json dependency mismatch" }
if(-not $SkipNpmCi){ npm ci; if($LASTEXITCODE -ne 0){ throw "npm ci failed" } }
if(-not $SkipTests){
  cargo test --manifest-path src-tauri/Cargo.toml mm8gmc
  if($LASTEXITCODE -ne 0){ throw "MM8GMC Rust test gate failed" }
  cargo test --manifest-path src-tauri/Cargo.toml flash::
  if($LASTEXITCODE -ne 0){ throw "Flash Manager Rust test gate failed" }
}
$appVersion=(Get-Content (Join-Path $root "package.json") -Raw | ConvertFrom-Json).version
Write-Host "Building MarelliCal 8GM $appVersion release..."
npm run app:build
if($LASTEXITCODE -ne 0){ throw "Tauri release build failed" }
$outDir=Join-Path $root "dist\windows"
New-Item -ItemType Directory -Force $outDir | Out-Null
$bundle=Join-Path $root "src-tauri\target\release\bundle\nsis"
$artifacts=@()
if(Test-Path $bundle){
  $artifacts=Get-ChildItem $bundle -File | Where-Object { $_.Extension -in @(".exe",".zip") }
  foreach($a in $artifacts){ Copy-Item $a.FullName $outDir -Force }
}
$exe=Join-Path $root "src-tauri\target\release\zedsuite.exe"
if(Test-Path $exe){ Copy-Item $exe (Join-Path $outDir "MarelliCal8GM.exe") -Force }
$rows=@()
Get-ChildItem $outDir -File | ForEach-Object {
  $h=Get-FileHash $_.FullName -Algorithm SHA256
  $rows += [pscustomobject]@{file=$_.Name; bytes=$_.Length; sha256=$h.Hash.ToLowerInvariant()}
}
$manifest=[pscustomobject]@{product="MarelliCal 8GM";version=$appVersion;built=(Get-Date).ToString("o");artifacts=$rows}
$manifest | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $outDir "BUILD_ARTIFACTS.json") -Encoding UTF8
Write-Host "Build complete: $outDir"
$rows | Format-Table -AutoSize
