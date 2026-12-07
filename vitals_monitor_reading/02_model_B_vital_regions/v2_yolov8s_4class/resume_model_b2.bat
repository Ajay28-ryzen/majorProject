@echo off
setlocal
cd /d "%~dp0"
echo ===== Model B v2: RESUME interrupted training =====
echo Close any other training window first (two trainings at once will crash or crawl).
if not exist "..\..\00_shared_environment\venv_yolo\Scripts\activate.bat" goto novenv
if not exist "model_b2\runs\vitals_v2\weights\last.pt" goto nolast
call "..\..\00_shared_environment\venv_yolo\Scripts\activate.bat"
python -c "import torch,sys; print('CUDA available:', torch.cuda.is_available()); sys.exit(0 if torch.cuda.is_available() else 1)"
if errorlevel 1 goto nocuda
python resume_model_b2.py "%~dp0model_b2"
if errorlevel 1 goto fail
echo.
echo ===== Finished OK. Weights: model_b2\runs\vitals_v2\weights\best.pt =====
echo Copy the five result blocks above and send them to Claude.
pause
exit /b 0
:novenv
echo ..\..\00_shared_environment\venv_yolo not found. Run run_model_a.bat once first.
pause
exit /b 1
:nolast
echo No checkpoint found at model_b2\runs\vitals_v2\weights\last.pt
pause
exit /b 1
:nocuda
echo PyTorch cannot see your GPU.
pause
exit /b 1
:fail
echo Resume failed. Copy the error text above and send it to Claude.
pause
exit /b 1
