param(
  [string]$InstallDir = 'C:\MPPS',
  [switch]$CollectAnalysisFiles
)

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
$outDir = Join-Path $root 'dist\diagnostics'
New-Item -ItemType Directory -Force $outDir | Out-Null
$txtPath = Join-Path $outDir 'MPPS_V18_DISCOVERY_REPORT.txt'
$jsonPath = Join-Path $outDir 'MPPS_V18_DISCOVERY_REPORT.json'
$bundlePath = Join-Path $outDir 'MPPS_V18_ANALYSIS_FILES.zip'

$knownPackage = [ordered]@{
  UploadedPackage = 'MPPS 18.12.3.8 OKY DOKY.zip'
  MainInstallerSha256 = '1e03e3a2aa4572c0143913fdef1fe03b7100033385c959d4af43412c142860f5'
  LicenseSfxSha256 = '0cc25dbbbc28fb7bbde33c04a2293c062138a9081a291d4b679dc7bfa8254b1d'
  CarListPdfSha256 = '10c3a2b58a23c113207f24ff852c71c95ad17a3acf1e3cf2224646a4ef309a60'
  InstallerEngine = 'Astrum InstallWizard 2.x'
  DecodedProduct = 'MPPS'
  DecodedInternalVersion = '18.39'
  DecodedPublisher = 'Amt-Cartech Ltd'
  DecodedDefaultInstallDir = 'C:\MPPS'
  DecodedPrograms = @('Mpps.exe','MultiBoot.exe','Tricore Boot.exe')
  LicensePayload = @('MultiBoot.Key','TPBoot.Key','Tricore.Cfg','41363130.Key')
}

function Get-HashSafe([string]$Path) {
  try { return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path -ErrorAction Stop).Hash.ToLowerInvariant() } catch { return $null }
}
function Get-VersionInfoSafe([string]$Path) {
  try {
    $v = [System.Diagnostics.FileVersionInfo]::GetVersionInfo($Path)
    return [ordered]@{
      FileVersion = $v.FileVersion
      ProductVersion = $v.ProductVersion
      CompanyName = $v.CompanyName
      ProductName = $v.ProductName
      OriginalFilename = $v.OriginalFilename
      FileDescription = $v.FileDescription
    }
  } catch { return $null }
}

$report = [ordered]@{
  Tool = 'MarelliCal 8GM MPPS V18 discovery collector'
  Generated = (Get-Date).ToString('o')
  Computer = $env:COMPUTERNAME
  Windows = [System.Environment]::OSVersion.VersionString
  KnownPackage = $knownPackage
  InstallDir = $InstallDir
  InstallDirExists = (Test-Path -LiteralPath $InstallDir)
  InstalledFiles = @()
  CandidateTransportFiles = @()
  RunningProcesses = @()
  PnpDevices = @()
  SignedDrivers = @()
  SerialPorts = @()
  Notes = @(
    'Read-only discovery: no MPPS interface commands or ECU traffic are sent.',
    'Key files are inventoried and hashed but are not copied into the analysis ZIP.',
    'The optional analysis ZIP contains only executable/library/driver/config candidates.'
  )
}

if ($report.InstallDirExists) {
  $files = Get-ChildItem -LiteralPath $InstallDir -Recurse -File -ErrorAction SilentlyContinue
  foreach ($f in $files) {
    $ext = $f.Extension.ToLowerInvariant()
    $item = [ordered]@{
      RelativePath = $f.FullName.Substring($InstallDir.TrimEnd('\\').Length).TrimStart('\\')
      FullPath = $f.FullName
      Extension = $ext
      Bytes = $f.Length
      Sha256 = Get-HashSafe $f.FullName
      Version = if ($ext -in @('.exe','.dll','.sys','.ocx')) { Get-VersionInfoSafe $f.FullName } else { $null }
      IsLicenseKey = ($ext -eq '.key')
    }
    $report.InstalledFiles += [pscustomobject]$item

    $n = $f.Name.ToLowerInvariant()
    if ($ext -in @('.exe','.dll','.sys','.inf','.cat','.cfg','.ocx') -or $n -match 'ftdi|ftd2|usb|hid|serial|can|mpps|driver|obd') {
      $report.CandidateTransportFiles += [pscustomobject]$item
    }
  }
}

# PnP discovery: broad enough to catch unknown clones without opening the device.
try {
  $devices = Get-PnpDevice -PresentOnly -ErrorAction Stop | Where-Object {
    $_.FriendlyName -match 'MPPS|FTDI|USB Serial|Serial Converter|OBD|K-Line|CAN|USB' -or
    $_.InstanceId -match '^USB\\VID_'
  }
  foreach ($dev in $devices) {
    $entry = [ordered]@{
      FriendlyName = $dev.FriendlyName
      Class = $dev.Class
      Status = $dev.Status
      InstanceId = $dev.InstanceId
      HardwareIds = @()
      CompatibleIds = @()
      DriverVersion = $null
      DriverProvider = $null
      DriverDate = $null
      Service = $null
      Manufacturer = $null
    }
    foreach ($spec in @(
      @('DEVPKEY_Device_HardwareIds','HardwareIds'),
      @('DEVPKEY_Device_CompatibleIds','CompatibleIds'),
      @('DEVPKEY_Device_DriverVersion','DriverVersion'),
      @('DEVPKEY_Device_DriverProvider','DriverProvider'),
      @('DEVPKEY_Device_DriverDate','DriverDate'),
      @('DEVPKEY_Device_Service','Service'),
      @('DEVPKEY_Device_Manufacturer','Manufacturer')
    )) {
      try {
        $prop = Get-PnpDeviceProperty -InstanceId $dev.InstanceId -KeyName $spec[0] -ErrorAction Stop
        $entry[$spec[1]] = $prop.Data
      } catch {}
    }
    $report.PnpDevices += [pscustomobject]$entry
  }
} catch {}

try {
  Get-CimInstance Win32_PnPSignedDriver -ErrorAction Stop | Where-Object {
    $_.DeviceName -match 'MPPS|FTDI|USB Serial|Serial Converter|OBD|K-Line|CAN' -or $_.DeviceID -match 'VID_'
  } | ForEach-Object {
    $report.SignedDrivers += [pscustomobject][ordered]@{
      DeviceName = $_.DeviceName
      DeviceID = $_.DeviceID
      Manufacturer = $_.Manufacturer
      DriverProviderName = $_.DriverProviderName
      DriverVersion = $_.DriverVersion
      DriverDate = $_.DriverDate
      InfName = $_.InfName
    }
  }
} catch {}

try {
  Get-CimInstance Win32_SerialPort -ErrorAction Stop | ForEach-Object {
    $report.SerialPorts += [pscustomobject][ordered]@{
      DeviceID = $_.DeviceID
      Name = $_.Name
      PNPDeviceID = $_.PNPDeviceID
    }
  }
} catch {}

# If MPPS tools are already running, module enumeration often exposes the exact
# USB DLL boundary (FTD2XX, WinUSB wrapper, HID helper, etc.) without hooking or injection.
foreach ($procName in @('Mpps','MultiBoot','Tricore Boot')) {
  try {
    $procs = Get-Process -Name $procName -ErrorAction SilentlyContinue
    foreach ($p in $procs) {
      $mods = @()
      try {
        foreach ($m in $p.Modules) {
          $mods += [pscustomobject][ordered]@{
            ModuleName = $m.ModuleName
            FileName = $m.FileName
            FileVersion = $m.FileVersionInfo.FileVersion
            CompanyName = $m.FileVersionInfo.CompanyName
          }
        }
      } catch {}
      $report.RunningProcesses += [pscustomobject][ordered]@{
        ProcessName = $p.ProcessName
        Id = $p.Id
        Path = $p.Path
        Modules = $mods
      }
    }
  } catch {}
}

$report | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $jsonPath -Encoding UTF8

$lines = New-Object System.Collections.Generic.List[string]
$lines.Add('MarelliCal 8GM - MPPS V18 discovery report')
$lines.Add("Generated: $($report.Generated)")
$lines.Add("InstallDir: $InstallDir | Exists=$($report.InstallDirExists)")
$lines.Add('')
$lines.Add('KNOWN UPLOADED PACKAGE')
$lines.Add("Main installer SHA256: $($knownPackage.MainInstallerSha256)")
$lines.Add("License SFX SHA256:     $($knownPackage.LicenseSfxSha256)")
$lines.Add("Decoded internal version: $($knownPackage.DecodedInternalVersion)")
$lines.Add("Decoded default directory: $($knownPackage.DecodedDefaultInstallDir)")
$lines.Add('')
$lines.Add("Installed files: $($report.InstalledFiles.Count)")
foreach($f in $report.InstalledFiles){
  $lines.Add("  $($f.RelativePath) | $($f.Bytes) bytes | SHA256=$($f.Sha256)")
  if($f.Version){
    $lines.Add("    FileVersion=$($f.Version.FileVersion) ProductVersion=$($f.Version.ProductVersion) Company=$($f.Version.CompanyName)")
  }
}
$lines.Add('')
$lines.Add('Candidate transport / driver files:')
foreach($f in $report.CandidateTransportFiles){ $lines.Add("  $($f.FullPath) | SHA256=$($f.Sha256)") }
$lines.Add('')
$lines.Add('PnP devices:')
foreach($d in $report.PnpDevices){
  $lines.Add("  $($d.FriendlyName) | $($d.InstanceId) | Service=$($d.Service) | Provider=$($d.DriverProvider) | Version=$($d.DriverVersion)")
  if($d.HardwareIds){ $lines.Add("    HardwareIds=$($d.HardwareIds -join '; ')") }
}
$lines.Add('')
$lines.Add('Running MPPS process modules:')
foreach($p in $report.RunningProcesses){
  $lines.Add("  $($p.ProcessName) PID=$($p.Id) Path=$($p.Path)")
  foreach($m in $p.Modules){ $lines.Add("    $($m.ModuleName) | $($m.FileName) | $($m.CompanyName) | $($m.FileVersion)") }
}
$lines.Add('')
$lines.Add('This collector is read-only and sends no MPPS/ECU traffic.')
$lines | Set-Content -LiteralPath $txtPath -Encoding UTF8

if ($CollectAnalysisFiles -and $report.InstallDirExists) {
  $staging = Join-Path $outDir '_mpps_analysis_staging'
  Remove-Item -LiteralPath $staging -Recurse -Force -ErrorAction SilentlyContinue
  New-Item -ItemType Directory -Force $staging | Out-Null
  foreach($f in $report.CandidateTransportFiles){
    if($f.IsLicenseKey){ continue }
    if(-not (Test-Path -LiteralPath $f.FullPath)){ continue }
    $rel = $f.RelativePath
    $dst = Join-Path $staging $rel
    New-Item -ItemType Directory -Force (Split-Path -Parent $dst) | Out-Null
    Copy-Item -LiteralPath $f.FullPath -Destination $dst -Force
  }
  Copy-Item -LiteralPath $txtPath -Destination (Join-Path $staging 'MPPS_V18_DISCOVERY_REPORT.txt') -Force
  Copy-Item -LiteralPath $jsonPath -Destination (Join-Path $staging 'MPPS_V18_DISCOVERY_REPORT.json') -Force
  Remove-Item -LiteralPath $bundlePath -Force -ErrorAction SilentlyContinue
  Compress-Archive -Path (Join-Path $staging '*') -DestinationPath $bundlePath -Force
  Remove-Item -LiteralPath $staging -Recurse -Force
}

Write-Host "MPPS discovery report: $txtPath"
Write-Host "JSON report:          $jsonPath"
if(Test-Path -LiteralPath $bundlePath){ Write-Host "Analysis ZIP:          $bundlePath" }
Write-Host ''
Write-Host 'For the strongest USB/API evidence, run this collector once with Mpps.exe open and the interface connected.'
