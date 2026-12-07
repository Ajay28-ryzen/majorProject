MODEL B - vital-region detector (finds the number boxes on the monitor screen)
raw_dataset\vital values.v5i.yolov8.zip   original dataset (Roboflow, vadlas-workspace, CC BY 4.0), web/stock photos
v1_yolov8n_5class\   YOLOv8n, classes BP HR PULSE RESP SPO2. Small and fast (about 3 ms on the RTX 3050). Test mAP50 0.72.
v2_yolov8s_4class\   YOLOv8s, imgsz 800, classes BP HR RESP SPO2 (PULSE merged into HR), trained with blurry/dark copies. DEFAULT.
                     About 5x slower than v1, same accuracy on clean photos, clearly better on blurry/dark frames.
Both use the same train/val/test split (split by source image, near-duplicates merged). See each folder's README.
