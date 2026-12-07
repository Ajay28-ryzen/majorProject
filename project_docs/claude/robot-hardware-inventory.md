# Robot hardware: what the Fusion 360 design contains, what was added, what is still missing

Last updated 20 Nov 2026 (after the physical-mounting pass). Source of truth for geometry: Ajay's exported STEP of Bot_Assembly (182 solids). CORRECTION made earlier: my first readings came from the Autodesk web viewer and the wheel size was wrong there (see Wheels). Always prefer the exported STEP.

Coordinates in the exported STEP: mm, Y vertical, underside of the bottom plate is y = 0, the floor is y = -10.2, robot front is +Z (lidar side), mast at the rear (-Z).

## Original design (measured from the exported STEP)
- Decks: three plates 150 x 200 x 3 mm. Bottom plate_1 (x +-75, y 0..3), middle plate_2:1 (y 41..44), upper plate_2:2 (y 82..85); middle and upper plates are x -85..65 (shifted 10 mm in -x). Gap between decks 38 mm. Middle deck rests on the 4 motor mounts (blocks x -74..-23 / 23..74, z +-(40..78), y 3..41); upper deck on 6 hex spacers (about 11.6 mm across, at x -75, -10, 55 and z +-80).
- Drive: 4 TT motors (centres z = +-59, 70 mm long, inner end |x| = 15.9), 4 mounts, 4 hex couplers, 4 wheels.
- WHEELS: 68 mm diameter (tread included) x 27 mm wide. Axle height above floor = 34 mm.
- GROUND CLEARANCE: the bottom plate is only 10.2 mm above the floor. Door thresholds, floor mats, cable covers and lift gaps can catch it. Consider larger wheels or raising the plates before fabrication.
- Raspberry Pi 4 on the middle deck, front half (x -56.5..32.5, z 10.6..69).
- YDLIDAR X4 on the upper deck, front half (x -44.5..26.5, z 1.2..102.7, 59 mm tall, top at y 143.8).
- Mast: base clamp on the upper deck (y 85..120, z -100..-20), rod 30 mm diameter, 800 mm long at (x -10, z -60), top plate 150 x 80 (y 935..940, Clamp:2), 0.95 m above the floor.

## Added parts, DETAILED version (19 Nov) - 22 modules / 369 solids
Each module is a named sub-assembly "NEW - <module>" made of coloured sub-parts (PCB, chips, headers, connectors, caps, coils, transducer cans, horns, screws, etc.).
IMPORTANT HONESTY NOTE: these are hand-built from datasheet dimensions (MG90S, HC-SR04, Nano, XL4015, TB6612 module, GY-521, 18650, KCD1 etc.), NOT manufacturer CAD. Access to the Adafruit CAD repo via add_repo was denied, and the shell has no general internet, so vendor STEP files could not be fetched. If exact vendor models are wanted, Ajay can download official STEP files and upload them, or grant repo access.
- Bottom deck (y 3..): battery holder + 3 cells (x -60.5..38.5, z -30..30), BMS above it.
- Middle deck rear half: 2 x TB6612 (z about -62), 2 x XL4015 buck (5 V at x -50, 6 V at x 10; z -48..-22), Arduino Nano (x -73..-28), MPU6050 IMU.
- Middle deck front edge: 2 x HC-SR04 on printed brackets.
- Upper deck: KCD1 rocker switch (x 50, z 40), buzzer, 3 LEDs (red/yellow/green, x -70, z 62/48/34).
- Mast top: pan servo MG90S, U-bracket, tilt servo + horn, pivot screw, USB 1080p camera board (about 1.0 m above floor), mini e-stop (30 mm head, x 49, z -60).

## PHYSICAL MOUNTING pass (20 Nov) - file Bot_Assembly_Full_Mounted.step
630 solids = 182 original + 448 new. Plates are replaced by drilled copies (Plate_1:1, Plate_2:1, Plate_2:2, Clamp:2 top plate); the other 178 original solids are verified unchanged (volume within 0.1 percent, position within 0.05 mm). Ajay's own file is untouched.
HONESTY NOTE: hole patterns, lugs, trays and cradle are MY proposed mounting. Real modules from Indian stores often have no standard holes (Nano, TB6612 boards, MG90S have none or vary), so printed trays/lugs are used. Hardware sizes are standard metric, not vendor CAD.

How each part is fixed (all printed parts = PLA/PETG, about 2.4-3 mm):
- Battery holder: 4 x M3x26 screws down through the holder and the bottom plate, nuts under the plate. Holes: 4 x 3.4 mm at x +-35.65, z +-20 (bottom plate). BMS: 4 double-sided foam pads on the holder ribs.
- Middle-deck boards (TB6612 x2, XL4015 x2, Nano, IMU): each sits in a printed tray (end walls, one snap lip, centre pad that supports the PCB at y 47, relief pockets for pin tails) held by 2 x M3x9 screws + nuts through lugs; 12 holes of 3.4 mm in the middle plate. Lug sides were chosen so nuts miss the motor mount blocks underneath: TB6612 #1 -x side (hole x -79.5), TB6612 #2 +x side, XL4015 5V -x side, XL4015 6V +x side at z -35/-27, Nano and IMU +z side.
- HC-SR04 x2: bracket gets side wings, 2 x M3x8 + nuts each at x = sensor centre +-27, z 92 (4 holes in the middle plate; z 92 keeps nuts clear of the motor blocks and screw heads clear of the sensor clips).
- Upper deck: switch snaps into a 21 x 15 mm cutout (x 50, z 40) with retaining lugs; 3 LEDs in 8.2 mm holes with chrome barrel + lock nut (x -70, z 62/48/34); buzzer MOVED to x -57, z 85 (the old spot hit a hex spacer): 2 pins through 1.4 mm holes + hot-glue ring.
- Mast top plate: e-stop threaded stem through a 16.4 mm hole with ring nut; pan servo on a printed cradle (48 x 18 x 3 base, 2 posts under the servo flange, wire slot for the cable) fixed by 2 x M3x7.5 countersunk screws into 3.0 mm tapped holes at (-31.5, -60) and (11.5, -60), flange fixed by 2 x M2x8; head is lifted 3 mm by the cradle (HL = 3).
- Pan-tilt head: bracket base fixed to the pan horn by 1 x M2.5x6 screw (bracket and shaft bored); tilt servo flange screwed (2 x M2x7) to two printed lugs that are part of the left bracket arm (print the arm with the lugs); camera PCB held by a printed left clamp (2 x M2x8) and a right pivot block; pivot screw corrected so it spans the right arm into the block.

### Checks run (all pass on the final file)
- No collision between any new solid and any original solid (using the drilled plates).
- No collision between new modules.
- Pan -90..+90 deg and tilt -60..+60 deg sweep with the new head hardware: no collision.
- Problems found and fixed while checking: buzzer pin hit a hex spacer; hole nuts hit the motor blocks (lug sides/positions changed); HC-SR04 screw heads hit the sensor clip; tray lip hit the Nano ICSP header; servo cable and tilt lugs overlapped (wire slot, lug position).

### Still NOT modelled
Wires, fuse, connectors beyond headers, wheel encoders, Pi heatsink + fan (recommended), 3D-printed cover, thermal camera (in the Phase 1 deck, not in CAD), USB camera cable routing (USB chosen because a CSI ribbon is too long for the 0.8 m mast), washers, thread detail. Middle plate: 3-4 of my 16 holes coincide with existing holes in the plate (volume removed was lower than expected); not a problem but check on the real plate.

## Risks to check early
- Ground clearance 10.2 mm.
- Tall mast on a small 4WD base: tipping, wobble, camera shake. Battery is low on purpose. Stability was not calculated.
- TT motors are weak for 4-wheel skid steering with a mast, battery and lidar. Test turning on the real floor before more building.
- The mast rod blocks a narrow slice of the lidar scan behind the robot: mask it in software.
- When the STEP is opened in Fusion it may open lying down (Z-up document); that is only the view orientation (Ajay already uprighted it).
- Printed trays, lugs and cradle are untested designs: print one and test-fit before printing all.

## Scripts (in project folder claude/robot-cad/)
modules.py (part builders), layout2.py (placement, HL = 3), mounts.py (hardware, trays, plate-hole cutters), check3.py (collision + sweep), merge3.py (STEP writer with drilled plates), render3.py (previews).

## Open next steps (Ajay has not chosen)
ROS 2 Jazzy + Gazebo Harmonic simulation using these exact dimensions, or a costed shopping list for Indian stores; optional high-res Fusion renders for the presentation.
