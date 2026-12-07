r"""Print a summary of every trained model in this project and how the pipeline uses them.

    python inspect_models.py          (or press F5 on "9. Inspect all trained models" in VS Code)

The .pt files are binary weights, so VS Code cannot show them as text. This script opens each one and prints
what it is: network size, classes, training settings, best validation scores and which one the pipeline uses.
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
MODELS = [
    ("Model A v1  screen detector", r"01_model_A_screen_detector\model_a\runs\screen_v1"),
    ("Model A v2  screen detector (DEFAULT)", r"01_model_A_screen_detector\v2_retrain\model_a2\runs\screen_v2"),
    ("Model B v1  vital regions, 5 classes", r"02_model_B_vital_regions\v1_yolov8n_5class\model_b\runs\vitals_v1"),
    ("Model B v2  vital regions, 4 classes (DEFAULT)", r"02_model_B_vital_regions\v2_yolov8s_4class\model_b2\runs\vitals_v2"),
]


def path(rel):
    return os.path.join(ROOT, *rel.split("\\"))


def best_row(run_dir):
    """Best epoch from results.csv: (epochs run, best epoch, mAP50, mAP50-95)."""
    f = os.path.join(run_dir, "results.csv")
    if not os.path.isfile(f):
        return None
    rows = [{k.strip(): v.strip() for k, v in r.items() if k} for r in csv.DictReader(open(f))]
    rows = [r for r in rows if r.get("metrics/mAP50-95(B)")]
    if not rows:
        return None
    # Ultralytics keeps the epoch with the best fitness = 0.1 * mAP50 + 0.9 * mAP50-95
    b = max(rows, key=lambda r: 0.1 * float(r["metrics/mAP50(B)"]) + 0.9 * float(r["metrics/mAP50-95(B)"]))
    return len(rows), int(float(b["epoch"])), float(b["metrics/mAP50(B)"]), float(b["metrics/mAP50-95(B)"])


def main():
    try:
        from ultralytics import YOLO
    except ImportError:
        sys.exit("Ultralytics is not installed in this Python. In VS Code pick the interpreter "
                 "00_shared_environment\\venv_yolo\\Scripts\\python.exe (bottom-right corner).")
    print(f"Project folder: {ROOT}\n")
    for name, rel in MODELS:
        run = path(rel)
        w = os.path.join(run, "weights", "best.pt")
        print("=" * 78)
        print(name)
        print(f"  weights : {os.path.relpath(w, ROOT)}")
        if not os.path.isfile(w):
            print("  NOT FOUND (not trained on this computer yet)\n")
            continue
        try:
            m = YOLO(w)
            ck = getattr(m, "ckpt", None) or {}
            ta = ck.get("train_args", {}) or {}
            params = sum(p.numel() for p in m.model.parameters())
            arch = re.split(r"[\\/]", str(ta.get("model", "?")))[-1]
            print(f"  file    : {os.path.getsize(w) / 1e6:.1f} MB, trained {str(ck.get('date', '?'))[:10]}")
            print(f"  network : {arch.replace('.pt', '')} (YOLOv8), {params / 1e6:.2f} M parameters")
            print(f"  classes : {', '.join(m.names[i] for i in sorted(m.names))}")
            print(f"  training: image size {ta.get('imgsz', '?')}, batch {ta.get('batch', '?')}, "
                  f"max epochs {ta.get('epochs', '?')}, patience {ta.get('patience', '?')}")
        except Exception as e:                                    # keep going if one file cannot be read
            print(f"  could not open the model: {e}")
        b = best_row(run)
        if b:
            print(f"  scores  : ran {b[0]} epochs, best epoch {b[1]}, validation mAP50 {b[2]:.3f}, mAP50-95 {b[3]:.3f}")
        print()

    print("=" * 78)
    print("Model C  reading the numbers (04_pipeline_A_plus_B\\vital_reader.py)")
    try:
        import easyocr
        print(f"  EasyOCR {easyocr.__version__} installed (pretrained, no training of our own)")
    except ImportError:
        print("  EasyOCR NOT installed yet: run 04_pipeline_A_plus_B\\install_reader.bat once")
    print()
    print("=" * 78)
    print("How the pipeline (04_pipeline_A_plus_B\\pipeline_ab.py) uses them")
    a2 = os.path.isfile(path(MODELS[1][1] + r"\weights\best.pt"))
    b2 = os.path.isfile(path(MODELS[3][1] + r"\weights\best.pt"))
    print(f"  1. Model A {'v2' if a2 else 'v1'} finds the monitor screen in the camera frame")
    print(f"  2. Model B {'v2' if b2 else 'v1'} finds HR, BP, SpO2, RESP on the screen crop AND the whole frame; "
          "the more convincing result is kept")
    print("  3. Model C reads the number in each box and rejects values that are not believable ('?')")
    print("  Run it: VS Code Run and Debug, '1. Whole system (A+B+C) on the demo photos'")


if __name__ == "__main__":
    main()
