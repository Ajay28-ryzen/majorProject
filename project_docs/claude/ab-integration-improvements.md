# Making Model A and Model B work better together (18 Nov 2026)

Folder base: `D:\major project\vitals_monitor_reading\`. Pipeline: `04_pipeline_A_plus_B\pipeline_ab.py` (third revision; first version kept as `pipeline_ab_first_version_backup.py`). Full write-up for Ajay/professor: Claude Docs report "Vitals-Reading Vision System: Model A and Model B Technical Report" (https://claude.ai/artifact/E1D8Qtj17EJbZr5dE6FWVF).

## Where the chain broke
Model A v1 was the weak link: on the 12 demo photos it found the screen first try in 9/12 (small screens 9, 10; Siliguri 11; part-box 12). All four vitals located in 2/12 with Model B v2.

## Inference tricks on Model A v1 (486 Cloudphysician frames from 5 hospitals outside Medica Kolkata; "correct" = top box IoU >= 0.5 at conf 0.25)
| strategy | correct | wrong box | none |
|---|---|---|---|
| 640 @0.25 (default) | 85.2% | 7.4% | 7.4% |
| 640 @0.10 | 87.4% | 9.5% | 3.1% |
| 960 @0.25 | 80.9% | 11.1% | 8.0% |
| 1280 @0.25 | 57.0% | 27.6% | 15.4% |
| 2x2 tiles @0.25 | 41.2% | 57.2% | 1.6% |
| 640@.25 then 960@.15 | 87.9% | 10.1% | 2.1% |
- Worth about +3 points at most; retry boxes were wrong for demo cases 9-11.
- Reusing the last screen box on a simulated still camera: 85.2% -> 88.9%. Median smoothing of the box: worse (85.1%). Cross-class dedupe of B boxes: no change.

## Model A v2: what was actually trained (CORRECTED)
- Kit: `01_model_A_screen_detector\v2_retrain\` (run_model_a2.bat, build_model_a2.py, train_model_a2.py, evaluate_model_a2.py). Ajay ran it 18 Nov: YOLOv8n, imgsz 960, batch 8, scale 0.7, degrees 3, hsv_v 0.5; 59 epochs, best 39, 0.6 h; val (37) mAP50 0.975 / mAP50-95 0.924.
- BUG: on Windows the builder's label lookup (`f.replace('/images/','/labels/')` on mixed-slash paths) failed for every Cloudphysician frame, so they were silently dropped. His model_a2 dataset = ICU Monitors train 942 + 456 zoom-out copies = 1398 train, val 37 (v1's), test_unseen 54, test_hospitals 0. So A v2 = v1 data + zoom-out copies + 960 px; it NEVER saw any Cloudphysician hospital.
- Fixed builder (label_of() via os.path; exits with an error if no Cloudphysician frames are added) committed; cloud rebuild gives train 2277 / val 296 / test_hospitals 266 / test_small 71. A retrain WITH the hospital frames has NOT been run. To run it, the existing model_a2 folder must be moved aside first (bat skips building if model_a2\data.yaml exists; pipeline_ab.py looks for model_a2\runs\screen_v2\weights\best.pt).
- evaluate_model_a2.py also crashed on the same Windows path issue; fixed (os.path.join).

## Model A v1 vs v2 (all hospitals below unseen by both models)
| set | n | v1 correct / wrong / none | v2 correct / wrong / none |
|---|---|---|---|
| all 5 other hospitals | 486 | 85.2 / 7.4 / 7.4 | 88.5 / 4.1 / 7.4 |
| kamalnayanbajaj | 135 | 94.1 / 0.0 / 5.9 | 99.3 / 0.7 / 0.0 |
| spsludhiana | 94 | 86.2 / 11.7 / 2.1 | 90.4 / 3.2 / 6.4 |
| hcgnagpur | 139 | 94.2 / 1.4 / 4.3 | 93.5 / 1.4 / 5.0 |
| hcgbhavnagar | 37 | 100 / 0 / 0 | 100 / 0 / 0 |
| medicasiliguri | 81 | 46.9 / 28.4 / 24.7 | 54.3 / 17.3 / 28.4 |
| screen 5-10% | 134 | 84.3 / 3.0 / 12.7 | 88.8 / 0.0 / 11.2 |
| screen 10-14% | 79 | 75.9 / 8.9 / 15.2 | 83.5 / 8.9 / 7.6 |
| screen >20% | 215 | 88.4 / 10.7 / 0.9 | 90.7 / 3.7 / 5.6 |
| 3 hospitals (Kamalnayan, Ludhiana, Bhavnagar) | 266 | 92.1 / 4.1 / 3.8 | 96.2 / 1.5 / 2.3 |
| small screens <14% from those + unseen monitors | 71 | 84.5 / 1.4 / 14.1 | 91.5 / 1.4 / 7.0 |
| 2 unseen ICU Monitors monitors | 54 | 100 | 100 |
- mAP50 / mAP50-95: unseen monitors v1 0.995/0.981, v2 0.995/0.923; 3 hospitals v1 0.949/0.688, v2 0.985/0.605; small v1 0.952/0.787, v2 0.950/0.722. v2 boxes less tight (median IoU 0.81 vs 0.92 on 3 hospitals; label styles differ per hospital: Bhavnagar/Ludhiana/Siliguri about 1.2-1.3x bigger than v1 boxes).

## End-to-end with Model B v2 on B's 98 stock test photos (class-level vital found, IoU >= 0.5)
| strategy | test | degraded test |
|---|---|---|
| B whole frame only | 84.5% | 84.8% |
| A v1 crop only | 53.6% | 64.4% |
| A v2 crop only | 44.0% | 55.4% |
| A v1 + better of crop/whole | 85.1% | 85.4% |
| A v2 + better of crop/whole (current) | 85.4% | 85.4% |
| A v2 + merge best per vital | 85.4% | 84.2% |
- Cropping alone hurt B on these close-up stock photos (vitals outside A's box). Ward-domain benefit of cropping is unmeasured (no labelled ward frames for B).

## Pipeline now
- Prefers A v2 weights (imgsz read from the weights: 960); A v1 keeps the 960 @ 0.15 retry. B runs on crop AND whole frame, higher sum of best-per-class confidence wins (`--fast` skips). Memory (30 frames) + Voter (median over 10 frames, >= 40%) in webcam/video/snapshot; snapshot mode = demo_pipeline.bat option 4 (untested with a real camera).
- Demo photos A v2 + B v2: screen first try 10/12 (9, 10 now correct; 11 Siliguri and 12 missed by A, 12 still gets all four from the whole frame); all four vitals 4/12 (was 2/12). Ajay has not yet re-run the demo on his laptop.

## Next
1. Ajay runs demo_pipeline.bat option 1. 2. Own robot-camera/lab frames (100-300), pre-labelled, fine-tune A and B, final test. 3. Digit reading + alerts. 4. Full Model A retrain with Cloudphysician frames (fixed builder). 5. B on A's imperfect crops. 6. Fixed robot stopping pose; speed test.
