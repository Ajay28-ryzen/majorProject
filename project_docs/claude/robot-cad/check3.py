import itertools, time
import cadquery as cq
from cadquery import Vector as V
from load_xcaf import *
from OCP.TDF import TDF_LabelSequence
from layout2 import build_modules, AXIS_Y, PAN
import mounts

doc = load("/mnt/user-data/uploads/f74b012a-Bot_Assembly.step")
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
free = TDF_LabelSequence(); st.GetFreeShapes(free)
orig = cq.Shape.cast(st.GetShape_s(free.Value(1))).Solids()
obb = [s.BoundingBox() for s in orig]
mods = build_modules()
PL = {"bottom": 0, "mid": 49, "top": 56, "mast": 180}
for key, idx in PL.items():
    s_ = orig[idx]
    for cutter in mounts.PLATE_CUTS[key]:
        s_ = s_.cut(cutter)
    orig[idx] = s_
    print("plate", key, "holes:", len(mounts.PLATE_CUTS[key]), "valid", s_.isValid(), "vol %.0f" % s_.Volume())
obb = [s.BoundingBox() for s in orig]

def bbo(a, b, m=0.0):
    return not (a.xmax < b.xmin-m or a.xmin > b.xmax+m or a.ymax < b.ymin-m or a.ymin > b.ymax+m or a.zmax < b.zmin-m or a.zmin > b.zmax+m)
def vol(a, b):
    try: return a.intersect(b).Volume()
    except Exception: return 0.0

flat = []   # (module idx, sub name, solid, bbox)
for mi, m in enumerate(mods):
    for nm, s, col in m["parts"]:
        for so in s.Solids():
            flat.append((mi, nm, so, so.BoundingBox()))
print("new solids:", len(flat))

# 1. vs original solids
t = time.time(); hits = []; allowed = []
for mi, nm, so, bb in flat:
    for i, ob in enumerate(obb):
        if bbo(bb, ob, 0.0):
            v = vol(so, orig[i])
            if v > 1.0:
                is_top_plate = abs(ob.ymin - 82) < 0.01 and abs(ob.ymax - 85) < 0.01 and ob.xmax - ob.xmin > 100
                rec = (mods[mi]["name"], nm, i, round(v, 1))
                (allowed if False else hits).append(rec)
print("vs ORIGINAL parts: %.0fs" % (time.time() - t))
print("  collisions:", hits if hits else "none")
print("  through-panel overlaps with the top plate (holes to drill):", sorted({(a, round(sum(r[3] for r in allowed if r[0] == a), 0)) for a, *_ in allowed}))

# 2. new vs new (different modules)
t = time.time(); nn = []
for (ma, na, sa, ba), (mb, nb_, sb, bb_) in itertools.combinations(flat, 2):
    if ma == mb: continue
    if bbo(ba, bb_, 0.0):
        v = vol(sa, sb)
        if v > 1.0: nn.append((mods[ma]["name"], na, mods[mb]["name"], nb_, round(v, 1)))
print("NEW vs NEW: %.0fs" % (time.time() - t), "collisions:", nn if nn else "none")

# 3. pan/tilt sweep
def parts_of(pred): return [so for mi, nm, so, bb in flat if pred(mods[mi])]
tilt_parts = parts_of(lambda m: m["moving"] == "tilt")
pan_parts = parts_of(lambda m: m["moving"] == "pan")
estop = parts_of(lambda m: m["name"].startswith("Emergency"))
panservo = parts_of(lambda m: m["name"] == "Pan servo MG90S")
mastplate = [orig[i] for i, b in enumerate(obb) if abs(b.ymax - 940) < 0.01 and b.xmax - b.xmin > 100]
fixed = estop + panservo + mastplate
ax = PAN[0]; az = PAN[1]
def tilt_rot(s, a): return s.rotate(V(ax, AXIS_Y, az), V(ax + 1, AXIS_Y, az), a)
def pan_rot(s, a): return s.rotate(V(ax, 0, az), V(ax, 1, az), a)
bad = []
static_head = pan_parts
for pan in range(-90, 91, 15):
    heads = [pan_rot(s, pan) for s in static_head]
    for f in fixed:
        fb = f.BoundingBox()
        for h in heads:
            if bbo(h.BoundingBox(), fb) and vol(h, f) > 1.0: bad.append(("static head", pan, None))
    for tilt in range(-60, 61, 15):
        rot = [pan_rot(tilt_rot(s, tilt), pan) for s in tilt_parts]
        for r in rot:
            rb = r.BoundingBox()
            for f in fixed:
                if bbo(rb, f.BoundingBox()) and vol(r, f) > 1.0: bad.append(("camera/horn vs fixed", pan, tilt))
            for h in heads:
                if bbo(rb, h.BoundingBox()) and vol(r, h) > 1.0: bad.append(("camera/horn vs own bracket", pan, tilt))
print("PAN -90..90 / TILT -60..60 sweep:", "no collisions" if not bad else sorted(set(bad))[:20])
