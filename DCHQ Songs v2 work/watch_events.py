"""Sample http://127.0.0.1:8777/events every 30 s for N minutes. Logs slide id, song, section and a hash of the
slide text (never the words). Exits 1 as soon as the slide changes, 0 if it stays the same (or empty) throughout."""
import hashlib
import json
import sys
import time
import urllib.request

MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 15
URL = "http://127.0.0.1:8777/events"


def sample():
    with urllib.request.urlopen(URL, timeout=10) as r:
        buf = b""
        while True:
            line = r.readline()
            if not line:
                return None
            if line.startswith(b"data:"):
                buf = line[5:].strip()
                break
    d = json.loads(buf)
    s = d.get("slide") or {}
    text = (s.get("text") or "").strip()
    return s.get("id"), hashlib.sha1(text.encode("utf-8")).hexdigest()[:10] if text else "", s.get("song"), s.get("section")


start = time.time()
first = None
n = 0
while time.time() - start < MINUTES * 60:
    try:
        cur = sample()
    except Exception as e:  # noqa: BLE001
        cur = ("error", str(e)[:60], None, None)
    n += 1
    stamp = time.strftime("%H:%M:%S")
    print(f"{stamp} id={cur[0]} text={cur[1] or 'EMPTY'} song={cur[2]} section={cur[3]}", flush=True)
    key = (cur[0], cur[1])
    if first is None:
        first = key
    elif key != first and cur[1] != "" and cur[0] != "error":
        print(f"{stamp} CHANGED from {first} to {key}: looks live", flush=True)
        sys.exit(1)
    elif key != first and cur[1] == "":
        print(f"{stamp} CLEARED: slide went from {first} to empty (someone cleared it)", flush=True)
        sys.exit(2)
    time.sleep(30)
print(f"done: {n} samples over {MINUTES} min, slide unchanged or empty throughout", flush=True)
sys.exit(0)
