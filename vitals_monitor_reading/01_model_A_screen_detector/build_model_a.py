"""Build Model A (screen detector) dataset from the Roboflow 'ICU Monitors' export.
- keeps only class 'screen', converts polygons -> plain YOLO boxes
- holds out two whole monitors as an 'unseen monitor' test set
Usage: python build_model_a.py <ICU Monitors export dir> <output dir>
"""
import sys, os, glob, shutil, re, yaml, random
src, dst = sys.argv[1], sys.argv[2]
names = yaml.safe_load(open(os.path.join(src, 'data.yaml')))['names']
SCREEN = names.index('screen')
HELD_OUT = {'ccu2_mon-8', 'ccu1_mon-3'}   # whole monitors never seen in training

def monitor_id(fn):
    m = re.match(r'medicakolkata_(.+?_mon-\d+)_', fn); return m.group(1) if m else 'unknown'
def source_id(fn): return fn.split('.rf.')[0]

def screen_box(lines):
    boxes = []
    for l in lines:
        t = l.split()
        if not t or int(t[0]) != SCREEN: continue
        v = list(map(float, t[1:]))
        if len(v) == 4: x, y, w, h = v
        else:
            xs, ys = v[0::2], v[1::2]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            x, y, w, h = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0
        if w > 0 and h > 0: boxes.append(f"0 {x:.6f} {y:.6f} {w:.6f} {h:.6f}")
    return boxes

def put(split, img, lab_lines):
    os.makedirs(f'{dst}/{split}/images', exist_ok=True); os.makedirs(f'{dst}/{split}/labels', exist_ok=True)
    b = os.path.basename(img)
    shutil.copy(img, f'{dst}/{split}/images/{b}')
    open(f'{dst}/{split}/labels/{os.path.splitext(b)[0]}.txt', 'w').write('\n'.join(lab_lines) + '\n')

counts = {}
seen_unseen = set()
for s in ['train', 'valid', 'test']:
    for img in sorted(glob.glob(f'{src}/{s}/images/*')):
        fn = os.path.basename(img)
        lab = f'{src}/{s}/labels/{os.path.splitext(fn)[0]}.txt'
        boxes = screen_box(open(lab).read().splitlines())
        if not boxes: continue
        held = monitor_id(fn) in HELD_OUT
        if s == 'train':
            if held:
                sid = source_id(fn)
                if sid in seen_unseen: continue      # one copy per source image, no augmented duplicates
                seen_unseen.add(sid); split = 'test_unseen'
            else: split = 'train'
        else:
            if held: continue
            split = 'val'                            # official valid + test merged into val
        put(split, img, boxes); counts[split] = counts.get(split, 0) + 1

yaml.safe_dump({'path': os.path.abspath(dst), 'train': 'train/images', 'val': 'val/images',
                'test': 'test_unseen/images', 'nc': 1, 'names': ['screen']},
               open(f'{dst}/data.yaml', 'w'), sort_keys=False)
print(counts)
