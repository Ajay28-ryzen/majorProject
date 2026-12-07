# Door-to-door patient monitoring robot (Ajay's final-year major project)

Claude Code reads this file automatically. Keep it short and correct.

## What the project is
A robot drives door to door in a ward. At each bed it reads the vitals off the bedside ICU monitor with a camera,
sends them to a nurse dashboard, and avoids obstacles in the corridor.
Owner: N Ajay G Kamath (NITTE, AI and data science). Tight student budget, prefers low-cost solutions.
He is a student: explain in plain words, show numbers, be honest about weaknesses.

## Where things are (all paths relative to this folder, D:\major project\)
- `trained_models\`  copy of every trained weights file + `MODELS_INDEX.md` (read it first for any model question)
- `vitals_monitor_reading\`  Models A, B, C and the pipeline
  - `01_model_A_screen_detector\`  `02_model_B_vital_regions\`  `03_model_C_digit_reading_PLANNED\` (C = EasyOCR, no weights)
  - `04_pipeline_A_plus_B\pipeline_ab.py` whole system, `vital_reader.py` = Model C, `demo_pipeline.bat` = demo
  - `06_robot_link\`  laptop vision server + nurse dashboard + `robot_client.py` for the Raspberry Pi
  - `00_shared_environment\venv_yolo\`  the ONE Python environment for everything (Python 3.11, torch 2.5.1+cu121, Ultralytics 8.4.x)
- `obstacle_detection_corridor\`  corridor obstacle detector (6 classes), dataset builder, train and evaluate scripts
- `design\`  robot CAD (Fusion 360 STEP files); `FINAL_CAD_stage5\` is the robot to manufacture
- `project_docs\`  copies of the notes; `project_docs\PROJECT-CONTEXT-MASTER.md` is the long history
- `sleeping_position_detection_PLANNED\`  dataset only, not started

## The models
- A (screen finder) v1 YOLOv8n 640, v2 YOLOv8n 960 = default. B (number boxes) v1 YOLOv8n 5 classes, v2 YOLOv8s 800, 4 classes = default.
- C reads digits with EasyOCR. Obstacle detector: YOLOv8n, person/wheelchair/bed/iv_pole/chair/walker_crutch.
- Known weak points: A v2 never saw the second hospital dataset (builder bug fixed, retrain not run); reading gets about 1 in 10
  shown vitals wrong on tiny CCTV crops; obstacle detector is weak on chairs and far-away objects and has NOT been tested in a real corridor.

## Rules for working here
- Windows laptop, RTX 3050 (4 GB). Run Python with `vitals_monitor_reading\00_shared_environment\venv_yolo\Scripts\python.exe`.
- NEVER move or rename folders: the `.bat` launchers and `pipeline_ab.py` find weights by relative path.
- NEVER touch files while a training run is going (check `results.csv` modified time first).
- `.bat` files must keep Windows (CRLF) line endings. Python on Windows needs the `if __name__ == "__main__":` guard.
- Build file paths with `os.path`, never `str.replace` on "/images/" (a Windows path bug already cost one retrain).
- After building any dataset, count the files per split on disk before trusting what was trained.
- Do not delete anything. Move leftovers into `_duplicates_and_leftovers_safe_to_delete\` instead.
- Split data by source (monitor, hospital, camera) so test pictures never look like training pictures.
- Test sets are public photos, not robot-camera frames. Say so whenever quoting a score.

## Next steps (from the master context)
1. Run `demo_pipeline.bat` option 1 on the laptop. 2. Collect 100-300 frames from the robot camera and your own corridor,
label, fine-tune A and B, test honestly. 3. Alert rules and dashboard. 4. Full Model A retrain with both datasets.
5. Robot body: stability and ground clearance, then ROS 2 simulation.
