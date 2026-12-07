CORRIDOR OBSTACLE DETECTOR  (camera on the robot mast)
=====================================================
Goal: tell WHAT is in the corridor, not only that something is there.
Classes: person, wheelchair, bed (hospital bed / stretcher), iv_pole, trolley (cart),
         chair, door, walker_crutch.  (Classes with too little data are dropped automatically
         and listed in dataset_report.txt.)

Division of work on the robot (decided with Ajay, 7 Dec 2026):
  * Navigation = lidar map + ROS 2 Nav2 (not a trained model). Lidar and the HC-SR04 sensors
    are what stop the robot hitting things.
  * This detector adds meaning: person/wheelchair -> slow down and give way, bed/trolley ->
    wait or go round, door -> a place the robot may stop at. It also sees what the lidar plane
    can miss (a table top, an IV pole's thin stem, glass).
  * Do NOT use the camera alone to avoid collisions.

STEP 1  Download datasets (free Roboflow account; on each page: Download Dataset ->
        Format "YOLOv8" -> download zip). Put the zips, unextracted, in  raw_datasets\ .
        List updated 7 Dec 2026 from search results. I have NOT downloaded these: check the
        class names, image count and licence on each page before you download.
   START WITH THESE (one per job):
   person + wheelchair + walker/crutches:
       https://universe.roboflow.com/mobilityaids/wheelchair-detection-hh3io   (8562 images, v3)
   hospital bed + IV stand + chair (CC BY 4.0):
       https://universe.roboflow.com/vagues-workspace/hospital-object-detection-03bkd
   hospital bed / stretcher + wheelchair:
       https://universe.roboflow.com/ai-estimation/dataset-camillas-triqu
   IV pole (342 images, CC BY 4.0):
       https://universe.roboflow.com/haystack-y09mr/iv-poles
   indoor obstacles: chair, desk, door, elevator, low obstacle, wall, person, stairs (CC BY 4.0):
       https://universe.roboflow.com/project-wcqez/indoor-obstacles
   chair + door + person (CC BY 4.0):
       https://universe.roboflow.com/6521nguyns-workspace/obstacle-detection-mugmu
   doors (1993 images):
       https://universe.roboflow.com/nathaly-espinoza/door-detection-zqt59
   OPTIONAL EXTRA:
       https://universe.roboflow.com/aiapplications/hospital_bed-qt6yg        (2004 images, beds)
       https://universe.roboflow.com/hospital-peeox/hospital-i5qoz            (hospital bed, infusion pole + equipment)
       https://universe.roboflow.com/inovive/obstacles-detection-cmobh        (3229 images, obstacles)
       https://universe.roboflow.com/projectbasi/door-z8aky-v5go7             (closed/open/semi-open door; all become "door")
   NOT ROBOFLOW (need your own conversion to YOLO format; ask Claude):
       MyNursingHome-derived detection set, real nursing-home photos (human, chair, door, table, sofa, basket bin):
       https://data.mendeley.com/datasets/nnph98d3kc
       HIOD hospital indoor dataset (4,417 images, 56 classes): described in a paper, no download link found.
   KNOWN GAP: trolleys found are shopping/airport trolleys, not hospital crash carts, so they look
   different. Photograph the carts in your own corridor instead (step 5).
   Start with 5 to 7 datasets. The builder caps each at 2500 images so one huge set does not drown the rest.
   Classes the builder does not use (wall, desk, table, ECG...) are dropped and listed in dataset_report.txt.

STEP 2  Double-click run_obstacle.bat.   It builds the dataset, shows the class mapping,
        waits 10 s, trains YOLOv8n (the size meant for the Raspberry Pi) and evaluates it.
        READ dataset_report.txt FIRST: it shows how each dataset's class names were mapped
        (rules at the top of build_obstacle_dataset.py) and the box counts per class.
        If a mapping is wrong, edit RULES, delete the folders  obstacle_dataset  and  _work ,
        and run again.

STEP 3  Look at results\obstacle_results_*.md.  What matters:
        - "missed" and "noticed (any class)" per class: a missed person is worse than a false alarm
        - recall by size: far-away (small) obstacles are the hard ones
        - false alarms per image: too many and the robot keeps stopping for nothing
        Numbers from the public test split come from web/stock-style photos. They tell you the
        model learned; they do NOT tell you how it behaves in YOUR corridor.

STEP 4  Optional: python train_obstacle.py --model s   (bigger, more accurate, too slow for the Pi)

STEP 5  The test that counts: your own corridor.
        a) Record 3-5 short videos (or 100-300 photos) with the robot camera at its real height:
           empty corridor, person walking, wheelchair, bed, cart, door open/closed, evening light.
        b) Drag the folder onto prelabel_frames.bat. It writes own_frames_prelabelled\ with
           guessed boxes.
        c) Correct the boxes in Roboflow / LabelImg / CVAT and export YOLOv8.
        d) Put the corrected images\, labels\, classes.txt in  own_frames_labelled\  .
        e) Move the folder  obstacle_dataset  aside, run run_obstacle.bat again (or evaluate_only.bat
           after rebuilding). These photos are used ONLY as test_own, never for training, so the
           score on them is honest.
        f) Optional  background_frames\ : photos of empty corridors, used as training negatives.
        Later, once you have more frames, a second fine-tune on part of them is the biggest
        accuracy gain; tell Claude and it will add that step.

Files
  build_obstacle_dataset.py  datasets -> one dataset, grouped splits, degraded copies
  train_obstacle.py          YOLOv8 fine-tune from COCO weights, 640 px
  evaluate_obstacle.py       mAP, miss/false-alarm table, size breakdown, speed, ONNX/NCNN export
  prelabel_frames.py         own photos/videos -> pre-labelled set to correct
  run_obstacle.bat / evaluate_only.bat / prelabel_frames.bat

Honest limits
  * Public datasets are web/stock photos, taken from other heights and rooms.
  * Pi speed is unmeasured. Use YOLOv8n; try ONNX or NCNN at 320-416 px and measure.
  * Monocular camera: it gives direction and rough size, not accurate distance. Distance comes
    from lidar.
