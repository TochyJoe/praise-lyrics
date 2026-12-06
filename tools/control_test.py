"""A test copy's control page on that copy's own app logic (its State and web handler), with nothing else started:
no drawing workers, no NDI, no ProPresenter, no Resolume director. Settings and learned times go to a temp folder.
    python tools/control_test.py [port]   (launch.json: control-test; PRAISE_DEV=dev-3.13 picks another test copy)
The test box on the page shows slides through the copy's real rules (looks, name moments, verses on the top line)."""
import os
import sys
import tempfile
from http.server import ThreadingHTTPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8795
TMP = os.path.join(tempfile.gettempdir(), "praise-control-test")
os.makedirs(TMP, exist_ok=True)
os.environ["PRAISE_SETTINGS"] = os.path.join(TMP, "settings.json")
os.environ["PRAISE_LEARNED"] = os.path.join(TMP, "learned.json")
os.environ["PRAISE_PORT"] = str(PORT)
DEV_NAME = os.environ.get("PRAISE_DEV", "dev-3.12")   # the test copy (a folder under %LOCALAPPDATA%\\PraiseLyrics)
DEV = os.path.join(os.environ["LOCALAPPDATA"], "PraiseLyrics", DEV_NAME)
if not os.path.isdir(DEV):   # a process started outside the Claude app sees the test copy at its real place
    DEV = os.path.join(os.environ["LOCALAPPDATA"], "Packages", "Claude_pzs8sxrjxfjjc", "LocalCache", "Local", "PraiseLyrics", DEV_NAME)
sys.path.insert(0, DEV)
import praise_lyrics as P  # noqa: E402  (the test copy's; importing it starts nothing)

P.STATE.pp = {"ok": True, "note": "Pretend ProPresenter (test)"}
P.STATE.ndi = {"ok": True, "note": "Test", "fps": 60, "viewers": 1, "late": 0, "worst": 0}
print("control test of", DEV_NAME, "on", PORT, "settings in", TMP, flush=True)
ThreadingHTTPServer(("127.0.0.1", PORT), P.Handler).serve_forever()
