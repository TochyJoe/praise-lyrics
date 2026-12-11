"""3.15: the letter pictures make themselves.

While a background loop plays in Resolume, the big words are filled with a picture of that same loop, so they always
match the wall. Nobody has to make the pictures: when the app sees a loop in the Praise or Worship layer, it reads one
frame of the video file, picks its brightest, most colourful part (a busy pattern is zoomed in to a few big shapes),
lifts it so the letters stay brighter than the dimmed wall behind them, and keeps it in loop-pictures\\. A new or
changed video gets a new picture by itself (the picture is named after the file, its size and its time).

The church's first four loops keep their hand-made pictures (Gangan drum -> gangan ...), as before.
"""
import colorsys
import json
import math
import os
import queue
import threading
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "loop-pictures")
RECIPE = 2                  # change when the way pictures are made changes: every picture is made again
SIZE = (1600, 480)          # like the hand-made pictures (web/tex-*.jpg)
WL = (0.2126, 0.7152, 0.0722)

try:
    import cv2
    import numpy as np
    cv2.setNumThreads(1)    # one core: the drawing and the music listener keep the rest
except ImportError:         # (without OpenCV the letters just keep the app's own pictures)
    cv2 = np = None


def key_of(path):
    """The picture's name for this video file as it is now ("auto-1a2b3c4d"), or None if the file is not there."""
    try:
        st = os.stat(path)
    except (OSError, TypeError, ValueError):
        return None
    return "auto-%08x" % (zlib.crc32(f"{RECIPE}|{os.path.normcase(path)}|{st.st_size}|{st.st_mtime_ns}".encode()) & 0xFFFFFFFF)


def frame_of(path, at=0.33):
    """One frame of the video, a third of the way in, as RGB floats 0..1 (None if it cannot be read)."""
    cap = cv2.VideoCapture(path)
    try:
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if n > 3:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * at))
        ok, img = cap.read()
        if not ok or img is None:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ok, img = cap.read()
        if not ok or img is None:
            return None
    finally:
        cap.release()
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 255


def picture(frame):
    """The letter picture made from one frame: (RGB bytes 1600 x 480, bar colour, light colour, busy)."""
    wl = np.array(WL, np.float32)
    h, w = frame.shape[:2]
    f = cv2.resize(frame, (960, max(48, round(960 * h / w))), interpolation=cv2.INTER_AREA)
    fh, fw = f.shape[:2]
    lum = f @ wl
    # how busy the picture is: a pattern (lace, check, cloth) is zoomed in to a few big shapes, a scene is not
    busy = float(np.abs(cv2.Laplacian(cv2.resize(lum, (480, max(24, fh // 2))), cv2.CV_32F, ksize=3)).mean())
    pattern = busy > 0.25
    ww = int(fw * (0.30 if pattern else 0.55))
    wh = int(ww * SIZE[1] / SIZE[0])
    if wh > fh:
        wh, ww = fh, int(fh * SIZE[0] / SIZE[1])
    # the part to use: bright and colourful, with as little near-black (night sky, silhouettes) as possible
    sat = f.max(2) - f.min(2)
    score = lum + 0.5 * sat - 0.6 * (lum < 0.06)
    mean = cv2.boxFilter(score, -1, (ww, wh), normalize=True, borderType=cv2.BORDER_REPLICATE)
    y0, y1, x0, x1 = wh // 2, fh - (wh - wh // 2), ww // 2, fw - (ww - ww // 2)
    inner = mean[y0:y1 + 1, x0:x1 + 1]
    if inner.size:
        cy, cx = np.unravel_index(int(np.argmax(inner)), inner.shape)
        cy, cx = cy + y0, cx + x0
    else:
        cy, cx = fh // 2, fw // 2
    # the same part, cut from the full-size frame
    k = w / fw
    X0, Y0 = int(max(0, (cx - ww / 2) * k)), int(max(0, (cy - wh / 2) * (h / fh)))
    X1, Y1 = int(min(w, X0 + ww * k)), int(min(h, Y0 + wh * (h / fh)))
    x = cv2.resize(frame[Y0:Y1, X0:X1], SIZE, interpolation=cv2.INTER_AREA)
    # lifted: the brightest part near white, the middle up to a set brightness, a little more colour, and nothing
    # darker than the floor, so every part of a letter stays brighter than the wall
    x = np.clip(x / max(float(np.percentile(x @ wl, 99.6)), 0.05) * 0.98, 0, 1)
    # near-black parts (gaps between stripes, silhouettes of palms and roofs) take the colour of the bright parts
    # around them, so no letter is left with a dark hole in it
    lit = np.clip((x @ wl - 0.06) / 0.20, 0, 1)[..., None]
    soft = lambda a: cv2.GaussianBlur(a, (0, 0), 40)
    fill = soft(x * lit) / np.maximum(soft(np.repeat(lit, 3, axis=2)), 1e-3)
    x = x + (np.clip(fill, 0, 1) - x) * (1 - lit) * 0.85
    m = float((x @ wl).mean())
    target, floor = (0.52, 0.35) if pattern else (0.45, 0.20)
    x = np.clip(x, 1e-4, 1) ** (math.log(target) / math.log(min(max(m, 1e-3), 0.95)))
    gray = (x @ wl)[..., None]
    x = np.clip(gray + (x - gray) * 1.15, 0, 1)
    x = floor + (1 - floor) * x
    lum = x @ wl
    top = x[lum >= np.percentile(lum, 80)].mean(0)
    avg = x.reshape(-1, 3).mean(0)
    hexc = lambda c: "#%02X%02X%02X" % tuple(int(round(255 * float(min(1, max(0, v))))) for v in c)
    return (x * 255 + 0.5).astype(np.uint8), hexc(avg / max(float(avg @ wl), 1e-3) * 0.22), hexc(0.55 * top + 0.45), busy


def make(path):
    """Makes the picture of this video (if it is not made yet). Returns its info, or None."""
    key = key_of(path)
    if not key or cv2 is None:
        return None
    got = ready(path)
    if got:
        return got
    frame = frame_of(path)
    if frame is None:
        return None
    pic, bar, hi, busy = picture(frame)
    os.makedirs(CACHE, exist_ok=True)
    jpg, info = os.path.join(CACHE, f"tex-{key}.jpg"), os.path.join(CACHE, f"{key}.json")
    ok, data = cv2.imencode(".jpg", cv2.cvtColor(pic, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    if not ok:
        return None
    for name, body in ((jpg, data.tobytes()), (info, json.dumps({"key": key, "bar": bar, "hi": hi, "busy": round(busy, 4),
                                                                   "file": os.path.basename(path)}).encode())):
        with open(name + ".part", "wb") as fh:
            fh.write(body)
        os.replace(name + ".part", name)   # the info last: a picture is only used once both are there
    return ready(path)


_READY = {}


def ready(path):
    """The picture of this video if it has been made: {"key", "bar", "hi", "busy"}, else None (cheap: remembered).
    busy (3.18): how busy the loop's pattern is, 0 calm .. about 0.7 (the lace); busy loops are dimmed under lyrics."""
    key = key_of(path)
    if not key:
        return None
    got = _READY.get(key)
    if got is None:
        try:
            with open(os.path.join(CACHE, f"{key}.json"), encoding="utf-8") as fh:
                d = json.load(fh)
            if os.path.isfile(os.path.join(CACHE, f"tex-{key}.jpg")):
                got = _READY[key] = {"key": key, "bar": d["bar"], "hi": d["hi"], "busy": float(d.get("busy", 0.0))}
        except (OSError, ValueError, KeyError):
            return None
    return got


def file_for(name):
    """The file to serve for /tex-auto-....jpg, or None."""
    if name.startswith("tex-auto-") and name.endswith(".jpg") and len(name) == len("tex-auto-00000000.jpg"):
        full = os.path.join(CACHE, name)
        return full if os.path.isfile(full) else None
    return None


_ROPE = {}
GOLD = (1.0, 0.82, 0.55)   # warm gold, for a picture with no clear colour


def rope_colour(picture):
    """3.16: the rope light's colour from a loop's letter picture (RGB 0..255): its strongest colour, as a clear light
    colour (full brightness, some saturation). A grey picture gives warm gold."""
    x = cv2.resize(picture, (320, 96), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    hsv = cv2.cvtColor(x, cv2.COLOR_RGB2HSV)
    h, s, val = hsv[..., 0] / 360 * 2 * math.pi, hsv[..., 1], hsv[..., 2]
    wgt = (s * val) ** 2
    if wgt.sum() < 1e-3 * wgt.size:
        return GOLD
    hue = math.atan2(float((np.sin(h) * wgt).sum()), float((np.cos(h) * wgt).sum())) % (2 * math.pi) / (2 * math.pi)
    sat = float((s * wgt).sum() / wgt.sum())
    return colorsys.hsv_to_rgb(hue, min(0.75, max(0.40, sat * 1.25)), 1.0)


def rope_of(key, web):
    """The rope light's colour for the picture inside the letters (a key: auto-..., gangan, nebula ...), as Resolume
    takes a colour ("#rrggbbff"). Kept once worked out; a picture not made yet gives gold for now and is tried again."""
    if key in _ROPE:
        return _ROPE[key]
    path = file_for(f"tex-{key}.jpg") or os.path.join(web, f"tex-{key}.jpg")
    col, found = GOLD, False
    if cv2 is not None and key and os.path.isfile(path):
        img = cv2.imread(path)
        if img is not None:
            col, found = rope_colour(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)), True
    out = "#%02x%02x%02xff" % tuple(max(0, min(255, round(c * 255))) for c in col)
    if found:
        _ROPE[key] = out
    return out


# 3.21: the edge light's second colour, from the playing loop itself (any loop: nothing is chosen by hand). Picked
# from three frames across the video, once a video, in the background (None until then: the light keeps one colour).
def _cdist(a, b):
    d = np.abs(np.asarray(a, np.float32) - b) % 360
    return np.minimum(d, 360 - d)


def second_colour(frames, main_rgb, mode):
    """The loop's second colour (r, g, b 0..1, a clear light colour like looppics.rope_colour gives): another colour of
    its picture, a peak of its own at least 25 degrees of hue from the main one. Looked for twice: among its vivid
    colours (the red diamonds on ivory cloth) and among the colours that cover a lot of it (a soft violet sky over a
    sunset). Strong opposites are softened for Praise; Worship takes only a close shade (within 40 degrees). A loop of
    one colour gets a close shade of it: warm loops (earth, wood, bronze) toward gold, never toward pink; others the
    way the loop's own colours lean. Returns (colour, found in the loop)."""
    hs, ss, wq, wl = [], [], [], []
    for fr in frames:
        x = cv2.resize(fr, (320, 96), interpolation=cv2.INTER_AREA).astype(np.float32)
        hsv = cv2.cvtColor(x, cv2.COLOR_RGB2HSV)
        h, sat, val = hsv[..., 0].ravel(), hsv[..., 1].ravel(), hsv[..., 2].ravel()
        ok = (sat > 0.18) & (val > 0.12)
        hs.append(h); ss.append(sat); wq.append((sat * val) ** 2 * ok); wl.append(sat * val * ok)
    h, sat, wq, wl = (np.concatenate(x) for x in (hs, ss, wq, wl))
    mh, ms, _ = colorsys.rgb_to_hsv(*[float(c) for c in main_rgb])
    mh *= 360
    centres = np.arange(36) * 10 + 5.0
    mb = int(mh // 10) % 36
    best, score = None, 0.0
    for wt, floor in ((wq, 0.10), (wl, 0.08)):
        hist = np.bincount((h // 10).astype(int) % 36, weights=wt, minlength=36)
        hist = hist / max(1e-9, hist.max())
        for i in range(36):
            if hist[i] < floor or hist[i] < hist[i - 1] or hist[i] < hist[(i + 1) % 36]:
                continue
            d = float(_cdist(centres[i], mh))
            if d < 25:
                continue
            # its own colour, not the main one's shoulder: a valley between the two
            step = 1 if (i - mb) % 36 <= 18 else -1
            between = [hist[(mb + step * k) % 36] for k in range(1, (step * (i - mb)) % 36)]
            if between and min(between) > 0.65 * hist[i]:
                continue
            sc = hist[i] * (1.0 if d <= 120 else 0.6)
            if sc > score:
                best, score = i, sc
    d, h2, s2 = 0.0, mh, ms
    if best is not None:
        sel = _cdist(h, centres[best]) <= 15
        a = np.radians(h[sel])
        h2 = float(np.degrees(np.arctan2((np.sin(a) * wl[sel]).sum(), (np.cos(a) * wl[sel]).sum())) % 360)
        s2 = float(min(0.75, max(0.40, (sat[sel] * wl[sel]).sum() / max(1e-6, wl[sel].sum()) * 1.25)))
        d = float(_cdist(h2, mh))
    if best is None or (mode != "praise" and d > 40):
        m = mh - 360 if mh > 300 else mh
        if m < 60:   # warm: toward gold (48 degrees), and a loop already gold toward orange; never pink, never lemon
            h2 = (m + max(-22.0, min(22.0, 48 - m)) if abs(48 - m) >= 12 else m - 18) % 360
        elif best is not None:
            h2 = (mh + (22 if (h2 - mh) % 360 < 180 else -22)) % 360
        else:
            off = (centres - mh + 180) % 360 - 180
            hist = np.bincount((h // 10).astype(int) % 36, weights=wl, minlength=36)
            h2 = (mh + (22 if hist[(off > 10) & (off <= 60)].sum() >= hist[(off < -10) & (off >= -60)].sum() else -22)) % 360
        s2, d, best = ms, 22.0, None
    if mode == "praise" and d > 120:
        s2 *= 0.7                                      # strong opposites, softened (never Christmas lights)
    return colorsys.hsv_to_rgb(h2 / 360, s2, 1.0), best is not None


_SECOND, _FRAMES = {}, {}


def second_of(path, main_rgb, mode):
    """The edge light's second colour (r, g, b 0..1) for the loop at `path` with main colour `main_rgb`, or None while
    it is being worked out. The three frames are read once a video (small), the colour once per main colour and mode."""
    if cv2 is None or not path:
        return None
    key = (path, tuple(round(float(c), 3) for c in main_rgb), mode)
    if key in _SECOND:
        return _SECOND[key]
    _SECOND[key] = None

    def work():
        try:
            if path not in _FRAMES:
                fr = [frame_of(path, a) for a in (0.15, 0.5, 0.85)]
                _FRAMES[path] = [cv2.resize(f, (320, 96), interpolation=cv2.INTER_AREA) for f in fr if f is not None]
            _SECOND[key] = second_colour(_FRAMES[path], main_rgb, mode)[0] if _FRAMES[path] else tuple(main_rgb)
        except Exception:
            _SECOND[key] = tuple(main_rgb)
    threading.Thread(target=work, daemon=True).start()
    return None


class Maker:
    """Makes the pictures one at a time in the background, at low priority, each video once."""

    def __init__(self):
        self.q, self.seen = queue.Queue(), set()
        self.done = None   # called after each picture is made (the app then tells the wall straight away)
        threading.Thread(target=self.run, daemon=True).start()

    def want(self, paths):
        for p in paths:
            k = key_of(p) if p else None
            if k and k not in self.seen:
                self.seen.add(k)
                if not ready(p):
                    self.q.put(p)

    def run(self):
        try:
            import ctypes
            ctypes.windll.kernel32.SetThreadPriority(ctypes.windll.kernel32.GetCurrentThread(), -2)   # lowest
        except (AttributeError, OSError):
            pass
        while True:
            p = self.q.get()
            try:
                if make(p) and self.done:
                    self.done()
            except Exception as e:   # (a video OpenCV cannot read just keeps the app's own pictures)
                print(f"Letter picture for {os.path.basename(p)} not made: {e}")


MAKER = Maker() if cv2 is not None else None
