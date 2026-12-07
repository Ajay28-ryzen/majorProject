r"""
Build the corridor-obstacle dataset from Roboflow YOLOv8 exports.

Put every downloaded Roboflow zip (YOLOv8 format) into  raw_datasets\
Optional folders next to this script:
  own_frames_labelled\   images\ + labels\ + classes.txt  (YOUR corridor photos, corrected labels)
                         -> used ONLY as an extra test set (test_own), never for training
  background_frames\     plain photos of empty corridors/rooms (no obstacles) -> train as negatives

What it does (all printed at the end, also saved to dataset_report.txt):
  1. maps each dataset's own class names onto our unified classes (see RULES below)
  2. groups images by source photo AND by near-duplicate look (perceptual hash), so
     copies of the same photo never land in different splits (no leakage)
  3. splits by group: about 80 / 10 / 10 train / val / test
  4. adds degraded training copies (blur, noise, dark, low-res, JPEG) for the robot camera
  5. drops classes with too few training boxes (--min-train-boxes) instead of faking a score

ASCII only on purpose (Windows console).
"""
import os, sys, re, io, json, glob, shutil, random, zipfile, argparse, collections
import numpy as np
import cv2
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
IMG_EXT = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')

CLASSES = ['person', 'wheelchair', 'bed', 'iv_pole', 'trolley', 'chair', 'door', 'walker_crutch']

# First matching rule wins (order matters: wheelchair before chair, etc.).
# Matched against the dataset's class name in lower case, with separators turned into spaces,
# and again against the same name with spaces removed ("hospitalbed", "wheelchair").
RULES = [
    ('walker_crutch', r'crutch|walker|rollator|walking (stick|aid|frame)|\bcane\b'),
    ('wheelchair',    r'wheel ?chair|wheelchair'),
    ('iv_pole',       r'\biv\b|ivpole|ivstand|drip|infusion|saline'),
    ('trolley',       r'trolley|\bcarts?\b|crashcart|medical cart|medicine cart|drawer cart'),
    ('bed',           r'(?<![a-z])bed(?!side|room)|hospitalbed|stretcher|gurney|camilla'),
    ('door',          r'\bdoors?\b|doorway|door ?frame'),
    ('chair',         r'chair|stool'),
    ('person',        r'\bperson\b|\bpeople\b|pedestrian|\bhuman\b|\bpatient\b|\bnurse\b|\bdoctor\b|\bman\b|\bwoman\b|pusher|\bstaff\b'),
]


def norm(name):
    return re.sub(r'[^a-z0-9]+', ' ', str(name).lower()).strip()


def map_name(name):
    n = norm(name)
    j = n.replace(' ', '')
    for cls, rx in RULES:
        if re.search(rx, n) or re.search(rx, j):
            return cls
    return None


def strip_ext(fn):
    low = fn.lower()
    for e in IMG_EXT:
        if low.endswith(e):
            return fn[:-len(e)]
    return os.path.splitext(fn)[0]


def source_key(fn):
    base = strip_ext(fn)
    base = base.split('.rf.')[0]          # Roboflow: same source photo, different augmentation
    return base


def read_names(data_yaml):
    with open(data_yaml, 'r', encoding='utf-8', errors='ignore') as f:
        d = yaml.safe_load(f)
    names = d.get('names')
    if isinstance(names, dict):
        return [names[k] for k in sorted(names, key=lambda x: int(x))]
    return list(names)


def label_to_boxes(path):
    """YOLO txt -> list of (cls_index, cx, cy, w, h). Polygons (segmentation exports) become boxes."""
    out = []
    if not os.path.isfile(path):
        return out
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            p = line.split()
            if len(p) < 5:
                continue
            try:
                c = int(float(p[0]))
                v = [float(x) for x in p[1:]]
            except ValueError:
                continue
            if len(v) == 4:
                cx, cy, w, h = v
            else:
                xs, ys = v[0::2], v[1::2]
                if len(xs) < 3:
                    continue
                x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
                cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
            if w <= 0.004 or h <= 0.004:
                continue
            out.append((c, min(max(cx, 0), 1), min(max(cy, 0), 1), min(w, 1), min(h, 1)))
    return out


def dhash(path):
    im = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if im is None:
        return None
    s = cv2.resize(im, (9, 8), interpolation=cv2.INTER_AREA)
    bits = (s[:, 1:] > s[:, :-1]).flatten()
    v = 0
    for b in bits:
        v = (v << 1) | int(b)
    return v


class UF:
    def __init__(self):
        self.p = {}
    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def collect_dataset(root, ds_name, report):
    """Return records from one extracted Roboflow export."""
    yamls = glob.glob(os.path.join(root, '**', 'data.yaml'), recursive=True)
    if not yamls:
        print('  !! no data.yaml in', ds_name, '- skipped')
        return []
    base = os.path.dirname(sorted(yamls, key=len)[0])
    names = read_names(os.path.join(base, 'data.yaml'))
    cmap = {}
    print('  classes in', ds_name)
    for i, n in enumerate(names):
        cmap[i] = map_name(n)
        print('     %-28s -> %s' % (n, cmap[i] if cmap[i] else 'DROPPED'))
        report.append('%s | %s -> %s' % (ds_name, n, cmap[i] if cmap[i] else 'DROPPED'))
    recs = []
    for img in glob.glob(os.path.join(base, '**', '*'), recursive=True):
        if not img.lower().endswith(IMG_EXT):
            continue
        d = os.path.dirname(img)
        if os.path.basename(d) != 'images':
            continue
        lab = os.path.join(os.path.dirname(d), 'labels', strip_ext(os.path.basename(img)) + '.txt')
        raw = label_to_boxes(lab)
        boxes = [(CLASSES.index(cmap[b[0]]),) + b[1:] for b in raw if cmap.get(b[0])]
        if raw and not boxes:
            continue            # only has objects we do not use -> would teach "unlabelled object = background"
        recs.append(dict(path=img, ds=ds_name, key=ds_name + '|' + source_key(os.path.basename(img)),
                         boxes=boxes, name=os.path.basename(img)))
    return recs


def degrade(img, rng):
    h, w = img.shape[:2]
    kind = rng.choice(['motion', 'noise', 'dark', 'lowres', 'jpeg'])
    out = img.copy()
    if kind == 'motion':
        k = rng.choice([7, 11, 15])
        ker = np.zeros((k, k), np.float32)
        ang = rng.uniform(0, 180)
        c = (k - 1) / 2
        dx, dy = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        cv2.line(ker, (int(round(c - dx * c)), int(round(c - dy * c))),
                 (int(round(c + dx * c)), int(round(c + dy * c))), 1.0, 1)
        ker /= max(ker.sum(), 1e-6)
        out = cv2.filter2D(out, -1, ker)
    elif kind == 'noise':
        out = np.clip(out.astype(np.float32) + np.random.RandomState(rng.randint(0, 1 << 30)).normal(0, rng.uniform(8, 22), out.shape), 0, 255).astype(np.uint8)
    elif kind == 'dark':
        g = rng.uniform(1.8, 3.0)
        out = (255.0 * (out.astype(np.float32) / 255.0) ** g * rng.uniform(0.6, 1.0)).astype(np.uint8)
        out = np.clip(out.astype(np.float32) + np.random.RandomState(rng.randint(0, 1 << 30)).normal(0, 6, out.shape), 0, 255).astype(np.uint8)
    elif kind == 'lowres':
        f = rng.uniform(0.3, 0.5)
        out = cv2.resize(cv2.resize(out, (max(8, int(w * f)), max(8, int(h * f))), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_LINEAR)
    else:
        ok, enc = cv2.imencode('.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, rng.randint(15, 35)])
        out = cv2.imdecode(enc, cv2.IMREAD_COLOR)
    return out


def write_label(path, boxes):
    with open(path, 'w') as f:
        for c, cx, cy, w, h in boxes:
            f.write('%d %.6f %.6f %.6f %.6f\n' % (c, cx, cy, w, h))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--max-per-dataset', type=int, default=2500, help='cap images taken from one dataset (after grouping)')
    ap.add_argument('--max-per-group', type=int, default=2, help='keep at most this many augmented copies of one source photo')
    ap.add_argument('--min-train-boxes', type=int, default=80, help='drop classes with fewer training boxes than this')
    ap.add_argument('--degrade-frac', type=float, default=0.30, help='fraction of training images that also get one degraded copy (0 = off)')
    ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()

    rng = random.Random(a.seed)
    raw_dir = os.path.join(HERE, 'raw_datasets')
    out_dir = os.path.join(HERE, 'obstacle_dataset')
    work = os.path.join(HERE, '_work')
    if os.path.exists(os.path.join(out_dir, 'data.yaml')):
        print('obstacle_dataset already exists. Move or rename it first to rebuild.')
        sys.exit(1)
    if not os.path.isdir(raw_dir):
        print('Missing folder:', raw_dir); sys.exit(1)

    report = []
    sources = []
    for z in sorted(glob.glob(os.path.join(raw_dir, '*.zip'))):
        name = re.sub(r'[^A-Za-z0-9]+', '_', os.path.splitext(os.path.basename(z))[0])[:40]
        dst = os.path.join(work, name)
        if not os.path.isdir(dst):
            print('Unzipping', os.path.basename(z))
            with zipfile.ZipFile(z) as zf:
                zf.extractall(dst)
        sources.append((name, dst))
    for d in sorted(glob.glob(os.path.join(raw_dir, '*'))):
        if os.path.isdir(d):
            sources.append((re.sub(r'[^A-Za-z0-9]+', '_', os.path.basename(d))[:40], d))
    if not sources:
        print('No datasets found in raw_datasets\\ . See README.txt for what to download.'); sys.exit(1)

    recs = []
    for name, root in sources:
        print('Reading', name)
        r = collect_dataset(root, name, report)
        # cap: whole groups only
        groups = collections.defaultdict(list)
        for x in r:
            groups[x['key']].append(x)
        keys = list(groups); rng.shuffle(keys)
        kept, n = [], 0
        for k in keys:
            g = groups[k][:a.max_per_group]
            if n + len(g) > a.max_per_dataset:
                continue
            kept.extend(g); n += len(g)
        print('  %s: %d usable images (%d kept after caps)' % (name, len(r), len(kept)))
        recs.extend(kept)
    if not recs:
        print('No usable images. Check the class mapping above (RULES in this script).'); sys.exit(1)

    # near-duplicate grouping across everything
    print('Hashing %d images for near-duplicate grouping...' % len(recs))
    uf = UF()
    hashes = []
    for i, x in enumerate(recs):
        uf.find(x['key'])
        h = dhash(x['path'])
        hashes.append(h)
    bands = [collections.defaultdict(list) for _ in range(5)]
    cuts = [(0, 13), (13, 26), (26, 39), (39, 52), (52, 64)]
    merged = 0
    for i, h in enumerate(hashes):
        if h is None:
            continue
        for b, (lo, hi) in enumerate(cuts):
            key = (h >> lo) & ((1 << (hi - lo)) - 1)
            for j in bands[b][key]:
                if bin(h ^ hashes[j]).count('1') <= 4 and uf.find(recs[i]['key']) != uf.find(recs[j]['key']):
                    uf.union(recs[i]['key'], recs[j]['key']); merged += 1
            bands[b][key].append(i)
    print('  merged %d near-duplicate group pairs' % merged)
    for x in recs:
        x['group'] = uf.find(x['key'])

    # split by group (rare classes get their share of val/test too)
    groups = collections.defaultdict(list)
    for x in recs:
        groups[x['group']].append(x)
    cls_count = collections.Counter(c for x in recs for c, *_ in x['boxes'])
    order = sorted(groups, key=lambda g: min([cls_count[c] for x in groups[g] for c, *_ in x['boxes']] or [10 ** 9]))
    split_of = {}
    seen = collections.defaultdict(lambda: collections.Counter())  # split -> class -> boxes
    total_boxes = cls_count
    for g in order:
        cl = collections.Counter(c for x in groups[g] for c, *_ in x['boxes'])
        r = rng.random()
        s = 'train'
        if r < 0.10: s = 'val'
        elif r < 0.20: s = 'test'
        # nudge: if the chosen split is already above its share for a class in this group, go to train
        for c, n in cl.items():
            if s != 'train' and seen[s][c] + n > 0.13 * total_boxes[c] + 3:
                s = 'train'
        for c, n in cl.items():
            seen[s][c] += n
        split_of[g] = s
    for x in recs:
        x['split'] = split_of[x['group']]

    # drop classes that are too thin
    tr_boxes = collections.Counter(c for x in recs if x['split'] == 'train' for c, *_ in x['boxes'])
    dropped = [i for i in range(len(CLASSES)) if tr_boxes[i] < a.min_train_boxes]
    keep_cls = [i for i in range(len(CLASSES)) if i not in dropped]
    if not keep_cls:
        print('No class has enough training boxes.'); sys.exit(1)
    remap = {old: new for new, old in enumerate(keep_cls)}
    names_final = [CLASSES[i] for i in keep_cls]
    new_recs = []
    for x in recs:
        had = bool(x['boxes'])
        bx = [(remap[c],) + tuple(b) for c, *b in x['boxes'] if c in remap]
        if had and not bx:
            continue
        x['boxes'] = bx
        new_recs.append(x)
    recs = new_recs

    # optional: background frames (train negatives) and own labelled frames (test_own)
    bg_files = [f for f in glob.glob(os.path.join(HERE, 'background_frames', '*')) if f.lower().endswith(IMG_EXT)]
    own_dir = os.path.join(HERE, 'own_frames_labelled')
    own = []
    if os.path.isdir(os.path.join(own_dir, 'images')):
        cl_txt = os.path.join(own_dir, 'classes.txt')
        if os.path.isfile(cl_txt):
            own_names = [l.strip() for l in open(cl_txt, encoding='utf-8') if l.strip()]
            m = {i: remap[CLASSES.index(n)] for i, n in enumerate(own_names) if n in CLASSES and CLASSES.index(n) in remap}
        else:
            print('!! own_frames_labelled has no classes.txt - assuming the unified class order:', CLASSES)
            m = {i: remap[i] for i in remap}
        for img in glob.glob(os.path.join(own_dir, 'images', '*')):
            if img.lower().endswith(IMG_EXT):
                lab = os.path.join(own_dir, 'labels', strip_ext(os.path.basename(img)) + '.txt')
                bx = [(m[c],) + b[1:] for b in label_to_boxes(lab) for c in [b[0]] if c in m]
                own.append(dict(path=img, boxes=bx, name='own__' + os.path.basename(img)))

    for s in ['train', 'val', 'test', 'test_own']:
        os.makedirs(os.path.join(out_dir, 'images', s), exist_ok=True)
        os.makedirs(os.path.join(out_dir, 'labels', s), exist_ok=True)

    def put(x, split, tag=''):
        stem = re.sub(r'[^A-Za-z0-9_.-]+', '_', strip_ext(x['name']))[:90]
        if 'ds' in x:
            stem = x['ds'][:20] + '__' + stem
        stem += tag
        dst = os.path.join(out_dir, 'images', split, stem + '.jpg')
        im = cv2.imread(x['path'])
        if im is None:
            return None
        if tag:
            im = x['_degraded']
        cv2.imwrite(dst, im, [cv2.IMWRITE_JPEG_QUALITY, 92])
        write_label(os.path.join(out_dir, 'labels', split, stem + '.txt'), x['boxes'])
        return dst

    n_deg = 0
    for x in recs:
        put(x, x['split'])
        if x['split'] == 'train' and a.degrade_frac > 0 and rng.random() < a.degrade_frac:
            im = cv2.imread(x['path'])
            if im is not None:
                y = dict(x); y['_degraded'] = degrade(im, rng)
                put(y, 'train', '_deg'); n_deg += 1
    n_bg_max = int(0.10 * sum(1 for x in recs if x['split'] == 'train'))
    rng.shuffle(bg_files)
    for f in bg_files[:n_bg_max]:
        put(dict(path=f, boxes=[], name='bg__' + os.path.basename(f)), 'train')
    for x in own:
        put(x, 'test_own')

    with open(os.path.join(out_dir, 'data.yaml'), 'w') as f:
        yaml.safe_dump({'path': out_dir.replace('\\', '/'), 'train': 'images/train', 'val': 'images/val',
                        'test': 'images/test', 'names': {i: n for i, n in enumerate(names_final)}}, f)

    # report
    lines = ['Corridor obstacle dataset report', '', 'Classes kept: ' + ', '.join(names_final)]
    if dropped:
        lines.append('Classes DROPPED (fewer than %d training boxes): %s' % (a.min_train_boxes, ', '.join(CLASSES[i] for i in dropped)))
    lines.append('Degraded training copies added: %d; background frames added: %d; own test frames: %d' % (n_deg, min(n_bg_max, len(bg_files)), len(own)))
    lines += ['', '%-14s %8s %8s %8s %8s' % ('split', 'images', 'boxes', '', '')]
    for s in ['train', 'val', 'test', 'test_own']:
        labs = glob.glob(os.path.join(out_dir, 'labels', s, '*.txt'))
        cnt = collections.Counter()
        for l in labs:
            for c, *_ in label_to_boxes(l):
                cnt[c] += 1
        lines.append('%-9s images %5d  boxes %6d   per class: %s' % (
            s, len(labs), sum(cnt.values()), ', '.join('%s=%d' % (names_final[c], cnt[c]) for c in range(len(names_final)))))
        if s in ('train', 'val', 'test') and not labs:
            print('\n'.join(lines)); print('!! EMPTY SPLIT:', s); sys.exit(2)
    lines += ['', 'Class name mapping used:'] + ['  ' + r for r in report]
    txt = '\n'.join(lines)
    with open(os.path.join(HERE, 'dataset_report.txt'), 'w') as f:
        f.write(txt)
    print('\n' + txt)
    thin = [names_final[c] for c in range(len(names_final))
            if sum(1 for l in glob.glob(os.path.join(out_dir, 'labels', 'test', '*.txt')) for b in label_to_boxes(l) if b[0] == c) < 15]
    if thin:
        print('\nWARNING: fewer than 15 test boxes for: %s. Numbers for these classes are not reliable.' % ', '.join(thin))
    print('\nDataset ready:', out_dir)


if __name__ == '__main__':
    main()
