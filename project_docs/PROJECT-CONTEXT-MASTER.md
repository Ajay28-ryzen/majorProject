# MASTER CONTEXT: Door-to-Door Patient Monitoring (Ajay's major project)

Last updated 20 Nov 2026 (about 01:30 IST, after the physical-mounting pass on the robot CAD). READ THIS FIRST when the project is opened. Related docs in this project: robot-hardware-inventory.md (ROBOT BODY / CAD, newest, includes the mounting details), robot-cad/ (scripts that build the CAD parts), model-a-results.md (v1), model-b-results.md, ab-integration-improvements.md (Model A v2 as actually trained, crop-vs-whole finding, pipeline changes), model-c-reading-results.md (reading the numbers with EasyOCR, tests and end-to-end accuracy), training-datasets-and-repos.md, contactless-vitals-guide.md, patient-robot-plan.md, DOC-20260827-WA0013.pptx. Full report for Ajay/professor (Claude Docs, made 18-19 Nov, extended 19 Nov to Models A, B and C): "Vitals-Reading Vision System: Technical Report on the Whole System (Models A, B and C)" (doc name still shows the old title "...: Model A and Model B Technical Report"), https://claude.ai/artifact/E1D8Qtj17EJbZr5dE6FWVF. Sections: 1 overview + verdict, 2 architecture diagram, 3 Model A, 4 Model B, 5 Model C, 6 how the three work together (6.5 end to end with a worked-example image of cases 4 and 7), 7 how good, 8 limitations, 9 next steps, appendix (glossary, file paths, how to run, datasets).

## 0. ROBOT BODY / CAD STATUS (20 Nov 2026, latest work; details in robot-hardware-inventory.md)
- Ajay's own Fusion 360 design "Bot_Assembly" (share link https://a360.co/3Xrd5Zt; exported STEP of 182 solids): 4WD skid-steer base with 4 TT motors, 68 mm wheels, 3 plates 150x200 mm, Raspberry Pi 4, YDLIDAR X4, 800 mm mast with top plate. Origin: his team (Phase 1 deck: ultrasonic navigation, 360 deg RGB+thermal turret, buzzer, Wi-Fi dashboard).
- Planned control stack: Arduino Nano (PWM/encoders) + 2 x TB6612 drivers, Pi 4 running ROS 2 Jazzy (SLAM Toolbox/Nav2), 3S 18650 pack + BMS, 5 V and 6 V XL4015 bucks, HC-SR04 for low obstacles, USB camera on pan-tilt (MG90S x2) on the mast, mini e-stop wired to TB6612 STBY, KCD1 switch, buzzer, 3 LEDs.
- DONE 19 Nov: 22 detailed modules (369 solids, datasheet-dimension models, NOT manufacturer CAD) merged into his real assembly: Bot_Assembly_Full.step (each module named "NEW - ..."). First version used plain boxes; Ajay rejected it ("i need proper parts"), so detailed parts replaced them.
- DONE 20 Nov (Ajay asked "attach the new parts", chose "Physical mounting"): Bot_Assembly_Full_Mounted.step (86 MB, 630 solids = 182 original + 448 new, sent in chat with robot_mounted.png). The 4 plates (bottom, middle, upper, mast top) are replaced by drilled copies; every new part is fixed with M2/M3 screws, nuts, hollow hardware or printed parts: battery holder 4xM3x26, printed trays for the six middle-deck boards, HC-SR04 brackets with side wings, switch snap-in lugs, LED barrels + nuts, buzzer pins + glue ring (buzzer moved to x -57, z 85 because the old spot hit a hex spacer), e-stop stem + ring nut, pan-servo printed cradle (head lifted 3 mm), bracket-to-horn screw, tilt-servo lugs (part of the printed left arm), camera clamp + pivot block, corrected pivot screw. Checks on the final file: 0 collisions with the original solids (drilled plates), 0 between new parts, pan +-90 / tilt +-60 sweep clean, other 178 original solids unchanged. Scripts in claude/robot-cad/: modules.py, layout2.py, mounts.py, check3.py, merge3.py (older layout.py, merge2.py, check2.py = unmounted version; need cadquery + OCP and his STEP re-uploaded).
- Told to Ajay: hole patterns/lugs/trays are MY proposed mounting (real modules often lack standard holes), parts are datasheet-based, test-print one tray first, original file untouched, a few of my middle-plate holes coincide with existing holes.
- In Fusion the merged model opens lying down (Z-up document); Ajay fixed it himself by rotating 90 deg about X. 19 Nov night he asked for presentation pictures: I drove Fusion by computer use (needs both Autodesk Fusion launcher and fusion360.exe granted, Fusion window brought up by Ajay) and sent 5 screenshots (base close-up, full robot, front, side, camera head; light "Photo Booth" environment, grid hidden). Only base/front/side are slide quality. FIX OFFERED: Fusion File > Capture Image at full resolution, needs a connected folder (e.g. Downloads). Those screenshots show the UNMOUNTED model; matplotlib renders robot_detailed.png (unmounted) and robot_mounted.png (mounted) exist too.
- OPEN DESIGN PROBLEMS (not decided by Ajay): bottom plate only 10.2 mm above floor; tall mast tipping risk (stability not calculated); TT motors weak for this load; mast blocks a slice of the lidar scan (mask in software).
- NEXT ROBOT STEPS offered, not chosen: ROS 2 Jazzy + Gazebo Harmonic simulation with the exact dimensions, or a costed shopping list for Indian stores; optionally open the mounted STEP in Fusion and capture new presentation images. Ajay has NO physical parts yet and asked about simulating.
- HONESTY NOTE already told to Ajay: access to the Adafruit CAD repo via add_repo was denied and I did not work around it; he can upload official vendor STEP files or grant access if he wants exact vendor models.

## 1. Who / what
- Ajay, 4th-year engineering student (NITTE, AI & data science), tight student budget, prefers low-cost solutions. Wants the best possible help to finish this as his major project and to present it to his professor.
- Project: a robot that goes door to door in a ward. Planned features: (1) vitals monitoring, (2) sleeping-position detection, (3) night vision without an IR camera.
- DECISION: vitals come from the robot's camera READING THE BEDSIDE ICU MONITOR SCREEN (not from estimating vitals off the patient's face). Values are pushed to a nurse dashboard with alert rules.
- His laptop GPU (RTX 3050) is slow for him; Kaggle/Colab free GPUs were suggested for future long trainings (notebook offered, not yet requested).

## 2. Vision pipeline (agreed design) and status
1. Model A: screen detector. v1 DONE (YOLOv8n, 640). v2 TRAINED by Ajay 18 Nov (YOLOv8n, 960, zoom-out copies). CORRECTION: a Windows path bug made the builder drop ALL Cloudphysician frames, so v2 = ICU Monitors data (942) + 456 zoom-out copies only; it never saw another hospital. On 486 frames from 5 hospitals unseen by both: top box correct 85.2% (v1) -> 88.5% (v2), wrong boxes 7.4% -> 4.1%; boxes slightly less tight. pipeline_ab.py prefers A v2. Builder fixed; the full retrain WITH Cloudphysician frames has NOT been run. See ab-integration-improvements.md.
2. Model B: vital-region detector. v1 (YOLOv8n, 5 classes) and v2 (YOLOv8s, imgsz 800, 4 classes, CCTV-degraded training copies) BOTH TRAINED by Ajay on 18 Nov. v2 is the default (more robust on blurry/dark frames; on clean images like-for-like it is no better than v1; about 5x slower). Details: model-b-results.md.
3. A+B integration (pipeline_ab.py + demo_pipeline.bat): DONE: prefers A v2 and B v2; B runs on the screen crop AND the whole frame and keeps the more convincing result (crop alone HURT B badly on B's stock-photo test: 44-54% vs 84.5% whole frame; "better of" gives 85.4%); `--fast` skips the extra pass; A v1 retry (960 @ 0.15); last-screen-box memory and multi-frame voting in webcam/video modes; snapshot mode (menu option 4, untested with a real camera). Demo photos (A v2 + B v2): screen first try 10/12, all four of HR/BP/SpO2/RESP located in 4/12 (was 2/12).
4. Model C, reading the numbers: FIRST VERSION DONE 19 Nov with off-the-shelf EasyOCR (no training): 04_pipeline_A_plus_B\vital_reader.py, run inside pipeline_ab.py; plausibility rules reject unbelievable reads ("?"). Held-out crops: 114-115/120 right, 1-2 wrong; 12 demo frames end to end: 30 of 38 vitals shown right (79%), 4 wrong, 2 rejected, 2 not located. Seven-segment datasets NOT used (monitors use normal fonts). Not yet run on his laptop (install_reader.bat is called by demo_pipeline.bat on first run). Details: model-c-reading-results.md. Alert rules + dashboard: NOT STARTED.
5. Robot integration, dashboard, Pi speed test. NOT STARTED (robot body CAD incl. mounting is done, see section 0; movement/navigation software not started).
6. Sleeping-position detection: dataset downloaded (agent_learning.v1i.folder.zip, 329 MB), nothing else done. Night vision: not started.

## 3. Environment
- User laptop: Windows, RTX 3050 Laptop GPU (4 GB), Python 3.11.9, torch 2.5.1+cu121, Ultralytics 8.4.215. Training runs via one-click .bat files using the shared venv (works after the move: run_model_a2.bat trained fine).
- My cloud workspace has no GPU and is not persistent for the user (it kept /home/claude files between turns on 18-20 Nov, including the Cloudphysician export in /home/claude/cp, prepared datasets and the OCR test sets in /home/claude/imp/ocr, and the CAD work in /home/claude/robot, but do not rely on it). I cannot type into terminals/IDEs through computer use (click-only), so I deliver .bat launchers instead of typing commands. Computer use can operate Autodesk Fusion (full tier) but the taskbar is blocked unless File Explorer is granted; scroll-zoom in Fusion was unreliable, the zoom-window tool with manual mouse down/move/up worked.
- Device access: connected folder is now `D:\major project` (granted 18 Nov for that session; a later session may need device_request_folder_access again). The old connected folder `D:\major project\datasets\monitor icu` is now EMPTY. device_bash mounts: `$HOME/mnt/major project` (use THIS path for moves).
- Files reach the laptop folder through SendUserFile then device_commit_files with the fileUuid (force overwrite). ALWAYS verify with device_bash afterwards (md5/size). Edit files already on the device in place with sed/python via device_bash (bytes mode keeps CRLF). Files up to 22 MB stage fine (35 MB zip timed out), so his weights can be pulled to the cloud to evaluate on CPU. SendUserFile of the 77-86 MB STEP files worked.
- AFTER ANY BUILD ON HIS LAPTOP, CHECK THE DATASET COUNTS ON HIS DISK (device_bash ls | wc -l per split) before trusting or describing what was trained. The A v2 mistake was only caught because his training log showed 175 batches x 8 and val 37.
- When his run crashes at the end the trained weights are still fine: stage best.pt, fix the script, run the evaluation in the cloud.
- .bat files MUST have CRLF line endings: apply `sed -i 's/$/\r/'` BEFORE SendUserFile.
- Windows: needs `if __name__ == "__main__"` guard; glob returns mixed-slash paths (`...\_cloud_tmp/train/images\x.jpg`): build label paths with os.path (dirname/join), NEVER str.replace on '/images/'. Make builders fail loudly when a split comes out empty. Batch 16 for YOLOv8n at 640; batch 8 for YOLOv8s at 800 and YOLOv8n at 960 on the 3050.
- EasyOCR pulls opencv-python-headless, which would break cv2.imshow next to ultralytics' opencv-python: install with --no-deps plus its other deps (install_reader.bat does this).
- Interrupted training can be continued with resume_model_b2.bat (resume=True from last.pt). Starting the train .bat again begins a NEW run. Old checkpoints contain pre-move absolute paths; do not resume them.
- NEVER move or rename files while a training run is going (check results.csv mtime first).
- device_bash cannot delete (rm not permitted); `du`/`grep -r` over venv_yolo times out. Empty leftover dirs `datasets\monitor icu\testing` and `datasets\sleeping pos` remain.
- Roboflow names contain ".rf.<hash>"; os.path.splitext on a name without .jpg cuts at ".rf" (fixed in builder). Roboflow's baked augmented copies include horizontal flips: mirrored monitors exist in Model B's test set (flip them back before testing OCR).
- CAD: Fusion share pages are JS apps (WebFetch fails); the exported STEP is the source of truth (the web viewer gave a wrong wheel size). CadQuery 2.8 + OCP XCAF build/merge STEP assemblies with names and colours; replace plate instances per component and remove the orphan definition (RemoveShape) or the writer exports a duplicate free shape.

## 3b. Folder map (REORGANIZED 18 Nov 2026) under D:\major project\
```
README_PROJECT_MAP.txt                      (map for the professor/user; every folder also has a README.txt)
vitals_monitor_reading\
  00_shared_environment\   venv_yolo (moved; activate scripts + pyvenv.cfg patched), yolov8n.pt, yolov8s.pt
  01_model_A_screen_detector\
      raw_datasets\ICU Monitors.v1i.yolov8.zip
      external_test_set\Cloudphysician.v1i.yolov8.zip
      model_a\ (prepared dataset + runs\screen_v1\weights\best.pt = MODEL A v1), model_a_dataset.zip
      build_model_a.py, train_model_a.py, run_model_a.bat, demo_model_a.py/.bat, demo_images(.zip), yolov8n.pt (copy)
      reports\Model_A_Report.pdf (v1 only), logs_and_eval_outputs\
      v2_retrain\ run_model_a2.bat, build_model_a2.py (FIXED 19 Nov), train_model_a2.py, evaluate_model_a2.py (fixed), README.txt (result + correction); model_a2\ (dataset WITHOUT Cloudphysician: train 1398 = 942 + 456 zoom-out, val 37, test_unseen 54, test_hospitals 0; runs\screen_v2\weights\best.pt = MODEL A v2, DEFAULT)
  02_model_B_vital_regions\
      raw_dataset\vital values.v5i.yolov8.zip
      v1_yolov8n_5class\ model_b\ (runs\vitals_v1\weights\best.pt), model_b_dataset.zip, build/train/run scripts, yolov8n.pt
      v2_yolov8s_4class\ model_b2\ (runs\vitals_v2\weights\best.pt = DEFAULT MODEL B; runs\vitals_v2-2 empty aborted run), model_b2_dataset.zip, build_model_b2.py, degrade.py, train_model_b2.py, run_model_b2.bat, resume_model_b2.py/.bat, yolov8s.pt
  03_model_C_digit_reading_PLANNED\raw_datasets\ Seven-Segment Digits.v6i.yolov8.zip, 7SegmentRecognition.v13i.yolov8.zip (unused); README_MODEL_C.txt (points to vital_reader.py)
  04_pipeline_A_plus_B\ pipeline_ab.py (reads numbers), vital_reader.py (Model C), install_reader.bat (EasyOCR into venv, --no-deps to avoid opencv-headless), pipeline_ab_before_reading_backup.py, pipeline_ab_first_version_backup.py, demo_pipeline.bat (auto-installs the reader; 1 images, 2 webcam, 3 video, 4 snapshot), demo_images\, pipeline_results\ (older run) + pipeline_results_v2.zip, README.txt
  _unused_datasets\monitor.v1i.yolov8.zip
sleeping_position_detection_PLANNED\raw_datasets\agent_learning.v1i.folder.zip
datasets\   (old location; README.txt + two empty dirs)
_duplicates_and_leftovers_safe_to_delete\
```
- To run the FULL Model A retrain with Cloudphysician frames: the existing v2_retrain\model_a2 must be moved aside first (bat skips the build if model_a2\data.yaml exists; build exits if the folder exists) and pipeline_ab.py's A v2 path (model_a2\runs\screen_v2\weights\best.pt) must then point to the right weights. Not done yet; ask Ajay first.
- Do not rename these folders or the launchers will not find each other.
- Source datasets: ICU Monitors.v1i (kingaj; brand1/2/3/screen; 1104/21/20), monitor.v1i (never used), vital values.v5i (BP,HR,PULSE,RESP,SP02; 807/67; vadlas-workspace, CC BY 4.0), Seven-Segment Digits.v6i (600/23/10), 7SegmentRecognition.v13i (5238/505/219), Cloudphysician.v1i (Health_Monitor; 1400/400/200; CC BY 4.0; midprep workspace; hospitals medicakolkata 1514, hcgnagpur 139, kamalnayanbajaj 135, spsludhiana 94, medicasiliguri 81, hcgbhavnagar 37; label styles differ per hospital).

## 4. Model A: summary
- v1: YOLOv8n (3.13 M params, 8.6 GFLOPs) from yolov8n.pt, class `screen`, imgsz 640. ICU Monitors: keep `screen`, polygons to boxes, monitors ccu2_mon-8 and ccu1_mon-3 held out. Train 942 (314 distinct x3), val 37, test_unseen 54. 31 epochs, best 11, 371 s.
- v1 results (P/R/mAP50/mAP50-95): val 0.999/0.974/0.975/0.967; unseen monitors 0.999/1.000/0.995/0.981; Cloudphysician clean 1591: 0.882/0.839/0.924/0.772; other hospitals 486: 0.813/0.811/0.894/0.658.
- v2 (as actually trained): same 942 + 456 zoom-out copies (1398), imgsz 960, batch 8, scale 0.7, degrees 3, hsv_v 0.5; 59 epochs, best 39, 0.6 h; val 0.975/0.924 mAP50/mAP50-95.
- Top box correct @0.25, v1 -> v2, 486 frames from 5 hospitals unseen by both: 85.2% -> 88.5% (wrong 7.4% -> 4.1%, none 7.4% -> 7.4%). Per hospital: Kamalnayan 94.1 -> 99.3, Ludhiana 86.2 -> 90.4, Nagpur 94.2 -> 93.5, Bhavnagar 100 -> 100, Siliguri 46.9 -> 54.3. Screens 10-14%: 75.9 -> 83.5. 3-hospital set (266): 92.1 -> 96.2; small-screen set (71): 84.5 -> 91.5; unseen monitors 100 -> 100. mAP50-95 lower for v2 (0.688 -> 0.605 on 3 hospitals; 0.981 -> 0.923 unseen monitors): looser boxes.
- Inference tricks on v1: at most +3 points; larger size or tiles alone hurt.
- Contaminated early test (409 duplicate frames) discarded.
- Demo cases v1: 01-08 found; 09, 10 missed; 11 (Siliguri) missed; 12 part-box. v2: 01-10 found; 11, 12 not (12 reads from whole frame).

## 4b. Model B: summary (full detail in model-b-results.md)
- "vital values" v5, mostly web/stock 625x625 photos with 3x baked augmentation. Leakage fixed (re-split by source group 76/12/12; 317 sources; 5 near-duplicates merged); Model-A crops added (362). v1 split: train 1037, val 101, test 98, val_acrop 71, test_acrop 45.
- v1: YOLOv8n, 640, 5 classes, batch 16, patience 30, no flips, close_mosaic 15; 50 epochs, best 20, 0.19 h. Test whole 0.720/0.402; crops 0.638/0.384; PULSE weak.
- v2: YOLOv8s (11.1 M, 28.4 GFLOPs), 800, 4 classes (PULSE->HR), +717 degraded copies (train 1754), batch 8, 80 epochs max, patience 25, cos LR, wd 0.001, mixup 0.1, scale 0.6, translate 0.12, degrees 4, hsv_v 0.55, no flips; stopped 71, best 46. Test whole 0.814/0.453; crops 0.757/0.421; degraded whole 0.807/0.430; degraded crops 0.720/0.394.
- Like-for-like: clean v1 0.788 vs v2 0.779; degraded whole 0.710 vs 0.791; degraded crops 0.618 vs 0.708. Per class v2 test: SPO2 0.895, HR 0.822, BP 0.812, RESP 0.725 (crops RESP 0.577).
- Region found (best box per vital, v2): whole 84.5%, crops 82.1%, degraded crops 78.3%.
- Pipeline: A v2 (960, 0.25) -> crop +4% -> B on crop AND whole frame -> higher sum of best-per-class confidence wins -> best box per class -> Model C reads it. End-to-end on B's stock test: whole 84.5%; crop only 44-54%; better-of 85.4%.

## 4c. Model C: summary (full detail in model-c-reading-results.md)
- EasyOCR 1.7.2 on the crop enlarged to 64 px high (+25% border), allowlist digits / and .; whole-crop fallback when its text finder sees nothing; parse rules: HR 20-250, SpO2 50-100, RESP 3-60, whole numbers only; BP sys 50-250, dia 20-150, sys > dia, slash misread as 1/l/|/7 handled; ambiguous = reject. Confidence cut-off exists (--minconf) but OFF by default.
- Compared on 37 demo crops: EasyOCR 34/37 (after fixes) vs RapidOCR 25/37 vs Tesseract 16/37. Held-out 120 crops: EasyOCR 114/120 (95%), RapidOCR 89, Tesseract 94.
- End to end on 12 demo frames: 30/38 shown vitals right; wrong: case_01 HR 78 (Model B picked the pulse field, main HR 77), case_06 RESP 13 (23), case_07 HR 73 (75), case_07 BP 117/62 (117/52).

## 5. What is untested / known limits
- demo_pipeline.bat on his laptop with the new pipeline and the EasyOCR install (Windows, GPU); robot camera, night, lab monitor; snapshot mode with a real camera.
- Reading makes believable mistakes on tiny CCTV crops (about 1 in 10 shown vitals wrong on the demo frames); EasyOCR confidence does not separate them, so --minconf is off by default.
- Pi speed (B v2 about 5x slower than v1; crop+whole doubles B; use --fast or v1). A v2 at 960 slower than v1 at 640 (unmeasured). Reading adds about 70 ms per crop on cloud CPU.
- A v2 boxes looser; one stray val label caps recall at 37/38. B test sets small (about 34 sources); no labelled ward frames for B.
- Robot CAD: part models are datasheet-dimension, not vendor CAD; mounting (trays, lugs, holes) is my proposal and untested in print; stability, motor torque and ground clearance not resolved.

## 6. NEXT STEPS (in priority order)
1. Ajay runs demo_pipeline.bat option 1 (installs EasyOCR the first time) and confirms; refresh pipeline_results.
2. Own robot-camera/lab-monitor frames (100-300), pre-labelled by current models, corrected in Roboflow; fine-tune A and B; final honest test including the read values.
3. Alert rules (require the same abnormal value over several reads) + nurse dashboard; if reading fails on robot frames, label digits on own crops and train a digit detector.
4. Full Model A retrain WITH Cloudphysician frames using the fixed builder (needs model_a2 moved aside; ask first).
5. B on A's imperfect crops; fixed robot stopping pose; speed test; Colab/Kaggle notebook (offered); sleeping position and night vision.
6. Robot body: Ajay to decide ground clearance / mast stability; then either ROS 2 + Gazebo simulation using the CAD dimensions or a costed Indian-store shopping list (both offered 19 Nov). Optional: high-res Fusion "Capture Image" renders of the mounted model for the presentation (needs folder access).

## 7. How I should help (working style)
- One-click .bat launchers (CRLF!), verify files with md5/size, plain explanations with numbers.
- Be honest about weaknesses and about my own mistakes (contaminated test; PULSE-inflated v2 gain; wrong retry boxes; crop-vs-whole; the A v2 dataset bug, told to Ajay as soon as found; the web-viewer wheel-size error in the CAD; say when a re-score is no longer independent).
- Split hygiene: group by monitor/camera/hospital/source image; never test on frames that look like training; label test sets before scoring.
- The report is a living Claude Docs doc: extend it in place (do not make a new one) when the system changes.
- Ajay wants real, properly modelled parts, not placeholder boxes.
