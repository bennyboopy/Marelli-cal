param([switch]$NoInstallPrereqs,[switch]$SkipNpm)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
function Has($n){ [bool](Get-Command $n -ErrorAction SilentlyContinue) }
function WingetInstall($id,$override=$null){
  if(-not (Has "winget")){ throw "winget is required for automatic prerequisite installation. Install App Installer or use BUILDING.md for manual setup." }
  $args=@("install","--id",$id,"--exact","--accept-package-agreements","--accept-source-agreements","--silent")
  if($override){ $args += @("--override",$override) }
  & winget @args
  if($LASTEXITCODE -ne 0){ throw "winget failed installing $id (exit $LASTEXITCODE)" }
}
Write-Host "MarelliCal 8GM Windows bootstrap"
if(-not $NoInstallPrereqs){
  if(-not (Has "node")){ Write-Host "Installing Node.js LTS..."; WingetInstall "OpenJS.NodeJS.LTS" }
  if(-not (Has "rustup")){ Write-Host "Installing Rustup..."; WingetInstall "Rustlang.Rustup" }
  $vswhere=Join-Path ${env:ProgramFiles(x86)} "Microsoft Visual Studio\Installer\vswhere.exe"
  $haveVC=$false
  if(Test-Path $vswhere){ $haveVC=[bool](& $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath) }
  if(-not $haveVC){
    Write-Host "Installing Visual Studio 2022 Build Tools C++ workload..."
    WingetInstall "Microsoft.VisualStudio.2022.BuildTools" "--wait --quiet --norestart --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
  }
}
# Refresh common machine PATH additions in the current process.
$machine=[Environment]::GetEnvironmentVariable("Path","Machine"); $user=[Environment]::GetEnvironmentVariable("Path","User"); $env:Path="$machine;$user"
if(-not (Has "node")){ throw "Node.js is still unavailable. Reopen the terminal and rerun bootstrap." }
if(-not (Has "rustup")){ throw "rustup is still unavailable. Reopen the terminal and rerun bootstrap." }
rustup default stable-msvc
if($LASTEXITCODE -ne 0){ throw "rustup default stable-msvc failed" }
rustup target add x86_64-pc-windows-msvc
if($LASTEXITCODE -ne 0){ throw "adding x86_64-pc-windows-msvc failed" }
node "$PSScriptRoot\verify-npm-lock.js"
if($LASTEXITCODE -ne 0){ throw "package.json / package-lock.json dependency mismatch" }
if(-not $SkipNpm){
  Write-Host "Installing pinned npm dependencies with npm ci..."
  npm ci
  if($LASTEXITCODE -ne 0){ throw "npm ci failed" }
}
Write-Host ""
Write-Host "Bootstrap complete. Running doctor..."
& powershell -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\doctor-windows.ps1"
if($LASTEXITCODE -ne 0){ Write-Warning "Doctor still reports a missing prerequisite. A terminal or Windows restart may be required after Build Tools installation." }
Write-Host "Next: RUN_DEV_WINDOWS.bat or BUILD_WINDOWS.bat"
