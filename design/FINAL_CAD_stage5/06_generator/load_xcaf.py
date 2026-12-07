import time
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFApp import XCAFApp_Application
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.IFSelect import IFSelect_RetDone

def load(path):
    app = XCAFApp_Application.GetApplication_s()
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    app.NewDocument(TCollection_ExtendedString("MDTV-XCAF"), doc)
    r = STEPCAFControl_Reader(); r.SetColorMode(True); r.SetNameMode(True); r.SetLayerMode(True); r.SetPropsMode(True)
    st = r.ReadFile(path); assert st == IFSelect_RetDone, st
    assert r.Transfer(doc)
    return doc

def label_name(l):
    n = TDataStd_Name()
    return n.Get_s if False else (lambda: (lambda a: a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), a) else "")(TDataStd_Name()))()

if __name__ == "__main__":
    t = time.time()
    doc = load("/mnt/user-data/uploads/f74b012a-Bot_Assembly.step")
    print("read %.1fs" % (time.time() - t))
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    free = TDF_LabelSequence(); st.GetFreeShapes(free)
    print("free shapes:", free.Length())
    for i in range(1, free.Length() + 1):
        lab = free.Value(i)
        shp = st.GetShape_s(lab)
        box = Bnd_Box(); BRepBndLib.AddOptimal_s(shp, box, False, False)
        x0,y0,z0,x1,y1,z1 = box.Get()
        ex = TopExp_Explorer(shp, TopAbs_SOLID); n = 0
        while ex.More(): n += 1; ex.Next()
        a = TDataStd_Name(); nm = a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else "?"
        print(i, nm, "solids", n, "bbox x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (x0,x1,y0,y1,z0,z1))
