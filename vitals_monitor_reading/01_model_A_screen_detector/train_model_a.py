r"""Model A: bedside-monitor SCREEN detector (YOLOv8n). Run on your RTX 3050 laptop.

Setup (VS Code terminal, Python 3.10-3.12, ideally inside a venv):
    pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
    pip install ultralytics
    python -c "import torch; print(torch.cuda.is_available())"     # must print True

Run:
    python train_model_a.py "D:\major project\datasets\monitor icu\model_a"
(model_a = the unzipped model_a_dataset.zip: contains data.yaml, train, val, test_unseen)
"""
import sys, os


def main():
    import torch
    from ultralytics import YOLO

    if not torch.cuda.is_available():
        sys.exit("CUDA not available: install the CUDA build of PyTorch (see top of this file).")
    print("GPU:", torch.cuda.get_device_name(0))

    root = os.path.abspath(sys.argv[1])
    if not os.path.isdir(os.path.join(root, "train", "images")):
        sys.exit(f"Dataset not found at {root}")
    # write a data yaml for THIS machine (no yaml package needed)
    posix = root.replace("\\", "/")
    local_yaml = os.path.join(root, "data_local.yaml")
    with open(local_yaml, "w") as f:
        f.write(f'path: "{posix}"\ntrain: train/images\nval: val/images\ntest: test_unseen/images\n'
                'nc: 1\nnames:\n  0: screen\n')

    model = YOLO("yolov8n.pt")                 # downloads pretrained weights on first run
    model.train(
        data=local_yaml, imgsz=640, epochs=60, batch=16,   # use batch=8 if CUDA out-of-memory
        device=0, workers=2, patience=20,
        project=os.path.join(root, "runs"), name="screen_v1",
    )

    best = os.path.join(root, "runs", "screen_v1", "weights", "best.pt")
    m = YOLO(best)
    print("\n=== val split (same cameras/monitors as training: optimistic) ===")
    m.val(data=local_yaml, split="val")
    print("\n=== UNSEEN-MONITOR test (monitors never used in training: the honest number) ===")
    m.val(data=local_yaml, split="test")
    print("\nBest weights:", best)


if __name__ == "__main__":      # required on Windows when workers > 0
    main()
