@echo off
rem Laptop side: receives the robot's camera frames, runs Models A, B, C on the GPU, serves the nurse dashboard.
set "HERE=%~dp0"
set "PY=%HERE%..\00_shared_environment\venv_yolo\Scripts\python.exe"
cd /d "%HERE%"
"%PY%" -c "import zmq" 2>nul || (echo Installing pyzmq once... & "%PY%" -m pip install pyzmq)
"%PY%" -c "import easyocr" 2>nul || (echo EasyOCR missing, installing once... & call "%HERE%..\04_pipeline_A_plus_B\install_reader.bat")
start "" http://localhost:8000
"%PY%" vision_server.py %*
pause
