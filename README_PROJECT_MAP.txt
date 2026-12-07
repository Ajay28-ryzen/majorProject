DOOR-TO-DOOR PATIENT MONITORING SYSTEM - FOLDER MAP  (organised 18 Nov 2026)

D:\major project\
  vitals_monitor_reading\            Everything for reading vitals off the bedside monitor screen
      00_shared_environment\         Python environment (venv_yolo) + pretrained weights, used by all models
      01_model_A_screen_detector\    Model A: finds the monitor screen in the camera image
      02_model_B_vital_regions\      Model B: finds the HR / BP / RESP / SpO2 number boxes on the screen
          raw_dataset\               original vital-values dataset
          v1_yolov8n_5class\         first version (small/fast, 5 classes incl. PULSE)
          v2_yolov8s_4class\         second version (DEFAULT; more robust to blurry/dark frames)
      03_model_C_digit_reading_PLANNED\  seven-segment datasets for the digit-reading step (not trained yet)
      04_pipeline_A_plus_B\          Model A + Model B together (demo_pipeline.bat)
      _unused_datasets\              downloaded but not used so far
  sleeping_position_detection_PLANNED\  dataset for the sleeping-position feature (not started)
  datasets\                          old location, now only a pointer (README inside)
  _duplicates_and_leftovers_safe_to_delete\  copies and temp files; nothing here is needed

WHERE IS WHAT (the answers you need most)
  Trained Model A weights : vitals_monitor_reading\01_model_A_screen_detector\model_a\runs\screen_v1\weights\best.pt
  Trained Model B weights : vitals_monitor_reading\02_model_B_vital_regions\v2_yolov8s_4class\model_b2\runs\vitals_v2\weights\best.pt   (v1: ...\v1_yolov8n_5class\model_b\runs\vitals_v1\weights\best.pt)
  Live demo of A + B      : vitals_monitor_reading\04_pipeline_A_plus_B\demo_pipeline.bat
  Live demo of Model A    : vitals_monitor_reading\01_model_A_screen_detector\demo_model_a.bat
  Model A report (PDF)    : vitals_monitor_reading\01_model_A_screen_detector\reports\Model_A_Report.pdf

IMPORTANT: every .bat uses the shared Python environment in 00_shared_environment\venv_yolo.
Do not move that folder or rename the folders above, or the launchers will not find each other.

ADDED 3 Dec 2026 - robot redesign + FINAL CAD (by Claude)
  design\redesign_stage3_config_D\   Stage 3 design (config D): dimension drawings, hole table, 1:1 drilling template, calculations
  design\FINAL_CAD_stage5\           FINAL robot CAD (Stage 5) = the robot to manufacture
      01_CAD\Patient_Robot_FINAL_assembly.step   full assembly, 443 named parts (open in Fusion 360)
      02_manufacturing\              laser-cut plate DXFs, 3D-print STL/STEP (brackets + shell), steel ballast, mast tube
      03_drawings\                   General_arrangement_A3.pdf, Plate_templates_1to1_A4.pdf, hole_table.csv
      04_renders\                    pictures for slides
      05_reports\                    robot-final-cad-stage5.md (READ FIRST), BOM_from_CAD.csv, analysis.json
      06_generator\                  Python/CadQuery scripts that rebuild the CAD from params.py
  project_docs\                      copies of the Claude project docs: model A/B/C results, guides, plans, BOM notes,
                                     hardware inventory, redesign stages, old CAD scripts

ADDED 7 Dec 2026 - VS Code workspace + one folder for all trained models (by Claude)
  START_HERE_VSCODE_GUIDE.md            how to open, run and find everything (read this first)
  OPEN_MAJOR_PROJECT_IN_VSCODE.bat      opens MAJOR_PROJECT.code-workspace (all parts, numbered sidebar). OPEN_IN_VSCODE.bat opens only the vitals part.
  INSTALL_CLAUDE_CODE_IN_VSCODE.bat     installs the Claude Code extension
  CLAUDE.md                             project briefing that Claude Code reads automatically
  trained_models\                       COPIES of every trained weights file (A v1/v2, B v1/v2, obstacle detector) + MODELS_INDEX.md
                                        + try_model.py, inspect_all_models.py, refresh_copies.bat. Originals were not moved.
