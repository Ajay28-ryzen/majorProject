vitals_monitor_reading: reads vital signs from a photo/video of a bedside ICU monitor.
Pipeline:  Model A (find screen) -> Model B (find HR/BP/RESP/SpO2 boxes) -> Model C (read the digits, PLANNED) -> alert rules (PLANNED).
Start with 04_pipeline_A_plus_B\demo_pipeline.bat for the full demo. See ..\README_PROJECT_MAP.txt for the whole map.
