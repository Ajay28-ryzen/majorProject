r"""Model B v2: vital-region detector, stronger recipe. Run via run_model_b2.bat or:
    python train_model_b2.py "D:\major project\datasets\monitor icu\model_b2"
Changes vs v1: PULSE merged into HR (4 classes), CCTV-style degraded training copies, YOLOv8s at imgsz 800,
stronger augmentation + weight decay + cosine LR (v1 overfitted after epoch 20), results on 6 evaluation sets.
"""
import sys, os


def write_yaml(path, root, val, test):
    posix = root.replace("\\", "/")
    with open(path, "w") as f:
        f.write(f'path: "{posix}"\ntrain: train/images\nval: {val}/images\ntest: {test}/images\n'
                'nc: 4\nnames:\n  0: BP\n  1: HR\n  2: RESP\n  3: SPO2\n')


def main():
    import torch
    from ultralytics import YOLO
    if not torch.cuda.is_available():
        sys.exit("CUDA not available: run run_model_a.bat once first to set up the GPU environment.")
    print("GPU:", torch.cuda.get_device_name(0))
    root = os.path.abspath(sys.argv[1])
    if not os.path.isdir(os.path.join(root, "train", "images")):
        sys.exit(f"Dataset not found at {root}")
    batch = int(sys.argv[2]) if len(sys.argv) > 2 else 8          # use 4 if CUDA out-of-memory
    y = os.path.join(root, "data_local.yaml"); write_yaml(y, root, "val", "test")
    yc = os.path.join(root, "data_local_acrop.yaml"); write_yaml(yc, root, "val_acrop", "test_acrop")
    yd = os.path.join(root, "data_local_deg.yaml"); write_yaml(yd, root, "val", "test_deg")
    ydc = os.path.join(root, "data_local_acrop_deg.yaml"); write_yaml(ydc, root, "val_acrop", "test_acrop_deg")

    model = YOLO("yolov8s.pt")
    model.train(
        data=y, imgsz=800, epochs=80, batch=batch, device=0, workers=2, patience=25, cos_lr=True,
        fliplr=0.0, degrees=4, scale=0.6, translate=0.12, mixup=0.1, hsv_v=0.55, weight_decay=0.001,
        close_mosaic=10, project=os.path.join(root, "runs"), name="vitals_v2",
    )
    best = os.path.join(root, "runs", "vitals_v2", "weights", "best.pt")
    m = YOLO(best)
    for title, yml, split in [
        ("VAL, whole photos (used to pick best epoch: optimistic)", y, "val"),
        ("TEST, whole photos (never used)", y, "test"),
        ("TEST, Model-A crops (pipeline condition, honest number)", yc, "test"),
        ("TEST, whole photos, CCTV-degraded (blur/dark/low-res/JPEG)", yd, "test"),
        ("TEST, Model-A crops, CCTV-degraded", ydc, "test"),
    ]:
        print(f"\n=== {title} ===")
        m.val(data=yml, split=split, imgsz=800, plots=False)
    print("\nBest weights:", best)


if __name__ == "__main__":
    main()
