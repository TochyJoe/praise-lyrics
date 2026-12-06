"""How smoothly a web folder draws the wall, measured with the test copy's own hidden renderer (the same Chrome, flags,
drawing workers and frame assembly as the live app), but nothing goes out: a stand-in for NDI only counts the frames.
No ProPresenter, no Resolume, no music; settings are a temp copy of the live settings.json.
    python tools/wall_bench.py <web folder> <label> [seconds per slide]
Prints, for each test slide: frames a second, frames skipped while moving, and the longest wait."""
import os
import shutil
import sys
import tempfile
import threading
import time

WEB, LABEL = sys.argv[1], sys.argv[2]
SECS = float(sys.argv[3]) if len(sys.argv) > 3 else 12
PORT = 8794
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(tempfile.gettempdir(), "praise-wall-bench")
os.makedirs(TMP, exist_ok=True)
shutil.copy2(os.path.join(PROJECT, "settings.json"), os.path.join(TMP, "settings.json"))
os.environ["PRAISE_SETTINGS"] = os.path.join(TMP, "settings.json")
os.environ["PRAISE_LEARNED"] = os.path.join(TMP, "learned.json")
os.environ["PRAISE_PORT"] = str(PORT)
DEV_NAME = os.environ.get("PRAISE_DEV", "dev-3.12")   # the test copy (a folder under %LOCALAPPDATA%\\PraiseLyrics)
DEV = os.path.join(os.environ["LOCALAPPDATA"], "PraiseLyrics", DEV_NAME)
if not os.path.isdir(DEV):
    DEV = os.path.join(os.environ["LOCALAPPDATA"], "Packages", "Claude_pzs8sxrjxfjjc", "LocalCache", "Local", "PraiseLyrics", DEV_NAME)
sys.path.insert(0, DEV)
import praise_lyrics as P  # noqa: E402

P.WEB = WEB
SENT = []


class FakeLib:
    @staticmethod
    def NDIlib_send_send_video_async_v2(*a):
        SENT.append(time.time())

    @staticmethod
    def NDIlib_send_get_no_connections(*a):
        return 1


ndi = P.NDI.__new__(P.NDI)
ndi.lib, ndi.inst, ndi.lock = FakeLib(), None, threading.Lock()
ndi.pool, ndi.size, ndi.last, ndi.held, ndi.open, ndi.times, ndi.gaps = [], 0, 0, None, {}, [], []
ndi.last_busy = ndi.last_when = 0.0
P.NDI_OUT = ndi
server = P.Server(("127.0.0.1", PORT), P.Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
stop = threading.Event()
threading.Thread(target=P.run_renderer, args=(stop,), daemon=True).start()

t0 = time.time()
while not SENT and time.time() - t0 < 40:
    time.sleep(0.2)
print(f"[{LABEL}] first frame after {time.time() - t0:.1f} s", flush=True)
TESTS = [("worship", "Yeshua"), ("worship", "You are worthy\nYou are worthy"), ("worship", "Jesus\nJesus"), ("worship", "Great is Your faithfulness"),
         ("praise", "Every praise\nIs to our God"), ("praise", "Jesus\nYou are worthy")]
try:
    P.STATE.set({"mode": "worship", "big": True, "top": False})
    time.sleep(2)
    for mode, text in TESTS:
        P.STATE.set({"mode": mode})
        P.STATE.show(text, real=False)
        look = P.STATE.slide.get("look")
        time.sleep(3)                                   # let the slide arrive and its pictures be made
        a, g0 = time.time(), len(ndi.gaps)
        time.sleep(SECS)
        b = time.time()
        with ndi.lock:
            gaps = [x for x in ndi.gaps if a <= x[0] <= b]
        frames = sum(a <= t <= b for t in SENT)
        late = sum(x[2] for x in gaps)
        worst = max((x[1] for x in gaps), default=0)
        print(f"[{LABEL}] {mode:7} {text.splitlines()[0][:26]:26} look {look or '-':10} {frames / (b - a):5.1f} fps  "
              f"skipped {late / (b - a) * 60:6.0f}/min  worst {worst * 1000:4.0f} ms", flush=True)
finally:
    stop.set()
    time.sleep(3)
