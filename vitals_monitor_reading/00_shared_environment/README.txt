venv_yolo   = Python 3.11 environment with GPU PyTorch (CUDA 12.1) and Ultralytics. Used by every launcher (.bat) in the sibling folders.
yolov8n.pt, yolov8s.pt = pretrained starting weights (copies are also kept inside the folders that train with them).
If the environment ever breaks: delete venv_yolo and double-click 01_model_A_screen_detector\run_model_a.bat, it rebuilds it (about 2.5 GB download).
