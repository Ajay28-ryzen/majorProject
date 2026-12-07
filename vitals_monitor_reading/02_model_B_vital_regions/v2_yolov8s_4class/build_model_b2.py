"""Model B v2 dataset: built from the v1 dataset (model_b) so the SAME source-image split is kept.
 - PULSE merged into HR (PULSE is the redundant duplicate of HR; 4 classes: BP, HR, RESP, SPO2)
 - 70% of train images get an extra CCTV-style degraded copy (low-res, blur, noise, JPEG, dark)
 - extra evaluation sets test_deg / test_acrop_deg (degraded copies of test) to measure camera robustness
usage: python build_model_b2.py <model_b_dir> <out_dir>"""
import sys, os, glob, random, shutil
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from degrade import degrade
src, out = sys.argv[1:3]
MAP = {0: 0, 1: 1, 2: 1, 3: 2, 4: 3}          # BP, HR, PULSE->HR, RESP, SPO2
NAMES = ['BP', 'HR', 'RESP', 'SPO2']
random.seed(11); rng = random.Random(5)

def iou(a, b):
    ax0, ay0, ax1, ay1 = a[0]-a[2]/2, a[1]-a[3]/2, a[0]+a[2]/2, a[1]+a[3]/2
    bx0, by0, bx1, by1 = b[0]-b[2]/2, b[1]-b[3]/2, b[0]+b[2]/2, b[1]+b[3]/2
    i = max(0, min(ax1, bx1)-max(ax0, bx0)) * max(0, min(ay1, by1)-max(ay0, by0))
    u = a[2]*a[3] + b[2]*b[3] - i
    return i/u if u > 0 else 0

def remap(lf):
    rows = []
    for l in open(lf).read().strip().splitlines():
        p = l.split()
        if len(p) < 5: continue
        c = MAP[int(p[0])]; box = list(map(float, p[1:5]))
        if any(r[0] == c and iou(r[1:], box) > 0.7 for r in rows): continue   # HR+PULSE on the same number: keep one
        rows.append([c] + box)
    return rows

def write_lab(path, rows):
    open(path, 'w').write(''.join(f'{r[0]} {r[1]:.6f} {r[2]:.6f} {r[3]:.6f} {r[4]:.6f}\n' for r in rows))

cnt = {}
for sp in ['train', 'val', 'test', 'val_acrop', 'test_acrop']:
    for k in ['images', 'labels']: os.makedirs(f'{out}/{sp}/{k}', exist_ok=True)
    if sp in ('test', 'test_acrop'):
        for k in ['images', 'labels']: os.makedirs(f'{out}/{sp}_deg/{k}', exist_ok=True)
    n = nd = 0
    for f in sorted(glob.glob(f'{src}/{sp}/images/*.jpg')):
        name = os.path.basename(f).rsplit('.', 1)[0]
        rows = remap(f.replace('/images/', '/labels/').rsplit('.', 1)[0] + '.txt')
        shutil.copy(f, f'{out}/{sp}/images/{name}.jpg'); write_lab(f'{out}/{sp}/labels/{name}.txt', rows); n += 1
        if (sp == 'train' and random.random() < 0.70) or sp in ('test', 'test_acrop'):
            d = 'train' if sp == 'train' else sp + '_deg'
            degrade(Image.open(f), rng).save(f'{out}/{d}/images/{name}_deg.jpg', quality=88)
            write_lab(f'{out}/{d}/labels/{name}_deg.txt', rows); nd += 1
    cnt[sp] = (n, nd)
print(cnt)
open(f'{out}/data.yaml', 'w').write('path: .\ntrain: train/images\nval: val/images\ntest: test/images\nnc: 4\nnames: {0: BP, 1: HR, 2: RESP, 3: SPO2}\n')
