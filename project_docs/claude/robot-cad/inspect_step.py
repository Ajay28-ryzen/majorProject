"""Walk the STEP assembly and dump every leaf part: name, bbox, volume. Output: parts.csv"""
import sys, csv, time
sys.path.insert(0, "/home/claude/Door-To-Door-Patient-Monitoring-System/claude/robot-cad")
from load_xcaf import load
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.TopLoc import TopLoc_Location
from OCP.BRepGProp import BRepGProp

PATH = sys.argv[1]
t = time.time()
doc = load(PATH)
print("read %.1fs" % (time.time() - t), flush=True)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

def name_of(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else ""

rows = []

def walk(lab, path, loc):
    ref = TDF_Label()
    real = lab
    if st.IsReference_s(lab):
        st.GetReferredShape_s(lab, ref)
        real = ref
        loc = loc.Multiplied(st.GetLocation_s(lab))
    nm = name_of(lab) or name_of(real)
    p = path + "/" + nm
    if st.IsAssembly_s(real):
        comps = TDF_LabelSequence()
        st.GetComponents_s(real, comps)
        for i in range(1, comps.Length() + 1):
            walk(comps.Value(i), p, loc)
    else:
        shp = st.GetShape_s(real).Moved(loc)
        box = Bnd_Box(); BRepBndLib.AddOptimal_s(shp, box, False, False)
        x0, y0, z0, x1, y1, z1 = box.Get()
        pr = GProp_GProps(); BRepGProp.VolumeProperties_s(shp, pr)
        rows.append([p, round(x0, 2), round(x1, 2), round(y0, 2), round(y1, 2), round(z0, 2), round(z1, 2), round(pr.Mass(), 1)])

free = TDF_LabelSequence(); st.GetFreeShapes(free)
for i in range(1, free.Length() + 1):
    walk(free.Value(i), "", TopLoc_Location())
print("leaf parts:", len(rows), "in %.1fs" % (time.time() - t))
with open("/home/claude/calc/parts.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["path", "x0", "x1", "y0", "y1", "z0", "z1", "volume_mm3"])
    w.writerows(rows)
