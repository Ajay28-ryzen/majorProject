@echo off
rem Live test with the laptop camera: Models A, B and C on every frame.
rem In the video window: s = save the frame and its readings, q = quit.
rem Add --cam 1 after the .bat name to use a second / USB camera.
set "ROOT=%~dp0"
cd /d "%ROOT%04_pipeline_A_plus_B"
echo Starting the live camera. The first start takes about 20 seconds while the models load...
"%ROOT%00_shared_environment\venv_yolo\Scripts\python.exe" pipeline_ab.py webcam %*
echo.
echo Camera closed. Saved frames are in 04_pipeline_A_plus_B\pipeline_results\webcam_saves
pause
