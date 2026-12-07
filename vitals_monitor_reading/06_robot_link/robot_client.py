r"""ROBOT SIDE (Raspberry Pi) of the robot link. Also runs on the laptop for testing, with the laptop webcam
playing the robot camera.

    python3 robot_client.py --server 192.168.1.20               visit the beds in --beds, read each one
    python3 robot_client.py --server 127.0.0.1 --cam 0          test on the laptop itself
    python3 robot_client.py --server 192.168.1.20 --beds 101,102,103 --auto 5

What it does for every bed:
  1. go_to_bed(bed)   -> navigation goes here later (ROS 2 / lidar). For now it waits for Enter (or --auto seconds).
  2. read_bed(bed)    -> sends the newest camera frame, waits for the laptop's answer, repeats until the laptop says
                         "stable" (or "partial"), or until --bed-timeout seconds pass.
  3. show_result()    -> LEDs / buzzer (gpiozero on the Pi; printed on the laptop), then the next bed.
If the laptop does not answer within --reply-timeout seconds, the bed is marked "NOT READ, retry later" and the robot
moves on; beds that were not read are retried once at the end of the round. The robot never stops because of Wi-Fi.
Needs: opencv, pyzmq  (Pi: sudo apt install python3-opencv python3-zmq python3-gpiozero)
"""
import argparse, json, os, sys, threading, time

import cv2


class Camera:
    """Reads the camera in a background thread and keeps only the newest frame, so the laptop never gets an old one."""
    def __init__(self, cam=0, width=1280, height=720):
        self.cap = cv2.VideoCapture(cam, cv2.CAP_DSHOW) if os.name == "nt" and isinstance(cam, int) else cv2.VideoCapture(cam)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        if not self.cap.isOpened():
            sys.exit(f"Could not open camera {cam}. Close other apps using it, or try --cam 1.")
        self.frame, self.n, self.lock, self.run = None, 0, threading.Lock(), True
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while self.run:
            ok, fr = self.cap.read()
            if ok:
                with self.lock:
                    self.frame, self.n = fr, self.n + 1
            else:
                time.sleep(0.01)

    def latest(self, newer_than=-1, wait=2.0):
        t = time.time()
        while time.time() - t < wait:
            with self.lock:
                if self.frame is not None and self.n > newer_than:
                    return self.frame.copy(), self.n
            time.sleep(0.005)
        return None, newer_than

    def close(self):
        self.run = False
        time.sleep(0.05)
        self.cap.release()


class Link:
    """ZeroMQ request/reply to the laptop. If an answer does not come in time the socket is rebuilt (a REQ socket
    cannot send again until it gets an answer), so a dropped Wi-Fi packet never blocks the robot."""
    def __init__(self, server, port=5555, timeout_s=3.0):
        import zmq
        self.zmq, self.ctx = zmq, zmq.Context.instance()
        self.addr, self.timeout_ms, self.sock = f"tcp://{server}:{port}", int(timeout_s * 1000), None
        self._connect()

    def _connect(self):
        if self.sock is not None:
            self.sock.close(0)
        self.sock = self.ctx.socket(self.zmq.REQ)
        self.sock.setsockopt(self.zmq.LINGER, 0)
        self.sock.connect(self.addr)

    def ask(self, header, payload=b""):
        """Returns the laptop's reply (dict) or None if it did not answer in time."""
        self.sock.send_multipart([json.dumps(header).encode(), payload])
        if self.sock.poll(self.timeout_ms):
            return json.loads(self.sock.recv().decode())
        self._connect()
        return None


class Indicators:
    """Green = all OK, yellow = reading / not read, red = alert. Buzzer on red. Uses gpiozero on the Pi if present."""
    def __init__(self, pins=None):
        self.hw = None
        if pins:
            try:
                from gpiozero import LED, Buzzer
                self.hw = dict(green=LED(pins[0]), yellow=LED(pins[1]), red=LED(pins[2]), buzzer=Buzzer(pins[3]))
            except Exception as e:
                print(f"(LEDs not available: {e}; showing status in the terminal only)")

    def show(self, state):
        if self.hw:
            for k in ("green", "yellow", "red"):
                self.hw[k].off()
            {"OK": self.hw["green"], "RED": self.hw["red"]}.get(state, self.hw["yellow"]).on()
            if state == "RED":
                self.hw["buzzer"].beep(0.2, 0.2, n=3, background=True)
        else:
            print(f"   [status light: {state}]")


def go_to_bed(bed, auto):
    """Placeholder for navigation. Later: send a ROS 2 nav goal for this bed and wait until the robot has stopped."""
    if auto is None:
        input(f"\n--> Bed {bed}: point the camera at its monitor, then press Enter to read it ...")
    else:
        print(f"\n--> Bed {bed}: (pretending to drive there for {auto} s)")
        time.sleep(auto)


def read_bed(bed, cam, link, bed_timeout, quality, max_width):
    """Streams frames of this bed until the laptop says stable/partial. Returns (status, reply, stats)."""
    link.ask(dict(type="start_bed", bed=bed))
    t0, n_last, last, sent, rtts = time.time(), -1, None, 0, []
    while time.time() - t0 < bed_timeout:
        fr, n_last = cam.latest(newer_than=n_last)
        if fr is None:
            return "NO CAMERA", last, dict(frames=sent)
        if fr.shape[1] > max_width:
            fr = cv2.resize(fr, (max_width, int(fr.shape[0] * max_width / fr.shape[1])))
        ok, jpg = cv2.imencode(".jpg", fr, [cv2.IMWRITE_JPEG_QUALITY, quality])
        ts = time.time()
        rep = link.ask(dict(type="frame", bed=bed, sent=ts), jpg.tobytes())
        if rep is None:
            return "NOT READ (laptop did not answer)", last, dict(frames=sent)
        sent += 1
        rtts.append((time.time() - ts) * 1000)
        if not rep.get("ok"):
            print(f"   laptop error: {rep.get('error')}")
            continue
        last = rep
        vals = ", ".join(f"{c} {v or '?'}" for c, v in rep["values"].items()) or "nothing found yet"
        print(f"   frame {rep['frames']:2d}: {vals:40s} round trip {rtts[-1]:.0f} ms (models {rep['ms_infer']} ms)")
        if rep["status"] in ("stable", "partial"):
            break
    stats = dict(frames=sent, seconds=round(time.time() - t0, 1),
                 rtt_ms=round(sum(rtts) / len(rtts)) if rtts else None, jpeg_kb=round(len(jpg) / 1024) if sent else None)
    if last is None:
        return "NOT READ", None, stats
    return (last["status"].upper() if last["status"] != "reading" else "TIMED OUT"), last, stats


def worst(alerts):
    v = set((alerts or {}).values())
    return "RED" if "RED" in v else "AMBER" if "AMBER" in v else "OK" if v else "UNREAD"


def main():
    ap = argparse.ArgumentParser(description="Robot side: send camera frames to the laptop and read each bed.")
    ap.add_argument("--server", required=True, help="laptop IP address (127.0.0.1 to test on the laptop itself)")
    ap.add_argument("--port", type=int, default=5555)
    ap.add_argument("--cam", default="0", help="camera number, or a video file / stream URL")
    ap.add_argument("--beds", default="101,102,103")
    ap.add_argument("--auto", type=float, default=None, help="drive automatically: seconds to wait per bed (no Enter)")
    ap.add_argument("--rounds", type=int, default=1)
    ap.add_argument("--bed-timeout", type=float, default=25.0)
    ap.add_argument("--reply-timeout", type=float, default=3.0)
    ap.add_argument("--quality", type=int, default=85, help="JPEG quality sent over Wi-Fi")
    ap.add_argument("--max-width", type=int, default=1280)
    ap.add_argument("--leds", default=None, help="Pi GPIO pins green,yellow,red,buzzer e.g. 17,27,22,23")
    a = ap.parse_args()

    cam = Camera(int(a.cam) if a.cam.isdigit() else a.cam)
    link = Link(a.server, a.port, a.reply_timeout)
    lights = Indicators([int(p) for p in a.leds.split(",")] if a.leds else None)
    print(f"Checking the laptop at {a.server}:{a.port} ...")
    pong = link.ask(dict(type="ping"))
    print("  laptop answered, link OK" if pong else "  no answer yet (is vision_server.py running? firewall?). Continuing anyway.")
    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "robot_log.jsonl")
    beds = [b.strip() for b in a.beds.split(",") if b.strip()]
    try:
        for rnd in range(1, a.rounds + 1):
            print(f"\n===== Round {rnd}: beds {', '.join(beds)} =====")
            retry = []
            for attempt in (1, 2):
                for bed in (beds if attempt == 1 else retry):
                    go_to_bed(bed, a.auto)
                    lights.show("READING")
                    status, rep, stats = read_bed(bed, cam, link, a.bed_timeout, a.quality, a.max_width)
                    level = worst(rep.get("alerts") if rep else None)
                    vals = ", ".join(f"{c} {v or '?'}" for c, v in (rep or {}).get("values", {}).items()) or "-"
                    print(f"   RESULT bed {bed}: {status} | {vals} | alert {level} | {stats}")
                    lights.show(level if status in ("STABLE", "PARTIAL") else "NOT READ")
                    with open(log_path, "a") as f:
                        f.write(json.dumps(dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), round=rnd, attempt=attempt, bed=bed,
                                                status=status, values=(rep or {}).get("values"), alert=level, **stats)) + "\n")
                    if attempt == 1 and status.startswith(("NOT READ", "TIMED OUT", "NO CAMERA")):
                        retry.append(bed)
                if attempt == 1 and retry:
                    print(f"\nRetrying beds that were not read: {', '.join(retry)}")
                if not retry:
                    break
    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        cam.close()
        print(f"Log: {log_path}")


if __name__ == "__main__":
    main()
