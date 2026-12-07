"""FINAL design parameters (Stage 5), mm. Frame (same as Stage 3 and Ajay's STEP):
x = lateral (+x = the robot's LEFT side), y = up, z = forward (+ front). y = 0 is the UNDERSIDE of the bottom plate. Floor at y = -P.
ROS (Stage 6): ros_x = z, ros_y = x, ros_z = y + P (all /1000 for metres).
Every number used by the generator lives here; change one and re-run build.py."""

# ---------------------------------------------------------------- wheel (Robu SKU 5891 / Robocraze / The Engineer Store "7 x 4 cm", 6 mm bore)
WD, WW = 70.0, 40.0          # nominal tyre diameter x width (measure yours: some batches are 66-68 mm)
# ---------------------------------------------------------------- motor JGB37-520, 12 V, ~110 rpm (ratio ~90, >=3 kg.cm rated), 11 PPR Hall encoder
GB_D, GB_L = 37.0, 24.0      # gearbox
CAN_D, CAN_L = 33.0, 23.0    # 520 motor can
ENC_D, ENC_L = 33.0, 11.75   # encoder disc + cover
SHAFT_OFF = 7.0              # output shaft is 7 mm BELOW the gearbox centre (eccentric shaft) -> motor body sits above the axle
SHAFT_D, SHAFT_L = 6.0, 15.0 # D shaft, 5.5 across the flat, length from the gearbox face
BOSS_D, BOSS_H = 12.0, 6.0
FACE_PCD = 31.0              # six M3 holes, 4 mm deep, on a 31 mm circle
FACE_PHASE = 30.0            # deg: holes at 30, 90, 150 ... from horizontal. If your motor has a hole at 0 deg set 0.
# ---------------------------------------------------------------- chassis
P = None                     # set by derive(): plate underside height above the floor
AXLE_Y = None
PLATE_X, PLATE_Z, PLATE_R = 170.0, 230.0, 8.0
T_PLATE = 3.0
MID_Y0 = 42.0                # middle plate underside (cap tops)
STANDOFF_L = 40.0            # M3 x 40 brass hex standoff, F-F
AXLE_Z = 75.0                # wheelbase 150
FACE_X = 82.0                # gearbox face |x| (built on +x, mirrored to -x)
WALL_T = 3.0                 # motor-block face wall
BLOCK_X0 = 40.0              # motor block inner end
BLOCK_HZ = 29.0              # block half length along z (about the axle)
CLAMP_X = (45.0, 76.0)       # clamp screw x positions
CLAMP_DZ = 23.85             # clamp screw offset from the axle in z
TIE = [(62.0, 51.0)]         # deck tie screw (x, |z|) per block, mirrored
SLOT_W = 22.0
SLOT_X0, SLOT_X1 = 22.0, 82.5
STANDOFFS = [(sx * 78.0, sz * zz) for sx in (-1, 1) for sz in (-1, 1) for zz in (30.0, 108.0)]
# ---------------------------------------------------------------- mast and head
MAST_Z = -60.0
TUBE_OD, TUBE_T, TUBE_L = 30.0, 2.0, 650.0
HEAD_COLLAR_H = 30.0         # socket depth of the head mount
HEAD_PLATE = (160.0, 80.0, 6.0)
CAP_T = 2.5                  # shell head cap
ESTOP_X = 65.0
PAN_X = 0.0
# ---------------------------------------------------------------- ballast (mild steel)
BALLAST_FRONT = (-70.0, 70.0, 105.0, 115.0, 37.5)   # x0, x1, z0, z1, height
BALLAST_MID = (-36.0, 36.0, 30.5, 55.5, 37.5)
# ---------------------------------------------------------------- shell
SKIRT_HX, SKIRT_HZ, SKIRT_R, SKIRT_T = 139.5, 127.5, 30.5, 2.5
LID_T = 2.5
TOWER_BOT = (132.0, 104.0, 30.0, -60.0)              # width (x), depth (z), corner r, centre z
TOWER_TOP = (184.0, 92.0, 16.0, -58.0)
TOWER_T = 2.0
TOWER_SPLITS = 4

# ---- derived (do not edit) --------------------------------------
AXLE_Y = None
def derive():
    g = globals()
    # gearbox bottom flush with the plate underside: plate underside height above floor
    g["P"] = round(WD / 2 + SHAFT_OFF - GB_D / 2, 2)          # 70: 35 + 7 - 18.5 = 23.5
    g["AXLE_Y"] = round(WD / 2 - g["P"], 2)                   # 11.5
    g["MOTOR_Y"] = g["AXLE_Y"] + SHAFT_OFF                    # 18.5 gearbox centre
    g["MID_Y1"] = MID_Y0 + T_PLATE
    g["TOP_Y0"] = g["MID_Y1"] + STANDOFF_L
    g["TOP_Y1"] = g["TOP_Y0"] + T_PLATE
    g["WHEEL_X0"] = FACE_X + BOSS_H + 0.5                     # wheel inner face
    g["WHEEL_XC"] = g["WHEEL_X0"] + WW / 2
    g["WHEEL_X1"] = g["WHEEL_X0"] + WW
    g["TUBE_Y0"] = g["TOP_Y1"]
    g["TUBE_Y1"] = g["TUBE_Y0"] + TUBE_L
    g["HEAD_Y0"] = g["TUBE_Y1"]                              # head plate underside = socket floor
    g["HEAD_Y1"] = g["HEAD_Y0"] + HEAD_PLATE[2]
    g["CAP_Y1"] = g["HEAD_Y1"] + CAP_T
    g["CRADLE_T"] = 3.0
    g["SERVO_Y"] = g["CAP_Y1"] + g["CRADLE_T"]               # pan servo base
    g["AXIS_Y"] = g["SERVO_Y"] + 57.0                        # tilt axis (same head geometry as 20 Nov)
    g["BRACKET_Y"] = g["SERVO_Y"] + 28.8
    g["LID_Y0"] = g["TOP_Y1"]
    g["LID_Y1"] = g["LID_Y0"] + LID_T
derive()
