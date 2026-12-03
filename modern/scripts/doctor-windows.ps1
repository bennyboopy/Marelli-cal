param([switch]$Quiet)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$issues = New-Object System.Collections.Generic.List[string]
function Found($name) { return [bool](Get-Command $name -ErrorAction SilentlyContinue) }
function Say($s) { if(-not $Quiet){ Write-Host $s } }
Say "MarelliCal 8GM build doctor"
Say "Root: $root"
if(Found "node") { $v=(node --version); Say "[OK] Node $v" } else { $issues.Add("Node.js 22 LTS is missing") }
if(Found "npm") { $v=(npm --version); Say "[OK] npm $v" } else { $issues.Add("npm is missing") }
if(Found "rustc") { $v=(rustc --version); Say "[OK] $v" } else { $issues.Add("Rust compiler is missing") }
if(Found "cargo") { $v=(cargo --version); Say "[OK] $v" } else { $issues.Add("Cargo is missing") }
if(Found "rustup") {
  $targets = rustup target list --installed 2>$null
  if($targets -contains "x86_64-pc-windows-msvc") { Say "[OK] Rust MSVC target" } else { $issues.Add("Rust target x86_64-pc-windows-msvc is missing") }
} else { $issues.Add("rustup is missing") }
$vswhere = Join-Path ${env:ProgramFiles(x86)} "Microsoft Visual Studio\Installer\vswhere.exe"
if(Test-Path $vswhere) {
  $vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
  if($vs){ Say "[OK] MSVC Build Tools: $vs" } else { $issues.Add("Visual Studio C++ Build Tools workload is missing") }
} else { $issues.Add("Visual Studio Build Tools / vswhere is missing") }
$wv = Get-ItemProperty "HKLM:\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F1E7E0C6-6F2C-4B1E-A0A4-5D1E7C6F7A12}" -ErrorAction SilentlyContinue
# Registry product IDs have varied; also accept installed EdgeWebView application folders.
$wvPaths = @("$env:ProgramFiles(x86)\Microsoft\EdgeWebView\Application", "$env:ProgramFiles\Microsoft\EdgeWebView\Application")
if($wv -or ($wvPaths | Where-Object { Test-Path $_ })) { Say "[OK] WebView2 runtime detected" } else { Say "[WARN] WebView2 runtime not detected; Windows 11 usually supplies it" }
if(Test-Path "node_modules") { Say "[OK] node_modules present" } else { Say "[INFO] node_modules absent; bootstrap will run npm ci" }
if($issues.Count -eq 0){ Say "BUILD ENVIRONMENT READY"; exit 0 }
Say ""
Say "Missing requirements:"
foreach($i in $issues){ Say " - $i" }
Say "Run BOOTSTRAP_WINDOWS.bat from an Administrator terminal to install supported prerequisites."
exit 2
