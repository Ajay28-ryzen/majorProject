r"""
Turn your own corridor photos/videos into a pre-labelled set you only have to CORRECT.

  python prelabel_frames.py "D:\\path\\to\\photos_or_videos" [--every 1.0] [--conf 0.25] [--weights best.pt]

Output: own_frames_prelabelled\\images, labels, classes.txt, data.yaml
Open that folder in Roboflow (upload images + labels) or LabelImg / CVAT, fix the boxes,
add missing obstacles, then export YOLOv8 and put the corrected images/ labels/ classes.txt in
own_frames_labelled\\ . The build script then uses them as the honest test set (test_own).

IMPORTANT for an honest test: take photos on different days/places than the ones you later train on,
and keep video frames from one clip together (they look alike).
"""
import os, sys, glob, argparse
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')
VID = ('.mp4', '.avi', '.mov', '.mkv', '.m4v')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('source')
    ap.add_argument('--every', type=float, default=1.0, help='seconds between frames taken from videos')
    ap.add_argument('--conf', type=float, default=0.25)
    ap.add_argument('--weights', default='')
    ap.add_argument('--device', default='0')
    a = ap.parse_args()
    from ultralytics import YOLO
    w = a.weights
    if not w:
        c = sorted(glob.glob(os.path.join(HERE, 'runs', '*', 'weights', 'best.pt')), key=os.path.getmtime)
        if not c:
            print('No trained weights in runs\\ - train first, or pass --weights'); sys.exit(1)
        w = c[-1]
    model = YOLO(w)
    names = [model.names[i] for i in sorted(model.names)]
    out = os.path.join(HERE, 'own_frames_prelabelled')
    os.makedirs(os.path.join(out, 'images'), exist_ok=True)
    os.makedirs(os.path.join(out, 'labels'), exist_ok=True)

    files = sorted(glob.glob(os.path.join(a.source, '*'))) if os.path.isdir(a.source) else [a.source]
    n = 0
    for f in files:
        low = f.lower()
        stem = ''.join(ch if ch.isalnum() or ch in '-_' else '_' for ch in os.path.splitext(os.path.basename(f))[0])[:50]
        frames = []
        if low.endswith(IMG):
            im = cv2.imread(f)
            if im is not None:
                frames.append((stem, im))
        elif low.endswith(VID):
            cap = cv2.VideoCapture(f)
            fps = cap.get(cv2.CAP_PROP_FPS) or 25
            step = max(1, int(round(fps * a.every)))
            i = 0
            while True:
                ok, im = cap.read()
                if not ok:
                    break
                if i % step == 0:
                    frames.append(('%s_f%05d' % (stem, i), im))
                i += 1
            cap.release()
        for nm, im in frames:
            cv2.imwrite(os.path.join(out, 'images', nm + '.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
            r = model.predict(im, conf=a.conf, device=a.device, verbose=False)[0]
            with open(os.path.join(out, 'labels', nm + '.txt'), 'w') as lf:
                for b in r.boxes:
                    cx, cy, bw, bh = b.xywhn[0].tolist()
                    lf.write('%d %.6f %.6f %.6f %.6f\n' % (int(b.cls[0]), cx, cy, bw, bh))
            n += 1
    with open(os.path.join(out, 'classes.txt'), 'w') as f:
        f.write('\n'.join(names) + '\n')
    with open(os.path.join(out, 'data.yaml'), 'w') as f:
        f.write('train: images\nval: images\nnames:\n' + ''.join('  %d: %s\n' % (i, nm) for i, nm in enumerate(names)))
    print('Wrote %d pre-labelled frames to %s' % (n, out))
    print('Now correct the boxes (Roboflow / LabelImg / CVAT).')


if __name__ == '__main__':
    main()
