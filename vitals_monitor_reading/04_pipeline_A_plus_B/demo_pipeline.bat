@echo off
setlocal
cd /d "%~dp0"
if not exist "..\00_shared_environment\venv_yolo\Scripts\activate.bat" (
  echo The Python environment ..\00_shared_environment\venv_yolo was not found. Run run_model_a.bat once first.
  pause
  exit /b 1
)
call "..\00_shared_environment\venv_yolo\Scripts\activate.bat"
python -c "import easyocr" >nul 2>&1
if errorlevel 1 (
  echo The number reader EasyOCR is not installed yet. Installing it once, this takes a few minutes...
  call install_reader.bat
)
if not exist "demo_images" if exist "demo_images.zip" powershell -NoProfile -Command "Expand-Archive -Path 'demo_images.zip' -DestinationPath '.' -Force"
:menu
echo.
echo ===== Vitals reader demo: Model A screen + Model B vitals + reading the numbers =====
echo   1 = Test on images  (a folder or one image)
echo   2 = Live webcam
echo   3 = Video file
echo   4 = Robot snapshot (votes over 15 camera frames, saves the crops)
echo   Q = Quit
set "choice="
set /p choice=Choose 1, 2, 3, 4 or Q: 
if /i "%choice%"=="1" goto images
if /i "%choice%"=="2" goto webcam
if /i "%choice%"=="3" goto video
if /i "%choice%"=="4" goto snapshot
if /i "%choice%"=="q" exit /b 0
goto menu

:images
echo.
echo Drag a folder or an image onto this window and press Enter, or just press Enter to use the demo_images folder.
set "p="
set /p p=Path: 
set "p=%p:"=%"
if "%p%"=="" (
  python pipeline_ab.py images
) else (
  python pipeline_ab.py images "%p%"
)
pause
goto menu

:webcam
python pipeline_ab.py webcam
pause
goto menu

:video
echo.
set "p="
set /p p=Drag a video file here and press Enter: 
set "p=%p:"=%"
python pipeline_ab.py video "%p%"
pause
goto menu

:snapshot
python pipeline_ab.py snapshot 15
pause
goto menu
