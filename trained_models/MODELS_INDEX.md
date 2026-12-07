# Trained models: one page index

This folder holds a **copy of every trained weights file**, named so you can tell them apart.
The original training folders are untouched, because the pipeline and the `.bat` launchers read the weights from there.
If you retrain a model, double-click `refresh_copies.bat` so these copies stay current.

## The models

| Key | Folder | File | What it does | Network | Classes | Status |
|---|---|---|---|---|---|---|
| **A1** | `01_vitals_screen_detector_A` | `A_v1_yolov8n_640px.pt` | Finds the ICU monitor screen in a camera picture | YOLOv8n, 640 px | screen | Trained 17 Nov. Replaced by A2 |
| **A2** | `01_vitals_screen_detector_A` | `A_v2_yolov8n_960px__DEFAULT.pt` | Same job, sees smaller and farther screens | YOLOv8n, 960 px | screen | Trained 18 Nov. **Used by the pipeline** |
| **B1** | `02_vitals_region_detector_B` | `B_v1_yolov8n_5class.pt` | Finds the number boxes on the screen | YOLOv8n, 640 px | BP, HR, PULSE, RESP, SPO2 | Trained 18 Nov. Kept for comparison |
| **B2** | `02_vitals_region_detector_B` | `B_v2_yolov8s_4class__DEFAULT.pt` | Same job, tougher on blurry and dark frames | YOLOv8s, 800 px | BP, HR, RESP, SPO2 | Trained 18 Nov. **Used by the pipeline** |
| **C** | `03_vitals_digit_reader_C` | none (EasyOCR) | Reads the digits inside the boxes B found | EasyOCR, not trained | digits | Works. Code is `vital_reader.py` |
| **OBS** | `04_corridor_obstacle_detector` | `obstacle_v1_yolov8n.pt` (+ `.onnx`) | Tells what is in the corridor | YOLOv8n, 640 px | person, wheelchair, bed, iv_pole, chair, walker_crutch | Trained 7 Dec |
| (planned) | `05_planned_not_trained` | none | Sleeping position, night vision | n/a | n/a | Not started |

## How the vitals models work together

```
camera picture -> Model A2 (find the screen) -> Model B2 (find HR / BP / RESP / SpO2 boxes) -> Model C (read the numbers) -> alert rules -> dashboard
```
The obstacle detector (OBS) is separate. It runs on the robot's camera while it drives down the corridor.

## How good each one is (held-out data, honest numbers)

| Model | Test | Result |
|---|---|---|
| A1 | 5 hospitals it never saw (486 frames) | right screen found first try 85.2 % |
| A2 | same 486 frames | **88.5 %**, wrong boxes down from 7.4 % to 4.1 % |
| B1 | 98 held-out photos | mAP50 0.720 |
| B2 | same 98 photos | **mAP50 0.814** (best classes: SpO2 0.895, HR 0.822) |
| C | 120 held-out crops / 12 demo frames end to end | 114 of 120 crops right / 30 of 38 vitals right (79 %) |
| OBS | 411 public test photos (web and stock style) | mAP50 0.861, 88.6 % of obstacles found, 0.30 false alarms per photo |

**Weak spots to mention honestly to your professor**
- A2 was trained on one dataset only (a Windows path bug dropped the second dataset). The fixed retrain has not been run.
- OBS finds chairs poorly (recall 43 %) and small far-away obstacles poorly (58 %). `trolley` and `door` were dropped for lack of data.
- OBS has not been tested in your own corridor yet. That is the test that counts.
- Every score above comes from public photos, not from the robot's camera.

## Where the originals are (do not move these)

| Key | Original weights |
|---|---|
| A1 | `vitals_monitor_reading\01_model_A_screen_detector\model_a\runs\screen_v1\weights\best.pt` |
| A2 | `vitals_monitor_reading\01_model_A_screen_detector\v2_retrain\model_a2\runs\screen_v2\weights\best.pt` |
| B1 | `vitals_monitor_reading\02_model_B_vital_regions\v1_yolov8n_5class\model_b\runs\vitals_v1\weights\best.pt` |
| B2 | `vitals_monitor_reading\02_model_B_vital_regions\v2_yolov8s_4class\model_b2\runs\vitals_v2\weights\best.pt` |
| OBS | `obstacle_detection_corridor\runs\obstacle_v1_yolov8n\weights\best.pt` |

## Try a model (3 ways)

1. **VS Code:** press `F5`, choose **A. Try ONE trained model**, pick the key (A2, B2, OBS ...). Leave the picture box empty to use demo photos.
2. **Terminal:** `python try_model.py B2 "D:\photos\monitor.jpg"`
3. **Whole system:** `vitals_monitor_reading\04_pipeline_A_plus_B\demo_pipeline.bat`

Results (pictures with boxes drawn) are saved in `_try_output\<key>\`.
