"""Stage 1/2 stability estimate for the patient-monitoring robot.
ALL masses are provisional (typical datasheet / printed-part guesses), NOT measured.
Geometry comes from the exported STEP numbers recorded in robot-hardware-inventory.md.
Heights are above the FLOOR (mm). z = along robot (front +), x = sideways (mm).
"""
import math, json

G = 9.81

def cg(parts):
    m = sum(p[1] for p in parts)
    x = sum(p[1] * p[2] for p in parts) / m
    z = sum(p[1] * p[3] for p in parts) / m
    h = sum(p[1] * p[4] for p in parts) / m
    return m, x, z, h

# name, mass_g, x, z, height_above_floor
def base_parts(lift=0.0, mast_len=800, mast_wall_gpmm=0.475):
    """Mounted chassis as it stands. 'lift' raises every part above the wheels (ground-clearance option)."""
    L = lift
    P = []
    P += [("bottom plate 150x200x3", 108, 0, 0, 11.7 + L)]
    P += [("middle plate", 108, -10, 0, 52.7 + L)]
    P += [("upper plate", 108, -10, 0, 93.7 + L)]
    P += [("4 TT motors", 120, 0, 0, 34)]
    P += [("4 wheels", 140, 0, 0, 34)]
    P += [("4 motor mounts (printed)", 160, 0, 0, 32.2 + L)]
    P += [("6 hex spacers", 36, -10, 0, 74 + L)]
    P += [("battery holder + 3x18650 + BMS", 186, -11, 0, 26 + L)]
    P += [("Raspberry Pi 4 + heatsink/fan", 61, -12, 40, 66 + L)]
    P += [("YDLIDAR X4", 189, -9, 52, 124.5 + L)]
    P += [("Nano, 2xTB6612, 2xXL4015, IMU", 55, -35, -45, 62 + L)]
    P += [("printed trays/lugs", 48, -35, -45, 55 + L)]
    P += [("2x HC-SR04 + brackets", 30, -10, 92, 66 + L)]
    P += [("switch, buzzer, 3 LEDs", 16, 0, 40, 100 + L)]
    P += [("mast base clamp", 60, -10, -60, 115 + L)]
    mast_mass = mast_len * mast_wall_gpmm
    mast_h = 10.2 + 120 + mast_len / 2 + L
    P += [("mast tube (30 OD x 2 wall Al, ASSUMED)", mast_mass, -10, -60, mast_h)]
    top_h = 10.2 + 120 + mast_len + 15 + L
    P += [("mast top plate 150x80x5", 72, -10, -60, top_h)]
    P += [("pan/tilt head, camera, e-stop", 110, -10, -60, top_h + 30)]
    P += [("wiring, fasteners", 180, -10, -20, 70 + L)]
    return P

def shell(mast_len=650, lift=0.0):
    """Relay-style printed shell, 1.28 kg total (from the 21 Nov design). Mass split is an ASSUMPTION."""
    skirt = 0.50 * 1280
    tower = 0.50 * 1280
    h_tower = 10.2 + 120 + mast_len * 0.55 + lift
    return [("shell skirt+lid", skirt, -10, 0, 60 + lift), ("shell tower+head+pod", tower, -10, -55, h_tower)]

def tip(m_g, x, z, h, half_wb, half_track):
    long_ang = math.degrees(math.atan2(half_wb - abs(z), h))          # worst direction: toward the nearer edge
    long_ang_sym = math.degrees(math.atan2(half_wb, h))               # if CG were centred
    lat_ang = math.degrees(math.atan2(half_track - abs(x), h))
    a_long = G * (half_wb - abs(z)) / h
    a_lat = G * (half_track - abs(x)) / h
    return dict(mass_kg=round(m_g / 1000, 2), cg_x=round(x, 1), cg_z=round(z, 1), cg_h=round(h, 1),
                tip_long_deg=round(long_ang, 1), tip_lat_deg=round(lat_ang, 1),
                a_tip_long_ms2=round(a_long, 2), a_tip_lat_ms2=round(a_lat, 2))

HW_WB = 59.0           # axle z = +-59 (STEP)
HW_TRACK = 109.0       # PROVISIONAL, read from the front-view render (overall width about 217 mm). Verify on the STEP.

scen = {}

# S0 current mounted design, 800 mm mast, no shell
P = base_parts(0, 800)
scen["S0 current (800 mm mast, no shell)"] = (P, HW_WB, HW_TRACK)

# S1 Relay-style plan: 650 mast + shell
P1 = base_parts(0, 650) + shell(650)
scen["S1 Relay-style plan (650 mast + shell)"] = (P1, HW_WB, HW_TRACK)

# S2 S1 + clearance raised to 25 mm (lift 14.8) only
P2 = base_parts(14.8, 650) + shell(650, 14.8)
scen["S2 S1 + clearance 25 mm (no other change)"] = (P2, HW_WB, HW_TRACK)

# S3 S2 + 1.0 kg low ballast (steel plate on bottom deck, centred)
P3 = P2 + [("ballast 1.0 kg low", 1000, 0, 0, 35)]
scen["S3 S2 + 1.0 kg ballast at 35 mm"] = (P3, HW_WB, HW_TRACK)

# S4 wider base: plates 150x260 (wheelbase +-89), track +-125 (wheels 10 mm further out), mast 550, ballast 1.0
P4 = base_parts(14.8, 550) + shell(550, 14.8) + [("ballast 1.0 kg low", 1000, 0, 0, 35)]
# motors/wheels/mounts move out; masses same, CoG z unchanged because symmetric
scen["S4 wider base 150x260, track +10, mast 550, 1 kg ballast"] = (P4, 89.0, HW_TRACK + 10)

# S5 same as S4 but mast 650
P5 = base_parts(14.8, 650) + shell(650, 14.8) + [("ballast 1.0 kg low", 1000, 0, 0, 35)]
scen["S5 wider base 150x260, track +10, mast 650, 1 kg ballast"] = (P5, 89.0, HW_TRACK + 10)

out = {}
for k, (P, wb, tr) in scen.items():
    m, x, z, h = cg(P)
    out[k] = tip(m, x, z, h, wb, tr)
    out[k]["height_top_mm"] = None
for k, v in out.items():
    print(k)
    print("  ", v)

# sensitivity of S0/S1 to the main unknown (mast mass: solid 30 mm rod vs tube)
print("\nSENSITIVITY: mast = solid 30 mm Al rod (1.51 kg per 800 mm) instead of 2 mm tube")
for nm, mast_len, shl in (("S0", 800, False), ("S1", 650, True)):
    Pq = base_parts(0, mast_len, mast_wall_gpmm=1.9)
    if shl:
        Pq += shell(mast_len)
    m, x, z, h = cg(Pq)
    print(nm, tip(m, x, z, h, HW_WB, HW_TRACK))

# drive check (very provisional)
print("\nDRIVE CHECK (PROVISIONAL TT motor 0.35-0.8 kg.cm per motor, r = 34 mm)")
for tq in (0.35, 0.8):
    T = tq * 0.0980665
    F = 4 * T / 0.034
    for k in ("S1 Relay-style plan (650 mast + shell)",):
        m = out[k]["mass_kg"]
        a = F / m
        # skid-steer pivot: friction torque ~ mu*m*g*r_eff, r_eff ~ distance of wheel contacts from centre / ~1.2
        mu = 0.6
        r_eff = 0.5 * math.hypot(0.059, 0.101) * 1.0 + 0.0
        Tf = mu * m * G * r_eff
        Tm = F * 0.101 / 1.0
        print(f" torque/motor {tq} kg.cm: wheel force {F:.1f} N, straight accel limit {a:.2f} m/s2 (no rolling res), pivot friction torque {Tf:.2f} N.m vs motor {Tm:.2f} N.m")

print("\n=== EXTRA VARIANTS ===")
ex = {}
Pb = lambda mast, lift=14.8: base_parts(lift, mast) + shell(mast, lift)
ex["S6 S2 + 1 kg ballast at z=+55 (centre the CG)"] = (Pb(650) + [("ballast", 1000, 0, 55, 35)], 59.0, HW_TRACK)
ex["S7 S6 but mast 550"] = (Pb(550) + [("ballast", 1000, 0, 55, 35)], 59.0, HW_TRACK)
ex["S8 S7 + axles z=+-75, track +10 (plates ~170x230)"] = (Pb(550) + [("ballast", 1000, 0, 55, 35)], 75.0, HW_TRACK + 10)
ex["S9 S6 + axles z=+-75, track +10, mast 650"] = (Pb(650) + [("ballast", 1000, 0, 55, 35)], 75.0, HW_TRACK + 10)
ex["S10 S9 + axles z=+-89 (plates 260 long)"] = (Pb(650) + [("ballast", 1000, 0, 55, 35)], 89.0, HW_TRACK + 10)
for k, (P, wb, tr) in ex.items():
    m, x, z, h = cg(P)
    print(k); print("  ", tip(m, x, z, h, wb, tr))

print("\n=== NO-BALLAST VARIANTS ===")
nb = {}
nb["S11 clearance 25, axles +-75, track +10, mast 650, NO ballast"] = (Pb(650), 75.0, HW_TRACK + 10)
nb["S12 same, mast 550"] = (Pb(550), 75.0, HW_TRACK + 10)
nb["S13 S11 with battery pack moved to z=+45 (forward)"] = ([p if not p[0].startswith("battery") else (p[0], p[1], p[2], 45, p[4]) for p in Pb(650)], 75.0, HW_TRACK + 10)
for k, (P, wb, tr) in nb.items():
    m, x, z, h = cg(P)
    print(k); print("  ", tip(m, x, z, h, wb, tr))
