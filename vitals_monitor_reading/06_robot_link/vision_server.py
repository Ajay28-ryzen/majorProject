r"""LAPTOP SIDE of the robot link: receives camera frames from the robot over Wi-Fi, runs Model A -> B -> C on the
GPU, votes per bed, and sends the readings back. Also serves the nurse dashboard in a browser.

    python vision_server.py                 start (port 5555 for the robot, dashboard at http://localhost:8000)
    python vision_server.py --noshow        no live window
    python vision_server.py --port 5555 --web 8000 --fast

How a bed is read: the robot sends frames tagged with the bed number. For each bed the server keeps its own
screen memory and a 10-frame voter (same as webcam mode). The reading is "stable" when at least MIN_FRAMES frames
are in, at least one vital has a voted value, and the voted values have not changed for STABLE_FOR frames.
The robot then moves on. After MAX_FRAMES frames without a stable reading the bed is closed as "partial".
Each finished bed is written to readings.csv and shown on the dashboard, with demo alert levels.
"""
import os, sys, time, json, csv, threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PIPE_DIR = os.path.join(ROOT, "04_pipeline_A_plus_B")
sys.path.insert(0, PIPE_DIR)

MIN_FRAMES, STABLE_FOR, MAX_FRAMES = 6, 3, 30
OUT = os.path.join(HERE, "server_results")

# Demo alert levels (NOT clinical thresholds; loosely based on NEWS2 bands for HR, systolic BP, RESP, SpO2).
# Confirm with a clinician before any real use.
def alert_level(cls, value):
    try:
        if cls == "BP":
            v = int(str(value).split("/")[0])
            return "RED" if v <= 90 or v >= 220 else "AMBER" if v <= 100 else "OK"
        v = int(value)
    except (TypeError, ValueError):
        return "UNREAD"
    if cls == "HR":
        return "RED" if v <= 40 or v >= 131 else "AMBER" if v <= 50 or v >= 111 else "OK"
    if cls == "SPO2":
        return "RED" if v <= 91 else "AMBER" if v <= 93 else "OK"
    if cls == "RESP":
        return "RED" if v <= 8 or v >= 25 else "AMBER" if v >= 21 or v <= 11 else "OK"
    return "OK"


def load_pipeline(fast=False):
    """Loads the same models as pipeline_ab.py (A v2 + B v2 preferred, EasyOCR reader)."""
    import torch
    from pipeline_ab import Pipeline, find_w
    dir_a = os.path.join(ROOT, "01_model_A_screen_detector")
    pa2 = os.path.join(dir_a, "v2_retrain", "model_a2", "runs", "screen_v2", "weights", "best.pt")
    a_w = pa2 if os.path.isfile(pa2) else find_w(dir_a, "model_a", "screen_v1")
    p2 = os.path.join(ROOT, "02_model_B_vital_regions", "v2_yolov8s_4class", "model_b2", "runs", "vitals_v2", "weights", "best.pt")
    b_w = p2 if os.path.isfile(p2) else find_w(os.path.join(ROOT, "02_model_B_vital_regions", "v1_yolov8n_5class"), "model_b", "vitals_v1")
    dev = 0 if torch.cuda.is_available() else "cpu"
    gpu = torch.cuda.get_device_name(0) if dev == 0 else "CPU"
    P = Pipeline(a_w, b_w, dev)
    P.check_whole = not fast
    from vital_reader import VitalReader
    P.reader = VitalReader("easyocr")
    print(f"Model A: {a_w}\nModel B: {b_w}\nRunning on: {gpu}")
    return P, gpu


class BedState:
    def __init__(self, bed):
        from pipeline_ab import Voter
        self.bed, self.mem, self.V = bed, dict(box=None, conf=0, age=0), Voter(10)
        self.frames, self.history, self.t0, self.done, self.voted = 0, [], time.time(), None, {}


class Server:
    def __init__(self, pipeline, show=True):
        self.P, self.show = pipeline, show
        self.beds, self.lock = {}, threading.Lock()
        self.latest_frame = None
        self.finished = []                       # finished bed readings, newest last (dashboard)
        os.makedirs(OUT, exist_ok=True)
        self.csv_path = os.path.join(OUT, "readings.csv")
        if not os.path.isfile(self.csv_path):
            with open(self.csv_path, "w", newline="") as f:
                csv.writer(f).writerow(["time", "bed", "status", "HR", "SPO2", "BP", "RESP", "alert", "frames", "seconds"])

    def handle(self, header, jpg):
        import cv2, numpy as np
        kind = header.get("type", "frame")
        if kind == "ping":
            return dict(ok=True, type="pong", server_time=time.time())
        bed = str(header.get("bed", "unknown"))
        if kind == "start_bed" or bed not in self.beds or self.beds[bed].done:
            self.beds[bed] = BedState(bed)       # a new visit to this bed starts a fresh vote
            if kind == "start_bed":
                return dict(ok=True, type="started", bed=bed)
        st = self.beds[bed]
        img = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR) if jpg else None
        if img is None:
            return dict(ok=False, error="could not decode the frame", bed=bed)
        t = time.time()
        res = self.P.run(img, memory=st.mem)
        st.voted = st.V.add(res)
        st.frames += 1
        values = {c: st.voted[c].get("value") for c in st.voted}
        st.history.append(json.dumps(values, sort_keys=True))
        stable = (st.frames >= MIN_FRAMES and any(values.values())
                  and len(set(st.history[-STABLE_FOR:])) == 1 and len(st.history) >= STABLE_FOR)
        status = "stable" if stable else ("partial" if st.frames >= MAX_FRAMES else "reading")
        if status != "reading":
            st.done = status
            self._finish(st, values, status)
        if self.show:
            from pipeline_ab import draw
            ann = draw(img, res, st.voted)
            cv2.putText(ann, f"bed {bed} | frame {st.frames} | {status}", (10, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            with self.lock:
                self.latest_frame = ann
        return dict(ok=True, type="reading", bed=bed, status=status, frames=st.frames, values=values,
                    alerts={c: alert_level(c, v) for c, v in values.items()},
                    screen=bool(res["screen"]), ms_infer=round((time.time() - t) * 1000),
                    ms_A=res["ms_A"], ms_B=res["ms_B"], ms_C=res["ms_C"])

    def _finish(self, st, values, status):
        alerts = {c: alert_level(c, v) for c, v in values.items()}
        worst = "RED" if "RED" in alerts.values() else "AMBER" if "AMBER" in alerts.values() else "OK"
        rec = dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), bed=st.bed, status=status, values=values,
                   alerts=alerts, alert=worst, frames=st.frames, seconds=round(time.time() - st.t0, 1))
        with self.lock:
            self.finished = [r for r in self.finished if r["bed"] != st.bed] + [rec]
        with open(self.csv_path, "a", newline="") as f:
            csv.writer(f).writerow([rec["time"], st.bed, status] + [values.get(c) or "" for c in ("HR", "SPO2", "BP", "RESP")]
                                   + [worst, st.frames, rec["seconds"]])
        print(f"[{rec['time']}] bed {st.bed}: {status.upper()}  " +
              ", ".join(f"{c} {values.get(c) or '?'}" for c in ("HR", "SPO2", "BP", "RESP") if c in values) +
              f"  -> {worst}  ({st.frames} frames, {rec['seconds']} s)")

    def dashboard_json(self):
        with self.lock:
            live = {b: dict(frames=s.frames, values={c: s.voted[c].get("value") for c in s.voted})
                    for b, s in self.beds.items() if not s.done}
            return json.dumps(dict(updated=time.strftime("%H:%M:%S"), finished=self.finished[::-1], live=live))


def start_dashboard(server, port):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    page = open(os.path.join(HERE, "dashboard.html"), "rb").read()

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            body, ctype = (server.dashboard_json().encode(), "application/json") if self.path.startswith("/data") else (page, "text/html")
            self.send_response(200); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(body)

        def log_message(self, *a):
            pass
    httpd = ThreadingHTTPServer(("0.0.0.0", port), H)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def local_ips():
    import socket
    ips = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("8.8.8.8", 80)); ips.add(s.getsockname()[0]); s.close()
    except OSError:
        pass
    try:
        ips |= {i[4][0] for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)}
    except OSError:
        pass
    return sorted(i for i in ips if not i.startswith("127."))


def serve(server, port=5555, web=8000, stop_after=None):
    import zmq
    ctx = zmq.Context.instance()
    sock = ctx.socket(zmq.REP)
    sock.bind(f"tcp://*:{port}")
    start_dashboard(server, web)
    ips = local_ips()
    print(f"\nWaiting for the robot on port {port}.  This laptop's address: {', '.join(ips) or 'unknown (run ipconfig)'}")
    print(f"On the robot run:  python3 robot_client.py --server {ips[0] if ips else '<laptop-ip>'}")
    print(f"Nurse dashboard:   http://localhost:{web}   (other devices on the Wi-Fi: http://<laptop-ip>:{web})")
    print("Press q in the live window (or Ctrl+C here) to stop.\n")
    poller = zmq.Poller(); poller.register(sock, zmq.POLLIN)
    handled = 0
    try:
        while stop_after is None or handled < stop_after:
            if dict(poller.poll(50)).get(sock):
                parts = sock.recv_multipart()
                try:
                    header = json.loads(parts[0].decode())
                    reply = server.handle(header, parts[1] if len(parts) > 1 else b"")
                except Exception as e:                       # never leave the robot waiting without an answer
                    reply = dict(ok=False, error=f"{type(e).__name__}: {e}")
                sock.send_string(json.dumps(reply))
                handled += 1
            if server.show:
                import cv2
                with server.lock:
                    fr = server.latest_frame
                if fr is not None:
                    from pipeline_ab import fit
                    cv2.imshow("Vision server: robot camera (q = quit)", fit(fr))
                if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                    break
    except KeyboardInterrupt:
        pass
    finally:
        sock.close(0)
        if server.show:
            import cv2
            cv2.destroyAllWindows()
        print(f"Stopped. Readings saved in {server.csv_path}")


def main():
    argv = sys.argv[1:]

    def opt(name, default):
        if name in argv:
            i = argv.index(name); return argv[i + 1]
        return default
    P, gpu = load_pipeline(fast="--fast" in argv)
    serve(Server(P, show="--noshow" not in argv), int(opt("--port", 5555)), int(opt("--web", 8000)))


if __name__ == "__main__":
    main()
