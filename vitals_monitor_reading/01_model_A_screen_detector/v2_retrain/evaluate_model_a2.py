r"""Compare Model A v1 and v2 on data neither model was trained on.
    python evaluate_model_a2.py <v1 best.pt> <v2 best.pt> <model_a2 dataset folder> [--smoke]
Sets: test_hospitals (3 hospitals never in training), test_small (screens under 14% of the frame), test_unseen (2 held-out monitors).
'correct' = the highest-confidence box at conf 0.25 overlaps a real screen (IoU >= 0.5), which is what the pipeline uses."""
import sys, os, glob


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1])); i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0


def main():
    from ultralytics import YOLO
    import torch
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    w1, w2, root = args[0], args[1], os.path.abspath(args[2])
    dev = 0 if torch.cuda.is_available() else "cpu"
    sets = [("test_hospitals", "3 unseen hospitals"), ("test_small", "small screens (<14% of frame)"), ("test_unseen", "2 unseen monitors")]
    print(f"{'set':32s} {'model':10s} {'images':>6s} {'correct':>8s} {'wrong':>6s} {'none':>6s}   mAP50  mAP50-95")
    for s, label in sets:
        imgs = sorted(glob.glob(os.path.join(root, s, "images", "*.jpg")))
        if not imgs: continue
        yml = os.path.join(root, f"eval_{s}.yaml")
        open(yml, "w").write(f'path: "{root.replace(chr(92), "/")}"\ntrain: {s}/images\nval: {s}/images\nnc: 1\nnames:\n  0: screen\n')
        for tag, w, sz in (("v1 (640)", w1, 640), ("v2 (960)", w2, 960)):
            m = YOLO(w); c = wr = no = 0
            for f in imgs:
                gt = []
                for l in open(os.path.join(root, s, "labels", os.path.splitext(os.path.basename(f))[0] + ".txt")):
                    t = l.split()
                    if len(t) == 5: x, y, ww, hh = map(float, t[1:]); gt.append((x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2))
                r = m.predict(f, imgsz=sz, conf=0.25, device=dev, verbose=False)[0]
                if not len(r.boxes): no += 1; continue
                b = r.boxes.xyxyn[int(r.boxes.conf.argmax())].tolist()
                if max((iou(b, g) for g in gt), default=0) >= 0.5: c += 1
                else: wr += 1
            v = m.val(data=yml, imgsz=sz, split="val", device=dev, verbose=False, plots=False)
            n = len(imgs)
            print(f"{label:32s} {tag:10s} {n:6d} {100 * c / n:7.1f}% {100 * wr / n:5.1f}% {100 * no / n:5.1f}%   {v.box.map50:.3f}  {v.box.map:.3f}", flush=True)
    print("\nRead this as: higher 'correct' and lower 'none' is better. 'wrong' = a box that is not the real screen.")


if __name__ == "__main__":
    main()
