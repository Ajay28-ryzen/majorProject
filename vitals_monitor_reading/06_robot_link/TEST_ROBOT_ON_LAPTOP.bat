@echo off
rem Pretend to be the robot on this laptop: the laptop webcam plays the robot camera and sends frames to
rem vision_server.py on the same laptop (127.0.0.1). Start RUN_VISION_SERVER.bat FIRST, then run this.
set "HERE=%~dp0"
set "PY=%HERE%..\00_shared_environment\venv_yolo\Scripts\python.exe"
cd /d "%HERE%"
"%PY%" robot_client.py --server 127.0.0.1 --cam 0 --beds 101,102,103 %*
pause
