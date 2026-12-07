# Training method (the ML used) and confusion matrices (20 Nov 2026)

Asked for by Ajay: the confusion matrices and everything about how the models were trained and what ML is used. Delivered as sections 7 and 8 of the Claude Docs report (https://claude.ai/artifact/E1D8Qtj17EJbZr5dE6FWVF; old sections 7-9 renumbered 9-11) and as a folder on his laptop: `D:\major project\vitals_monitor_reading\05_training_results_and_plots\` (README.txt, hyperparameters.csv, test_scores_and_confusion_counts.csv, test_sets\<model>_<set>\ plots, training_runs\<model>\ plots copied from the run folders). The zip it came from (training_results_and_plots.zip) is still in vitals_monitor_reading\ and can be deleted.

## ML used
- Models A and B: supervised deep-learning object detection, YOLOv8 CNN (CSPDarknet/C2f backbone + SPPF, PAN-FPN neck, anchor-free decoupled head, NMS), transfer learning from COCO weights, Ultralytics 8.4.215, PyTorch 2.5.1 + CUDA 12.1, RTX 3050 Laptop 4 GB.
- Loss: 7.5 x CIoU box + 0.5 x BCE class + 1.5 x DFL; task-aligned assigner.
- Optimizer: `optimizer=auto` -> AdamW in Ultralytics 8.4.215 because iterations = ceil(n_train / max(batch, nbs=64)) x epochs is under 10,000 (above it picks MuSGD); lr = 0.002 x 5 / (4 + nc): A 0.002, B v1 0.00111, B v2 0.00125 (B v2's args.yaml records AdamW explicitly because it was resumed). 3 warm-up epochs, decay to lrf 0.01 (linear; cosine for B v2), weight decay 0.0005 (B v2 0.001), AMP, EMA, seed 0. Early stopping on fitness 0.1 x mAP50 + 0.9 x mAP50-95.
- Model C: EasyOCR 1.7.2, no training: CRAFT (VGG16-BN + U-Net upsampling, 80 MB) + english_g2 recogniser (VGG features + 2 BiLSTM + CTC, 15 MB).
- Settings per model (args.yaml): A v1 640/b16/60ep/pat20, fliplr 0.5, scale 0.5; A v2 960/b8/60/20, scale 0.7, degrees 3, hsv_v 0.5; B v1 640/b16/100/30, fliplr 0, close_mosaic 15; B v2 800/b8/80/25, fliplr 0, degrees 4, scale 0.6, translate 0.12, mixup 0.1, hsv_v 0.55, cos_lr. Times: A v1 371 s, A v2 2150 s, B v1 683 s, B v2 not fully recorded (time column restarts after resume; 1455 s logged).

## IMPORTANT about Ultralytics confusion matrices
Ultralytics 8.4.215 builds the confusion matrix with conf = args.conf, which is 0.001 for validation, so the confusion_matrix.png saved in each training run counts nearly every weak guess as a false positive (B v2 validation: 395 false HR boxes on 101 images). For the report the matrices were re-run on the held-out test sets with conf=0.25 (pipeline operating point), keeping mAP from the standard conf-0.001 run.

## Test-set results (cloud CPU; within 0.01 of the laptop GPU numbers)
| set | mAP50 | mAP50-95 | at conf 0.25 |
|---|---|---|---|
| A v1, 486 unseen-hospital frames | 0.894 | 0.658 | TP 421, missed 65, false 154 (P 0.73 R 0.87) |
| A v2, same | 0.932 | 0.575 | TP 434, missed 52, false 57 (P 0.88 R 0.89) |
| A v1/v2, 54 unseen-monitor frames | 0.995 / 0.995 | 0.981 / 0.923 | 54/0/0 both |
| B v1, 98 test photos | 0.720 | 0.402 | PULSE: 12 of 32 found, 9 taken for HR/SpO2, 11 missed |
| B v1, 45 A-crops | 0.627 | 0.378 | |
| B v2, 98 test photos | 0.814 | 0.453 | TP 291, not found correctly 67, wrong boxes 66 (P 0.82 R 0.81) |
| B v2, 45 A-crops | 0.755 | 0.420 | TP 89, 29, 24 (P 0.79 R 0.75) |
| B v2, degraded photos | 0.807 | 0.430 | TP 290, 68, 61 (P 0.83 R 0.81) |
- B v2 per class on test photos at 0.25: BP 66 correct / 15 missed / 0 confused / 9 false; HR 98/15/8/14; RESP 48/8/12/19; SPO2 79/7/2/2. Class confusion 22 of 358 true boxes (mostly RESP); misses 45; false boxes 44.
- Model C outcome matrix: held-out 120: real reading -> 112 right, 0 wrong, 4 rejected; no real reading -> 2 wrong, 2 rejected. Demo 37 (tuning): real 32/2/1; no real 0 wrong/2 rejected.

## Training curves (results.csv)
- Best epochs: A v1 11 of 31 (val mAP50 0.975 / 0.967), A v2 39 of 59 (0.975 / 0.925), B v1 20 of 50 (0.723 / 0.415), B v2 46 of 71 (0.864 / 0.477).
- A learns fast (mAP50 0.975 by epoch 3-10; A v2 mAP50-95 0.865 at epoch 10 -> 0.925 at 39). B overfits: training loss keeps falling; validation box loss lowest early (B v1 1.37 at epoch 44 but 1.37-1.51 from epoch 20; B v2 lowest 1.43 at epoch 8, then 1.44-1.73), val DFL loss rises for B v2.
- Cloud working files: /home/claude/cm (cm_results.json conf 0.001, cm25_results.json conf 0.25, runs/, runs25/).
