# Model A (bedside monitor screen detector): status and results

Updated 19 Nov 2026. ROOT below = `D:\major project\vitals_monitor_reading\01_model_A_screen_detector\` (see PROJECT-CONTEXT-MASTER.md for the whole folder map). Model_A_Report.pdf covers v1 only; the Claude Docs technical report (link in the master doc) covers v1 and v2.

## v1 (trained 17 Nov 2026)
- Model: YOLOv8n fine-tuned from yolov8n.pt (COCO), one class `screen`, imgsz 640, 3.13 M params, 8.6 GFLOPs. Weights: `ROOT\model_a\runs\screen_v1\weights\best.pt` (6.2 MB).
- Report: `ROOT\reports\Model_A_Report.pdf` (regenerated 18 Nov with the new paths in its sections 11 and 12).
- Training data: ICU Monitors (kingaj, Roboflow, CC BY 4.0), zip in `ROOT\raw_datasets\`. Labels cleaned (screen class only, polygons converted to boxes, two whole monitors ccu2_mon-8 and ccu1_mon-3 held out). 942 train images (314 distinct frames x3 augmented), 37 val, 54 unseen-monitor test. External test set zip: `ROOT\external_test_set\Cloudphysician.v1i.yolov8.zip`.
- Run on Ajay's RTX 3050 Laptop GPU: 31 epochs (early stop, patience 20), batch 16, 371 s, best epoch 11. Python 3.11.9, torch 2.5.1+cu121, Ultralytics 8.4.215.
- Scripts in ROOT: build_model_a.py, train_model_a.py, run_model_a.bat (one-click train), demo_model_a.bat/.py + demo_images.zip (live demo). Logs and final-eval outputs: `ROOT\logs_and_eval_outputs\`.

### v1 results (Ultralytics, P / R / mAP50 / mAP50-95)
- Seen (val, 37): 0.999 / 0.974 / 0.975 / 0.967 (recall capped at 37/38 by one stray tiny label in val)
- Unseen monitors (54): 0.999 / 1.000 / 0.995 / 0.981
- External Cloudphysician, all new frames (1591, 409 frames identical to ICU Monitors removed): 0.882 / 0.839 / 0.924 / 0.772
- External, other hospitals only (486): 0.813 / 0.811 / 0.894 / 0.658
- An earlier external test on 200 frames was discarded: 42 frames overlapped with training data.

### Why v1 fails on other hospitals
- Small screens: found 46-70% when screen is under 14% of image area; 96-97% above. Training screens were never under 14%.
- Unfamiliar layout: Medica Siliguri 53% found (large coloured number tiles, model boxes one tile).
- Inference tricks (486 other-hospital frames, top box correct at IoU >= 0.5): 640 @0.25 85.2%, 640 @0.10 87.4%, 960 alone 80.9%, 1280 57.0%, 2x2 tiles 41.2%, 640 then 960 @0.15 retry 87.9%. At most +3 points.

## v2 (trained by Ajay 18 Nov 2026, about 23:00 IST)
- Kit: `ROOT\v2_retrain\` (run_model_a2.bat, build_model_a2.py, train_model_a2.py, evaluate_model_a2.py, README.txt). Weights: `ROOT\v2_retrain\model_a2\runs\screen_v2\weights\best.pt` (6.6 MB) = the DEFAULT Model A in pipeline_ab.py.
- Settings: YOLOv8n from yolov8n.pt, imgsz 960, batch 8, 60 epochs max, patience 20, scale 0.7, degrees 3, hsv_v 0.5, close_mosaic 10. Ran 59 epochs, best epoch 39, 0.6 h. Val (37) mAP50 0.975 / mAP50-95 0.924.
- CORRECTION (found 19 Nov while writing the report): the builder's label lookup broke on Windows paths and silently dropped ALL Cloudphysician frames. So v2 trained on the same 942 ICU Monitors images + 456 zoom-out copies (1398 train; val 37, test_unseen 54, test_hospitals 0). It never saw any Cloudphysician hospital, so all external tests are unseen for both v1 and v2. Ajay was told. Builder fixed (os.path label lookup; exits with an error if no Cloudphysician frames are added); the intended retrain with hospital frames has NOT been run (model_a2 must be moved aside first).
- evaluate_model_a2.py also crashed at the end of his run on the same path issue; fixed; the comparison was run in the cloud.

### v1 vs v2 (top box correct at conf 0.25, IoU >= 0.5)
| set | n | v1 correct / wrong / none | v2 correct / wrong / none |
|---|---|---|---|
| all 5 other hospitals | 486 | 85.2 / 7.4 / 7.4 | 88.5 / 4.1 / 7.4 |
| Kamalnayan Bajaj | 135 | 94.1 / 0.0 / 5.9 | 99.3 / 0.7 / 0.0 |
| SPS Ludhiana | 94 | 86.2 / 11.7 / 2.1 | 90.4 / 3.2 / 6.4 |
| HCG Nagpur | 139 | 94.2 / 1.4 / 4.3 | 93.5 / 1.4 / 5.0 |
| HCG Bhavnagar | 37 | 100 / 0 / 0 | 100 / 0 / 0 |
| Medica Siliguri | 81 | 46.9 / 28.4 / 24.7 | 54.3 / 17.3 / 28.4 |
| screens 10-14% of frame | 79 | 75.9 / 8.9 / 15.2 | 83.5 / 8.9 / 7.6 |
| 3 hospitals (Kamalnayan, Ludhiana, Bhavnagar) | 266 | 92.1 / 4.1 / 3.8 | 96.2 / 1.5 / 2.3 |
| small screens (<14%) from those + unseen monitors | 71 | 84.5 / 1.4 / 14.1 | 91.5 / 1.4 / 7.0 |
| 2 unseen ICU Monitors monitors | 54 | 100 | 100 |
- mAP50 / mAP50-95: unseen monitors v1 0.995/0.981, v2 0.995/0.923; 3 hospitals v1 0.949/0.688, v2 0.985/0.605; small v1 0.952/0.787, v2 0.950/0.722. v2's boxes are less tight (median IoU 0.81 vs 0.92 on the 3 hospitals); hospitals also label screens in different sizes (Bhavnagar, Ludhiana, Siliguri about 1.2-1.3x larger than v1's boxes).
- Demo photos: v1 finds 01-08 (09, 10 small screens missed; 11 Siliguri missed; 12 part-box). v2 finds 01-10; 11 and 12 not found (12 still gets all four vitals from the whole frame).

## Not yet done / next
- Full retrain WITH Cloudphysician frames using the fixed builder (ask Ajay first; move model_a2 aside).
- Photograph own robot-camera / lab-monitor images (150-300) for fine-tuning and honest testing.
- Webcam/video demo modes and speed at 960 on his GPU / a Pi untested.
