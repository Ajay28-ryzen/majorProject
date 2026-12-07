"""Physical mounting for the new parts: printed trays, screws, nuts, standoffs, cradles and the holes
that must be drilled in the original plates.  World frame = exported-STEP frame of Bot_Assembly
(mm, Y up, underside of bottom plate y=0, front +Z).  Datasheet-level hardware, not vendor CAD."""
import math
import cadquery as cq
from cadquery import Vector as V
import modules as M
from modules import Bc, Cy, Cx, Cz, comp, cutall, up, C

STEEL = (0.62, 0.64, 0.68)
BLACKOX = (0.18, 0.19, 0.21)
PRINT = (0.14, 0.14, 0.16)
GLUE = (0.95, 0.93, 0.80)

PLATE1_TOP, MID_BOT, MID_TOP, TOP_BOT, TOP_TOP = 3.0, 41.0, 44.0, 82.0, 85.0
MAST_TOP, MAST_PLATE_BOT = 940.0, 935.0

# plate cutters filled by add_mounts(): dict plate_key -> list of solids
PLATE_CUTS = {"bottom": [], "mid": [], "top": [], "mast": []}


# ------------------------------------------------------------------ hardware primitives
def fuse(*shapes):
    r = shapes[0]
    for s in shapes[1:]:
        r = r.fuse(s)
    return r.clean()


def hexnut(x, z, ytop, af, h, bore):
    s = up(cq.Workplane("XY").polygon(6, af / 0.8660254).extrude(h)).translate(V(x, ytop - h, z))
    return s.cut(Cy(x, ytop - h - 0.1, z, bore, h + 0.2))


def screw_pan(x, z, ybase, d, L, hd, hh):
    """vertical pan-head screw, head sitting on y=ybase, shank pointing down"""
    return fuse(Cy(x, ybase, z, hd, hh), Cy(x, ybase - L, z, d, L + 0.01))


def screw_x(y, z, xbase, d, L, hd, hh, direction):
    """screw along X, head sitting on x=xbase, shank going in `direction` (+1 / -1)"""
    if direction > 0:
        return fuse(Cx(xbase - hh, y, z, hd, hh), Cx(xbase, y, z, d, L))
    return fuse(Cx(xbase, y, z, hd, hh), Cx(xbase - L, y, z, d, L + 0.01))


def screw_cs(x, z, ytop, d, L, hd):
    h = (hd - d) / 2
    cone = cq.Solid.makeCone(d / 2, hd / 2, h, V(x, ytop - h, z), V(0, 1, 0))
    return fuse(cone, Cy(x, ytop - L, z, d, L - h + 0.01))


def standoff(x, z, y0, h, od, idd):
    return cutall(Cy(x, y0, z, od, h), Cy(x, y0 - 0.1, z, idd, h + 0.2))


def find(mods, startswith):
    for m in mods:
        if m["name"].startswith(startswith):
            return m
    raise KeyError(startswith)


def cut_part(mod, part_name, cutters, nth=0):
    idx = [i for i, p in enumerate(mod["parts"]) if p[0] == part_name][nth]
    nm, s, col = mod["parts"][idx]
    for c in cutters:
        s = s.cut(c)
    mod["parts"][idx] = (nm, s, col)


def bbox_of(mod, part=None):
    shapes = [s for n, s, c in mod["parts"] if part is None or n == part]
    return cq.Compound.makeCompound(shapes).BoundingBox()


def new_mod(mods, name, parts, group="hardware", through=False, moving=None):
    mods.append(dict(name=name, group=group, parts=parts, through=through, moving=moving))


# ------------------------------------------------------------------ printed board tray + lugs on the middle deck
def board_tray(mods, board_prefix, tray_name, lug_side, lug_pos, centre_pad, lips=(True, True), out=2.5, lip_dz=0.0):
    """printed tray on the middle deck.  Lugs reach `out` mm beyond the tray edge to the screw centre."""
    m = find(mods, board_prefix)
    mb, pb = bbox_of(m), bbox_of(m, "PCB")
    cx, cz = (pb.xmin + pb.xmax) / 2, (pb.zmin + pb.zmax) / 2
    x0, x1 = mb.xmin - 1.2, mb.xmax + 1.2            # tray includes the end walls
    z0, z1 = pb.zmin - 1.5, pb.zmax + 1.5
    base = Bc((x0 + x1) / 2, MID_TOP, (z0 + z1) / 2, x1 - x0, 2.4, z1 - z0)
    pad = Bc(cx, MID_TOP + 2.4, cz, centre_pad[0], 0.6, centre_pad[1])
    parts = [base, pad]
    for end, ex in ((0, mb.xmin), (1, mb.xmax)):
        wx = ex - 1.2 / 2 if end == 0 else ex + 1.2 / 2
        parts.append(Bc(wx, MID_TOP, (z0 + z1) / 2, 1.2, 5.5, z1 - z0))
        if lips[end]:
            lx = ex + 0.7 if end == 0 else ex - 0.7
            parts.append(Bc(lx, MID_TOP + 4.6, cz + lip_dz, 1.4, 0.9, 5.0))
    holes, screws, nuts = [], [], []
    along, reach = 6.0, 3.0
    for p in lug_pos:
        if lug_side in ("-z", "+z"):
            hz = z0 - out if lug_side == "-z" else z1 + out
            hx = p
            zc_, zl = (z0 + hz - reach) / 2 if lug_side == "-z" else (z1 + hz + reach) / 2, abs(out) + reach
            parts.append(Bc(p, MID_TOP, zc_, along, 2.4, zl + 0.02))
        else:
            hx = x0 - out if lug_side == "-x" else x1 + out
            hz = p
            xc_, xl = (x0 + hx - reach) / 2 if lug_side == "-x" else (x1 + hx + reach) / 2, abs(out) + reach
            parts.append(Bc(xc_, MID_TOP, p, xl + 0.02, 2.4, along))
        holes.append(Cy(hx, MID_TOP - 0.1, hz, 3.4, 2.7))
        screws.append(screw_pan(hx, hz, MID_TOP + 2.4, 3.0, 9.0, 5.6, 1.65))
        nuts.append(hexnut(hx, hz, MID_BOT, 5.5, 2.4, 3.0))
        PLATE_CUTS["mid"].append(Cy(hx, MID_BOT - 0.1, hz, 3.4, 3.2))
    tray = fuse(*parts)
    for h in holes:
        tray = tray.cut(h)
    # relief pockets for every pin tail / part of the board that reaches below the PCB underside
    for n, sh, c in m["parts"]:
        if n == "PCB":
            continue
        for so in sh.Solids():
            bb = so.BoundingBox()
            if bb.ymin < MID_TOP + 3.0 - 0.01:
                tray = tray.cut(Bc((bb.xmin + bb.xmax) / 2, bb.ymin - 0.2, (bb.zmin + bb.zmax) / 2,
                                   bb.xmax - bb.xmin + 0.6, bb.ymax - bb.ymin + 0.2, bb.zmax - bb.zmin + 0.6))
    return tray, screws, nuts


def add_mounts(mods):
    for k in PLATE_CUTS:
        PLATE_CUTS[k].clear()
    HL = 3.0

    # ============================================================ 1. battery holder: 4 x M3x26 + nuts through the bottom plate
    holder = find(mods, "Battery pack")
    pts = [(sx, sz) for sx in (-35.65, 35.65) for sz in (-20.0, 20.0)]
    cut_part(holder, "holder tray", [Cy(x, PLATE1_TOP - 0.1, z, 3.2, 20.2) for x, z in pts])
    scr = [screw_pan(x, z, PLATE1_TOP + 20.0, 3.0, 26.0, 5.6, 1.65) for x, z in pts]
    nts = [hexnut(x, z, 0.0, 5.5, 2.4, 3.0) for x, z in pts]
    new_mod(mods, "HW Battery holder: 4x M3x26 screws + nuts",
            [("screws M3x26", comp(scr), STEEL), ("nuts M3", comp(nts), BLACKOX)])
    PLATE_CUTS["bottom"] += [Cy(x, -0.1, z, 3.4, 3.2) for x, z in pts]

    # ============================================================ 2. BMS on 4 foam pads over the holder ribs
    pads = [Bc(x, PLATE1_TOP + 20.0, z, 5.0, 1.0, 2.2) for x in (-12, 12) for z in (-9.7, 9.7)]
    new_mod(mods, "HW BMS: 4 double-sided foam pads", [("foam pads", comp(pads), (0.85, 0.85, 0.80))])

    # ============================================================ 3. printed trays for every board on the middle deck
    specs = [   # prefix, name, side, lug positions, centre pad, reach of the lug beyond the tray edge
        ("Motor driver TB6612FNG #1", "Tray TB6612 #1", "-x", [-66.0, -58.0], (8, 8), 8.1),
        ("Motor driver TB6612FNG #2", "Tray TB6612 #2", "+x", [-66.0, -58.0], (8, 8), 2.5),
        ("Buck converter XL4015 5V", "Tray XL4015 5V", "-x", [-42.0, -26.0], (14, 10), 2.5),
        ("Buck converter XL4015 6V", "Tray XL4015 6V", "+x", [-35.0, -27.0], (14, 10), 2.5),
        ("Arduino Nano", "Tray Nano", "+z", [-62.0, -38.0], (20, 6), 2.5),
        ("IMU MPU6050", "Tray IMU", "+z", [-17.0, -7.0], (8, 6), 2.5),
    ]
    for prefix, tname, side, lpos, cpad, out in specs:
        tray, scr, nts = board_tray(mods, prefix, tname, side, lpos, cpad,
                                    lips=(False, True) if prefix.startswith("Arduino") else (True, True), out=out,
                                    lip_dz=-5.6 if prefix.startswith("Arduino") else 0.0)
        new_mod(mods, "HW " + tname + " (printed) + 2 screws/nuts",
                [("printed tray", tray, PRINT), ("screws M3x9", comp(scr), STEEL), ("nuts M3", comp(nts), BLACKOX)])

    # ============================================================ 4. ultrasonic brackets: 2 x M3x8 + nuts each
    for nm, x in (("left", -42.0), ("right", 22.0)):
        m = find(mods, "Ultrasonic HC-SR04 " + nm)
        pos = [(x - 27.0, 92.0), (x + 27.0, 92.0)]
        wings = [Bc(x + sg * 27.0 + sg * 0.25, MID_TOP, 92.0, 7.5, 2.0, 6.0) for sg in (-1, 1)]
        idx = [i for i, p in enumerate(m["parts"]) if p[0] == "mounting bracket"][0]
        nmb, sb, cb = m["parts"][idx]
        m["parts"][idx] = (nmb, fuse(sb, *wings), cb)
        cut_part(m, "mounting bracket", [Cy(px, MID_TOP - 0.1, pz, 3.2, 2.3) for px, pz in pos])
        scr = [screw_pan(px, pz, MID_TOP + 2.0, 3.0, 8.0, 5.6, 1.65) for px, pz in pos]
        nts = [hexnut(px, pz, MID_BOT, 5.5, 2.4, 3.0) for px, pz in pos]
        PLATE_CUTS["mid"] += [Cy(px, MID_BOT - 0.1, pz, 3.4, 3.2) for px, pz in pos]
        new_mod(mods, f"HW Ultrasonic {nm} bracket: 2 screws + nuts", [("screws M3x8", comp(scr), STEEL), ("nuts M3", comp(nts), BLACKOX)])

    # ============================================================ 5. upper deck: switch clips, LED barrels + nuts, buzzer pins + glue
    sw = find(mods, "Master power switch")
    lugs = [Bc(50 + s * 10.95, TOP_BOT - 2.5, 40, 1.1, 2.5, 6.0) for s in (-1, 1)]
    new_mod(mods, "HW Power switch: snap-in retaining lugs", [("retaining lugs", comp(lugs), C["dark"])], through=False)
    PLATE_CUTS["top"].append(Bc(50, TOP_BOT - 0.1, 40, 21.0, 3.2, 15.0))
    for i, z in ((1, 62), (2, 48), (3, 34)):
        barrel = cutall(Cy(-70, TOP_BOT - 6.0, z, 8.0, 9.0), Cy(-70, TOP_BOT - 6.1, z, 7.0, 9.2))
        nut = hexnut(-70, z, TOP_BOT - 3.0, 10.0, 2.0, 8.0)
        new_mod(mods, f"HW Status LED {i}: chrome barrel + nut", [("barrel", barrel, C["silver"]), ("lock nut", nut, STEEL)])
        PLATE_CUTS["top"].append(Cy(-70, TOP_BOT - 0.1, z, 8.2, 3.2))
    BZX = -57.0
    pins = [Cy(BZX + sg * 3.8, 76.0, 85.0, 0.8, 9.0) for sg in (-1, 1)]
    glue = cutall(Cy(BZX, TOP_TOP, 85.0, 15.5, 1.6), Cy(BZX, TOP_TOP - 0.1, 85.0, 12.0, 1.8))
    new_mod(mods, "HW Buzzer: pins through the deck + hot-glue ring", [("pins", comp(pins), C["gold"]), ("hot glue", glue, GLUE)])
    PLATE_CUTS["top"] += [Cy(BZX + sg * 3.8, TOP_BOT - 0.1, 85.0, 1.4, 3.2) for sg in (-1, 1)]

    # ============================================================ 6. mast top
    ax_x, ax_z = -10.0, -60.0
    # e-stop: threaded stem through the plate + ring nut
    stem = Cy(49.0, MAST_TOP - 9.0, ax_z, 15.8, 9.0)
    ring = cutall(Cy(49.0, MAST_PLATE_BOT - 3.5, ax_z, 21.0, 3.5), Cy(49.0, MAST_PLATE_BOT - 3.6, ax_z, 15.9, 3.7))
    new_mod(mods, "HW E-stop: threaded stem + ring nut", [("threaded stem", stem, C["dark"]), ("ring nut", ring, STEEL)])
    PLATE_CUTS["mast"].append(Cy(49.0, MAST_PLATE_BOT - 0.2, ax_z, 16.4, 5.4))
    # pan servo cradle: base 48 x 18 x 3 + 2 posts under the flange
    cx_s = ax_x + 5.8                         # servo body centre x  (-4.2)
    y0 = MAST_TOP
    base = Bc(ax_x, y0, ax_z, 48.0, HL, 18.0)  # x -34..14
    posts = [Bc(cx_s + s * 14.3, y0 + HL, ax_z, 5.6, 15.4, 12.2) for s in (-1, 1)]
    cradle = fuse(base, *posts)
    sx = [ax_x - 21.5, ax_x + 21.5]
    cradle = cradle.cut(Bc(cx_s + 14.0, 945.6, ax_z, 20.0, 3.2, 5.6))      # wire slot for the servo cable
    cradle = cradle.cut(comp([Cy(x, y0 - 0.1, ax_z, 3.4, HL + 0.2) for x in sx]))
    cradle = cradle.cut(comp([Cy(cx_s + s * 14.3, y0 + HL + 7.0, ax_z, 2.0, 9.0) for s in (-1, 1)]))
    scr_cs = [screw_cs(x, ax_z, y0 + HL, 3.0, 7.5, 6.0) for x in sx]
    PLATE_CUTS["mast"] += [Cy(x, MAST_PLATE_BOT + 0.3, ax_z, 3.0, 4.6) for x in sx]
    scr_f = [screw_pan(cx_s + s * 14.3, ax_z, y0 + HL + 17.8, 2.0, 8.0, 3.8, 1.3) for s in (-1, 1)]
    new_mod(mods, "HW Pan servo cradle (printed) + 4 screws",
            [("printed cradle", cradle, PRINT), ("base screws M3x7.5", comp(scr_cs), STEEL), ("flange screws M2x8", comp(scr_f), STEEL)])

    # bracket base: hub screw through the printed base into the servo shaft
    br = find(mods, "Pan-tilt bracket")
    cut_part(br, "base plate", [Cy(ax_x, 900, ax_z, 2.7, 200)])
    pan = find(mods, "Pan servo MG90S")
    cut_part(pan, "output shaft", [Cy(ax_x, y0 + HL + 21.3, ax_z, 2.5, 8.0)])
    base_top = y0 + HL + 28.8 + 2.5
    hubscr = screw_pan(ax_x, ax_z, base_top, 2.5, 6.0, 4.6, 1.6)
    new_mod(mods, "HW Bracket to pan horn: 1 screw M2.5x6", [("hub screw", hubscr, STEEL)], moving="pan")
    return mods


def add_head_mounts(mods, AXIS_Y):
    """camera side clamps + tilt-servo lugs + corrected pivot screw (needs AXIS_Y from layout2)."""
    zc = -60.0
    # right pivot block + left side clamp, both slotted for the PCB edge
    right = Bc(9.2, AXIS_Y - 6.0, -62.0, 6.4, 12.0, 9.2)
    right = right.cut(Bc(7.5, AXIS_Y - 7.0, -65.0, 3.4, 14.0, 2.0))          # slot for the PCB edge (x 5.8..9.2)
    right = right.cut(Cx(7.4, AXIS_Y, zc, 3.0, 5.1))                             # tapped bore for the pivot screw
    left = Bc(-29.2, AXIS_Y - 18.0, -62.0, 6.4, 13.5, 9.2)
    left = left.cut(Bc(-27.6, AXIS_Y - 19.0, -65.0, 3.2, 15.5, 2.0))            # slot (x -29.2..-26)
    ys = [AXIS_Y - 8.0, AXIS_Y - 14.5]
    left = left.cut(comp([Cx(-32.5, y, zc, 2.2, 7.0) for y in ys]))
    mods.append(dict(name="HW Camera holders (printed): left clamp + right pivot block", group="hardware",
                     parts=[("left clamp", left, PRINT), ("right pivot block", right, PRINT)], through=False, moving="tilt"))
    scr = [screw_x(y, zc, -26.0, 2.0, 8.0, 3.8, 1.3, -1) for y in ys]
    mods.append(dict(name="HW Camera clamp: 2 screws M2x8", group="hardware", parts=[("screws", comp(scr), STEEL)], through=False, moving="tilt"))
    horn = [m for m in mods if m["name"] == "Tilt servo horn"][0]
    cut_part(horn, "horn arm", [Cx(-34.5, y, zc, 2.0, 2.4) for y in ys])
    # right arm of the U gets the pivot hole; the pivot screw becomes one long screw into the block
    br = [m for m in mods if m["name"].startswith("Pan-tilt bracket")][0]
    cut_part(br, "right arm", [Cx(13.5, AXIS_Y, zc, 3.2, 4.0)])
    pv = [m for m in mods if m["name"].startswith("Pivot screw")][0]
    pv["parts"] = [("screw head", Cx(16.5, AXIS_Y, zc, 6.0, 2.0), C["silver"]), ("screw shank", Cx(7.5, AXIS_Y, zc, 3.0, 9.0), C["silver"])]
    # tilt servo: two printed lugs from the arm face to the flange + 2 screws
    lug_y = [AXIS_Y - 5.8 - 14.3, AXIS_Y - 5.8 + 14.3]
    lugs = [Bc(-38.85, y - 2.8, zc, 4.7, 5.6, 12.2) for y in lug_y]
    lug = fuse(*lugs)
    lug = lug.cut(comp([Cx(-41.3, y, zc, 2.0, 4.9) for y in lug_y]))
    sc = [screw_x(y, zc, -43.6, 2.0, 7.0, 3.8, 1.3, +1) for y in lug_y]
    mods.append(dict(name="HW Tilt servo: 2 printed lugs + 2 screws M2x7", group="hardware",
                     parts=[("lugs", lug, PRINT), ("screws", comp(sc), STEEL)], through=False, moving="pan"))
    return mods
