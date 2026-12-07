import cadquery as cq
from load_xcaf import *
from OCP.TDF import TDF_LabelSequence
from OCP.XCAFDoc import XCAFDoc_ColorTool, XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.TopLoc import TopLoc_Location
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TDataStd import TDataStd_Name
from layout import build_modules

SRC = "/mnt/user-data/uploads/f74b012a-Bot_Assembly.step"
OUT = "/home/claude/robot/Bot_Assembly_Full.step"
def name(l, s): TDataStd_Name.Set_s(l, TCollection_ExtendedString(s))

doc = load(SRC)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
free = TDF_LabelSequence(); st.GetFreeShapes(free); assert free.Length() == 1
orig_root = free.Value(1)
top = st.NewShape(); name(top, "Bot_Assembly_Full")
st.AddComponent(top, orig_root, TopLoc_Location())

n = 0
for m in build_modules():
    mod = st.NewShape(); name(mod, "NEW - " + m["name"])
    for sub, shp, (r, g, b) in m["parts"]:
        lab = st.AddShape(shp.wrapped, False); name(lab, sub)
        ct.SetColor(lab, Quantity_Color(r, g, b, Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
        st.AddComponent(mod, lab, TopLoc_Location()); n += len(shp.Solids())
    st.AddComponent(top, mod, TopLoc_Location())
st.UpdateAssemblies()
w = STEPCAFControl_Writer(); w.SetColorMode(True); w.SetNameMode(True); w.SetLayerMode(True)
assert w.Transfer(doc, STEPControl_AsIs); w.Write(OUT)
print("written", OUT, "new solids", n)
