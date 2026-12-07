PROJECT: COMPLETE ROBOT REDESIGN, MECHANICAL ENGINEERING, CAD MODELLING AND ROS 2 JAZZY SIMULATION
1. ROLE AND RESPONSIBILITIES

Act as a multidisciplinary robotics engineering team consisting of:

Senior Mechanical Design Engineer.
Robotics Hardware Integration Engineer.
CAD and Fusion 360 Design Specialist.
Structural Analysis and Stability Engineer.
Electrical and Electronics Integration Engineer.
ROS 2 Jazzy Simulation Engineer.
URDF/Xacro Robot Modelling Specialist.
Technical Documentation Engineer.

Your responsibility is to take the previously planned robot design as the primary reference and develop it into a mechanically complete, structurally sound, manufacturable, and simulation-ready robot.

Do not create an entirely different robot unless absolutely necessary. Preserve the original design concept, functionality, and intended components while improving its mechanical structure, stability, mounting arrangements, and overall engineering quality.

The final design must be detailed enough to proceed towards manufacturing after engineering validation.

2. PRIMARY OBJECTIVE

Redesign and finalize the existing robot with particular attention to:

Increasing ground clearance.
Improving stability and reducing the risk of tipping over.
Optimizing chassis dimensions.
Ensuring proper mounting of every component.
Providing dedicated screw holes, brackets, spacers, and mounting plates.
Ensuring that no component is loosely positioned or unsupported.
Preventing mechanical interference between components.
Making the design suitable for physical construction.
Creating an accurate digital representation for ROS 2 Jazzy simulation.

The design must be mechanically integrated rather than being a collection of components placed together visually.

Every component must have a clearly defined mounting location and attachment method.

3. EXISTING DESIGN REFERENCE

First, thoroughly inspect the previously planned robot design and all available reference materials.

Identify:

Existing chassis structure.
Number and type of wheels.
Motors and motor mounting positions.
Sensors.
Cameras.
LiDAR, if applicable.
Batteries.
Motor drivers.
Main computing board.
Microcontrollers.
Power distribution components.
Electronic enclosures.
Communication modules.
Any additional mechanical or electronic components.

Create a complete inventory of the existing design.

For every component, record:

Component name.
Quantity.
Manufacturer and model, if known.
Physical dimensions.
Weight.
Power requirements, where applicable.
Mounting requirements.
Position in the robot.
Function.
Connections with other components.

IMPORTANT:

Do not assume component dimensions or specifications.

If exact specifications are unavailable, identify the missing information and use clearly labelled provisional engineering assumptions. Do not represent estimated dimensions as manufacturer specifications.

Preserve the original robot's intended functionality.

4. CHASSIS REDESIGN AND GROUND CLEARANCE

Redesign the chassis to achieve improved ground clearance and mechanical stability.

4.1 Ground Clearance

Increase ground clearance without unnecessarily raising the centre of gravity.

Evaluate:

Chassis-to-ground distance.
Wheel diameter.
Wheel radius.
Motor mounting height.
Battery positioning.
Lowest protruding component.
Suspension or wheel mounting arrangement, if applicable.

Provide:

Original ground clearance.
Proposed ground clearance.
Final recommended ground clearance.
Engineering justification for the change.

Do not increase chassis height blindly.

The objective is to achieve sufficient obstacle clearance while maintaining a low centre of gravity.

4.2 Anti-Tipping Stability

Perform stability calculations considering:

Total robot mass.
Centre of gravity.
Wheelbase.
Track width.
Chassis dimensions.
Battery location.
Sensor mounting height.
Payload distribution.
Static tipping angle.
Dynamic acceleration and braking effects.

Calculate the approximate tipping margin in both longitudinal and lateral directions.

Recommend a suitable safety margin based on the robot's intended operating environment.

Include a centre-of-gravity diagram.

Clearly identify the safest mounting location for heavy components.

The battery and other heavy components should generally be positioned as low as practical, provided that ground clearance and serviceability are maintained.

4.3 Chassis Dimensions

Provide a complete dimensioned chassis design, including:

Overall length.
Overall width.
Plate thickness.
Ground clearance.
Wheel mounting distances.
Motor mounting positions.
Component mounting zones.
Edge distances.
Hole diameters.
Hole spacing.
Corner radii.
Bracket dimensions.
Reinforcement locations.

All dimensions must be provided in millimetres.

Provide top, bottom, front, rear, and side views.

5. COMPLETE MECHANICAL MOUNTING DESIGN

This is one of the most important requirements.

Every component must be properly attached to the robot.

Do not leave components floating or simply positioned on the chassis.

Design appropriate:

Screw holes.
Threaded holes.
Through-holes.
Mounting brackets.
L-shaped brackets.
U-shaped brackets.
Standoffs.
Spacers.
Clamps.
Motor mounts.
Sensor holders.
Camera mounts.
Electronics mounting plates.
Battery retaining brackets.
Cable clamps.
Protective enclosures.

For each component, specify:

Component name.
Mounting location.
Number of mounting holes.
Hole diameter.
Hole coordinates.
Hole spacing.
Screw type.
Screw size.
Screw length.
Nut type.
Washer requirements.
Thread engagement.
Mounting bracket dimensions.
Material.
Installation orientation.

Use standard metric fasteners wherever practical.

Consider appropriate M2, M2.5, M3, M4, M5, and M6 fasteners according to actual loads and component requirements.

Do not select fasteners arbitrarily.

Check:

Screw strength.
Thread engagement.
Pull-out resistance.
Vibration loosening.
Mounting plate thickness.
Nut accessibility.
Tool accessibility.
Component removal and maintenance.

Use locking nuts, thread-locking methods, or other suitable retention arrangements where required.

6. DETAILED CHASSIS HOLE LAYOUT

Create a complete chassis drilling and machining drawing.

This drawing must identify every hole required for assembly.

Use a coordinate-based hole layout.

Define the chassis coordinate origin clearly, preferably at the geometric centre of the chassis or another explicitly documented datum.

For every hole, provide:

Hole ID	X Coordinate	Y Coordinate	Diameter	Quantity	Fastener	Purpose

Include:

Motor mounting holes.
Wheel assembly mounting holes.
Sensor mounting holes.
Camera mounting holes.
Battery mounting holes.
Electronics mounting holes.
Standoff holes.
Bracket mounting holes.
Enclosure mounting holes.
Cable management holes.
Access holes.

For each hole, specify whether it is:

Through-hole.
Tapped hole.
Counterbore.
Countersink.
Slot.
Clearance hole.

Include all necessary dimensions and tolerances.

Check that:

Holes do not overlap.
Holes do not weaken critical structural sections.
Fasteners are accessible.
Components do not collide.
Nuts and washers have sufficient clearance.
Mounting brackets can actually be installed.

Generate a separate drilling template that can be used for manufacturing.

7. COMPLETE ROBOT COMPONENT DESIGN

Create a complete mechanical design for every part used in the robot.

Do not skip small components.

Include, where applicable:

Main chassis.
Upper mounting plate.
Lower mounting plate.
Wheel assemblies.
Motor brackets.
Motor couplings.
Sensor brackets.
LiDAR mounting assembly.
Camera mounting assembly.
Battery holder.
Electronics enclosure.
Computing board mounting plate.
Microcontroller mounting plate.
Motor driver mounting arrangement.
Power distribution mounting arrangement.
Cable routing supports.
Protective covers.
Standoffs.
Spacers.
Fasteners.
Supporting brackets.
Any additional component required by the original robot.

For each manufactured mechanical part, provide:

Part name.
Part ID.
Function.
Material.
Length.
Width.
Height.
Thickness.
Hole dimensions.
Mounting details.
Manufacturing method.
Estimated weight.
Surface finish, if applicable.

For purchased components, provide actual manufacturer dimensions whenever available.

8. MATERIAL SELECTION

Select suitable materials based on structural requirements, weight, cost, and manufacturing feasibility.

Evaluate materials such as:

Aluminium 6061.
Aluminium 5052.
Mild steel.
Stainless steel.
Acrylic.
Polycarbonate.
PETG.
ABS.
Nylon.
Other suitable engineering materials.

For each component, justify the material selection.

Consider:

Structural strength.
Rigidity.
Weight.
Corrosion resistance.
Vibration resistance.
Manufacturability.
Cost.
Availability.

Do not use unnecessarily heavy materials.

Provide a material specification table.

9. COMPLETE CAD MODELLING – FUSION 360

Create the entire robot as a parametric CAD assembly.

The CAD model must be compatible with Autodesk Fusion 360.

Do not provide only a single combined mesh.

Create individual editable components.

9.1 Required CAD Files

Organize the files into separate folders:

ROBOT_DESIGN/

01_MAIN_CHASSIS/
    Main_Chassis.step
    Main_Chassis.stl
    Main_Chassis.f3d
    Chassis_Drawing.pdf

02_WHEEL_ASSEMBLY/
    Wheel_Left.step
    Wheel_Right.step
    Wheel_Assembly.step
    Wheel_Assembly.stl

03_MOTOR_MOUNTS/
    Motor_Mount_Left.step
    Motor_Mount_Right.step
    Motor_Mounts.step

04_SENSOR_MOUNTS/
    Lidar_Mount.step
    Camera_Mount.step
    Sensor_Brackets.step

05_BATTERY_ASSEMBLY/
    Battery_Holder.step
    Battery_Mount.step

06_ELECTRONICS_MOUNTING/
    Electronics_Plate.step
    Computing_Board_Mount.step
    Controller_Mount.step
    Driver_Mount.step

07_FASTENERS/
    Screws/
    Nuts/
    Washers/
    Standoffs/
    Spacers/

08_TOP_ASSEMBLY/
    Upper_Plate.step
    Upper_Supports.step

09_COMPLETE_ASSEMBLY/
    Complete_Robot.step
    Complete_Robot.stl
    Complete_Robot.f3d

10_TECHNICAL_DRAWINGS/
    Assembly_Drawing.pdf
    Exploded_View.pdf
    Chassis_Drilling_Template.pdf
    Dimensioned_Drawings.pdf

11_ROS2_SIMULATION/
    robot_description/
    robot.urdf.xacro/
    meshes/
    config/
    launch/


Use native Fusion 360 files wherever possible.

Use STEP files for editable neutral CAD interchange.

Use STL files for visualization and simulation where appropriate.

Ensure that all individual parts are correctly positioned in the final assembly.

9.2 Parametric Design

Use parameters for:

Chassis length.
Chassis width.
Plate thickness.
Ground clearance.
Wheel diameter.
Wheelbase.
Track width.
Mounting hole spacing.
Bracket dimensions.
Standoff heights.

Changing a primary parameter should update dependent components wherever practical.

10. EXPLODED VIEW AND ASSEMBLY INSTRUCTIONS

Generate a detailed exploded view of the complete robot.

The exploded view must show:

Every major component.
Every mounting bracket.
Every fastener.
Every spacer.
Every mounting plate.
Every electronic enclosure.

Assign part numbers and assembly identifiers.

Provide an assembly sequence explaining:

Which component is installed first.
Which screws are used.
Which brackets are installed.
Where spacers are required.
How the motors are fixed.
How the wheels are attached.
How the electronics are mounted.
How the sensors are installed.
How the upper assembly is secured.
How the complete assembly is inspected.

Include an itemized Bill of Materials (BOM).

The BOM must include:

Part ID	Component	Quantity	Material/Model	Dimensions	Fasteners	Purpose

Include all purchased and fabricated parts.

11. COMPONENT IMAGES AND VISUAL DOCUMENTATION

Generate individual visual representations of every designed component.

Required images:

Complete chassis.
Chassis with hole markings.
Wheel assembly.
Motor mounting bracket.
Battery mounting assembly.
Sensor brackets.
Camera mount.
LiDAR mount.
Electronics mounting arrangement.
Upper plate.
Individual supporting brackets.
Fastener arrangements.
Exploded robot assembly.
Final fully assembled robot.

For each image, include:

Part name.
Part ID.
Dimensions.
Mounting location.
Relevant hole positions.
Orientation.
Material.

Provide high-resolution engineering-style renders with clear labels.

Use separate views wherever needed to make complex assemblies understandable.

Do not use artistic images as substitutes for dimensioned engineering drawings.

12. MECHANICAL ENGINEERING VALIDATION

Before declaring the design complete, validate it.

Perform the following checks:

Structural validation
Chassis strength.
Bending and deflection.
Mounting bracket strength.
Motor mount loading.
Battery retention.
Fastener strength.
Vibration resistance.
Geometric validation
Component interference.
Wheel clearance.
Ground clearance.
Sensor field-of-view obstruction.
Cable routing clearance.
Screw accessibility.
Maintenance accessibility.
Stability validation
Centre of gravity.
Static tipping margin.
Longitudinal stability.
Lateral stability.
Payload distribution.
Assembly validation
Every component has a mounting method.
Every mounting hole has a purpose.
Every fastener has a specified size.
All screws have adequate engagement.
No unsupported components exist.
All parts can physically be assembled.

Use FEA where appropriate.

Clearly distinguish between calculated results, simulation results, engineering assumptions, and values that still require physical testing.

Do not claim the design is safe or manufacturing-ready without supporting validation.

13. ROS 2 JAZZY SIMULATION PREPARATION

The final mechanical CAD model must be suitable for ROS 2 Jazzy simulation.

Create an accurate robot description using URDF/Xacro.

The robot description must represent the actual mechanical assembly.

Include:

Base chassis.
Wheels.
Motors as appropriate.
Sensor mounts.
LiDAR.
Cameras.
IMU, if present.
Battery mass.
Electronics mass.
All relevant movable joints.
Fixed joints.
Correct link dimensions.
Correct inertial properties.
Collision geometries.
Visual geometries.

Use realistic:

Mass values.
Centre-of-mass locations.
Inertia tensors.
Joint origins.
Wheel separation.
Wheel radius.
Sensor positions.
Coordinate frames.

Create the appropriate ROS 2 Jazzy packages.

Suggested structure:

robot_ws/

src/

    robot_description/
        urdf/
            robot.urdf.xacro
        meshes/
        rviz/
        launch/

    robot_gazebo/
        worlds/
        models/
        launch/
        config/

    robot_bringup/
        launch/
        config/

    robot_control/
        config/

13.1 Simulation Requirements

Prepare the model for:

RViz2 visualization.
Gazebo simulation using a ROS 2 Jazzy-compatible integration.
Differential drive or the appropriate drive configuration from the original design.
LiDAR visualization.
Camera visualization.
IMU visualization, if present.
TF tree verification.
Joint state publishing.
Robot state publishing.
Velocity control.
Odometry.
Basic obstacle avoidance testing.

Do not invent sensor models or drive configurations that are not part of the original robot.

Clearly document all simulation assumptions.

13.2 Simulation Validation

Verify:

Robot spawns in the correct orientation.
Wheels touch the ground correctly.
The chassis does not intersect the ground.
Wheel joints rotate correctly.
Sensors are positioned accurately.
TF frames are connected.
Collision geometries are reasonable.
Mass and inertia values are physically plausible.
The robot responds correctly to velocity commands.

Provide exact commands for building and launching the simulation.

Use ROS 2 Jazzy-compatible dependencies.

14. FINAL TECHNICAL REPORT

Generate a comprehensive engineering report in PDF format.

The report must contain:

Project overview.
Existing design analysis.
Proposed design improvements.
Final robot specifications.
Ground clearance calculations.
Stability calculations.
Centre-of-gravity analysis.
Chassis dimensions.
Complete hole coordinate table.
Fastener specifications.
Component descriptions.
Component dimensions.
Material specifications.
Mechanical mounting details.
Exploded assembly view.
Complete BOM.
Manufacturing instructions.
Assembly instructions.
Mechanical validation.
CAD file directory.
ROS 2 Jazzy integration.
Simulation instructions.
Limitations and assumptions.
Final verification checklist.

Include engineering drawings and diagrams throughout the report.

15. STRICT DESIGN REQUIREMENTS

Follow these requirements without exception:

Do not omit any component from the original robot.
Do not leave components floating in the CAD assembly.
Do not use arbitrary screw sizes.
Do not provide approximate hole positions when exact CAD coordinates can be generated.
Do not leave mounting details unspecified.
Do not create parts that interfere with each other.
Do not compromise stability simply to increase ground clearance.
Do not use unrealistic component dimensions.
Do not generate only an exterior robot shell.
Do not provide only STL files.
Do not provide a visually attractive but mechanically impossible assembly.
Ensure that the mechanical design and ROS 2 model correspond to the same robot configuration.
Clearly identify all assumptions and missing information.
Ensure that the final design can be independently inspected and modified in Fusion 360.
16. REQUIRED FINAL DELIVERABLES

At the end of the project, provide:

A. COMPLETE MECHANICAL DESIGN

Final robot dimensions.
Chassis design.
Ground clearance.
Stability calculations.
Component positioning.

B. COMPONENT DESIGN FILES

Individual CAD files.
Individual component images.
Dimensioned engineering drawings.

C. ASSEMBLY FILES

Complete Fusion 360 assembly.
STEP assembly.
STL assembly.
Exploded view.
Assembly instructions.

D. MANUFACTURING DOCUMENTATION

Chassis hole drilling template.
Hole coordinate table.
Fastener list.
Screw and nut specifications.
Material specifications.
BOM.

E. ENGINEERING VALIDATION

Stability analysis.
Structural analysis.
Interference checks.
Mounting verification.

F. ROS 2 JAZZY SIMULATION

URDF/Xacro.
Mesh files.
ROS 2 packages.
Gazebo configuration.
RViz configuration.
Launch files.
Simulation instructions.

G. FINAL REPORT

Complete engineering PDF.
Component catalogue.
Assembly documentation.
Design verification report.
17. EXECUTION WORKFLOW

Do not attempt to generate the entire robot without first understanding the existing design.

Follow this workflow:

PHASE 1 – DESIGN INSPECTION Analyse the existing robot and prepare a complete component inventory.

PHASE 2 – ENGINEERING ANALYSIS Calculate dimensions, mass distribution, ground clearance, and stability.

PHASE 3 – CHASSIS FINALIZATION Develop the dimensioned chassis with all mounting holes.

PHASE 4 – INDIVIDUAL COMPONENT MODELLING Design all brackets, mounts, plates, and supporting components.

PHASE 5 – COMPLETE CAD ASSEMBLY Assemble every component and perform interference checks.

PHASE 6 – MECHANICAL VALIDATION Check structural strength, mounting integrity, and tipping stability.

PHASE 7 – DOCUMENTATION Generate engineering drawings, hole maps, BOM, and exploded views.

PHASE 8 – ROS 2 INTEGRATION Generate URDF/Xacro and simulation packages from the finalized mechanical design.

PHASE 9 – FINAL VERIFICATION Compare the CAD assembly against the ROS 2 model and verify consistency.

PHASE 10 – FINAL DELIVERY Package all files into an organized, downloadable project directory.

18. FINAL INSTRUCTION TO THE AI AGENT

Treat this as a real robotics engineering project, not a conceptual design exercise.

The objective is to deliver a complete, mechanically integrated, manufacturable robot design that can be inspected in Fusion 360 and subsequently used for ROS 2 Jazzy simulation.

Prioritize engineering accuracy, mechanical integrity, stability, maintainability, and consistency between CAD and simulation.

If information is missing, do not silently guess. Identify the missing information and request the necessary reference files or measurements.

Before finalizing, conduct a component-by-component verification to ensure that every part is included, correctly positioned, and properly mounted.

The final deliverable must be detailed enough that another engineer can understand the design, inspect the CAD assembly, manufacture the required mechanical parts, assemble the robot, and run its simulation without having to guess missing dimensions or mounting details.