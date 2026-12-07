r"""
Train the corridor-obstacle detector (YOLOv8, fine-tuned from COCO weights).

  python train_obstacle.py            -> YOLOv8n, 640 px  (the one meant for the Raspberry Pi)
  python train_obstacle.py --model s  -> YOLOv8s, 640 px  (accuracy ceiling, heavier)
"""
import os, sys, argparse, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.abspath(os.path.join(HERE, '..', 'vitals_monitor_reading', '00_shared_environment'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', default='n', choices=['n', 's'])
    ap.add_argument('--epochs', type=int, default=70)
    ap.add_argument('--imgsz', type=int, default=640)
    ap.add_argument('--batch', type=int, default=0, help='0 = 16 for n, 8 for s (RTX 3050 4 GB)')
    ap.add_argument('--weights', default='', help='override starting weights (default: COCO yolov8n/s.pt)')
    ap.add_argument('--device', default='0')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--name', default='')
    ap.add_argument('--cache', default='', choices=['', 'disk', 'ram'], help='disk = keep decoded images as .npy next to the photos (uses about 6 GB disk, no extra RAM); ram needs too much memory on 7 GB machines')
    a = ap.parse_args()

    from ultralytics import YOLO
    data_dir = os.path.join(HERE, 'obstacle_dataset')
    src = os.path.join(data_dir, 'data.yaml')
    if not os.path.isfile(src):
        print('Missing', src, '- run build_obstacle_dataset.py first'); sys.exit(1)
    d = yaml.safe_load(open(src))
    d['path'] = data_dir.replace('\\', '/')          # always the current location
    runtime = os.path.join(data_dir, 'data_runtime.yaml')
    yaml.safe_dump(d, open(runtime, 'w'))
    print('Classes:', list(d['names'].values()))

    w = a.weights
    if not w:
        cand = os.path.join(SHARED, 'yolov8%s.pt' % a.model)
        w = cand if os.path.isfile(cand) else 'yolov8%s.pt' % a.model
    batch = a.batch or (16 if a.model == 'n' else 8)
    name = a.name or ('obstacle_v1_yolov8' + a.model)

    model = YOLO(w)
    model.train(
        data=runtime, epochs=a.epochs, imgsz=a.imgsz, batch=batch, device=a.device, workers=a.workers,
        patience=20, cos_lr=True, close_mosaic=10, seed=0,
        # robot camera: about 1 m high, pan/tilt, people and equipment of any orientation
        mosaic=1.0, mixup=0.1, fliplr=0.5, flipud=0.0, degrees=3, translate=0.10, scale=0.6,
        perspective=0.0003, hsv_h=0.015, hsv_s=0.6, hsv_v=0.5,
        cache=(a.cache or False), project=os.path.join(HERE, 'runs'), name=name, exist_ok=False, plots=True,
    )
    print('\nDone. Best weights: runs\\%s\\weights\\best.pt' % name)


if __name__ == '__main__':
    main()
