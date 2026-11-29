"""The dev-3.11 control page with a pretend app behind it (no renderer, no NDI, no ProPresenter, no Resolume).
Pressing a section, Manual or Skip intro changes the pretend Resolume status the way the real director reports it.
    python preview/control_3_11.py [port]   (launch.json: control-311)"""
import http.server
import json
import os
import queue
import sys
import threading
import time

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8798
DEV = os.path.join(os.environ["LOCALAPPDATA"], "PraiseLyrics", "dev-3.11")
WEB = os.path.join(DEV, "web")
sys.path.insert(0, DEV)
src = open(os.path.join(DEV, "praise_lyrics.py"), encoding="utf-8").read()
start = src.index("DEFAULTS = {")
ns = {"NAMES": [], "os": os, "VIDEOS": ""}
exec(src[start:src.index("BACKGROUNDS =", start)], ns)
VERSION = src.split('VERSION = "')[1].split('"')[0]
LOCK = threading.Lock()
CFG = {**ns["DEFAULTS"], "resolume": "auto", "mode": "worship"}
RSD = {"ok": True, "note": "Running: Gele", "bg": True, "clip": "Gele", "deck": "pw", "intro": ""}
CLIENTS = []


def snap():
    return json.dumps({"version": VERSION, "cfg": {**CFG, "holes": False, "loopTheme": ""}, "slide": {"id": 1, "text": "", "mode": "worship"},
                       "demo": False, "pp": {"ok": True, "note": "Pretend ProPresenter"}, "ndi": {"ok": True, "fps": 60, "viewers": 1, "late": 0},
                       "rs": {"ok": False, "note": "Off"}, "music": {"ok": False, "on": False, "note": "Off"}, "mode": "worship", "rsd": RSD, "bar": "drums"})


def push():
    m = snap()
    for q in CLIENTS:
        q.put(m)


def later(delay, **kw):
    def go():
        time.sleep(delay)
        with LOCK:
            RSD.update(kw)
            push()
    threading.Thread(target=go, daemon=True).start()


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=WEB, **k)

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path.startswith("/events"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            q = queue.Queue()
            with LOCK:
                CLIENTS.append(q)
                q.put(snap())
            try:
                while True:
                    try:
                        self.wfile.write(f"data: {q.get(timeout=10)}\n\n".encode())
                    except queue.Empty:
                        self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
            except OSError:
                with LOCK:
                    CLIENTS.remove(q)
            return
        if self.path.startswith("/api/music/"):
            body = b"[]"
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        data = json.loads(self.rfile.read(n) or b"{}")
        with LOCK:
            if self.path == "/api/set":
                old = CFG["mode"]
                CFG.update({k: v for k, v in data.items() if k in CFG})
                if "mode" in data:
                    back = RSD["deck"] in ("away", "fadeout")
                    if CFG["intros"] and data["mode"] in ("call", "praise", "worship") and (back or data["mode"] != old):
                        steps = ["DC Angels logo"] + (["Praise hype"] if data["mode"] == "praise" else [])
                        bg = "Praise" if data["mode"] == "praise" else "Worship"
                        RSD.update(deck="pw", intro=steps[0], note="Intro: " + ", then ".join(steps + [f"the {bg} background"]))
                        later(5, intro="Praise hype" if len(steps) > 1 else "", note=f"Intro: Praise hype, then the {bg} background" if len(steps) > 1 else "Running: Gele")
                        if len(steps) > 1:
                            later(35, intro="", note="Running: Akwete")
                    else:
                        RSD.update(deck="pw", intro="", note="Running: Akwete" if data["mode"] == "praise" else "Running: Gele")
            elif self.path == "/api/resolume/cmd":
                if data.get("do") == "manual":
                    RSD.update(deck="fadeout", intro="", note="Fading out to the Manual deck")
                    later(4, deck="away", note="Handed over to the Manual deck. Pick a section on this page to bring Praise & Worship back")
                elif data.get("do") == "skip":
                    RSD.update(intro="", note="Running: Akwete")
            push()
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"{}")


http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
