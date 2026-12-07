r"""Integrated pipeline: Model A (find the monitor screen) -> crop -> Model B (find HR / BP / PULSE / RESP / SpO2 regions).

    python pipeline_ab.py images [folder_or_image]    annotated results + region crops + results.json
    python pipeline_ab.py webcam                      live camera
    python pipeline_ab.py video path\to\video.mp4
Flags: --noshow (save only)  --a FILE  --b FILE (weights)  --confa 0.25  --confb 0.25
Outputs (images mode) go to pipeline_results\: annotated images, region_crops\<image>\<CLASS>.jpg (ready for digit reading), results.json
Keys in a window: any key = next, q / Esc = quit.
"""
import os, sys, glob, time, json

EXT = (".jpg", ".jpeg", ".png", ".bmp", ".webp")
COL = {"BP": (60, 60, 255), "HR": (60, 200, 60), "PULSE": (0, 165, 255), "RESP": (255, 140, 0), "SPO2": (220, 60, 220)}
PAD = 0.04      # same padding used when the Model B training crops were built


def find_w(base, model, run):
    p = os.path.join(base, model, "runs", run, "weights", "best.pt")
    if os.path.isfile(p):
        return p
    c = glob.glob(os.path.join(base, model, "runs", "*", "weights", "best.pt"))
    if not c:
        sys.exit(f"Could not find {model}\\runs\\...\\best.pt. Train it first.")
    return max(c, key=os.path.getmtime)


class Pipeline:
    def __init__(self, a_pt, b_pt, device, conf_a=0.25, conf_b=0.25):
        from ultralytics import YOLO
        self.A, self.B = YOLO(a_pt), YOLO(b_pt)
        self.dev, self.ca, self.cb = device, conf_a, conf_b
        self.szb = int((getattr(self.B, "overrides", {}) or {}).get("imgsz", 640))     # B v2 was trained at 800

    def run(self, img):
        """img: BGR numpy array. Returns dict with screen box, per-region detections (full-image coords), timings."""
        H, W = img.shape[:2]
        t0 = time.time()
        ra = self.A.predict(img, imgsz=640, conf=self.ca, device=self.dev, verbose=False)[0]
        t1 = time.time()
        screen, ox, oy, view, mode = None, 0, 0, img, "A->B (screen cropped)"
        if len(ra.boxes):
            k = int(ra.boxes.conf.argmax())
            x0, y0, x1, y1 = ra.boxes.xyxy[k].tolist()
            bw, bh = x1 - x0, y1 - y0
            x0, y0 = max(0, x0 - PAD * bw), max(0, y0 - PAD * bh)
            x1, y1 = min(W, x1 + PAD * bw), min(H, y1 + PAD * bh)
            screen = dict(box=[round(v, 1) for v in (x0, y0, x1, y1)], conf=round(float(ra.boxes.conf[k]), 3),
                          share_pct=round(100 * (x1 - x0) * (y1 - y0) / (W * H), 1))
            ox, oy, view = int(x0), int(y0), img[int(y0):int(y1), int(x0):int(x1)]
        else:
            mode = "A found no screen -> B on whole frame (fallback)"
        rb = self.B.predict(view, imgsz=self.szb, conf=self.cb, device=self.dev, verbose=False)[0]
        t2 = time.time()
        regs = []
        for b in rb.boxes:
            x0, y0, x1, y1 = b.xyxy[0].tolist()
            regs.append(dict(cls=rb.names[int(b.cls)], conf=round(float(b.conf), 3),
                             box=[round(x0 + ox, 1), round(y0 + oy, 1), round(x1 + ox, 1), round(y1 + oy, 1)]))
        regs.sort(key=lambda r: -r["conf"])
        best = {}                                  # best box per class = the value to read
        for r in regs:
            best.setdefault(r["cls"], r)
        return dict(mode=mode, screen=screen, regions=regs, best=best,
                    ms_A=round((t1 - t0) * 1000), ms_B=round((t2 - t1) * 1000))


def draw(img, res):
    import cv2
    out = img.copy()
    if res["screen"]:
        x0, y0, x1, y1 = map(int, res["screen"]["box"])
        cv2.rectangle(out, (x0, y0), (x1, y1), (255, 255, 0), 2)
        cv2.putText(out, f"screen {res['screen']['conf']:.2f}", (x0, max(14, y0 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 2)
    for r in res["regions"]:
        x0, y0, x1, y1 = map(int, r["box"])
        c = COL.get(r["cls"], (255, 255, 255))
        cv2.rectangle(out, (x0, y0), (x1, y1), c, 2)
        cv2.putText(out, f"{r['cls']} {r['conf']:.2f}", (x0, max(14, y0 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, c, 2)
    return out


def fit(img, max_h=900, max_w=1500):
    import cv2
    h, w = img.shape[:2]
    s = min(max_h / h, max_w / w, 1.0)
    return cv2.resize(img, (int(w * s), int(h * s))) if s < 1 else img


def main():
    import cv2, torch
    argv = sys.argv[1:]

    def opt(name, default=None):
        if name in argv:
            i = argv.index(name); v = argv[i + 1]; del argv[i:i + 2]; return v
        return default
    a_w, b_w = opt("--a"), opt("--b")
    ca, cb = float(opt("--confa", 0.25)), float(opt("--confb", 0.25))
    noshow = "--noshow" in argv
    args = [a for a in argv if not a.startswith("--")]
    base = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(base)                                   # ...\vitals_monitor_reading
    dir_a = os.path.join(root, "01_model_A_screen_detector")
    dir_b1 = os.path.join(root, "02_model_B_vital_regions", "v1_yolov8n_5class")
    dir_b2 = os.path.join(root, "02_model_B_vital_regions", "v2_yolov8s_4class")
    a_w = a_w or find_w(dir_a, "model_a", "screen_v1")
    p2 = os.path.join(dir_b2, "model_b2", "runs", "vitals_v2", "weights", "best.pt")    # v2 preferred when present
    b_w = b_w or (p2 if os.path.isfile(p2) else find_w(dir_b1, "model_b", "vitals_v1"))
    dev = 0 if torch.cuda.is_available() else "cpu"
    gpu = torch.cuda.get_device_name(0) if dev == 0 else "CPU"
    print(f"Model A: {a_w}\nModel B: {b_w}\nRunning on: {gpu}\n")
    P = Pipeline(a_w, b_w, dev, ca, cb)
    mode = args[0] if args else "images"
    rest = args[1] if len(args) > 1 else None

    if mode == "images":
        src = rest or os.path.join(base, "demo_images")
        files = sorted(f for f in glob.glob(os.path.join(src, "**", "*"), recursive=True) if f.lower().endswith(EXT)) if os.path.isdir(src) else [src]
        if not files:
            sys.exit(f"No images in {src}")
        out = os.path.join(base, "pipeline_results"); os.makedirs(out, exist_ok=True)
        allres = {}
        for i, f in enumerate(files, 1):
            img = cv2.imread(f)
            if img is None:
                continue
            res = P.run(img)
            allres[os.path.basename(f)] = res
            print(f"[{i}/{len(files)}] {os.path.basename(f)[:44]:44s} screen={'yes' if res['screen'] else 'NO '}  "
                  f"regions: {', '.join(sorted(res['best'])) or 'none'}  ({res['ms_A']}+{res['ms_B']} ms)")
            ann = draw(img, res)
            cv2.imwrite(os.path.join(out, os.path.basename(f)), ann)
            cdir = os.path.join(out, "region_crops", os.path.splitext(os.path.basename(f))[0])
            for cls, r in res["best"].items():                      # save the best crop per class for digit reading
                x0, y0, x1, y1 = map(int, r["box"])
                os.makedirs(cdir, exist_ok=True)
                cv2.imwrite(os.path.join(cdir, f"{cls}.jpg"), img[max(0, y0):y1, max(0, x0):x1])
            if not noshow:
                cv2.imshow("Model A + B pipeline (any key = next, q = quit)", fit(ann))
                if cv2.waitKey(0) & 0xFF in (ord("q"), 27):
                    break
        cv2.destroyAllWindows()
        json.dump(allres, open(os.path.join(out, "results.json"), "w"), indent=1)
        ok = sum(1 for r in allres.values() if r["screen"])
        full = sum(1 for r in allres.values() if {"HR", "BP", "SPO2", "RESP"} <= set(r["best"]))
        print(f"\nScreen found in {ok}/{len(allres)}; all four of HR, BP, SpO2, RESP located in {full}/{len(allres)}.")
        print(f"Saved to {out}  (annotated images, region_crops, results.json)")
        if not noshow and os.name == "nt":
            os.startfile(out)
    elif mode in ("webcam", "video"):
        cap = (cv2.VideoCapture(0, cv2.CAP_DSHOW) if os.name == "nt" else cv2.VideoCapture(0)) if mode == "webcam" else cv2.VideoCapture(rest or "")
        if not cap.isOpened():
            sys.exit("Could not open the camera / video.")
        fps, last = 0.0, time.time()
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            res = P.run(fr)
            ann = draw(fr, res)
            now = time.time(); fps = 0.9 * fps + 0.1 / max(now - last, 1e-6); last = now
            cv2.putText(ann, f"A+B | {gpu} | {fps:.0f} FPS | {res['mode'][:3]} | regions: {len(res['best'])}", (10, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.imshow("Model A + B live (q = quit)", fit(ann))
            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                break
        cap.release(); cv2.destroyAllWindows()
    else:
        sys.exit("Mode must be images, webcam or video.")


if __name__ == "__main__":
    main()
