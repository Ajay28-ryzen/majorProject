"""Detailed part models (datasheet-level dimensions, mm).  Each builder returns a list of
(sub_name, solid, (r,g,b)) in the module's LOCAL frame; placement is done in layout.py.
Flat boards: PCB underside at y=0, centred on x/z.  These are modelled from typical
published dimensions of the common modules, NOT manufacturer CAD."""
import cadquery as cq
from cadquery import Vector as V

# ---------------------------------------------------------------- colours
C = dict(
    pcb_green=(0.03, 0.40, 0.17), pcb_blue=(0.04, 0.22, 0.58), pcb_red=(0.66, 0.07, 0.07),
    pcb_navy=(0.05, 0.12, 0.40), ic=(0.07, 0.07, 0.08), gold=(0.86, 0.68, 0.20), tin=(0.76, 0.77, 0.80),
    plastic=(0.10, 0.10, 0.11), blue_term=(0.10, 0.30, 0.80), cap_black=(0.10, 0.10, 0.12),
    cap_blue=(0.05, 0.15, 0.55), copper=(0.72, 0.45, 0.20), white=(0.93, 0.93, 0.90), red=(0.86, 0.10, 0.10),
    yellow=(0.96, 0.80, 0.10), green=(0.10, 0.70, 0.20), brown=(0.35, 0.20, 0.10), orange=(0.95, 0.50, 0.10),
    silver=(0.80, 0.80, 0.83), tan=(0.80, 0.62, 0.30), cell_blue=(0.08, 0.28, 0.62), dark=(0.16, 0.16, 0.18),
    servo=(0.10, 0.16, 0.36), lens=(0.05, 0.07, 0.15), mesh=(0.12, 0.12, 0.13), alu=(0.72, 0.74, 0.77),
)


# ---------------------------------------------------------------- primitives
def Bc(cx, y0, cz, dx, dy, dz):             # box: centre x/z, bottom y0
    return cq.Solid.makeBox(dx, dy, dz, V(cx - dx / 2, y0, cz - dz / 2))


def Cy(cx, y0, cz, d, h):                    # cylinder along +Y
    return cq.Solid.makeCylinder(d / 2, h, V(cx, y0, cz), V(0, 1, 0))


def Cx(x0, cy, cz, d, L):                    # cylinder along +X
    return cq.Solid.makeCylinder(d / 2, L, V(x0, cy, cz), V(1, 0, 0))


def Cz(cx, cy, z0, d, L):                    # cylinder along +Z
    return cq.Solid.makeCylinder(d / 2, L, V(cx, cy, z0), V(0, 0, 1))


def comp(shapes):
    return cq.Compound.makeCompound(list(shapes))


def cutall(a, *bs):
    for b in bs:
        a = a.cut(b)
    return a


def up(wp):                                  # Workplane built with local +Z -> global +Y
    return wp.val().rotate(V(0, 0, 0), V(1, 0, 0), -90)


def header_x(n, cx, cz, y0, up_len=6.0, tail=2.0, pitch=2.54):
    """single-row pin header along X: plastic body on y0, pins up (and a short tail below)."""
    L = n * pitch
    plastic = Bc(cx, y0, cz, L, 2.5, 2.54)
    pins = [Bc(cx - L / 2 + pitch * (i + 0.5), y0 - tail, cz, 0.64, 2.5 + up_len + tail, 0.64) for i in range(n)]
    return plastic, comp(pins)


def header_z(n, cx, cz, y0, up_len=6.0, tail=2.0, pitch=2.54):
    L = n * pitch
    plastic = Bc(cx, y0, cz, 2.54, 2.5, L)
    pins = [Bc(cx, y0 - tail, cz - L / 2 + pitch * (i + 0.5), 0.64, 2.5 + up_len + tail, 0.64) for i in range(n)]
    return plastic, comp(pins)


def smd(cx, y0, cz, dx, dz, h, col):
    return ("SMD part", Bc(cx, y0, cz, dx, h, dz), col)


# ================================================================= 18650 cell and 3-cell holder
def cell18650():
    # axis along X, centred; 18.4 dia x 65 long, + button
    body = Cx(-32.5, 0, 0, 18.4, 64.6)
    button = Cx(32.1, 0, 0, 7.0, 1.2)
    neg = Cx(-32.5 - 0.0, 0, 0, 18.0, 0.6)
    return [("cell wrap", body, C["cell_blue"]), ("+ button", button, C["silver"]), ("- end cap", neg, C["silver"])]


def holder3():
    """3 x 18650 side-by-side tray (series).  Local: x length 77, z width 58.4, y 0..20; cells' axes along X."""
    Lx, Wz, H = 77.0, 58.4, 20.0
    pitch = 19.4
    cy = 10.2                                              # cell axis height
    base = Bc(0, 0, 0, Lx, cy, Wz)
    cavity = [Cx(-32.9, cy, (i - 1) * pitch, 19.2, 65.8) for i in range(3)]
    tray = cutall(base, *cavity)
    # slot between cell rows removed above axis -> keep end walls full height
    walls = comp([Bc(-Lx / 2 + 2.85, 0, 0, 5.7, H, Wz), Bc(Lx / 2 - 2.85, 0, 0, 5.7, H, Wz)])
    # side ribs
    ribs = [Bc(x, cy, z, 3.0, H - cy, 2.2) for x in (-12, 12) for z in (-pitch * 1.5 + 0.2, -pitch * 0.5, pitch * 0.5, pitch * 1.5 - 0.2)]
    parts = [("holder tray", comp([tray, walls]), C["plastic"]), ("holder ribs", comp(ribs), C["plastic"])]
    # series straps + contacts (silver) on the end walls
    straps = [Bc(-Lx / 2 + 0.3, 4, -pitch / 2, 0.6, 12, pitch + 8), Bc(Lx / 2 - 0.3, 4, pitch / 2, 0.6, 12, pitch + 8)]
    parts.append(("series straps", comp(straps), C["silver"]))
    # leads
    parts.append(("lead +", Cx(-Lx / 2 - 22, 8, -pitch, 1.6, 22), C["red"]))
    parts.append(("lead -", Cx(-Lx / 2 - 22, 8, pitch, 1.6, 22), C["dark"]))
    # cells
    cells = []
    for i in range(3):
        for nm, s, col in cell18650():
            cells.append((nm, s.translate(V(0, cy, (i - 1) * pitch)), col))
    # group the cell solids by colour
    for key, col in (("cell wrap", C["cell_blue"]), ("+ button", C["silver"]), ("- end cap", C["silver"])):
        parts.append(("18650 cells: " + key, comp([s for nm, s, c in cells if nm == key]), col))
    return parts


# ================================================================= 3S BMS board (56 x 21)
def bms3s():
    L, W = 56.0, 21.0
    P = [("PCB", Bc(0, 0, 0, L, 1.6, W), C["pcb_green"])]
    mos = [Bc(x, 1.6, z, 6.4, 2.3, 6.0) for x in (-18, -6, 6, 18) for z in (-5.5, 5.5)]
    P.append(("MOSFETs", comp(mos), C["ic"]))
    P.append(("balance IC", Bc(-23, 1.6, 0, 3.9, 1.5, 8.7), C["ic"]))
    sm = [Bc(x, 1.6, z, 2.0, 0.6, 1.2) for x in (-12, -9, 0, 3, 12, 15, 22) for z in (-8.8, 8.8)]
    P.append(("SMD resistors", comp(sm), C["cap_black"]))
    pads = [Bc(x, 1.6, 8.8, 4.0, 0.3, 3.2) for x in (-25,)] + [Bc(-25, 1.6, z, 4.0, 0.3, 3.0) for z in (-8, -3, 2, 7)]
    P.append(("solder pads", comp(pads + [Bc(25, 1.6, -7, 4.0, 0.3, 3.0), Bc(25, 1.6, 7, 4.0, 0.3, 3.0)]), C["tin"]))
    return P


# ================================================================= TB6612FNG breakout (20.5 x 20.5)
def tb6612():
    L = 20.5
    P = [("PCB", Bc(0, 0, 0, L, 1.6, L), C["pcb_red"])]
    P.append(("TB6612FNG", Bc(0, 1.6, 0, 8.6, 1.8, 7.7), C["ic"]))
    leads = [Bc(-3.9 + 0.65 * i, 1.6, s * 4.4, 0.3, 0.3, 1.0) for i in range(12) for s in (-1, 1)]
    P.append(("chip leads", comp(leads), C["tin"]))
    P.append(("bypass caps", comp([Bc(x, 1.6, z, 3.2, 1.6, 1.6) for x, z in ((-6, 6.2), (6, 6.2), (-6, -6.2), (6, -6.2))]), C["tan"]))
    for s in (-1, 1):
        pl, pins = header_x(8, 0, s * 8.98, 1.6)
        P.append(("header body", pl, C["plastic"]))
        P.append(("header pins", pins, C["gold"]))
    return P


# ================================================================= Arduino Nano (43.2 x 18.5)
def nano():
    L, W = 43.2, 18.5
    P = [("PCB", Bc(0, 0, 0, L, 1.6, W), C["pcb_blue"])]
    P.append(("mini-USB shell", Bc(-L / 2 - 1.5 + 4.5, 1.6, 0, 9.0, 3.9, 7.7), C["silver"]))
    P.append(("ATmega328 TQFP-32", Bc(5, 1.6, 0, 7.0, 1.0, 7.0), C["ic"]))
    P.append(("ATmega leads", comp([Bc(5, 1.6, 0, 9.0, 0.25, 9.0)]), C["tin"]))
    P.append(("CH340G", Bc(-8, 1.6, 0, 4.0, 1.7, 9.9), C["ic"]))
    P.append(("crystal", Bc(-1.5, 1.6, 5.5, 3.2, 0.9, 2.5), C["silver"]))
    P.append(("reset button", Bc(15, 1.6, 0, 3.5, 3.4, 6.0), C["silver"]))
    P.append(("LEDs", comp([Bc(x, 1.6, 7.8, 1.6, 0.6, 0.8) for x in (14, 16, 18, 20)]), C["green"]))
    # two 15-pin rows 15.24 apart
    for s in (-1, 1):
        pl, pins = header_x(15, 0, s * 7.62, 1.6)
        P.append(("header body", pl, C["plastic"]))
        P.append(("header pins", pins, C["gold"]))
    pl = Bc(L / 2 - 2.5, 1.6, 0, 5.08, 2.5, 7.62)          # ICSP 2x3 at +x end
    P.append(("ICSP header", pl, C["plastic"]))
    P.append(("ICSP pins", comp([Bc(L / 2 - 2.5 + dx, -0.4, dz, 0.64, 9.0, 0.64) for dx in (-1.27, 1.27) for dz in (-2.54, 0, 2.54)]), C["gold"]))
    return P


# ================================================================= XL4015 5A buck module (51 x 23)
def xl4015():
    L, W = 51.0, 23.0
    P = [("PCB", Bc(0, 0, 0, L, 1.6, W), C["pcb_blue"])]
    ring = cutall(Cy(-13, 1.6, 0, 17.0, 9.0), Cy(-13, 1.6, 0, 8.0, 9.0))
    P.append(("inductor core", ring, C["tan"]))
    wind = cutall(Cy(-13, 2.6, 0, 18.4, 6.4), Cy(-13, 2.6, 0, 6.5, 6.4))
    P.append(("inductor winding", wind, C["copper"]))
    P.append(("electrolytic caps", comp([Cy(6, 1.6, -6.5, 10.0, 14.0), Cy(6, 1.6, 6.5, 10.0, 14.0)]), C["cap_black"]))
    P.append(("cap tops", comp([Cy(6, 15.6, -6.5, 8.0, 0.2), Cy(6, 15.6, 6.5, 8.0, 0.2)]), C["silver"]))
    P.append(("XL4015", Bc(18, 1.6, -5, 10.2, 4.6, 9.2), C["ic"]))
    P.append(("heatsink", comp([Bc(18, 6.2, -5, 14.0, 1.5, 11.0)] + [Bc(18 - 6 + 2 * i, 7.7, -5, 1.0, 6.0, 11.0) for i in range(7)]), C["alu"]))
    P.append(("Schottky diode", Bc(18, 1.6, 6, 6.6, 2.4, 7.0), C["ic"]))
    P.append(("LM358", Bc(-2, 1.6, 9, 4.0, 1.5, 5.0), C["ic"]))
    P.append(("trim pots", comp([Bc(-21, 1.6, -9.5, 4.8, 9.5, 9.5), Bc(-6.5, 1.6, -9.5, 4.8, 9.5, 9.5)]), C["blue_term"]))
    P.append(("LEDs", comp([Cy(-24, 1.6, 8, 3.0, 4.0), Cy(-24, 1.6, 4, 3.0, 4.0)]), C["red"]))
    P.append(("solder pads", comp([Bc(x, 1.6, z, 4.5, 0.3, 4.5) for x in (-22.5, 22.5) for z in (-6.5, 6.5)]), C["tin"]))
    return P


# ================================================================= HC-SR04 ultrasonic (vertical: z = forward)
def hcsr04():
    """local origin: PCB bottom-edge centre on the mounting plane.  PCB 45 x 20 x 1.6; x length, y up, z forward."""
    P = [("PCB", Bc(0, 0, 0, 45.0, 20.0, 1.6).translate(V(0, 0, 0)), C["pcb_blue"])]
    # (Bc puts z centre at 0 -> shift so PCB occupies z 0..1.6)
    P[0] = ("PCB", cq.Solid.makeBox(45.0, 20.0, 1.6, V(-22.5, 0, 0)), C["pcb_blue"])
    for sx in (-13.0, 13.0):
        can = Cz(sx, 10.0, 1.6, 16.2, 12.0)
        face = Cz(sx, 10.0, 13.0, 14.0, 0.6)
        ring = cutall(Cz(sx, 10.0, 1.6, 17.0, 1.2), Cz(sx, 10.0, 1.6, 16.2, 1.2))
        P.append(("transducer can", can, C["alu"]))
        P.append(("transducer mesh", face, C["mesh"]))
    P.append(("crystal", cq.Solid.makeBox(11.0, 3.8, 4.5, V(-5.5, 8.2, -4.5)), C["silver"]))
    P.append(("back ICs", comp([cq.Solid.makeBox(8.7, 1.5, 3.9, V(x - 4.35, y, -1.5)) for x, y in ((-14, 14.0), (14, 14.0), (0, 3.0))]), C["ic"]))
    pins = [cq.Solid.makeBox(0.64, 0.64, 8.5, V(-3.81 + 2.54 * i - 0.32, 1.3, -6.9)) for i in range(4)]
    P.append(("header body", cq.Solid.makeBox(10.2, 2.5, 2.54, V(-5.1, 0.6, -2.54)), C["plastic"]))
    P.append(("header pins", comp(pins), C["gold"]))
    # small L-bracket (printed) that holds it upright
    base = cq.Solid.makeBox(47.0, 2.0, 21.0, V(-23.5, -2.0, -7.0))
    clips = [cq.Solid.makeBox(2.0, 9.0, 6.0, V(sx - 1.0, 0, -1.0)) for sx in (-24.5, 24.5)]
    P.append(("mounting bracket", comp([base] + clips), C["dark"]))
    return P


# ================================================================= MPU6050 GY-521 (21.2 x 16.4)
def mpu6050():
    L, W = 21.2, 16.4
    P = [("PCB", cutall(Bc(0, 0, 0, L, 1.6, W), Cy(-8.9, -0.1, 5.8, 3.2, 2.0), Cy(-8.9, -0.1, -5.8, 3.2, 2.0)), C["pcb_navy"])]
    P.append(("MPU-6050", Bc(1, 1.6, 0, 4.0, 0.9, 4.0), C["ic"]))
    P.append(("regulator", Bc(5.5, 1.6, -5, 3.0, 1.1, 1.4), C["ic"]))
    P.append(("SMD parts", comp([Bc(x, 1.6, z, 1.6, 0.5, 0.8) for x, z in ((-2, 5), (2, 5.5), (4, 3), (-3, -5), (0, -6), (6.5, 2))]), C["tan"]))
    P.append(("LED", Bc(7, 1.6, 6, 1.6, 0.6, 0.8), C["red"]))
    pl, pins = header_z(8, 8.0, 0, 1.6)
    P.append(("header body", pl, C["plastic"]))
    P.append(("header pins", pins, C["gold"]))
    return P


# ================================================================= MG90S micro servo (shaft along +Y)
def mg90s(boss_h=2.5):
    """body 22.8 x 22.5 x 12.4, flange 32.5 long; shaft 5.8 mm in from the -x end.  Origin: body base centre."""
    sx = -5.8
    body = Bc(0, 0, 0, 22.8, 22.5, 12.4)
    P = [("body", body, C["servo"])]
    fl = cutall(Bc(0, 15.4, 0, 32.5, 2.4, 12.2), Cy(-14.3, 15.0, 0, 2.2, 3.2), Cy(14.3, 15.0, 0, 2.2, 3.2))
    P.append(("mounting flange", fl, C["servo"]))
    P.append(("gear housing", Cy(sx, 22.5, 0, 11.8, boss_h), C["servo"]))
    P.append(("2nd boss", Cy(1.0, 22.5, 0, 5.2, 1.6), C["servo"]))
    P.append(("output shaft", Cy(sx, 22.5 + boss_h, 0, 4.8, 3.3), C["silver"]))
    hub_y = 22.5 + boss_h
    bore = Cy(sx, hub_y - 0.1, 0, 4.9, 4.2)
    P.append(("horn hub", Cy(sx, hub_y, 0, 7.0, 3.8).cut(bore), C["white"]))
    P.append(("horn arm", Bc(sx + 8.5, hub_y, 0, 20.0, 1.6, 4.5).cut(bore), C["white"]))
    P.append(("horn screw", Cy(sx, hub_y + 3.8, 0, 3.4, 1.0), C["silver"]))
    P.append(("cable", comp([Cx(11.4, 4.0, z, 1.3, 16.0) for z in (-1.4, 0, 1.4)]), C["orange"]))
    return P


# ================================================================= USB UVC camera board (38 x 38)
def usb_camera():
    """PCB centre at origin, plane z=0..1.6, lens toward +Z; x 38 wide, y 38 tall."""
    pcb = cq.Solid.makeBox(38.0, 38.0, 1.6, V(-19, -19, 0))
    for sx in (-16.5, 16.5):
        for sy in (-16.5, 16.5):
            pcb = pcb.cut(Cz(sx, sy, -0.1, 2.8, 2.0))
    P = [("PCB", pcb, C["pcb_green"])]
    P.append(("sensor holder", cq.Solid.makeBox(20, 20, 6.0, V(-10, -10, 1.6)), C["plastic"]))
    P.append(("M12 lens barrel", Cz(0, 0, 7.6, 14.0, 7.0), C["plastic"]))
    P.append(("lens ring", cutall(Cz(0, 0, 14.6, 13.0, 1.0), Cz(0, 0, 14.6, 9.0, 1.0)), C["silver"]))
    P.append(("lens glass", Cz(0, 0, 14.9, 9.0, 0.7), C["lens"]))
    P.append(("USB bridge IC", cq.Solid.makeBox(8, 8, 1.2, V(-4, -9, -1.2)), C["ic"]))
    P.append(("back parts", comp([cq.Solid.makeBox(4, 3, 1.0, V(x - 2, y, -1.0)) for x, y in ((-10, 8), (10, 8), (8, -10))]), C["tan"]))
    P.append(("USB connector", cq.Solid.makeBox(6.0, 3.0, 4.0, V(-3, -19, -4.0)), C["silver"]))
    P.append(("USB cable", cq.Solid.makeCylinder(2.0, 30, V(0, -19, -2.0), V(0, -1, 0)), C["dark"]))
    return P


# ================================================================= pan-tilt bracket pieces (printed / sheet)
def bracket_plate(x0, y0, z0, dx, dy, dz, holes=()):
    s = cq.Solid.makeBox(dx, dy, dz, V(x0, y0, z0))
    for h in holes:
        s = s.cut(h)
    return s


# ================================================================= emergency stop (Ø30 mini)
def estop():
    base = up(cq.Workplane("XY").circle(15.0).extrude(14.0).faces(">Z").edges().chamfer(1.0))
    ring = Cy(0, 14.0, 0, 18.0, 3.0)
    head = up(cq.Workplane("XY").circle(15.0).extrude(12.0).faces(">Z").edges().fillet(5.0)).translate(V(0, 17.0, 0))
    screws = comp([Cy(sx, 14.0, 0, 3.0, 0.8) for sx in (-11.0, 11.0)])
    return [("body (yellow)", base, C["yellow"]), ("collar", ring, C["dark"]), ("mushroom head", head, C["red"]),
            ("mount screws", screws, C["silver"])]


# ================================================================= KCD1 rocker switch (through-panel)
def rocker():
    """panel face at y=0: flange + rocker above, body below (-24).  Needs a 21 x 15 hole."""
    flange = cq.Workplane("XY").box(25.0, 1.5, 19.0).translate((0, 0.75, 0)).edges("|Y").fillet(2).val()
    rk = cq.Workplane("XY").box(20.4, 8.0, 14.4).translate((0, 1.5 + 4.0, 0)).edges().chamfer(1.4).val()
    body = Bc(0, -24.0, 0, 20.8, 24.0, 14.8)
    tabs = comp([Bc(x, -32.0, 0, 6.3, 8.0, 0.8) for x in (-5.0, 5.0)])
    return [("flange", flange, C["dark"]), ("rocker cap", rk, C["red"]), ("body (below panel)", body, C["dark"]),
            ("terminals", tabs, C["silver"])]


# ================================================================= 5 mm LED in chrome bezel (through-panel)
def led_bezel(col):
    bezel = cutall(Cy(0, 0, 0, 8.0, 3.0), Cy(0, 0, 0, 5.2, 3.0))
    flange = cutall(Cy(0, 0, 0, 9.5, 0.6), Cy(0, 0, 0, 5.2, 0.6))
    dome = Cy(0, 0, 0, 5.0, 4.5)
    body = Cy(0, -7.0, 0, 6.8, 7.0)
    return [("bezel", comp([bezel, flange]), C["silver"]), ("LED lens", dome, col), ("clip body (below)", body, C["dark"])]


# ================================================================= active buzzer Ø12 x 9.5
def buzzer():
    body = cutall(Cy(0, 0, 0, 12.0, 9.5), Cy(0, 8.0, 0, 1.6, 1.6))
    plus = Bc(-3.6, 9.5, 3.4, 1.8, 0.2, 0.5)
    return [("body", body, C["plastic"]), ("seal / marking", plus, C["yellow"])]
