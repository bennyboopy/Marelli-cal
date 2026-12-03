$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$outDir = Join-Path $root "dist\diagnostics"
New-Item -ItemType Directory -Force $outDir | Out-Null
$outFile = Join-Path $outDir "MPPS_V18_DEVICE_REPORT.txt"

$lines = New-Object System.Collections.Generic.List[string]
$lines.Add("MarelliCal 8GM - MPPS V18 device diagnostics")
$lines.Add("Generated: $((Get-Date).ToString('o'))")
$lines.Add("Computer: $env:COMPUTERNAME")
$lines.Add("Windows: $([System.Environment]::OSVersion.VersionString)")
$lines.Add("")

try {
  $devices = Get-PnpDevice -PresentOnly -ErrorAction Stop | Where-Object {
    $_.FriendlyName -match 'MPPS|FTDI|USB Serial|Serial Converter|OBD|K-Line|CAN' -or
    $_.InstanceId -match 'VID_0403|VID_067B|VID_1A86|VID_10C4'
  }
  if(-not $devices){
    $lines.Add("No likely MPPS/FTDI/USB-serial device matched the conservative filter.")
  }
  foreach($dev in $devices){
    $lines.Add("============================================================")
    $lines.Add("FriendlyName: $($dev.FriendlyName)")
    $lines.Add("Class: $($dev.Class)")
    $lines.Add("Status: $($dev.Status)")
    $lines.Add("InstanceId: $($dev.InstanceId)")
    foreach($key in @(
      'DEVPKEY_Device_HardwareIds',
      'DEVPKEY_Device_CompatibleIds',
      'DEVPKEY_Device_DriverVersion',
      'DEVPKEY_Device_DriverProvider',
      'DEVPKEY_Device_DriverDate',
      'DEVPKEY_Device_Service',
      'DEVPKEY_Device_Manufacturer'
    )){
      try {
        $prop = Get-PnpDeviceProperty -InstanceId $dev.InstanceId -KeyName $key -ErrorAction Stop
        $value = if($prop.Data -is [array]) { $prop.Data -join '; ' } else { [string]$prop.Data }
        $lines.Add("${key}: $value")
      } catch {}
    }
  }
} catch {
  $lines.Add("Get-PnpDevice unavailable or failed: $($_.Exception.Message)")
}

$lines.Add("")
$lines.Add("Serial ports:")
try {
  Get-CimInstance Win32_SerialPort | ForEach-Object {
    $lines.Add("  $($_.DeviceID) | $($_.Name) | PNP=$($_.PNPDeviceID)")
  }
} catch {
  $lines.Add("  Serial-port query failed: $($_.Exception.Message)")
}

$lines.Add("")
$lines.Add("This report is read-only. It does not open the interface or send ECU traffic.")
$lines | Set-Content -Path $outFile -Encoding UTF8
Write-Host "MPPS diagnostics written to: $outFile"
Get-Content $outFile
