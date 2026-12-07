"""Concept outer covering (exported-STEP frame, mm, Y up, front +Z). Visual concept, not a fit-checked design."""
import cadquery as cq
from cadquery import Vector as V
from modules import Bc, Cy, Cx, Cz, cutall, comp

WHITE = (0.94, 0.95, 0.96); TEAL = (0.05, 0.62, 0.66); DARK = (0.16, 0.17, 0.19)
GREYDOOR = (0.78, 0.80, 0.84); GLASS = (0.04, 0.08, 0.14)

def rbox(x0, x1, y0, y1, z0, z1, r):
    b = cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
    return cq.Workplane(obj=b).edges("|Y").fillet(r).val()

def build_shell():
    P = []
    # ---- body tub (open top) + lid rim
    outer = rbox(-80, 68, 2, 84, -103, 103, 14)
    inner = rbox(-77.5, 65.5, 0, 86, -100.5, 100.5, 11.5)
    tub = outer.cut(inner)
    for x in (-55, -29, 9, 35):                                  # ultrasonic windows
        tub = tub.cut(Cz(x, 56, 99.0, 19.0, 6.0))
    for y in (50, 56, 62, 68, 74):                                # vent slots (Pi side, buck side)
        for z0, z1 in ((20, 60), (-50, -20)):
            tub = tub.cut(Bc(66.5, y, (z0 + z1) / 2, 6.0, 2.6, z1 - z0))
        tub = tub.cut(Bc(-78.5, y, 0, 6.0, 2.6, 80))
    tub = tub.cut(Cz(40, 30, -104.5, 12.0, 6.0))                 # charging socket
    P.append(("body shell (white)", tub, WHITE))
    ring = rbox(-80.6, 68.6, 40, 46, -103.6, 103.6, 14.6).cut(rbox(-80, 68, 39, 47, -103, 103, 14))
    P.append(("colour stripe", ring, TEAL))
    P.append(("soft front bumper", rbox(-83, 71, 8, 34, 102, 109, 3), DARK))
    door = cq.Workplane(obj=cq.Solid.makeBox(80, 50, 3.2, V(-35, 14, -106.2))).edges("|Z").fillet(4).val()
    P.append(("battery door", door, GREYDOOR))
    P.append(("door screws", comp([Cz(x, y, -108, 4, 2) for x in (-31, 41) for y in (18, 60)]), DARK))
    lid = rbox(-80, 68, 84, 87, -20, 103, 14)
    lid = lid.cut(Bc(-9, 83, 51, 82, 6, 120))                     # lidar opening, open to the front
    for z in (62, 48, 34):
        lid = lid.cut(Cy(-70, 83, z, 10.0, 6))
    lid = lid.cut(Cy(-57, 83, 85, 16.0, 6)).cut(Bc(50, 83, 40, 28, 6, 22))
    P.append(("top lid frame", lid, WHITE))
    # ---- wheel fenders
    fen = []
    for x0 in (80.5, -110.5):
        for z in (59, -59):
            f = cutall(Cx(x0, 23.8, z, 76.0, 30.0), Cx(x0 - 0.1, 23.8, z, 70.0, 30.2))
            f = f.intersect(Bc(x0 + 15, 23.8, z, 40, 50, 90))
            fen.append(f)
    P.append(("wheel fenders", comp(fen), WHITE))
    # ---- mast cable duct (segments on the rear face of the rod, rod = x -25..5, z -75..-45)
    segs = [rbox(-19, -1, y0, y0 + 130, -87, -74, 5) for y0 in range(140, 790, 160)]
    P.append(("mast cable duct segments", comp(segs), WHITE))
    # ---- head: fixed cover over the pan servo + rotating camera pod
    P.append(("pan servo cover", rbox(-38, 28, 940, 972, -72, -48, 6), WHITE))
    pod = rbox(-64, 22, 972.5, 1024, -76, -44, 10).cut(Bc(-10, 985, -46, 42, 32, 4.5))
    P.append(("camera pod", pod, WHITE))
    P.append(("camera window", Bc(-10, 986, -46.5, 40, 30, 2.0), GLASS))
    P.append(("pod accent", rbox(-64.4, 22.4, 1012, 1016, -76.4, -43.6, 10), TEAL))
    return P

if __name__ == "__main__":
    for n, s, c in build_shell():
        b = s.BoundingBox()
        print("%-28s solids %d valid %s  x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (n, len(s.Solids()), s.isValid(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
