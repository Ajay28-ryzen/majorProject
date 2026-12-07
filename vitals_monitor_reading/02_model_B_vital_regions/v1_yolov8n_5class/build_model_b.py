"""Build Model B dataset (vital-region detector) from 'vital values.v5i.yolov8'.
Steps: polygons->boxes, group by source image (Roboflow makes 3 augmented copies per source),
near-duplicate grouping by dHash, split BY GROUP into train/val/test, then add Model-A crops
(the exact input Model B will see in the integrated pipeline).
usage: python build_model_b.py <vital_values_dir> <model_a_best.pt> <out_dir>"""
import sys, os, re, glob, random, shutil, json, collections
import numpy as np
from PIL import Image
from ultralytics import YOLO
src, a_pt, out = sys.argv[1:4]
NAMES = ['BP','HR','PULSE','RESP','SPO2']
random.seed(0)

def stem(f): return re.sub(r'\.rf\..*$','',os.path.basename(f)).replace('_jpg','').replace('_png','')
def dhash(im, n=8):
    g = np.asarray(im.convert('L').resize((n+1,n)), dtype=np.int16)
    return (g[:,1:] > g[:,:-1]).flatten()

def read_boxes(lf):
    out=[]
    for l in open(lf).read().strip().splitlines():
        p=l.split()
        if len(p)<5: continue
        c=int(p[0]); v=list(map(float,p[1:]))
        if len(v)==4: x,y,w,h=v
        else:
            xs,ys=v[0::2],v[1::2]; x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
            x,y,w,h=(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0
        out.append((c,x,y,w,h))
    return out

# 1. collect every image (official train + valid), group by source stem
items=[]
for split in ['train','valid']:
    for f in sorted(glob.glob(f'{src}/{split}/images/*.*')):
        lf=f.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'
        if os.path.exists(lf): items.append((f,lf,stem(f)))
by_stem=collections.defaultdict(list)
for it in items: by_stem[it[2]].append(it)
stems=sorted(by_stem)
# 2. near-duplicate clustering of sources (dHash, hamming<=6) with union-find
hs={s:dhash(Image.open(by_stem[s][0][0])) for s in stems}
par={s:s for s in stems}
def find(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for i,a in enumerate(stems):
    for b in stems[i+1:]:
        if (hs[a]!=hs[b]).sum()<=6: par[find(a)]=find(b)
groups=collections.defaultdict(list)
for s in stems: groups[find(s)].append(s)
glist=sorted(groups.values(), key=lambda g:g[0]); random.shuffle(glist)
n=len(glist); nv=int(.12*n); nt=int(.12*n)
split_of={}
for i,g in enumerate(glist):
    sp='test' if i<nt else 'val' if i<nt+nv else 'train'
    for s in g: split_of[s]=sp
print('sources',len(stems),'groups',n,'merged dup sources',len(stems)-n)

# 3. Model A for crops
A=YOLO(a_pt)
stats=collections.Counter(); cls_cnt=collections.defaultdict(collections.Counter)
for sp in ['train','val','test']:
    for k in ['images','labels']: os.makedirs(f'{out}/{sp}/{k}',exist_ok=True)
    for k in ['images','labels']: os.makedirs(f'{out}/{sp}_acrop/{k}',exist_ok=True)

def write(sp, name, im, boxes):
    im.save(f'{out}/{sp}/images/{name}.jpg',quality=95)
    with open(f'{out}/{sp}/labels/{name}.txt','w') as fh:
        for c,x,y,w,h in boxes: fh.write(f'{c} {x:.6f} {y:.6f} {w:.6f} {h:.6f}\n')
    for c,*_ in boxes: cls_cnt[sp][NAMES[c]]+=1

PAD=0.04
for it in items:
    f,lf,s=it; sp=split_of[s]
    im=Image.open(f).convert('RGB'); W,H=im.size
    bx=read_boxes(lf)
    name=os.path.basename(f).rsplit('.',1)[0][:60]+f'_{abs(hash(f))%10**6}'
    write(sp,name,im,bx); stats[sp+'_full']+=1
    r=A.predict(im,imgsz=640,conf=0.25,verbose=False,device='cpu')[0]
    if len(r.boxes)==0: stats[sp+'_A_nomatch']+=1; continue
    b=r.boxes.xyxy[r.boxes.conf.argmax()].tolist()
    x0,y0,x1,y1=b; bw,bh=x1-x0,y1-y0
    x0=max(0,x0-PAD*bw); x1=min(W,x1+PAD*bw); y0=max(0,y0-PAD*bh); y1=min(H,y1+PAD*bh)
    cw,ch=x1-x0,y1-y0
    if cw*ch>0.92*W*H: stats[sp+'_A_wholeimage']+=1   # crop ~ whole image: skip duplicate
    nb=[]
    for c,x,y,w,h in bx:
        # box in pixel -> clip to crop; keep if >=70% of its area inside
        bx0,bx1,by0,by1=(x-w/2)*W,(x+w/2)*W,(y-h/2)*H,(y+h/2)*H
        ix0,ix1,iy0,iy1=max(bx0,x0),min(bx1,x1),max(by0,y0),min(by1,y1)
        if ix1<=ix0 or iy1<=iy0: continue
        if (ix1-ix0)*(iy1-iy0) < 0.7*(bx1-bx0)*(by1-by0): continue
        nb.append((c,((ix0+ix1)/2-x0)/cw,((iy0+iy1)/2-y0)/ch,(ix1-ix0)/cw,(iy1-iy0)/ch))
    if not nb: continue
    crop=im.crop((int(x0),int(y0),int(x1),int(y1)))
    if sp=='train' and cw*ch<=0.92*W*H:
        write('train',name+'_acrop',crop,nb); stats['train_acrop_added']+=1       # extra training copy
    if sp in('val','test'):
        write(sp+'_acrop',name,crop,nb); stats[sp+'_acrop']+=1                   # pipeline-condition eval
json.dump({'stats':stats,'class_counts':cls_cnt,'groups':n,'sources':len(stems)},open(f'{out}/build_stats.json','w'),indent=1)
print(json.dumps({'stats':stats,'class_counts':cls_cnt},indent=1))
yaml=f"""path: .
train: train/images
val: val/images
test: test/images
nc: 5
names: {{0: BP, 1: HR, 2: PULSE, 3: RESP, 4: SPO2}}
"""
open(f'{out}/data.yaml','w').write(yaml)
