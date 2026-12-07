"""Interference checks on the BREP cache: static all-pairs, pan sweep, tilt sweep. Writes out/check_report.json"""
import sys, os, json, math, itertools, time
from multiprocessing import Pool
import cadquery as cq
from cadquery import Vector as V
sys.path.insert(0, os.path.dirname(__file__))
import params as p

OUT = "/home/claude/final/out"
META = json.load(open(f"{OUT}/parts_meta.json"))
TOL = 0.5     # mm3: anything above this is a real overlap
SH = {}

def shape(i):
    if i not in SH:
        SH[i] = cq.Shape.importBrep(f"{OUT}/brep/{i:04d}.brep")
    return SH[i]

def base(n):
    return n.split(" | ")[0]

def allowed(a, b):
    if base(a["name"]) == base(b["name"]) and " | " in a["name"]:
        return True
    for x, y in ((a, b), (b, a)):
        for s in x["allow"]:
            if s in y["name"]:
                return True
    return False

def common_vol(sa, sb):
    try:
        return sa.intersect(sb).Volume()
    except Exception:
        return -1.0

def pair_job(ij):
    i, j = ij
    v = common_vol(shape(i), shape(j))
    return i, j, v

def bb(i):
    b = shape(i).BoundingBox()
    return (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax)

def overlap(b1, b2, g=0.0):
    return all(b1[k] < b2[k + 3] + g and b2[k] < b1[k + 3] + g for k in range(3))

if __name__ == "__main__":
    t0 = time.time()
    with Pool(8) as pool:
        bbs = dict(zip(range(len(META)), pool.map(bb, range(len(META)))))
    pairs = [(a["i"], b["i"]) for a, b in itertools.combinations(META, 2)
             if overlap(bbs[a["i"]], bbs[b["i"]]) and not allowed(a, b) and not (a["moving"] or b["moving"]) and a["mass"] >= 0]
    print("static candidate pairs:", len(pairs), flush=True)
    with Pool(8) as pool:
        res = pool.map(pair_job, pairs, chunksize=4)
    clashes = [(META[i]["name"], META[j]["name"], round(v, 2)) for i, j, v in res if v > TOL or v < 0]
    print("static clashes:", len(clashes), "in %.0fs" % (time.time() - t0), flush=True)
    for c in sorted(clashes, key=lambda c: -c[2])[:60]:
        print("  ", c)
    # moving parts at rest vs fixed (pan 0, tilt 0)
    mov = [m for m in META if m["moving"]]
    fix = [m for m in META if not m["moving"] and bbs[m["i"]][4] > p.HEAD_Y0 - 40]
    rest = []
    for a in mov:
        for b in META:
            if b["i"] == a["i"] or allowed(a, b):
                continue
            if b["moving"] and b["i"] < a["i"]:
                continue
            if overlap(bbs[a["i"]], bbs[b["i"]]):
                v = common_vol(shape(a["i"]), shape(b["i"]))
                if v > TOL:
                    rest.append((a["name"], b["name"], round(v, 2)))
    print("moving parts at rest:", rest[:20], flush=True)
    # pan sweep: everything 'pan' and 'tilt' rotates about the pan axis
    axis_c, axis_d = V(p.PAN_X, 0, p.MAST_Z), V(0, 1, 0)
    sweep = []
    for ang in range(-90, 91, 10):
        for a in mov:
            sa = shape(a["i"]).rotate(axis_c, axis_c + axis_d, ang)
            ba = sa.BoundingBox()
            for b in fix:
                if allowed(a, b):
                    continue
                bbb = bbs[b["i"]]
                if not overlap((ba.xmin, ba.ymin, ba.zmin, ba.xmax, ba.ymax, ba.zmax), bbb):
                    continue
                v = common_vol(sa, shape(b["i"]))
                if v > TOL:
                    sweep.append((ang, a["name"], b["name"], round(v, 2)))
    print("pan sweep -90..90:", "no collisions" if not sweep else sweep[:20], flush=True)
    # tilt sweep (pan 0): tilt parts about the tilt axis (x direction through AXIS_Y, z = MAST_Z)
    tc, td = V(0, p.AXIS_Y, p.MAST_Z), V(1, 0, 0)
    pan_only = [m for m in META if m["moving"] == "pan"]
    tilt = [m for m in META if m["moving"] == "tilt"]
    tsw = []
    for ang in range(-30, 31, 5):
        for a in tilt:
            sa = shape(a["i"]).rotate(tc, tc + td, ang)
            ba = sa.BoundingBox()
            for b in pan_only:
                if allowed(a, b):
                    continue
                if not overlap((ba.xmin, ba.ymin, ba.zmin, ba.xmax, ba.ymax, ba.zmax), bbs[b["i"]]):
                    continue
                v = common_vol(sa, shape(b["i"]))
                if v > TOL:
                    tsw.append((ang, a["name"], b["name"], round(v, 2)))
    ok_tilt = sorted({t[0] for t in tsw})
    print("tilt sweep -30..30 step 5: collisions at", ok_tilt, tsw[:10], flush=True)
    json.dump(dict(static=clashes, rest=rest, pan_sweep=sweep, tilt_sweep=tsw, n_pairs=len(pairs)), open(f"{OUT}/check_report.json", "w"), indent=1)
    print("done %.0fs" % (time.time() - t0))
