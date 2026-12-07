@echo off
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo ===== Corridor obstacle detector: build dataset, train, evaluate =====
echo (add  --model s  after the file name to train the bigger YOLOv8s instead of YOLOv8n)
echo.

set VENV=..\vitals_monitor_reading\00_shared_environment\venv_yolo\Scripts\activate.bat
if not exist "%VENV%" goto novenv
call "%VENV%"

python -c "import torch,sys; print('CUDA available:', torch.cuda.is_available()); sys.exit(0 if torch.cuda.is_available() else 1)"
if errorlevel 1 goto nocuda

if exist "obstacle_dataset\data.yaml" goto havedata
dir /b raw_datasets\*.zip >nul 2>&1
if errorlevel 1 goto nozips
echo Building the dataset...
python build_obstacle_dataset.py
if errorlevel 1 goto fail
echo.
echo Dataset built. Read dataset_report.txt (class mapping and counts).
echo Training starts in 10 seconds. Close this window now if the mapping looks wrong.
timeout /t 10
:havedata

echo Starting training. Live progress below. YOLOv8n takes roughly 1.5 to 3 hours on the RTX 3050.
python train_obstacle.py %*
if errorlevel 1 goto fail

echo.
echo Evaluating the new weights...
python evaluate_obstacle.py
if errorlevel 1 goto fail
echo.
echo ===== Finished. Results file: results\obstacle_results_*.md =====
echo Send Claude the last page of text above, or the results file.
pause
exit /b 0

:novenv
echo The shared environment was not found at %VENV%
echo Run vitals_monitor_reading\01_model_A_screen_detector\run_model_a.bat once; it builds it.
pause
exit /b 1
:nocuda
echo PyTorch cannot see the GPU. Training would take days on the CPU, so it stops here.
pause
exit /b 1
:nozips
echo No datasets in raw_datasets\ . Read README.txt step 1, download the zips (YOLOv8 format) into that folder, run this again.
pause
exit /b 1
:fail
echo Something failed. Copy the last lines above and send them to Claude.
pause
exit /b 1
