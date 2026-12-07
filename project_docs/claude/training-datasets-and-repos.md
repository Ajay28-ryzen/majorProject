# Training, Datasets and GitHub Projects

Prepared 17 Nov 2026. Builds on `claude/patient-robot-plan.md` (posture model, 2-day plan) and `claude/contactless-vitals-guide.md` (read the bedside monitor). Everything below comes from search results and listing pages. I have not downloaded, run or licence-checked any of it. Open each link and check licence, label quality and class names before relying on it.

## 1. What actually needs training

| Model | Train? | Why |
|---|---|---|
| Sleep posture + fall + empty bed (YOLOv8n) | Yes | Your classes are specific |
| Monitor screen detector + vital-region detector (YOLO nano) | Yes | Your monitors, your angles |
| Digit reader | Only if PaddleOCR is poor on seven-segment digits | Try PaddleOCR first; train a small YOLO digit model as the fallback |
| Validation rules, dashboard, alerts | No | Plain code |

## 2. How to train (same recipe for each YOLO model)

1. Collect images (public set + your own). Your own images of your own test display and bed are the most important part.
2. Label in Roboflow (free tier) or CVAT. Export in YOLOv8 format.
3. Colab or Kaggle free GPU. `pip install ultralytics`, then:
   `yolo detect train model=yolov8n.pt data=data.yaml imgsz=640 epochs=80 batch=16`
4. Check the confusion matrix and per-class precision/recall on images you did NOT train on (your own held-out set).
5. Export for the Pi: `yolo export model=best.pt format=onnx` (or `ncnn`). Measure FPS and latency on the Pi.
6. Keep a clean test split from the start. Never tune on it.

## 3. Datasets

### Monitor / vital-sign screens
- Roboflow, BP Monitor Reading (DataCluster Labs), listed as 3000+ images of home digital BP monitors and thermometers: https://universe.roboflow.com/datacluster-labs-agryi/bp-monitor-reading-medical-device-images
- Roboflow, ICU Monitors: https://universe.roboflow.com/kingaj/icu-monitors
- Roboflow, vital values (387 images): https://universe.roboflow.com/vadlas-workspace/vital-values
- Roboflow, ICU_Monitor_Detection (30 images, CC BY 4.0, too small to train alone): https://universe.roboflow.com/vadlas-workspace/icu_monitor_detection-quhjd
- Roboflow, Screen (sphygmomanometer): https://universe.roboflow.com/sphygmomanometer/screen-ak6g3
- Roboflow, Patient Monitoring System 3 (contents not checked): https://universe.roboflow.com/patient-monitoring-system/patient-monitoring-system-3
- Kaggle "ECG machine image dataset" (a listing page says it is sourced from Kaggle; find the Kaggle original): https://gts.ai/dataset-download/ecg-machine-image-dataset/
- Inter-IIT Vital Extraction Challenge data, as described in a team write-up: 2000 monitor segmentation images, 1000 classification images, 7000 unlabelled. I did not confirm that the data is publicly downloadable. Write-up: https://morancium.github.io/vital-extraction-challenge.html
- The Chau et al. paper (arXiv 2511.23355) used 6,498 images from open-source corpora plus ICU images from Vietnam. Check the paper for what is public.

### Seven-segment digits (for the digit reader)
- 7SegmentRecognition, v13 lists 5,238 train / 505 valid / 219 test: https://universe.roboflow.com/planeat-digital-scale/7segmentrecognition
- SevenSegmentDigitsRecognizer (2390 images): https://universe.roboflow.com/lcdclassifier/sevensegmentdigitsrecognizer
- Seven-Segment Digits: https://universe.roboflow.com/sevensegment-digits/seven-segment-digits
- 7-Segment Digit Detection: https://universe.roboflow.com/sathaporn-ruying-uojia/7-segment-digit-detection-ndvhl

### Sleep posture / fall / empty bed
- Roboflow sets and SLP dataset are in section 6, item 24 and 27 of `claude/patient-robot-plan.md`.
- Also: https://universe.roboflow.com/project-nmuo2/posture-classification-idrsg (CC BY 4.0, classification task)
- Public sets rarely match your camera height or blankets. Add your own 150-300 images per class.

Honest limit: public monitor sets are small, mixed in quality and cover few monitor models. Plan on photographing your own test display (200-400 images) and fine-tuning on it.

## 4. Similar projects on GitHub

Vitals reading
- COPS-IITBHU/Vital-Extraction-Challenge: YOLOv5-nano for vital regions, PaddleOCR for text, layout rules for post-processing; the README reports about 0.6-1.0 s per image on CPU. Closest to your vitals module. https://github.com/COPS-IITBHU/Vital-Extraction-Challenge
- Fall detection on embedded devices (YOLOv8): https://github.com/smoutsis/real_time_fall_detection
- Optional rPPG toolbox: https://github.com/ubicomplab/rPPG-Toolbox

Robot / hospital concept
- codingkabs/Hospital-Assistant-Robot (RoboKab): ROS robot that navigates to patient rooms, detects patients with YOLO, uses a state machine and reports back. Closest to your overall idea. https://github.com/codingkabs/Hospital-Assistant-Robot
- anubhavparas/nurse-bot: ROS (C++, MIT licence) mapping, navigation, planner for a hospital guide/delivery robot. https://github.com/anubhavparas/nurse-bot
- Patil-Vinay/Autonomous-Nursing-Robot: LIDAR-mapped ward with stored bed coordinates, pill delivery. https://github.com/Patil-Vinay/Autonomous-Nursing-Robot
- hassenbendouiss/ROS2-Nav2-build-a-Patrolling-Robot: https://github.com/hassenbendouiss/ROS2-Nav2-build-a-Patrolling-Robot
- ivogeorg/robot_patrol (ROS 2, TurtleBot3, simulation): https://github.com/ivogeorg/robot_patrol
- Open-RMF / RoMi-H (hospital robot fleet framework, ROS 2): https://github.com/osrf/rmf_core

Moving part (4WD, ultrasonic, Pi)
- SunFounder PiCar-4WD (Raspberry Pi 4, Python; obstacle avoidance, line following): https://docs.sunfounder.com/projects/picar-4wd/en/latest/index.html
- roniepatil/Autonomous-4WD-RoboCar (Pi, Arduino Nano, camera, ultrasonic, IMU): https://github.com/roniepatil/Autonomous-4WD-RoboCar
- Rajneesh04/Wall-follower (Arduino, three ultrasonic sensors): https://github.com/Rajneesh04/Wall-follower
- aaroncanillas/2wd-mobile-robot-obstacle-detection (C++, three ultrasonics, wall following): https://github.com/aaroncanillas/2wd-mobile-robot-obstacle-detection
- Corridor following with ultrasonic or LiDAR in ROS 2 (lab notes): https://robotics-but.github.io/BPC-PRP/2_labs/text/9_lab.html
- ROS 2 wall follower (laser-based): https://github.com/rfzeg/wall_follower_ros2

Suggested approach for the moving part (my suggestion, not from a source): keep it simple and cheap. Three ultrasonic sensors (front, left, right) with wall-following in plain Python or Arduino, plus a cheap way to know which door to stop at (for example a printed marker at each bed door read by the same camera). Nav2 needs a LiDAR, which adds cost and setup time you may not have before the exams.

## 5. Can it be done in one day?

- Training a nano YOLO model is hours, not days. The slow part is collecting, labelling and merging data.
- One day is realistic for a FIRST working version: posture model from public sets plus a small set of your own images, and a monitor/region detector on your own display photos.
- Not realistic in one day: a well-tested system. Digit reading, validation rules, Pi speed tests and the accuracy tables for the report are the second day (see the 2-day plan).
- Accuracy numbers only count when measured on your own held-out photos taken with the robot's camera at the real stop position.
