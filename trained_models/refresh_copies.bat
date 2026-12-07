@echo off
rem Re-copies the newest weights from the original training folders into trained_models.
rem Run this after you retrain a model, so this folder does not go out of date.
setlocal
set "T=%~dp0"
set "R=%~dp0.."
set "V=%R%\vitals_monitor_reading"
copy /Y "%V%\01_model_A_screen_detector\model_a\runs\screen_v1\weights\best.pt" "%T%01_vitals_screen_detector_A\A_v1_yolov8n_640px.pt"
copy /Y "%V%\01_model_A_screen_detector\v2_retrain\model_a2\runs\screen_v2\weights\best.pt" "%T%01_vitals_screen_detector_A\A_v2_yolov8n_960px__DEFAULT.pt"
copy /Y "%V%\02_model_B_vital_regions\v1_yolov8n_5class\model_b\runs\vitals_v1\weights\best.pt" "%T%02_vitals_region_detector_B\B_v1_yolov8n_5class.pt"
copy /Y "%V%\02_model_B_vital_regions\v2_yolov8s_4class\model_b2\runs\vitals_v2\weights\best.pt" "%T%02_vitals_region_detector_B\B_v2_yolov8s_4class__DEFAULT.pt"
copy /Y "%R%\obstacle_detection_corridor\runs\obstacle_v1_yolov8n\weights\best.pt" "%T%04_corridor_obstacle_detector\obstacle_v1_yolov8n.pt"
copy /Y "%R%\obstacle_detection_corridor\runs\obstacle_v1_yolov8n\weights\best.onnx" "%T%04_corridor_obstacle_detector\obstacle_v1_yolov8n.onnx"
echo.
echo Done. The copies in trained_models now match the originals.
pause
