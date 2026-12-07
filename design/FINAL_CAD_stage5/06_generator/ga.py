"""General-arrangement drawing (A3) from exact-scale orthographic renders + dimensions in mm."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import params as p
import render as R
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image

OUT, PKG = R.OUT, "/home/claude/final/package"
AN = json.load(open(f"{OUT}/analysis.json"))
P = p.P
H_IMG = 2000
S = 470.0                      # parallel scale (half height in mm)

def view(name, eye, focus, up, W):
    fn = f"{OUT}/ga_{name}.png"
    R.render(fn, eye, ortho=True, size=(W, H_IMG), cam_focus=focus, cam_scale=S, viewup=up, flat_bg=True, edges=True)
    return np.asarray(Image.open(fn))

def dim(ax, a, b, off, txt, vertical=False, fs=7):
    if vertical:
        x = off
        ax.annotate("", xy=(x, a), xytext=(x, b), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.plot([x - 3, x + 3], [a, a], "k-", lw=0.3); ax.plot([x - 3, x + 3], [b, b], "k-", lw=0.3)
        ax.text(x + 4, (a + b) / 2, txt, rotation=90, va="center", fontsize=fs)
    else:
        y = off
        ax.annotate("", xy=(a, y), xytext=(b, y), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text((a + b) / 2, y + 6, txt, ha="center", fontsize=fs)

if __name__ == "__main__":
    yc = 420.0 - P                       # focus height (CAD y)
    Wf = 1000
    front = view("front", (0, 0, 1), (0, yc, 0), (0, 1, 0), Wf)
    side = view("side", (-1, 0, 0), (0, yc, 0), (0, 1, 0), Wf)
    top = view("top", (0, 1, 0), (0, 300, 0), (0, 0, 1), Wf)
    half_w = S * Wf / H_IMG
    fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4))
    # front view: horizontal = x (viewer's right = robot LEFT), vertical = height above floor
    ax1 = fig.add_axes([0.02, 0.10, 0.30, 0.84])
    ax1.imshow(front, extent=[-half_w, half_w, yc - S + P, yc + S + P])
    ax1.set_xlim(-200, 220); ax1.set_ylim(-40, 900); ax1.set_aspect("equal"); ax1.axis("off")
    ax1.axhline(0, color="k", lw=1.0)
    hf = AN["heights_above_floor_mm"]
    dim(ax1, 0, hf["overall"], 170, f"overall {hf['overall']:.0f}", vertical=True)
    dim(ax1, 0, hf["camera_axis"], 145, f"camera axis {hf['camera_axis']:.0f}", vertical=True)
    dim(ax1, 0, hf["tower_top"], 120, f"tower top {hf['tower_top']:.0f}", vertical=True, fs=6)
    dim(ax1, 0, hf["lid_top"], -175, f"lid {hf['lid_top']:.0f}", vertical=True, fs=6)
    dim(ax1, 0, P, -150, f"{P:.1f} clearance", vertical=True, fs=6)
    dim(ax1, -p.WHEEL_X1, p.WHEEL_X1, -25, f"wheel track outer {2 * p.WHEEL_X1:.0f}")
    dim(ax1, -p.SKIRT_HX - 2, p.SKIRT_HX + 2, 905 - 40, f"overall width {AN['footprint_mm']['width_x']:.0f}")
    ax1.set_title("FRONT VIEW (robot LEFT on your right)", fontsize=9)
    # side view (from the robot's right side): horizontal = z (front to the right)
    ax2 = fig.add_axes([0.33, 0.10, 0.30, 0.84])
    ax2.imshow(side, extent=[-half_w, half_w, yc - S + P, yc + S + P])
    ax2.set_xlim(-210, 210); ax2.set_ylim(-40, 900); ax2.set_aspect("equal"); ax2.axis("off")
    ax2.axhline(0, color="k", lw=1.0)
    dim(ax2, -p.AXLE_Z, p.AXLE_Z, -25, f"wheelbase {2 * p.AXLE_Z:.0f}")
    dim(ax2, -p.SKIRT_HZ - 2, p.SKIRT_HZ + 2, 865, f"overall length {AN['footprint_mm']['length_z']:.0f}")
    ax2.plot([p.MAST_Z, p.MAST_Z], [hf["upper_plate_top"], hf["tower_top"]], "b-.", lw=0.5)
    dim(ax2, p.MAST_Z, 0, 300, "mast axis 60 behind centre", fs=6)
    ax2.plot([0, 0], [-10, 880], "k:", lw=0.4)
    ax2.text(150, -35, "FRONT  >", fontsize=7)
    ax2.set_title("SIDE VIEW (from the robot's right)", fontsize=9)
    # top view: horizontal = -x (robot left on the left), vertical = z (front up)
    ax3 = fig.add_axes([0.64, 0.42, 0.34, 0.52])
    ax3.imshow(top, extent=[-half_w, half_w, -S, S])
    ax3.set_xlim(-175, 175); ax3.set_ylim(-170, 170); ax3.set_aspect("equal"); ax3.axis("off")
    dim(ax3, -p.PLATE_X / 2, p.PLATE_X / 2, -158, f"plates {p.PLATE_X:.0f} x {p.PLATE_Z:.0f}")
    dim(ax3, -p.PLATE_Z / 2, p.PLATE_Z / 2, 160, "", vertical=True)
    ax3.text(0, 150, "FRONT", ha="center", fontsize=7)
    ax3.set_title("TOP VIEW (front up)", fontsize=9)
    # info block
    wd, wo = AN["without_display"], AN["with_display"]
    info = (f"FINAL DESIGN - config D (Stage 5, 3 Dec 2026)\n"
            f"Mass {wd['mass_kg']} kg (+0.28 kg with the optional 7 in display)\n"
            f"CG {wd['cg_h']} mm above floor, {wd['cg_z']} mm from centre (front +)\n"
            f"Static tip: fwd {wd['tip_deg']['forward']}, rear {wd['tip_deg']['rearward']}, side {wd['tip_deg']['lateral']} deg\n"
            f"Tip acceleration (worst) {wd['worst_acc']} m/s2 | with display {wo['worst_deg']} deg / {wo['worst_acc']} m/s2\n"
            f"Ground clearance {AN['ground_clearance_mm']['value']} mm | wheels 70 x 40 | wheelbase 150\n"
            f"Motors 4 x JGB37-520 12 V 110 rpm, Hall encoder, offset shaft UP-mounted\n"
            f"Plates: Al 5052 3 mm (bottom), cast acrylic 3 mm (middle, upper)\n"
            f"Mast: Al 6063 tube 30 x 2 x 650 | shell PETG (tower 2.0, skirt 2.5 mm)\n"
            f"LiDAR scan plane {AN['lidar']['height_above_floor']} mm; tower blocks {AN['lidar']['tower_blocked_deg']} deg at the rear\n"
            f"All dimensions mm. Views are exact-scale renders of the final CAD.")
    fig.text(0.645, 0.10, info, fontsize=7.5, family="monospace", va="bottom")
    fig.text(0.02, 0.97, "Door-to-Door Patient Monitoring Robot - General arrangement", fontsize=13, weight="bold")
    os.makedirs(f"{PKG}/03_drawings", exist_ok=True)
    with PdfPages(f"{PKG}/03_drawings/General_arrangement_A3.pdf") as pdf:
        pdf.savefig(fig)
    fig.savefig(f"{OUT}/ga_sheet.png", dpi=110)
    print("ok")
