@echo off
setlocal
cd /d "%~dp0"
echo ===== Model B: vital-region detector, setup and training =====

where python >nul 2>&1
if errorlevel 1 goto nopython

if exist "model_b\data.yaml" goto haveData
if not exist "model_b_dataset.zip" goto nozip
echo Unzipping dataset...
powershell -NoProfile -Command "Expand-Archive -Path 'model_b_dataset.zip' -DestinationPath 'model_b' -Force"
if not exist "model_b\data.yaml" goto nozip
:haveData

if exist "..\..\00_shared_environment\venv_yolo\Scripts\activate.bat" goto haveVenv
echo Creating virtual environment...
python -m venv ..\..\00_shared_environment\venv_yolo
if errorlevel 1 goto fail
echo Installing GPU PyTorch, this downloads about 2.5 GB the first time...
call "..\..\00_shared_environment\venv_yolo\Scripts\activate.bat"
python -m pip install --upgrade pip
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
if errorlevel 1 goto fail
pip install ultralytics pyyaml
if errorlevel 1 goto fail
goto runIt
:haveVenv
call "..\..\00_shared_environment\venv_yolo\Scripts\activate.bat"
:runIt

python -c "import torch,sys; print('CUDA available:', torch.cuda.is_available()); sys.exit(0 if torch.cuda.is_available() else 1)"
if errorlevel 1 goto nocuda

echo Starting training. Live progress below, this takes roughly 10 to 25 minutes.
python train_model_b.py "%~dp0model_b"
if errorlevel 1 goto trainfail
echo.
echo ===== Finished OK. Weights: model_b\runs\vitals_v1\weights\best.pt =====
echo Copy the last lines above (the four result blocks) and send them to Claude.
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
echo Could not find model_b_dataset.zip (or an unzipped model_b folder) next to this file.
pause
exit /b 1
:nocuda
echo PyTorch cannot see your GPU. Update your NVIDIA driver, or use Python 3.10 to 3.12.
pause
exit /b 1
:fail
echo A setup step failed. Scroll up to see the error and send it to Claude.
pause
exit /b 1
