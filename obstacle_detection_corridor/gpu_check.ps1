# Measures what your GPU / CPU / disk are doing for about 40 seconds. Safe to run WHILE training runs.
# Writes gpu_check_log.txt next to this file.
$out = Join-Path $PSScriptRoot 'gpu_check_log.txt'
"GPU CHECK  $(Get-Date)" | Out-File $out -Encoding ascii

"`n== CPU ==" | Out-File $out -Append -Encoding ascii
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed | Format-List | Out-String | Out-File $out -Append -Encoding ascii
"`n== RAM (GB) ==" | Out-File $out -Append -Encoding ascii
[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,1) | Out-File $out -Append -Encoding ascii
"`n== Disks ==" | Out-File $out -Append -Encoding ascii
Get-PhysicalDisk | Select-Object FriendlyName,MediaType,BusType,@{n='SizeGB';e={[math]::Round($_.Size/1GB)}} | Format-Table -AutoSize | Out-String | Out-File $out -Append -Encoding ascii
"`n== Graphics adapters ==" | Out-File $out -Append -Encoding ascii
Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion | Format-List | Out-String | Out-File $out -Append -Encoding ascii
"`n== Power plan / battery ==" | Out-File $out -Append -Encoding ascii
powercfg /getactivescheme | Out-File $out -Append -Encoding ascii
$bat = Get-CimInstance Win32_Battery
if ($bat) { "BatteryStatus (2 = plugged in, 1 = on battery): " + $bat.BatteryStatus | Out-File $out -Append -Encoding ascii } else { "No battery reported" | Out-File $out -Append -Encoding ascii }

$smi = (Get-Command nvidia-smi -ErrorAction SilentlyContinue).Source
if (-not $smi) {
  foreach ($p in @('C:\Windows\System32\nvidia-smi.exe','C:\Program Files\NVIDIA Corporation\NVSMI\nvidia-smi.exe')) { if (Test-Path $p) { $smi = $p; break } }
}
if (-not $smi) { "`nnvidia-smi not found - is the NVIDIA driver installed?" | Out-File $out -Append -Encoding ascii; exit }

"`n== nvidia-smi ==" | Out-File $out -Append -Encoding ascii
& $smi | Out-File $out -Append -Encoding ascii
"`n== GPU limits ==" | Out-File $out -Append -Encoding ascii
& $smi --query-gpu=name,driver_version,memory.total,power.limit,power.max_limit,clocks.max.sm,clocks.max.mem --format=csv | Out-File $out -Append -Encoding ascii

"`n== 40 samples, one per second ==" | Out-File $out -Append -Encoding ascii
"gpu_util%, mem_util%, mem_used_MiB, power_W, sm_clock_MHz, temp_C, pstate, throttle_reasons_hex, cpu_total%" | Out-File $out -Append -Encoding ascii
for ($i = 0; $i -lt 40; $i++) {
  $g = & $smi --query-gpu=utilization.gpu,utilization.memory,memory.used,power.draw,clocks.sm,temperature.gpu,pstate,clocks_throttle_reasons.active --format=csv,noheader,nounits
  $c = [math]::Round((Get-Counter '\Processor(_Total)\% Processor Time' -ErrorAction SilentlyContinue).CounterSamples[0].CookedValue)
  "$g, $c" | Out-File $out -Append -Encoding ascii
  Start-Sleep -Milliseconds 700
}
"`nDone." | Out-File $out -Append -Encoding ascii
