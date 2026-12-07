r"""Print what is inside every trained model copy in this folder (classes, size, training image size).

Run from VS Code: F5 -> "Inspect all trained models", or:   python inspect_all_models.py
"""
import os

from ultralytics import YOLO

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = [
    ("01_vitals_screen_detector_A", "A_v1_yolov8n_640px.pt"),
    ("01_vitals_screen_detector_A", "A_v2_yolov8n_960px__DEFAULT.pt"),
    ("02_vitals_region_detector_B", "B_v1_yolov8n_5class.pt"),
    ("02_vitals_region_detector_B", "B_v2_yolov8s_4class__DEFAULT.pt"),
    ("04_corridor_obstacle_detector", "obstacle_v1_yolov8n.pt"),
]
for folder, fname in FILES:
    p = os.path.join(HERE, folder, fname)
    print("=" * 78)
    print(f"{folder}\\{fname}")
    if not os.path.isfile(p):
        print("  MISSING - run refresh_copies.bat")
        continue
    m = YOLO(p)
    ta = (m.ckpt or {}).get("train_args", {}) or {}
    params = sum(x.numel() for x in m.model.parameters())
    print(f"  file size      : {os.path.getsize(p) / 1e6:.1f} MB")
    print(f"  parameters     : {params / 1e6:.2f} million")
    print(f"  classes        : {list(m.names.values())}")
    print(f"  trained at     : {ta.get('imgsz', '?')} px, batch {ta.get('batch', '?')}, {ta.get('epochs', '?')} epochs max")
print("=" * 78)
print("Model C (reading the numbers) has no weights file: it uses EasyOCR inside vital_reader.py.")
