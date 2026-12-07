r"""Build the Model A v2 dataset (screen detector retrain).

What is new compared with v1:
  1. Adds frames from the Cloudphysician set (5 other hospitals' CCTV cameras), minus 405 frames that are already in ICU Monitors.
  2. Whole hospitals are HELD OUT for an honest test: kamalnayanbajaj, spsludhiana, hcgbhavnagar  (test_hospitals).
  3. 'Zoom-out' copies: a shrunk picture pasted on a blurred background, so the model sees many SMALL screens
     (v1 missed 30-54% of screens that fill less than 14% of the frame because it never saw any).
  4. test_small = every held-out screen smaller than 14% of the frame (where v1 is weakest).

Usage: python build_model_a2.py <model_a folder (v1 dataset)> <Cloudphysician zip or folder> <output folder>
"""
import sys, os, glob, shutil, zipfile, random
import cv2, numpy as np

A_DIR, CLOUD, OUT = (os.path.abspath(p) for p in sys.argv[1:4])
TEST_HOSPITALS = {"kamalnayanbajaj", "spsludhiana", "hcgbhavnagar"}
KOLKATA_CAP = 400            # Kolkata CCTV frames are near-identical, so do not let them dominate
ZOOM_FRACTION = 0.5          # share of training images that also get a zoomed-out copy
random.seed(0); np.random.seed(0)


def src_id(fn): return fn.split(".rf.")[0]
def hospital(fn): return fn.split("_")[0]
def camera(fn): return "_".join(src_id(fn).split("_")[:3])


def label_of(img_path):
    """images/x.jpg -> labels/x.txt in the same split folder; works with Windows backslashes and mixed slashes."""
    return os.path.join(os.path.dirname(os.path.dirname(img_path)), "labels", os.path.splitext(os.path.basename(img_path))[0] + ".txt")


def read_boxes(label_path):
    """YOLO polygon or box lines -> list of (cx, cy, w, h) normalised."""
    out = []
    if not os.path.isfile(label_path):
        return out
    for l in open(label_path).read().splitlines():
        t = l.split()
        if len(t) < 5: continue
        v = list(map(float, t[1:]))
        if len(v) == 4: x, y, w, h = v
        else:
            xs, ys = v[0::2], v[1::2]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            x, y, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        if w > 0 and h > 0: out.append((x, y, w, h))
    return out


def put(split, img, boxes, name=None):
    os.makedirs(f"{OUT}/{split}/images", exist_ok=True); os.makedirs(f"{OUT}/{split}/labels", exist_ok=True)
    name = name or os.path.basename(img)
    stem = os.path.splitext(name)[0]
    if isinstance(img, str): shutil.copy(img, f"{OUT}/{split}/images/{stem}.jpg") if img.lower().endswith(".jpg") else cv2.imwrite(f"{OUT}/{split}/images/{stem}.jpg", cv2.imread(img))
    else: cv2.imwrite(f"{OUT}/{split}/images/{stem}.jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 93])
    open(f"{OUT}/{split}/labels/{stem}.txt", "w").write("\n".join(f"0 {x:.6f} {y:.6f} {w:.6f} {h:.6f}" for x, y, w, h in boxes) + "\n")


def zoom_out(path, boxes):
    """Shrink the picture to 35-65 % and paste it at a random place on a blurred, noisy copy of itself."""
    im = cv2.imread(path)
    if im is None: return None
    H, W = im.shape[:2]
    s = random.uniform(0.35, 0.65)
    bg = cv2.GaussianBlur(cv2.resize(cv2.resize(im, (16, 12), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 25)
    bg = np.clip(bg.astype(np.float32) + np.random.normal(0, 6, bg.shape), 0, 255).astype(np.uint8)
    w, h = int(W * s), int(H * s)
    x0, y0 = random.randint(0, W - w), random.randint(0, H - h)
    bg[y0:y0 + h, x0:x0 + w] = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    nb = [((x0 + x * w) / W, (y0 + y * h) / H, bw * s, bh * s) for x, y, bw, bh in boxes]
    return bg, nb


def main():
    if os.path.exists(OUT):
        sys.exit(f"{OUT} already exists. Delete it first if you want to rebuild.")
    os.makedirs(OUT)
    # ---- Cloudphysician
    cdir = CLOUD
    if CLOUD.lower().endswith(".zip"):
        cdir = os.path.join(OUT, "_cloud_tmp")
        print("Unzipping Cloudphysician ...")
        zipfile.ZipFile(CLOUD).extractall(cdir)
    cloud = []
    for s in ("train", "valid", "test"):
        cloud += sorted(glob.glob(f"{cdir}/{s}/images/*"))
    # ---- what ICU Monitors (v1 data) already contains
    v1 = {}
    for s in ("train", "val", "test_unseen"):
        v1[s] = sorted(glob.glob(f"{A_DIR}/{s}/images/*"))
    v1_src = {src_id(os.path.basename(f)) for s in v1 for f in v1[s]}
    seen, pool = set(), []
    dup = 0
    for f in cloud:
        sid = src_id(os.path.basename(f))
        if sid in v1_src: dup += 1; continue
        if sid in seen: continue
        seen.add(sid); pool.append(f)
    print(f"Cloudphysician: {len(cloud)} frames, {dup} already in ICU Monitors (skipped), {len(pool)} usable")

    counts = {}
    by_h = {}
    def add(split, img, boxes, name=None):
        put(split, img, boxes, name); counts[split] = counts.get(split, 0) + 1

    # ---- v1 data unchanged
    train_items = []
    for s_out, s_in in (("train", "train"), ("val", "val"), ("test_unseen", "test_unseen")):
        for f in v1[s_in]:
            b = read_boxes(label_of(f))
            if not b: continue
            add(s_out, f, b)
            if s_out == "train": train_items.append((f, b))
    # ---- Cloudphysician: held-out hospitals, validation cameras, training frames
    for f in pool: by_h.setdefault(hospital(os.path.basename(f)), []).append(f)
    for h, fs in sorted(by_h.items()):
        cams = sorted({camera(os.path.basename(f)) for f in fs})
        if h in TEST_HOSPITALS:
            for f in fs:
                b = read_boxes(label_of(f))
                if b: add("test_hospitals", f, b)
            continue
        val_cams = set(cams[::5]) if h == "medicakolkata" else {cams[-1]}
        fs_train = [f for f in fs if camera(os.path.basename(f)) not in val_cams]
        if h == "medicakolkata" and len(fs_train) > KOLKATA_CAP:
            step = len(fs_train) / KOLKATA_CAP
            fs_train = [fs_train[int(i * step)] for i in range(KOLKATA_CAP)]
        for f in fs:
            b = read_boxes(label_of(f))
            if not b: continue
            if camera(os.path.basename(f)) in val_cams: add("val", f, b)
            elif f in set(fs_train):
                add("train", f, b); train_items.append((f, b))
    # ---- zoom-out copies
    nz = 0
    for f, b in train_items:
        if random.random() < ZOOM_FRACTION:
            r = zoom_out(f, b)
            if r is None: continue
            add("train", r[0], r[1], name=os.path.splitext(os.path.basename(f))[0] + "_zo.jpg"); nz += 1
    # ---- test_small: held-out screens under 14 % of the frame
    for split in ("test_hospitals", "test_unseen"):
        for lab in sorted(glob.glob(f"{OUT}/{split}/labels/*.txt")):
            bx = read_boxes(lab)
            if bx and max(w * h for _, _, w, h in bx) < 0.14:
                stem = os.path.splitext(os.path.basename(lab))[0]
                os.makedirs(f"{OUT}/test_small/images", exist_ok=True); os.makedirs(f"{OUT}/test_small/labels", exist_ok=True)
                shutil.copy(f"{OUT}/{split}/images/{stem}.jpg", f"{OUT}/test_small/images/{stem}.jpg"); shutil.copy(lab, f"{OUT}/test_small/labels/{stem}.txt")
                counts["test_small"] = counts.get("test_small", 0) + 1
    if CLOUD.lower().endswith(".zip"):
        shutil.rmtree(cdir, ignore_errors=True)
    with open(f"{OUT}/data.yaml", "w") as f:
        f.write(f'path: "{OUT.replace(chr(92), "/")}"\ntrain: train/images\nval: val/images\ntest: test_hospitals/images\nnc: 1\nnames:\n  0: screen\n')
    if not counts.get("test_hospitals") or not any(h not in TEST_HOSPITALS for h in by_h):
        sys.exit("ERROR: no Cloudphysician frames were added (label files not found). Check the zip layout.")
    print("zoom-out copies added to train:", nz)
    print("images per split:", counts)
    # share of small screens in the training set
    sm = tot = 0
    for lab in glob.glob(f"{OUT}/train/labels/*.txt"):
        bx = read_boxes(lab)
        if bx: tot += 1; sm += max(w * h for _, _, w, h in bx) < 0.14
    print(f"training images whose screen is under 14% of the frame: {sm}/{tot} ({100 * sm / max(tot, 1):.0f}%)  (v1 data: ~0%)")


if __name__ == "__main__":
    main()
