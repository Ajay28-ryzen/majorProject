"""Geometry helpers and standard fasteners (ISO-proportioned, threads not modelled). Frame: y up."""
import math
import cadquery as cq
from cadquery import Vector as V

def Bc(cx, y0, cz, dx, dy, dz):
    return cq.Solid.makeBox(dx, dy, dz, V(cx - dx / 2, y0, cz - dz / 2))

def Bx(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def Cy(cx, y0, cz, d, h):
    return cq.Solid.makeCylinder(d / 2, h, V(cx, y0, cz), V(0, 1, 0))

def Cx(x0, cy, cz, d, L):
    return cq.Solid.makeCylinder(d / 2, L, V(x0, cy, cz), V(1, 0, 0))

def Cz(cx, cy, z0, d, L):
    return cq.Solid.makeCylinder(d / 2, L, V(cx, cy, z0), V(0, 0, 1))

def cone_y(cx, y0, cz, d0, d1, h):
    return cq.Solid.makeCone(d0 / 2, d1 / 2, h, V(cx, y0, cz), V(0, 1, 0))

def comp(shapes):
    return cq.Compound.makeCompound([s for s in shapes])

def cut(a, *bs):
    for b in bs:
        if b is None:
            continue
        a = a.cut(b)
    return a

def fuse(*s):
    a = s[0]
    for b in s[1:]:
        a = a.fuse(b)
    return a.clean()

def _y_up(solid):
    """build in XY (extrude +Z) -> rotate so local +Z becomes global +Y (local y -> global -z)."""
    return solid.rotate(V(0, 0, 0), V(1, 0, 0), -90)

def rbox(x0, x1, y0, y1, z0, z1, r, top_fillet=0.0, bot_fillet=0.0):
    w, d = x1 - x0, z1 - z0
    wp = cq.Workplane("XY").rect(w, d).extrude(y1 - y0)
    if r > 0:
        wp = wp.edges("|Z").fillet(min(r, w / 2 - 0.01, d / 2 - 0.01))
    if top_fillet > 0:
        wp = wp.faces(">Z").edges().fillet(top_fillet)
    if bot_fillet > 0:
        wp = wp.faces("<Z").edges().fillet(bot_fillet)
    return _y_up(wp.val()).translate(V((x0 + x1) / 2, y0, (z0 + z1) / 2))

def rrect_wire(cx, cz, w, d, r, y):
    wire = cq.Workplane("XY").rect(w, d).val()
    wire = wire.fillet2D(r, wire.Vertices())
    return _y_up(wire).translate(V(cx, y, cz))

def loft_y(sections):
    """sections: list of (cx, cz, w, d, r, y)"""
    return cq.Solid.makeLoft([rrect_wire(*s) for s in sections], ruled=True)

def slot_y(x0, x1, cz, w, y0, h):
    """stadium slot along x, full radius ends, vertical extrusion"""
    r = w / 2
    return fuse(Bx(x0 + r, x1 - r, y0, y0 + h, cz - r, cz + r), Cy(x0 + r, y0, cz, w, h), Cy(x1 - r, y0, cz, w, h))

def rot_about(shape, centre, axis, deg):
    return shape.rotate(V(*centre), V(centre[0] + axis[0], centre[1] + axis[1], centre[2] + axis[2]), deg)

def place(shape, dx=0, dy=0, dz=0):
    return shape.translate(V(dx, dy, dz))

# ------------------------------------------------------------------ fasteners (all built along -Y from a bearing plane, then oriented)
# ISO dims: d -> (pan head dk, k), (button dk, k), (csk dk), (socket dk, k), (hex nut s, m), (nylock h)
PAN = {2.0: (4.0, 1.3), 2.5: (5.0, 1.5), 3.0: (5.6, 1.8), 4.0: (8.0, 2.4), 5.0: (9.5, 3.0)}
BTN = {2.5: (4.4, 1.3), 3.0: (5.7, 1.65), 4.0: (7.6, 2.2), 5.0: (9.5, 2.75)}
CSK = {2.5: 4.7, 3.0: 5.5, 4.0: 7.5, 5.0: 9.2}
SHCS = {2.5: (4.5, 2.5), 3.0: (5.5, 3.0), 4.0: (7.0, 4.0)}
NUT = {2.0: (4.0, 1.6), 2.5: (5.0, 2.0), 3.0: (5.5, 2.4), 4.0: (7.0, 3.2), 5.0: (8.0, 4.0)}
NYL = {3.0: 4.0, 4.0: 5.0}

def _orient(s, at, axis):
    """s is built at origin pointing -Y (shank down). axis = direction the shank points."""
    ax = V(*axis).normalized()
    down = V(0, -1, 0)
    if (ax - down).Length > 1e-6:
        if (ax + down).Length < 1e-6:
            s = s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
        else:
            rot_axis = down.cross(ax)
            ang = math.degrees(math.acos(max(-1, min(1, down.dot(ax)))))
            s = s.rotate(V(0, 0, 0), rot_axis, ang)
    return s.translate(V(*at))

def screw(kind, d, L, at, axis=(0, -1, 0)):
    """head bears on the plane through `at`; shank of length L goes along `axis`. kind: pan, btn, csk, shcs, set"""
    if kind == "pan":
        dk, k = PAN[d]
        head = Cy(0, 0, 0, dk, k)
        shank = Cy(0, -L, 0, d, L)
    elif kind == "btn":
        dk, k = BTN[d]
        head = cq.Solid.makeCone(dk / 2, dk / 2 * 0.62, k, V(0, 0, 0), V(0, 1, 0))
        shank = Cy(0, -L, 0, d, L)
    elif kind == "shcs":
        dk, k = SHCS[d]
        head = Cy(0, 0, 0, dk, k).cut(cq.Solid.makeCylinder(d * 0.33, k, V(0, k * 0.4, 0), V(0, 1, 0)))
        shank = Cy(0, -L, 0, d, L)
    elif kind == "csk":       # L is overall length (head included); head top at `at`
        dk = CSK[d]
        hk = (dk - d) / 2.0
        head = cq.Solid.makeCone(d / 2, dk / 2, hk, V(0, -hk, 0), V(0, 1, 0))
        shank = Cy(0, -L, 0, d, L - hk)
    else:
        raise ValueError(kind)
    s = head.fuse(shank).clean()
    return _orient(s, at, axis)

def nut(d, at, axis=(0, 1, 0), nylock=False):
    """nut sits on the plane through `at`, body extends along `axis`"""
    s_af, m = NUT[d]
    h = NYL.get(d, m) if nylock else m
    hexs = cq.Workplane("XY").polygon(6, s_af / math.cos(math.radians(30))).extrude(h).val()
    hexs = _y_up(hexs).cut(Cy(0, 0, 0, d, h))
    hexs = hexs.translate(V(0, -h, 0))          # occupies y -h..0 => along -Y
    return _orient(hexs, at, axis)

def washer(d, at, axis=(0, 1, 0), od=None, t=None):
    od = od or {2.5: 5.0, 3.0: 7.0, 4.0: 9.0, 5.0: 10.0}[d]
    t = t or {2.5: 0.5, 3.0: 0.5, 4.0: 0.8, 5.0: 1.0}[d]
    w = Cy(0, -t, 0, od, t).cut(Cy(0, -t, 0, d + 0.2, t))
    return _orient(w, at, axis)

def hex_standoff(d, af, L, at, male=0.0):
    """vertical hex standoff from y=at[1] up L; female both ends (bore shown as the tap core)"""
    s = cq.Workplane("XY").polygon(6, af / math.cos(math.radians(30))).extrude(L).val()
    s = _y_up(s).cut(Cy(0, 0, 0, d * 0.85, L))
    if male > 0:
        s = s.fuse(Cy(0, L, 0, d, male))
    return s.translate(V(*at))

def heat_insert(d, at, L=None, axis=(0, 1, 0)):
    """brass heat-set insert; `at` = mouth, body extends along `axis`"""
    od = {2.5: 3.5, 3.0: 4.2, 4.0: 5.6}[d]
    L = L or {2.5: 4.0, 3.0: 5.7, 4.0: 8.1}[d]
    s = Cy(0, -L, 0, od, L).cut(Cy(0, -L, 0, d, L))
    return _orient(s, at, (axis[0] * -1, axis[1] * -1, axis[2] * -1)) if False else _orient(s, at, axis)

def insert_hole(d):
    return {2.5: 3.2, 3.0: 4.0, 4.0: 5.3}[d]

def csk_cutter(d, x, y_face, z, depth_through, up=True):
    """countersink + through hole cutter for a CSK screw entering from the face at y_face going +y (up=True)"""
    dk = CSK[d] + 0.4
    hk = (dk - d) / 2.0
    sgn = 1 if up else -1
    cone = cq.Solid.makeCone(dk / 2, (d + 0.4) / 2, hk, V(x, y_face, z), V(0, sgn, 0))
    hole = cq.Solid.makeCylinder((d + 0.4) / 2, depth_through, V(x, y_face, z), V(0, sgn, 0))
    return cone.fuse(hole)
