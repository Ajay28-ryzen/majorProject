r"""Integrated pipeline: Model A (find the monitor screen) -> Model B (find the HR / BP / RESP / SpO2 regions)
-> Model C (read the number in each region with EasyOCR, then check it is a believable value).

    python pipeline_ab.py images [folder_or_image]    annotated results + region crops + results.json
    python pipeline_ab.py webcam [--cam 1]           live camera (s = save the current frame and readings, q = quit)
    python pipeline_ab.py video path\to\video.mp4
    python pipeline_ab.py snapshot [N] [--cam 1]      robot mode: grab N frames (default 15) from the camera, vote, save one result
Flags: --noshow (no windows; webcam/video then print readings until Ctrl+C)  --a FILE  --b FILE (weights)  --confa 0.25  --confb 0.25  --noretry (turn the screen retry pass off)  --fast (skip the crop-vs-whole check)
       --noread (locate the vitals only, do not read the numbers)  --minconf 0 (reject reads below this EasyOCR confidence; off by default)
Reading (Model C, vital_reader.py): needs EasyOCR (install_reader.bat). A number that is not believable for that vital
(SpO2 above 100, a decimal point in HR, BP with systolic below diastolic, ...) is REJECTED, shown as "?", never guessed.
Improvements over the first version: (1) uses Model A v2 (trained at 960 with small-screen examples) when present, and if
Model A v1 finds nothing it retries at a larger size; (2) Model B runs on the screen crop AND the whole frame and the more
convincing result is kept (never worse than whole frame; the crop alone lost badly on close-up photos); (3) in webcam/video/snapshot modes the last known screen box is reused
when a frame misses (the robot is standing still), and each vital region is the median over the last frames (voting).
Outputs (images mode) go to pipeline_results\: annotated images, region_crops\<image>\<CLASS>.jpg, results.json (with the values)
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
        self.retry, self.mem_frames, self.check_whole = True, 30, True
        self.reader = None                         # Model C (vital_reader.VitalReader), set in main() when EasyOCR is installed
        self.szb = int((getattr(self.B, "overrides", {}) or {}).get("imgsz", 640))     # B v2 was trained at 800
        self.sza = int((getattr(self.A, "overrides", {}) or {}).get("imgsz", 640))     # A v1 640, A v2 960

    def find_screen(self, img):
        """Model A cascade: at A's own training size @ conf_a, then (A v1 only, if nothing) 960 @ 0.15. Returns (xyxy, conf, how) or None."""
        r = self.A.predict(img, imgsz=self.sza, conf=self.ca, device=self.dev, verbose=False)[0]
        how = "A"
        if not len(r.boxes) and self.retry and self.sza < 960:
            r = self.A.predict(img, imgsz=960, conf=min(self.ca, 0.15), device=self.dev, verbose=False)[0]
            how = "A retry (960, conf 0.15)"
        if not len(r.boxes):
            return None
        k = int(r.boxes.conf.argmax())
        return r.boxes.xyxy[k].tolist(), float(r.boxes.conf[k]), how

    @staticmethod
    def _score(r):
        """How convincing a Model B result is: sum of the best confidence of each vital class found."""
        best = {}
        for b in r.boxes:
            best[int(b.cls)] = max(best.get(int(b.cls), 0.0), float(b.conf))
        return sum(best.values())

    def run(self, img, memory=None):
        """img: BGR numpy array. memory: optional list used by webcam/video modes to reuse the last screen box.
        Returns dict with screen box, per-region detections (full-image coords), timings."""
        H, W = img.shape[:2]
        t0 = time.time()
        found = self.find_screen(img)
        t1 = time.time()
        screen, ox, oy, view, mode = None, 0, 0, img, "A->B (screen cropped)"
        how = None
        if found is None and memory is not None and memory.get("box") is not None and memory["age"] < self.mem_frames:
            found = (memory["box"], memory["conf"], f"reused last screen box ({memory['age'] + 1} frames old)")
            memory["age"] += 1
        elif found is not None and memory is not None:
            memory.update(box=found[0], conf=found[1], age=0)
        if found is not None:
            (x0, y0, x1, y1), conf, how = found
            bw, bh = x1 - x0, y1 - y0
            x0, y0 = max(0, x0 - PAD * bw), max(0, y0 - PAD * bh)
            x1, y1 = min(W, x1 + PAD * bw), min(H, y1 + PAD * bh)
            screen = dict(box=[round(v, 1) for v in (x0, y0, x1, y1)], conf=round(conf, 3), how=how,
                          share_pct=round(100 * (x1 - x0) * (y1 - y0) / (W * H), 1))
            ox, oy, view = int(x0), int(y0), img[int(y0):int(y1), int(x0):int(x1)]
            if min(view.shape[:2]) < 8:            # a degenerate screen box would crash Model B: use the whole frame
                ox, oy, view, mode = 0, 0, img, "screen box too small -> B on whole frame"
        else:
            mode = "A found no screen -> B on whole frame (fallback)"
        rb = self.B.predict(view, imgsz=self.szb, conf=self.cb, device=self.dev, verbose=False)[0]
        if screen is not None and self.check_whole:   # double-check the crop against the whole frame, keep the more convincing result
            rw = self.B.predict(img, imgsz=self.szb, conf=self.cb, device=self.dev, verbose=False)[0]
            if self._score(rw) > self._score(rb):
                rb, ox, oy, mode = rw, 0, 0, "whole frame was more convincing than the screen crop -> B on whole frame"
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
        if self.reader is not None:                # Model C: read the number in each best box
            for cls, r in best.items():
                x0, y0, x1, y1 = map(int, r["box"])
                crop = img[max(0, y0):y1, max(0, x0):x1]
                rr = self.reader.read(crop, cls) if crop.size else {"value": None, "raw": ""}
                r["value"], r["raw"] = rr["value"], rr["raw"]
        t3 = time.time()
        return dict(mode=mode, screen=screen, regions=regs, best=best,
                    ms_A=round((t1 - t0) * 1000), ms_B=round((t2 - t1) * 1000), ms_C=round((t3 - t2) * 1000))


class Voter:
    """Keeps the last N frames and returns, per vital, the median box over the frames where it was seen.
    A vital counts only if it appeared in at least `min_frac` of the frames (kills one-frame false boxes)."""
    def __init__(self, n=10, min_frac=0.4):
        self.n, self.min_frac, self.hist = n, min_frac, []

    def add(self, res):
        self.hist = (self.hist + [res])[-self.n:]
        return self.vote()

    def vote(self):
        import numpy as np
        out = {}
        for cls in sorted({c for r in self.hist for c in r["best"]}):
            seen = [r["best"][cls] for r in self.hist if cls in r["best"]]
            if len(seen) >= max(1, self.min_frac * len(self.hist)):
                box = np.median(np.array([x["box"] for x in seen]), axis=0).round(1).tolist()
                out[cls] = dict(cls=cls, box=box, conf=round(float(np.mean([x["conf"] for x in seen])), 3),
                                seen=f"{len(seen)}/{len(self.hist)}")
                vals = [x.get("value") for x in seen if x.get("value")]          # the number: the most common reading,
                if vals:                                                          # only if it won more than half the reads
                    top = max(set(vals), key=vals.count)
                    if len(self.hist) == 1 or (vals.count(top) >= 2 and 2 * vals.count(top) > len(vals)):   # a tie = "?"
                        out[cls]["value"] = top
                    out[cls]["votes"] = f"{vals.count(top)}/{len(vals)}"
        return out


def draw(img, res, voted=None):
    import cv2
    out = img.copy()
    if res["screen"]:
        x0, y0, x1, y1 = map(int, res["screen"]["box"])
        cv2.rectangle(out, (x0, y0), (x1, y1), (255, 255, 0), 2)
        cv2.putText(out, f"screen {res['screen']['conf']:.2f}", (x0, max(14, y0 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 2)
    shown = list(voted.values()) if voted is not None else res["regions"]      # voted = stable boxes over recent frames
    for r in shown:
        x0, y0, x1, y1 = map(int, r["box"])
        c = COL.get(r["cls"], (255, 255, 255))
        cv2.rectangle(out, (x0, y0), (x1, y1), c, 2)
        tag = f"{r['cls']} {r['conf']:.2f}" + (f" {r['seen']}" if "seen" in r else "")
        if "value" in r or "raw" in r or "votes" in r:
            tag = f"{r['cls']} = {r.get('value') or '?'}" + (f" ({r['seen']})" if "seen" in r else "")
        cv2.putText(out, tag, (x0, max(14, y0 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, c, 2)
    read = {r["cls"]: r for r in shown if "value" in r or "raw" in r or "votes" in r}
    if read:                                       # values panel, top-left, readable even when boxes are small
        order = [c for c in ("HR", "SPO2", "BP", "RESP") if c in read]
        s = max(0.6, out.shape[1] / 1100)
        lh = int(30 * s)
        cv2.rectangle(out, (8, 34), (int(200 * s) + 8, 34 + lh * len(order) + 10), (20, 20, 20), -1)
        for i, c in enumerate(order):
            cv2.putText(out, f"{c} {read[c].get('value') or '?'}", (16, 34 + lh * (i + 1)), cv2.FONT_HERSHEY_SIMPLEX,
                        0.8 * s, COL.get(c, (255, 255, 255)), 2)
    return out


def values_text(best):
    """'HR 78, SPO2 98, BP 95/58, RESP ?' (? = located but not readable)."""
    order = ["HR", "SPO2", "BP", "RESP"]
    return ", ".join(f"{c} {best[c].get('value') or '?'}" for c in sorted(best, key=lambda c: order.index(c) if c in order else 9)) or "none"


def save_json(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f, indent=1)


def open_camera(cam):
    """Open camera number `cam` and ask for HD (small digits read much better than at 640x480)."""
    import cv2
    cap = cv2.VideoCapture(cam, cv2.CAP_DSHOW) if os.name == "nt" else cv2.VideoCapture(cam)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    return cap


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
            i = argv.index(name)
            if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
                sys.exit(f"{name} needs a value, for example: {name} 1")
            v = argv[i + 1]; del argv[i:i + 2]; return v
        return default
    a_w, b_w = opt("--a"), opt("--b")
    ca, cb = float(opt("--confa", 0.25)), float(opt("--confb", 0.25))
    minconf = float(opt("--minconf", 0.0))
    cam = int(opt("--cam", 0))                  # camera number: 0 = built-in laptop camera, 1 = a second / USB camera
    noshow = "--noshow" in argv
    noretry = "--noretry" in argv
    fast = "--fast" in argv                     # skip the crop-vs-whole check (half the Model B time, for a Raspberry Pi)
    noread = "--noread" in argv
    args = [a for a in argv if not a.startswith("--")]
    base = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(base)                                   # ...\vitals_monitor_reading
    dir_a = os.path.join(root, "01_model_A_screen_detector")
    dir_b1 = os.path.join(root, "02_model_B_vital_regions", "v1_yolov8n_5class")
    dir_b2 = os.path.join(root, "02_model_B_vital_regions", "v2_yolov8s_4class")
    pa2 = os.path.join(dir_a, "v2_retrain", "model_a2", "runs", "screen_v2", "weights", "best.pt")        # A v2 preferred when present
    a_w = a_w or (pa2 if os.path.isfile(pa2) else find_w(dir_a, "model_a", "screen_v1"))
    p2 = os.path.join(dir_b2, "model_b2", "runs", "vitals_v2", "weights", "best.pt")    # v2 preferred when present
    b_w = b_w or (p2 if os.path.isfile(p2) else find_w(dir_b1, "model_b", "vitals_v1"))
    dev = 0 if torch.cuda.is_available() else "cpu"
    gpu = torch.cuda.get_device_name(0) if dev == 0 else "CPU"
    print(f"Model A: {a_w}\nModel B: {b_w}\nRunning on: {gpu}\n")
    P = Pipeline(a_w, b_w, dev, ca, cb)
    P.retry = not noretry
    P.check_whole = not fast
    if not noread:
        try:
            sys.path.insert(0, base)
            from vital_reader import VitalReader
            P.reader = VitalReader("easyocr", min_conf=minconf)
            print("Model C: reading numbers with EasyOCR (first run downloads its model, about 100 MB)\n")
        except ImportError:
            print("Model C: EasyOCR is not installed, so numbers are NOT read. Run install_reader.bat once.\n")
    mode = args[0] if args else "images"
    rest = args[1] if len(args) > 1 else None

    if mode == "images":
        src = os.path.abspath(rest or os.path.join(base, "demo_images"))
        out = os.path.join(base, "pipeline_results")
        if not os.path.exists(src):
            sys.exit(f"Not found: {src}")
        if os.path.isdir(src):
            files = sorted(f for f in glob.glob(os.path.join(src, "**", "*"), recursive=True)
                           if f.lower().endswith(EXT) and not os.path.abspath(f).startswith(out + os.sep))   # never re-read our own outputs
        else:
            files = [src]
        if not files:
            sys.exit(f"No images in {src}")
        os.makedirs(out, exist_ok=True)
        allres = {}
        for i, f in enumerate(files, 1):
            img = cv2.imread(f)
            if img is None:
                print(f"[{i}/{len(files)}] could not open {f}, skipped")
                continue
            res = P.run(img)
            # name = path inside the folder, so two "img1.jpg" in different subfolders do not overwrite each other
            name = os.path.relpath(f, src).replace(os.sep, "__") if os.path.isdir(src) else os.path.basename(f)
            allres[name] = res
            print(f"[{i}/{len(files)}] {name[:44]:44s} screen={('yes' if res['screen']['how'] == 'A' else 'RETRY') if res['screen'] else 'NO '}  "
                  f"{'values' if P.reader else 'regions'}: {values_text(res['best']) if P.reader else ', '.join(sorted(res['best'])) or 'none'}  "
                  f"({res['ms_A']}+{res['ms_B']}+{res['ms_C']} ms)")
            ann = draw(img, res)
            cv2.imwrite(os.path.join(out, name), ann)
            cdir = os.path.join(out, "region_crops", os.path.splitext(name)[0])
            for old in glob.glob(os.path.join(cdir, "*.jpg")):     # crops from an earlier run must not linger
                os.remove(old)
            for cls, r in res["best"].items():                      # save the best crop per class for digit reading
                x0, y0, x1, y1 = map(int, r["box"])
                os.makedirs(cdir, exist_ok=True)
                cv2.imwrite(os.path.join(cdir, f"{cls}.jpg"), img[max(0, y0):y1, max(0, x0):x1])
            if not noshow:
                cv2.imshow("Model A + B pipeline (any key = next, q = quit)", fit(ann))
                if cv2.waitKey(0) & 0xFF in (ord("q"), 27):
                    break
        cv2.destroyAllWindows()
        save_json(allres, os.path.join(out, "results.json"))
        first = sum(1 for r in allres.values() if r["screen"] and r["screen"]["how"] == "A")
        retry = sum(1 for r in allres.values() if r["screen"] and r["screen"]["how"] != "A")
        full = sum(1 for r in allres.values() if {"HR", "BP", "SPO2", "RESP"} <= set(r["best"]))
        print(f"\nScreen found first try in {first}/{len(allres)}; by the retry pass in {retry} more (less reliable); "
              f"all four of HR, BP, SpO2, RESP located in {full}/{len(allres)}.")
        if P.reader:
            loc = sum(len(r["best"]) for r in allres.values())
            red = sum(1 for r in allres.values() for b in r["best"].values() if b.get("value"))
            print(f"Numbers read: {red} of {loc} located vitals ('?' = rejected as unreadable or not believable).")
        print(f"Saved to {out}  (annotated images, region_crops, results.json)")
        if not noshow and os.name == "nt":
            os.startfile(out)
    elif mode in ("webcam", "video"):
        if mode == "webcam":
            cap = open_camera(cam)
        else:
            cap = cv2.VideoCapture(rest or "")
        if not cap.isOpened():
            sys.exit("Could not open the camera / video." + (" Close other apps using the camera, or try --cam 1." if mode == "webcam" else ""))
        save_dir = os.path.join(base, "pipeline_results", "webcam_saves")
        print("Live view started. Hold a monitor (or a monitor photo on your phone) in front of the camera.")
        print("Press Ctrl+C to stop.\n" if noshow else "Keys in the video window:  s = save this frame and its readings,  q = quit\n")
        fps, last, last_txt = 0.0, time.time(), None
        mem, V = dict(box=None, conf=0, age=0), Voter(10)
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            res = P.run(fr, memory=mem)
            voted = V.add(res)
            ann = draw(fr, res, voted)
            now = time.time(); fps = 0.9 * fps + 0.1 / max(now - last, 1e-6); last = now
            how = (res["screen"] or {}).get("how", "no screen")
            cv2.putText(ann, f"{gpu} | {fps:.1f} FPS | screen: {how[:30]} | s = save, q = quit", (10, 26),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            if P.reader:                                 # print the readings in the terminal whenever they change
                txt = values_text(voted)
                if txt != last_txt:
                    print(f"[{time.strftime('%H:%M:%S')}] {txt}")
                    last_txt = txt
            if noshow:                                   # no window: just keep printing readings until Ctrl+C
                continue
            cv2.imshow("Vitals reader live (s = save, q = quit)", fit(ann))
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
            if key == ord("s"):
                os.makedirs(save_dir, exist_ok=True)
                stem = time.strftime("%Y%m%d_%H%M%S")
                cv2.imwrite(os.path.join(save_dir, f"{stem}_annotated.jpg"), ann)
                cv2.imwrite(os.path.join(save_dir, f"{stem}_camera.jpg"), fr)
                save_json(dict(time=stem, screen=res["screen"], vitals=voted), os.path.join(save_dir, f"{stem}.json"))
                print(f"Saved {stem} to {save_dir}")
        cap.release(); cv2.destroyAllWindows()
    elif mode == "snapshot":                      # robot mode: vote over N frames, save region crops + results.json
        n = int(rest) if rest and rest.isdigit() else 15
        cap = open_camera(cam)                   # was always camera 0 at low resolution, ignoring --cam
        if not cap.isOpened():
            sys.exit("Could not open the camera. Close other apps using the camera, or try --cam 1.")
        mem, V, last_fr, last_res = dict(box=None, conf=0, age=0), Voter(n), None, None
        for _ in range(5):
            cap.read()                           # let the camera auto-exposure settle
        for i in range(n):
            ok, fr = cap.read()
            if not ok:
                continue
            last_res, last_fr = P.run(fr, memory=mem), fr
            voted = V.add(last_res)
        cap.release()
        out = os.path.join(base, "pipeline_results", "snapshot"); os.makedirs(out, exist_ok=True)
        if last_fr is None:
            sys.exit("No frames captured.")
        cv2.imwrite(os.path.join(out, "snapshot.jpg"), draw(last_fr, last_res, voted))
        for cls, r in voted.items():
            x0, y0, x1, y1 = map(int, r["box"])
            cv2.imwrite(os.path.join(out, f"{cls}.jpg"), last_fr[max(0, y0):y1, max(0, x0):x1])
        save_json(dict(frames=n, screen=last_res["screen"], vitals=voted), os.path.join(out, "snapshot.json"))
        found = ", ".join(c + " (" + r["seen"] + ")" for c, r in voted.items()) or "nothing found"
        print(f"Voted over {n} frames: {found}")
        if P.reader:
            print(f"Values: {values_text(voted)}")
        print(f"Saved to {out}")
    else:
        sys.exit("Mode must be images, webcam, video or snapshot.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:                    # Ctrl+C (the way to stop webcam/video with --noshow)
        print("\nStopped.")
