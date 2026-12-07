r"""Model B: bedside-monitor VITAL-REGION detector (YOLOv8n): finds the HR / BP / PULSE / RESP / SpO2 number boxes.
Run on your RTX 3050 laptop (normally started by run_model_b.bat):
    python train_model_b.py "D:\major project\datasets\monitor icu\model_b"
model_b = the unzipped model_b_dataset.zip (train, val, test, val_acrop, test_acrop, data.yaml)
"""
import sys, os


def write_yaml(path, root, val, test):
    posix = root.replace("\\", "/")
    with open(path, "w") as f:
        f.write(f'path: "{posix}"\ntrain: train/images\nval: {val}/images\ntest: {test}/images\n'
                'nc: 5\nnames:\n  0: BP\n  1: HR\n  2: PULSE\n  3: RESP\n  4: SPO2\n')


def main():
    import torch
    from ultralytics import YOLO

    if not torch.cuda.is_available():
        sys.exit("CUDA not available: install the CUDA build of PyTorch (run run_model_a.bat once first).")
    print("GPU:", torch.cuda.get_device_name(0))
    root = os.path.abspath(sys.argv[1])
    if not os.path.isdir(os.path.join(root, "train", "images")):
        sys.exit(f"Dataset not found at {root}")
    y_full = os.path.join(root, "data_local.yaml")          # val/test = whole photos
    y_crop = os.path.join(root, "data_local_acrop.yaml")    # val/test = Model-A crops (the real pipeline input)
    write_yaml(y_full, root, "val", "test")
    write_yaml(y_crop, root, "val_acrop", "test_acrop")

    model = YOLO("yolov8n.pt")
    model.train(
        data=y_full, imgsz=640, epochs=100, batch=16,        # batch=8 if CUDA out-of-memory
        device=0, workers=2, patience=30,
        fliplr=0.0,            # never mirror: digits and layouts are not symmetric
        close_mosaic=15,
        project=os.path.join(root, "runs"), name="vitals_v1",
    )
    best = os.path.join(root, "runs", "vitals_v1", "weights", "best.pt")
    m = YOLO(best)
    for title, yml, split in [
        ("VAL, whole photos (validation split, used to pick best epoch: optimistic)", y_full, "val"),
        ("TEST, whole photos (never used in training or selection)", y_full, "test"),
        ("VAL, Model-A crops (what the integrated pipeline feeds Model B)", y_crop, "val"),
        ("TEST, Model-A crops (pipeline condition, honest number)", y_crop, "test"),
    ]:
        print(f"\n=== {title} ===")
        m.val(data=yml, split=split, imgsz=640, plots=False)
    print("\nBest weights:", best)


if __name__ == "__main__":
    main()
