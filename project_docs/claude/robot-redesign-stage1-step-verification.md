# Stage 1 verification against Bot_Assembly_Full_Mounted.step (3 Dec 2026)

File checked: Bot_Assembly_Full_Mounted.step (86 MB) uploaded by Ajay 3 Dec 2026. Read with CadQuery/OCP; 275 leaf parts (630 solids). Tools saved with this doc: `inspect_step.py` (dumps every part with world-coordinate bounding box and volume), `parts.csv` (the dump), `stability2.py` (stability estimate using the measured volumes). This note updates `robot-redesign-stage1-2-proposal.md` section 3; where numbers differ, THIS note is newer.

## Confirmed by the STEP (measured, not assumed)
- Wheels: rubber diameter 68.0 mm, 27 mm wide; wheel-rubber centre z = +-59.15 (wheelbase 118.3 mm); wheel centre |x| = 95.7; OUTER tyre edge |x| = 109.22 (overall width 218.4 mm). My image-based estimate of 109 mm was right. The wheel parts are NAMED "65mm_wheel" but modelled at 68 mm: check the real wheel diameter when buying (65 mm would drop the axle by 1.5 mm).
- Overall extents: x +-109.2, z -100..102.7 (lidar front), y -10.2 (floor) to 1019.0 (top of the pan-tilt head) = 1.03 m total height with the 800 mm mast.
- Plates 150 x 200 x 3 (bottom x +-75; middle and upper x -85..65), drilled volumes 82.4, 85.6, 84.5 cm3.
- Mast: Rod is a HOLLOW TUBE, 30 mm outer, 20 mm inner (5 mm wall), 800 mm long, y 120..920 (volume 314.2 cm3). My earlier assumption of a 2 mm wall was wrong: the CAD tube is 2.2x heavier per mm. Real tube may differ; confirm what you will buy.
- Mast clamps: base clamp (y 85..120) and top clamp (y 905..940) are 35 mm tall shaped blocks, 78.6 and 77.5 cm3, not thin plates as I had assumed.
- Motor mount blocks: 25.6 cm3 each, x 23..74 / z 40..78 / y 3..41.
- Material is NOT stored in the STEP, so plate, clamp, mast and mount masses depend on what you choose.

## New finding: real lowest point is 7.2 mm above the floor, not 10.2
Under the bottom plate there are screw ends and nuts of the battery holder (y -3.0 and y -2.4, over x +-38.8, z +-22.8). The lowest non-wheel point is therefore 7.24 mm above the floor (floor at y -10.24). Fix in the redesign: nuts and screw heads of anything under the bottom plate must be countersunk, recessed, or moved above the plate.

## Updated stability estimate (STEP geometry and volumes; electronics masses still datasheet/assumed)
Two bounding material scenarios because the STEP has no materials: HEAVY = all aluminium; LIGHT = acrylic plates, 50% infill PETG printed clamps and mounts, PVC tube.

| Case | HEAVY: kg / static tip / tip accel | LIGHT: kg / static tip / tip accel |
|---|---|---|
| Current, 800 mast, no shell | 3.44 / 8.2 deg / 1.41 m/s2 | 2.11 / 11.1 deg / 1.92 m/s2 |
| Relay plan (650 mast + shell) | 4.56 / 9.1 deg / 1.57 | 3.31 / 10.3 deg / 1.79 |
| A: Relay + clearance 25 mm | 4.56 / 8.6 deg / 1.48 | 3.31 / 9.8 deg / 1.69 |
| F: A + axles +-75, track +10, mast 550, no ballast | 4.45 / 13.8 deg / 2.41 | 3.26 / 15.1 deg / 2.65 |
| D: A + axles +-75, track +10, 1 kg forward ballast, mast 650 | 5.56 / 17.8 deg / 3.15 | 4.31 / 21.2 deg / 3.81 |
| D2: D with 1.5 kg ballast | 6.06 / 20.4 deg / 3.65 | 4.81 / 22.2 deg / 4.01 |
Static tip and tip acceleration are for the worst direction (rearward, because the mast is at the rear). Lateral tipping is 21 to 33 deg in every case.

What changed versus the first estimate:
- The problem is confirmed and slightly worse in the heavy case: the unchanged robot tips rearward at 8 to 11 deg.
- With all-aluminium parts the robot weighs 4.6 kg before any ballast, and reaching the 20 deg target would need about 6 kg total, which the TT motors cannot realistically drive. Printed/acrylic parts (LIGHT) reach the target with 1 kg of ballast at 4.3 kg total.
- So material choice matters as much as geometry. Recommendation: LIGHT materials for plates, clamps and mounts; keep the tube thin-walled and light.

## Still assumed (replace with real weights)
TT motor 30 g, wheel 45 g, battery pack 186 g, Pi 61 g, lidar 189 g, boards and wiring, head 110 g, shell 1.28 kg split 50/50. Tipping numbers move several degrees with these, so treat every figure as an estimate until the parts are weighed.

## Decisions still needed (unchanged from the proposal, plus two new ones)
1. Approve targets and the configuration (D recommended; LIGHT materials).
2. Mast: the tube you will actually buy (the CAD has 30 x 20 mm, 5 mm wall) and its material.
3. Plate and clamp materials (acrylic, aluminium 5052, printed).
4. Keep TT motors or upgrade.
5. Keep or drop the thermal camera.
6. NEW: wheel size, 65 mm or 68 mm (the CAD says 65 in the name, 68 in the geometry).
7. NEW: OK to move all fasteners that stick out under the bottom plate to recessed or top-side mounting.
