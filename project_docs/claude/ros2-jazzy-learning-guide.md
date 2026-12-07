# ROS 2 Jazzy: from basics to the patient-monitoring robot

Written 23 Nov 2026 for Ajay. Everything here is tied to the robot in this project (4WD skid-steer base, Raspberry Pi 4, Arduino Nano + 2 x TB6612, YDLIDAR X4, MPU6050, 2 x HC-SR04, USB camera on a pan-tilt, mast, nurse dashboard, trained vision models on the laptop). Read the hardware facts in robot-hardware-inventory.md and the vision status in PROJECT-CONTEXT-MASTER.md alongside this.

## 0. The plan in one page

You have no physical parts yet, so learn in three stages and only do the next stage when the previous one works:

1. **Stage 1, no robot (about 1 week):** concepts with turtlesim, then write your own nodes in Python.
2. **Stage 2, simulation (about 1-2 weeks):** URDF of YOUR robot, Gazebo Harmonic, lidar + camera, SLAM, Nav2, patrol between "bed" waypoints, your vision pipeline plugged in as a node.
3. **Stage 3, real robot:** Nano firmware + serial bridge node, the same launch files with `use_sim_time:=false`, real lidar.

Language: use **Python (rclpy)** for almost everything. You are strongest in C++, and C++ (rclcpp) is the other first-class option, but your vision code is already Python and Python nodes are faster to write and debug. Use C++ only if a node becomes a CPU bottleneck.

## 1. What ROS 2 is, and what Jazzy means

ROS 2 is not an operating system. It is a set of libraries and tools for running many small programs (nodes) that talk to each other, plus ready-made packages for the hard parts (SLAM, navigation, transforms, simulation bridges).

- **Jazzy Jalisco** is the 10th ROS 2 release (May 2024). It is an LTS release supported until **May 2029**.
- Tier 1 platform: **Ubuntu 24.04 (Noble)**, amd64 and arm64. Jazzy is built for exactly one Ubuntu. Your Pi 4 (arm64) and a PC both work.
- The recommended simulator for Jazzy is **Gazebo Harmonic** (not "Gazebo Classic", which Jazzy does not support).

## 2. Where to run it (decision for your machines)

| Machine | Recommended | Install |
|---|---|---|
| Raspberry Pi 4 (4 GB) | Ubuntu 24.04 Server arm64 | `ros-jazzy-ros-base` (no GUI tools) |
| Laptop (Windows, RTX 3050) | Ubuntu 24.04 in **WSL2** (Windows 11), or dual boot | `ros-jazzy-desktop` |

- Official install steps: https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html (follow it exactly; repository setup steps change over time).
- WSL2 can use your NVIDIA GPU for CUDA, so your YOLO + EasyOCR pipeline can run inside WSL2 as a ROS node. Gazebo's 3D rendering in WSL2 can be slow or fussy: if it is, run the simulation with lower settings or use dual boot.
- **Networking caveat (important for your split design):** default DDS discovery uses UDP multicast, which often does not cross the Windows/WSL2 boundary. WSL2 "mirrored" networking helps (needs Windows 11), but it is not an officially tested setup. Test early with `ros2 multicast receive` on one machine and `ros2 multicast send` on the other. If it fails, use one of: a unicast/peer config for Cyclone DDS, the Fast DDS discovery server, or `rmw_zenoh_cpp`. See section 12.
- Fallback that always works: keep ROS only for driving, and send the camera as a plain MJPEG/RTSP stream to your Windows Python pipeline. You lose nothing in accuracy, and ROS is then only on the Pi (plus WSL2 for RViz).

## 3. Core concepts (learn these in this order)

Run these after installing; `source /opt/ros/jazzy/setup.bash` in every new terminal (put it in `~/.bashrc`).

**Node**: one program with one job (e.g. `lidar_driver`, `base_bridge`, `vision_reader`).

**Topic**: a named, typed, one-way stream. Publishers send, subscribers receive; many of each is fine. Examples in your robot: `/scan` (lidar), `/cmd_vel` (drive command), `/odom`, `/image_raw/compressed`, `/vitals`.

**Service**: request/reply, one answer, for quick things ("set pan angle", "arm e-stop").

**Action**: long-running goal with feedback and cancel ("navigate to Bed 3"). Nav2 is built on actions.

**Parameter**: a named setting of a node, changeable from a YAML file or the command line (wheel radius, serial port, alert thresholds).

**Interface**: the message/service/action type (`geometry_msgs/msg/Twist`, `sensor_msgs/msg/LaserScan`, ...). Browse with `ros2 interface show geometry_msgs/msg/Twist`.

**Package / workspace / colcon**: code lives in packages; packages live in `~/ws/src`; build with `colcon build`; then `source install/setup.bash`.

**Launch file**: a Python script that starts many nodes with parameters at once.

**TF2 (transforms)**: the tree of coordinate frames (map, odom, base_link, laser, camera...). Nav2 and SLAM cannot work without a correct TF tree.

**Exercises (no robot needed), 1-2 hours:**

```bash
ros2 run turtlesim turtlesim_node            # terminal 1
ros2 run turtlesim turtle_teleop_key         # terminal 2
ros2 node list ; ros2 topic list ; ros2 topic echo /turtle1/pose
ros2 topic info /turtle1/cmd_vel -v          # type + who publishes/subscribes
ros2 topic pub --once /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0}, angular: {z: 1.8}}"
ros2 service call /clear std_srvs/srv/Empty
ros2 param list /turtlesim ; ros2 param set /turtlesim background_r 255
rqt_graph                                    # draws nodes and topics
```

Goal: you can say, for any topic, who publishes it, who listens, and what type it is.

## 4. Your first package (Python)

```bash
mkdir -p ~/ws/src && cd ~/ws/src
ros2 pkg create --build-type ament_python patient_robot --dependencies rclpy std_msgs geometry_msgs sensor_msgs
```

A publisher node (`patient_robot/talker.py`):

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class Talker(Node):
    def __init__(self):
        super().__init__('talker')
        self.pub = self.create_publisher(String, 'chatter', 10)
        self.timer = self.create_timer(0.5, self.tick)   # 2 Hz
        self.count = 0

    def tick(self):
        msg = String()
        msg.data = f'hello {self.count}'
        self.pub.publish(msg)
        self.count += 1

def main():
    rclpy.init()
    node = Talker()
    rclpy.spin(node)          # keeps callbacks running
    node.destroy_node()
    rclpy.shutdown()
```

Register it in `setup.py` so `ros2 run` finds it:

```python
entry_points={'console_scripts': ['talker = patient_robot.talker:main']},
```

Build and run:

```bash
cd ~/ws && colcon build --symlink-install     # symlink = edit Python without rebuilding
source install/setup.bash
ros2 run patient_robot talker
```

A subscriber is the same idea with `self.create_subscription(String, 'chatter', self.on_msg, 10)`. Write the listener yourself; that is the exercise.

## 5. Parameters and launch files

```python
self.declare_parameter('port', '/dev/ttyUSB0')
port = self.get_parameter('port').value
```

`launch/bringup.launch.py` in your package:

```python
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package='patient_robot', executable='talker', name='talker',
             parameters=[{'use_sim_time': False}]),
    ])
```

Add `data_files` for `launch/` and `config/` in `setup.py`, then `ros2 launch patient_robot bringup.launch.py`. Everything you build later (drivers, SLAM, Nav2, vision) is started from launch files like this.

## 6. A custom message for your vitals

Custom interfaces need an `ament_cmake` package (`patient_msgs`). `msg/Vitals.msg`:

```
std_msgs/Header header
string bed_id
uint16 hr
uint16 sys
uint16 dia
uint8 spo2
uint8 resp
bool valid          # false if the reader rejected the values
```

Your reader already rejects implausible numbers ("?"), so `valid` and per-field "not read" handling belong in this message. The alert rule from the plan (same abnormal value over several reads) lives in a separate `alert_manager` node that subscribes to `/vitals`.

## 7. TF2 and URDF: describing your robot

ROS conventions (REP 103/105): **x forward, y left, z up**; frames `map -> odom -> base_link` (often `base_footprint` below it) and sensors as children.

**Conversion warning:** in your Fusion/STEP file Y is vertical and the front is +Z. In ROS the front is +x and up is +z. Convert once when writing the URDF.

Numbers you already have (from the CAD inventory): wheel diameter 68 mm (radius 0.034 m), wheel width 27 mm, 4 TT motors, 3 plates 150 x 200 mm, ground clearance 10.2 mm, YDLIDAR X4 on the upper deck (top about 143.8 mm above the bottom-plate underside), mast 650 mm in the Relay-style design (camera pod about 0.89 m above floor), wheel separation: measure from the CAD (do not guess).

Target TF tree:

```
map -> odom -> base_footprint -> base_link
                                   |- laser          (YDLIDAR X4)
                                   |- imu_link       (MPU6050)
                                   |- sonar_left, sonar_right (HC-SR04)
                                   |- pan_link -> tilt_link -> camera_link
```

Write a simple URDF (boxes/cylinders, not the 630-solid STEP) with `base_link`, four wheels, `laser`, `imu_link`, and the pan/tilt joints. Check it with `ros2 run robot_state_publisher robot_state_publisher --ros-args -p robot_description:="$(cat robot.urdf)"`, `rviz2`, and `ros2 run tf2_tools view_frames`.

## 8. How the real robot talks to ROS

- **Arduino Nano:** it cannot run micro-ROS (too little memory). Use a tiny serial protocol: the Pi sends wheel-speed commands (`V <left> <right>\n`), the Nano sends back encoder ticks and a heartbeat. **The Nano must stop the motors if no command arrives for about 0.5 s** (watchdog). Keep the hardware e-stop on TB6612 STBY as designed.
- **base_bridge node (Pi, Python + pyserial):** subscribes `/cmd_vel` (`geometry_msgs/Twist`), converts to left/right wheel speeds, writes serial; reads encoders, publishes `/odom` and the `odom -> base_footprint` transform. Skeleton:

```python
import serial, rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class BaseBridge(Node):
    def __init__(self):
        super().__init__('base_bridge')
        self.declare_parameter('port', '/dev/ttyUSB0')
        self.declare_parameter('wheel_sep', 0.19)      # PLACEHOLDER: measure it
        self.ser = serial.Serial(self.get_parameter('port').value, 115200, timeout=0.01)
        self.create_subscription(Twist, 'cmd_vel', self.on_cmd, 10)

    def on_cmd(self, m: Twist):
        sep = self.get_parameter('wheel_sep').value
        left  = m.linear.x - m.angular.z * sep / 2
        right = m.linear.x + m.angular.z * sep / 2
        self.ser.write(f'V {left:.3f} {right:.3f}\n'.encode())
```

- **Odometry quality (skid-steer):** 4WD skid-steer wheels slip a lot when turning, so encoder odometry is rough. Fuse encoders + MPU6050 with `robot_localization` (EKF), and let SLAM/AMCL correct the rest with the lidar. Check that your BOM actually includes wheel encoders; TT motors do not have them by default.
- **Lidar:** YDLIDAR X4 needs a ROS 2 driver (`ydlidar_ros2_driver` is the usual one). I did not confirm that it builds on Jazzy, so check its repository first; if it does not, a community driver or a small Python serial driver is the fallback.
- **Mast blocks part of the scan:** mask that angular sector (the `laser_filters` package, or a scan-angle limit) so SLAM does not see the mast as a wall. The Relay-style tower hides about 85 degrees at the rear.
- **Camera:** `usb_cam` or `v4l2_camera` publishes images; send `/image_raw/compressed` over Wi-Fi, not raw images (raw 1080p would flood the network).
- **Pan/tilt (MG90S x2):** a small node that subscribes to a joint-style topic or an action and drives the servos through the Nano or the Pi's PWM.

## 9. Simulation first (Gazebo Harmonic)

```bash
sudo apt install ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-bridge ros-jazzy-ros-gz-interfaces
```

- `ros_gz_sim` launches Gazebo from ROS; `ros_gz_bridge` converts messages between Gazebo and ROS topics (`parameter_bridge /topic@ros_type@gz_type`).
- Your URDF/SDF gets: a **DiffDrive** system plugin (4WD skid-steer is modelled as differential drive in sim, good enough), a **gpu_lidar** sensor (set it to look like the X4: roughly 10 m range, about 360 degrees), a **camera**, an **IMU**.
- Bridge `/cmd_vel`, `/odom`, `/scan`, `/image_raw`, `/clock`, `/tf`. Run every ROS node with `use_sim_time:=true` in simulation.
- Build a simple "ward": corridor, 4-6 rooms/doors, a few beds (boxes) and a screen on each bedside (a textured plane) so your vision node has something to look at.
- For a more structured approach, `gz_ros2_control` (`ros-jazzy-gz-ros2-control`) lets simulation and real hardware share the same `ros2_control` setup; optional, and a bigger learning step.

## 10. SLAM and Nav2

```bash
sudo apt install ros-jazzy-navigation2 ros-jazzy-nav2-bringup ros-jazzy-slam-toolbox
```

1. **Map the ward**: run `slam_toolbox` (online async), drive with teleop, save the map. This needs `/scan` plus a valid `odom -> base_link` transform.
2. **Navigate**: `nav2_bringup` with your saved map: AMCL localizes, planner and controller drive. Set robot radius/footprint from the CAD (about 0.12 x 0.10 m half-extents for the chassis; the shell adds a bit) and keep the costmap modest on the Pi 4.
3. **Send goals** from RViz first, then from Python with `nav2_simple_commander` (`BasicNavigator`: `goToPose`, `followWaypoints`).
4. **Stop-and-scan patrol** (the real project behaviour): for each bed waypoint: navigate -> stop completely -> (pan/tilt to the monitor) -> capture a snapshot -> publish to the vision node -> wait for `/vitals` -> next bed. This is a small state machine node, which your pipeline's snapshot mode (menu option 4) was designed for.

Honest limits to plan for: the Pi 4 can run SLAM + Nav2 with a 2D lidar, but it is tight with the camera and Wi-Fi streaming; test CPU early (`htop`). TT motors and a skid-steer base will turn poorly on carpet; tune angular velocity limits down.

## 11. Plugging in your vision pipeline

A `vision_reader` node (runs on the laptop/WSL2, GPU):

```python
import numpy as np, cv2, rclpy
from rclpy.node import Node
from sensor_msgs.msg import CompressedImage
from patient_msgs.msg import Vitals

class VisionReader(Node):
    def __init__(self):
        super().__init__('vision_reader')
        self.create_subscription(CompressedImage, 'image_raw/compressed', self.on_img, 1)
        self.pub = self.create_publisher(Vitals, 'vitals', 10)

    def on_img(self, m: CompressedImage):
        frame = cv2.imdecode(np.frombuffer(m.data, np.uint8), cv2.IMREAD_COLOR)
        # run Model A -> Model B -> Model C (your pipeline_ab.py code) on `frame`
        # fill a Vitals message and publish it
```

Run the models only when the robot is stopped at a bed (use a "scan now" service or a topic), not on every frame: it saves compute, and it matches your stop-and-scan design. Keep the heavy imports inside the node so Windows-side `venv_yolo` code can be reused almost unchanged.

## 12. Networking Pi <-> laptop

- Same Wi-Fi network, same `ROS_DOMAIN_ID` (pick e.g. 42 for both).
- Test: `ros2 multicast receive` on one, `ros2 multicast send` on the other.
- If discovery is flaky: set `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` on both (`ros-jazzy-rmw-cyclonedds-cpp`) and give it each machine's `NetworkInterfaceAddress`/peers in a Cyclone XML file, or use `rmw_zenoh_cpp`, which is designed to avoid multicast discovery over Wi-Fi.
- To keep a machine's ROS traffic to itself (e.g. the laptop in sim mode), use `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`.
- After changing network variables, restart the ROS 2 daemon: `ros2 daemon stop`.
- Send compressed images; keep lidar and odom on the Pi side for Nav2; only RViz, the vision node and the dashboard bridge need the laptop.

## 13. Beginner traps (these cost everyone hours)

1. Forgot `source install/setup.bash` or `source /opt/ros/jazzy/setup.bash` in the new terminal.
2. `colcon build` run from the wrong folder (must be the workspace root, not `src`).
3. New Python node not found: missing `entry_points` in `setup.py` or you did not rebuild/source.
4. **QoS mismatch:** sensor topics (lidar, camera) are usually "best effort". RViz or your subscriber with "reliable" shows nothing. Use `qos_profile_sensor_data` in your subscriber.
5. **Sim time:** in Gazebo every node needs `use_sim_time:=true`; mixing sim and wall time gives "message dropped / extrapolation" TF errors.
6. TF errors: missing `odom -> base_link`, wrong lidar frame name, or two nodes publishing the same transform.
7. Two machines on one Wi-Fi with the same domain ID see each other's nodes (classmates!): set a unique `ROS_DOMAIN_ID`.
8. Do not edit files in `install/`; edit `src/` (with `--symlink-install` Python changes apply without rebuild).
9. Always test `ros2 topic hz /scan` and `ros2 topic echo --once /odom` before blaming Nav2.

## 14. Suggested learning plan (about 2 hours a day)

- **Days 1-2:** install on laptop (WSL2 or dual boot); turtlesim exercises (section 3); `rqt_graph`.
- **Days 3-4:** your own package: talker/listener, parameters, a launch file, a service.
- **Day 5:** custom `Vitals.msg`; a fake `vitals_publisher` that publishes random values; an `alert_manager` that listens.
- **Days 6-8:** URDF of the robot, RViz, TF tree; then Gazebo Harmonic with diff drive and teleop.
- **Days 9-11:** lidar in sim, slam_toolbox, save a map of your toy ward; Nav2 goals from RViz.
- **Days 12-14:** waypoint patrol with `nav2_simple_commander`; stop-and-scan state machine; `vision_reader` fed from a simulated camera image of a bedside monitor.
- **Later (hardware arrives):** Nano firmware + `base_bridge`, real lidar, Pi image with `ros-jazzy-ros-base`, then repeat the same launch files on the robot.

Your SEE exams come first; stages 1 and 2 need no hardware, so they fit around exams.

## 15. Where to learn and look things up (official first)

- ROS 2 Jazzy docs and tutorials: https://docs.ros.org/en/jazzy/ (do "Beginner: CLI tools" and "Beginner: Client libraries" fully).
- Jazzy release notes (platforms, Gazebo pairing): https://docs.ros.org/en/jazzy/Releases/Release-Jazzy-Jalisco.html
- Gazebo with ROS: https://gazebosim.org/docs/harmonic/ros_installation ; bridge/sim packages: https://github.com/gazebosim/ros_gz (branch `jazzy`)
- Nav2: https://docs.nav2.org/getting_started/index.html ; slam_toolbox: https://github.com/SteveMacenski/slam_toolbox (branch `jazzy`)
- A step-by-step differential-drive-in-Gazebo-Harmonic series (no hardware needed): https://juuhuu.github.io/blog/posts/20241229_diff_drive
- Community Jazzy tutorial book: https://ros2-tutorial.readthedocs.io/
- Multi-machine and WSL2 networking: https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Domain-ID.html

## 16. What I did not verify

- I did not confirm that `ydlidar_ros2_driver` builds on Jazzy or Ubuntu 24.04 arm64.
- Nav2 CPU load on a Pi 4 with your camera streaming is untested.
- Gazebo rendering performance inside WSL2 on your RTX 3050 laptop is untested.
- Wheel separation, encoder availability and the real TT-motor behaviour are not known yet.
