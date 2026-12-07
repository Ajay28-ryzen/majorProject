# Final CAD (Stage 5): Door-to-Door Patient Monitoring Robot, config D

Date 3 Dec 2026. Status: Stage 5 complete, approved by Ajay on 3 Dec 2026 ("yes i approve the dimensions, go with 75mm wheels, make sure I get them easily, update the BOM, go with final cad"). Next is Stage 6 (ROS 2 Jazzy URDF/Xacro + Gazebo), not started.

Labels: [CAD] measured on the final model; [SUPPLIER] from store or supplier pages; [EST] my estimate; [CHECK] verify on the real part before cutting or printing.

## 1. What is in the package
| Folder | Contents |
|---|---|
| 01_CAD | `Patient_Robot_FINAL_assembly.step`: 443 named, coloured parts in a nested tree (Drive, Power, Chassis, Control, Sensors, Safety & UI, Mast & head, Shell). Same frame as your old STEP: y up, front +z, y = 0 under the bottom plate. Opens in Fusion 360 (rotate if it opens lying down). |
| 02_manufacturing/A | 3 plates: `.dxf` laser-cut files (seen from above, front at the top) + `.step` |
| 02_manufacturing/B | 26 printed brackets and mounts (`.stl` + `.step`): 4 motor saddles, 4 motor caps, 6 board trays, 2 ultrasonic brackets, mast base clamp, head mount, pan servo cradle, pan-tilt bracket, camera clamp + pivot block, 3 tower ribs, 4 skirt braces |
| 02_manufacturing/C | 18 shell parts (`.stl` + `.step`): 4 skirt+lid quadrants, 4 tower segments, 3 joint sleeves, head cap, servo cover, camera pod, LED diffuser ring, bumper band (TPU) |
| 02_manufacturing/D, E | steel ballast bars, mast tube |
| 03_drawings | `General_arrangement_A3.pdf` (dimensioned front/side/top), `Plate_templates_1to1_A4.pdf` (3 pages, from the CAD geometry), `hole_table.csv` |
| 04_renders | hero, rear, chassis without shell, drive module, middle deck, head, underside, exploded, GA sheet |
| 05_reports | this report, `BOM_from_CAD.csv` (every part and fastener counted from the model), `analysis.json`, `check_report.json` |
| 06_generator | the Python/CadQuery generator. `python3 build.py && python3 check.py && python3 analysis.py && python3 export.py && python3 render.py hero` rebuilds everything from `params.py`. Your Pi 4 and lidar models are included as `pi4_ajay.step`, `lidar_ajay.step`. |

## 2. Decisions taken in Stage 5 (read these)
1. **Wheel: 70 x 40 mm with 6 mm bore, not 75 mm.** You asked for 75 mm wheels that are easy to buy. Indian stores do not commonly stock a 75 mm wheel with a 6 mm hub (only thin 75 x 10-13 mm BO-motor wheels). The 70 x 40 mm "7 x 4 cm" wheel for 6 mm shafts is stocked by Robu (SKU 5891, Rs 53), Robocraze (Rs 68), The Engineer Store and Indian Hobby Center. [SUPPLIER]
2. **The 75 mm wheel is no longer needed for ground clearance.** The JGB37-520 output shaft is 7 mm off the gearbox centre, so I mount the motor body ABOVE the axle. With the 70 mm wheel, the gearbox bottom sits 23.5 mm above the floor, flush with the underside of the bottom plate. My Stage 3 rev 2 note that "75 mm gives 21 mm" was also wrong: it would have given 19 mm with a centred mount.
3. **Motor variant.** 4 x JGB37-520 12 V, about 110 rpm (ratio about 90), 11 PPR Hall encoder. Many Indian "107 rpm" listings are the weak version (0.84 kg.cm rated, 3 kg.cm stall), which cannot turn this robot. Buying rule: the listing must show, at 12 V, rated torque at least 3 kg.cm, stall torque at least 10 kg.cm, stall current at most 2.5 A, and a 6 mm D shaft offset 7 mm.
4. **Motor mounting.** Each motor sits in a printed saddle (below the motor axis) and cap (above). They are clamped by 4 x M3 x 25 countersunk screws from under the aluminium plate into heat-set inserts in the cap. A 3 mm face wall takes 4 x M3 x 6 screws into the gearbox face holes, which stops the motor turning. The bottom plate has 4 rectangular slots (22 x 60.5 mm) for the motor bottoms. Face-hole positions assume holes at 30 deg either side of horizontal: set `FACE_PHASE` in params.py if yours differ [CHECK].
5. **Deck heights changed** (needed for the round 37 mm motor): middle plate y 42-45, upper plate y 85-88, 8 x brass M3 x 40 standoffs (was 6 x 38). Each motor cap carries the middle deck, tied down by one M3 screw into an insert.
6. **Raspberry Pi holes corrected.** Your Pi model's holes are at x -19 and +39 (58 mm pattern). My Stage 3 hole table had them mirrored. Fixed and taken directly from the model.
7. **LiDAR now screwed down.** Your lidar model has 4 base holes, so it gets 4 x M2.5 x 8 from below. It was moved 10 mm forward to sit further from the tower.
8. **Middle deck re-laid out** (the old layout overlapped): TB6612s at the rear corners, IMU near the centre, XL4015 5 V and Nano in front of them, Pi 4 with heatsink and dual fan at the front, 2 HC-SR04 on brackets at the front edge, fuse + XT60 power board at the rear, 3 cable slots. The 6 V buck converter is removed (12 V motors run from the 3S pack).
9. **Ballast** is two mild-steel bars, 0.94 kg in total, bolted with 4 x M4 countersunk screws: front bar 140 x 37.5 x 10 and centre block 72 x 37.5 x 25.
10. **Mast**: Al 6063 tube 30 x 2 x 650 standing on the upper plate in a printed base clamp (4 x M4 + pinch screw), with a printed head mount on top. A 10 mm side hole near the top carries the head cables down inside the tube.
11. **Shell** (Relay style, redrawn for the bigger chassis): skirt + lid 279 x 255 (printed in 4 quadrants), tower in 4 segments of 2.0 mm wall with 3 joint sleeves and 3 ribs clamped on the mast, head cap, servo cover, camera pod, LED diffuser ring with WS2812B strip, TPU bumper band, and 4 braces from the bottom plate to the skirt. The tower top was widened to 184 mm so the optional 7 inch display fits.
12. **Naming**: +x is the robot's LEFT (front = +z, up = +y). Wheels are FL, FR, RL, RR from the robot's own point of view. This matches ROS (x forward, y left).

## 3. Final numbers [CAD]
| Item | Value |
|---|---|
| Mass | 5.43 kg (5.71 kg with the optional 7 inch display) |
| CG | 182 mm above the floor, 2.3 mm behind centre (with display: 208 mm, 3.4 mm) |
| Static tip angle forward / rearward / sideways | 23.0 / 21.8 / 35.2 deg (with display 20.7 / 19.0 / 31.7) |
| Tipping acceleration, worst | 3.92 m/s2 (with display 3.38) |
| Without the ballast | rearward 15.2 deg, 2.66 m/s2: fails, so the ballast is essential |
| Ground clearance | 23.5 mm (bottom plate, gearbox bottoms, countersunk heads all flush) |
| Overall | 283 wide x 259 long x 853 high; camera axis 830 above floor |
| Wheelbase / track | 150 / 217 (wheel centres), 257 over tyres |
| LiDAR scan plane | about 157 mm above floor; the tower blocks about 77 deg behind the robot (mask it in the driver) |
| Drive (per motor) | flat 0.14, 5 deg ramp 0.56, pivot in place 2.9 / 4.1 / 5.2 kg.cm at friction 0.5 / 0.7 / 0.9; speed 0.31 m/s at rated load |
| Mast first mode (tube alone) | 30 Hz; the tower shell makes it stiffer |
Targets: at least 20 deg and at least 3 m/s2 are MET without the display. With the display the worst angle is 19.0 deg: if you fit it, keep acceleration at or below 0.5 m/s2 and avoid ramps over 5 deg, or add about 0.15 kg more ballast at the front.
Mass split [CAD]: shell 1.47 kg, ballast 0.94, motors + wheels 0.87, electronics 0.80, plates 0.54, printed brackets 0.36, mast tube 0.31, fasteners 0.14, wiring (estimate) 0.13.

## 4. Verification run on the final CAD
- Interference: all 1,121 part pairs whose boxes touch were checked: 0 clashes (threads and press fits listed as allowed).
- Pan sweep -90..+90 deg (pod, bracket, tilt servo, camera vs cover, cap, e-stop, tower): no collision.
- Tilt sweep -30..+30 deg (camera and holders vs bracket, pod, tilt servo): no collision.
- Clearances [CAD]: tyre to skirt 4.6, tyre to motor block 3.5, hub to face screws 1.9, encoder to ballast 3.0, front ballast to motor cap 1.0, lidar to tower 19.3, pod to e-stop 18.1, pan horn to cover 3.0 mm.
- Problems found and fixed during the checks: rounded slot ends hit the gearboxes (now rectangular slots); three middle-deck trays overlapped (re-laid out); rib bores cut the tube; servo cover too low; optional display hit the tower corners (tower top widened, display moved back); USB plug of the camera hit the pod above 20 deg tilt (pod made deeper); Pi heatsink hit the PoE header.

## 5. How to make it
Plates (send the DXF files):
- Bottom: aluminium 5052-H32, 3 mm. After laser cutting, countersink 28 holes 90 deg FROM THE UNDERSIDE: 24 for M3 (to 5.9 mm) and 4 for M4 (to 7.9 mm), as listed in hole_table.csv.
- Middle and upper: cast acrylic 3 mm (not extruded: it cracks less). Use nylon washers and do not over-tighten.
- Print the 1:1 templates first and lay your real boards, motor and lidar on them to check [CHECK].

3D printing (PETG unless noted):
- Motor saddles and caps: 4 walls, 40 % gyroid, 0.2 mm layers; print the caps upside down (top face on the bed).
- Mast base clamp, head mount: 5 walls, 50 % infill.
- Trays, brackets, ribs, braces: 3 walls, 30 %.
- Shell: 2 walls (2 mm tower, 2.5 mm skirt), 15 % infill, 0.24 mm layers. Tower segments print standing; skirt quadrants lid-down.
- Bumper band: TPU 95A.
- Heat-set inserts M3 x 5.7 (34 needed): put them in with a soldering iron at about 230 deg C.
- Filament: about 1.8 kg PETG + 60 g TPU.

Workshop: cut the 2 ballast bars from mild steel, drill and tap M4 (front bar at x +-50; centre block at x +-25). Cut the Al tube to 650 mm and drill one 10 mm hole 48 mm below the top.

Assembly order:
1. Ballast, battery holder (drill its end walls 3.4 mm) and skirt braces onto the bottom plate.
2. Motors into the saddles, caps on, 4 x M3 x 25 per block from under the plate; face screws.
3. Wheels: set screw on the D flat, with thread-locker. Check that the set screw is within 8 mm of the hub face: the shaft only gives about 8.5 mm of grip [CHECK].
4. Middle plate: trays, boards, Pi on standoffs, ultrasonics, power board, then deck-tie screws into the motor caps; standoffs.
5. Upper plate: lidar, switch, LEDs, buzzer, DC jack, mast base clamp; screw onto the standoffs.
6. Tube into the base clamp; ribs on the tube; head mount on top; e-stop, cradle, pan servo, bracket, tilt servo, camera.
7. Skirt quadrants (glue or tape the joints), WS2812 strip, diffuser, bumper; lid screws into the upper plate; brace screws.
8. Tower segments + sleeves over the mast, screwed to the ribs; head cap; servo cover; pod.

Wiring is not modelled. Plan:
- Battery to fuse, then the master switch, then the XT60.
- From there to the XL4015 5 V and to both TB6612 VM pins.
- E-stop NC contact in series with the TB6612 STBY or the motor supply.
- Encoder cables through the front and rear slots to the Nano.
- Head cables down the tube.

## 6. Still to check on the real parts [CHECK]
- Motor length with encoder (planned 58.75 mm; the slot allows up to about 60.5 mm), face-hole angle, shaft length (15 mm), boss height (6 mm).
- Wheel real diameter (some 7 cm wheels measure 66-68 mm, which lowers the clearance by 1-2 mm), hub position, set-screw slip.
- LiDAR hole thread (the model shows 2.0 mm holes: M2.5 assumed).
- TB6612 / XL4015 / Nano board sizes vary by seller; trays are sized to the common boards.
- Weigh the printed shell: if it comes out heavier than 1.5 kg, re-run analysis.py.
- Not done: FEA, a real stability tilt test, wiring harness.

## 7. Limits
- The output is STEP + STL + DXF + PDF. A native Fusion .f3d cannot be made here; import the STEP into Fusion.
- Electronics models are datasheet-dimension models (not vendor CAD), except your Pi 4 and lidar models.
- All checks are geometric and hand calculations.
