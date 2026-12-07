"""Exports: assembly STEP, per-part STEP/STL, plate DXF, hole table, BOM CSV, drawings PDF."""
import sys, os, json, math, csv, re, shutil
from collections import defaultdict, OrderedDict
import numpy as np
import cadquery as cq
from cadquery import Vector as V
sys.path.insert(0, os.path.dirname(__file__))
import params as p

OUT = "/home/claude/final/out"
PKG = "/home/claude/final/package"
META = json.load(open(f"{OUT}/parts_meta.json"))
HOLES = json.load(open(f"{OUT}/holes.json"))
AN = json.load(open(f"{OUT}/analysis.json"))
SH = {}
def shape(i):
    if i not in SH:
        SH[i] = cq.Shape.importBrep(f"{OUT}/brep/{i:04d}.brep")
    return SH[i]
def safe(n):
    return re.sub(r"[^A-Za-z0-9._+-]+", "_", n).strip("_")

def step_assembly():
    root = cq.Assembly(name="Patient_Robot_FINAL_configD")
    tree = OrderedDict()
    for m in META:
        tree.setdefault(m["group"], []).append(m)
    subs = {}
    used = set()
    def uniq(n):
        n0, k = n, 2
        while n in used:
            n = f"{n0}_{k}"; k += 1
        used.add(n)
        return n
    def node(path):
        if path in subs:
            return subs[path]
        a = cq.Assembly(name=uniq("grp_" + safe(path.split("/")[-1])))
        subs[path] = a
        return a
    for g, ms in tree.items():
        a = node(g)
        for m in ms:
            a.add(shape(m["i"]), name=uniq(safe(m["name"])[:80]), color=cq.Color(*m["colour"]))
    # attach bottom-up
    paths = sorted(subs.keys(), key=lambda s: -s.count("/"))
    for pth in paths:
        parent = "/".join(pth.split("/")[:-1])
        if parent:
            node(parent)
    for pth in sorted(subs.keys(), key=lambda s: -s.count("/")):
        parent = "/".join(pth.split("/")[:-1])
        (subs[parent] if parent else root).add(subs[pth])
    fn = f"{PKG}/01_CAD/Patient_Robot_FINAL_assembly.step"
    root.export(fn)
    return fn

FOLDER = {"laser-cut": "02_manufacturing/A_laser_cut_plates", "printed": "02_manufacturing/B_3D_print_brackets_and_mounts",
          "shell": "02_manufacturing/C_3D_print_shell", "workshop": "02_manufacturing/D_workshop_steel_ballast", "tube": "02_manufacturing/E_mast_tube"}

def part_files():
    rows = []
    for m in META:
        f = FOLDER.get(m["kind"])
        if not f:
            continue
        d = f"{PKG}/{f}"
        os.makedirs(d, exist_ok=True)
        s = shape(m["i"])
        base = safe(m["name"])
        cq.exporters.export(s, f"{d}/{base}.step")
        if m["kind"] in ("printed", "shell", "workshop", "tube"):
            cq.exporters.export(s, f"{d}/{base}.stl", tolerance=0.05, angularTolerance=0.15)
        bb = s.BoundingBox()
        rows.append((m["name"], m["kind"], m["material"], round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1), round(s.Volume() / 1000, 1), round(m["mass"], 1)))
    return rows

# ------------------------------------------------------------------ plate sections -> DXF + 1:1 template
def plate_edges(name, y):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
    from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
    m = [q for q in META if q["name"] == name][0]
    sec = BRepAlgoAPI_Section(shape(m["i"]).wrapped, gp_Pln(gp_Pnt(0, y, 0), gp_Dir(0, 1, 0)))
    sec.Build()
    return cq.Shape.cast(sec.Shape()).Edges()

def to2d(v):
    return (-v.x, v.z)          # view from ABOVE, robot front at the top of the sheet, robot left on the left

def write_dxf(name, y, fn):
    import ezdxf
    doc = ezdxf.new("R2010"); doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    doc.layers.add("CUT", color=7)
    for e in plate_edges(name, y):
        t = e.geomType()
        if t == "LINE":
            a, b = to2d(e.startPoint()), to2d(e.endPoint())
            msp.add_line(a, b, dxfattribs={"layer": "CUT"})
        elif t == "CIRCLE" and (e.startPoint() - e.endPoint()).Length < 1e-6:
            c = to2d(e.arcCenter()); msp.add_circle(c, e.radius(), dxfattribs={"layer": "CUT"})
        else:
            pts = [to2d(e.positionAt(k / 24)) for k in range(25)]
            msp.add_lwpolyline(pts, dxfattribs={"layer": "CUT"})
    doc.saveas(fn)

def template_pdf(fn):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    plates = [("Bottom plate", 1.5, "bottom", "BOTTOM PLATE  -  aluminium 5052-H32, 3 mm  -  countersinks on the UNDERSIDE"),
              ("Middle plate", p.MID_Y0 + 1.5, "mid", "MIDDLE PLATE  -  cast acrylic 3 mm"),
              ("Upper plate", p.TOP_Y0 + 1.5, "upper", "UPPER PLATE  -  cast acrylic 3 mm")]
    with PdfPages(fn) as pdf:
        for name, y, key, title in plates:
            fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4))
            W, H = p.PLATE_X + 24, p.PLATE_Z + 24
            ax = fig.add_axes([(210 - W) / 2 / 210, 40 / 297, W / 210, H / 297])
            for e in plate_edges(name, y):
                pts = np.array([to2d(e.positionAt(k / 48)) for k in range(49)])
                ax.plot(pts[:, 0], pts[:, 1], "k-", lw=0.6)
            for h in HOLES[key]:
                X, Y = -h["x"], h["z"]
                ax.plot([X - 1.5, X + 1.5], [Y, Y], "r-", lw=0.3); ax.plot([X, X], [Y - 1.5, Y + 1.5], "r-", lw=0.3)
                ax.text(X + 2.2, Y + 1.6, h["id"], fontsize=3.6, color="r")
            ax.plot([0, 0], [-p.PLATE_Z / 2 - 6, p.PLATE_Z / 2 + 6], "b-.", lw=0.3); ax.plot([-p.PLATE_X / 2 - 6, p.PLATE_X / 2 + 6], [0, 0], "b-.", lw=0.3)
            ax.annotate("", xy=(-p.PLATE_X / 2, -p.PLATE_Z / 2 - 7), xytext=(p.PLATE_X / 2, -p.PLATE_Z / 2 - 7), arrowprops=dict(arrowstyle="<->", lw=0.5))
            ax.text(0, -p.PLATE_Z / 2 - 10.5, f"{p.PLATE_X:.0f}", ha="center", fontsize=6)
            ax.annotate("", xy=(p.PLATE_X / 2 + 7, -p.PLATE_Z / 2), xytext=(p.PLATE_X / 2 + 7, p.PLATE_Z / 2), arrowprops=dict(arrowstyle="<->", lw=0.5))
            ax.text(p.PLATE_X / 2 + 8.5, 0, f"{p.PLATE_Z:.0f}", rotation=90, va="center", fontsize=6)
            ax.text(0, p.PLATE_Z / 2 + 4, "FRONT", ha="center", fontsize=6, color="b")
            ax.text(-p.PLATE_X / 2 + 2, p.PLATE_Z / 2 + 4, "robot LEFT", fontsize=5, color="b")
            ax.set_xlim(-W / 2, W / 2); ax.set_ylim(-H / 2, H / 2); ax.set_aspect("equal"); ax.axis("off")
            fig.text(0.5, 0.975, title, ha="center", fontsize=9, weight="bold")
            fig.text(0.5, 0.958, "1:1 template from the final CAD (section at mid-thickness, seen from ABOVE). Print at 100 %, check the 100 mm bar.", ha="center", fontsize=6.5)
            ax.plot([-50, 50], [-p.PLATE_Z / 2 - 3, -p.PLATE_Z / 2 - 3], "k-", lw=2); ax.text(0, -p.PLATE_Z / 2 - 1.5, "100 mm", ha="center", fontsize=5)
            # hole table (compact)
            rows = [f'{h["id"]:<13}{h["x"]:>8.2f}{h["z"]:>8.2f}  {str(h["dia"]):>5}  {h["fastener"][:46]}' for h in HOLES[key]]
            txt = "ID            x(CAD)  z(CAD)   dia  fastener\n" + "\n".join(rows)
            fig.text(0.035, 0.005, txt if len(rows) <= 26 else "\n".join(txt.split("\n")[:27]) + "\n... full table in hole_table.csv", fontsize=3.3, family="monospace", va="bottom")
            pdf.savefig(fig); plt.close(fig)

def hole_table(fn_csv, fn_md):
    with open(fn_csv, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["plate", "id", "x_cad", "z_cad", "x_drawing(top view)", "y_drawing", "dia_mm", "type", "fastener", "purpose", "note"])
        for k, hs in HOLES.items():
            for h in hs:
                w.writerow([k, h["id"], h["x"], h["z"], -h["x"], h["z"], h["dia"], h["kind"], h["fastener"], h["purpose"], h.get("note", "")])
    lines = []
    for k, hs in HOLES.items():
        if not hs:
            continue
        lines.append(f"\n### {k} ({len(hs)} features)\n\n| ID | x | z | dia | type | fastener | purpose |\n|---|---|---|---|---|---|---|")
        for h in hs:
            lines.append(f"| {h['id']} | {h['x']} | {h['z']} | {h['dia'] or '-'} | {h['kind']} | {h['fastener']} | {h['purpose']} |")
    open(fn_md, "w").write("\n".join(lines))

def bom_csv(fn):
    rows = defaultdict(lambda: dict(qty=0, kind="", material="", mass=0.0, names=[]))
    for m in META:
        key = m["bom"]
        if key.endswith("(detail)"):
            continue
        r = rows[key]; r["qty"] += 1; r["kind"] = m["kind"]; r["material"] = m["material"]; r["mass"] += m["mass"]; r["names"].append(m["name"])
    order = {"purchased": 0, "optional": 1, "laser-cut": 2, "workshop": 3, "tube": 4, "printed": 5, "shell": 6, "fastener": 7}
    with open(fn, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["item", "qty in CAD", "type", "material", "total mass g (CAD)"])
        for k, r in sorted(rows.items(), key=lambda kv: (order.get(kv[1]["kind"], 9), kv[0])):
            w.writerow([k, r["qty"], r["kind"], r["material"] if r["material"] != "module" else "-", round(r["mass"], 1)])
    return rows

if __name__ == "__main__":
    what = sys.argv[1:] or ["all"]
    for d in ("01_CAD", "02_manufacturing", "03_drawings", "04_renders", "05_reports"):
        os.makedirs(f"{PKG}/{d}", exist_ok=True)
    if "all" in what or "dxf" in what:
        for name, y in (("Bottom plate", 1.5), ("Middle plate", p.MID_Y0 + 1.5), ("Upper plate", p.TOP_Y0 + 1.5)):
            d = f"{PKG}/{FOLDER['laser-cut']}"; os.makedirs(d, exist_ok=True)
            write_dxf(name, y, f"{d}/{safe(name)}_cut.dxf")
        template_pdf(f"{PKG}/03_drawings/Plate_templates_1to1_A4.pdf")
        hole_table(f"{PKG}/03_drawings/hole_table.csv", f"{OUT}/hole_table.md")
        print("dxf + templates + hole table")
    if "all" in what or "bom" in what:
        rows = bom_csv(f"{PKG}/05_reports/BOM_from_CAD.csv")
        print("bom lines", len(rows))
    if "all" in what or "parts" in what:
        r = part_files()
        with open(f"{PKG}/02_manufacturing/manufactured_parts_list.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["part", "process", "material", "size x", "size y", "size z", "volume cm3", "mass g"]); w.writerows(r)
        print("part files", len(r))
    if "all" in what or "step" in what:
        print("assembly", step_assembly())
