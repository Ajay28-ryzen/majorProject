"""Mass, CG, tipping, clearances, lidar occlusion, drive and mast checks from the final CAD."""
import sys, os, json, math
from collections import defaultdict
import cadquery as cq
from cadquery import Vector as V
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
sys.path.insert(0, os.path.dirname(__file__))
import params as p
import head_shell as HS

OUT = "/home/claude/final/out"
META = json.load(open(f"{OUT}/parts_meta.json"))
G = 9.81
SH = {}
def shape(i):
    if i not in SH:
        SH[i] = cq.Shape.importBrep(f"{OUT}/brep/{i:04d}.brep")
    return SH[i]
def base(n):
    return n.split(" | ")[0]

# ------------------------------------------------------------------ mass and CG (y measured above the FLOOR)
items = []                      # name, mass g, (x, y, z), class, optional
groups = defaultdict(list)
for m in META:
    groups[base(m["name"])].append(m)
for b, ms in groups.items():
    mass = sum(m["mass"] for m in ms)
    if mass <= 0:
        continue
    if all(m["mass_g"] is not None for m in ms):            # purchased: bbox centre of the whole module
        bb = cq.Compound.makeCompound([shape(m["i"]) for m in ms]).BoundingBox()
        c = V((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2)
    else:
        c = shape(ms[0]["i"]).Center()
    items.append(dict(name=b, mass=mass, x=c.x, y=c.y + p.P, z=c.z, kind=ms[0]["kind"], optional=ms[0]["kind"] == "optional"))
items.append(dict(name="Wiring, connectors, heat-shrink, cable ties (not modelled)", mass=130.0, x=0.0, y=60.0 + p.P, z=-20.0, kind="estimate", optional=False))

def summary(sel):
    M = sum(i["mass"] for i in sel)
    cx = sum(i["mass"] * i["x"] for i in sel) / M
    cy = sum(i["mass"] * i["y"] for i in sel) / M
    cz = sum(i["mass"] * i["z"] for i in sel) / M
    hz, hx = p.AXLE_Z, p.WHEEL_X1
    tip = dict(forward=math.degrees(math.atan2(hz - cz, cy)), rearward=math.degrees(math.atan2(hz + cz, cy)),
               lateral=math.degrees(math.atan2(hx - abs(cx), cy)))
    acc = dict(forward=G * (hz - cz) / cy, rearward=G * (hz + cz) / cy, lateral=G * (hx - abs(cx)) / cy)
    return dict(mass_kg=round(M / 1000, 3), cg_x=round(cx, 1), cg_z=round(cz, 1), cg_h=round(cy, 1),
                tip_deg={k: round(v, 1) for k, v in tip.items()}, tip_acc={k: round(v, 2) for k, v in acc.items()},
                worst_deg=round(min(tip.values()), 1), worst_acc=round(min(acc.values()), 2))

base_sel = [i for i in items if not i["optional"]]
R = dict(without_display=summary(base_sel), with_display=summary(items))
R["no_ballast"] = summary([i for i in base_sel if not i["name"].startswith("Ballast")])
# group masses
cls = defaultdict(float)
for i in items:
    k = i["name"]
    if k.startswith(("Skirt", "Tower", "Bumper", "LED diffuser", "Head cap", "Pan servo cover", "Camera pod")):
        cls["shell (printed)"] += i["mass"]
    elif k.startswith(("Bottom plate", "Middle plate", "Upper plate")):
        cls["plates"] += i["mass"]
    elif k.startswith("Ballast"):
        cls["ballast"] += i["mass"]
    elif k.startswith(("Motor JGB37", "Wheel")):
        cls["motors + wheels"] += i["mass"]
    elif i["kind"] == "fastener" or k.startswith(("Screw", "Nut", "Washer", "Insert", "Set screw")):
        cls["fasteners + inserts"] += i["mass"]
    elif i["kind"] == "printed":
        cls["printed brackets / blocks"] += i["mass"]
    elif k.startswith("Mast tube"):
        cls["mast tube"] += i["mass"]
    elif i["optional"]:
        cls["optional display"] += i["mass"]
    else:
        cls["electronics + other bought parts"] += i["mass"]
R["mass_by_class_g"] = {k: round(v) for k, v in sorted(cls.items(), key=lambda kv: -kv[1])}
R["items"] = sorted([dict(name=i["name"], g=round(i["mass"], 1), x=round(i["x"], 1), h=round(i["y"], 1), z=round(i["z"], 1)) for i in items], key=lambda d: -d["g"])

# ------------------------------------------------------------------ clearances
def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform()
    return d.Value()
def find(prefix):
    return [m for m in META if m["name"].startswith(prefix)]
def comp_of(prefix):
    return cq.Compound.makeCompound([shape(m["i"]) for m in find(prefix)])
lowest = min(((shape(m["i"]).BoundingBox().ymin + p.P), m["name"]) for m in META if not m["name"].startswith("Wheel"))
R["ground_clearance_mm"] = dict(value=round(lowest[0], 2), lowest_part=lowest[1], requirement=20.0)
gaps = {}
gaps["tyre FR to skirt"] = dist(comp_of("Wheel 70x40 FR | tyre"), comp_of("Skirt + lid quadrant front-right"))
gaps["tyre FR to motor block (cap)"] = dist(comp_of("Wheel 70x40 FR | tyre"), comp_of("Motor cap FR"))
gaps["tyre FR to bottom plate"] = dist(comp_of("Wheel 70x40 FR | tyre"), comp_of("Bottom plate"))
gaps["wheel hub FR to face screws"] = dist(comp_of("Wheel 70x40 FR | hub"), comp_of("Screw M3x6 button face FR"))
gaps["encoder FR to centre ballast"] = dist(comp_of("Motor JGB37-520 12V 110rpm encoder FR"), comp_of("Ballast centre block"))
gaps["front ballast to motor cap FR"] = dist(comp_of("Ballast front bar"), comp_of("Motor cap FR"))
gaps["lidar to tower"] = dist(comp_of("YDLIDAR X4"), comp_of("Tower segment 1"))
gaps["camera pod to e-stop (pan 0)"] = dist(comp_of("Camera pod"), comp_of("Emergency stop 30 mm |"))
gaps["pan servo horn to cover"] = dist(comp_of("Pan servo MG90S horn"), comp_of("Pan servo cover"))
R["gaps_mm"] = {k: round(v, 2) for k, v in gaps.items()}

# ------------------------------------------------------------------ lidar occlusion by the tower (scan plane ~ middle of the rotating head)
lid = shape(find("YDLIDAR X4")[0]["i"])
lb = lid.BoundingBox()
head_c = (0.0, 67.21 + 10.0)                         # rotating head centre (x, z) from your lidar model
scan_y = 121.5 + 12.0 + 3.16 - 3.16                  # ~12 mm above the base of the rotating head
sec = HS.section_at(scan_y)
cxs, czs, w, d, r = sec[0], sec[1], sec[2], sec[3], sec[4]
angs = []
for k in range(720):
    t = 2 * math.pi * k / 720
    # rounded-rectangle boundary sample
    px = max(-w / 2, min(w / 2, (w / 2 + 50) * math.cos(t)))
    pz = max(-d / 2, min(d / 2, (d / 2 + 50) * math.sin(t)))
    angs.append(math.degrees(math.atan2(px - head_c[0], head_c[1] - (czs + pz))))
a0, a1 = min(angs), max(angs)
R["lidar"] = dict(scan_plane_y=round(scan_y, 1), height_above_floor=round(scan_y + p.P, 1), head_centre_xz=head_c,
                  tower_blocked_deg=round(a1 - a0, 1),
                  note="sector behind the robot centred on 180 deg; mask it in the lidar driver (ydlidar_ros2_driver: angle_min/angle_max or ignore_array)")

# ------------------------------------------------------------------ drive
m_kg = R["without_display"]["mass_kg"]
r = p.WD / 2 / 1000
crr = 0.03
kgcm = 0.0980665
def req(slope):
    F = m_kg * G * (math.sin(math.radians(slope)) + crr * math.cos(math.radians(slope)))
    return F * r / 4 / kgcm
def pivot(mu):
    rr = math.hypot(p.AXLE_Z, p.WHEEL_XC) / 1000
    M = mu * m_kg * G * rr
    return M / (4 * p.WHEEL_XC / 1000) * r / kgcm
R["drive"] = dict(mass_kg=m_kg, per_wheel_load_kg=round(m_kg / 4, 2),
                  torque_kgcm_per_motor={"flat": round(req(0), 2), "2 deg": round(req(2), 2), "5 deg ramp": round(req(5), 2),
                                         "pivot mu 0.5": round(pivot(0.5), 2), "pivot mu 0.7": round(pivot(0.7), 2), "pivot mu 0.9": round(pivot(0.9), 2)},
                  speed_m_s_at_85rpm=round(85 * 2 * math.pi * r / 60, 2), speed_m_s_no_load_110rpm=round(110 * 2 * math.pi * r / 60, 2))

# ------------------------------------------------------------------ mast (tube alone, conservative: tower shell adds stiffness)
E = 69e3
od, t = p.TUBE_OD, p.TUBE_T
I = math.pi / 64 * (od ** 4 - (od - 2 * t) ** 4)
L = p.TUBE_L
head_g = sum(i["mass"] for i in items if i["y"] - p.P > p.TUBE_Y1 - 40 and not i["optional"])
k = 3 * E * I / L ** 3
tube_g = [i["mass"] for i in items if i["name"] == "Mast tube"][0]
m_eff = head_g / 1000 + 0.236 * tube_g / 1000
R["mast"] = dict(I_mm4=round(I), k_N_per_mm=round(k, 1), head_mass_g=round(head_g), first_mode_Hz_tube_only=round(1 / (2 * math.pi) * math.sqrt(k * 1000 / m_eff), 1),
                 note="tube alone; the tower shell and ribs make the real mast much stiffer")
# heights
R["heights_above_floor_mm"] = dict(plate_underside=p.P, middle_plate_top=p.MID_Y1 + p.P, upper_plate_top=p.TOP_Y1 + p.P, lid_top=p.LID_Y1 + p.P,
                                   tower_top=p.HEAD_Y1 + p.P, camera_axis=round(p.AXIS_Y + p.P, 1),
                                   overall=round(max(shape(m["i"]).BoundingBox().ymax for m in META) + p.P, 1))
allbb = cq.Compound.makeCompound([shape(m["i"]) for m in META]).BoundingBox()
R["footprint_mm"] = dict(width_x=round(allbb.xlen, 1), length_z=round(allbb.zlen, 1))
json.dump(R, open(f"{OUT}/analysis.json", "w"), indent=1)
print(json.dumps({k: v for k, v in R.items() if k != "items"}, indent=1))
