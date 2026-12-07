r"""Continue an interrupted Model B v2 training from its last saved epoch, then run the final evaluations.
    python resume_model_b2.py "D:\major project\datasets\monitor icu\model_b2"
(Normally started by resume_model_b2.bat. Only continues the SAME run: runs\vitals_v2\weights\last.pt)
"""
import sys, os


def main():
    import torch
    from ultralytics import YOLO
    from train_model_b2 import write_yaml
    if not torch.cuda.is_available():
        sys.exit("CUDA not available.")
    print("GPU:", torch.cuda.get_device_name(0))
    root = os.path.abspath(sys.argv[1])
    run = sys.argv[2] if len(sys.argv) > 2 else "vitals_v2"
    last = os.path.join(root, "runs", run, "weights", "last.pt")
    if not os.path.isfile(last):
        sys.exit(f"Could not find {last}")
    y = os.path.join(root, "data_local.yaml"); write_yaml(y, root, "val", "test")
    yc = os.path.join(root, "data_local_acrop.yaml"); write_yaml(yc, root, "val_acrop", "test_acrop")
    yd = os.path.join(root, "data_local_deg.yaml"); write_yaml(yd, root, "val", "test_deg")
    ydc = os.path.join(root, "data_local_acrop_deg.yaml"); write_yaml(ydc, root, "val_acrop", "test_acrop_deg")

    print("Resuming from", last)
    YOLO(last).train(resume=True)            # continues at the next epoch with the same settings

    best = os.path.join(root, "runs", run, "weights", "best.pt")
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
