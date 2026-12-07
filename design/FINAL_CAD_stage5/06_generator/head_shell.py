"""Mast, head (pan-tilt camera, e-stop) and the Relay-style shell."""
import math
import cadquery as cq
from cadquery import Vector as V
import params as p
from geo import *
from parts_core import Part, hole, HOLES, COL
import modules as M
from chassis import add, add_module, mods_place, PARTS

CZ = p.MAST_Z

# ------------------------------------------------------------------ tower section (piecewise linear: bottom -> 560 -> top)
TOWER_Y0 = None
def tower_sections(inset=0.0):
    y0, y1 = p.LID_Y1, p.HEAD_Y1
    yb = 560.0
    wb, db, rb, czb = p.TOWER_BOT
    wt, dt, rt, czt = p.TOWER_TOP
    def s(w, d, r, cz, y):
        return (0.0, cz, w - 2 * inset, d - 2 * inset, max(r - inset, 1.0), y)
    return [s(wb, db, rb, czb, y0), s(wt, dt, rt, czt, yb), s(wt, dt, rt, czt, y1)]

def section_at(y, inset=0.0):
    secs = tower_sections(inset)
    pairs = list(zip(secs, secs[1:]))
    a, b = pairs[0] if y < secs[0][5] else pairs[-1]
    for a1, b1 in pairs:
        if a1[5] <= y <= b1[5]:
            a, b = a1, b1
    t = (y - a[5]) / (b[5] - a[5])
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(5)) + (y,)

def tower_solid(inset, ylo=None, yhi=None):
    secs = tower_sections(inset)
    if ylo is not None:
        secs = [section_at(ylo, inset)] + [s for s in secs if ylo < s[5] < yhi] + [section_at(yhi, inset)]
    return loft_y(secs)

# ------------------------------------------------------------------ mast
def build_mast():
    g = "Mast & head/mast"
    y0 = p.TOP_Y1
    # base clamp (printed)
    flange = rbox(-52, 52, y0, y0 + 8, CZ - 42, CZ + 42, 10)
    collar = Cy(0, y0, CZ, 50, 35)
    ears = Bx(-9, 9, y0 + 12, y0 + 32, CZ - 34, CZ - 18)
    gus = []
    for ang in (0, -90, 180):
        tri = cq.Workplane("XY").polyline([(24, 0), (41, 0), (24, 20)]).close().extrude(4).val()   # local x radial, y up, z thickness
        tri = tri.translate(V(0, 0, -2)).rotate(V(0, 0, 0), V(0, 1, 0), ang).translate(V(0, y0 + 8, CZ))
        gus.append(tri)
    bc = fuse(flange, collar, ears, *gus)
    bc = cut(bc, Cy(0, y0 - 0.1, CZ, p.TUBE_OD + 0.3, 36), Bx(-1, 1, y0 + 10, y0 + 36, CZ - 35, CZ - 14),
             Cx(-10, y0 + 22, CZ - 28, 4.5, 20))
    fl_holes = [(sx * 42.0, CZ + sz * 30.0) for sx in (-1, 1) for sz in (-1, 1)]
    for x, z in fl_holes:
        bc = bc.cut(Cy(x, y0 - 0.1, z, 4.5, 9))
    add("Mast base clamp", g, "printed", "PETG", COL["petg"], bc, "Mast base clamp (printed PETG)", fill=0.6)
    for i, (x, z) in enumerate(fl_holes, 1):
        add(f"Screw M4x16 SHCS mast base {i}", g, "fastener", "stainless A2", COL["screw"], screw("shcs", 4.0, 16.0, (x, y0 + 8, z), (0, -1, 0)),
            "Screw M4x16 socket head ISO 4762", allow=("Nut",))
        add(f"Nut M4 nylock mast base {i}", g, "fastener", "stainless A2", COL["screw"], nut(4.0, (x, p.TOP_Y0, z), (0, -1, 0), nylock=True),
            "Nut M4 nylock DIN 985", allow=("Screw",))
        add(f"Washer M4 mast base {i}", g, "fastener", "stainless A2", COL["screw"], washer(4.0, (x, p.TOP_Y0, z), (0, -1, 0)),
            "Washer M4 ISO 7089", allow=("Nut", "Screw"))
        hole("upper", f"U-MB{i}", x, z, 4.5, "through", "M4x16 SHCS from top + washer + nylock below", "mast base clamp (takes the mast bending moment)",
             Cy(x, p.TOP_Y0 - 0.1, z, 4.5, 3.2))
    hole("upper", "U-MC", 0.0, CZ, 20.0, "through", "-", "cables down the mast tube", Cy(0.0, p.TOP_Y0 - 0.1, CZ, 20.0, 3.2))
    add("Screw M4x20 SHCS base pinch", g, "fastener", "stainless A2", COL["screw"], screw("shcs", 4.0, 20.0, (9.0, y0 + 22, CZ - 28), (-1, 0, 0)),
        "Screw M4x20 socket head ISO 4762", allow=("Nut",))
    add("Nut M4 nylock base pinch", g, "fastener", "stainless A2", COL["screw"], nut(4.0, (-9.0, y0 + 22, CZ - 28), (-1, 0, 0), nylock=True),
        "Nut M4 nylock DIN 985", allow=("Screw",))
    # tube with a side cable hole near the top (inside the tower)
    tube = Cy(0, p.TUBE_Y0, CZ, p.TUBE_OD, p.TUBE_L).cut(Cy(0, p.TUBE_Y0 - 0.1, CZ, p.TUBE_OD - 2 * p.TUBE_T, p.TUBE_L + 0.2))
    tube = tube.cut(Cx(0, p.TUBE_Y1 - 48.0, CZ, 10.0, 20.0))
    add("Mast tube", g, "tube", "Al 6063-T6", COL["silver"], tube, "Mast tube aluminium 6063 30 x 2 x 650 (cut + 10 mm side hole)")
    # head mount (printed): collar socket + plate
    hy0 = p.HEAD_Y0
    collar = Cy(0, hy0 - p.HEAD_COLLAR_H, CZ, 50, p.HEAD_COLLAR_H)
    plate = rbox(-p.HEAD_PLATE[0] / 2, p.HEAD_PLATE[0] / 2, hy0, hy0 + p.HEAD_PLATE[2], CZ - p.HEAD_PLATE[1] / 2, CZ + p.HEAD_PLATE[1] / 2, 10)
    ears = Bx(-9, 9, hy0 - 24, hy0 - 6, CZ - 34, CZ - 18)
    hm = fuse(collar, plate, ears)
    hm = cut(hm, Cy(0, hy0 - p.HEAD_COLLAR_H - 0.1, CZ, p.TUBE_OD + 0.3, p.HEAD_COLLAR_H + 0.1),
             Bx(-1, 1, hy0 - p.HEAD_COLLAR_H - 0.1, hy0 - 2, CZ - 35, CZ - 14), Cx(-10, hy0 - 15, CZ - 28, 4.5, 20),
             Cy(p.ESTOP_X, hy0 - 0.1, CZ, 16.4, 7), Cy(40.0, hy0 - 0.1, CZ, 12.0, 7))
    ins_pts = [(-18.5, CZ), (28.0, CZ)] + [(sx * 72.0, CZ + sz * 30.0) for sx in (-1, 1) for sz in (-1, 1)]
    for x, z in ins_pts:
        hm = hm.cut(Cy(x, hy0 + p.HEAD_PLATE[2] - 7.0, z, insert_hole(3.0), 7.1))
    add("Head mount (top clamp)", g, "printed", "PETG", COL["petg"], hm, "Head mount / top clamp (printed PETG)", fill=0.6)
    for i, (x, z) in enumerate(ins_pts, 1):
        add(f"Insert M3 head mount {i}", g, "fastener", "brass", COL["brass"], heat_insert(3.0, (x, p.HEAD_Y1, z), axis=(0, -1, 0)),
            "Heat-set insert M3 x 5.7", allow=("Head mount", "Screw"))
    add("Screw M4x20 SHCS head pinch", g, "fastener", "stainless A2", COL["screw"], screw("shcs", 4.0, 20.0, (9.0, hy0 - 15, CZ - 28), (-1, 0, 0)),
        "Screw M4x20 socket head ISO 4762", allow=("Nut",))
    add("Nut M4 nylock head pinch", g, "fastener", "stainless A2", COL["screw"], nut(4.0, (-9.0, hy0 - 15, CZ - 28), (-1, 0, 0), nylock=True),
        "Nut M4 nylock DIN 985", allow=("Screw",))
    return ins_pts

# ------------------------------------------------------------------ head
def build_head():
    g = "Mast & head/head"
    ax_x, zc = p.PAN_X, CZ
    y0 = p.CAP_Y1
    S = p.SERVO_Y
    # e-stop on the cap: head above, threaded stem + ring nut + NC contact block below the head plate
    add_module("Emergency stop 30 mm", "Safety & UI", mods_place(M.estop(), p.ESTOP_X, y0, zc), "Emergency stop mushroom 30 mm, NC", 30.0)
    stem = Cy(p.ESTOP_X, p.HEAD_Y0 - 6.0, zc, 15.8, y0 - (p.HEAD_Y0 - 6.0))
    ring = Cy(p.ESTOP_X, p.HEAD_Y0 - 3.5, zc, 21.0, 3.5).cut(Cy(p.ESTOP_X, p.HEAD_Y0 - 3.6, zc, 15.9, 3.7))
    blk = Bx(p.ESTOP_X - 10, p.ESTOP_X + 10, p.HEAD_Y0 - 30.0, p.HEAD_Y0 - 6.0, zc - 9, zc + 9)
    add_module("Emergency stop 30 mm stem", "Safety & UI", [("threaded stem", stem, COL["dark"]), ("ring nut", ring, COL["steel"]),
                                                          ("NC contact block", blk, (0.85, 0.85, 0.85))], "Emergency stop mushroom 30 mm, NC (detail)", 0.0)
    # pan servo
    sv = mods_place([q for q in M.mg90s() if q[0] != "horn screw"], ax_x + 5.8, S, zc)
    sv = [(n, s.cut(Cy(ax_x, S + 21.3, zc, 2.5, 8.0)) if n == "output shaft" else s, c) for n, s, c in sv]
    add_module("Pan servo MG90S", g, [q for q in sv if not q[0].startswith("horn")], "Servo MG90S metal gear", 13.4)
    add_module("Pan servo MG90S horn", g, [q for q in sv if q[0].startswith("horn")], "Servo MG90S metal gear (detail)", 0.0, moving="pan")
    # cradle (printed)
    cx_s = ax_x + 5.8
    base = rbox(-24.0, 32.0, y0, S, zc - 9.0, zc + 9.0, 2.0)
    posts = [Bc(cx_s + s * 14.3, S, zc, 5.6, 15.4, 12.2) for s in (-1, 1)]
    cr = fuse(base, *posts)
    cr = cr.cut(Bc(cx_s + 14.0, S + 2.6, zc, 20.0, 3.2, 5.6))
    for s in (-1, 1):
        cr = cr.cut(Cy(cx_s + s * 14.3, S + 7.0, zc, 1.8, 9.0))
    for x in (-18.5, 28.0):
        cr = cr.cut(csk_cutter(3.0, x, S, zc, 3.2, up=False))
    add("Pan servo cradle", g, "printed", "PETG", COL["petg_dark"], cr, "Pan servo cradle (printed PETG)", fill=0.8)
    for i, x in enumerate((-18.5, 28.0), 1):
        add(f"Screw M3x10 CSK cradle {i}", g, "fastener", "stainless A2", COL["screw"], screw("csk", 3.0, 10.0, (x, S, zc), (0, -1, 0)),
            "Screw M3x10 countersunk ISO 10642", allow=("Insert", "Head mount"))
    for i, s in enumerate((-1, 1), 1):
        add(f"Screw M2x8 pan servo flange {i}", g, "fastener", "stainless A2", COL["screw"], screw("pan", 2.0, 8.0, (cx_s + s * 14.3, S + 17.8, zc), (0, -1, 0)),
            "Screw M2x8 pan head ISO 7045", allow=("Pan servo cradle", "Pan servo MG90S"))
    # pan-tilt bracket (printed), moving with pan
    by = p.BRACKET_Y
    A = p.AXIS_Y
    hole_l = Cx(-30.0, A, zc, 12.3, 10).fuse(Cx(-30.0, A - 6.8, zc, 6.4, 10))
    bp = Bx(-26.5, 26.5, by, by + 2.5, zc - 13, zc + 13).cut(Cy(ax_x, by - 1, zc, 2.7, 5))
    al = Bx(-26.5, -24.0, by + 2.5, by + 45.5, zc - 13, zc + 13).cut(hole_l)
    ar = Bx(24.0, 26.5, by + 2.5, by + 45.5, zc - 13, zc + 13).cut(Cx(23.5, A, zc, 3.2, 4.0))
    lug_y = [A - 5.8 - 14.3, A - 5.8 + 14.3]
    lugs = fuse(*[Bc(-28.85, y - 2.8, zc, 4.7, 5.6, 12.2) for y in lug_y]).cut(comp([Cx(-31.3, y, zc, 2.0, 4.9) for y in lug_y]))
    bracket = fuse(bp, al, ar, lugs)
    add("Pan-tilt bracket", g, "printed", "PETG", COL["petg_dark"], bracket, "Pan-tilt U bracket (printed PETG)", moving="pan", fill=1.0)
    add("Screw M2.5x6 pan bracket hub", g, "fastener", "stainless A2", COL["screw"], screw("pan", 2.5, 6.0, (ax_x, by + 2.5, zc), (0, -1, 0)),
        "Screw M2.5x6 pan head ISO 7045", moving="pan", allow=("Pan servo",))
    # tilt servo on the left arm
    ts = mods_place([q for q in M.mg90s() if q[0] != "horn screw"], -49.0, A - 5.8, zc, rot=(0, 0, 1, -90))
    add_module("Tilt servo MG90S", g, [q for q in ts if not q[0].startswith("horn")], "Servo MG90S metal gear", 13.4, moving="pan",
               allow=("Pan-tilt bracket", "Camera pod"))
    horn = [(n, s.cut(comp([Cx(-24.5, y, zc, 2.0, 2.4) for y in (A - 8.0, A - 14.5)])) if n == "horn arm" else s, c) for n, s, c in ts if n.startswith("horn")]
    add_module("Tilt servo MG90S horn", g, horn, "Servo MG90S metal gear (detail)", 0.0, moving="tilt", allow=("Pan-tilt bracket", "Tilt servo"))
    for i, y in enumerate(lug_y, 1):
        add(f"Screw M2x7 tilt servo {i}", g, "fastener", "stainless A2", COL["screw"], screw("pan", 2.0, 7.0, (-33.6, y, zc), (1, 0, 0)),
            "Screw M2x7 pan head ISO 7045", moving="pan", allow=("Pan-tilt bracket", "Tilt servo"))
    # camera + holders, moving with tilt
    cam = mods_place([q for q in M.usb_camera() if q[0] != "USB cable"], 0.0, A, zc - 5.8)
    add_module("USB camera 1080p (low-light)", g, cam, "USB camera board 1080p, fixed focus, good low light", 15.0, moving="tilt")
    right = Bc(19.2, A - 6.0, -62.0, 6.4, 12.0, 9.2).cut(Bc(17.5, A - 7.0, -65.0, 3.4, 14.0, 2.0)).cut(Cx(17.4, A, zc, 3.0, 5.1))
    left = Bc(-19.2, A - 18.0, -62.0, 6.4, 13.5, 9.2).cut(Bc(-17.6, A - 19.0, -65.0, 3.2, 15.5, 2.0))
    left = left.cut(comp([Cx(-22.5, y, zc, 2.2, 7.0) for y in (A - 8.0, A - 14.5)]))
    add("Camera pivot block", g, "printed", "PETG", COL["petg_dark"], right, "Camera pivot block (printed PETG)", moving="tilt", allow=("USB camera",))
    add("Camera clamp", g, "printed", "PETG", COL["petg_dark"], left, "Camera clamp (printed PETG)", moving="tilt", allow=("USB camera",))
    for i, y in enumerate((A - 8.0, A - 14.5), 1):
        add(f"Screw M2x8 camera clamp {i}", g, "fastener", "stainless A2", COL["screw"], screw("pan", 2.0, 8.0, (-16.0, y, zc), (-1, 0, 0)),
            "Screw M2x8 pan head ISO 7045", moving="tilt", allow=("Camera clamp", "Tilt servo"))
    piv = Cx(26.5, A, zc, 6.0, 2.0).fuse(Cx(17.5, A, zc, 3.0, 9.0))
    add("Screw M3x10 pivot", g, "fastener", "stainless A2", COL["screw"], piv, "Screw M3x10 pan head ISO 7045 (pivot)", moving="tilt",
        allow=("Pan-tilt bracket", "Camera pivot"))

# ------------------------------------------------------------------ shell
def build_shell(ins_pts, lidar_bb):
    g = "Shell"
    W = COL["shell"]
    # ---------------- skirt + lid (one solid, then split in 4 quadrants)
    ylid = p.LID_Y1
    outer = rbox(-p.SKIRT_HX, p.SKIRT_HX, 0.0, ylid, -p.SKIRT_HZ, p.SKIRT_HZ, p.SKIRT_R, top_fillet=10.0)
    t = p.SKIRT_T
    inner = rbox(-p.SKIRT_HX + t, p.SKIRT_HX - t, -1.0, p.LID_Y0, -p.SKIRT_HZ + t, p.SKIRT_HZ - t, p.SKIRT_R - t)
    sk = outer.cut(inner)
    cuts = []
    b = lidar_bb
    cuts.append(rbox(b.xmin - 2, b.xmax + 2, p.LID_Y0 - 1, ylid + 1, b.zmin - 2, b.zmax + 2, 8))                 # lidar
    s0 = tower_sections(p.TOWER_T)[0]
    cuts.append(rbox(-s0[2] / 2, s0[2] / 2, p.LID_Y0 - 1, ylid + 1, s0[1] - s0[3] / 2, s0[1] + s0[3] / 2, s0[4]))  # tower opening
    cuts.append(rbox(47, 73, p.LID_Y0 - 1, ylid + 1, 30, 50, 2))                                                   # switch
    for z in (34.0, 48.0, 62.0):
        cuts.append(Cy(-60.0, p.LID_Y0 - 1, z, 10.5, 5))
    cuts.append(Cy(-60.0, p.LID_Y0 - 1, 82.0, 13.0, 5))
    cuts.append(Cy(60.0, p.LID_Y0 - 1, 80.0, 14.0, 5))
    for x, z in p.STANDOFFS:
        cuts.append(Cy(x, p.LID_Y0 - 0.1, z, 7.5, 2.0))
    lid_pts = [(sx * 60.0, sz * 108.0) for sx in (-1, 1) for sz in (-1, 1)]
    for x, z in lid_pts:
        cuts.append(csk_cutter(3.0, x, ylid, z, 3.0, up=False))
    for xs in (-32.0, 32.0):                                                                                  # ultrasonic windows
        for dx in (-13.0, 13.0):
            cuts.append(Cz(xs + dx, p.MID_Y1 + 2.5 + 10.0, p.SKIRT_HZ - 5, 20.0, 10))
    for zs in (-1, 1):                                                                                        # LED light slots
        cuts.append(Bx(-100, 100, 33, 37, zs * p.SKIRT_HZ - 6 if zs > 0 else -p.SKIRT_HZ - 1, zs * p.SKIRT_HZ + 1 if zs > 0 else -p.SKIRT_HZ + 6))
    for xs in (-1, 1):
        cuts.append(Bx(xs * p.SKIRT_HX - 6 if xs > 0 else -p.SKIRT_HX - 1, xs * p.SKIRT_HX + 1 if xs > 0 else -p.SKIRT_HX + 6, 33, 37, -88, 88))
    brace_pts = [(sx * 79.0, sz) for sx in (-1, 1) for sz in (-1, 1)]
    for x, sz in brace_pts:
        cuts.append(Cz(x, 44.0, (sz * p.SKIRT_HZ - 6) if sz > 0 else (-p.SKIRT_HZ - 1), 3.4, 7))
    sk = cut(sk, *cuts)
    q = 0
    for sx in (-1, 1):
        for sz in (1, -1):
            box = Bx(min(0, sx * 200), max(0, sx * 200), -5, 200, min(0, sz * 200), max(0, sz * 200))
            piece = sk.intersect(box)
            nm = {(-1, 1): "front-right", (1, 1): "front-left", (-1, -1): "rear-right", (1, -1): "rear-left"}[(sx, sz)]
            add(f"Skirt + lid quadrant {nm}", g + "/skirt", "shell", "PETG", W, piece, "Skirt + lid quadrant (printed PETG, white)")
    for i, (x, z) in enumerate(lid_pts, 1):
        add(f"Screw M3x10 CSK lid {i}", g + "/skirt", "fastener", "stainless A2", COL["screw"], screw("csk", 3.0, 10.0, (x, ylid, z), (0, -1, 0)),
            "Screw M3x10 countersunk ISO 10642", allow=("Nut",))
        add(f"Nut M3 nylock lid {i}", g + "/skirt", "fastener", "stainless A2", COL["screw"], nut(3.0, (x, p.TOP_Y0, z), (0, -1, 0), nylock=True),
            "Nut M3 nylock DIN 985", allow=("Screw",))
        hole("upper", f"U-LID{i}", x, z, 3.4, "through", "M3x10 CSK from the lid + nylock", "shell lid", Cy(x, p.TOP_Y0 - 0.1, z, 3.4, 3.2))
    band = rbox(-p.SKIRT_HX - 2, p.SKIRT_HX + 2, 6.0, 30.0, -p.SKIRT_HZ - 2, p.SKIRT_HZ + 2, p.SKIRT_R + 2).cut(
        rbox(-p.SKIRT_HX, p.SKIRT_HX, 5.9, 30.1, -p.SKIRT_HZ, p.SKIRT_HZ, p.SKIRT_R))
    for x, sz in brace_pts:
        pass
    add("Bumper band", g + "/skirt", "shell", "TPU 95A", COL["dark"], band, "Bumper band (printed TPU, dark grey)")
    ring = rbox(-p.SKIRT_HX - 1.5, p.SKIRT_HX + 1.5, 31.0, 39.0, -p.SKIRT_HZ - 1.5, p.SKIRT_HZ + 1.5, p.SKIRT_R + 1.5).cut(
        rbox(-p.SKIRT_HX, p.SKIRT_HX, 30.9, 39.1, -p.SKIRT_HZ, p.SKIRT_HZ, p.SKIRT_R))
    add("LED diffuser ring", g + "/skirt", "shell", "PETG", (0.85, 0.95, 0.97), ring, "LED diffuser ring (printed clear/white PETG)")
    strip = rbox(-p.SKIRT_HX + t, p.SKIRT_HX - t, 33.5, 36.5, -p.SKIRT_HZ + t, p.SKIRT_HZ - t, p.SKIRT_R - t).cut(
        rbox(-p.SKIRT_HX + t + 0.6, p.SKIRT_HX - t - 0.6, 33.4, 36.6, -p.SKIRT_HZ + t + 0.6, p.SKIRT_HZ - t - 0.6, p.SKIRT_R - t - 0.6))
    add("WS2812B LED strip", g + "/skirt", "purchased", "module", COL["teal"], strip, "WS2812B LED strip 60 LED/m, 1 m", mass_g=25.0)
    # ---------------- braces from the bottom plate to the skirt (4)
    for i, (x, sz) in enumerate(brace_pts, 1):
        z0, z1 = (106.0, p.SKIRT_HZ - t) if sz > 0 else (-(p.SKIRT_HZ - t), -106.0)
        x0, x1 = x - 7, x + 7
        br = fuse(Bx(x0, x1, p.T_PLATE, 18.0, z0, z1), Bx(x0, x1, 18.0, 48.0, (z1 - 4) if sz > 0 else z0, z1 if sz > 0 else (z0 + 4)))
        zb = sz * 110.0
        br = br.cut(Cy(x, p.T_PLATE - 0.1, zb, insert_hole(3.0), 7.0))
        zw = sz * (p.SKIRT_HZ - t)
        br = br.cut(Cz(x, 44.0, zw - (7.0 if sz > 0 else 0.0), insert_hole(3.0), 7.0))
        br = br.cut(Bx(x0 - 1, x1 + 1, 32.5, 37.5, z1 - 1.5, z1 + 0.1) if sz > 0 else Bx(x0 - 1, x1 + 1, 32.5, 37.5, z0 - 0.1, z0 + 1.5))
        add(f"Skirt brace {i}", g + "/skirt", "printed", "PETG", COL["petg_dark"], br, "Skirt brace (printed PETG)", fill=0.7)
        add(f"Insert M3 brace plate {i}", g + "/skirt", "fastener", "brass", COL["brass"], heat_insert(3.0, (x, p.T_PLATE, zb), axis=(0, 1, 0)),
            "Heat-set insert M3 x 5.7", allow=("Skirt brace", "Screw"))
        add(f"Insert M3 brace skirt {i}", g + "/skirt", "fastener", "brass", COL["brass"], heat_insert(3.0, (x, 44.0, zw), axis=(0, 0, -sz)),
            "Heat-set insert M3 x 5.7", allow=("Skirt brace", "Screw"))
        add(f"Screw M3x10 CSK brace plate {i}", g + "/skirt", "fastener", "stainless A2", COL["screw"], screw("csk", 3.0, 10.0, (x, 0.0, zb), (0, 1, 0)),
            "Screw M3x10 countersunk ISO 10642", allow=("Insert", "Skirt brace"))
        add(f"Screw M3x8 button brace skirt {i}", g + "/skirt", "fastener", "stainless A2", COL["screw"], screw("btn", 3.0, 8.0, (x, 44.0, sz * p.SKIRT_HZ), (0, 0, -sz)),
            "Screw M3x8 button head ISO 7380", allow=("Insert", "Skirt brace", "Skirt + lid", "Bumper"))
        hole("bottom", f"B-BR{i}", x, zb, 3.4, "CSK 90 deg from underside", "M3x10 CSK into insert", "skirt brace", csk_cutter(3.0, x, 0.0, zb, 3.2, up=True))
    # ---------------- tower (4 printed segments, 3 joint sleeves, 3 ribs on the mast)
    y0, y1 = p.LID_Y1, p.HEAD_Y1
    n = p.TOWER_SPLITS
    seams = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    win = Bx(-78.0, 78.0, 635.0, 725.0, -40.0, 0.0)
    for k in range(n):
        a, b2 = seams[k], seams[k + 1]
        seg = tower_solid(0.0, a, b2).cut(tower_solid(p.TOWER_T, a - 1, b2 + 1))
        if k == n - 1:
            seg = seg.cut(win)
        add(f"Tower segment {k + 1}", g + "/tower", "shell", "PETG", COL["silver"], seg, "Tower segment (printed PETG, silver)")
    for k in range(1, n):
        ys = seams[k]
        sl = tower_solid(p.TOWER_T, ys - 8, ys + 8).cut(tower_solid(p.TOWER_T + 2.0, ys - 9, ys + 9))
        add(f"Tower joint sleeve {k}", g + "/tower", "shell", "PETG", COL["petg_dark"], sl, "Tower joint sleeve (printed PETG)")
        sec = section_at(ys, p.TOWER_T + 2.0)
        _, czs, w, d, r, _ = sec
        ring = Cy(0, ys - 6, CZ, 42.0, 12.0)
        arms = [Bx(14.0, w / 2 - 0.5, ys - 5, ys + 5, CZ - 3, CZ + 3), Bx(-(w / 2 - 0.5), -14.0, ys - 5, ys + 5, CZ - 3, CZ + 3),
                Bx(-3, 3, ys - 5, ys + 5, CZ + 14.0, czs + d / 2 - 0.5), Bx(-3, 3, ys - 5, ys + 5, czs - d / 2 + 0.5, CZ - 14.0)]
        d45 = V(math.sqrt(0.5), 0, math.sqrt(0.5))
        rib = fuse(ring, *arms).cut(Cy(0, ys - 6.1, CZ, p.TUBE_OD + 0.3, 12.2)).cut(cq.Solid.makeCylinder(1.25, 25, V(0, ys, CZ), d45))
        add(f"Tower rib {k}", g + "/tower", "printed", "PETG", COL["petg_dark"], rib, "Tower rib / mast collar (printed PETG)", fill=0.8)
        add(f"Set screw M3x6 rib {k}", g + "/tower", "fastener", "stainless A2", COL["screw"], cq.Solid.makeCylinder(1.5, 6.0, V(15.1 * math.sqrt(0.5), ys, CZ + 15.1 * math.sqrt(0.5)), d45), "Set screw M3x6 ISO 4026",
            allow=("Tower rib",))
    # ---------------- head cap plate
    _, czt, wt, dt, rt, _ = tower_sections(0.0)[-1]
    cap = rbox(-wt / 2, wt / 2, p.HEAD_Y1, p.CAP_Y1, czt - dt / 2, czt + dt / 2, rt)
    cap = cap.cut(Cy(p.ESTOP_X, p.HEAD_Y1 - 0.1, CZ, 16.4, 3)).cut(Cy(40.0, p.HEAD_Y1 - 0.1, CZ, 12.0, 3))
    for x, z in ins_pts[:2]:
        cap = cap.cut(Cy(x, p.HEAD_Y1 - 0.1, z, 3.4, 3))
    for x, z in ins_pts[2:]:
        cap = cap.cut(csk_cutter(3.0, x, p.CAP_Y1, z, 3.0, up=False))
    add("Head cap plate", g + "/head", "shell", "PETG", COL["silver"], cap, "Head cap plate (printed PETG, silver)")
    for i, (x, z) in enumerate(ins_pts[2:], 1):
        add(f"Screw M3x8 CSK cap {i}", g + "/head", "fastener", "stainless A2", COL["screw"], screw("csk", 3.0, 8.0, (x, p.CAP_Y1, z), (0, -1, 0)),
            "Screw M3x8 countersunk ISO 10642", allow=("Insert", "Head mount"))
    # ---------------- fixed pan servo cover
    S = p.SERVO_Y
    cov = rbox(-28.0, 36.0, p.CAP_Y1, S + 22.2, CZ - 13.0, CZ + 13.0, 5).cut(rbox(-26.0, 34.0, p.CAP_Y1 - 1, S + 21.0, CZ - 11.0, CZ + 11.0, 3.5))
    cov = cov.cut(rbox(-8.0, 19.6, S + 20.0, S + 23.0, CZ - 8.5, CZ + 8.5, 2.0))      # servo body passes through the top lip
    cov = cov.cut(Bx(33.0, 37.0, p.CAP_Y1 - 0.1, p.CAP_Y1 + 6.0, CZ - 5.0, CZ + 5.0))    # cable exit (+x)
    add("Pan servo cover", g + "/head", "shell", "PETG", COL["silver"], cov, "Pan servo cover (printed PETG, silver)")

def build_pod():
    """camera pod sized around everything that pans, with a front window; rotates with the pan servo."""
    g = "Shell/head"
    mv = [q for q in PARTS if q.moving in ("pan", "tilt")]
    bb = cq.Compound.makeCompound([q.shape for q in mv]).BoundingBox()
    x0, x1 = bb.xmin - 4.0, bb.xmax + 4.0
    z0, z1 = bb.zmin - 10.0, bb.zmax + 6.0
    y0, y1 = p.BRACKET_Y - 2.5, bb.ymax + 4.0
    pod = rbox(x0, x1, y0, y1, z0, z1, 10.0, top_fillet=8.0).cut(rbox(x0 + 2, x1 - 2, y0 - 1, y1 - 2, z0 + 2, z1 - 2, 8.0))
    floor = rbox(x0 + 2, x1 - 2, y0, p.BRACKET_Y, z0 + 2, z1 - 2, 8.0)
    horn = [q.shape for q in PARTS if q.name.startswith("Pan servo MG90S horn")]
    for h in horn:
        bbh = h.BoundingBox()
        floor = floor.cut(Bx(bbh.xmin - 1, bbh.xmax + 1, bbh.ymin - 1, bbh.ymax + 0.01, bbh.zmin - 1, bbh.zmax + 1))
    floor = floor.cut(Cy(p.PAN_X, y0 - 0.1, CZ, 9.0, 5.0))
    pod = pod.fuse(floor)
    pod = pod.cut(rbox(-18.0, 18.0, p.AXIS_Y - 22.0, p.AXIS_Y + 22.0, z1 - 3, z1 + 1, 4))
    add("Camera pod", g, "shell", "PETG", COL["shell"], pod, "Camera pod (printed PETG, white)", moving="pan", allow=("Pan-tilt bracket",))
    glass = rbox(-17.5, 17.5, p.AXIS_Y - 21.5, p.AXIS_Y + 21.5, z1 - 2.6, z1 - 1.6, 4)
    add("Camera pod window", g, "purchased", "module", (0.15, 0.18, 0.22), glass, "Clear acrylic window 1 mm for the pod", mass_g=2.0, moving="pan")

def build_display():
    g = "Shell/head (optional)"
    zf = section_at(690.0, p.TOWER_T)[1] + section_at(690.0, p.TOWER_T)[3] / 2
    body = Bx(-82.5, 82.5, 630.0, 730.0, zf - 17.5, zf - 2.5)
    glass = Bx(-77.0, 77.0, 636.0, 724.0, zf - 2.5, zf - 2.0)
    add("7in HDMI display (OPTIONAL) | module", g, "optional", "module", COL["black"], body, "7 inch HDMI touch display (OPTIONAL)", mass_g=280.0)
    add("7in HDMI display (OPTIONAL) | glass", g, "optional", "module", COL["glass"], glass, "7 inch HDMI touch display (OPTIONAL) (detail)", mass_g=0.0)
