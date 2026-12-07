MODEL B - finds the HR / BP / RESP / SpO2 number boxes inside the screen.
B_v1_yolov8n_5class.pt           first version (5 classes incl. PULSE)
B_v2_yolov8s_4class__DEFAULT.pt  second version, used by the pipeline (4 classes, better on blurry or dark frames)
Training code, datasets, reports: ..\..\vitals_monitor_reading\02_model_B_vital_regions\
Try it: python ..\try_model.py B2
