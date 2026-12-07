# Relay-style outer design + ₹50k BOM (21-22 Nov 2026)

## Design (21 Nov)
- Inner design (chassis, plates, wheels, lidar, e-stop) unchanged. Mast shortened 800 → 650 mm (tube y 120..770, top clamp plate underside y 785).
- TOTAL HEIGHT about 890 mm (0.89 m) floor to top of the camera pod (shell bbox ymax 880.5 mm above the bottom-plate underside + 10.2 mm ground clearance). Lid top about 98 mm, tower/head plate about 803 mm, pod top about 891 mm. Original 800 mm mast version would be about 1.04 m. If too tall: the pod adds about 90 mm; a 550 mm mast would give about 0.79 m and better stability.
- Outer shell inspired by the Savioke Relay photo: silver skirt + lid over the chassis (x ±120, z ±108), teal LED ring, dark bumper band, hourglass tower (about 160 wide at base, 84 at waist, 176 at head), 7 inch display window in the head, camera pod on top (pan/tilt servos inside, front window).
- Checked: no solid collisions (static, plus pod pan sweep -90..90). Concept shell, not a manufacturing drawing.
- Shell is about 1.28 kg printed at 100% walls (PETG). Tower hides about 85 degrees of the rear lidar scan: mask it in software. Camera-window tilt limited to about ±25 degrees.
- Files: Relay_Style_Shell.step (shell only, same frame as the chassis STEP, not merged into the full assembly), robot_relay_style.png (design sheet). Scripts (layout3.py, mounts3.py, shell2.py, check4.py, check5.py, render6.py, raster2.py, sheet.py) were in the cloud workspace /home/claude/robot and are NOT saved in the project; they may need to be rebuilt.

## Budget (BOM sheet: "Patient Robot BOM (₹50k budget, Relay-style build)", https://claude.ai/artifact/MoC5AMGZqxrQDagYgLkhwS; tabs Summary and BOM)
- Core parts ₹45,058 (print service included). Optional 7 inch display ₹4,300. Contingency 10% on core ₹4,506.
- Total with print service ₹53,864, which is ₹3,864 over. Without the display it is ₹49,564.
- Printing the shell yourself (own printer or college lab, 2 spools PETG ₹2,500): total with display ₹43,909, headroom ₹6,091.
- Groups (₹): Compute & sensing 24,509 (Pi 4 5,500; YDLIDAR X4 10,500; webcam 2,000; MLX90640 thermal 4,589; microSD 450; Pi fan 360; Nano 300; MPU6050 200; 2 HC-SR04 150; 2 MG90S 460), Drive 1,050, Power 3,499, Safety & UI 4,950 (+ display 4,300), Structure 3,000, Printing 11,550, Finish 800.
- Prices are Nov 2026 search snapshots (GST/shipping vary). Rows marked "My estimate" need a quote. Not priced: micro-HDMI cable, USB cable, bench supply/power bank, spares, stronger motors, tools.
- Risks: TT motors are borderline for this mass; tipping risk with a tall tower (thin walls, light tube).

## Night vision decision (22 Nov, OPEN)
- Ajay asked if night vision can be done with no IR camera "instead of thermal". Answered yes: drop the MLX90640 thermal camera (₹4,589) and use the RGB camera with software low-light enhancement (long exposure, 8-16 frame averaging, gamma/CLAHE, Zero-DCE++, train the posture detector on darkened/enhanced images). Total with print service + display + 10% contingency would fall to about ₹48,800 (under budget).
- Reason it works: vitals come from reading the self-lit bedside monitor, so only sleeping-position detection really needs enhancement. Limits: works at dim ward night-light levels, not pitch black; loses thermal skin temperature and breathing bonus; the Phase 1 deck lists a thermal camera, so slides must change to "low-light RGB". A better low-light camera matters more than the thermal one.
- NOT yet applied: Ajay did not confirm; the BOM sheet still contains the thermal row (offered to remove it and update totals). Ask him before changing.
