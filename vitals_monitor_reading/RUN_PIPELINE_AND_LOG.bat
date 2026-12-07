@echo off
rem Runs the whole pipeline (Models A, B, C) on the demo photos and saves everything it prints to run_log.txt
cd /d "%~dp0"
set "ROOT=%~dp0"
set "PY=%ROOT%00_shared_environment\venv_yolo\Scripts\python.exe"
echo Running the whole pipeline on the demo photos. Please wait, this takes up to a minute...
echo ==== %date% %time% > "%ROOT%run_log.txt"
echo PY=%PY% >> "%ROOT%run_log.txt"
if not exist "%PY%" echo PYTHON NOT FOUND at %PY% >> "%ROOT%run_log.txt"
"%PY%" -c "import sys; print(sys.version); print(sys.executable)" >> "%ROOT%run_log.txt" 2>&1
"%PY%" -c "import torch, ultralytics, cv2; print('torch', torch.__version__, 'cuda', torch.cuda.is_available()); print('ultralytics', ultralytics.__version__, 'opencv', cv2.__version__)" >> "%ROOT%run_log.txt" 2>&1
"%PY%" -c "import easyocr; print('easyocr', easyocr.__version__)" >> "%ROOT%run_log.txt" 2>&1
cd /d "%ROOT%04_pipeline_A_plus_B"
"%PY%" pipeline_ab.py images --noshow >> "%ROOT%run_log.txt" 2>&1
echo ==== exit code %errorlevel% >> "%ROOT%run_log.txt"
type "%ROOT%run_log.txt"
echo.
echo Done. The log is saved as run_log.txt in the vitals_monitor_reading folder.
pause
