r"""Model A v2: screen detector retrain (YOLOv8n, imgsz 960, zoom-out copies, more hospitals).
    python train_model_a2.py <model_a2 dataset folder> [--smoke]
--smoke = tiny CPU test of the whole script (not for real training)."""
import sys, os


def main():
    import torch
    from ultralytics import YOLO
    smoke = "--smoke" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = os.path.abspath(args[0])
    if not torch.cuda.is_available() and not smoke:
        sys.exit("CUDA not available: install the CUDA build of PyTorch.")
    here = os.path.dirname(os.path.abspath(__file__))
    posix = root.replace("\\", "/")
    local_yaml = os.path.join(root, "data_local.yaml")
    with open(local_yaml, "w") as f:
        f.write(f'path: "{posix}"\ntrain: train/images\nval: val/images\ntest: test_hospitals/images\nnc: 1\nnames:\n  0: screen\n')
    w0 = os.path.join(here, "..", "yolov8n.pt")
    model = YOLO(w0 if os.path.isfile(w0) else "yolov8n.pt")
    if smoke:
        model.train(data=local_yaml, imgsz=320, epochs=1, batch=4, device="cpu", workers=0, fraction=0.02,
                    project=os.path.join(root, "runs"), name="smoke", exist_ok=True, plots=False)
        return
    print("GPU:", torch.cuda.get_device_name(0))
    model.train(
        data=local_yaml, imgsz=960, epochs=60, batch=8,        # batch 8 at 960; use 4 if CUDA runs out of memory
        device=0, workers=2, patience=20,
        scale=0.7, degrees=3, hsv_v=0.5, close_mosaic=10,      # scale 0.7 = more zoom-out, so more small screens
        project=os.path.join(root, "runs"), name="screen_v2",
    )
    print("\nTraining finished. Now comparing v1 and v2 on screens neither has seen ...")


if __name__ == "__main__":
    main()
