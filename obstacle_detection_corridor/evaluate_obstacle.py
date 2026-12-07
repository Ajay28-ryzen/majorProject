r"""
Honest evaluation of a trained obstacle detector.

  python evaluate_obstacle.py                       (newest runs\\*\\weights\\best.pt)
  python evaluate_obstacle.py path\\to\\best.pt --conf 0.35

Reports, on the held-out test split (and on test_own = YOUR corridor photos, if present):
  * standard mAP50 / mAP50-95 / precision / recall per class (ultralytics)
  * operating-point table at --conf: per class true positives, misses, false alarms
  * "noticed" rate: how often ANY box (even the wrong class) covers a real obstacle.
    For driving, noticing matters more than naming.
  * recall by obstacle size in the image (small = far away)
  * speed (GPU, and CPU at two sizes)
  * exports ONNX (and NCNN if it works) for the Raspberry Pi
Writes results\\obstacle_results_<run>.md
"""
import os, sys, glob, time, argparse, collections, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
EXT = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')


def read_gt(path):
    out = []
    if os.path.isfile(path):
        for l in open(path):
            p = l.split()
            if len(p) == 5:
                c, cx, cy, w, h = int(p[0]), *map(float, p[1:])
                out.append((c, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    return out


def iou(a, b):
    x1, y1, x2, y2 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    i = max(0, x2 - x1) * max(0, y2 - y1)
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0


def operating_point(model, split, names, conf, imgsz, device):
    d = os.path.join(HERE, 'obstacle_dataset')
    imgs = sorted(f for f in glob.glob(os.path.join(d, 'images', split, '*')) if f.lower().endswith(EXT))
    tp = collections.Counter(); fn = collections.Counter(); fp = collections.Counter()
    noticed = collections.Counter(); total = collections.Counter()
    size_hit = collections.Counter(); size_tot = collections.Counter()
    n_boxes = 0
    def chunked():
        for i in range(0, len(imgs), 8):
            for r in model.predict(imgs[i:i + 8], conf=conf, iou=0.6, imgsz=imgsz, device=device, batch=8, verbose=False):
                yield r
    for r in chunked():
        H, W = r.orig_shape
        lab = os.path.join(d, 'labels', split, os.path.splitext(os.path.basename(r.path))[0] + '.txt')
        gts = read_gt(lab)
        preds = []
        for b in r.boxes:
            x1, y1, x2, y2 = (b.xyxyn[0]).tolist()
            preds.append((int(b.cls[0]), float(b.conf[0]), (x1, y1, x2, y2)))
        preds.sort(key=lambda t: -t[1])
        used = set()
        for g in gts:
            gb = g[1:]
            hfrac = gb[3] - gb[1]
            sz = 'small(<15% high)' if hfrac < 0.15 else ('medium(15-40%)' if hfrac < 0.40 else 'large(>40%)')
            total[g[0]] += 1; size_tot[sz] += 1
            best, bj = 0, -1
            for j, p in enumerate(preds):
                if p[0] == g[0] and j not in used:
                    v = iou(gb, p[2])
                    if v > best: best, bj = v, j
            if best >= 0.5:
                tp[g[0]] += 1; used.add(bj); size_hit[sz] += 1
            else:
                fn[g[0]] += 1
            if any(iou(gb, p[2]) >= 0.5 for p in preds):
                noticed[g[0]] += 1
        for j, p in enumerate(preds):
            if j not in used:
                fp[p[0]] += 1
        n_boxes += len(gts)
    return dict(images=len(imgs), tp=tp, fn=fn, fp=fp, noticed=noticed, total=total,
                size_hit=size_hit, size_tot=size_tot, boxes=n_boxes)


def fmt_op(res, names, conf):
    L = ['Operating point at conf %.2f, IoU 0.5 (%d images, %d real obstacles)' % (conf, res['images'], res['boxes']), '',
         '| class | real | found (right class) | missed | false alarms | recall | precision | noticed (any class) |',
         '|---|---|---|---|---|---|---|---|']
    T = F = M = N = R = 0
    for c in range(len(names)):
        t, f, m = res['tp'][c], res['fp'][c], res['fn'][c]
        n = res['total'][c]
        rec = t / n if n else float('nan'); pre = t / (t + f) if (t + f) else float('nan')
        nt = res['noticed'][c] / n if n else float('nan')
        L.append('| %s | %d | %d | %d | %d | %.1f%% | %.1f%% | %.1f%% |' % (names[c], n, t, m, f, 100 * rec, 100 * pre, 100 * nt))
        T += t; F += f; M += m; N += res['noticed'][c]; R += n
    L.append('| ALL | %d | %d | %d | %d | %.1f%% | %.1f%% | %.1f%% |' % (R, T, M, F, 100 * T / max(R, 1), 100 * T / max(T + F, 1), 100 * N / max(R, 1)))
    L.append('')
    L.append('False alarms per image: %.2f' % (F / max(res['images'], 1)))
    L += ['', 'Recall by obstacle size (right class, IoU 0.5):']
    for s in sorted(res['size_tot']):
        L.append('  %-20s %d of %d  = %.1f%%' % (s, res['size_hit'][s], res['size_tot'][s], 100 * res['size_hit'][s] / res['size_tot'][s]))
    return L


def free_gpu():
    import gc
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except Exception:
        pass


def save_partial(lines, run):
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    open(os.path.join(HERE, 'results', 'obstacle_results_%s.md' % run), 'w').write('\n'.join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('weights', nargs='?', default='')
    ap.add_argument('--conf', type=float, default=0.35)
    ap.add_argument('--imgsz', type=int, default=640)
    ap.add_argument('--device', default='0')
    ap.add_argument('--no-export', action='store_true')
    a = ap.parse_args()
    from ultralytics import YOLO

    w = a.weights
    if not w:
        c = sorted(glob.glob(os.path.join(HERE, 'runs', '*', 'weights', 'best.pt')), key=os.path.getmtime)
        if not c:
            print('No trained weights found in runs\\'); sys.exit(1)
        w = c[-1]
    run = os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(w))))
    print('Weights:', w)
    model = YOLO(w)
    names = [model.names[i] for i in sorted(model.names)]

    base = yaml.safe_load(open(os.path.join(HERE, 'obstacle_dataset', 'data.yaml')))
    base['path'] = os.path.join(HERE, 'obstacle_dataset').replace('\\', '/')
    lines = ['# Obstacle detector results: %s' % run, '', 'Weights: %s' % w, 'Classes: %s' % ', '.join(names), '']
    for split in ['test', 'test_own']:
        folder = os.path.join(HERE, 'obstacle_dataset', 'images', split)
        if not glob.glob(os.path.join(folder, '*')):
            if split == 'test_own':
                lines += ['## test_own: no photos of your own corridor yet', 'These numbers are the ones that matter most; see README step 5.', '']
            continue
        d = dict(base); d['val'] = 'images/' + split
        yp = os.path.join(HERE, 'obstacle_dataset', 'eval_%s.yaml' % split)
        yaml.safe_dump(d, open(yp, 'w'))
        title = {'test': 'Public held-out test split (web/stock-style photos)', 'test_own': 'YOUR corridor photos (never used for training)'}[split]
        lines += ['## ' + title, '']
        m = model.val(data=yp, split='val', imgsz=a.imgsz, batch=8, conf=0.001, iou=0.6, device=a.device, verbose=False, plots=False,
                       project=os.path.join(HERE, 'results', 'val_runs'), name=split, exist_ok=True)
        lines += ['mAP50 %.3f   mAP50-95 %.3f   precision %.3f   recall %.3f' % (m.box.map50, m.box.map, m.box.mp, m.box.mr), '',
                  '| class | precision | recall | mAP50 | mAP50-95 |', '|---|---|---|---|---|']
        for k, ci in enumerate(m.box.ap_class_index):
            lines.append('| %s | %.3f | %.3f | %.3f | %.3f |' % (names[ci], m.box.p[k], m.box.r[k], m.box.ap50[k], m.box.ap[k]))
        lines.append('')
        res = operating_point(model, split, names, a.conf, a.imgsz, a.device)
        lines += fmt_op(res, names, a.conf) + ['']
        free_gpu()
        save_partial(lines, run)

    # speed
    import glob as g2
    sample = sorted(f for f in g2.glob(os.path.join(HERE, 'obstacle_dataset', 'images', 'test', '*')) if f.lower().endswith(EXT))[:30]
    if sample:
        lines += ['## Speed (this laptop, not the Raspberry Pi)', '']
        for dev, sz in [(a.device, a.imgsz), ('cpu', 416), ('cpu', 320)]:
            try:
                for f in sample[:3]:
                    model.predict(f, imgsz=sz, device=dev, batch=1, verbose=False)
                t = time.time()
                for f in sample:
                    model.predict(f, imgsz=sz, device=dev, batch=1, verbose=False)
                dt = (time.time() - t) / len(sample)
                lines.append('- device %s, %d px: %.0f ms per image (%.1f FPS)' % (dev, sz, 1000 * dt, 1 / dt))
            except Exception as e:
                lines.append('- device %s, %d px: failed (%s)' % (dev, sz, str(e)[:60]))
        lines += ['', 'A Raspberry Pi 4 is several times slower than a laptop CPU. Measure on the Pi before relying on any FPS figure.', '']

    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    out = os.path.join(HERE, 'results', 'obstacle_results_%s.md' % run)
    open(out, 'w').write('\n'.join(lines))
    print('\n'.join(lines))
    print('\nSaved', out)

    if not a.no_export:
        for fmt in ['onnx', 'ncnn']:
            try:
                p = YOLO(w).export(format=fmt, imgsz=a.imgsz if fmt == 'onnx' else 416)
                print('Exported', fmt, '->', p)
            except Exception as e:
                print('Export %s skipped: %s' % (fmt, str(e)[:100]))


if __name__ == '__main__':
    main()
