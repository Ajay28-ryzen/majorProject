@echo off
cd /d "%~dp0"
echo Measuring GPU, CPU and disk for about 40 seconds. Leave training running.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gpu_check.ps1"
echo Finished. Results are in gpu_check_log.txt - tell Claude it is done.
pause
