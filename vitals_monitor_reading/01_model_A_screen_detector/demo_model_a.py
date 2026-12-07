r"""Live demo of Model A (bedside-monitor screen detector).

Usage (normally started by demo_model_a.bat):
    python demo_model_a.py images  [folder_or_image]   # annotated results, one window per image
    python demo_model_a.py webcam                      # live camera
    python demo_model_a.py video   path\to\video.mp4   # video file
Add --noshow to skip windows and only save results, --weights FILE to use other weights.
Keys in a window: any key = next image, q or Esc = quit.
"""
import os, sys, glob, time

EXT = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


def find_weights(base):
    w = os.path.join(base, "model_a", "runs", "screen_v1", "weights", "best.pt")
    if os.path.isfile(w):
        return w
    cands = glob.glob(os.path.join(base, "model_a", "runs", "*", "weights", "best.pt"))
    if not cands:
        sys.exit("Could not find best.pt under model_a\\runs. Train the model first (run_model_a.bat).")
    return max(cands, key=os.path.getmtime)


def fit(img, max_h=900, max_w=1500):
    h, w = img.shape[:2]
    s = min(max_h / h, max_w / w, 1.0)
    if s < 1.0:
        import cv2
        img = cv2.resize(img, (int(w * s), int(h * s)))
    return img


def main():
    import cv2, torch
    from ultralytics import YOLO

    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    noshow = "--noshow" in sys.argv
    base = os.path.dirname(os.path.abspath(__file__))
    weights = find_weights(base)
    if "--weights" in sys.argv:
        weights = sys.argv[sys.argv.index("--weights") + 1]
        args = [a for a in args if a != weights]
    mode = args[0] if args else "images"
    rest = args[1] if len(args) > 1 else None

    device = 0 if torch.cuda.is_available() else "cpu"
    gpu = torch.cuda.get_device_name(0) if device == 0 else "CPU"
    model = YOLO(weights)
    sz = int((getattr(model, "overrides", {}) or {}).get("imgsz", 640))   # v1 was trained at 640, v2 at 960
    print(f"Model A weights: {weights}\nImage size: {sz}\nRunning on: {gpu}\n")
    conf = 0.25

    if mode == "images":
        src = rest or os.path.join(base, "demo_images")
        if os.path.isdir(src):
            files = sorted(f for f in glob.glob(os.path.join(src, "**", "*"), recursive=True) if f.lower().endswith(EXT))
        else:
            files = [src]
        if not files:
            sys.exit(f"No images found in {src}. Put some .jpg/.png monitor photos there.")
        out_dir = os.path.join(base, "demo_results")
        os.makedirs(out_dir, exist_ok=True)
        found = 0
        for i, f in enumerate(files, 1):
            t0 = time.time()
            r = model.predict(f, imgsz=sz, conf=conf, device=device, verbose=False)[0]
            ms = (time.time() - t0) * 1000
            n = len(r.boxes)
            found += 1 if n else 0
            if n:
                b = r.boxes[0]
                share = float(((b.xyxyn[0][2] - b.xyxyn[0][0]) * (b.xyxyn[0][3] - b.xyxyn[0][1])) * 100)
                msg = f"SCREEN FOUND  confidence {float(b.conf[0]):.2f}  covers {share:.0f}% of image"
            else:
                msg = "no screen found"
            print(f"[{i}/{len(files)}] {os.path.basename(f)[:50]:50s} {msg}  ({ms:.0f} ms)")
            img = r.plot()
            cv2.imwrite(os.path.join(out_dir, os.path.basename(f)), img)
            if not noshow:
                cv2.imshow("Model A - screen detector (any key = next, q = quit)", fit(img))
                k = cv2.waitKey(0) & 0xFF
                if k in (ord("q"), 27):
                    break
        cv2.destroyAllWindows()
        print(f"\nScreen found in {found} of {len(files)} images. Annotated copies saved in: {out_dir}")
        if not noshow and os.name == "nt":
            os.startfile(out_dir)
    elif mode in ("webcam", "video"):
        if mode == "webcam":
            cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) if os.name == "nt" else cv2.VideoCapture(0)
        else:
            if not rest:
                sys.exit("Give a video path: python demo_model_a.py video path\\to\\video.mp4")
            cap = cv2.VideoCapture(rest)
        if not cap.isOpened():
            sys.exit("Could not open the camera / video.")
        fps, last = 0.0, time.time()
        print("Live. Press q in the window to stop.")
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            r = model.predict(frame, imgsz=sz, conf=conf, device=device, verbose=False)[0]
            img = r.plot()
            now = time.time(); fps = 0.9 * fps + 0.1 / max(now - last, 1e-6); last = now
            cv2.putText(img, f"Model A | {gpu} | {fps:.0f} FPS | screens: {len(r.boxes)}", (10, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            cv2.imshow("Model A - live (q = quit)", fit(img))
            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                break
        cap.release(); cv2.destroyAllWindows()
    else:
        sys.exit("Mode must be images, webcam or video.")


if __name__ == "__main__":
    main()
