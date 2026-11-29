"""Run the scene listener (scenes.py) over a recording, exactly as it would hear it live (piece by piece, only the
past), and save what it heard next to the recording: <name> - scenes.json.

    python preview/scenes_offline.py "C:\\Users\\tochy\\Videos\\Praise Recordings\\Tests\\Afro Praise Medley - sound.wav"
"""
import ctypes
import json
import os
import sys
import time
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scenes  # noqa: E402

COLS = ["t", "family", "scene", "fast", "slow", "bpm", "steady", "trend", "sustain", "bright", "kick", "snare", "hat"]


def main(path):
    try:   # a quiet neighbour: below normal priority, so ProPresenter and Resolume always come first
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass
    w = wave.open(path, "rb")
    assert w.getframerate() == scenes.SR and w.getsampwidth() == 2, (w.getframerate(), w.getsampwidth())
    ch = w.getnchannels()
    sc = scenes.Scenes()
    t0 = time.perf_counter()
    step = int(scenes.SR * 0.04)          # 40 ms pieces, like the live input
    while True:
        raw = w.readframes(step)
        if not raw:
            break
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        if ch > 1:
            x = x.reshape(-1, ch).mean(1)
        sc.feed(x)
    took = time.perf_counter() - t0
    dur = w.getnframes() / scenes.SR
    out = os.path.splitext(path)[0].replace(" - sound", "") + " - scenes.json"
    sc.events.sort()
    json.dump({"file": os.path.basename(path), "duration": round(dur, 2), "cols": COLS, "timeline": sc.timeline,
               "events": sc.events}, open(out, "w", encoding="utf-8"), separators=(",", ":"))
    print(f"{os.path.basename(path)}: {dur / 60:.1f} min heard in {took:.1f} s ({took / dur * 100:.1f}% of real time) -> {os.path.basename(out)}")


if __name__ == "__main__":
    main(sys.argv[1])
