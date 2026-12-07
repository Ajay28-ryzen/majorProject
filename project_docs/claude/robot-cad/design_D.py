"""Config D (approved 3 Dec 2026): Stage 3 numbers, hole tables, drawings.
Frame: x lateral (robot centre-line = 0), z front +, y up, y=0 = UNDERSIDE of the bottom plate. Floor at y = -P.
Geometry basis: Bot_Assembly_Full_Mounted.step (measured), modified as approved. Masses = datasheet/assumed (see MASS table).
Run:  python3 design_D.py   ->  /home/claude/calc/stage3/*"""
import math, csv, json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon, Arc

OUT = "/home/claude/calc/stage3"
os.makedirs(OUT, exist_ok=True)
G = 9.81

# ----------------------------------------------------------------------------- parameters (all mm)
PAR = dict(
    plate_x=170.0, plate_z=230.0, corner_r=8.0,
    t_bottom=3.0, t_mid=3.0, t_top=3.0,
    wheel_d=68.0, wheel_w=27.0,
    axle_z=75.0,                       # wheelbase 150
    track_shift=10.0,                  # wheels 10 mm further out than the STEP
    motor_d=37.0, motor_len=62.0,      # JGB37-520 + encoder planning envelope [ASSUMED, verify with calipers]
    motor_inner_x=29.0,                # inner (encoder) end; gearbox face at x = 91.0
    motor_below_axle=10.34,            # axle height above plate underside (keeps plate 23.7 above floor)
    mid_y=(41.0, 44.0), top_y=(82.0, 85.0),
    mast_len=650.0, mast_od=30.0, mast_wall=2.0, mast_z=-60.0,
    ballast_t=34.0, ballast_x=42.0, ballast_z0=30.0, ballast_z1=113.0,
)
# derived
PAR["axle_y"] = PAR["motor_below_axle"]                   # axle height above plate underside
PAR["P"] = round(PAR["wheel_d"] / 2 - PAR["axle_y"], 2)  # plate underside above floor (motor underside flush)
PAR["wheel_centre_x"] = 95.72 + PAR["track_shift"]
PAR["wheel_outer_x"] = 109.22 + PAR["track_shift"]
PAR["wheel_inner_x"] = 82.22 + PAR["track_shift"]
PAR["slot_x0"] = PAR["motor_inner_x"] - 2.0          # allows motors up to 64 mm long (+2 mm margin each way)
PAR["slot_w"] = 33.5                                # chord of the 37 mm gearbox at the plate mid-plane is 32.5
PAR["ballast_kg"] = round(PAR["ballast_x"] * (PAR["ballast_z1"] - PAR["ballast_z0"]) * PAR["ballast_t"] * 7.85e-6, 3)   # steel 7.85 g/cm3
PAR["motor_bottom_above_floor"] = round(PAR["wheel_d"] / 2 - PAR["motor_d"] / 2, 2)
PAR["ballast_z_c"] = (PAR["ballast_z0"] + PAR["ballast_z1"]) / 2
PAR["ballast_top_y"] = 3.0 + PAR["ballast_t"]

# ----------------------------------------------------------------------------- holes (D frame)
holes = []   # id, plate, x, z, dia, kind, fastener, purpose, note
def H(i, plate, x, z, d, kind, fast, purpose, note=""):
    holes.append(dict(id=i, plate=plate, x=round(x, 2), z=round(z, 2), dia=d, kind=kind, fastener=fast, purpose=purpose, note=note))

# ---- bottom plate (aluminium 5052, 3 mm)
n = 1
for sx in (-1, 1):
    for sz in (-1, 1):
        H(f"B{n}", "bottom", sx * 35.65, sz * 20.0, 3.4, "countersunk through (head 6.5, 90 deg) from underside", "M3x25 CSK ISO 10642 + M3 nylock in holder post", "battery holder", "nut captured in printed post pocket"); n += 1
for sx in (-1, 1):
    for z in (45.0, 101.0):
        H(f"B{n}", "bottom", sx * 14.0, z, 4.5, "countersunk through (head 8.4, 90 deg) from underside", "M4x10 CSK ISO 10642 into tapped M4 steel ballast", "ballast block", "7 mm thread engagement"); n += 1
for sx in (-1, 1):
    for sz in (-1, 1):
        for x in (45.0, 75.0):
            for dz in (-24.75, 24.75):
                H(f"B{n}", "bottom", sx * x, sz * PAR["axle_z"] + dz, 3.4, "countersunk through (head 6.5, 90 deg) from underside", "M3x10 CSK into M3 heat-set insert in motor saddle", f"motor saddle {'front' if sz > 0 else 'rear'}-{'right' if sx > 0 else 'left'}", ""); n += 1
SLOTS = []
for sx in (-1, 1):
    for sz in (-1, 1):
        SLOTS.append(dict(id=f"S{len(SLOTS)+1}", x0=PAR["slot_x0"] * sx, x1=PAR["plate_x"] / 2 * sx, zc=sz * PAR["axle_z"], w=PAR["slot_w"]))

# ---- middle plate (cast acrylic 3 mm): old holes with x+10; HC-SR04 holes moved +15 in z
old_mid = [(-79.55, -66.0), (-79.55, -58.0), (-18.05, -66.0), (-18.05, -58.0), (-79.2, -42.0), (-79.2, -26.0),
           (-62.0, 4.25), (-38.0, 4.25), (-17.0, 3.2), (-7.0, 3.2)]
purp = ["TB6612 #1 tray", "TB6612 #1 tray", "TB6612 #2 tray", "TB6612 #2 tray", "XL4015 5V tray", "XL4015 5V tray",
        "Nano tray", "Nano tray", "IMU tray", "IMU tray"]
for k, (x, z) in enumerate(old_mid, 1):
    note = ""
    if 38.0 <= abs(x + 10) <= 82.0 and 46.0 <= abs(z) <= 104.0:
        note = "NUT POCKET needed in the motor cap below (3.2 mm deep)"
    H(f"M{k}", "middle", x + 10, z, 3.4, "through", "M3x9 pan head from top + M3 nut under plate", purp[k - 1], note)
for k, x in enumerate((-69.0 + 10, -15.0 + 10, -5.0 + 10, 49.0 + 10), 13):
    H(f"M{k}", "middle", x, 92.0 + 15.0, 3.4, "through", "M3x8 pan head from top + M3 nut under plate", "HC-SR04 bracket (z +15 vs old to stay at the front edge)", "")
for k, (x, z) in enumerate([(-39.0, 41 - 24.5), (-39.0, 41 + 24.5), (19.0, 41 - 24.5), (19.0, 41 + 24.5)], 17):
    H(f"M{k}", "middle", x, z, 2.7, "through", "M2.5x6 hex standoff, screwed from underside with M2.5x6 pan head", "Raspberry Pi 4 (58 x 49 pattern, board centred x 0, z 41)", "Pi pattern from the Raspberry Pi mechanical drawing: verify with the real board")
for k, (x, z) in enumerate([(sx * xx, sz * 80.0) for xx in (-65.0, 0.0, 65.0) for sx in (1,) for sz in (-1, 1)], 21):
    note = "head pocket in the motor cap below" if abs(x) >= 38.0 else ("under it the ballast top is 4 mm below the plate: use a 3 mm low-head screw (DIN 7984), about 1 mm spare" if z > 0 and abs(x) < 21 else "")
    H(f"M{k}", "middle", x, z, 5.5, "through", "M5x10 low-head screw from underside into hex standoff", "hex standoff 10 AF x 38 (to upper plate)", note)

# ---- upper plate (cast acrylic 3 mm)
for k, (x, z) in enumerate([(xx, sz * 80.0) for xx in (-65.0, 0.0, 65.0) for sz in (-1, 1)], 1):
    H(f"U{k}", "upper", x, z, 5.5, "through", "M5x10 screw from top into hex standoff", "hex standoff top", "")
H("U7", "upper", 60.0, 40.0, 0, "cutout 21 x 15", "KCD1 rocker snap-in", "master switch", "rectangular cutout, 0.5 mm corner radius")
for k, z in enumerate((62.0, 48.0, 34.0), 8):
    H(f"U{k}", "upper", -60.0, z, 8.2, "through", "5 mm LED chrome barrel + lock nut", "status LED", "")
for k, x in enumerate((-47.0 - 3.8, -47.0 + 3.8), 11):
    H(f"U{k}", "upper", x, 85.0, 1.4, "through", "buzzer pins + hot-glue ring", "buzzer", "")
for k, (x, z) in enumerate([(sx * 55.0, sz) for sx in (-1, 1) for sz in (-90.0, -30.0)], 13):
    H(f"U{k}", "upper", x, z, 4.5, "through", "M4x12 pan head from underside into heat-set insert in mast base clamp", "mast base clamp (bending moment)", "")
H("U17", "upper", 0.0, PAR["mast_z"], 20.0, "through", "cable grommet", "wiring up the hollow mast", "matching bore in clamp")

# ---- mast top clamp (printed PETG) - reference only
H("T1", "mast-top", 59.0, PAR["mast_z"], 16.4, "through", "e-stop threaded stem + ring nut", "emergency stop", "as modelled (+10 in x)")
H("T2", "mast-top", -21.5, PAR["mast_z"], 3.0, "tapped M3 (3.0 core)", "M3x7.5 CSK into cradle", "pan-servo cradle", "as modelled (+10 in x)")
H("T3", "mast-top", 21.5, PAR["mast_z"], 3.0, "tapped M3 (3.0 core)", "M3x7.5 CSK into cradle", "pan-servo cradle", "as modelled (+10 in x)")

with open(f"{OUT}/hole_table.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(holes[0].keys())); w.writeheader(); w.writerows(holes)

# ----------------------------------------------------------------------------- mass / CG / tipping (heights above FLOOR)
P = PAR["P"]
def h(y):  # y measured from bottom-plate underside -> above floor
    return y + P

plate_bottom_area = PAR["plate_x"] * PAR["plate_z"] - sum(s["w"] * abs(s["x1"] - s["x0"]) for s in SLOTS)
m_bottom = plate_bottom_area * PAR["t_bottom"] / 1000.0 * 2.68          # Al 5052
m_mid = PAR["plate_x"] * PAR["plate_z"] * PAR["t_mid"] / 1000.0 * 1.18   # cast acrylic
m_top = PAR["plate_x"] * PAR["plate_z"] * PAR["t_top"] / 1000.0 * 1.18
mast_gpm = math.pi / 4 * (PAR["mast_od"] ** 2 - (PAR["mast_od"] - 2 * PAR["mast_wall"]) ** 2) * 2.70 / 1000.0   # g per mm (Al)
mast_g = mast_gpm * PAR["mast_len"]
top_clamp_y = 120 + PAR["mast_len"] - 15 + 17.5
head_y = top_clamp_y + 50
MASS = [  # name, g, x, z, y_above_plate_underside, basis
    ("bottom plate Al5052 3 mm, slotted", m_bottom, 0, 0, 1.5, "STEP area x density"),
    ("middle plate acrylic 3 mm", m_mid, 0, 0, 42.5, "area x density"),
    ("upper plate acrylic 3 mm", m_top, 0, 0, 83.5, "area x density"),
    ("4 JGB37-520 motors with encoder", 4 * 158, 0, 0, PAR["axle_y"], "158 g each [SUPPLIER TABLE, 144-170 g]"),
    ("4 wheels + 6 mm hub couplers", 4 * 57, 0, 0, PAR["axle_y"], "45 g wheel + 12 g coupler [ASSUMED]"),
    ("4 motor saddles+caps (PETG)", 4 * 36.0, 0, 0, 22, "[ASSUMED 36 g each]"),
    ("6 hex standoffs", 36, 0, 0, 63, "[ASSUMED]"),
    ("battery + holder + BMS", 186, 0, 0, 13, "[DATASHEET 47 g/cell]"),
    ("Raspberry Pi 4 + fan", 61, 0, 41, 52, "[DATASHEET]"),
    ("YDLIDAR X4", 189, 1, 52, 114.3, "[DATASHEET, verify]"),
    ("Nano, 2 TB6612, 1 XL4015 (5 V), IMU", 40, 0, -45, 52, "[DATASHEET] 6 V buck removed"),
    ("printed trays", 42, 0, -45, 46, "[ASSUMED]"),
    ("2 HC-SR04 + brackets", 30, 0, 98, 56, "[DATASHEET]"),
    ("switch, buzzer, LEDs", 16, 0, 40, 90, "[ASSUMED]"),
    ("mast base clamp (PETG ~40% effective)", 78.58 * 1.27 * 0.40, 0, PAR["mast_z"], 102.5, "STEP volume x 0.40"),
    ("mast tube Al 30x2", mast_g, 0, PAR["mast_z"], 120 + PAR["mast_len"] / 2, "30 OD x 2 wall x 650"),
    ("mast top clamp (PETG ~40% effective)", 77.46 * 1.27 * 0.40, 0, PAR["mast_z"], top_clamp_y, "STEP volume x 0.40"),
    ("head: servos, camera, e-stop", 110, 0, PAR["mast_z"], head_y, "[DATASHEET]"),
    ("wiring, fasteners", 180, 0, -20, 55, "[ASSUMED]"),
    ("shell skirt (concept, scaled to 170x230)", 800, 0, 0, 55, "[ASSUMED: 640 g x 1.25]"),
    ("shell tower + head + pod", 640, 0, -55, 120 + PAR["mast_len"] * 0.55, "[ASSUMED 50% of 1.28 kg]"),
    ("steel ballast", PAR["ballast_kg"] * 1000, 0, PAR["ballast_z_c"], 3 + PAR["ballast_t"] / 2, "42x83x34 steel, 7.85 g/cm3"),
]
mt = sum(m[1] for m in MASS)
cgx = sum(m[1] * m[2] for m in MASS) / mt
cgz = sum(m[1] * m[3] for m in MASS) / mt
cgy = sum(m[1] * (h(m[4])) for m in MASS) / mt
hw = PAR["axle_z"]; ht = PAR["wheel_outer_x"]
tip_front = math.degrees(math.atan2(hw - cgz, cgy)); tip_rear = math.degrees(math.atan2(hw + cgz, cgy))
tip_lat = math.degrees(math.atan2(ht - abs(cgx), cgy))
a_front = G * (hw - cgz) / cgy; a_rear = G * (hw + cgz) / cgy; a_lat = G * (ht - abs(cgx)) / cgy
with open(f"{OUT}/mass_table.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["item", "mass_g", "x", "z", "height_above_floor_mm", "basis"])
    for m in MASS:
        w.writerow([m[0], round(m[1], 1), m[2], m[3], round(h(m[4]), 1), m[5]])
    w.writerow(["TOTAL", round(mt, 1), round(cgx, 1), round(cgz, 1), round(cgy, 1), ""])

RES = dict(P=P, mass_kg=round(mt / 1000, 2), cg=dict(x=round(cgx, 1), z=round(cgz, 1), h=round(cgy, 1)),
           tip_forward_deg=round(tip_front, 1), tip_rearward_deg=round(tip_rear, 1), tip_lateral_deg=round(tip_lat, 1),
           a_tip_forward=round(a_front, 2), a_tip_rearward=round(a_rear, 2), a_tip_lateral=round(a_lat, 2))

# ---- sensitivity: +-15 % on all electronics/assumed masses, heavy mast (5 mm wall), no ballast
def tipcalc(mass_list):
    m = sum(a[1] for a in mass_list); z = sum(a[1] * a[3] for a in mass_list) / m; y = sum(a[1] * h(a[4]) for a in mass_list) / m
    return round(m / 1000, 2), round(min(math.degrees(math.atan2(hw - z, y)), math.degrees(math.atan2(hw + z, y))), 1)
sens = {}
sens["nominal"] = tipcalc(MASS)
sens["no ballast"] = tipcalc([a for a in MASS if a[0] != "steel ballast"])
sens["ballast 0.5 kg"] = tipcalc([a if a[0] != "steel ballast" else (a[0], 500, a[2], a[3], a[4], a[5]) for a in MASS])
sens["motors 170 g each"] = tipcalc([a if not a[0].startswith("4 JGB37") else (a[0], 680, a[2], a[3], a[4], a[5]) for a in MASS])
sens["mast 30x5 wall (CAD tube)"] = tipcalc([a if not a[0].startswith("mast tube") else (a[0], 0.85 * PAR["mast_len"], a[2], a[3], a[4], a[5]) for a in MASS])
sens["shell +30 %"] = tipcalc([a if not a[0].startswith("shell") else (a[0], a[1] * 1.3, a[2], a[3], a[4], a[5]) for a in MASS])
sens["head/pod mass +50 %"] = tipcalc([a if not a[0].startswith("head") else (a[0], a[1] * 1.5, a[2], a[3], a[4], a[5]) for a in MASS])
RES["sensitivity_mass_kg_and_worst_static_tip_deg"] = sens

# ----------------------------------------------------------------------------- hand calculations
CALC = {}
# 1) mast stiffness / camera shake (cantilever, tip mass = head + pod share)
E_al = 69e3  # N/mm2
od, wall = PAR["mast_od"], PAR["mast_wall"]
I = math.pi / 64 * (od ** 4 - (od - 2 * wall) ** 4)
L = PAR["mast_len"]
m_tip = (110 + 640 * 0.5) / 1000.0
k = 3 * E_al * I / L ** 3    # N/mm
m_eff = m_tip + 0.236 * mast_g / 1000
f = 1 / (2 * math.pi) * math.sqrt(k * 1000 / m_eff)
CALC["mast"] = dict(I_mm4=round(I), k_N_per_mm=round(k, 1), f_Hz=round(f, 1), tip_deflection_mm_per_N=round(1 / k, 3))
I5 = math.pi / 64 * (od ** 4 - 20 ** 4); k5 = 3 * E_al * I5 / L ** 3
CALC["mast_cad_5mm_wall"] = dict(I_mm4=round(I5), k_N_per_mm=round(k5, 1), f_Hz=round(1 / (2 * math.pi) * math.sqrt(k5 * 1000 / (m_tip + 0.236 * 0.85 * L / 1000)), 1))
E_pvc = 3e3; kp = 3 * E_pvc * I5 / L ** 3
CALC["mast_pvc_30x20"] = dict(k_N_per_mm=round(kp, 2), f_Hz=round(1 / (2 * math.pi) * math.sqrt(kp * 1000 / (m_tip + 0.236 * 0.44 * L / 1000)), 1))
# bending stress in tube for an impact: 0.64 g decel (0.5 m/s stopped in 20 mm) on tip mass at 0.65 m
a_imp = 0.5 ** 2 / (2 * 0.020)
F_imp = (m_tip + 0.5 * mast_g / 1000) * a_imp
M_imp = F_imp * L / 1000       # N.m
sigma = M_imp * 1000 * (od / 2) / I
CALC["mast_impact"] = dict(decel_m_s2=round(a_imp, 2), force_N=round(F_imp, 1), moment_Nm=round(M_imp, 2), stress_MPa=round(sigma, 1), yield_6063T6_MPa=170, margin=round(170 / sigma, 1))
# 2) base-clamp screws: couple from M_imp over +-55 mm
F_scr = M_imp * 1000 / 110.0 / 2
A_M4 = 8.78; sy_88 = 640.0
CALC["clamp_screws"] = dict(load_per_screw_N=round(F_scr, 1), M4_8p8_tension_capacity_N=round(0.7 * 800 * A_M4), margin=round(0.7 * 800 * A_M4 / F_scr))
# 3) ballast screws M4 x4, 3 g shock
F_b = PAR["ballast_kg"] * G * 3.0
CALC["ballast_screws"] = dict(shock_load_N=round(F_b, 1), per_screw_N=round(F_b / 4, 1), M4_shear_capacity_N=round(0.6 * 800 * 12.6 / 1.0), margin=round(0.6 * 800 * 12.6 / (F_b / 4)),
                              thread_engagement_mm=7.0, rule_1p5d_mm=6.0)
# 4) bottom plate: ballast + battery as central load between the two mounting strips (aluminium 3 mm, strip 50 wide)
P_c = (PAR["ballast_kg"] + 0.186) * G * 3.0     # 3 g shock
span = 2 * PAR["axle_z"] - 2 * 24.75           # between rear/front saddle bolt lines
b_eff = 2 * PAR["slot_x0"]                     # central strip width at the slots (about 50 mm)
Mx = P_c * span / 4
sig_pl = 6 * Mx / (b_eff * PAR["t_bottom"] ** 2)
Ipl = b_eff * PAR["t_bottom"] ** 3 / 12
defl = P_c * span ** 3 / (48 * 69e3 * Ipl)
CALC["bottom_plate_central_strip"] = dict(load_N_3g=round(P_c, 1), span_mm=span, strip_w_mm=b_eff, stress_MPa=round(sig_pl, 1), yield_5052H32_MPa=160, margin=round(160 / sig_pl, 1), deflection_mm=round(defl, 2))
# same strip in 3 mm acrylic for comparison
sig_ac = sig_pl; defl_ac = P_c * span ** 3 / (48 * 3.2e3 * Ipl)
CALC["bottom_plate_if_acrylic"] = dict(stress_MPa=round(sig_ac, 1), deflection_mm=round(defl_ac, 2))
# 5) middle deck: motor caps carry the weight above (structure + payload) - compression of PETG cap footprint
m_above = sum(a[1] for a in MASS if h(a[4]) > h(44)) / 1000
foot = 2 * 3.0 * 8.0 * 0 + 4 * 6 * 10     # placeholder (not used)
caps_area = 4 * (44.0 * 58.0 * 0.4)         # 40 % of footprint carries load
CALC["caps_compression"] = dict(mass_above_mid_deck_kg=round(m_above, 2), pressure_MPa=round(m_above * G / caps_area, 3), PETG_limit_MPa=40)
# 6) drive: JGB37-520 12 V (supplier table, VARIES by seller: verify the one you buy)
r = PAR["wheel_d"] / 2 / 1000
crr = 0.03
MOTOR = dict(rated_kgcm=3.0, rated_rpm=85.0, rated_A=0.65, stall_kgcm_conservative=4.8, stall_kgcm_best=12.0, stall_A=2.4, noload_rpm=110.0)
def req_torque(mass, slope_deg):
    F = mass * G * (math.sin(math.radians(slope_deg)) + crr * math.cos(math.radians(slope_deg)))
    return F * r / 4.0
def pivot_torque(mass, mu):
    M = mu * mass * G * math.hypot(PAR["axle_z"], PAR["wheel_centre_x"]) / 1000.0          # yaw friction moment, N.m
    F = M / (4 * PAR["wheel_centre_x"] / 1000.0)                                           # tangential force per wheel
    return F * r
kg = 0.0980665
CALC["drive"] = {f"{sl} deg slope": dict(torque_per_motor_kgcm=round(req_torque(mt / 1000, sl) / kg, 2)) for sl in (0, 2, 5)}
CALC["drive"]["pivot in place"] = {f"mu {u}": round(pivot_torque(mt / 1000, u) / kg, 2) for u in (0.5, 0.7, 0.9)}
CALC["drive"]["motor (supplier table)"] = MOTOR
CALC["drive"]["speed_at_rated_load_m_s"] = round(MOTOR["rated_rpm"] * 2 * math.pi * r / 60, 2)
CALC["drive"]["speed_no_load_m_s"] = round(MOTOR["noload_rpm"] * 2 * math.pi * r / 60, 2)
CALC["drive"]["pivot_current_A_per_motor_at_rated_torque"] = MOTOR["rated_A"]
CALC["drive"]["TB6612 channel limit_A (continuous / peak)"] = "1.2 / 3.2"
CALC["drive"]["battery_current_all_four_at_rated_A"] = round(4 * MOTOR["rated_A"], 1)
# 7) clearances
CALC["clearance"] = dict(plate_underside_mm=P, motor_underside_mm=PAR["motor_bottom_above_floor"], original_lowest_non_wheel_mm=7.2, requirement_mm=20)
CALC["geometry"] = dict(wheelbase_mm=2 * PAR["axle_z"], overall_width_mm=round(2 * PAR["wheel_outer_x"], 1), plate=[PAR["plate_x"], PAR["plate_z"]],
                        wheel_inner_to_plate_edge_mm=round(PAR["wheel_inner_x"] - PAR["plate_x"] / 2, 2), ballast=[PAR["ballast_x"], PAR["ballast_z1"] - PAR["ballast_z0"], PAR["ballast_t"]],
                        ballast_top_y=PAR["ballast_top_y"], gap_ballast_to_mid_plate_mm=round(41.0 - PAR["ballast_top_y"], 1),
                        total_height_to_pod_top_mm=round(10.2 + 0 + (880.5 - 150 * 0) - 0 + 0, 1))
# total height: pod top old 880.5 above plate underside for 650 mast (21 Nov design) -> + P
CALC["geometry"]["total_height_to_pod_top_mm"] = round(880.5 + P, 1)

json.dump(dict(PAR=PAR, RES=RES, CALC=CALC, SLOTS=SLOTS), open(f"{OUT}/results.json", "w"), indent=1)

# ----------------------------------------------------------------------------- drawings
def draw_plate(ax, plate, title, scale_text=True):
    px, pz = PAR["plate_x"], PAR["plate_z"]
    ax.add_patch(FancyBboxPatch((-px / 2, -pz / 2), px, pz, boxstyle=f"round,pad=0,rounding_size={PAR['corner_r']}", fc="none", ec="k", lw=1.2))
    if plate == "bottom":
        for s in SLOTS:
            x0, x1 = sorted((s["x0"], s["x1"])); zc, w = s["zc"], s["w"]
            ax.add_patch(Rectangle((x0, zc - w / 2), x1 - x0, w, fc="#eeeeee", ec="k", lw=1.0, ls="--"))
            ax.text((x0 + x1) / 2, zc, f"{s['id']}\n{w:.1f} x {abs(x1-x0):.1f}", ha="center", va="center", fontsize=6)
        ax.add_patch(Rectangle((-PAR["ballast_x"] / 2, PAR["ballast_z0"]), PAR["ballast_x"], PAR["ballast_z1"] - PAR["ballast_z0"], fc="none", ec="#888", ls=":", lw=0.8))
        ax.text(0, PAR["ballast_z_c"] + 8, "ballast outline", fontsize=5, ha="center", color="#666")
        ax.add_patch(Rectangle((-49.5, -28.6), 99, 57.2, fc="none", ec="#888", ls=":", lw=0.8)); ax.text(0, 0, "battery holder outline", fontsize=5, ha="center", color="#666")
    for hdr in holes:
        if hdr["plate"] != plate: continue
        if hdr["dia"] > 0:
            ax.add_patch(Circle((hdr["x"], hdr["z"]), hdr["dia"] / 2, fc="none", ec="r", lw=0.9))
            ax.plot([hdr["x"] - 2, hdr["x"] + 2], [hdr["z"], hdr["z"]], "r-", lw=0.4); ax.plot([hdr["x"], hdr["x"]], [hdr["z"] - 2, hdr["z"] + 2], "r-", lw=0.4)
            ax.text(hdr["x"] + hdr["dia"] / 2 + 1.5, hdr["z"] + 1.5, hdr["id"], fontsize=5, color="r")
        else:
            ax.add_patch(Rectangle((hdr["x"] - 10.5, hdr["z"] - 7.5), 21, 15, fc="none", ec="r", lw=0.9)); ax.text(hdr["x"], hdr["z"], hdr["id"], fontsize=5, color="r", ha="center", va="center")
    ax.plot([0, 0], [-pz / 2 - 6, pz / 2 + 6], "b-.", lw=0.4); ax.plot([-px / 2 - 6, px / 2 + 6], [0, 0], "b-.", lw=0.4)
    ax.set_xlim(-px / 2 - 12, px / 2 + 12); ax.set_ylim(-pz / 2 - 12, pz / 2 + 12); ax.set_aspect("equal", adjustable="box")
    ax.set_title(title, fontsize=9)
    ax.annotate("", xy=(-px / 2, -pz / 2 - 8), xytext=(px / 2, -pz / 2 - 8), arrowprops=dict(arrowstyle="<->", lw=0.6)); ax.text(0, -pz / 2 - 11, f"{px:.0f}", ha="center", fontsize=6)
    ax.annotate("", xy=(px / 2 + 8, -pz / 2), xytext=(px / 2 + 8, pz / 2), arrowprops=dict(arrowstyle="<->", lw=0.6)); ax.text(px / 2 + 9, 0, f"{pz:.0f}", rotation=90, va="center", fontsize=6)
    ax.set_xlabel("x (mm), + right", fontsize=6); ax.set_ylabel("z (mm), + front", fontsize=6); ax.tick_params(labelsize=5)

with PdfPages(f"{OUT}/Chassis_Drilling_Template_1to1.pdf") as pdf:
    names = {"bottom": "BOTTOM PLATE  Al 5052, 3 mm  (slots S1-S4 + holes B*)", "middle": "MIDDLE PLATE  cast acrylic 3 mm  (holes M*)", "upper": "UPPER PLATE  cast acrylic 3 mm  (holes U*)"}
    for pl in ("bottom", "middle", "upper"):
        fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4))   # A4, exact
        axw, axh = PAR["plate_x"] + 24.0, PAR["plate_z"] + 24.0          # data span in mm = paper mm
        ax = fig.add_axes([(210 - axw) / 2 / 210, 12.0 / 297, axw / 210, axh / 297])   # 1 data unit = 1 mm on paper
        draw_plate(ax, pl, names[pl])
        fig.text(0.5, 0.965, f"1:1 DRILLING TEMPLATE - print at 100 % (no scaling) and check the 100 mm scale bar. Datum: plate centre. DRAFT FOR APPROVAL - not for manufacture", ha="center", fontsize=7)
        ax.plot([-80, 20], [-120, -120], "k-", lw=2); ax.text(-30, -125, "100 mm check", fontsize=6, ha="center")
        pdf.savefig(fig); plt.close(fig)

# ---- side view (dimensioned, schematic) and front view
def side_view():
    fig, (axf, ax) = plt.subplots(1, 2, figsize=(16, 9), gridspec_kw=dict(width_ratios=[1, 2.2]))
    fl = -P
    def chassis(a, detail):
        a.axhline(fl, color="k", lw=1.5)
        for zc in (-PAR["axle_z"], PAR["axle_z"]):
            a.add_patch(Circle((zc, PAR["axle_y"]), 34, fc="#dddddd", ec="k"))
        for (y0, y1, c) in ((0, 3, "#9aa"), (41, 44, "#cde"), (82, 85, "#cde")):
            a.add_patch(Rectangle((-115, y0), 230, y1 - y0, fc=c, ec="k"))
        for zc in (-PAR["axle_z"], PAR["axle_z"]):
            a.add_patch(Rectangle((zc - 29, 3), 58, 38, fc="#f4d8a8", ec="k", lw=0.6))
            a.add_patch(Circle((zc, PAR["axle_y"]), PAR["motor_d"] / 2, fc="#555", ec="k", lw=0.6))
        a.add_patch(Rectangle((PAR["ballast_z0"], 3), PAR["ballast_z1"] - PAR["ballast_z0"], PAR["ballast_t"], fc="#7a7a7a", ec="k"))
        a.add_patch(Rectangle((-28.6, 3), 57.2, 20, fc="#b8d0f0", ec="k"))
        a.add_patch(Rectangle((1.2 - 8, 85), 104, 59, fc="#8ab", ec="k", alpha=0.6))
        zm = PAR["mast_z"]
        a.add_patch(Rectangle((zm - 15, 85), 30, 35, fc="#f4d8a8", ec="k"))
        a.add_patch(Rectangle((zm - 15, 120), 30, PAR["mast_len"] - 15, fc="#bbb", ec="k"))
        a.add_patch(Rectangle((zm - 15, 120 + PAR["mast_len"] - 15), 30, 35, fc="#f4d8a8", ec="k"))
        a.add_patch(Rectangle((zm - 22, top_clamp_y + 17.5), 44, 79, fc="#444", ec="k", alpha=0.7))
    def dim_v(a, zx, y0, y1, txt, side=1):
        a.annotate("", xy=(zx, y0), xytext=(zx, y1), arrowprops=dict(arrowstyle="<->", lw=0.7)); a.text(zx + 4 * side, (y0 + y1) / 2, txt, fontsize=7, va="center", ha="left" if side > 0 else "right")
    def dim_h(a, y, z0, z1, txt):
        a.annotate("", xy=(z0, y), xytext=(z1, y), arrowprops=dict(arrowstyle="<->", lw=0.7)); a.text((z0 + z1) / 2, y + 3, txt, fontsize=7, ha="center")
    chassis(axf, False)
    dim_v(axf, 170, fl, 904.2 - P, f"overall about {880.5 + P:.0f} mm", 1)
    dim_v(axf, -170, 0, 120 + PAR["mast_len"], f"mast tube top y = {120+PAR['mast_len']:.0f}", -1)
    axf.set_xlim(-330, 330); axf.set_ylim(-60, 940); axf.set_aspect("equal"); axf.set_title("whole robot (schematic)", fontsize=9)
    chassis(ax, True)
    ax.text(73, 3 + PAR["ballast_t"] / 2, f"ballast {PAR['ballast_kg']:.2f} kg\n42 x 83 x 34", fontsize=6, color="w", ha="center", va="center")
    ax.text(0, 13, "battery", fontsize=6, ha="center"); ax.text(50, 115, "LiDAR", fontsize=7, ha="center")
    ax.text(-PAR["axle_z"], PAR["axle_y"], "motor\nD37", fontsize=5, ha="center", va="center", color="w")
    dim_v(ax, 160, fl, 0, f"{P:.1f} ground clearance (plate + motor underside)", 1)
    dim_v(ax, -150, fl, PAR["axle_y"], f"axle 34 above floor", -1)
    dim_v(ax, 128, 0, 85, "deck pitch 41 / 41 (STEP)", 1)
    dim_v(ax, 135, -PAR["motor_d"] / 2 + PAR["axle_y"], 0, f"motor bottom {PAR['motor_bottom_above_floor']} above floor", 1)
    dim_h(ax, -45, -PAR["axle_z"], PAR["axle_z"], f"wheelbase {2*PAR['axle_z']:.0f}")
    dim_h(ax, 150, -115, 115, f"plate length {PAR['plate_z']:.0f}")
    dim_h(ax, -58, -PAR["axle_z"] - 34, PAR["axle_z"] + 34, f"wheel contact span {2*PAR['axle_z']+68:.0f}")
    ax.set_xlim(-260, 300); ax.set_ylim(-75, 175); ax.set_aspect("equal"); ax.set_title("chassis detail, mm (y=0 at underside of bottom plate; z right = front)", fontsize=9)
    fig.savefig(f"{OUT}/D_side_view_dimensions.png", dpi=130, bbox_inches="tight"); plt.close(fig)

def top_view():
    fig, ax = plt.subplots(figsize=(11, 10))
    px, pz = PAR["plate_x"], PAR["plate_z"]
    ax.add_patch(Rectangle((-px / 2, -pz / 2), px, pz, fc="none", ec="k", lw=1.5))
    for sx in (-1, 1):
        for sz in (-1, 1):
            zc = sz * PAR["axle_z"]
            ax.add_patch(Rectangle((min(sx * 38.0, sx * 82.0), zc - 29), 44, 58, fc="#f4d8a8", ec="k", lw=0.6, alpha=0.7))   # saddle/cap footprint
            xm0 = sx * PAR["motor_inner_x"]; xm1 = sx * (PAR["motor_inner_x"] + PAR["motor_len"])
            ax.add_patch(Rectangle((min(xm0, xm1), zc - PAR["motor_d"] / 2), PAR["motor_len"], PAR["motor_d"], fc="#666", ec="k", lw=0.6, alpha=0.8))
            ax.add_patch(Rectangle((sx * PAR["wheel_centre_x"] - 13.5, zc - 34), 27, 68, fc="#222", ec="k", alpha=0.9))
    ax.add_patch(Rectangle((-PAR["ballast_x"] / 2, PAR["ballast_z0"]), PAR["ballast_x"], PAR["ballast_z1"] - PAR["ballast_z0"], fc="#7a7a7a", ec="k", alpha=0.8)); ax.text(0, 73, "ballast\n42 x 83 x 34", ha="center", color="w", fontsize=7)
    ax.add_patch(Rectangle((-49.5, -28.6), 99, 57.2, fc="#b8d0f0", ec="k", alpha=0.8)); ax.text(0, 0, "battery", ha="center", fontsize=7)
    ax.add_patch(Rectangle((-15, PAR["mast_z"] - 15), 30, 30, fc="#bbb", ec="k")); ax.text(0, PAR["mast_z"], "mast", ha="center", fontsize=7)
    ax.add_patch(Rectangle((-42.5, 13), 85, 56, fc="#6a6", ec="k", alpha=0.45)); ax.text(0, 41, "Pi 4 (on mid deck, above)", ha="center", fontsize=7)
    def dh(y, x0, x1, txt):
        ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", lw=0.7)); ax.text((x0 + x1) / 2, y + 3, txt, ha="center", fontsize=7)
    dh(-128, -PAR["wheel_centre_x"], PAR["wheel_centre_x"], f"wheel centres {2*PAR['wheel_centre_x']:.1f}")
    dh(-140, -PAR["wheel_outer_x"], PAR["wheel_outer_x"], f"overall width {2*PAR['wheel_outer_x']:.1f}")
    dh(-118, -px / 2, px / 2, f"plate {px:.0f}")
    ax.annotate("", xy=(135, -PAR["axle_z"]), xytext=(135, PAR["axle_z"]), arrowprops=dict(arrowstyle="<->", lw=0.7)); ax.text(137, 0, f"wheelbase {2*PAR['axle_z']:.0f}", rotation=90, va="center", fontsize=7)
    ax.set_xlim(-150, 155); ax.set_ylim(-150, 130); ax.set_aspect("equal"); ax.set_title("CONFIG D - plan view (bottom deck, upper decks removed). Schematic.", fontsize=9)
    ax.set_xlabel("x"); ax.set_ylabel("z")
    fig.savefig(f"{OUT}/D_plan_view_dimensions.png", dpi=130, bbox_inches="tight"); plt.close(fig)

def cg_diagram():
    fig, ax = plt.subplots(figsize=(11, 8))
    fl = -P
    ax.axhline(fl, color="k", lw=1.5)
    for zc in (-PAR["axle_z"], PAR["axle_z"]):
        ax.add_patch(Circle((zc, PAR["axle_y"]), 34, fc="#dddddd", ec="k"))
    ax.add_patch(Rectangle((-115, 0), 230, 3, fc="#9aa", ec="k")); ax.add_patch(Rectangle((-115, 82), 230, 3, fc="#cde", ec="k"))
    zm = PAR["mast_z"]; ax.add_patch(Rectangle((zm - 15, 85), 30, 635, fc="#bbb", ec="k"))
    cy = cgy - P
    ax.plot([cgz], [cy], "ro", ms=10); ax.text(cgz + 8, cy, f"CG  z = {cgz:+.1f},  height {cgy:.0f} above floor", color="r", fontsize=9)
    for sgn, name, ang in ((1, "front tip edge", tip_front), (-1, "rear tip edge", tip_rear)):
        zc = sgn * PAR["axle_z"]
        ax.plot([zc, cgz], [fl, cy], "r--", lw=0.8); ax.text(zc + (6 if sgn > 0 else -6), fl + 40, f"{name}\n{ang:.1f} deg\n{(a_front if sgn>0 else a_rear):.2f} m/s2", fontsize=7, ha="left" if sgn > 0 else "right")
    ax.set_xlim(-250, 250); ax.set_ylim(-60, 520); ax.set_aspect("equal"); ax.set_title("Centre of gravity and tipping (config D, estimated masses). Mast cropped at 520 mm.", fontsize=9)
    fig.savefig(f"{OUT}/D_cg_diagram.png", dpi=130, bbox_inches="tight"); plt.close(fig)

side_view(); top_view(); cg_diagram()
print(json.dumps(RES, indent=1))
print(json.dumps(CALC, indent=1))
print("holes:", len(holes), "plates:", {p: sum(1 for x in holes if x['plate'] == p) for p in ('bottom', 'middle', 'upper', 'mast-top')})
