# Door-to-Door Patient Monitoring System

Final-year major project by **N Ajay G Kamath** (NITTE University, AI and Data Science).

A low-cost robot drives door to door in a hospital ward. At each bed it reads the vitals
(heart rate, blood pressure, SpO2, respiration) **off the bedside ICU monitor screen** with a camera,
sends them to a nurse dashboard with alert levels, and recognises obstacles in the corridor.

> Reading the monitor screen (instead of estimating vitals from a patient's face) was a deliberate design decision:
> the monitor already shows clinically validated numbers, so the robot only has to read them reliably.

## How it works

```
camera frame
   -> Model A  finds the monitor screen            (YOLOv8n)
   -> Model B  finds the HR / BP / SpO2 / RESP boxes   (YOLOv8s)
   -> Model C  reads the digits in each box        (EasyOCR + plausibility rules)
   -> voting over several frames per bed
   -> alert level + nurse dashboard + readings.csv

Raspberry Pi 4 (camera, motors, LEDs, buzzer)  --Wi-Fi-->  laptop GPU (vision server + dashboard)
```

The robot's Raspberry Pi only streams frames and drives; the heavy models run on the laptop
(`vitals_monitor_reading/06_robot_link/`).

## Status

| Part | Status |
|---|---|
| Model A, screen detector | Trained (v1 640 px, v2 960 px = default) |
| Model B, vital-region detector | Trained (v1 5 classes, v2 4 classes = default) |
| Model C, digit reading | Working with off-the-shelf EasyOCR (no training) |
| A + B + C pipeline, multi-frame voting | Done (`04_pipeline_A_plus_B`) |
| Laptop vision server + nurse dashboard + Pi client | Written (`06_robot_link`), alert thresholds are demo values |
| Corridor obstacle detector | Trained (v1), not yet tested in a real corridor |
| Robot body (CAD, manufacturing files, BOM) | Final CAD complete (Stage 5) |
| Navigation (ROS 2 Jazzy / Nav2), physical build | Not started |
| Sleeping-position detection, night vision | Planned, not started |

## Results (honest summary)

All test sets are **public photos, not frames from the robot's own camera**, so real-world accuracy will differ.

- **Model A** (screen found, 486 frames from 5 hospitals unseen in training): top box correct **85.2% (v1) -> 88.5% (v2)**; wrong boxes 7.4% -> 4.1%.
- **Model B v2** (best box per vital found): about **84.5%** on whole frames; more robust than v1 on blurry or dark frames, about 5x slower.
- **Model C** (EasyOCR): 114/120 held-out crops read correctly (95%); end to end on 12 demo frames, **30 of 38 shown vitals correct (79%)**.
  About 1 in 10 shown vitals is still wrong on tiny CCTV-style crops.
- **Obstacle detector v1** (person, wheelchair, bed, iv_pole, chair, walker_crutch): public test mAP50 **0.861**; weak on chairs (recall 43%) and small obstacles (58%).
  The camera is **not** used alone for collision avoidance: lidar and ultrasonic sensors stop the robot.

Full write-ups: `project_docs/` and the technical report PDF in the repo root.

## Repository layout

```
vitals_monitor_reading/      Models A, B, C, the pipeline and the robot link
  01_model_A_screen_detector/   02_model_B_vital_regions/   03_model_C_digit_reading_PLANNED/
  04_pipeline_A_plus_B/         pipeline_ab.py (whole system), vital_reader.py (Model C), demo_pipeline.bat
  05_training_results_and_plots/ hyperparameters and test scores
  06_robot_link/                vision_server.py, robot_client.py (runs on the Pi), dashboard.html
obstacle_detection_corridor/ dataset builder, train and evaluate scripts for the corridor detector
trained_models/              copies of every trained weights file + MODELS_INDEX.md + try_model.py
design/                      robot CAD
  FINAL_CAD_stage5/             the robot to manufacture (STEP assembly, laser-cut DXFs, STL parts, drawings, BOM, generator scripts)
  redesign_stage3_config_D/     earlier design stage with calculations
project_docs/                notes, results and plans
sleeping_position_detection_PLANNED/   placeholder
```

Every folder has its own `README.txt`; start with `README_PROJECT_MAP.txt` and `START_HERE_VSCODE_GUIDE.md`.

## Robot hardware (CAD)

4WD skid-steer base (4 x JGB37-520 12 V motors, 70 mm wheels), Raspberry Pi 4, YDLIDAR X4, HC-SR04 ultrasonic sensors,
Arduino Nano + TB6612 drivers, 3S 18650 pack with BMS, and a mast-mounted USB camera on a pan-tilt head.
The CAD, 3D-print files, laser-cut plate drawings and a bill of materials are in `design/FINAL_CAD_stage5/`
(read `05_reports/robot-final-cad-stage5.md` first). The CAD is rebuilt from `06_generator/params.py` with CadQuery.

## Running it (Windows)

Tested on Windows, RTX 3050 Laptop GPU (4 GB), Python 3.11, PyTorch 2.5.1 + CUDA 12.1, Ultralytics 8.4.x.

**What is not in this repository** (too large, kept local): the datasets, the Python virtual environment, training runs,
and the original training-folder weights.

1. Create the shared environment where the launchers expect it:
   `python -m venv vitals_monitor_reading\00_shared_environment\venv_yolo`, then install PyTorch (CUDA) and `ultralytics`.
   EasyOCR is installed by `vitals_monitor_reading\04_pipeline_A_plus_B\install_reader.bat`
   (it avoids `opencv-python-headless`, which would break `cv2.imshow`).
2. **Try one model quickly** (works straight from a clone): `python trained_models/try_model.py A2` (keys: A1 A2 B1 B2 OBS).
3. **Run the full pipeline**: `demo_pipeline.bat` loads weights from the original training paths, which are not in the repo.
   Copy them from `trained_models/` first:
   - `A_v2_...DEFAULT.pt` to `vitals_monitor_reading/01_model_A_screen_detector/v2_retrain/model_a2/runs/screen_v2/weights/best.pt`
   - `B_v2_...DEFAULT.pt` to `vitals_monitor_reading/02_model_B_vital_regions/v2_yolov8s_4class/model_b2/runs/vitals_v2/weights/best.pt`
4. **Robot link**: run `RUN_VISION_SERVER.bat` on the laptop (dashboard at `http://localhost:8000`) and copy only `robot_client.py` to the Pi.

Do not rename or move folders: the `.bat` launchers find each other by relative path.

## Datasets

Trained on public Roboflow Universe datasets (ICU Monitors, Cloudphysician Health_Monitor, "vital values", and several hospital-object
sets for the obstacle detector). They are not redistributed here; check each dataset's licence on its Roboflow page.

## Known limitations and next steps

- Collect 100-300 frames from the robot's own camera on a real monitor, fine-tune A and B, and re-test including the read values.
- Model A v2 never saw the second hospital dataset (a Windows path bug, since fixed); the full retrain has not been run.
- Alert rules are demo thresholds loosely based on NEWS2 bands. **They are not clinical advice.**
- Robot design open points: ground clearance and mast stability, then a ROS 2 Jazzy + Gazebo simulation using the CAD dimensions.
- Obstacle detector needs a test in a real corridor.
