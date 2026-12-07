@echo off
setlocal
cd /d "%~dp0"
echo ===== Model A: screen detector, setup and training =====

where python >nul 2>&1
if errorlevel 1 goto nopython

if exist "model_a\data.yaml" goto haveData
if not exist "model_a_dataset.zip" goto nozip
echo Unzipping dataset...
powershell -NoProfile -Command "Expand-Archive -Path 'model_a_dataset.zip' -DestinationPath '.' -Force"
if not exist "model_a\data.yaml" goto nozip
:haveData

if exist "..\00_shared_environment\venv_yolo\Scripts\activate.bat" goto haveVenv
echo Creating virtual environment...
python -m venv ..\00_shared_environment\venv_yolo
if errorlevel 1 goto fail
:haveVenv
call "..\00_shared_environment\venv_yolo\Scripts\activate.bat"

echo Installing GPU PyTorch, this downloads about 2.5 GB the first time...
python -m pip install --upgrade pip
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
if errorlevel 1 goto fail
pip install ultralytics pyyaml
if errorlevel 1 goto fail

python -c "import torch,sys; print('CUDA available:', torch.cuda.is_available()); sys.exit(0 if torch.cuda.is_available() else 1)"
if errorlevel 1 goto nocuda

echo Starting training. You will see live progress below, this takes a while.
python train_model_a.py "%~dp0model_a"
if errorlevel 1 goto trainfail
echo.
echo ===== Finished OK. Weights are under model_a\runs\ =====
echo Copy the last lines above, the validation and UNSEEN-MONITOR test results, and send them to Claude.
pause
exit /b 0

:trainfail
echo.
echo Training failed. Copy the error text above and send it to Claude.
pause
exit /b 1

:nopython
echo Python was not found. Install Python 3.10 to 3.12 from python.org and tick Add Python to PATH, then run this again.
pause
exit /b 1
:nozip
echo Could not find model_a_dataset.zip or model_a folder next to this file.
pause
exit /b 1
:nocuda
echo PyTorch cannot see your GPU. Update your NVIDIA driver, or you may be on a Python version without CUDA wheels. Use Python 3.10 to 3.12.
pause
exit /b 1
:fail
echo A setup step failed. Scroll up to see the error and send it to Claude.
pause
exit /b 1
