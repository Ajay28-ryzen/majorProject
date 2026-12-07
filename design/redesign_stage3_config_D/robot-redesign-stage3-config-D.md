# Config D (rev 2): Stage 3 design package for approval

Date 3 Dec 2026. Status: WAITING FOR APPROVAL to start Stage 5 (final CAD). Rev 2 replaces rev 1 (same day): Ajay asked me to choose the motors and dropped the thermal camera. Nothing here is a final CAD file. Earlier notes: `robot-redesign-stage1-2-proposal.md`, `robot-redesign-stage1-step-verification.md`. Generator: `robot-cad/design_D.py` (run it to regenerate every number, table and drawing).
Labels: [STEP] measured on Bot_Assembly_Full_Mounted.step; [SUPPLIER] value from supplier tables found on the web, which vary by seller; [DATASHEET] typical value from memory, verify; [ASSUMED] my provisional value; [CALC] hand calculation. No FEA was run.

## 0. What changed in rev 2
1. Motors: 4 x TT replaced by 4 x JGB37-520, 12 V, with Hall encoder (details in section 4).
2. Thermal camera dropped (Ajay's decision). It was never in the CAD or in my mass table. The BOM sheet still has the MLX90640 row and the Phase 1 deck mentions it: remove both. Night vision becomes the low-light RGB camera plan (software enhancement), as discussed on 22 Nov.
3. The 6 V XL4015 buck is no longer needed (the 12 V motors run from the 3S pack, 9..12.6 V, straight into the TB6612 VM pin). Its tray and 2 plate holes are removed; the 5 V buck stays.
4. Slot width, saddle/cap size and saddle bolt positions change for the round 37 mm motor. Ballast becomes 42 x 83 x 34 mm = 0.93 kg (the larger motors leave less room beside the ballast).
5. Total mass 5.18 kg (was 4.65), worst static tip 24.5 deg (was 22.3): the heavier motors sit low and help stability.

## 1. A problem in the approved plan, and how I resolved it (please read)
The proposal said "raise the structure 14.8 mm with taller motor mounts". That does not work: a raised plate would cut through the motors, because the 68 mm wheel axle is only 34 mm above the floor. Resolution:
- The bottom plate underside is 23.66 mm above the floor (axle 10.34 mm above the plate underside). Requirement 20 mm: MET for the plate.
- The bottom plate gets four slots (S1 to S4, 33.5 mm wide, open to the plate edge) so each motor sits through the plate. The plate is aluminium 5052, 3 mm.
- NEW with the 37 mm motor: the motor body hangs below the plate. Its lowest point is 15.5 mm above the floor, below the 20 mm target. It is protected by the wheel beside it for any obstacle across the path, but a rail or cable ridge running along the path, 26 to 82 mm from the centre line, could touch it. A 75 mm wheel would fix this (motor bottom 21 mm) and I would then redo the numbers. Your call, see decisions.
- Each motor is held by a printed saddle (below the motor axis) and a cap (above) that clamps it and carries the middle deck.

## 2. Datum and main dimensions (mm)
Origin: plate centre in plan; y = 0 at the UNDERSIDE of the bottom plate; x lateral (+ right), z forward (+ front). Floor at y = -23.66.
| Item | Value | Basis |
|---|---|---|
| Plates (all three) | 170 x 230, corner radius 8, 3 mm thick | design |
| Deck pitch | bottom 0..3, middle 41..44, upper 82..85 | [STEP] unchanged |
| Wheel | 68 dia x 27 wide, axle 10.34 above plate underside (34 above floor) | [STEP] |
| Wheelbase | 150 (axles z = +-75); was 118.3 | design |
| Wheel centres / outer edges | x = +-105.72 / +-119.22; overall width 238.4 | STEP + 10 |
| Wheel inner face to plate edge | 7.22 | design |
| Ground clearance | plate 23.66; motor bottom 15.5 | design |
| Motor envelope | dia 37 x 62 long, gearbox face at x = +-91, encoder end at x = +-29, axis y = 10.34 | [SUPPLIER] planning value, MEASURE the real motor |
| Motor slots S1..S4 | x from +-27 to the plate edge, width 33.5, centred z = +-75 | design |
| Saddle + cap footprint | x +-38..82, z axle +-29, y 3..41 | design |
| Ballast (steel) | 42 x 83 x 34 (x +-21, z 30..113, top y 37.0); gap to middle plate 4.0; 0.93 kg | design |
| Mast | Al tube 30 OD x 2 wall x 650, axis x 0, z -60, y 120..770 | design (CAD tube was 30 x 5) |
| Total height (pod top, shell concept) | about 904.2 | 21 Nov shell + 13.5 |
Middle and upper plates are now centred on x = 0 (the STEP had them 10 mm toward -x); parts on them move +10 in x.
Drawings: `D_plan_view_dimensions.png`, `D_side_view_dimensions.png`, `D_cg_diagram.png` (schematic, not CAD). 1:1 drilling templates (print at 100 %): `Chassis_Drilling_Template_1to1.pdf` (3 pages: bottom, middle, upper).

## 3. Materials (with reason)
| Part | Material | Reason |
|---|---|---|
| Bottom plate | Aluminium 5052-H32, 3 mm | slotted, carries ballast + battery; deflection 0.08 mm vs 1.79 mm in acrylic; countersunk screws; low CG |
| Middle and upper plates | cast acrylic 3 mm | light, cheap, laser cutting is common. Brittle at holes: nylon washers, no over-tightening |
| Motor saddle/cap, trays, mast clamps | PETG printed, 2 mm walls + about 25 % infill | printable; stresses tiny |
| Mast | Aluminium 6063-T6 tube 30 x 2 | stiff and light: 25.7 Hz first mode (PVC would be about 7.3 Hz) |
| Ballast | mild steel plate | dense and cheap; M4 tapped |
| Fasteners | stainless A2 M2.5/M3/M4/M5, countersunk ISO 10642 under the plate, nylock nuts, thread-locker on the mast clamp | vibration |

## 4. Motor selection (my choice, as you asked)
Choice: **4 x JGB37-520, 12 V, about 100-110 rpm no-load (gear ratio about 90:1), with 11 PPR Hall encoder, 6 mm D shaft.** 4WD kept.
Why:
- Torque. Turning a 4-wheel skid-steer robot in place needs about 2.7 / 3.78 / 4.86 kg.cm per motor at friction coefficients 0.5 / 0.7 / 0.9 [CALC]. The TT motor gives 0.35 rated, so it can never turn this robot. A 25 mm gearmotor (JGA25-370, about 4 kg.cm stall) also falls short; the 37 mm size gives about 3 kg.cm rated and 5 to 12 kg.cm stall depending on the seller.
- Current. At rated load one motor draws about 0.65 A, below the TB6612 limit of 1.2 A per channel (3.2 A peak), so your two TB6612 boards stay. Stall current is about 1.2 to 2.4 A: add a current limit or stall timeout in the firmware, never hold a stall.
- Speed: 0.3 m/s under load (0.39 m/s unloaded) with the 68 mm wheel. Slow but right for a ward robot and for Nav2 at 0.5 m/s2.
- Encoders come built in: needed for odometry in ROS 2 (about 1000 counts per wheel turn on the A channel alone).
- Power: 12 V straight from the 3S pack, so the 6 V buck is removed (less weight, fewer parts). All four motors at rated load: about 2.6 A.
**Buying rule (important):** seller tables for JGB37-520 disagree (stall torque for similar rpm ranges from 4.8 to 12 kg.cm). Buy only a listing that shows, at 12 V: no-load 100-110 rpm, rated torque at least 3 kg.cm, stall at least 10 kg.cm, stall current at most 2.5 A. If the listing shows a stall under 6 kg.cm, the robot will not pivot on high-friction floors.
Not yet checked: real motor length with encoder (I planned 62 mm, slot allows up to 64), wheel hub (the CAD wheel needs a 6 mm D-shaft hub or coupler; the TT wheel hub does not fit), Nano interrupt pins for 4 encoders (8 signals; use pin-change interrupts or move the encoders to the Pi).
Alternatives I rejected: JGA25-370 (too little torque); Pololu 25D HP 12 V 75:1 (22 kg.cm stall, but 5 A stall, imported, costly); TT motors (cannot pivot).

## 5. Mass, CG, tipping (config D rev 2) [SUPPLIER/DATASHEET/ASSUMED masses]
Total 5.18 kg; CG x 0.0, z 1.9, height 160.1 mm above floor.
| Direction | Static tip angle | Tipping acceleration |
|---|---|---|
| Forward | 24.5 deg | 4.48 m/s2 |
| Rearward | 25.7 deg | 4.71 m/s2 |
| Lateral | 36.7 deg | 7.3 m/s2 |
Targets >= 20 deg and >= 3 m/s2: MET. Operating limits for software: acceleration <= 0.5 m/s2, ramps <= 5 deg.
Sensitivity (mass kg, worst static tip deg): nominal [5.18, 24.5]; no ballast [4.25, 18.4] (fails); ballast 0.5 kg [4.75, 22.5]; motors 170 g [5.23, 24.7]; CAD 30x5 mast [5.42, 23.1]; shell +30 % [5.61, 24.0]; head +50 % [5.24, 23.8]. Ballast is still essential; the margin to 20 deg is now about 4 deg. Weigh the real parts and re-run the script. Full table: `mass_table.csv`.

## 6. Motor mounting concept [needs CAD verification in Stage 5]
- Saddle: printed block on the plate top (y 3 to the motor axis at 10.34) that cradles the motor sides, fixed by 4 x M3x10 countersunk screws from the underside (B9..B24, at x +-45 and +-75, z axle +-24.75) into heat-set M3 inserts.
- Cap: printed block from the axis to y 41 with a 37.4 mm bore, clamped to the saddle by 2 x M3x30 from the top (heads recessed). The middle plate rests on the caps.
- The motor's lowest 8.2 mm hangs through the slot. The motor face has six M3 holes on a 31 mm circle, which I do not use; confirm with the real motor whether a face bracket is needed too.
- Pockets in the cap tops where middle-plate fasteners land on a cap: nuts of M1 and M2 (TB6612 #1 tray) and the screw heads of the four spacer holes at x +-65.

## 7. Hole tables (datum above; CSV: `hole_table.csv`)
Counts: bottom 24 holes + 4 slots, middle 24, upper 17, mast-top 3 (reference).
### 7.1 Bottom plate (Al 5052, 3 mm)
Slots S1..S4: 33.5 wide, from x = +-27 to the edge (x = +-85), centred z = +-75, inner end full radius.
| ID | x | z | Dia mm | Type | Fastener | Purpose | Note |
|---|---|---|---|---|---|---|---|
| B1 | -35.65 | -20.0 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x25 CSK ISO 10642 + M3 nylock in holder post | battery holder | nut captured in printed post pocket |
| B2 | -35.65 | 20.0 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x25 CSK ISO 10642 + M3 nylock in holder post | battery holder | nut captured in printed post pocket |
| B3 | 35.65 | -20.0 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x25 CSK ISO 10642 + M3 nylock in holder post | battery holder | nut captured in printed post pocket |
| B4 | 35.65 | 20.0 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x25 CSK ISO 10642 + M3 nylock in holder post | battery holder | nut captured in printed post pocket |
| B5 | -14.0 | 45.0 | 4.5 | countersunk through (head 8.4, 90 deg) from underside | M4x10 CSK ISO 10642 into tapped M4 steel ballast | ballast block | 7 mm thread engagement |
| B6 | -14.0 | 101.0 | 4.5 | countersunk through (head 8.4, 90 deg) from underside | M4x10 CSK ISO 10642 into tapped M4 steel ballast | ballast block | 7 mm thread engagement |
| B7 | 14.0 | 45.0 | 4.5 | countersunk through (head 8.4, 90 deg) from underside | M4x10 CSK ISO 10642 into tapped M4 steel ballast | ballast block | 7 mm thread engagement |
| B8 | 14.0 | 101.0 | 4.5 | countersunk through (head 8.4, 90 deg) from underside | M4x10 CSK ISO 10642 into tapped M4 steel ballast | ballast block | 7 mm thread engagement |
| B9 | -45.0 | -99.75 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle rear-left |  |
| B10 | -45.0 | -50.25 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle rear-left |  |
| B11 | -75.0 | -99.75 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle rear-left |  |
| B12 | -75.0 | -50.25 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle rear-left |  |
| B13 | -45.0 | 50.25 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle front-left |  |
| B14 | -45.0 | 99.75 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle front-left |  |
| B15 | -75.0 | 50.25 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle front-left |  |
| B16 | -75.0 | 99.75 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle front-left |  |
| B17 | 45.0 | -99.75 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle rear-right |  |
| B18 | 45.0 | -50.25 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle rear-right |  |
| B19 | 75.0 | -99.75 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle rear-right |  |
| B20 | 75.0 | -50.25 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle rear-right |  |
| B21 | 45.0 | 50.25 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle front-right |  |
| B22 | 45.0 | 99.75 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle front-right |  |
| B23 | 75.0 | 50.25 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle front-right |  |
| B24 | 75.0 | 99.75 | 3.4 | countersunk through (head 6.5, 90 deg) from underside | M3x10 CSK into M3 heat-set insert in motor saddle | motor saddle front-right |  |

### 7.2 Middle plate (acrylic 3 mm)
| ID | x | z | Dia mm | Type | Fastener | Purpose | Note |
|---|---|---|---|---|---|---|---|
| M1 | -69.55 | -66.0 | 3.4 | through | M3x9 pan head from top + M3 nut under plate | TB6612 #1 tray | NUT POCKET needed in the motor cap below (3.2 mm deep) |
| M2 | -69.55 | -58.0 | 3.4 | through | M3x9 pan head from top + M3 nut under plate | TB6612 #1 tray | NUT POCKET needed in the motor cap below (3.2 mm deep) |
| M3 | -8.05 | -66.0 | 3.4 | through | M3x9 pan head from top + M3 nut under plate | TB6612 #2 tray |  |
| M4 | -8.05 | -58.0 | 3.4 | through | M3x9 pan head from top + M3 nut under plate | TB6612 #2 tray |  |
| M5 | -69.2 | -42.0 | 3.4 | through | M3x9 pan head from top + M3 nut under plate | XL4015 5V tray |  |
| M6 | -69.2 | -26.0 | 3.4 | through | M3x9 pan head from top + M3 nut under plate | XL4015 5V tray |  |
| M7 | -52.0 | 4.25 | 3.4 | through | M3x9 pan head from top + M3 nut under plate | Nano tray |  |
| M8 | -28.0 | 4.25 | 3.4 | through | M3x9 pan head from top + M3 nut under plate | Nano tray |  |
| M9 | -7.0 | 3.2 | 3.4 | through | M3x9 pan head from top + M3 nut under plate | IMU tray |  |
| M10 | 3.0 | 3.2 | 3.4 | through | M3x9 pan head from top + M3 nut under plate | IMU tray |  |
| M13 | -59.0 | 107.0 | 3.4 | through | M3x8 pan head from top + M3 nut under plate | HC-SR04 bracket (z +15 vs old to stay at the front edge) |  |
| M14 | -5.0 | 107.0 | 3.4 | through | M3x8 pan head from top + M3 nut under plate | HC-SR04 bracket (z +15 vs old to stay at the front edge) |  |
| M15 | 5.0 | 107.0 | 3.4 | through | M3x8 pan head from top + M3 nut under plate | HC-SR04 bracket (z +15 vs old to stay at the front edge) |  |
| M16 | 59.0 | 107.0 | 3.4 | through | M3x8 pan head from top + M3 nut under plate | HC-SR04 bracket (z +15 vs old to stay at the front edge) |  |
| M17 | -39.0 | 16.5 | 2.7 | through | M2.5x6 hex standoff, screwed from underside with M2.5x6 pan head | Raspberry Pi 4 (58 x 49 pattern, board centred x 0, z 41) | Pi pattern from the Raspberry Pi mechanical drawing: verify with the real board |
| M18 | -39.0 | 65.5 | 2.7 | through | M2.5x6 hex standoff, screwed from underside with M2.5x6 pan head | Raspberry Pi 4 (58 x 49 pattern, board centred x 0, z 41) | Pi pattern from the Raspberry Pi mechanical drawing: verify with the real board |
| M19 | 19.0 | 16.5 | 2.7 | through | M2.5x6 hex standoff, screwed from underside with M2.5x6 pan head | Raspberry Pi 4 (58 x 49 pattern, board centred x 0, z 41) | Pi pattern from the Raspberry Pi mechanical drawing: verify with the real board |
| M20 | 19.0 | 65.5 | 2.7 | through | M2.5x6 hex standoff, screwed from underside with M2.5x6 pan head | Raspberry Pi 4 (58 x 49 pattern, board centred x 0, z 41) | Pi pattern from the Raspberry Pi mechanical drawing: verify with the real board |
| M21 | -65.0 | -80.0 | 5.5 | through | M5x10 low-head screw from underside into hex standoff | hex standoff 10 AF x 38 (to upper plate) | head pocket in the motor cap below |
| M22 | -65.0 | 80.0 | 5.5 | through | M5x10 low-head screw from underside into hex standoff | hex standoff 10 AF x 38 (to upper plate) | head pocket in the motor cap below |
| M23 | 0.0 | -80.0 | 5.5 | through | M5x10 low-head screw from underside into hex standoff | hex standoff 10 AF x 38 (to upper plate) |  |
| M24 | 0.0 | 80.0 | 5.5 | through | M5x10 low-head screw from underside into hex standoff | hex standoff 10 AF x 38 (to upper plate) | under it the ballast top is 4 mm below the plate: use a 3 mm low-head screw (DIN 7984), about 1 mm spare |
| M25 | 65.0 | -80.0 | 5.5 | through | M5x10 low-head screw from underside into hex standoff | hex standoff 10 AF x 38 (to upper plate) | head pocket in the motor cap below |
| M26 | 65.0 | 80.0 | 5.5 | through | M5x10 low-head screw from underside into hex standoff | hex standoff 10 AF x 38 (to upper plate) | head pocket in the motor cap below |

### 7.3 Upper plate (acrylic 3 mm)
| ID | x | z | Dia mm | Type | Fastener | Purpose | Note |
|---|---|---|---|---|---|---|---|
| U1 | -65.0 | -80.0 | 5.5 | through | M5x10 screw from top into hex standoff | hex standoff top |  |
| U2 | -65.0 | 80.0 | 5.5 | through | M5x10 screw from top into hex standoff | hex standoff top |  |
| U3 | 0.0 | -80.0 | 5.5 | through | M5x10 screw from top into hex standoff | hex standoff top |  |
| U4 | 0.0 | 80.0 | 5.5 | through | M5x10 screw from top into hex standoff | hex standoff top |  |
| U5 | 65.0 | -80.0 | 5.5 | through | M5x10 screw from top into hex standoff | hex standoff top |  |
| U6 | 65.0 | 80.0 | 5.5 | through | M5x10 screw from top into hex standoff | hex standoff top |  |
| U7 | 60.0 | 40.0 | 21x15 | cutout 21 x 15 | KCD1 rocker snap-in | master switch | rectangular cutout, 0.5 mm corner radius |
| U8 | -60.0 | 62.0 | 8.2 | through | 5 mm LED chrome barrel + lock nut | status LED |  |
| U9 | -60.0 | 48.0 | 8.2 | through | 5 mm LED chrome barrel + lock nut | status LED |  |
| U10 | -60.0 | 34.0 | 8.2 | through | 5 mm LED chrome barrel + lock nut | status LED |  |
| U11 | -50.8 | 85.0 | 1.4 | through | buzzer pins + hot-glue ring | buzzer |  |
| U12 | -43.2 | 85.0 | 1.4 | through | buzzer pins + hot-glue ring | buzzer |  |
| U13 | -55.0 | -90.0 | 4.5 | through | M4x12 pan head from underside into heat-set insert in mast base clamp | mast base clamp (bending moment) |  |
| U14 | -55.0 | -30.0 | 4.5 | through | M4x12 pan head from underside into heat-set insert in mast base clamp | mast base clamp (bending moment) |  |
| U15 | 55.0 | -90.0 | 4.5 | through | M4x12 pan head from underside into heat-set insert in mast base clamp | mast base clamp (bending moment) |  |
| U16 | 55.0 | -30.0 | 4.5 | through | M4x12 pan head from underside into heat-set insert in mast base clamp | mast base clamp (bending moment) |  |
| U17 | 0.0 | -60.0 | 20.0 | through | cable grommet | wiring up the hollow mast | matching bore in clamp |

### 7.4 Mast-top clamp (reference)
| ID | x | z | Dia mm | Type | Fastener | Purpose | Note |
|---|---|---|---|---|---|---|---|
| T1 | 59.0 | -60.0 | 16.4 | through | e-stop threaded stem + ring nut | emergency stop | as modelled (+10 in x) |
| T2 | -21.5 | -60.0 | 3.0 | tapped M3 (3.0 core) | M3x7.5 CSK into cradle | pan-servo cradle | as modelled (+10 in x) |
| T3 | 21.5 | -60.0 | 3.0 | tapped M3 (3.0 core) | M3x7.5 CSK into cradle | pan-servo cradle | as modelled (+10 in x) |

Not yet defined (need real data, I will not guess): YDLIDAR X4 mounting holes, spacer thread size (assumed M5), Pi hole pattern (standard 58 x 49, confirm on the board), motor face holes (above).

## 8. Calculations [CALC]
| Check | Result | Margin |
|---|---|---|
| Mast first mode (30 x 2 Al, 0.43 kg at the tip) | 25.7 Hz | well above wheel-excited vibration |
| Mast tube stress, 0.5 m/s stopped in 20 mm | 2.1 MPa vs 170 | 82.7x |
| Mast clamp screws (M4 x4) | 10.8 N each vs 4917 N | 456x |
| Ballast screws (M4 x4, 3 g shock) | 6.8 N each; 7 mm engagement vs 6 mm needed | 884x shear |
| Bottom plate central strip, ballast + battery at 3 g | 10.2 MPa vs 160; 0.08 mm | 15.7x |
| Same strip in acrylic | 1.79 mm | too floppy |
| Caps under all mass above the middle deck (2.67 kg) | 0.006 MPa vs PETG about 40 | very large |
Stresses are low; stiffness and printing drive the design. The slotted plate is connected front-to-back only by the central strip (54 mm wide) plus the caps and decks: check twist stiffness on a real part. NOT done: FEA, vibration test, fatigue, printed-part creep.
### Drive check [CALC, supplier motor numbers]
| Case | Torque per motor | vs motor |
|---|---|---|
| Flat, 0.03 rolling resistance | 0.13 kg.cm | far below 3 rated |
| 2 deg slope | 0.29 kg.cm | OK |
| 5 deg ramp | 0.52 kg.cm | OK |
| Pivot in place, mu 0.5 / 0.7 / 0.9 | 2.7 / 3.78 / 4.86 kg.cm | above the 3 kg.cm rated figure at 0.7 (about 0.8 A, fine in short turns), at the stall limit of a weak motor at 0.9: use arc turns or a soft-turn rule in software |
The pivot estimate assumes equal wheel loading and a single friction coefficient; test on the real floor.

## 9. Assumptions and differences from the CAD
1. Masses: electronics from typical datasheets; motors 158 g [SUPPLIER]; wheels and couplers, saddles, trays assumed; shell scaled from 1.28 to 1.44 kg for the bigger footprint (the shell must be redrawn for 170 x 230).
2. HC-SR04 sensors move 15 mm forward; Pi now on 4 x M2.5 standoffs; spacers get M5 screws (none in the CAD before).
3. Ballast head clearance under the middle plate is 4 mm: use low-head screws (the M5 at (0, +80) has about 1 mm spare).
4. LiDAR has no fasteners in the CAD; holes left out until the real pattern is known.
5. Real parts will change the tip numbers by a few degrees.

## 10. Decisions needed from Ajay before Stage 5
1. Approve the dimensions, hole layout, slot + saddle/cap mounting and the JGB37-520 choice (with the buying rule in section 4).
2. Wheels: keep 68 mm (motor bottom 15.5 mm above the floor) or go to 75 mm (motor bottom about 21 mm; changes the axle height, plate clearance and numbers). My suggestion: 75 mm if you can find a wheel with a 6 mm hub; otherwise keep 68.
3. Confirm the materials: Al 5052 bottom plate, 3 mm acrylic mid/top plates, Al 30 x 2 mast tube.
4. Update the BOM sheet and slides for the thermal camera removal (I can do it if you upload the BOM file).

## 11. What Stage 5 will deliver (after approval)
Parametric CadQuery generator, per-part STEP files and a full STEP assembly with fasteners, collision and clearance checks, STL, exploded view, BOM, then ROS 2 Jazzy URDF/Xacro from the same parameters. Limits: no native .f3d, no FEA unless a solver installs, Gazebo/RViz runs happen on your laptop with exact commands.
