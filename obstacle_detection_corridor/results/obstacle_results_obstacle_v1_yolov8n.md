# Obstacle detector results: obstacle_v1_yolov8n

Weights: D:\major project\obstacle_detection_corridor\runs\obstacle_v1_yolov8n\weights\best.pt
Classes: person, wheelchair, bed, iv_pole, chair, walker_crutch

## Public held-out test split (web/stock-style photos)

mAP50 0.861   mAP50-95 0.563   precision 0.908   recall 0.771

| class | precision | recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
| person | 0.794 | 0.827 | 0.874 | 0.521 |
| wheelchair | 0.927 | 0.779 | 0.908 | 0.631 |
| bed | 0.974 | 0.972 | 0.981 | 0.803 |
| iv_pole | 0.965 | 0.750 | 0.894 | 0.488 |
| chair | 0.855 | 0.423 | 0.550 | 0.197 |
| walker_crutch | 0.935 | 0.875 | 0.956 | 0.736 |

Operating point at conf 0.35, IoU 0.5 (411 images, 779 real obstacles)

| class | real | found (right class) | missed | false alarms | recall | precision | noticed (any class) |
|---|---|---|---|---|---|---|---|
| person | 154 | 132 | 22 | 54 | 85.7% | 71.0% | 86.4% |
| wheelchair | 196 | 162 | 34 | 28 | 82.7% | 85.3% | 83.7% |
| bed | 267 | 260 | 7 | 9 | 97.4% | 96.7% | 97.4% |
| iv_pole | 32 | 25 | 7 | 8 | 78.1% | 75.8% | 81.2% |
| chair | 14 | 6 | 8 | 3 | 42.9% | 66.7% | 42.9% |
| walker_crutch | 116 | 105 | 11 | 22 | 90.5% | 82.7% | 90.5% |
| ALL | 779 | 690 | 89 | 124 | 88.6% | 84.8% | 89.1% |

False alarms per image: 0.30

Recall by obstacle size (right class, IoU 0.5):
  large(>40%)          380 of 430  = 88.4%
  medium(15-40%)       296 of 325  = 91.1%
  small(<15% high)     14 of 24  = 58.3%

## test_own: no photos of your own corridor yet
These numbers are the ones that matter most; see README step 5.

## Speed (this laptop, not the Raspberry Pi)

- device 0, 640 px: 18 ms per image (55.5 FPS)
- device cpu, 416 px: 31 ms per image (32.4 FPS)
- device cpu, 320 px: 24 ms per image (42.0 FPS)

A Raspberry Pi 4 is several times slower than a laptop CPU. Measure on the Pi before relying on any FPS figure.
