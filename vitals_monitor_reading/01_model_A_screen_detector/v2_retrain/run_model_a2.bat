@echo off
setlocal
cd /d "%~dp0"
echo ===== Model A v2: retrain with more hospitals and small-screen examples =====
echo This builds the new dataset, trains (about 30 to 60 minutes on an RTX 3050), then compares v1 and v2.

where python >nul 2>&1
if errorlevel 1 goto nopython
if not exist "..\model_a\data.yaml" goto nov1
if not exist "..\external_test_set\Cloudphysician.v1i.yolov8.zip" goto nocloud

if exist "..\..\00_shared_environment\venv_yolo\Scripts\activate.bat" goto haveVenv
echo Creating virtual environment...
python -m venv ..\..\00_shared_environment\venv_yolo
if errorlevel 1 goto fail
call "..\..\00_shared_environment\venv_yolo\Scripts\activate.bat"
python -m pip install --upgrade pip
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
if errorlevel 1 goto fail
pip install ultralytics pyyaml
if errorlevel 1 goto fail
goto venvDone
:haveVenv
call "..\..\00_shared_environment\venv_yolo\Scripts\activate.bat"
:venvDone

python -c "import torch,sys; print('CUDA available:', torch.cuda.is_available()); sys.exit(0 if torch.cuda.is_available() else 1)"
if errorlevel 1 goto nocuda

if exist "model_a2\data.yaml" goto haveData
echo Building the dataset...
python build_model_a2.py "%~dp0..\model_a" "%~dp0..\external_test_set\Cloudphysician.v1i.yolov8.zip" "%~dp0model_a2"
if errorlevel 1 goto fail
:haveData

echo Starting training. You will see live progress below.
python train_model_a2.py "%~dp0model_a2"
if errorlevel 1 goto trainfail

echo.
echo ===== Comparing v1 and v2 on data neither has seen =====
python evaluate_model_a2.py "%~dp0..\model_a\runs\screen_v1\weights\best.pt" "%~dp0model_a2\runs\screen_v2\weights\best.pt" "%~dp0model_a2"
echo.
echo ===== Done. Copy everything from the comparison table above and send it to Claude. =====
pause
exit /b 0

:trainfail
echo Training failed. Copy the error text above and send it to Claude.
pause
exit /b 1
:nopython
echo Python was not found. Install Python 3.10 to 3.12 and tick Add Python to PATH.
pause
exit /b 1
:nov1
echo Could not find ..\model_a\data.yaml (the v1 dataset). Do not move or rename folders.
pause
exit /b 1
:nocloud
echo Could not find ..\external_test_set\Cloudphysician.v1i.yolov8.zip
pause
exit /b 1
:nocuda
echo PyTorch cannot see your GPU. Update the NVIDIA driver.
pause
exit /b 1
:fail
echo A setup step failed. Scroll up, copy the error, and send it to Claude.
pause
exit /b 1
