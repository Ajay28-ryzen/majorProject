# Robot redesign: Stage 1 (analysis) and Stage 2 (proposal) for approval

Date 2 Dec 2026. Status: WAITING FOR APPROVAL. No final CAD, drawings or ROS 2 files have been made.
Process agreed with Ajay (his recommendation): 1 analyse existing robot, 2 propose improved design, 3 dimensioned drawings and calculations, 4 Ajay approves, 5 final CAD files, 6 ROS 2 Jazzy simulation. Rule: the final CAD must be the robot he will actually build, not one that only renders well.
The full brief (17 sections, 10 phases) is in `robot-redesign-brief.md`.

Labels used below: [STEP] measured from his exported Bot_Assembly STEP (recorded in robot-hardware-inventory.md); [IMG] read off the renders; [ASSUMED] my provisional value, NOT a manufacturer spec; [DATASHEET] typical datasheet value from memory, to be verified.

## 1. Reference design being redesigned
Base = Ajay's Bot_Assembly (4WD skid steer, 3 plates, 4 TT motors, 68 mm wheels, YDLIDAR X4, mast with pan-tilt camera) with my 22 mounted modules (Bot_Assembly_Full_Mounted.step), plus the 21 Nov Relay-style plan: mast shortened 800 -> 650 mm and a printed shell (1.28 kg). Inventory and mounting details: `claude/robot-hardware-inventory.md`, `claude/relay-style-design-and-bom.md`.

## 2. Component inventory (provisional masses)
| Component | Qty | Size / spec | Mass g | Position (floor = 0) | Function | Current mounting |
|---|---|---|---|---|---|---|
| Plates (bottom, middle, upper) | 3 | 150x200x3 [STEP]; material unknown | 108 each [ASSUMED acrylic-like] | y 11.7 / 52.7 / 93.7 mm | Structure | Motor-mount blocks and 6 hex spacers |
| TT gear motors | 4 | 70 mm long, axle 34 mm up, z +-59 [STEP] | 30 each [DATASHEET] | Sides | Drive | Printed mount blocks |
| Wheels | 4 | 68 dia x 27 wide [STEP] | 35 each [ASSUMED] | Axle at 34 mm | Drive | Hex couplers on motor shaft |
| Motor mount blocks | 4 | x 23..74 / z 40..78 / y 3..41 [STEP] | 40 each [ASSUMED printed] | Between bottom and middle plate | Carry motors and middle deck | Screws (hole details open) |
| Hex spacers | 6 | about 11.6 mm across [STEP] | 6 each | Between middle and upper plate | Carry upper deck | Screws |
| 3S 18650 + holder + BMS | 1 | x -60..38, z +-30 [STEP] | 186 [DATASHEET 47 g/cell] | Bottom deck | Power | 4 x M3x26 |
| Raspberry Pi 4 (+ heatsink/fan) | 1 | 85x56, z 10..69 [STEP] | 61 | Middle deck front | Compute | Tray [my proposal] |
| YDLIDAR X4 | 1 | 59 tall, top 143.8 mm above plate base [STEP] | 189 [DATASHEET, verify] | Upper deck front | Lidar | Not yet mounted by screws in my model |
| Arduino Nano, 2 x TB6612, 2 x XL4015, MPU6050 | 6 | datasheet sizes | 55 total | Middle deck rear | Control, drive, power, IMU | Printed trays, M3 |
| 2 x HC-SR04 | 2 | datasheet | 30 total | Middle deck front edge | Low obstacles | Brackets, M3 |
| Switch, buzzer, 3 LEDs | 5 | datasheet | 16 | Upper deck | UI / safety | Cutouts, nuts |
| Mast (30 mm dia, 650 mm in Relay plan) | 1 | wall thickness and material UNKNOWN | 0.475 g/mm [ASSUMED 2 mm Al tube] | z -60 | Carry head | Base clamp + top clamp |
| Pan/tilt head: 2 x MG90S, USB camera, e-stop | 1 set | datasheet | 110 | Mast top | Camera, safety | Printed cradle, M2/M3 |
| Relay-style printed shell | 1 | skirt + tower + pod | 1280 [STEP-based design, split ASSUMED 50/50] | Over chassis and mast | Cover, display | Not modelled with fasteners |
| Wiring, fasteners | - | - | 180 [ASSUMED] | Everywhere | - | - |

Estimated total about 3.4 kg for the Relay-style plan (2.2 kg for the old 800 mm mast without shell). Weigh the real parts to replace these numbers.

## 3. What the analysis found (calculated, not measured)
Script: `robot-cad/stability.py`-style calculation (saved with this doc as `stability.py`). Inputs: wheelbase 118 mm (axles z +-59) [STEP], outer track about 218 mm [IMG, verify on STEP], masses above.

| Case | Mass kg | CG height mm | CG offset (z) mm | Static tip, worst direction | Tipping acceleration, worst direction |
|---|---|---|---|---|---|
| Current, 800 mm mast, no shell | 2.17 | 218 | -14 (rear) | 11.7 deg | 2.0 m/s2 |
| Relay-style plan (650 mast + shell) | 3.38 | 218 | -18 (rear) | 10.7 deg | 1.85 m/s2 |
| Same, clearance raised to 25 mm | 3.38 | 231 | -18 | 10.1 deg | 1.74 m/s2 |

Lateral tipping is better (about 24 deg, 4.5 m/s2). Findings:
1. The weak direction is front-back: wheelbase is only 118 mm and the mast sits at the rear, so the CG is behind the axle centre. Rearward tipping starts at about 1.9 m/s2 forward acceleration or about 10.7 degrees on a slope (a normal hospital ramp is about 5 degrees).
2. Big unknown: if the mast is a solid 30 mm aluminium rod (about 1.5 kg per 800 mm) instead of a thin tube, the static tip angle falls to about 5 to 7 degrees. The mast material and wall thickness decide whether the current design is marginal or unsafe. I need the real mast spec.
3. Ground clearance is 10.2 mm [STEP], too small for door thresholds and cable covers.
4. Drive: with TT motors at 0.35 to 0.8 kg.cm per motor [DATASHEET, varies by seller], straight-line acceleration is fine, but pivoting in place on a high-friction floor needs about 1.2 N.m by my rough estimate against 0.4 to 0.9 N.m available. This is crude; treat it as a risk to verify, not a result.
5. The Relay shell footprint (about 148 x 206 mm plus bumper) is only slightly larger than the plates; any change to plate size means redoing the shell.

## 4. Proposed design changes (Stage 2, for your decision)
Proposed targets (my engineering judgement for a slow indoor ward robot, to be confirmed): static tip angle >= 20 deg in the worst direction, tipping acceleration >= 3 m/s2 (operating acceleration limited to <= 0.5 m/s2), ramps <= 5 deg, ground clearance 25 mm.

| # | Change | Why | Cost / trade-off |
|---|---|---|---|
| P1 | Ground clearance 10.2 -> 25 mm: keep 68 mm wheels and raise all structure by 14.8 mm (taller motor mounts) | Clears about 15 to 20 mm thresholds without bigger wheels; avoids a new wheel/hub interface | CG rises about 13 mm (about -0.6 deg tip angle). Recovered by P2 to P4 |
| P2 | Move axles from z +-59 to z +-75 (wheelbase 150 mm) and widen track by 10 mm per side; plates about 170 x 230 mm | Biggest single gain in tip margin | Larger plates, shell and BOM change; mounts redesigned |
| P3 | Centre the CG fore-aft: put battery and any ballast forward of the axle centre to cancel the rear mast offset | Rear margin currently 41 mm of 59 | A 1 kg low ballast adds mass the TT motors must move |
| P4 | Keep 650 mm mast (or 550 mm if the camera height allows) | 100 mm shorter mast gives about +2 deg | Camera height about 0.89 m vs about 0.79 m |
| P5 | Mounting: every part gets screw holes, brackets and standoffs, with fasteners sized by load (M2 to M4), nuts accessible, locking nuts or thread-lock on the mast and motor mounts | Brief section 5 | Hole table in Stage 3 |
| P6 | Drive: decide whether to keep 4 TT motors or move to higher-torque gearmotors | Section 3 point 4 | New mounts; cost not checked |

Candidate configurations (calculated; masses provisional):
| Config | Description | Static tip | Tip accel | Passes targets? |
|---|---|---|---|---|
| A | P1 only (clearance 25) | 10.1 deg | 1.74 m/s2 | No |
| B | P1 + P2 (axles +-75, track +10), no ballast, 650 mast | 13.8 deg | 2.42 m/s2 | No |
| C | B with 550 mm mast | 15.5 deg | 2.72 m/s2 | Close, no |
| D (recommended) | P1 + P2 + P3 (1 kg low forward ballast) + 650 mast | 21.6 deg | 3.88 m/s2 | Yes |
| E | D with axles +-89 (plates 260 long) | 25.2 deg | 4.62 m/s2 | Yes, but larger robot |
Config D total mass about 4.4 kg; this loads the motors (point 4), so P6 should be decided with D.

## 5. Decisions needed from Ajay
1. Approve targets in section 4 (20 deg, 3 m/s2, 25 mm clearance) or give different ones.
2. Config D (recommended), C, or E?
3. Mast: material, outer diameter and wall thickness of the tube/rod you will actually buy (this changes the stability numbers a lot).
4. Plate material and thickness (acrylic, aluminium 5052 or printed?).
5. Motors: keep 4 TT motors (confirm seller datasheet torque) or upgrade?
6. Is the Relay-style shell part of this redesign (yes assumed), and the 650 mm mast?
7. Keep the thermal camera or drop it (still unresolved from 22 Nov)?

## 6. Missing reference files (will not guess)
- Bot_Assembly_Full_Mounted.step (86 MB) or the original Bot_Assembly STEP, plus Relay_Style_Shell.step if it exists. Needed to confirm wheel x position (track), plate material, hole data.
- Seller datasheets or links for the exact TT motor, wheels, and mast tube.
- Weights of real parts once bought (replace all [ASSUMED] masses).

## 7. What I can and cannot deliver (stated now so there are no surprises)
- Can: parametric CadQuery generator (the editable source), STEP assembly with individually named parts, STL, hole coordinate table, drilling template PDF, BOM, hand-calculation stability and structure checks, exploded view images, URDF/Xacro and ROS 2 Jazzy package files (robot_description, gazebo, bringup, control), exact build and launch commands, PDF report.
- Cannot from here: native Fusion .f3d files (Fusion cannot be run in my workspace; deliver STEP that opens in Fusion, and the Python source as the parametric record). FEA only if a solver installs in my workspace; otherwise structural checks are hand calculations and are labelled that way. Gazebo/RViz runs happen on Ajay's Ubuntu laptop; I cannot run them for him, so the simulation steps are given as commands and I check the URDF only statically.
- Honesty rules: calculated vs assumed vs needs-physical-test will be labelled in every table. I will not call the design manufacturing-ready without that validation.
