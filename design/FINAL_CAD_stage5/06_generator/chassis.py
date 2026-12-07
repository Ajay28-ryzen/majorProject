"""Chassis: drive modules, battery, ballast, middle deck, upper deck, plates."""
import math
import cadquery as cq
from cadquery import Vector as V
import params as p
from geo import *
from parts_core import Part, hole, HOLES, COL
import modules as M

PARTS = []
POCKETS = []            # envelopes of fasteners under the middle plate -> cut from the motor caps

def add(*a, **k):
    PARTS.append(Part(*a, **k))
    return PARTS[-1]

def mods_place(parts, dx, dy, dz, rot=None):
    out = []
    for nm, s, c in parts:
        if rot:
            s = s.rotate(V(0, 0, 0), V(rot[0], rot[1], rot[2]), rot[3])
        out.append((nm, s.translate(V(dx, dy, dz)), c))
    return out

def add_module(base, group, parts, bom, mass_g, kind="purchased", moving=None, allow=()):
    """purchased module made of several coloured sub-solids -> one Part per colour group, mass on the first"""
    first = True
    for nm, s, c in parts:
        add(f"{base} | {nm}", group, kind, "module", c, s, bom if first else bom + " (detail)",
            mass_g=mass_g if first else 0.0, moving=moving, allow=allow)
        first = False

# =====================================================================================  drive modules
CORNERS = [(sx, sz) for sz in (1, -1) for sx in (1, -1)]
CNAME = {(1, 1): "FL", (-1, 1): "FR", (1, -1): "RL", (-1, -1): "RR"}   # +x is the robot's LEFT side (front = +z, up = +y)

def face_hole_pos(zc, ang):
    r = p.FACE_PCD / 2
    return p.MOTOR_Y + r * math.sin(math.radians(ang)), zc + r * math.cos(math.radians(ang))

def motor_right(zc):
    y, ay = p.MOTOR_Y, p.AXLE_Y
    xg0 = p.FACE_X - p.GB_L
    xc0 = xg0 - p.CAN_L
    xe0 = xc0 - p.ENC_L
    gb = Cx(xg0, y, zc, p.GB_D, p.GB_L)
    for k in range(6):
        hy, hz = face_hole_pos(zc, p.FACE_PHASE + 60 * k)
        gb = gb.cut(Cx(p.FACE_X - 4.0, hy, hz, 2.5, 4.1))
    can = Cx(xc0, y, zc, p.CAN_D, p.CAN_L)
    enc_pcb = Cx(xe0 + p.ENC_L - 1.6, y, zc, p.ENC_D, 1.6)
    enc_cov = Cx(xe0, y, zc, p.ENC_D - 2.0, p.ENC_L - 1.6)
    hall = Bx(xe0 + p.ENC_L - 3.0, xe0 + p.ENC_L - 1.6, y + 9, y + 13, zc - 2, zc + 2)
    conn = Bx(xe0 - 5.5, xe0, y + 3.5, y + 9.5, zc - 7.5, zc + 7.5)
    tabs = comp([Bx(xc0 - 0.5, xc0, y - 3 + dy, y - 1 + dy, zc - 13, zc - 9) for dy in (0, 0)])
    boss = Cx(p.FACE_X, ay, zc, p.BOSS_D, p.BOSS_H)
    shaft = Cx(p.FACE_X, ay, zc, p.SHAFT_D, p.SHAFT_L)
    flat = Bx(p.FACE_X + p.SHAFT_L - 11.5, p.FACE_X + p.SHAFT_L + 0.1, ay + 2.5, ay + 3.1, zc - 3.1, zc + 3.1)
    shaft = shaft.cut(flat)
    return [("gearbox", gb, COL["zinc"]), ("motor can", can, (0.55, 0.56, 0.58)), ("encoder PCB", enc_pcb, (0.05, 0.05, 0.06)),
            ("encoder magnet cover", enc_cov, (0.12, 0.12, 0.13)), ("Hall sensors", hall, (0.05, 0.05, 0.05)),
            ("PH2.0-6P connector", conn, COL["white"]), ("bearing boss", boss, COL["zinc"]), ("D shaft 6 mm", shaft, COL["silver"])]

def wheel_right(zc):
    x0, ay = p.WHEEL_X0, p.AXLE_Y
    rim_od = p.WD - 14.0
    tyre = Cx(x0, ay, zc, p.WD, p.WW).cut(Cx(x0 - 0.1, ay, zc, rim_od, p.WW + 0.2))
    for xg in (x0 + 8, x0 + 16, x0 + 24, x0 + 32):
        tyre = tyre.cut(Cx(xg - 1.0, ay, zc, p.WD + 1, 2.0).cut(Cx(xg - 1.0, ay, zc, p.WD - 2.4, 2.0)))
    rim = Cx(x0, ay, zc, rim_od, p.WW).cut(Cx(x0 - 0.1, ay, zc, rim_od - 5, p.WW + 0.2))
    web = Cx(x0, ay, zc, rim_od - 4, 4.0)
    for k in range(6):
        a = math.radians(60 * k)
        web = web.cut(Cx(x0 - 0.1, ay + 17 * math.sin(a), zc + 17 * math.cos(a), 11.0, 4.2))
    hub = Cx(x0, ay, zc, 16.0, 10.0)
    body = web.fuse(hub).fuse(rim).clean().cut(Cx(x0 - 0.1, ay, zc, p.SHAFT_D, 10.2))
    body = body.cut(Cy(x0 + 5.5, ay, zc, 3.0, 9.0))
    grub = Cy(x0 + 5.5, ay + 2.5, zc, 3.0, 4.5)
    return tyre, body, grub

def motor_block_right(zc, sz):
    x0, x1 = p.BLOCK_X0, p.FACE_X + p.WALL_T
    z0, z1 = zc - p.BLOCK_HZ, zc + p.BLOCK_HZ
    sad = rbox(x0, x1, p.T_PLATE, p.MOTOR_Y, z0, z1, 3.0)
    cap = rbox(x0, x1, p.MOTOR_Y, p.MID_Y0, z0, z1, 3.0, top_fillet=0.0)
    bore = Cx(p.FACE_X - p.GB_L - 0.3, p.MOTOR_Y, zc, p.GB_D + 0.4, p.GB_L + 0.3).fuse(
        Cx(x0 - 1, p.MOTOR_Y, zc, p.CAN_D + 0.6, p.FACE_X - p.GB_L - x0 + 1.1))
    boss = Cx(p.FACE_X - 0.1, p.AXLE_Y, zc, p.BOSS_D + 0.6, p.WALL_T + 0.2)
    sad = cut(sad, bore, boss)
    cap = cut(cap, bore, boss)
    for ang in (30, 150):
        hy, hz = face_hole_pos(zc, ang); cap = cap.cut(Cx(p.FACE_X - 0.1, hy, hz, 3.4, p.WALL_T + 0.2))
    for ang in (210, 330):
        hy, hz = face_hole_pos(zc, ang); sad = sad.cut(Cx(p.FACE_X - 0.1, hy, hz, 3.4, p.WALL_T + 0.2))
    for xc in p.CLAMP_X:
        for dz in (-p.CLAMP_DZ, p.CLAMP_DZ):
            sad = sad.cut(Cy(xc, p.T_PLATE - 0.1, zc + dz, 3.4, p.MOTOR_Y - p.T_PLATE + 0.2))
            cap = cap.cut(Cy(xc, p.MOTOR_Y - 0.01, zc + dz, insert_hole(3.0), 7.0))
    for tx, tz in p.TIE:
        cap = cap.cut(Cy(tx, p.MID_Y0 - 7.0, sz * tz, insert_hole(3.0), 7.01))
    return sad, cap

def build_drive():
    for sx, sz in CORNERS:
        c = CNAME[(sx, sz)]
        zc = sz * p.AXLE_Z
        mir = (lambda s: s.mirror("YZ")) if sx < 0 else (lambda s: s)
        g = f"Drive/{c} wheel module"
        mparts = [(n, mir(s), col) for n, s, col in motor_right(zc)]
        add_module(f"Motor JGB37-520 12V 110rpm encoder {c}", g, mparts, "Motor JGB37-520 12 V 110 rpm (ratio ~90, >=3 kg.cm rated, >=10 kg.cm stall) with Hall encoder", 158.0)
        tyre, body, grub = wheel_right(zc)
        add(f"Wheel 70x40 {c} | tyre", g, "purchased", "module", COL["rubber"], mir(tyre), "Wheel 70 x 40 mm, 6 mm bore, set screw", mass_g=60.0)
        add(f"Wheel 70x40 {c} | hub", g, "purchased", "module", COL["rim"], mir(body), "Wheel 70 x 40 mm, 6 mm bore, set screw (detail)", mass_g=0.0)
        add(f"Wheel 70x40 {c} | set screw M3x4", g, "purchased", "module", COL["steel"], mir(grub), "Wheel 70 x 40 mm, 6 mm bore, set screw (detail)", mass_g=0.0)
        sad, cap = motor_block_right(zc, sz)
        add(f"Motor saddle {c}", g, "printed", "PETG", COL["petg"], mir(sad), "Motor saddle (printed PETG)", fill=0.55)
        add(f"Motor cap {c}", g, "printed", "PETG", COL["petg"], mir(cap), "Motor cap (printed PETG)", fill=0.55)
        # clamp screws: M3x25 countersunk from under the bottom plate into heat-set inserts in the cap
        k = 0
        for xc in p.CLAMP_X:
            for dz in (-p.CLAMP_DZ, p.CLAMP_DZ):
                k += 1
                x, z = sx * xc, zc + dz
                add(f"Screw M3x25 CSK clamp {c}{k}", g, "fastener", "stainless A2", COL["screw"],
                    screw("csk", 3.0, 25.0, (x, 0.0, z), (0, 1, 0)), "Screw M3x25 countersunk ISO 10642", allow=("Motor saddle", "Motor cap", "Insert"))
                add(f"Insert M3 clamp {c}{k}", g, "fastener", "brass", COL["brass"],
                    heat_insert(3.0, (x, p.MOTOR_Y, z), axis=(0, 1, 0)), "Heat-set insert M3 x 5.7", allow=("Motor cap", "Screw"))
                hole("bottom", f"B-{c}{k}", x, z, 3.4, "CSK 90 deg from underside, dk 5.9", "M3x25 CSK", f"motor block {c} clamp",
                     csk_cutter(3.0, x, 0.0, z, 3.2, up=True))
        # face screws M3x6 button head from the wheel side into the gearbox face
        for ang in (30, 150, 210, 330):
            hy, hz = face_hole_pos(zc, ang)
            add(f"Screw M3x6 button face {c}{ang}", g, "fastener", "stainless A2", COL["screw"],
                screw("btn", 3.0, 6.0, (sx * (p.FACE_X + p.WALL_T), hy, hz), (-sx, 0, 0)),
                "Screw M3x6 button head ISO 7380", allow=("Motor JGB37", "Motor saddle", "Motor cap"))
        # deck tie insert (screw added with the middle deck)
        for tx, tz in p.TIE:
            add(f"Insert M3 deck tie {c}", g, "fastener", "brass", COL["brass"],
                heat_insert(3.0, (sx * tx, p.MID_Y0, sz * tz), axis=(0, -1, 0)), "Heat-set insert M3 x 5.7", allow=("Motor cap", "Screw"))
        # bottom plate slot
        x0, x1 = (p.SLOT_X0, p.SLOT_X1) if sx > 0 else (-p.SLOT_X1, -p.SLOT_X0)
        hole("bottom", f"S-{c}", (x0 + x1) / 2, zc, p.SLOT_W, f"rectangular slot {p.SLOT_W} x {p.SLOT_X1 - p.SLOT_X0}, R2 corners", "-",
             f"motor {c} passes through", rbox(x0, x1, -0.1, p.T_PLATE + 0.1, zc - p.SLOT_W / 2, zc + p.SLOT_W / 2, 2.0))

# =====================================================================================  battery + ballast
def build_power_bottom():
    g = "Power/battery"
    add_module("Battery 3S 18650 holder + 3 cells", g, mods_place(M.holder3(), 0, p.T_PLATE, 0),
               "Li-ion cell Samsung INR18650-25R + 3-cell holder", 141.0 + 25.0)
    for i, (x, z) in enumerate([(sx * 35.65, sz * 20.0) for sx in (-1, 1) for sz in (-1, 1)], 1):
        add(f"Screw M3x30 CSK battery {i}", g, "fastener", "stainless A2", COL["screw"], screw("csk", 3.0, 30.0, (x, 0.0, z), (0, 1, 0)),
            "Screw M3x30 countersunk ISO 10642", allow=("Battery",))
        add(f"Nut M3 nylock battery {i}", g, "fastener", "stainless A2", COL["screw"], nut(3.0, (x, p.T_PLATE + 20.0, z), (0, 1, 0), nylock=True),
            "Nut M3 nylock DIN 985", allow=("Screw", "Battery"))
        hole("bottom", f"B-BAT{i}", x, z, 3.4, "CSK 90 deg from underside", "M3x30 CSK + nylock on holder end wall", "battery holder (drill the holder end walls 3.4 mm)",
             csk_cutter(3.0, x, 0.0, z, 3.2, up=True))
    add_module("BMS 3S 20A", g, mods_place(M.bms3s(), 0, p.T_PLATE + 21.0, 0), "BMS 3S 20 A with balancing", 10.0)
    pads = comp([Bc(x, p.T_PLATE + 20.0, z, 5.0, 1.0, 2.2) for x in (-12, 12) for z in (-9.7, 9.7)])
    add("BMS foam pads", g, "purchased", "module", COL["foam"], pads, "Double-sided foam tape (BMS)", mass_g=1.0)
    g = "Chassis/ballast"
    for nm, (x0, x1, z0, z1, h), holes_x in (("front bar", p.BALLAST_FRONT, (-50.0, 50.0)), ("centre block", p.BALLAST_MID, (-25.0, 25.0))):
        zc = (z0 + z1) / 2
        b = Bx(x0, x1, p.T_PLATE, p.T_PLATE + h, z0, z1)
        for hx in holes_x:
            b = b.cut(Cy(hx, p.T_PLATE - 0.1, zc, 3.3, 9.0))
        add(f"Ballast {nm}", g, "workshop", "mild steel", COL["steel"], b, f"Ballast {nm} (mild steel, tapped M4)")
        for i, hx in enumerate(holes_x, 1):
            add(f"Screw M4x12 CSK ballast {nm} {i}", g, "fastener", "stainless A2", COL["screw"], screw("csk", 4.0, 12.0, (hx, 0.0, zc), (0, 1, 0)),
                "Screw M4x12 countersunk ISO 10642", allow=("Ballast",))
            hole("bottom", f"B-BL{'F' if nm.startswith('front') else 'C'}{i}", hx, zc, 4.5, "CSK 90 deg from underside, dk 8.0", "M4x12 CSK into tapped M4",
                 f"ballast {nm}", csk_cutter(4.0, hx, 0.0, zc, 3.2, up=True))

# =====================================================================================  standoffs between middle and upper deck
def build_standoffs():
    g = "Chassis/decks"
    for i, (x, z) in enumerate(p.STANDOFFS, 1):
        add(f"Standoff M3x40 hex {i}", g, "purchased", "brass", COL["brass"], hex_standoff(3.0, 5.5, p.STANDOFF_L, (x, p.MID_Y1, z)),
            "Hex standoff M3 x 40 brass F-F", mass_g=4.5, allow=("Screw",))
        add(f"Screw M3x8 button standoff low {i}", g, "fastener", "stainless A2", COL["screw"], screw("btn", 3.0, 8.0, (x, p.MID_Y0, z), (0, 1, 0)),
            "Screw M3x8 button head ISO 7380", allow=("Standoff",))
        add(f"Screw M3x8 button standoff top {i}", g, "fastener", "stainless A2", COL["screw"], screw("btn", 3.0, 8.0, (x, p.TOP_Y1, z), (0, -1, 0)),
            "Screw M3x8 button head ISO 7380", allow=("Standoff",))
        hole("mid", f"M-SO{i}", x, z, 3.4, "through", "M3x8 button from below", "standoff", Cy(x, p.MID_Y0 - 0.1, z, 3.4, 3.2))
        hole("upper", f"U-SO{i}", x, z, 3.4, "through", "M3x8 button from top", "standoff", Cy(x, p.TOP_Y0 - 0.1, z, 3.4, 3.2))
        POCKETS.append(Cy(x, p.MID_Y0 - 2.2, z, 7.0, 2.3))
    # deck ties: M3x10 pan from the top of the middle plate into the inserts in the caps
    for sx, sz in CORNERS:
        for tx, tz in p.TIE:
            x, z = sx * tx, sz * tz
            add(f"Screw M3x10 pan deck tie {CNAME[(sx, sz)]}", g, "fastener", "stainless A2", COL["screw"], screw("pan", 3.0, 10.0, (x, p.MID_Y1, z), (0, -1, 0)),
                "Screw M3x10 pan head ISO 7045", allow=("Insert", "Motor cap"))
            hole("mid", f"M-TIE-{CNAME[(sx, sz)]}", x, z, 3.4, "through", "M3x10 pan into insert in motor cap", "ties the middle deck to the motor blocks",
                 Cy(x, p.MID_Y0 - 0.1, z, 3.4, 3.2))

# =====================================================================================  middle deck electronics
def tray(name, board_parts, cx, cz, L, W, axis="x", lug_gap=6.5, group="Control/middle deck", bom="Board tray (printed PETG)"):
    """printed tray: base 1.5 + pads, PCB underside at MID_Y1 + 3; two lugs with M3 holes along `axis`."""
    y0 = p.MID_Y1
    base = rbox(cx - L / 2 - 2, cx + L / 2 + 2, y0, y0 + 1.5, cz - W / 2 - 2, cz + W / 2 + 2, 1.5)
    pads = [Bc(cx + sx * (L / 2 - 2.5), y0 + 1.5, cz + sz * (W / 2 - 2.5), 4.0, 1.5, 4.0) for sx in (-1, 1) for sz in (-1, 1)]
    if axis == "x":
        walls = [Bx(min(cx + s * (L / 2 + 0.3), cx + s * (L / 2 + 1.9)), max(cx + s * (L / 2 + 0.3), cx + s * (L / 2 + 1.9)), y0, y0 + 6.0, cz - W / 2 + 2, cz + W / 2 - 2) for s in (-1, 1)]
        hp = [(cx - L / 2 - lug_gap, cz), (cx + L / 2 + lug_gap, cz)]
        lugs = [rbox(min(hx, cx + s * L / 2) - (5 if s < 0 else 0), max(hx, cx + s * L / 2) + (5 if s > 0 else 0), y0, y0 + 2.5, cz - 5, cz + 5, 2.0)
                for s, (hx, hz) in zip((-1, 1), hp)]
    else:
        walls = [Bx(cx - L / 2 + 2, cx + L / 2 - 2, y0, y0 + 6.0, min(cz + s * (W / 2 + 0.3), cz + s * (W / 2 + 1.9)), max(cz + s * (W / 2 + 0.3), cz + s * (W / 2 + 1.9))) for s in (-1, 1)]
        hp = [(cx, cz - W / 2 - lug_gap), (cx, cz + W / 2 + lug_gap)]
        lugs = [rbox(cx - 5, cx + 5, y0, y0 + 2.5, min(hz, cz + s * W / 2) - (5 if s < 0 else 0), max(hz, cz + s * W / 2) + (5 if s > 0 else 0), 2.0)
                for s, (hx, hz) in zip((-1, 1), hp)]
    t = fuse(base, *pads, *walls, *lugs)
    for hx, hz in hp:
        t = t.cut(Cy(hx, y0 - 0.1, hz, 3.4, 3.0))
    for nm, s, c in board_parts:
        try:
            t = t.cut(s)
        except Exception:
            pass
    add(f"Tray {name}", group, "printed", "PETG", COL["petg_dark"], t, bom, fill=0.6)
    for i, (hx, hz) in enumerate(hp, 1):
        add(f"Screw M3x8 pan tray {name} {i}", group, "fastener", "stainless A2", COL["screw"], screw("pan", 3.0, 8.0, (hx, y0 + 2.5, hz), (0, -1, 0)),
            "Screw M3x8 pan head ISO 7045", allow=("Nut", "Tray"))
        add(f"Nut M3 tray {name} {i}", group, "fastener", "stainless A2", COL["screw"], nut(3.0, (hx, p.MID_Y0, hz), (0, -1, 0)),
            "Nut M3 hex ISO 4032", allow=("Screw",))
        hole("mid", f"M-{name[:6].upper().replace(' ', '')}{i}", hx, hz, 3.4, "through", "M3x8 pan + nut", f"{name} tray", Cy(hx, p.MID_Y0 - 0.1, hz, 3.4, 3.2))
        POCKETS.append(Cy(hx, p.MID_Y0 - 3.0, hz, 7.4, 3.1))
    return t

def build_middle_deck(pi_parts):
    g = "Control/middle deck"
    ypcb = p.MID_Y1 + 3.0
    boards = [
        ("TB6612 right motors", M.tb6612(), -40.0, -75.0, 20.5, 20.5, "x", "Motor driver TB6612FNG module", 3.0),
        ("TB6612 left motors", M.tb6612(), 40.0, -75.0, 20.5, 20.5, "x", "Motor driver TB6612FNG module", 3.0),
        ("XL4015 5V", M.xl4015(), -40.0, -5.0, 51.0, 23.0, "x", "Buck converter XL4015 5 A (set to 5.1 V)", 15.0),
        ("Arduino Nano", M.nano(), 40.0, -5.0, 43.2, 18.5, "x", "Arduino Nano (CH340)", 7.0),
        ("IMU MPU6050", M.mpu6050(), 0.0, -40.0, 21.2, 16.4, "x", "IMU MPU6050 GY-521", 3.0),
    ]
    for name, mp, cx, cz, L, W, ax, bom, mass in boards:
        placed = mods_place(mp, cx, ypcb, cz)
        add_module(name, g, placed, bom, mass)
        tray(name, placed, cx, cz, L, W, ax)
    # power board: blade fuse holder + XT60 pair on a tray
    cx, cz = 0.0, -101.0
    fh = [("fuse holder body", Bc(cx - 10, ypcb, cz, 26.0, 11.0, 12.0), (0.10, 0.10, 0.11)),
          ("blade fuse 10 A", Bc(cx - 10, ypcb + 11.0, cz, 19.0, 7.0, 5.0), (0.85, 0.20, 0.20)),
          ("XT60 pair", Bc(cx + 14, ypcb, cz, 16.0, 8.5, 15.5), (0.95, 0.80, 0.10))]
    add_module("Power board (fuse + XT60)", g, fh, "Blade fuse holder + 10 A fuse + XT60 pair", 14.0)
    tray("Power board", fh, cx, cz, 44.0, 16.0, "x", lug_gap=6.0)
    # Raspberry Pi 4 on 4 x M2.5 x 6 standoffs
    holes_pi = [(-19.0, 16.5), (39.0, 16.5), (-19.0, 65.5), (39.0, 65.5)]
    for nm, s, c in pi_parts:
        pass
    add_module("Raspberry Pi 4 Model B 4GB", g, pi_parts, "Raspberry Pi 4 Model B 4 GB + 32 GB microSD", 46.0)
    for i, (x, z) in enumerate(holes_pi, 1):
        add(f"Standoff M2.5x6 Pi {i}", g, "purchased", "brass", COL["brass"], hex_standoff(2.5, 5.0, 6.0, (x, p.MID_Y1, z)),
            "Hex standoff M2.5 x 6 brass F-F", mass_g=0.8, allow=("Screw",))
        add(f"Screw M2.5x5 pan Pi low {i}", g, "fastener", "stainless A2", COL["screw"], screw("pan", 2.5, 5.0, (x, p.MID_Y0, z), (0, 1, 0)),
            "Screw M2.5x5 pan head ISO 7045", allow=("Standoff",))
        add(f"Screw M2.5x5 pan Pi top {i}", g, "fastener", "stainless A2", COL["screw"], screw("pan", 2.5, 5.0, (x, p.MID_Y1 + 6.0 + 1.6, z), (0, -1, 0)),
            "Screw M2.5x5 pan head ISO 7045", allow=("Standoff", "Raspberry"))
        hole("mid", f"M-PI{i}", x, z, 2.7, "through", "M2.5x6 pan from below", "Raspberry Pi 4 (holes from your Pi model)", Cy(x, p.MID_Y0 - 0.1, z, 2.7, 3.2))
        POCKETS.append(Cy(x, p.MID_Y0 - 1.8, z, 6.0, 1.9))
    # heatsink + dual fan on the Pi
    yhs = p.MID_Y1 + 6.0 + 1.6 + 2.4
    yhs += 0.5
    hs = Bx(-14.0, 34.0, yhs, yhs + 3.0, 37.0, 61.5)
    for k in range(9):
        hs = hs.fuse(Bx(-13.0 + 5.5 * k, -11.5 + 5.5 * k, yhs + 3.0, yhs + 8.0, 37.0, 61.5))
    fans = comp([Bx(xc - 11.5, xc + 11.5, yhs + 8.0, yhs + 15.0, 37.75, 60.75).cut(Cy(xc, yhs + 7.9, 49.25, 21.0, 7.2)) for xc in (-1.5, 22.5)])
    hubs = comp([Cy(xc, yhs + 8.0, 49.25, 9.0, 7.0) for xc in (-1.5, 22.5)])
    add_module("Pi heatsink + dual fan", g, [("aluminium heatsink", hs, (0.25, 0.25, 0.28)), ("fans", fans, (0.10, 0.10, 0.11)),
                                            ("fan hubs", hubs, (0.15, 0.15, 0.16))], "Raspberry Pi 4 heatsink + dual fan", 40.0)
    # ultrasonic sensors on printed L-brackets at the front edge
    for nm, xs in (("right", -32.0), ("left", 32.0)):
        zb = 101.0
        ybase = p.MID_Y1 + 2.5
        sp = [(n, s, c) for n, s, c in M.hcsr04() if n != "mounting bracket"]
        add_module(f"Ultrasonic HC-SR04 {nm}", "Sensors/ultrasonic", mods_place(sp, xs, ybase, zb), "Ultrasonic sensor HC-SR04", 9.0)
        base = rbox(xs - 31, xs + 31, p.MID_Y1, ybase, zb - 8.0, zb + 14.0, 2.0)
        back = Bx(xs - 22.5, xs + 22.5, ybase, ybase + 15.0, zb - 3.0, zb)
        clips = [Bx(xs + s * 23.0 - 1.2, xs + s * 23.0 + 1.2, ybase, ybase + 12.0, zb - 3.0, zb + 2.4) for s in (-1, 1)]
        br = fuse(base, back, *clips)
        br = br.cut(Bx(xs - 6, xs + 6, ybase - 0.1, ybase + 6.0, zb - 8.1, zb - 2.9))      # header relief
        for s in (-1, 1):
            br = br.cut(Cy(xs + s * 27.0, p.MID_Y1 - 0.1, zb - 4.0, 3.4, 3.0))
        for nm2, s2, c2 in sp:
            br = br.cut(s2.translate(V(xs, ybase, zb)))
        add(f"Ultrasonic bracket {nm}", "Sensors/ultrasonic", "printed", "PETG", COL["petg_dark"], br, "Ultrasonic bracket (printed PETG)", fill=0.6)
        for i, s in enumerate((-1, 1), 1):
            x, z = xs + s * 27.0, zb - 4.0
            add(f"Screw M3x8 pan US {nm} {i}", "Sensors/ultrasonic", "fastener", "stainless A2", COL["screw"], screw("pan", 3.0, 8.0, (x, ybase, z), (0, -1, 0)),
                "Screw M3x8 pan head ISO 7045", allow=("Nut",))
            add(f"Nut M3 US {nm} {i}", "Sensors/ultrasonic", "fastener", "stainless A2", COL["screw"], nut(3.0, (x, p.MID_Y0, z), (0, -1, 0)), "Nut M3 hex ISO 4032", allow=("Screw",))
            hole("mid", f"M-US{nm[0].upper()}{i}", x, z, 3.4, "through", "M3x8 pan + nut", f"HC-SR04 {nm} bracket", Cy(x, p.MID_Y0 - 0.1, z, 3.4, 3.2))
            POCKETS.append(Cy(x, p.MID_Y0 - 3.0, z, 7.4, 3.1))
    # cable slots in the middle plate
    for nm, (cx, cz, w, d) in (("front", (0.0, 84.0, 30.0, 10.0)), ("rear", (0.0, -84.0, 30.0, 10.0)), ("side", (72.0, -62.0, 10.0, 30.0))):
        hole("mid", f"M-SLOT-{nm}", cx, cz, 0, f"slot {w} x {d}, R4", "-", f"cable pass-through ({nm})", rbox(cx - w / 2, cx + w / 2, p.MID_Y0 - 0.1, p.MID_Y1 + 0.1, cz - d / 2, cz + d / 2, 4.0))

# =====================================================================================  upper deck
LIDAR_SHIFT = (9.05, None, 10.0)
def build_upper_deck(lidar_shape):
    g = "Sensors/lidar"
    dy = p.TOP_Y1 - 84.84
    lid = lidar_shape.translate(V(LIDAR_SHIFT[0], dy, LIDAR_SHIFT[2]))
    add("YDLIDAR X4", g, "purchased", "module", (0.12, 0.12, 0.13), lid, "LiDAR YDLIDAR X4 (with USB adapter board)", mass_g=189.0, allow=("Screw M2.5x8",))
    for i, (ox, oz) in enumerate(((-40.05, 89.21), (21.95, 89.21), (-34.05, 32.21), (15.95, 32.21)), 1):
        x, z = ox + LIDAR_SHIFT[0], oz + LIDAR_SHIFT[2]
        add(f"Screw M2.5x8 pan lidar {i}", g, "fastener", "stainless A2", COL["screw"], screw("pan", 2.5, 8.0, (x, p.TOP_Y0, z), (0, 1, 0)),
            "Screw M2.5x8 pan head ISO 7045", allow=("YDLIDAR",))
        hole("upper", f"U-LD{i}", x, z, 2.9, "through", "M2.5x8 pan from below into the X4 base", "YDLIDAR X4 (pattern from your lidar model)", Cy(x, p.TOP_Y0 - 0.1, z, 2.9, 3.2))
    hole("upper", "U-LDC", 0.0, 22.0, 0, "slot 24 x 10, R4", "-", "lidar cable", rbox(-12, 12, p.TOP_Y0 - 0.1, p.TOP_Y1 + 0.1, 17.0, 27.0, 4.0))
    g = "Safety & UI"
    add_module("Master switch KCD1 rocker", g, mods_place(M.rocker(), 60.0, p.TOP_Y1, 40.0), "KCD1 rocker switch", 6.0)
    hole("upper", "U-SW", 60.0, 40.0, 0, "cutout 21 x 15", "snap-in", "master power switch", Bc(60.0, p.TOP_Y0 - 0.1, 40.0, 21.0, 3.2, 15.0))
    for i, (z, col) in enumerate(((62.0, M.C["red"]), (48.0, M.C["yellow"]), (34.0, M.C["green"])), 1):
        add_module(f"Status LED {i}", g, mods_place(M.led_bezel(col), -60.0, p.TOP_Y1, z), "LED 5 mm in chrome bezel", 2.0)
        hole("upper", f"U-LED{i}", -60.0, z, 8.2, "through", "bezel + lock nut", "status LED", Cy(-60.0, p.TOP_Y0 - 0.1, z, 8.2, 3.2))
    add_module("Buzzer 12 mm", g, mods_place(M.buzzer(), -60.0, p.TOP_Y1, 82.0), "Active buzzer 12 mm 5 V", 3.0)
    for s in (-1, 1):
        hole("upper", f"U-BZ{'AB'[s > 0]}", -60.0 + s * 3.8, 82.0, 1.4, "through", "buzzer pins", "buzzer", Cy(-60.0 + s * 3.8, p.TOP_Y0 - 0.1, 82.0, 1.4, 3.2))
    # DC charge jack (panel mount 5.5 x 2.1, M8 thread)
    x, z = 60.0, 80.0
    jack = [("jack flange", Cy(x, p.TOP_Y1, z, 11.0, 1.5), COL["silver"]), ("jack nut", Cy(x, p.TOP_Y1 + 1.5, z, 10.0, 2.0).cut(Cy(x, p.TOP_Y1 + 1.4, z, 5.6, 2.2)), COL["silver"]),
            ("jack body", Cy(x, p.TOP_Y0 - 14.0, z, 8.0, 14.0), COL["black"]), ("solder tags", Bc(x, p.TOP_Y0 - 20.0, z, 6.0, 6.0, 1.0), COL["silver"])]
    add_module("DC charge jack 5.5x2.1", g, jack, "DC jack 5.5 x 2.1 panel mount", 4.0)
    hole("upper", "U-DC", x, z, 8.2, "through", "jack nut", "charging jack (12.6 V charger)", Cy(x, p.TOP_Y0 - 0.1, z, 8.2, 3.2))

# =====================================================================================  plates (built last, from the registry)
def build_plates():
    g = "Chassis/decks"
    bot = rbox(-p.PLATE_X / 2, p.PLATE_X / 2, 0.0, p.T_PLATE, -p.PLATE_Z / 2, p.PLATE_Z / 2, p.PLATE_R)
    bot = cut(bot, *[h["cutter"] for h in HOLES["bottom"]])
    add("Bottom plate", g, "laser-cut", "Al 5052-H32", COL["alu"], bot, "Bottom plate 170 x 230 x 3 aluminium 5052 (laser cut + countersunk)")
    mid = rbox(-p.PLATE_X / 2, p.PLATE_X / 2, p.MID_Y0, p.MID_Y1, -p.PLATE_Z / 2, p.PLATE_Z / 2, p.PLATE_R)
    mid = cut(mid, *[h["cutter"] for h in HOLES["mid"]])
    add("Middle plate", g, "laser-cut", "cast acrylic (PMMA)", COL["acrylic"], mid, "Middle plate 170 x 230 x 3 cast acrylic (laser cut)")
    top = rbox(-p.PLATE_X / 2, p.PLATE_X / 2, p.TOP_Y0, p.TOP_Y1, -p.PLATE_Z / 2, p.PLATE_Z / 2, p.PLATE_R)
    top = cut(top, *[h["cutter"] for h in HOLES["upper"]])
    add("Upper plate", g, "laser-cut", "cast acrylic (PMMA)", COL["acrylic"], top, "Upper plate 170 x 230 x 3 cast acrylic (laser cut)")

def pocket_caps():
    """cut nut / head pockets into the motor caps where middle-deck fasteners land on them"""
    for prt in PARTS:
        if prt.name.startswith("Motor cap"):
            s = prt.shape
            for pk in POCKETS:
                bb1, bb2 = s.BoundingBox(), pk.BoundingBox()
                if bb1.xmin < bb2.xmax and bb2.xmin < bb1.xmax and bb1.zmin < bb2.zmax and bb2.zmin < bb1.zmax:
                    s = s.cut(pk)
            prt.shape = s
