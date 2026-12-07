"""Build the final robot, run checks, export everything.  python3 build.py [--fast]"""
import sys, os, json, math, time, pickle
sys.path.insert(0, os.path.dirname(__file__))
import cadquery as cq
from cadquery import Vector as V
import params as p
import chassis as C
import head_shell as HS
from parts_core import HOLES, DENS

OUT = "/home/claude/final/out"
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)

# ---------------------------------------------------------------- Ajay's Pi 4 and lidar models
PI_COL = {"PCB": (0.03, 0.42, 0.17), "Broadcom": (0.75, 0.75, 0.78), "HEADER": (0.08, 0.08, 0.09), "Ethernet": (0.80, 0.80, 0.83),
          "USB": (0.80, 0.80, 0.83), "Wireless": (0.80, 0.80, 0.83), "SD": (0.75, 0.75, 0.78), "SDRAM": (0.08, 0.08, 0.09),
          "Connector": (0.90, 0.90, 0.88), "HDMI": (0.80, 0.80, 0.83), "Type C": (0.80, 0.80, 0.83), "Plug": (0.08, 0.08, 0.09)}
def load_pi():
    a = cq.importers.importStep("/home/claude/final/lib/pi4_ajay.step").val()
    sols = a.Solids()
    out = []
    pcb = max(sols, key=lambda s: s.BoundingBox().xlen * s.BoundingBox().zlen)
    for i, s in enumerate(sols):
        if s is pcb:
            c = PI_COL["PCB"]; n = "PCB"
        else:
            bb = s.BoundingBox()
            tall = bb.ylen > 5
            c = (0.80, 0.80, 0.83) if tall else (0.10, 0.10, 0.11)
            n = f"component {i}"
        out.append((n, s.translate(V(10.0, p.MID_Y1 + 6.0 - 45.2, 0.0)), c))
    # merge small components by colour to keep the tree readable
    groups = {}
    for n, s, c in out:
        key = "PCB" if n == "PCB" else ("metal connectors" if c[0] > 0.5 else "chips and headers")
        groups.setdefault(key, []).append(s)
    return [(k, cq.Compound.makeCompound(v), PI_COL["PCB"] if k == "PCB" else ((0.80, 0.80, 0.83) if k.startswith("metal") else (0.10, 0.10, 0.11)))
            for k, v in groups.items()]

def load_lidar():
    return cq.importers.importStep("/home/claude/final/lib/lidar_ajay.step").val()

# ---------------------------------------------------------------- build
def build():
    log("drive"); C.build_drive()
    log("power + ballast"); C.build_power_bottom()
    log("standoffs"); C.build_standoffs()
    log("middle deck"); C.build_middle_deck(load_pi())
    lid = load_lidar()
    log("upper deck"); C.build_upper_deck(lid)
    lidar_bb = [q for q in C.PARTS if q.name == "YDLIDAR X4"][0].shape.BoundingBox()
    log("mast"); ins = HS.build_mast()
    log("head"); HS.build_head()
    log("shell"); HS.build_shell(ins, lidar_bb)
    log("pod"); HS.build_pod()
    log("display (optional)"); HS.build_display()
    log("plates"); C.build_plates()
    log("cap pockets"); C.pocket_caps()
    bad = [q.name for q in C.PARTS if not q.shape.isValid()]
    log("parts:", len(C.PARTS), "invalid:", bad[:10])
    return C.PARTS

if __name__ == "__main__":
    parts = build()
    with open(f"{OUT}/parts.pkl", "wb") as f:
        pickle.dump([(q.name, q.group, q.kind, q.material, q.colour, q.bom, q.mass_g, q.fill, q.moving, q.note, q.allow,
                      q.shape.exportBrep.__self__ and None) for q in parts], f) if False else None
    # brep cache for checks / renders (fast reload)
    os.makedirs(f"{OUT}/brep", exist_ok=True)
    meta = []
    for i, q in enumerate(parts):
        fn = f"{OUT}/brep/{i:04d}.brep"
        q.shape.exportBrep(fn)
        meta.append(dict(i=i, name=q.name, group=q.group, kind=q.kind, material=q.material, colour=q.colour, bom=q.bom,
                         mass_g=q.mass_g, fill=q.fill, moving=q.moving, allow=list(q.allow), mass=round(q.mass(), 2)))
    json.dump(meta, open(f"{OUT}/parts_meta.json", "w"), indent=0)
    json.dump({k: [{kk: vv for kk, vv in h.items() if kk != "cutter"} for h in v] for k, v in HOLES.items()}, open(f"{OUT}/holes.json", "w"), indent=1)
    log("brep cache written")
