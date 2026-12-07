# Model B (vital-region detector) and A+B pipeline: results

Folders were reorganized on 18 Nov 2026. B = `D:\major project\vitals_monitor_reading\02_model_B_vital_regions\` (see PROJECT-CONTEXT-MASTER.md for the whole map). Raw dataset: `B\raw_dataset\vital values.v5i.yolov8.zip`.

## v1 (trained 18 Nov 2026 via run_model_b.bat)
Weights: `B\v1_yolov8n_5class\model_b\runs\vitals_v1\weights\best.pt` (6.5 MB). YOLOv8n, 5 classes (BP, HR, PULSE, RESP, SPO2), imgsz 640. Early-stopped at epoch 50 of 100, best epoch 20, 0.19 h. Data and split details: PROJECT-CONTEXT-MASTER.md section 4b.

### Scores (P / R / mAP50 / mAP50-95; Ultralytics, best.pt)
| split | images | P | R | mAP50 | mAP50-95 |
|---|---|---|---|---|---|
| val, whole photos (used to pick epoch, optimistic) | 101 | 0.748 | 0.670 | 0.723 | 0.416 |
| TEST, whole photos (never used) | 98 | 0.743 | 0.736 | 0.720 | 0.402 |
| val, Model-A crops | 71 | 0.622 | 0.648 | 0.632 | 0.355 |
| TEST, Model-A crops (pipeline condition, honest) | 45 | 0.711 | 0.616 | 0.638 | 0.384 |

Per class mAP50 on TEST whole photos: BP 0.822, HR 0.874, SPO2 0.871, RESP 0.710, PULSE 0.321.
Per class mAP50 on TEST Model-A crops: HR 0.930, BP 0.788, SPO2 0.775, RESP 0.568, PULSE 0.128.
Test sets are small (about 34 distinct source images, 45 crops), so per-class numbers are noisy.

### Findings
- PULSE is the weak class (mAP50 0.13 to 0.32): of 58 PULSE boxes (val+test), 19 correct, 16 mislabelled SPO2/HR, 23 missed. PULSE is the redundant duplicate of HR and inconsistently labelled. The pipeline only requires HR, BP, SPO2, RESP.
- Other classes: about 85 to 95% of boxes found; about 35 extra wrong boxes per class over 199 images.
- Overfits after about epoch 20.
- Dataset is web/stock photos, not ward footage: domain gap expected.
- Inference tricks do not help: imgsz 640/800/960 whole-photo mAP50 0.715/0.712/0.697 (pooled val+test); TTA at most +0.01.
- Camera robustness: on CCTV-style degraded copies (degrade.py) whole-photo mAP50 drops 0.715 -> 0.666 (pooled).

## v2 (trained by Ajay 18 Nov 2026 via run_model_b2.bat, resumed once with resume_model_b2.bat after an interruption at epoch 46)
Weights: `B\v2_yolov8s_4class\model_b2\runs\vitals_v2\weights\best.pt` (22.6 MB). YOLOv8s (11.1 M params, 28.4 GFLOPs), imgsz 800, batch 8, 4 classes BP/HR/RESP/SPO2 (PULSE merged into HR), 717 extra CCTV-degraded training copies (train 1754 images), cosine LR, weight decay 0.001, mixup 0.1, scale 0.6, no flips. Best epoch 46, early-stopped at epoch 71. Same source-group split as v1.
Note: its saved checkpoints/args still contain the old absolute paths (`D:\major project\datasets\monitor icu\...`), so do NOT use resume on the finished run; training scripts rewrite data_local.yaml from the folder they are given, so fresh runs are fine.

### Scores printed by Ultralytics on his laptop (mAP50 / mAP50-95)
| split | all | BP | HR | RESP | SPO2 |
|---|---|---|---|---|---|
| val, whole (101 img) | 0.864 / 0.477 | 0.979 | 0.793 | 0.770 | 0.913 |
| TEST, whole (98) | 0.814 / 0.453 | 0.812 | 0.822 | 0.725 | 0.895 |
| TEST, Model-A crops (45) | 0.757 / 0.421 | 0.834 | 0.743 | 0.577 | 0.872 |
| TEST, whole, CCTV-degraded | 0.807 / 0.430 | 0.791 | 0.815 | 0.730 | 0.889 |
| TEST, Model-A crops, CCTV-degraded | 0.720 / 0.394 | 0.760 | 0.738 | 0.530 | 0.851 |
GPU inference on the RTX 3050: v2 about 16.8 ms per image vs v1 about 3.3 ms (about 5x slower).

### Fair v1 vs v2 comparison (my own harness, same images, same merged 4-class labels, v1 PULSE predictions remapped to HR; mAP50 / mAP50-95; harness numbers run slightly below Ultralytics val because it uses single-label NMS on CPU, applied to both models)
| set | v1 | v2 |
|---|---|---|
| TEST whole | 0.788 / 0.440 | 0.779 / 0.435 |
| TEST Model-A crops | 0.720 / 0.436 | 0.742 / 0.422 |
| TEST whole, CCTV-degraded | 0.710 / 0.367 | 0.791 / 0.420 |
| TEST crops, CCTV-degraded | 0.618 / 0.310 | 0.708 / 0.384 |
Conclusions:
- The headline jump v1 0.72 -> v2 0.81 on test photos is mostly because the weak PULSE class was removed from the average. On clean images like-for-like v2 is NOT better than v1 (0.779 vs 0.788).
- v2's real gain is robustness: on blurry/dark/low-res frames v1 loses about 8 points (0.788 -> 0.710) while v2 loses nothing (0.779 -> 0.791); degraded Model-A crops: 0.708 vs 0.618 (+9 points).
- Caveat: the degraded test images are made with the same degrade.py recipe v2 trained on, so this is somewhat in-distribution for v2; real robot-camera frames are the true test. RESP is the weakest class in both models (0.54 to 0.70).
- Decision: use v2 as the default Model B (pipeline_ab.py already prefers it); keep v1 as the light/fast fallback (e.g. Raspberry Pi).

### A+B pipeline on the 12 demo photos (real hospital CCTV style frames)
- Model A finds the screen in 9/12 (unchanged). With v2, cleaner boxes and fewer false ones than v1: the dark frame (case 2) now gives BP, HR, SpO2; all four of HR/BP/SpO2/RESP automatically in 2/12 (v1: 1/12). Several "missing" vitals are not displayed on that monitor at that moment (e.g. case 3 NIBP failed).
- Failure chain unchanged: Model A misses small screens (cases 9 to 11) or part-boxes a screen (case 12), so B gets a bad crop or the whole frame.
- Speed on cloud CPU: A about 100 ms, B v2 about 300 to 430 ms per image (v1 about 80 ms).
- After the reorganization the pipeline's path logic was tested on a mock copy of the new folder tree with the real weights: same results (v2: 2/12, v1 fallback: 1/12). The Windows launchers themselves have not been run since the move.

## Next options
1. Test the reorganized launchers on his laptop (demo_pipeline.bat, option 1).
2. Biggest real gain: photograph and label 100 to 200 frames from the robot camera / a lab monitor (Roboflow; I pre-annotate with the current models so only corrections are needed) for fine-tuning A and B and an honest final test.
3. Digit reading on region_crops (seven-segment datasets in 03_model_C_digit_reading_PLANNED), then alert rules. Completes the actual product.
4. Retrain Model A with Cloudphysician added (fixes small-screen misses that break the chain).
5. Colab/Kaggle notebook for faster GPU training (offered, not yet requested).
