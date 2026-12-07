MODEL A - screen detector (YOLOv8n, 1 class: screen)
Datasets used:
  raw_datasets\ICU Monitors.v1i.yolov8.zip           training data (Roboflow, kingaj, CC BY 4.0)
  external_test_set\Cloudphysician.v1i.yolov8.zip    external test data (Roboflow, CC BY 4.0), 409 frames overlap with training and were excluded
  model_a\ + model_a_dataset.zip                     the cleaned/prepared dataset (train 942, val 37, test_unseen 54) - built by build_model_a.py
Trained weights : model_a\runs\screen_v1\weights\best.pt   (training curves/settings in the same runs\screen_v1 folder)
Scripts         : build_model_a.py (cleaning), train_model_a.py + run_model_a.bat (one-click training), demo_model_a.py + demo_model_a.bat (live demo), demo_images
Report          : reports\Model_A_Report.pdf        Logs/eval outputs: logs_and_eval_outputs\
Results (mAP50): seen 0.975, unseen monitors 0.995, other hospitals 0.894 (the honest real-world number).
