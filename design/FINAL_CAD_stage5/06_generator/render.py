"""Offscreen VTK renders of the BREP cache.  python3 render.py <view> ..."""
import sys, os, json, math
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import cadquery as cq
from cadquery import Vector as V

OUT = "/home/claude/final/out"
META = json.load(open(f"{OUT}/parts_meta.json"))
_cache = {}

def mesh(i, tol=0.15):
    if i in _cache:
        return _cache[i]
    s = cq.Shape.importBrep(f"{OUT}/brep/{i:04d}.brep")
    vs, ts = s.tessellate(tol, 0.25)
    pts = np.array([[v.x, v.y, v.z] for v in vs], dtype=float) if vs else np.zeros((0, 3))
    tri = np.array(ts, dtype=np.int64) if ts else np.zeros((0, 3), dtype=np.int64)
    _cache[i] = (pts, tri)
    return pts, tri

def polydata(pts, tri):
    pd = vtk.vtkPolyData()
    vp = vtk.vtkPoints(); vp.SetData(numpy_to_vtk(pts, deep=True)); pd.SetPoints(vp)
    cells = np.hstack([np.full((len(tri), 1), 3, dtype=np.int64), tri]).ravel()
    ca = vtk.vtkCellArray(); ca.SetCells(len(tri), numpy_to_vtkIdTypeArray(cells, deep=True)); pd.SetPolys(ca)
    return pd

def render(out, eye_dir, hide=lambda m: False, explode=None, size=(1800, 1400), focus=None, ortho=False, zoom=1.0,
           title=None, edges=True, bg=(1, 1, 1), only=None, cam_focus=None, cam_scale=None, viewup=None, flat_bg=False):
    ren = vtk.vtkRenderer(); ren.SetBackground(*bg)
    if not flat_bg:
        ren.SetBackground2(0.86, 0.89, 0.93); ren.GradientBackgroundOn()
    rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetSize(*size); rw.AddRenderer(ren); rw.SetMultiSamples(8)
    bounds = None
    for m in META:
        if only is not None and not only(m):
            continue
        if hide(m):
            continue
        pts, tri = mesh(m["i"])
        if len(tri) == 0:
            continue
        if explode:
            pts = pts + np.array(explode(m))
        pd = polydata(pts, tri)
        nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(35); nf.SplittingOn(); nf.Update()
        mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(nf.GetOutputPort())
        a = vtk.vtkActor(); a.SetMapper(mp)
        pr = a.GetProperty(); pr.SetColor(*m["colour"]); pr.SetAmbient(0.25); pr.SetDiffuse(0.75); pr.SetSpecular(0.25); pr.SetSpecularPower(25)
        if m["kind"] in ("laser-cut",) and "acrylic" in m["material"]:
            pr.SetOpacity(0.55)
        ren.AddActor(a)
        if edges and m["kind"] in ("laser-cut", "printed", "shell", "workshop", "tube"):
            fe = vtk.vtkFeatureEdges(); fe.SetInputData(pd); fe.BoundaryEdgesOn(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(40)
            fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff(); fe.ColoringOff()
            em = vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort())
            ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.15, 0.15, 0.17); ea.GetProperty().SetLineWidth(1.0)
            ren.AddActor(ea)
        b = pts.min(0), pts.max(0)
        bounds = b if bounds is None else (np.minimum(bounds[0], b[0]), np.maximum(bounds[1], b[1]))
    if focus is not None:
        bounds = (np.array(focus[0], float), np.array(focus[1], float))
    c = (bounds[0] + bounds[1]) / 2
    r = np.linalg.norm(bounds[1] - bounds[0]) / 2
    d = np.array(eye_dir, float); d /= np.linalg.norm(d)
    cam = ren.GetActiveCamera()
    if cam_focus is not None:
        c = np.array(cam_focus, float)
    cam.SetFocalPoint(*c); cam.SetPosition(*(c + d * max(r, 600.0) * 4.0)); cam.SetViewUp(0, 1, 0)
    if abs(d[1]) > 0.95:
        cam.SetViewUp(0, 0, -1)
    if viewup is not None:
        cam.SetViewUp(*viewup)
    cam.SetViewAngle(28)
    if ortho:
        cam.ParallelProjectionOn(); cam.SetParallelScale(cam_scale if cam_scale else r * 0.75 / zoom)
    else:
        cam.Zoom(zoom * 1.05)
    ren.ResetCameraClippingRange()
    lk = vtk.vtkLightKit(); lk.SetKeyLightIntensity(0.85); lk.AddLightsToRenderer(ren)
    rw.Render()
    w = vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.Update()
    pw = vtk.vtkPNGWriter(); pw.SetFileName(out); pw.SetInputConnection(w.GetOutputPort()); pw.Write()
    if title:
        from PIL import Image, ImageDraw, ImageFont
        im = Image.open(out); dr = ImageDraw.Draw(im)
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
        dr.text((30, 24), title, font=f, fill=(25, 30, 40)); im.save(out)

SHELL = lambda m: m["kind"] in ("shell",) or m["group"].startswith("Shell")
if __name__ == "__main__":
    views = sys.argv[1:] or ["hero"]
    for v in views:
        if v == "hero":
            render(f"{OUT}/r_hero.png", (-1.0, 0.55, 1.3), title="Final robot (config D): front 3/4")
        if v == "rear":
            render(f"{OUT}/r_rear.png", (1.0, 0.5, -1.3), title="Rear 3/4")
        if v == "chassis":
            render(f"{OUT}/r_chassis.png", (-1.0, 0.75, 1.25), hide=SHELL, title="Chassis without the shell",
                   only=lambda m: not m["group"].startswith("Mast & head") or m["name"].startswith("Mast base") or "mast base" in m["name"] or m["name"] == "Mast tube",
                   focus=((-140, -25, -130), (140, 160, 130)))
        if v == "side":
            render(f"{OUT}/r_side.png", (1, 0, 0), ortho=True, title="Side (right)")
        if v == "front":
            render(f"{OUT}/r_front.png", (0, 0, 1), ortho=True, title="Front")

def detail(v):
    import params as p
    if v == "drive":
        render(f"{OUT}/r_drive.png", (1.0, 0.7, 0.9), hide=lambda m: SHELL(m) or m["name"] in ("Middle plate", "Upper plate") or m["group"].startswith(("Control", "Sensors", "Mast", "Safety")) or m["name"].startswith("Wheel 70x40 FR"),
               focus=((30, -25, 30), (135, 50, 120)), title="Front-right wheel module (wheel hidden)")
    if v == "head":
        render(f"{OUT}/r_head.png", (-0.8, 0.35, 1.0), hide=lambda m: m["name"].startswith(("Camera pod", "Pan servo cover", "Tower segment 4")),
               focus=((-95, 700, -110), (95, 860, -5)), title="Head: pod and servo cover hidden")
    if v == "middeck":
        render(f"{OUT}/r_middeck.png", (0, 1, 0.0001), hide=lambda m: SHELL(m) or m["group"].startswith("Mast") or m["name"].startswith(("Upper plate", "YDLIDAR", "Screw M2.5x8 pan lidar", "Master", "Status", "Buzzer", "DC charge", "Screw M3x8 button standoff top", "Nut M3 nylock lid", "Screw M3x10 CSK lid", "Nut M4", "Washer M4", "Screw M4x16")) or m["group"].startswith("Safety"),
               ortho=True, focus=((-140, -10, -130), (140, 90, 130)), title="Middle deck from above (upper deck removed)")
    if v == "bottom":
        render(f"{OUT}/r_bottom.png", (0.35, -1, 0.25), hide=lambda m: SHELL(m) and not m["name"].startswith("Skirt brace"),
               only=lambda m: m["group"].startswith(("Drive", "Chassis", "Power", "Shell")) , focus=((-140, -25, -130), (140, 60, 130)), title="Underside")
    if v == "exploded":
        UP = ("Upper plate", "YDLIDAR", "Screw M2.5x8 pan lidar", "Master switch", "Status LED", "Buzzer", "DC charge", "Screw M3x8 button standoff top", "Nut M3 nylock lid")
        MID = ("Middle plate", "Standoff M3x40", "Screw M3x8 button standoff low", "Screw M3x10 pan deck tie")
        def ex(m):
            g, n = m["group"], m["name"]
            if g.startswith("Shell/tower") or n.startswith(("Tower segment", "Tower joint")):
                return (-330, 300, 0)
            if g.startswith(("Shell/head", "Mast & head/head")) or n.startswith(("Emergency stop", "Head mount", "Insert M3 head", "Screw M4x20 SHCS head", "Nut M4 nylock head", "Tower rib", "Set screw M3x6 rib")):
                return (0, 300, 0)
            if g.startswith("Mast & head/mast"):
                return (0, 300, 0) if n.startswith(("Mast tube",)) else (0, 190, 0)
            if g.startswith("Shell/skirt") and not n.startswith(("Skirt brace", "Insert M3 brace", "Screw M3x10 CSK brace", "Screw M3x8 button brace")):
                return (0, 250, 0) if not n.startswith("Screw M3x10 CSK lid") else (0, 250, 0)
            if n.startswith(UP) or g.startswith("Sensors/lidar"):
                return (0, 150, 0)
            if n.startswith(MID) or g.startswith(("Control", "Sensors/ultrasonic")):
                return (0, 75, 0)
            return (0, 0, 0)
        render(f"{OUT}/r_exploded.png", (-1.0, 0.40, 1.15), explode=ex, size=(1800, 2200), title="Exploded view: decks, skirt, mast + head, tower shell (moved aside)")
if __name__ == "__main__":
    for v in sys.argv[1:]:
        detail(v)
