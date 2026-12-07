@echo off
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
call "..\vitals_monitor_reading\00_shared_environment\venv_yolo\Scripts\activate.bat"
echo Evaluating the newest trained weights (public test split, plus your own corridor photos if present)...
python evaluate_obstacle.py %*
pause
