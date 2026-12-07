"""Pull Ajay's Raspberry Pi 4 and YDLIDAR X4 models (with colours) out of the mounted STEP into small STEP files,
in the STEP's world frame. Usage: python3 -I extract.py <step>"""
import sys, time
sys.path.insert(0, "/home/claude/final/src")
from load_xcaf import load
import cadquery as cq
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType, XCAFDoc_ColorTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.Quantity import Quantity_Color
t = time.time()
doc = load(sys.argv[1]); print("read %.0fs" % (time.time() - t), flush=True)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
def nm(l):
    a = TDataStd_Name(); return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), a) else ""
def colour(lab, shp):
    c = Quantity_Color()
    for typ in (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen):
        try:
            if XCAFDoc_ColorTool.GetColor_s(lab, typ, c):
                return (c.Red(), c.Green(), c.Blue())
        except Exception:
            pass
        try:
            if ct.GetColor(shp, typ, c):
                return (c.Red(), c.Green(), c.Blue())
        except Exception:
            pass
    return None
groups = {"pi4": [], "lidar": []}
def walk(lab, path, loc, inherit=None):
    ref = TDF_Label(); real = lab
    if st.IsReference_s(lab):
        st.GetReferredShape_s(lab, ref); real = ref; loc = loc.Multiplied(st.GetLocation_s(lab))
    n = nm(lab) or nm(real); p = path + "/" + n
    col = colour(lab, st.GetShape_s(real)) or colour(real, st.GetShape_s(real)) or inherit
    if st.IsAssembly_s(real):
        comps = TDF_LabelSequence(); st.GetComponents_s(real, comps)
        for i in range(1, comps.Length() + 1):
            walk(comps.Value(i), p, loc, col)
    else:
        key = "pi4" if "Raspberry Pi 4" in p else ("lidar" if "ydlidar" in p.lower() else None)
        if key:
            groups[key].append((n, cq.Shape.cast(st.GetShape_s(real).Moved(loc)), col))
free = TDF_LabelSequence(); st.GetFreeShapes(free)
for i in range(1, free.Length() + 1):
    walk(free.Value(i), "", TopLoc_Location())
for k, parts in groups.items():
    a = cq.Assembly(name=k)
    for i, (n, s, c) in enumerate(parts):
        a.add(s, name=f"{i:03d} {n}"[:60], color=cq.Color(*(c or (0.5, 0.5, 0.5))))
    a.export(f"/home/claude/final/lib/{k}_ajay.step")
    print(k, len(parts), "parts", [ (n, c) for n, s, c in parts][:4], flush=True)
