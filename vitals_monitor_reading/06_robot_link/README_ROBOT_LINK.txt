ROBOT LINK: Raspberry Pi drives the robot, the laptop GPU reads the monitors
===========================================================================

    ROBOT (Raspberry Pi 4)                         LAPTOP (RTX 3050)
    camera -> newest frame -> JPEG  ---Wi-Fi--->   vision_server.py: Model A -> B -> C, voting per bed
    navigation, motors, LEDs, buzzer  <--Wi-Fi---  reply: values + "stable" + alert level
                                                   readings.csv + nurse dashboard (http://localhost:8000)

Files
  vision_server.py               laptop side (uses the models in 01_, 02_ and the code in 04_pipeline_A_plus_B)
  robot_client.py                robot side (copy ONLY this file to the Pi; the Pi needs no models)
  dashboard.html                 nurse dashboard page, served by vision_server.py
  RUN_VISION_SERVER.bat          start the laptop side (installs pyzmq once)
  TEST_ROBOT_ON_LAPTOP.bat       pretend to be the robot on the laptop, using the laptop webcam
  ALLOW_FIREWALL_run_as_admin.bat  one-time firewall rule so the Pi and phones can reach the laptop
  server_results\readings.csv    one row per bed visit (written by the server)
  robot_log.jsonl                one line per bed visit, with round-trip time and frame count (written by the robot)

How one bed is read
  1. The robot stops at the bed (go_to_bed in robot_client.py; navigation is plugged in here later).
  2. It sends the newest camera frame and WAITS for the answer before sending the next one, so frames never pile up
     and the laptop never works on an old picture.
  3. The laptop votes over the frames of that bed. When at least 6 frames are in and the voted values have not
     changed for 3 frames, it answers "stable". After 30 frames without that, it answers "partial".
  4. The robot shows the result on its LEDs (green OK, yellow not read, red alert + buzzer) and drives on.
  5. If the laptop does not answer within 3 s (Wi-Fi drop), the bed is marked NOT READ and retried at the end of the
     round. The robot never stops because of Wi-Fi.
  Alert colours are demo thresholds loosely based on NEWS2 bands. They are NOT clinical advice.

STAGE 1 - test today on the laptop alone (no Pi needed)
  1. Double-click RUN_VISION_SERVER.bat. Wait until it says "Waiting for the robot". The dashboard opens in the browser.
     If Windows asks to allow Python on the network, tick "Private networks" and allow.
  2. Double-click TEST_ROBOT_ON_LAPTOP.bat. For each bed it asks you to press Enter: hold a monitor photo or video on
     your phone in front of the webcam, press Enter, keep it still for 2-3 seconds.
  3. Watch: the server window shows the boxes, the robot window prints each frame with the round-trip time, the
     dashboard fills in the bed cards.

STAGE 2 - two devices over Wi-Fi (phone hotspot or router), still no Pi
  Run the robot side on a second computer (or a friend's laptop) with Python, opencv-python and pyzmq installed:
      python robot_client.py --server <laptop IP printed by the server>
  Run ALLOW_FIREWALL_run_as_admin.bat once on the laptop first, and set the Wi-Fi to "Private" in Windows.

STAGE 3 - on the Raspberry Pi 4
  Pi setup (64-bit Raspberry Pi OS):
      sudo apt update
      sudo apt install -y python3-opencv python3-zmq python3-gpiozero
  Copy robot_client.py to the Pi (USB stick or scp), plug in the USB camera, then:
      python3 robot_client.py --server <laptop IP> --beds 101,102,103
  With LEDs and buzzer wired (BCM pin numbers green,yellow,red,buzzer; change to match your wiring):
      python3 robot_client.py --server <laptop IP> --leds 17,27,22,23
  Give the laptop a fixed IP (router DHCP reservation) so the address does not change between runs.
  Use 5 GHz Wi-Fi if possible. A dedicated cheap router or the laptop's own Mobile Hotspot avoids hospital Wi-Fi rules.

STAGE 4 - plug in navigation
  Replace go_to_bed() in robot_client.py with the real navigation call (for example a ROS 2 nav goal running on the Pi).
  Keep the vision link as it is. ROS 2 stays on the Pi only, so nothing ROS-related has to run on Windows.

Useful options
  robot_client.py  --auto 5          no Enter key: wait 5 s per bed (simulated driving)
                   --rounds 3        repeat the ward round
                   --quality 85      JPEG quality (lower = less Wi-Fi traffic, slightly blurrier digits)
                   --max-width 1280  frame width sent
                   --cam 1           second camera, or a video file / phone stream URL
  vision_server.py --noshow          no live window      --fast   skip Model B's second (whole-frame) pass

What to measure for the report (all logged automatically)
  - Round-trip time per frame (robot_log.jsonl rtt_ms) and model time (server prints ms_infer).
  - Seconds and frames per bed until "stable".
  - Share of beds read (stable / partial / not read), and, against the true monitor values you note by hand,
    how many readings were right, wrong or "?".
  - The same bed run with the Pi-only mode later, for the Pi vs laptop comparison table.

Privacy: frames stay on the local Wi-Fi and are not saved by default; only the numbers are logged.
