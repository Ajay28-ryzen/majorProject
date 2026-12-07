"""Placement of the detailed modules in the EXPORTED-STEP frame of Bot_Assembly
(Y vertical, underside of the bottom plate y=0, floor y=-10.2, front +Z, mast at rear -Z)."""
import cadquery as cq
from cadquery import Vector as V
import modules as M

PLATE1_TOP, MID_TOP, TOP_TOP, MAST_TOP = 3.0, 44.0, 85.0, 940.0
STANDOFF = 3.0
HL = 3.0                            # head lifted by the printed servo cradle
AXIS_Y = MAST_TOP + HL + 57.0       # camera tilt axis height
PAN = (-10.0, -60.0)                # pan axis (x, z) = centre of the mast plate


def place(parts, dx=0.0, dy=0.0, dz=0.0, rot=None):
    out = []
    for nm, s, col in parts:
        if rot:
            s = s.rotate(V(0, 0, 0), V(rot[0], rot[1], rot[2]), rot[3])
        out.append((nm, s.translate(V(dx, dy, dz)), col))
    return out


def build_modules():
    mods = []          # dicts: name, group, parts, through_panel(bool), moving('tilt'|'pan'|None)

    def add(name, group, parts, through=False, moving=None):
        mods.append(dict(name=name, group=group, parts=parts, through=through, moving=moving))

    # ---- bottom deck pocket
    add("Battery pack 3S 18650 (holder + 3 cells)", "power", place(M.holder3(), 0, PLATE1_TOP, 0))
    add("BMS 3S 20A", "power", place(M.bms3s(), 0, PLATE1_TOP + 21.0, 0))
    # ---- middle deck, rear half
    y = MID_TOP + STANDOFF
    add("Motor driver TB6612FNG #1 (left side)", "control", place(M.tb6612(), -60, y, -62))
    add("Motor driver TB6612FNG #2 (right side)", "control", place(M.tb6612(), -32, y, -62))
    add("Buck converter XL4015 5V (Pi, lidar, servos)", "power", place(M.xl4015(), -50, y, -34))
    add("Buck converter XL4015 6V (drive motors)", "power", place(M.xl4015(), 10, y, -34))
    add("Arduino Nano (motor + sensor controller)", "control", place(M.nano(), -50, y, -9))
    add("IMU MPU6050 (GY-521)", "sensor", place(M.mpu6050(), -12, y, -9))
    # ---- middle deck front edge: ultrasonics, front face at z = 97
    for nm, x in (("left", -42.0), ("right", 22.0)):
        add(f"Ultrasonic HC-SR04 {nm}", "sensor", place(M.hcsr04(), x, MID_TOP + 2.0, 83.4))
    # ---- upper deck (top face y = 85)
    add("Master power switch (KCD1 rocker)", "safety", place(M.rocker(), 50, TOP_TOP, 40), through=True)
    add("Buzzer (active, 12 mm)", "safety", place(M.buzzer(), -57, TOP_TOP, 85))
    for i, (z, col) in enumerate(((62, M.C["red"]), (48, M.C["yellow"]), (34, M.C["green"])), start=1):
        add(f"Status LED {i} (5 mm, chrome bezel)", "safety", place(M.led_bezel(col), -70, TOP_TOP, z), through=True)
    # ---- mast top
    add("Pan servo MG90S", "camera", place([p for p in M.mg90s() if p[0] != "horn screw"], PAN[0] + 5.8, MAST_TOP + HL, PAN[1]))
    # pan-tilt bracket (3D-printed / sheet), x -36.5..16.5, camera axis at AXIS_Y, z centre -60
    zc = PAN[1]
    base_y = MAST_TOP + HL + 28.8
    hole = M.Cx(-40, AXIS_Y, zc, 12.3, 10).fuse(M.Cx(-40, AXIS_Y - 6.8, zc, 6.4, 10))
    base = M.bracket_plate(-36.5, base_y, zc - 13, 53.0, 2.5, 26.0)
    arm_l = M.bracket_plate(-36.5, base_y + 2.5, zc - 13, 2.5, 43.0, 26.0, holes=[hole])
    arm_r = M.bracket_plate(14.0, base_y + 2.5, zc - 13, 2.5, 43.0, 26.0)
    add("Pan-tilt bracket (base + 2 arms)", "camera",
        [("base plate", base, M.C["dark"]), ("left arm", arm_l, M.C["dark"]), ("right arm", arm_r, M.C["dark"])], moving="pan")
    add("Pivot screw (right arm)", "camera",
        [("screw head", M.Cx(16.5, AXIS_Y, zc, 6.0, 2.0), M.C["silver"]),
         ("screw shank", M.Cx(11.5, AXIS_Y, zc, 3.0, 2.5), M.C["silver"])], moving="pan")
    servo = place([p for p in M.mg90s() if p[0] != "horn screw"], -59.0, AXIS_Y - 5.8, zc, rot=(0, 0, 1, -90))
    horn = [p for p in servo if p[0].startswith("horn")]
    rest = [p for p in servo if not p[0].startswith("horn")]
    add("Tilt servo MG90S (left arm)", "camera", rest, moving="pan")
    add("Tilt servo horn", "camera", horn, moving="tilt")
    cam = [(n, s, c) for n, s, c in M.usb_camera() if n != "USB cable"]
    add("USB camera board 1080p", "camera", place(cam, -10.0, AXIS_Y, zc - 5.8), moving="tilt")
    add("Emergency stop (mini, 30 mm head)", "safety", place(M.estop(), 49.0, MAST_TOP, zc))
    import mounts
    mounts.add_mounts(mods)
    mounts.add_head_mounts(mods, AXIS_Y)
    return mods


if __name__ == "__main__":
    mods = build_modules()
    n = 0
    for m in mods:
        bad = [nm for nm, s, c in m["parts"] if not s.isValid()]
        nsol = sum(len(s.Solids()) for nm, s, c in m["parts"])
        n += nsol
        bb = cq.Compound.makeCompound([s for nm, s, c in m["parts"]]).BoundingBox()
        print(f"{m['name']:48s} solids {nsol:3d}  x {bb.xmin:7.1f}..{bb.xmax:7.1f}  y {bb.ymin:7.1f}..{bb.ymax:7.1f}  z {bb.zmin:7.1f}..{bb.zmax:7.1f}  {'INVALID:'+str(bad) if bad else ''}")
    print("total new solids:", n)
