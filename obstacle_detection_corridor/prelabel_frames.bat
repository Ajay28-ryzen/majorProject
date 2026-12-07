@echo off
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
if "%~1"=="" goto usage
call "..\vitals_monitor_reading\00_shared_environment\venv_yolo\Scripts\activate.bat"
python prelabel_frames.py "%~1" %2 %3 %4 %5
pause
exit /b 0
:usage
echo Drag a folder of corridor photos or videos onto this file.
echo (or run:  prelabel_frames.bat "D:\path\to\folder"  )
pause
