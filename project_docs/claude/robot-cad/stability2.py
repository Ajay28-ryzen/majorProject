"""Stability estimate v2: geometry and VOLUMES taken from Bot_Assembly_Full_Mounted.step (inspect_step.py -> parts.csv).
Material of plates, clamps, mast and mounts is NOT in the STEP, so two bounding scenarios are run:
  HEAVY = all aluminium (2.7 g/cm3); LIGHT = acrylic plates, 50% infill PETG printed clamps/mounts, PVC tube.
Electronics masses are still typical datasheet values [DATASHEET/ASSUMED]. Heights above floor in mm, z front +."""
import math
G = 9.81
V = dict(plate=(82442.4 + 85582.4 + 84547.1) / 1000, clamps=(78582.3 + 77461.1) / 1000, mount=25561.5 / 1000)  # cm3
TUBE_CM3_PER_MM = math.pi * (15**2 - 10**2) / 1000.0          # 30 OD x 20 ID tube, cm3 per mm of length

MAT = {
    "HEAVY (all aluminium)": dict(plate=2.70, clamp=2.70, mount=2.70, tube=2.70),
    "LIGHT (acrylic / printed / PVC)": dict(plate=1.18, clamp=1.27 * 0.5, mount=1.27 * 0.5, tube=1.40),
}

def parts(mat, mast_len, lift, shell_on, ballast=0.0, ballast_z=55.0):
    d = MAT[mat]; L = lift
    pm = V["plate"] * d["plate"]                       # all three plates, g
    P = []
    P += [("3 plates", pm, -7, 0, (11.7 + 52.7 + 93.7) / 3 + L)]
    P += [("4 TT motors", 4 * 30, 0, 0, 34)]
    P += [("4 wheels (rubber+rim)", 4 * 45, 0, 0, 34)]          # rubber 21.8 cm3 + rim 11.6 cm3 -> plastic/rubber about 45 g each [ASSUMED]
    P += [("4 motor mounts", 4 * V["mount"] * d["mount"], 0, 0, 32.2 + L)]
    P += [("6 hex spacers", 36, -10, 0, 74 + L)]
    P += [("battery + holder + BMS", 186, -11, 0, 26 + L)]
    P += [("Pi 4 + fan", 61, -12, 40, 66 + L)]
    P += [("YDLIDAR X4", 189, -9, 52, 124.5 + L)]
    P += [("control boards", 55, -35, -45, 62 + L)]
    P += [("printed trays", 48, -35, -45, 55 + L)]
    P += [("2 HC-SR04", 30, -10, 92, 66 + L)]
    P += [("switch/buzzer/LEDs", 16, 0, 40, 100 + L)]
    base_clamp = V["clamps"] / 2 * d["clamp"]
    P += [("mast base clamp", base_clamp, -10, -60, 112.7 + L)]
    P += [("mast tube", mast_len * TUBE_CM3_PER_MM * d["tube"], -10, -60, 10.2 + 120 + mast_len / 2 + L)]
    top_c = 10.2 + 120 + mast_len - 15 + 17.5 + L
    P += [("mast top clamp", V["clamps"] / 2 * d["clamp"], -10, -60, top_c)]
    P += [("head (servos, camera, e-stop)", 110, -10, -60, top_c + 50)]
    P += [("wiring, fasteners", 180, -10, -20, 70 + L)]
    if shell_on:
        P += [("shell skirt", 640, -10, 0, 60 + L), ("shell tower+pod", 640, -10, -55, 10.2 + 120 + mast_len * 0.55 + L)]
    if ballast:
        P += [("ballast", ballast, 0, ballast_z, 35)]
    return P

def run(P, half_wb, half_track):
    m = sum(p[1] for p in P)
    x = sum(p[1] * p[2] for p in P) / m
    z = sum(p[1] * p[3] for p in P) / m
    h = sum(p[1] * p[4] for p in P) / m
    return dict(kg=round(m / 1000, 2), cg_z=round(z, 1), cg_h=round(h),
                tip_long=round(math.degrees(math.atan2(half_wb - abs(z), h)), 1),
                tip_lat=round(math.degrees(math.atan2(half_track - abs(x), h)), 1),
                a_long=round(G * (half_wb - abs(z)) / h, 2), a_lat=round(G * (half_track - abs(x)) / h, 2))

HW, HT = 59.15, 109.22        # MEASURED on the STEP: wheel-rubber centre z = +-59.15, outer tyre edge |x| = 109.22
cases = [
    ("S0 current: 800 mast, no shell, as modelled", 800, 0.0, False, 0, HW, HT),
    ("S1 Relay plan: 650 mast + shell", 650, 0.0, True, 0, HW, HT),
    ("A  S1 + clearance 25 mm", 650, 14.8, True, 0, HW, HT),
    ("D  A + axles +-75, track +10, 1 kg forward ballast", 650, 14.8, True, 1000, 75.0, HT + 10),
    ("D2 D with 1.5 kg ballast", 650, 14.8, True, 1500, 75.0, HT + 10),
    ("F  A + axles +-75, track +10, NO ballast, mast 550", 550, 14.8, True, 0, 75.0, HT + 10),
]
for mat in MAT:
    print("\n==", mat)
    for name, mast, lift, shell, ball, hw, ht in cases:
        r = run(parts(mat, mast, lift, shell, ball), hw, ht)
        print("%-55s %s" % (name, r))
