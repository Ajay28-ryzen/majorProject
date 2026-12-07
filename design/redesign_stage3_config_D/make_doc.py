import json, csv
d = json.load(open('results.json')); R = d['RES']; C = d['CALC']; PAR = d['PAR']
holes = list(csv.DictReader(open('hole_table.csv')))
dr = C['drive']; sens = R['sensitivity_mass_kg_and_worst_static_tip_deg']
def hole_md(plate):
    out = "| ID | x | z | Dia mm | Type | Fastener | Purpose | Note |\n|---|---|---|---|---|---|---|---|\n"
    for h in holes:
        if h['plate'] != plate: continue
        dia = h['dia'] if h['dia'] != '0' else '21x15'
        out += f"| {h['id']} | {h['x']} | {h['z']} | {dia} | {h['kind']} | {h['fastener']} | {h['purpose']} | {h['note']} |\n"
    return out
n = {p: sum(1 for h in holes if h['plate'] == p) for p in ('bottom', 'middle', 'upper', 'mast-top')}
doc = f"""# Config D (rev 2): Stage 3 design package for approval

Date 3 Dec 2026. Status: WAITING FOR APPROVAL to start Stage 5 (final CAD). Rev 2 replaces rev 1 (same day): Ajay asked me to choose the motors and dropped the thermal camera. Nothing here is a final CAD file. Earlier notes: `robot-redesign-stage1-2-proposal.md`, `robot-redesign-stage1-step-verification.md`. Generator: `robot-cad/design_D.py` (run it to regenerate every number, table and drawing).
Labels: [STEP] measured on Bot_Assembly_Full_Mounted.step; [SUPPLIER] value from supplier tables found on the web, which vary by seller; [DATASHEET] typical value from memory, verify; [ASSUMED] my provisional value; [CALC] hand calculation. No FEA was run.

## 0. What changed in rev 2
1. Motors: 4 x TT replaced by 4 x JGB37-520, 12 V, with Hall encoder (details in section 4).
2. Thermal camera dropped (Ajay's decision). It was never in the CAD or in my mass table. The BOM sheet still has the MLX90640 row and the Phase 1 deck mentions it: remove both. Night vision becomes the low-light RGB camera plan (software enhancement), as discussed on 22 Nov.
3. The 6 V XL4015 buck is no longer needed (the 12 V motors run from the 3S pack, 9..12.6 V, straight into the TB6612 VM pin). Its tray and 2 plate holes are removed; the 5 V buck stays.
4. Slot width, saddle/cap size and saddle bolt positions change for the round 37 mm motor. Ballast becomes 42 x 83 x 34 mm = {PAR['ballast_kg']} kg (the larger motors leave less room beside the ballast).
5. Total mass {R['mass_kg']} kg (was 4.65), worst static tip {min(R['tip_forward_deg'], R['tip_rearward_deg'])} deg (was 22.3): the heavier motors sit low and help stability.

## 1. A problem in the approved plan, and how I resolved it (please read)
The proposal said "raise the structure 14.8 mm with taller motor mounts". That does not work: a raised plate would cut through the motors, because the 68 mm wheel axle is only 34 mm above the floor. Resolution:
- The bottom plate underside is {R['P']} mm above the floor (axle {PAR['axle_y']} mm above the plate underside). Requirement 20 mm: MET for the plate.
- The bottom plate gets four slots (S1 to S4, {PAR['slot_w']} mm wide, open to the plate edge) so each motor sits through the plate. The plate is aluminium 5052, 3 mm.
- NEW with the 37 mm motor: the motor body hangs below the plate. Its lowest point is {PAR['motor_bottom_above_floor']} mm above the floor, below the 20 mm target. It is protected by the wheel beside it for any obstacle across the path, but a rail or cable ridge running along the path, 26 to 82 mm from the centre line, could touch it. A 75 mm wheel would fix this (motor bottom 21 mm) and I would then redo the numbers. Your call, see decisions.
- Each motor is held by a printed saddle (below the motor axis) and a cap (above) that clamps it and carries the middle deck.

## 2. Datum and main dimensions (mm)
Origin: plate centre in plan; y = 0 at the UNDERSIDE of the bottom plate; x lateral (+ right), z forward (+ front). Floor at y = -{R['P']}.
| Item | Value | Basis |
|---|---|---|
| Plates (all three) | {PAR['plate_x']:.0f} x {PAR['plate_z']:.0f}, corner radius {PAR['corner_r']:.0f}, 3 mm thick | design |
| Deck pitch | bottom 0..3, middle 41..44, upper 82..85 | [STEP] unchanged |
| Wheel | 68 dia x 27 wide, axle {PAR['axle_y']} above plate underside (34 above floor) | [STEP] |
| Wheelbase | {2*PAR['axle_z']:.0f} (axles z = +-{PAR['axle_z']:.0f}); was 118.3 | design |
| Wheel centres / outer edges | x = +-{PAR['wheel_centre_x']:.2f} / +-{PAR['wheel_outer_x']:.2f}; overall width {C['geometry']['overall_width_mm']} | STEP + 10 |
| Wheel inner face to plate edge | {C['geometry']['wheel_inner_to_plate_edge_mm']} | design |
| Ground clearance | plate {R['P']}; motor bottom {PAR['motor_bottom_above_floor']} | design |
| Motor envelope | dia {PAR['motor_d']:.0f} x {PAR['motor_len']:.0f} long, gearbox face at x = +-{PAR['motor_inner_x']+PAR['motor_len']:.0f}, encoder end at x = +-{PAR['motor_inner_x']:.0f}, axis y = {PAR['axle_y']} | [SUPPLIER] planning value, MEASURE the real motor |
| Motor slots S1..S4 | x from +-{PAR['slot_x0']:.0f} to the plate edge, width {PAR['slot_w']}, centred z = +-{PAR['axle_z']:.0f} | design |
| Saddle + cap footprint | x +-38..82, z axle +-29, y 3..41 | design |
| Ballast (steel) | {PAR['ballast_x']:.0f} x {PAR['ballast_z1']-PAR['ballast_z0']:.0f} x {PAR['ballast_t']:.0f} (x +-21, z 30..113, top y {PAR['ballast_top_y']}); gap to middle plate {C['geometry']['gap_ballast_to_mid_plate_mm']}; {PAR['ballast_kg']} kg | design |
| Mast | Al tube {PAR['mast_od']:.0f} OD x {PAR['mast_wall']:.0f} wall x {PAR['mast_len']:.0f}, axis x 0, z -60, y 120..770 | design (CAD tube was 30 x 5) |
| Total height (pod top, shell concept) | about {C['geometry']['total_height_to_pod_top_mm']} | 21 Nov shell + 13.5 |
Middle and upper plates are now centred on x = 0 (the STEP had them 10 mm toward -x); parts on them move +10 in x.
Drawings: `D_plan_view_dimensions.png`, `D_side_view_dimensions.png`, `D_cg_diagram.png` (schematic, not CAD). 1:1 drilling templates (print at 100 %): `Chassis_Drilling_Template_1to1.pdf` (3 pages: bottom, middle, upper).

## 3. Materials (with reason)
| Part | Material | Reason |
|---|---|---|
| Bottom plate | Aluminium 5052-H32, 3 mm | slotted, carries ballast + battery; deflection {C['bottom_plate_central_strip']['deflection_mm']} mm vs {C['bottom_plate_if_acrylic']['deflection_mm']} mm in acrylic; countersunk screws; low CG |
| Middle and upper plates | cast acrylic 3 mm | light, cheap, laser cutting is common. Brittle at holes: nylon washers, no over-tightening |
| Motor saddle/cap, trays, mast clamps | PETG printed, 2 mm walls + about 25 % infill | printable; stresses tiny |
| Mast | Aluminium 6063-T6 tube 30 x 2 | stiff and light: {C['mast']['f_Hz']} Hz first mode (PVC would be about {C['mast_pvc_30x20']['f_Hz']} Hz) |
| Ballast | mild steel plate | dense and cheap; M4 tapped |
| Fasteners | stainless A2 M2.5/M3/M4/M5, countersunk ISO 10642 under the plate, nylock nuts, thread-locker on the mast clamp | vibration |

## 4. Motor selection (my choice, as you asked)
Choice: **4 x JGB37-520, 12 V, about 100-110 rpm no-load (gear ratio about 90:1), with 11 PPR Hall encoder, 6 mm D shaft.** 4WD kept.
Why:
- Torque. Turning a 4-wheel skid-steer robot in place needs about {dr['pivot in place']['mu 0.5']} / {dr['pivot in place']['mu 0.7']} / {dr['pivot in place']['mu 0.9']} kg.cm per motor at friction coefficients 0.5 / 0.7 / 0.9 [CALC]. The TT motor gives 0.35 rated, so it can never turn this robot. A 25 mm gearmotor (JGA25-370, about 4 kg.cm stall) also falls short; the 37 mm size gives about 3 kg.cm rated and 5 to 12 kg.cm stall depending on the seller.
- Current. At rated load one motor draws about {dr['pivot_current_A_per_motor_at_rated_torque']} A, below the TB6612 limit of 1.2 A per channel (3.2 A peak), so your two TB6612 boards stay. Stall current is about 1.2 to 2.4 A: add a current limit or stall timeout in the firmware, never hold a stall.
- Speed: {dr['speed_at_rated_load_m_s']} m/s under load ({dr['speed_no_load_m_s']} m/s unloaded) with the 68 mm wheel. Slow but right for a ward robot and for Nav2 at 0.5 m/s2.
- Encoders come built in: needed for odometry in ROS 2 (about 1000 counts per wheel turn on the A channel alone).
- Power: 12 V straight from the 3S pack, so the 6 V buck is removed (less weight, fewer parts). All four motors at rated load: about {dr['battery_current_all_four_at_rated_A']} A.
**Buying rule (important):** seller tables for JGB37-520 disagree (stall torque for similar rpm ranges from 4.8 to 12 kg.cm). Buy only a listing that shows, at 12 V: no-load 100-110 rpm, rated torque at least 3 kg.cm, stall at least 10 kg.cm, stall current at most 2.5 A. If the listing shows a stall under 6 kg.cm, the robot will not pivot on high-friction floors.
Not yet checked: real motor length with encoder (I planned 62 mm, slot allows up to 64), wheel hub (the CAD wheel needs a 6 mm D-shaft hub or coupler; the TT wheel hub does not fit), Nano interrupt pins for 4 encoders (8 signals; use pin-change interrupts or move the encoders to the Pi).
Alternatives I rejected: JGA25-370 (too little torque); Pololu 25D HP 12 V 75:1 (22 kg.cm stall, but 5 A stall, imported, costly); TT motors (cannot pivot).

## 5. Mass, CG, tipping (config D rev 2) [SUPPLIER/DATASHEET/ASSUMED masses]
Total {R['mass_kg']} kg; CG x {R['cg']['x']}, z {R['cg']['z']}, height {R['cg']['h']} mm above floor.
| Direction | Static tip angle | Tipping acceleration |
|---|---|---|
| Forward | {R['tip_forward_deg']} deg | {R['a_tip_forward']} m/s2 |
| Rearward | {R['tip_rearward_deg']} deg | {R['a_tip_rearward']} m/s2 |
| Lateral | {R['tip_lateral_deg']} deg | {R['a_tip_lateral']} m/s2 |
Targets >= 20 deg and >= 3 m/s2: MET. Operating limits for software: acceleration <= 0.5 m/s2, ramps <= 5 deg.
Sensitivity (mass kg, worst static tip deg): nominal {sens['nominal']}; no ballast {sens['no ballast']} (fails); ballast 0.5 kg {sens['ballast 0.5 kg']}; motors 170 g {sens['motors 170 g each']}; CAD 30x5 mast {sens['mast 30x5 wall (CAD tube)']}; shell +30 % {sens['shell +30 %']}; head +50 % {sens['head/pod mass +50 %']}. Ballast is still essential; the margin to 20 deg is now about 4 deg. Weigh the real parts and re-run the script. Full table: `mass_table.csv`.

## 6. Motor mounting concept [needs CAD verification in Stage 5]
- Saddle: printed block on the plate top (y 3 to the motor axis at 10.34) that cradles the motor sides, fixed by 4 x M3x10 countersunk screws from the underside (B9..B24, at x +-45 and +-75, z axle +-24.75) into heat-set M3 inserts.
- Cap: printed block from the axis to y 41 with a 37.4 mm bore, clamped to the saddle by 2 x M3x30 from the top (heads recessed). The middle plate rests on the caps.
- The motor's lowest {abs(PAR['axle_y']-PAR['motor_d']/2):.1f} mm hangs through the slot. The motor face has six M3 holes on a 31 mm circle, which I do not use; confirm with the real motor whether a face bracket is needed too.
- Pockets in the cap tops where middle-plate fasteners land on a cap: nuts of M1 and M2 (TB6612 #1 tray) and the screw heads of the four spacer holes at x +-65.

## 7. Hole tables (datum above; CSV: `hole_table.csv`)
Counts: bottom {n['bottom']} holes + 4 slots, middle {n['middle']}, upper {n['upper']}, mast-top {n['mast-top']} (reference).
### 7.1 Bottom plate (Al 5052, 3 mm)
Slots S1..S4: {PAR['slot_w']} wide, from x = +-{PAR['slot_x0']:.0f} to the edge (x = +-85), centred z = +-75, inner end full radius.
{hole_md('bottom')}
### 7.2 Middle plate (acrylic 3 mm)
{hole_md('middle')}
### 7.3 Upper plate (acrylic 3 mm)
{hole_md('upper')}
### 7.4 Mast-top clamp (reference)
{hole_md('mast-top')}
Not yet defined (need real data, I will not guess): YDLIDAR X4 mounting holes, spacer thread size (assumed M5), Pi hole pattern (standard 58 x 49, confirm on the board), motor face holes (above).

## 8. Calculations [CALC]
| Check | Result | Margin |
|---|---|---|
| Mast first mode (30 x 2 Al, 0.43 kg at the tip) | {C['mast']['f_Hz']} Hz | well above wheel-excited vibration |
| Mast tube stress, 0.5 m/s stopped in 20 mm | {C['mast_impact']['stress_MPa']} MPa vs 170 | {C['mast_impact']['margin']}x |
| Mast clamp screws (M4 x4) | {C['clamp_screws']['load_per_screw_N']} N each vs {C['clamp_screws']['M4_8p8_tension_capacity_N']} N | {C['clamp_screws']['margin']}x |
| Ballast screws (M4 x4, 3 g shock) | {C['ballast_screws']['per_screw_N']} N each; 7 mm engagement vs 6 mm needed | {C['ballast_screws']['margin']}x shear |
| Bottom plate central strip, ballast + battery at 3 g | {C['bottom_plate_central_strip']['stress_MPa']} MPa vs 160; {C['bottom_plate_central_strip']['deflection_mm']} mm | {C['bottom_plate_central_strip']['margin']}x |
| Same strip in acrylic | {C['bottom_plate_if_acrylic']['deflection_mm']} mm | too floppy |
| Caps under all mass above the middle deck ({C['caps_compression']['mass_above_mid_deck_kg']} kg) | {C['caps_compression']['pressure_MPa']} MPa vs PETG about 40 | very large |
Stresses are low; stiffness and printing drive the design. The slotted plate is connected front-to-back only by the central strip ({2*PAR['slot_x0']:.0f} mm wide) plus the caps and decks: check twist stiffness on a real part. NOT done: FEA, vibration test, fatigue, printed-part creep.
### Drive check [CALC, supplier motor numbers]
| Case | Torque per motor | vs motor |
|---|---|---|
| Flat, 0.03 rolling resistance | {dr['0 deg slope']['torque_per_motor_kgcm']} kg.cm | far below 3 rated |
| 2 deg slope | {dr['2 deg slope']['torque_per_motor_kgcm']} kg.cm | OK |
| 5 deg ramp | {dr['5 deg slope']['torque_per_motor_kgcm']} kg.cm | OK |
| Pivot in place, mu 0.5 / 0.7 / 0.9 | {dr['pivot in place']['mu 0.5']} / {dr['pivot in place']['mu 0.7']} / {dr['pivot in place']['mu 0.9']} kg.cm | above the 3 kg.cm rated figure at 0.7 (about 0.8 A, fine in short turns), at the stall limit of a weak motor at 0.9: use arc turns or a soft-turn rule in software |
The pivot estimate assumes equal wheel loading and a single friction coefficient; test on the real floor.

## 9. Assumptions and differences from the CAD
1. Masses: electronics from typical datasheets; motors 158 g [SUPPLIER]; wheels and couplers, saddles, trays assumed; shell scaled from 1.28 to 1.44 kg for the bigger footprint (the shell must be redrawn for 170 x 230).
2. HC-SR04 sensors move 15 mm forward; Pi now on 4 x M2.5 standoffs; spacers get M5 screws (none in the CAD before).
3. Ballast head clearance under the middle plate is 4 mm: use low-head screws (the M5 at (0, +80) has about 1 mm spare).
4. LiDAR has no fasteners in the CAD; holes left out until the real pattern is known.
5. Real parts will change the tip numbers by a few degrees.

## 10. Decisions needed from Ajay before Stage 5
1. Approve the dimensions, hole layout, slot + saddle/cap mounting and the JGB37-520 choice (with the buying rule in section 4).
2. Wheels: keep 68 mm (motor bottom {PAR['motor_bottom_above_floor']} mm above the floor) or go to 75 mm (motor bottom about 21 mm; changes the axle height, plate clearance and numbers). My suggestion: 75 mm if you can find a wheel with a 6 mm hub; otherwise keep 68.
3. Confirm the materials: Al 5052 bottom plate, 3 mm acrylic mid/top plates, Al 30 x 2 mast tube.
4. Update the BOM sheet and slides for the thermal camera removal (I can do it if you upload the BOM file).

## 11. What Stage 5 will deliver (after approval)
Parametric CadQuery generator, per-part STEP files and a full STEP assembly with fasteners, collision and clearance checks, STL, exploded view, BOM, then ROS 2 Jazzy URDF/Xacro from the same parameters. Limits: no native .f3d, no FEA unless a solver installs, Gazebo/RViz runs happen on your laptop with exact commands.
"""
open('robot-redesign-stage3-config-D.md', 'w').write(doc)
print(len(doc))
