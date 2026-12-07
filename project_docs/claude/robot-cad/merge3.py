import cadquery as cq
from load_xcaf import *
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.XCAFDoc import XCAFDoc_ColorTool, XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.TopLoc import TopLoc_Location
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TDataStd import TDataStd_Name
from layout2 import build_modules
import mounts

SRC = "/mnt/user-data/uploads/f74b012a-Bot_Assembly.step"
OUT = "/home/claude/robot/Bot_Assembly_Full_Mounted.step"
def name(l, s): TDataStd_Name.Set_s(l, TCollection_ExtendedString(s))
def get_name(l):
    a = TDataStd_Name(); return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), a) else "?"

mods = build_modules()                       # also fills mounts.PLATE_CUTS
doc = load(SRC)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
free = TDF_LabelSequence(); st.GetFreeShapes(free); assert free.Length() == 1
root = free.Value(1)
comps = TDF_LabelSequence(); st.GetComponents_s(root, comps, False)

PLATES = {"Plate_1:1": "bottom", "Plate_2:1": "mid", "Plate_2:2": "top", "Clamp:2": "mast"}
todo = []
for i in range(1, comps.Length() + 1):
    c = comps.Value(i); nm = get_name(c)
    if nm in PLATES:
        todo.append((c, nm, PLATES[nm]))
assert len(todo) == 4, [t[1] for t in todo]

new_defs = []
for c, nm, key in todo:
    loc = st.GetLocation_s(c)
    shp = cq.Shape.cast(st.GetShape_s(c))
    sol = shp.Solids(); assert len(sol) == 1, (nm, len(sol))
    s = sol[0]; v0 = s.Volume()
    for cutter in mounts.PLATE_CUTS[key]:
        s = s.cut(cutter)
    assert s.isValid()
    print("%-10s %-6s holes %2d  volume %.0f -> %.0f" % (nm, key, len(mounts.PLATE_CUTS[key]), v0, s.Volume()))
    # colour of the old plate
    col = Quantity_Color()
    ref = TDF_Label(); st.GetReferredShape_s(c, ref)
    got = ct.GetColor(st.GetShape_s(ref), XCAFDoc_ColorType.XCAFDoc_ColorSurf, col)
    print("   colour found:", got, (round(col.Red(), 3), round(col.Green(), 3), round(col.Blue(), 3)) if got else "-")
    local = s.wrapped.Moved(loc.Inverted())
    new_defs.append((c, ref, nm, loc, local, col if got else None))

# swap: remove old components, drop orphaned definitions, add drilled ones
for c, ref, nm, loc, local, col in new_defs:
    st.RemoveComponent(c)
done = set()
for c, ref, nm, loc, local, col in new_defs:
    key = ref.Tag()
    if key in done: continue
    done.add(key)
    st.RemoveShape(ref, True)
for c, ref, nm, loc, local, col in new_defs:
    lab = st.AddShape(local, False); name(lab, nm.split(":")[0] + " (drilled)")
    if col is not None:
        ct.SetColor(lab, col, XCAFDoc_ColorType.XCAFDoc_ColorSurf)
    comp = st.AddComponent(root, lab, loc); name(comp, nm + " (drilled)")

top = st.NewShape(); name(top, "Bot_Assembly_Full_Mounted")
st.AddComponent(top, root, TopLoc_Location())
n = 0
for m in mods:
    mod = st.NewShape(); name(mod, ("NEW - " if not m["name"].startswith("HW ") else "") + m["name"])
    for sub, shp, (r, g, b) in m["parts"]:
        lab = st.AddShape(shp.wrapped, False); name(lab, sub)
        ct.SetColor(lab, Quantity_Color(r, g, b, Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
        st.AddComponent(mod, lab, TopLoc_Location()); n += len(shp.Solids())
    st.AddComponent(top, mod, TopLoc_Location())
st.UpdateAssemblies()
f2 = TDF_LabelSequence(); st.GetFreeShapes(f2)
print("free shapes in doc:", f2.Length(), [get_name(f2.Value(i)) for i in range(1, f2.Length() + 1)])
w = STEPCAFControl_Writer(); w.SetColorMode(True); w.SetNameMode(True); w.SetLayerMode(True)
assert w.Transfer(doc, STEPControl_AsIs); w.Write(OUT)
print("written", OUT, "new solids", n)
