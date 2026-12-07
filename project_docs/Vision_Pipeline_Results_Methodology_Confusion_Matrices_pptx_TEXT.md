NOTE: this is the TEXT EXTRACT of the project file "Vision_Pipeline_Results_Methodology_Confusion_Matrices.pptx". The project storage returned only the slide text (no layout, images or charts), so the original .pptx binary could not be copied. Download the original from the Claude project if you need the slides themselves.

## Slide 1

Department of Robotics and Artificial Intelligence

Autonomous Door-to-Door Patient Monitoring Robot
Vision Pipeline: Methodology, Training, Results and Confusion Matrices

Mohammed Shayiq  NNM23RI038

N Ajay G Kamath  NNM23RI039

Ehtesham Khan  NNM23RI022

Bryan Vincent  NNM23RI015

Project Guide: Dr. Veeresha R. K
Associate Professor, Dept. of Robotics and AI

## Slide 2

Contents

02

Department of Robotics and AI

01

Introduction and Problem

02

Overview and Design

03

Datasets and Splits

04

Training Method and Settings

05

Training Results

06

Model A: Results and Confusion

07

Model B: Results and Confusion

08

Model C: Results and Outcomes

09

Output Examples and Summary

10

Future Work and References

## Slide 3

Introduction

03

Department of Robotics and AI

Wards rely on manual rounds every 2 to 4 hours, with the fewest staff at night
A fixed camera in every room is costly and raises patient-privacy concerns
Many bedside monitors are standalone devices with no network output
Our robot patrols to each bed, stops, and reads the monitor screen with computer vision
Readings go to a nurse dashboard, which alerts staff to abnormal values

Project features

1

Vitals from the bedside monitor

Built

Vision models working

2

Sleeping-position detection

Planned

Dataset downloaded

3

Night vision without an IR camera

Planned

Not started

## Slide 4

Problem Statement

04

Department of Robotics and AI

Problem
A patient left alone overnight can fall or deteriorate unnoticed until the next round, and recording vitals by hand takes nurse time.

Who is affected
Patients in wards with low night-time staffing
Elderly and post-operative patients
Nurses doing purely observational rounds

Need for the project
Frequent checks without wearables or a human watching video
Reuse the monitors already at the bed
A low-cost platform a student team can build

Proposed solution
A patrol robot that stops at each bed, reads the bedside monitor with a three-model vision pipeline (screen detector, vital-region detector, number reader), checks every value for plausibility and sends it to a nurse dashboard.
Scope update since Phase 1: vitals reading added to position and fall detection.

## Slide 5

Methodology

05

Department of Robotics and AI

Robot and capture

Corridor patrol with ultrasonic + LiDAR
Stop at bed, pan-tilt aims camera
3 to 5 frames, fixed exposure

CAD done

Model A: screen

YOLOv8n at 960 px
Finds the monitor screen
Crops it with 4% margin

Trained

Model B: vitals

YOLOv8s at 800 px
Boxes for HR, SpO2, BP, RESP
Runs on crop and whole frame, keeps the better

Trained

Model C: reader

EasyOCR, no training
Range checks reject bad reads
Voting over several frames

Working

Alerts

Alert only on repeated abnormal values
Nurse dashboard + buzzer

Planned

Output per bed: HR 77 | SpO2 98 | BP 95/58 | RESP 18   (example format; a rejected value shows ? and is never guessed)

Data: ICU Monitors and vital-values sets (Roboflow) for training; Cloudphysician frames from 6 hospitals for testing on unseen sites.

## Slide 6

Design and Modelling

06

Department of Robotics and AI

Full robot: LiDAR, ultrasonic pair, mast

Front view

Side view: three decks

Camera head: pan-tilt, e-stop

22 modules added
369 solids, built from datasheet dimensions: Pi 4, motor drivers, buck converters, Nano, IMU, battery, buzzer, LEDs

Chassis: 3 decks (150 x 200 mm), 4 TT motors, 68 mm wheels
Compute: Raspberry Pi 4 on the middle deck
Sensing: YDLIDAR X4 and 2 ultrasonic sensors
Camera: 1080p USB camera on pan-tilt servos, 0.8 m mast
Power / safety: 18650 pack with BMS, buzzer, 3 LEDs, e-stop

## Slide 7

Datasets and Splits

7

Department of Robotics and AI

Dataset (source)
Used for
Split used
Notes
ICU Monitors v1
(Roboflow, CC BY 4.0)
Model A: train, val, test
Train 942 (314 frames x3 augmented), val 37, unseen-monitor test 54
Polygons converted to boxes; 2 whole monitors held out for the unseen test
Cloudphysician v1
(Roboflow, CC BY 4.0)
Model A: external test only
1,591 new frames; 486 from 5 hospitals never seen by A v1 or A v2
409 frames identical to ICU Monitors removed; 6 hospitals, label styles differ
vital values v5
(Roboflow, CC BY 4.0)
Model B: train, val, test
Re-split by source image 76/12/12 (317 sources). v1 train 1,037; v2 train 1,754; val 101; test 98
Mostly stock photos. Leak fixed; 717 blur/dark copies added for v2
Model A crops of the B photos
Model B: pipeline-condition test
Val 71, test 45
Tests B the way the pipeline feeds it
Seven-segment digit sets (2)
Not used
-
Bedside monitors use normal fonts, so OCR was chosen

Split rule: group by monitor, hospital or source photo, never by frame, so a test image cannot look like a training image. Two leaks were found and fixed on the way: 42 overlapping external frames in an early test, and near-duplicate source photos in Model B.

## Slide 8

Machine Learning Used

8

Department of Robotics and AI

Models A and B: object detection
Supervised deep learning with YOLOv8 (CNN backbone, feature-pyramid neck, anchor-free head)
Transfer learning: start from COCO weights, fine-tune on monitor images
Loss = 7.5 x CIoU box + 0.5 x class + 1.5 x DFL
Ultralytics 8.4.215, PyTorch 2.5.1 + CUDA 12.1, RTX 3050 Laptop GPU (4 GB)

Training recipe
Optimizer AdamW, 3 warm-up epochs, decay to lr x 0.01, mixed precision, EMA weights
Early stopping on fitness = 0.1 x mAP50 + 0.9 x mAP50-95
Best epoch is kept (best.pt), not the last one
Augmentation: mosaic, scale, small rotation, brightness; no flips for B (digits mirror)

Model C: reading the numbers, no training
EasyOCR 1.7.2: CRAFT text finder + CRNN recogniser (CTC). Crop enlarged to 64 px high, digits-only allow-list.
Rule layer: HR 20 to 250, SpO2 50 to 100, RESP 3 to 60, BP systolic above diastolic; anything doubtful is rejected and shown as ?
Chosen over RapidOCR and Tesseract after a 3-engine comparison on held-out crops

## Slide 9

Training Settings per Model

9

Department of Robotics and AI

Model
Network
Input
Batch
Epochs run (best)
Main augmentation
Train images
Time
A v1
YOLOv8n, 3.1 M
640
16
31 of 60 (11)
flip 0.5, scale 0.5
942
371 s
A v2
YOLOv8n, 3.1 M
960
8
59 of 60 (39)
scale 0.7, rot 3, bright 0.5, zoom-out copies
1,398
2,150 s
B v1
YOLOv8n, 5 classes
640
16
50 of 100 (20)
no flips, mosaic off last 15
1,037
683 s
B v2
YOLOv8s, 11.1 M, 4 classes
800
8
71 of 80 (46)
cosine LR, mixup 0.1, scale 0.6, rot 4, blur/dark copies
1,754
about 1,455 s
C
EasyOCR 1.7.2
64 px crop
-
no training
-
-
about 70 ms

AdamW

optimizer, lr 0.002 (A), 0.0011 and 0.00125 (B)

Seed 0

same split and seed for every run

3 / 4

classes in B v2: PULSE merged into HR

A v2 trained on the same ICU Monitors images as v1 plus zoom-out copies. A path bug dropped the hospital frames, so it never saw another hospital. The full retrain is pending.

## Slide 10

Training Results

10

Department of Robotics and AI

What the curves show
A learns fast: mAP50 0.975 by epoch 3 to 10
B overfits: training loss keeps falling while validation loss is lowest early (epoch 8 for B v2)
So early stopping and the best-epoch weights matter

Read with care: these are validation scores, used to pick the best epoch, so they are optimistic. B v1 is on 5 classes including weak PULSE, B v2 on 4 classes. The honest numbers are the held-out test sets on the next slides.

## Slide 11

Results: Model A

11

Department of Robotics and AI

88.5%

screen found correctly (v1: 85.2%)

4.1%

wrong boxes (v1: 7.4%)

10 / 12

demo photos found on first try

Note: v2 saw only ICU Monitors images (no hospital frames). Its boxes are slightly looser; the retrain with hospital frames is pending.

## Slide 12

Confusion Matrix: Model A

12

Department of Robotics and AI

A v1: 486 frames, 5 unseen hospitals

Predicted: screen
Predicted: no screen
Actual: screen
  (486)
421
  found
65
  missed
Actual: background
154
  false boxes
not counted

Precision 0.73    Recall 0.87

A v2: same 486 frames

Predicted: screen
Predicted: no screen
Actual: screen
  (486)
434
  found
52
  missed
Actual: background
57
  false boxes
not counted

Precision 0.88    Recall 0.89

154 to 57

false boxes, v1 to v2

0.658 / 0.575

mAP50-95, v1 / v2 (v2 boxes looser)

0.894 / 0.932

mAP50, v1 / v2

54 / 54

unseen-monitor frames found by both, 0 missed, 0 false

How counted: detections at confidence 0.25 (the pipeline setting), IoU 0.5. The matrix Ultralytics saves in each run uses confidence 0.001, so it counts almost every weak guess as a false box; these were re-run on the held-out sets.

## Slide 13

Results: Model B

13

Department of Robotics and AI

84.5%

vital region found (best box per vital, whole frame)

~5x

slower than v1; fast mode available

44-54%

if only the cropped screen is used

The pipeline runs B on the crop and on the whole frame and keeps the better result (85.4% on the stock-photo test set).

## Slide 14

Confusion Matrix: Model B v2

14

Department of Robotics and AI

Held-out test photos (98), confidence 0.25, one row per true vital-sign box

True vital
True boxes
Found correctly
Taken for another vital
Not found
Recall
Extra false boxes
BP
81
66
0
15
81%
9
HR
121
98
8
15
81%
14
RESP
68
48
12
8
71%
19
SPO2
88
79
2
7
90%
2
All
358
291
22
45
81%
44

Other test sets (B v2)

Set
Correct
Missed / confused
False
P / R
A-crops (118 boxes)
89
29
24
0.79 / 0.75
Blur/dark photos (358)
290
68
61
0.83 / 0.81

Why PULSE was merged into HR
B v1 on 32 true PULSE boxes: 12 found, 9 taken for HR or SpO2, 11 missed (mAP50 0.13 to 0.32).
In v2, PULSE is labelled HR.

Weak spot: RESP (12 of 68 taken for another vital, 19 false boxes). Of the 22 confusions, 20 are on HR and RESP. Test set is small (about 34 source photos), so per-class figures are noisy.

## Slide 15

Results: Model C

15

Department of Robotics and AI

95%

of held-out crops read correctly (114 / 120)

79%

of shown vitals right end to end (30 / 38, 12 demo frames)

Observations

End to end: 30 right, 4 wrong, 2 rejected, 2 not located
Wrong reads are believable (117/62 for 117/52), so alerts need the same abnormal value over several reads
Tiny CCTV-quality crops are the weak spot; robot-camera crops should be larger (untested)

## Slide 16

Outcome Matrix: Model C

16

Department of Robotics and AI

Held-out set: 120 crops

Crop type
Read right
Read wrong
Rejected (?)
Number visible
 (116)
112
0
4
No real reading
 (4)
n/a
2
2

Demo set (tuning): 37 crops

Crop type
Read right
Read wrong
Rejected (?)
Number visible
 (35)
32
2
1
No real reading
 (2)
n/a
0
2

For crops with no real reading, rejecting is the correct answer. Held-out: 114 of 120 correct (112 read + 2 rejected).

End to end on 12 demo frames (38 vitals shown on the monitors)

30

read right (79%)

4

read wrong

2

located, rejected

2

not located

Case
Vital
Read
Shown
Likely cause
case_01
HR
78
77
Model B boxed the small pulse-rate field
case_06
RESP
13
23
tiny CCTV crop
case_07
HR
73
75
digit changing during exposure
case_07
BP
117/62
117/52
tiny CCTV crop

Wrong reads look believable and confidence does not separate them, so alerts need the same abnormal value over several reads.

## Slide 17

Pipeline Output Examples

17

Department of Robotics and AI

Output per bed
values: HR 76 | SPO2 84 | BP 121/82 | RESP 18
Each frame shows the screen box, the vital boxes and the values panel. A rejected value prints ? and is never guessed.

## Slide 18

Results Summary

18

Department of Robotics and AI

Parameter

Value

Monitor screen found (A v2, 486 unseen-hospital frames)

88.5%

Wrong screen boxes (A v2)

4.1%

Vital region found, best box per vital (B v2)

84.5%

Held-out crops read correctly (Model C)

95% (114/120)

Shown vitals read right, end to end

79% (30/38)

Demo photos: screen found first try

10 of 12

Demo photos: all four vitals located

4 of 12

Reading time per crop (cloud CPU)

about 70 ms

Conclusion
The vision subsystem works on clear photos of bedside monitors.
Weak spots
About 1 in 10 shown vitals is misread on tiny CCTV crops
No robot-camera frames yet
Raspberry Pi speed untested

## Slide 19

Future Work

19

Department of Robotics and AI

Objective

Planned activity

Status

Obj. 4

Fabricate chassis, test turning with mast; check 10.2 mm clearance; ultrasonic / LiDAR navigation

Next phase

Obj. 5

Alert rules (repeat abnormal reads), buzzer, Wi-Fi nurse dashboard

Planned

Obj. 6

Train sleeping-position model (dataset downloaded); low-light tests

Planned

Vision

Collect 100 to 300 robot-camera frames, fine-tune A and B, retrain A with hospital frames, Pi speed test

Next phase

Timeline (from the Phase 1 schedule)

Nov to Dec 2026

SEE exams

Jan 2027

Model analysis

Feb 2027

Mock-ward testing

Mar 2027

Optimise, fewer false alerts

Apr 2027

Final report

## Slide 20

References

20

Department of Robotics and AI

[1]  Chau et al., “A hierarchical computer vision pipeline for physiological data extraction from bedside monitors,” arXiv:2511.23355, 2025.
[2]  Jeon et al., “ROMI: A real-time optical digit recognition embedded system for monitoring patients in intensive care units,” PMC9867275, 2023.
[3]  L. P. Moreira, “Automated medical device display reading using deep learning object detection,” arXiv:2210.01325, 2022.
[4]  Shenoy et al., “Utilizing smartphone-based machine learning in medical monitor data collection: Seven segment digit recognition,” arXiv:1807.04888, 2018.
[5]  C. Boonnag et al., “PACMAN: A framework for pulse oximeter digit detection and reading in a low-resource setting,” arXiv:2212.04964, 2022.
[6]  M. Pfyffer, J. Amrein, and T. Bürkle, “Development of an assistance robot for fall detection and reporting in healthcare,” Stud. Health Technol. Inform., 2025, PMID 40326648.
[7]  S. N. Moutsis et al., “Fall detection paradigm for embedded devices based on YOLOv8,” in Proc. IEEE IST, 2023.
[8]  N. Kalaivanan, S. A. Muthukumaraswamy, and G. Balasubramanian, “Autonomous multi-robot infrastructure for AI-enabled healthcare delivery and diagnostics,” arXiv:2509.26106, 2025.
[9]  Huang et al., “Mobile robotic platform for contactless vital sign monitoring,” Cyborg Bionic Syst., 2022, doi: 10.34133/2022/9780497.
[10]  Xi et al., “Image enhancement for remote photoplethysmography in a low-light environment,” arXiv:2303.09336, 2023.
[11]  G. Jocher et al., “Ultralytics YOLOv8,” software, 2023. [Online]. Available: https://github.com/ultralytics/ultralytics
[12]  JaidedAI, “EasyOCR,” software. [Online]. Available: https://github.com/JaidedAI/EasyOCR

## Slide 21

21

Thank You

Mohammed Shayiq   NNM23RI038
N Ajay G Kamath   NNM23RI039
Ehtesham Khan   NNM23RI022
Bryan Vincent   NNM23RI015

Department of Robotics and AI
