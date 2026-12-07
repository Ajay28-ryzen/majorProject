r"""Try ANY of your trained models on a picture, a folder of pictures, a video or the webcam.

Run it from VS Code (press F5 and choose "Try one trained model") or from a terminal:

    python try_model.py A2                       Model A v2 on its demo photos
    python try_model.py B2 D:\photos\monitor.jpg Model B v2 on one picture
    python try_model.py OBS                      obstacle detector on 20 test photos
    python try_model.py OBS 0                    obstacle detector on the webcam (press q to quit)

Model keys:  A1  A2  B1  B2  OBS        (python try_model.py --list shows them)
Annotated pictures are saved in  trained_models\_try_output\<key>\  and the detections are printed.
Model C (reading the numbers) is not a weights file, so it is not here: use the full pipeline
(vitals_monitor_reading\04_pipeline_A_plus_B\demo_pipeline.bat).
"""
import argparse
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VITALS = os.path.join(ROOT, "vitals_monitor_reading")

MODELS = {
    "A1": ("01_vitals_screen_detector_A", "A_v1_yolov8n_640px.pt", 640, "Model A v1 - finds the monitor screen"),
    "A2": ("01_vitals_screen_detector_A", "A_v2_yolov8n_960px__DEFAULT.pt", 960, "Model A v2 - finds the monitor screen (default)"),
    "B1": ("02_vitals_region_detector_B", "B_v1_yolov8n_5class.pt", 640, "Model B v1 - HR/BP/PULSE/RESP/SpO2 boxes"),
    "B2": ("02_vitals_region_detector_B", "B_v2_yolov8s_4class__DEFAULT.pt", 800, "Model B v2 - HR/BP/RESP/SpO2 boxes (default)"),
    "OBS": ("04_corridor_obstacle_detector", "obstacle_v1_yolov8n.pt", 640, "Corridor obstacle detector"),
}
DEMO_SOURCES = {
    "A": os.path.join(VITALS, "04_pipeline_A_plus_B", "demo_images"),
    "B": os.path.join(VITALS, "04_pipeline_A_plus_B", "demo_images"),
    "OBS": os.path.join(ROOT, "obstacle_detection_corridor", "obstacle_dataset", "images", "test"),
}


def main():
    ap = argparse.ArgumentParser(description="Run one trained model on pictures / video / webcam.")
    ap.add_argument("model", nargs="?", help="A1, A2, B1, B2 or OBS")
    ap.add_argument("source", nargs="?", help="image, folder, video file, or 0 for the webcam (default: demo photos)")
    ap.add_argument("--conf", type=float, default=0.25, help="confidence threshold (default 0.25)")
    ap.add_argument("--list", action="store_true", help="list the models and exit")
    a = ap.parse_args()

    if a.list or not a.model:
        for k, (_, f, sz, desc) in MODELS.items():
            print(f"  {k:4s} {desc:52s} {f}")
        return
    key = a.model.upper()
    if key not in MODELS:
        sys.exit(f"Unknown model '{a.model}'. Choose one of: {', '.join(MODELS)}")
    folder, fname, imgsz, desc = MODELS[key]
    weights = os.path.join(HERE, folder, fname)
    if not os.path.isfile(weights):
        sys.exit(f"Weights not found: {weights}\nRun refresh_copies.bat to copy them again.")

    from ultralytics import YOLO  # imported late so --list works without the environment

    src = a.source or DEMO_SOURCES.get(key[0] if key[0] in "AB" else key)
    live = False
    if src is not None and src.isdigit():
        src, live = int(src), True
    elif os.path.isdir(src):
        files = sorted(f for f in glob.glob(os.path.join(src, "*")) if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp")))
        src = files[:20]
        if not src:
            sys.exit("No pictures found in that folder.")
    print(f"Model : {desc}\nFile  : {weights}\nInput : {src if not isinstance(src, list) else str(len(src)) + ' pictures (first 20)'}")

    model = YOLO(weights)
    out = os.path.join(HERE, "_try_output")
    results = model.predict(src, conf=a.conf, imgsz=imgsz, save=not live, show=live, stream=True,
                            project=out, name=key, exist_ok=True, verbose=False)
    n = 0
    for r in results:
        n += 1
        found = [f"{model.names[int(b.cls)]} {float(b.conf):.2f}" for b in r.boxes]
        print(f"{os.path.basename(r.path) if r.path else 'frame':45s} -> {', '.join(found) if found else 'nothing found'}")
    if not live:
        print(f"\nDone. {n} picture(s). Annotated copies are in:\n  {os.path.join(out, key)}")


if __name__ == "__main__":
    main()
