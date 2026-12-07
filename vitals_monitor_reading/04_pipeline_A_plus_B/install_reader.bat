@echo off
setlocal
cd /d "%~dp0"
echo ===== Installing the number reader (EasyOCR) into the shared Python environment =====
if not exist "..\00_shared_environment\venv_yolo\Scripts\activate.bat" (
  echo The Python environment was not found. Run 01_model_A_screen_detector\run_model_a.bat once first.
  pause
  exit /b 1
)
call "..\00_shared_environment\venv_yolo\Scripts\activate.bat"
rem --no-deps: EasyOCR would otherwise add opencv-python-headless, which breaks the demo windows.
python -m pip install easyocr==1.7.2 --no-deps
if errorlevel 1 goto fail
python -m pip install scipy scikit-image python-bidi PyYAML Shapely pyclipper ninja
if errorlevel 1 goto fail
python -c "import easyocr, cv2; print('EasyOCR', easyocr.__version__, 'ready, OpenCV', cv2.__version__)"
if errorlevel 1 goto fail
echo Done. The first reading run downloads the EasyOCR model, about 100 MB, so it needs internet once.
exit /b 0

:fail
echo Installing the reader failed. Copy the error above and send it to Claude.
echo The pipeline still works without it, it just will not read the numbers.
pause
exit /b 1
