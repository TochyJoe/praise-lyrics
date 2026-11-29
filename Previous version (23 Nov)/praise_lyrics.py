"""Praise Lyrics: live animated lyrics from ProPresenter 7 to Resolume Arena.

Follows the live ProPresenter slide, draws it with the engine in web/, and sends
the result as an NDI source with a transparent background. Standard library only.
"""
import ctypes
import http.client
import json
import os
import queue
import re
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "web")
SETTINGS = os.path.join(HERE, "settings.json")
PORT = int(os.environ.get("PRAISE_PORT", "8777"))
NDI_NAME = os.environ.get("PRAISE_NDI_NAME", "Praise Lyrics")
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

NAMES = ("God Lord Jesus Christ Jehovah Yahweh Yeshua Messiah Emmanuel Immanuel Abba Father King "
         "Hallelujah Alleluia Baba Oluwa Olorun Olodumare Eledumare Eleda Jesu Oba Kabiyesi "
         "Chineke Chukwu Chi Eze Nna Jisos Jizos Ubangiji Yesu Allah Abasi Oghene Osanobua "
         "Osanobwa Osalobua Tamuno").split()

DEFAULTS = {
    "bpm": 120.0, "anchor": 0, "feel": "straight", "energy": "auto", "pattern": "auto", "hold": "auto",
    "big": True, "top": True, "palette": "gold", "topSize": 68, "bigScale": 1.0,
    "width": 2560, "height": 768, "names": NAMES, "ppHost": "127.0.0.1", "ppPort": 0,
}
CHOICES = {
    "feel": {"straight", "triplet"}, "energy": {"auto", "1", "2", "3"},
    "pattern": {"auto", "drum", "answer", "echo", "shout"}, "hold": {"auto", "manual", "1", "2", "4"},
    "palette": {"gold", "fire", "naija", "white"},
}
RANGES = {"bpm": (50, 220), "topSize": (36, 110), "bigScale": (0.5, 1.05), "width": (640, 4096),
          "height": (360, 2160), "ppPort": (0, 65535)}

DEMO = [
    "Daalụ, Chineke\nWe thank you, Lord", "Hallelujah!", "Chineke, ị dị mma", "Baba, a dúpẹ́ o (x3)",
    "Mun gode, Ubangiji\nMun gode, Yesu", "Everybody dance for the Lord\nClap your hands and shout for joy",
    "Olúwa ṣeun", "Our God is good, our God is strong", "Eze! Eze!",
]


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- shared state
class State:
    def __init__(self):
        self.lock = threading.RLock()
        self.cfg = dict(DEFAULTS)
        try:
            with open(SETTINGS, encoding="utf-8") as f:
                self.apply(json.load(f))
        except (OSError, ValueError):
            pass
        self.cfg["anchor"] = int(time.time() * 1000)
        self.slide = {"id": 0, "text": ""}
        self.next = 0
        self.taps = []
        self.tap_count = 0
        self.demo = False
        self.pp = {"ok": False, "note": "Looking for ProPresenter"}
        self.ndi = {"ok": False, "note": "Starting", "fps": 0, "viewers": 0}
        self.clients = []
        self._save = None

    def apply(self, data):
        for k, v in data.items():
            if k in CHOICES:
                if str(v) in CHOICES[k]:
                    self.cfg[k] = str(v)
            elif k in RANGES:
                lo, hi = RANGES[k]
                v = min(hi, max(lo, float(v)))
                self.cfg[k] = v if isinstance(DEFAULTS[k], float) else int(v)
            elif k in ("big", "top"):
                self.cfg[k] = bool(v)
            elif k == "names" and isinstance(v, list):
                self.cfg[k] = [str(x)[:40] for x in v][:200]
            elif k == "ppHost" and re.fullmatch(r"[A-Za-z0-9.\-]{1,80}", str(v)):
                self.cfg[k] = str(v)

    def set(self, data):
        with self.lock:
            if "bpm" in data:
                now = int(time.time() * 1000)
                old = self.cfg["bpm"]
                self.apply({"bpm": data["bpm"]})
                beat = (now - self.cfg["anchor"]) * old / 60000
                self.cfg["anchor"] = now - beat * 60000 / self.cfg["bpm"]
                data = {k: v for k, v in data.items() if k != "bpm"}
            self.apply(data)
            self.save_soon()
        self.push()

    def save_soon(self):
        if self._save:
            self._save.cancel()
        self._save = threading.Timer(1.0, self.save)
        self._save.daemon = True
        self._save.start()

    def save(self):
        with self.lock:
            data = {k: v for k, v in self.cfg.items() if k != "anchor"}
        try:
            with open(SETTINGS, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=1, ensure_ascii=False)
        except OSError as e:
            log("Could not save settings:", e)

    def tap(self, t):
        with self.lock:
            if self.taps and (t - self.taps[-1] > 2000 or t <= self.taps[-1]):
                self.taps, self.tap_count = [], 0
            self.taps = (self.taps + [t])[-9:]
            self.tap_count += 1
            if len(self.taps) >= 3:
                self.cfg["bpm"] = min(220.0, max(50.0, round(60000 * (len(self.taps) - 1) / (self.taps[-1] - self.taps[0]), 1)))
                self.save_soon()
            # Keep the count inside the bar, but put this tap exactly on a beat.
            ms = 60000 / self.cfg["bpm"]
            self.cfg["anchor"] = t - (self.tap_count - 1) * ms
        self.push()

    def downbeat(self, t):
        with self.lock:
            self.cfg["anchor"] = t
        self.push()

    def show(self, text):
        with self.lock:
            self.slide = {"id": self.slide["id"] + 1, "text": text}
        self.push()

    def bump(self):
        with self.lock:
            self.next += 1
        self.push()

    def snapshot(self):
        with self.lock:
            return json.dumps({"cfg": self.cfg, "slide": self.slide, "next": self.next, "demo": self.demo,
                               "pp": self.pp, "ndi": self.ndi}, ensure_ascii=False)

    def push(self):
        msg = self.snapshot()
        with self.lock:
            for q in self.clients:
                q.put(msg)

    def status(self, key, **kw):
        with self.lock:
            cur = getattr(self, key)
            if all(cur.get(k) == v for k, v in kw.items()):
                return
            cur.update(kw)
        self.push()


STATE = State()


# ---------------------------------------------------------------- NDI sender
class SendCreate(ctypes.Structure):
    _fields_ = [("name", ctypes.c_char_p), ("groups", ctypes.c_char_p),
                ("clock_video", ctypes.c_bool), ("clock_audio", ctypes.c_bool)]


class VideoFrame(ctypes.Structure):
    _fields_ = [("xres", ctypes.c_int), ("yres", ctypes.c_int), ("fourcc", ctypes.c_int),
                ("rate_n", ctypes.c_int), ("rate_d", ctypes.c_int), ("aspect", ctypes.c_float),
                ("format", ctypes.c_int), ("timecode", ctypes.c_int64), ("data", ctypes.c_void_p),
                ("stride", ctypes.c_int), ("metadata", ctypes.c_char_p), ("timestamp", ctypes.c_int64)]


RGBA = int.from_bytes(b"RGBA", "little")


def find_ndi():
    places = [os.environ.get(f"NDI_RUNTIME_DIR_V{v}", "") for v in (6, 5)]
    places += [r"C:\Program Files\NDI\NDI 6 Tools\Runtime", r"C:\Program Files\NDI\NDI 5 Tools\Runtime",
               r"C:\Program Files\NDI\NDI 6 Runtime\v6", r"C:\Program Files\Renewed Vision\ProPresenter"]
    for p in places:
        f = os.path.join(p, "Processing.NDI.Lib.x64.dll") if p else ""
        if f and os.path.isfile(f):
            return f
    return None


class NDI:
    def __init__(self, name):
        path = find_ndi()
        if not path:
            raise RuntimeError("NDI is not installed on this computer")
        self.lib = ctypes.WinDLL(path)
        self.lib.NDIlib_initialize.restype = ctypes.c_bool
        self.lib.NDIlib_send_create.argtypes = [ctypes.POINTER(SendCreate)]
        self.lib.NDIlib_send_create.restype = ctypes.c_void_p
        self.lib.NDIlib_send_send_video_async_v2.argtypes = [ctypes.c_void_p, ctypes.POINTER(VideoFrame)]
        self.lib.NDIlib_send_send_video_async_v2.restype = None
        self.lib.NDIlib_send_get_no_connections.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        self.lib.NDIlib_send_get_no_connections.restype = ctypes.c_int
        self.lib.NDIlib_send_destroy.argtypes = [ctypes.c_void_p]
        if not self.lib.NDIlib_initialize():
            raise RuntimeError("NDI could not start")
        self.inst = self.lib.NDIlib_send_create(ctypes.byref(SendCreate(name.encode(), None, False, False)))
        if not self.inst:
            raise RuntimeError("NDI could not create the source (is Praise Lyrics already running?)")
        self.lock = threading.Lock()
        self.pool, self.size, self.last, self.held = [], 0, 0, None
        self.open = {}
        self.times = []

    def take(self, size, n):
        """The buffer for frame n. All strips of a frame share one."""
        with self.lock:
            if size != self.size or n == 1 and 1 not in self.open:
                self.pool, self.open, self.size, self.last = [], {}, size, 0
            if n not in self.open:
                self.open[n] = [self.pool.pop() if self.pool else (ctypes.c_char * size)(), 0]
            return self.open[n][0]

    def finish(self, buf, w, h, n, parts):
        with self.lock:
            entry = self.open.get(n)
            if not entry or entry[0] is not buf:
                return
            entry[1] += 1
            if entry[1] < parts:
                return
            del self.open[n]
            for k in [k for k in self.open if k < n - 8]:
                del self.open[k]
            done = buf
            if n > self.last:
                self.last = n
                frame = VideoFrame(w, h, RGBA, 60000, 1000, w / h, 1, 2 ** 63 - 1, ctypes.addressof(buf), w * 4, None, 0)
                # NDI reads this buffer until the next send, so only the one before it is free again.
                self.lib.NDIlib_send_send_video_async_v2(self.inst, ctypes.byref(frame))
                done, self.held = self.held, buf
                now = time.time()
                self.times = [t for t in self.times if now - t < 2] + [now]
            if done is not None and len(done) == self.size and len(self.pool) < 4:
                self.pool.append(done)

    def fps(self):
        now = time.time()
        with self.lock:
            return round(sum(now - t < 2 for t in self.times) / 2)

    def viewers(self):
        return self.lib.NDIlib_send_get_no_connections(self.inst, 0)


NDI_OUT = None


def ndi_status():
    while True:
        if NDI_OUT:
            STATE.status("ndi", fps=NDI_OUT.fps(), viewers=NDI_OUT.viewers())
        time.sleep(1)


def find_browser():
    roots = [os.environ.get("PROGRAMFILES", ""), os.environ.get("PROGRAMFILES(X86)", ""), os.environ.get("LOCALAPPDATA", "")]
    for tail in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe"):
        for r in roots:
            p = os.path.join(r, tail)
            if r and os.path.isfile(p):
                return p
    return None


class JobLimits(ctypes.Structure):
    _fields_ = [("process_time", ctypes.c_int64), ("job_time", ctypes.c_int64), ("flags", ctypes.c_uint32),
                ("min_set", ctypes.c_size_t), ("max_set", ctypes.c_size_t), ("active", ctypes.c_uint32),
                ("affinity", ctypes.c_size_t), ("priority", ctypes.c_uint32), ("scheduling", ctypes.c_uint32),
                ("io", ctypes.c_uint64 * 6), ("memory", ctypes.c_size_t * 4)]


def make_job():
    """A Windows job that closes the hidden Chrome whenever this program ends, however it ends."""
    k = ctypes.WinDLL("kernel32")
    k.CreateJobObjectW.restype = ctypes.c_void_p
    k.SetInformationJobObject.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
    k.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    job = k.CreateJobObjectW(None, None)
    limits = JobLimits(flags=0x2000 | 0x20, priority=0x8000)  # end with us, and keep Chrome above normal priority
    k.SetInformationJobObject(job, 9, ctypes.byref(limits), ctypes.sizeof(limits))
    return lambda proc: k.AssignProcessToJobObject(job, int(proc._handle))


def run_renderer(stop):
    """Keeps a hidden Chrome running that draws the frames."""
    adopt = make_job()
    exe = find_browser()
    if not exe:
        STATE.status("ndi", ok=False, note="Chrome or Edge was not found")
        return
    profile = os.path.join(os.environ.get("LOCALAPPDATA", HERE), "PraiseLyrics", f"renderer-{PORT}")
    while not stop.is_set():
        p = subprocess.Popen(
            [exe, "--headless=new", "--user-data-dir=" + profile, "--no-first-run", "--no-default-browser-check",
             "--disable-gpu", "--disable-extensions", "--disable-sync", "--mute-audio", "--hide-scrollbars",
             "--disable-background-timer-throttling", "--disable-features=CalculateNativeWinOcclusion,IntensiveWakeUpThrottling", "--disable-renderer-backgrounding",
             "--disable-backgrounding-occluded-windows", "--window-size=640,360",
             f"http://127.0.0.1:{PORT}/output.html?ndi=1"],
            creationflags=NO_WINDOW, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        adopt(p)
        while p.poll() is None and not stop.is_set():
            time.sleep(0.5)
        if stop.is_set():
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], creationflags=NO_WINDOW,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            log("Renderer stopped, starting it again")
            time.sleep(2)


# ---------------------------------------------------------------- ProPresenter
def pp_get(host, port, path, timeout=2):
    c = http.client.HTTPConnection(host, port, timeout=timeout)
    try:
        c.request("GET", path, headers={"Accept": "application/json"})
        r = c.getresponse()
        body = r.read()
        return r.status, body
    finally:
        c.close()


def pp_check(host, port):
    try:
        status, body = pp_get(host, port, "/version", 1.5)
        return status == 200 and "api_version" in json.loads(body)
    except (OSError, ValueError, http.client.HTTPException):
        return False


def pp_find():
    """Finds the ProPresenter network port on this computer. Returns (running, port)."""
    run = lambda *a: subprocess.run(a, capture_output=True, text=True, creationflags=NO_WINDOW, errors="replace").stdout
    # The network port belongs to a helper ("ProPresenter Helper - Network.exe"), not to ProPresenter itself.
    found = re.findall(r'"(ProPresenter[^"]*)","([0-9]+)"', run("tasklist", "/FO", "CSV", "/NH", "/FI", "IMAGENAME eq ProPresenter*"))
    if not any(name == "ProPresenter.exe" for name, _ in found):
        return False, 0
    pids = {pid for _, pid in found}
    for line in run("netstat", "-ano", "-p", "TCP").splitlines():
        f = line.split()
        if len(f) == 5 and f[3] == "LISTENING" and f[4] in pids:
            port = int(f[1].rsplit(":", 1)[1])
            if not 5960 <= port <= 5999 and pp_check("127.0.0.1", port):
                return True, port
    return True, 0


def slide_text(obj):
    obj = obj.get("data", obj) if isinstance(obj, dict) else {}
    cur = obj.get("current") or {}
    return (cur.get("uuid") or "", cur.get("text") or "")


def follow_propresenter():
    last = None
    decoder = json.JSONDecoder()
    while True:
        host, port = STATE.cfg["ppHost"], STATE.cfg["ppPort"]
        if host in ("127.0.0.1", "localhost") and not (port and pp_check(host, port)):
            running, found = pp_find()
            if not found:
                STATE.status("pp", ok=False, note="Turn on Network in ProPresenter preferences" if running else "ProPresenter is not open")
                time.sleep(3)
                continue
            port = found
        if not port:
            STATE.status("pp", ok=False, note="Enter the ProPresenter port")
            time.sleep(2)
            continue
        conn = http.client.HTTPConnection(host, port, timeout=5)
        try:
            conn.request("GET", "/v1/status/slide?chunked=true", headers={"Accept": "application/json"})
            r = conn.getresponse()
            if r.status != 200:
                raise OSError(f"ProPresenter answered {r.status}")
            conn.sock.settimeout(None)
            STATE.status("pp", ok=True, note=f"Connected on port {port}")
            log("Connected to ProPresenter on port", port)
            buf = b""
            while True:
                chunk = r.read1(65536)
                if not chunk:
                    raise OSError("ProPresenter closed the connection")
                buf += chunk
                while True:
                    text = buf.lstrip()
                    if not text:
                        buf = b""
                        break
                    try:
                        s = text.decode("utf-8")
                        obj, end = decoder.raw_decode(s)
                    except (UnicodeDecodeError, ValueError):
                        buf = text
                        break
                    buf = s[end:].encode("utf-8")
                    cur = slide_text(obj)
                    if cur != last:
                        last = cur
                        STATE.demo = False
                        STATE.show(cur[1])
        except (OSError, http.client.HTTPException) as e:
            STATE.status("pp", ok=False, note="Connection lost, trying again")
            log("ProPresenter:", e)
            time.sleep(1)
        finally:
            conn.close()


def run_demo():
    i = 0
    while True:
        if STATE.demo:
            STATE.show(DEMO[i % len(DEMO)])
            i += 1
            words = len(DEMO[(i - 1) % len(DEMO)].split())
            beats = 8 if words <= 4 else 16
            end = time.time() + beats * 60 / STATE.cfg["bpm"]
            while STATE.demo and time.time() < end:
                time.sleep(0.05)
        else:
            i = 0
            time.sleep(0.1)


# ---------------------------------------------------------------- web server
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8"}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True

    def log_message(self, *a):
        pass

    def reply(self, code, body=b"", ctype="application/json"):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        ok = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
        origin = self.headers.get("Origin")
        return self.headers.get("Host") in ok and (origin is None or urlparse(origin).netloc in ok)

    def do_GET(self):
        if not self.local():
            return self.reply(403)
        path = urlparse(self.path).path
        if path == "/events":
            return self.events()
        name = "control.html" if path == "/" else os.path.basename(path)
        full = os.path.join(WEB, name)
        ext = os.path.splitext(name)[1]
        if ext not in TYPES or not os.path.isfile(full):
            return self.reply(404)
        with open(full, "rb") as f:
            self.reply(200, f.read(), TYPES[ext])

    def events(self):
        q = queue.Queue()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        with STATE.lock:
            STATE.clients.append(q)
        q.put(STATE.snapshot())
        try:
            while True:
                try:
                    msg = q.get(timeout=5)
                    while not q.empty():
                        msg = q.get_nowait()
                    self.wfile.write(f"data: {msg}\n\n".encode())
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")
                self.wfile.flush()
        except OSError:
            pass
        finally:
            with STATE.lock:
                STATE.clients.remove(q)

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        url = urlparse(self.path)
        if not self.local():
            self.close_connection = True
            return self.reply(403)
        if url.path == "/frame":
            return self.frame(size, parse_qs(url.query))
        if size > 65536:
            self.close_connection = True
            return self.reply(413)
        try:
            data = json.loads(self.rfile.read(size) or b"{}")
            now = int(time.time() * 1000)
            t = data.get("t", now) if abs(data.get("t", now) - now) < 5000 else now
            if url.path == "/api/set":
                STATE.set(data)
            elif url.path == "/api/tap":
                STATE.tap(t)
            elif url.path == "/api/downbeat":
                STATE.downbeat(t)
            elif url.path == "/api/next":
                STATE.bump()
            elif url.path == "/api/text":
                STATE.demo = False
                STATE.show(str(data.get("text", ""))[:2000])
            elif url.path == "/api/demo":
                STATE.demo = bool(data.get("on"))
                if not STATE.demo:
                    STATE.show("")
            else:
                return self.reply(404)
        except (ValueError, TypeError, AttributeError):
            return self.reply(400)
        self.reply(200, "{}")

    def frame(self, size, qs):
        """One strip of a frame, cut down to the box that has lettering in it."""
        keys = ("w", "h", "n", "parts", "top", "rows", "x", "y", "cw", "ch")
        try:
            w, h, n, parts, top, rows, x, y, cw, ch = (int(qs[k][0]) for k in keys)
            ok = (NDI_OUT and 0 < w <= 4096 and 0 < h <= 2160 and 0 < parts <= 8 and top >= 0 and rows > 0
                  and top + rows <= h and min(x, y, cw, ch) >= 0 and x + cw <= w and y + ch <= rows and size == cw * ch * 4)
        except (KeyError, ValueError):
            ok = False
        if not ok:
            self.close_connection = True
            return self.reply(409)
        data = bytearray(size)
        got, view = 0, memoryview(data)
        while got < size:
            k = self.rfile.readinto(view[got:])
            if not k:
                self.close_connection = True
                return
            got += k
        buf = NDI_OUT.take(w * h * 4, n)
        ctypes.memset(ctypes.addressof(buf) + top * w * 4, 0, rows * w * 4)
        out, line = memoryview(buf).cast("B"), cw * 4
        at = ((top + y) * w + x) * 4
        for src in range(0, size, line or 1):
            out[at:at + line] = view[src:src + line]
            at += w * 4
        out.release()
        NDI_OUT.finish(buf, w, h, n, parts)
        self.reply(204)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 32

    def server_bind(self):
        # Room for a whole frame, so big frames arrive in few pieces.
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8 << 20)
        super().server_bind()

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], OSError):
            super().handle_error(request, client_address)


def main():
    global NDI_OUT
    try:
        server = Server(("127.0.0.1", PORT), Handler)
    except OSError:
        log(f"Port {PORT} is busy. Praise Lyrics is probably already running.")
        webbrowser.open(f"http://localhost:{PORT}/")
        return
    stop = threading.Event()
    if "--no-ndi" in sys.argv:
        STATE.status("ndi", ok=False, note="NDI is switched off")
    else:
        try:
            NDI_OUT = NDI(NDI_NAME)
            STATE.status("ndi", ok=True, note=NDI_NAME)
        except (RuntimeError, OSError) as e:
            STATE.status("ndi", ok=False, note=str(e))
            log("NDI:", e)
    jobs = [follow_propresenter, run_demo, ndi_status]
    if "--no-propresenter" in sys.argv:
        jobs.remove(follow_propresenter)
    for job in jobs:
        threading.Thread(target=job, daemon=True).start()
    renderer = threading.Thread(target=run_renderer, args=(stop,), daemon=True)
    if NDI_OUT:
        renderer.start()
    log(f"Praise Lyrics is running. Control panel: http://localhost:{PORT}/")
    if "--no-open" not in sys.argv:
        threading.Timer(0.8, webbrowser.open, (f"http://localhost:{PORT}/",)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    stop.set()
    if NDI_OUT:
        renderer.join(5)
    STATE.save()


if __name__ == "__main__":
    main()
