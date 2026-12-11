"""Rope-light frame around the LED wall (preview for Praise Lyrics 3.16).

A thin rope of small lights runs around the edge of the wall, with rounded corners. It is drawn white on black, so
Resolume can play it on a layer of its own (blend Add: black adds nothing, the lights add light, as real lights do),
above the lyrics. The app then tints it with the colour of the loop that is playing and sets its brightness for the
moment of the song. Five looks, one for each kind of moment:

  praise  glow    calm (intro, verse, the band quiet): all lights on, soft, a slow shimmer
          chase   the band in its groove: on every "1" a light runs from the bottom centre up both sides and meets at
                  the top centre at the end of the bar
          peak    build and peak: every beat a soft pulse through all the lights, and the run twice a bar
  worship breathe all lights very faint, breathing slowly (8 s)
          swell   the band swells: a little brighter, and one soft light carried slowly round the frame (16 s a round)

Praise looks are 16 beats (8 s at 120 BPM, like the praise loops, played with BPM Sync so they follow the band's
tempo); worship looks are 16 s and follow no beat.

    python tools/rope_frames.py --preview [folder]    stills and two short clips over the Delta loops (half size)
    python tools/rope_frames.py --render [looks]      the clips for Resolume (DXV .mov, 2560x768, 60 fps), into
                                                      Videos\Praise Backgrounds\Rope light (all five when none named)

Runs at idle priority with one thread: ProPresenter, Resolume and Praise Lyrics always come first.
"""
import colorsys
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np

W, H, FPS = 2560, 768, 60
f32 = np.float32
TAU = 2 * math.pi
BPM = 120.0
BEAT = 60.0 / BPM
INSET, RADIUS, SPACING = 14, 36, 28          # px at full size: the rope's distance from the edge, its corners, its lights
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from looppics import rope_colour  # noqa: E402  (the app's own: the preview and the wall pick the same colour)
LOOPS = os.path.join(os.path.expanduser("~"), "Videos", "Praise Backgrounds", "Delta")
OUT = os.path.join(os.path.expanduser("~"), "Videos", "Praise Backgrounds", "Rope light")


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    cv2.setNumThreads(1)


# ------------------------------------------------------------------------------------------------------------- the rope
def rope(scale=1.0):
    """The lights along a rounded rectangle, from the bottom centre: their places (n, 2), and how far along each is from
    the bottom centre, the short way round (0 at the bottom centre, 1 at the top centre), and round the whole frame
    clockwise from the bottom centre (0..1)."""
    w, h, i, r = W * scale, H * scale, INSET * scale, RADIUS * scale
    straight = [w / 2 - i - r, h - 2 * i - 2 * r, w - 2 * i - 2 * r, h - 2 * i - 2 * r, w / 2 - i - r]
    arc = math.pi * r / 2
    total = sum(straight) + 4 * arc
    n = 2 * round(total / (SPACING * scale) / 2)          # even, so the bottom and top centres both have a light
    pts, s_all = [], np.arange(n) * total / n

    def at(s):
        # bottom (centre to right corner), corner, right side (up), corner, top (right to left), corner, left side (down),
        # corner, bottom (left corner to centre); clockwise on the screen means leftwards along the bottom first, but either
        # way is the same for these looks, so it goes right first
        x0, y0 = w / 2, h - i
        segs = [("line", (x0, y0), (w - i - r, h - i)), ("arc", (w - i - r, h - i - r), math.pi / 2, 0.0),
                ("line", (w - i, h - i - r), (w - i, i + r)), ("arc", (w - i - r, i + r), 0.0, -math.pi / 2),
                ("line", (w - i - r, i), (i + r, i)), ("arc", (i + r, i + r), -math.pi / 2, -math.pi),
                ("line", (i, i + r), (i, h - i - r)), ("arc", (i + r, h - i - r), math.pi, math.pi / 2),
                ("line", (i + r, h - i), (x0, h - i))]
        for sg in segs:
            if sg[0] == "line":
                (ax, ay), (bx, by) = sg[1], sg[2]
                ln = math.hypot(bx - ax, by - ay)
                if s <= ln:
                    k = s / ln if ln else 0
                    return ax + (bx - ax) * k, ay + (by - ay) * k
                s -= ln
            else:
                (cx, cy), a0, a1 = sg[1], sg[2], sg[3]
                if s <= arc:
                    a = a0 + (a1 - a0) * s / arc
                    return cx + r * math.cos(a), cy + r * math.sin(a)
                s -= arc
        return x0, h - i

    pts = np.array([at(s) for s in s_all], f32)
    round_ = (s_all / total).astype(f32)
    short = (np.minimum(s_all, total - s_all) / (total / 2)).astype(f32)
    return pts, short, round_


# ------------------------------------------------------------------------------------------------------------ the looks
def _rand(n, seed):
    return np.random.default_rng(seed).random(n).astype(f32)


def comet(u, head):
    """A run of light along the rope: sharp in front, a soft tail behind. u and head: 0..1 from the bottom centre."""
    ahead = np.exp(-((u - head) / 0.018) ** 2)
    behind = np.exp(-np.maximum(head - u, 0) / 0.10) * (u <= head)
    return np.maximum(ahead, behind).astype(f32)


def run_head(ph):
    """Where the run is, a fraction of the way into its bar: off fast on the "1", easing into the top centre."""
    return 1 - (1 - ph) ** 1.5


class Look:
    title, seconds, bpm_sync = "", 8.0, True

    def __init__(self, n, short, round_):
        self.n, self.u, self.o = n, short, round_
        self.k = 1 + (_rand(n, 7) * 3).astype(int)         # each light shimmers 1, 2 or 3 times a loop (so it loops)
        self.phase = _rand(n, 11) * TAU

    def bright(self, t):
        raise NotImplementedError


class Glow(Look):
    title = "Rope light - Praise glow"

    def bright(self, t):
        q = t / self.seconds
        shimmer = 0.10 * np.sin(TAU * self.k * q + self.phase)
        drift = 0.05 * np.sin(TAU * (3 * self.u - 2 * q))
        return 0.45 + shimmer + drift


class Chase(Look):
    title = "Rope light - Praise chase"

    def bright(self, t):
        bar = 4 * BEAT
        ph = (t % bar) / bar
        beat_ph = (t % BEAT) / BEAT
        base = 0.30 + 0.07 * math.exp(-beat_ph * 6)        # every beat the rope lifts a little
        return base + 0.70 * comet(self.u, run_head(ph))


class Peak(Look):
    title = "Rope light - Praise peak"

    def bright(self, t):
        half = 2 * BEAT
        ph = (t % half) / half
        pulse = math.exp(-((t % BEAT) / BEAT) * 5)
        return 0.45 + 0.30 * pulse + 0.60 * comet(self.u, run_head(ph))


class Breathe(Look):
    title, seconds, bpm_sync = "Rope light - Worship breathe", 16.0, False

    def bright(self, t):
        breath = 0.5 - 0.5 * math.cos(TAU * t / 8.0)
        return 0.24 + 0.14 * breath + 0.03 * np.sin(TAU * (2 * self.u + t / 16.0) + self.phase * 0.2)


class Swell(Look):
    title, seconds, bpm_sync = "Rope light - Worship swell", 16.0, False

    def bright(self, t):
        breath = 0.5 - 0.5 * math.cos(TAU * t / 8.0)
        at = t / 16.0                                       # one round in 16 s
        d = np.abs(self.o - at)
        d = np.minimum(d, 1 - d)
        carried = np.exp(-(d / 0.05) ** 2)
        return 0.28 + 0.08 * breath + 0.40 * carried


LOOKS = {"glow": Glow, "chase": Chase, "peak": Peak, "breathe": Breathe, "swell": Swell}


# ---------------------------------------------------------------------------------------------------------- the drawing
class Painter:
    """Draws the lights (0..1+ light, one channel) for a set of brightnesses: a small hot core, a soft halo, and the
    faint glow of the tube between the lights, as a rope light has."""

    def __init__(self, scale=1.0):
        self.s = scale
        self.w, self.h = round(W * scale), round(H * scale)
        self.pts, self.short, self.round = rope(scale)
        self.n = len(self.pts)
        tube = np.zeros((self.h, self.w), f32)
        closed = np.vstack([self.pts, self.pts[:1]])
        cv2.polylines(tube, [np.round(closed * 4).astype(np.int32)], False, 1.0, max(1, round(3 * scale)), cv2.LINE_AA, shift=2)
        self.tube = cv2.GaussianBlur(tube, (0, 0), 1.2 * scale)
        self.ref = self._wide(np.ones(self.n, f32))

    def _splat(self, b):
        img = np.zeros((self.h, self.w), f32)
        x, y = self.pts[:, 0], self.pts[:, 1]
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - x0, y - y0
        for dx, dy, wgt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            xs, ys = np.clip(x0 + dx, 0, self.w - 1), np.clip(y0 + dy, 0, self.h - 1)
            np.add.at(img, (ys, xs), b * wgt)
        return img

    def _wide(self, b):
        sig = SPACING * self.s * 0.6
        return cv2.GaussianBlur(self._splat(b), (0, 0), sig) * (TAU * sig * sig)

    def light(self, b):
        b = np.clip(b, 0, 1.2).astype(f32)
        imp = self._splat(b)
        sc, sh = 2.4 * self.s, 10.0 * self.s
        core = cv2.GaussianBlur(imp, (0, 0), sc) * (TAU * sc * sc)
        halo = cv2.GaussianBlur(imp, (0, 0), sh) * (TAU * sh * sh) * 0.26
        tube = self.tube * np.clip(self._wide(b) / np.maximum(self.ref, 1e-3), 0, 1.2) * 0.22
        return core + halo + tube


def tint(light, rgb):
    """Light (one channel) to colour: the loop's colour, and the brightest centres of the lights near white, as coloured
    lights look on camera. rgb: 0..1."""
    c = np.array(rgb, f32)
    v = np.clip(light, 0, 1.3)[..., None]
    col = c * np.clip(v, 0, 1) ** 0.9
    white = np.clip((v - 0.65) / 0.5, 0, 1) ** 1.5 * 0.85
    return col + (1 - c) * white


# ---------------------------------------------------------------------------------------------------------- the preview
def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def frames_of(path, w, h):
    """The loop's frames, half size, over and over."""
    while True:
        cap = cv2.VideoCapture(path)
        got = False
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            got = True
            yield cv2.cvtColor(cv2.resize(fr, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(f32) / 255
        cap.release()
        if not got:
            return


def over(bg, lyr):
    """The lyrics layer (RGBA 0..1, straight alpha) over the background."""
    a = lyr[..., 3:4]
    return bg * (1 - a) + lyr[..., :3] * a


def label(img, text):
    out = img.copy()
    cv2.rectangle(out, (0, 0), (12 + 9 * len(text), 24), (0, 0, 0), -1)
    cv2.putText(out, text, (6, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return out


def loop_file(name):
    for f in sorted(os.listdir(LOOPS)):
        if f.startswith(name + " -") and f.endswith(".mov"):
            return os.path.join(LOOPS, f)
    raise SystemExit("no loop " + name)


def preview(folder, web):
    """Stills of the five looks and two short clips, half size, over the Delta loops with the real lyrics on top."""
    os.makedirs(folder, exist_ok=True)
    pics = json.load(open(os.path.join(web, "autopics.json"), encoding="utf-8"))
    P = Painter(0.5)
    w, h = P.w, P.h
    looks = {k: v(P.n, P.short, P.round) for k, v in LOOKS.items()}

    def lyrics(key):
        # the lyrics as the app draws them over this loop (see-through PNGs from the engine, in the preview folder)
        img = cv2.imread(os.path.join(folder, f"lyr-{key}.png"), cv2.IMREAD_UNCHANGED)
        img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA).astype(f32) / 255
        return np.dstack([img[..., 2::-1], img[..., 3:4]])

    def colour(key):
        tex = cv2.cvtColor(cv2.imread(os.path.join(web, f"tex-{pics[key]['key']}.jpg")), cv2.COLOR_BGR2RGB)
        return rope_colour(tex)

    def frame(bg, lyr, look, t, rgb, gain=1.0):
        return np.clip(over(bg, lyr) + tint(P.light(looks[look].bright(t)), rgb) * gain, 0, 1)

    u8 = lambda x: cv2.cvtColor((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)
    shots = [("Delta Praise 4", "delta-praise-4", "glow", 1.3, "PRAISE, calm: glow"),
             ("Delta Praise 1", "delta-praise-1", "chase", 0.9, "PRAISE, groove: the run on every 1"),
             ("Delta Praise 5", "delta-praise-5", "peak", 1.04, "PRAISE, build and peak: pulse on every beat"),
             ("Delta Worship 3", "delta-worship-3", "breathe", 6.0, "WORSHIP: breathing, very faint"),
             ("Delta Worship 4", "delta-worship-4", "swell", 3.2, "WORSHIP, the band swells: a light carried round")]
    rows, cols = [], {}
    for loop, key, look, t, text in shots:
        bg, lyr = next(frames_of(loop_file(loop), w, h)), lyrics(key)
        cols[key] = colour(key)
        print(f"{text}: rope colour #{''.join(f'{round(c * 255):02X}' for c in cols[key])}", flush=True)
        rows.append(label(u8(frame(bg, lyr, look, t, cols[key])), text))
    cv2.imwrite(os.path.join(folder, "rope-light-looks.png"), np.vstack(rows))
    # one close look at a corner, full size, so the lights themselves can be judged
    Pf = Painter(1.0)
    lk = Chase(Pf.n, Pf.short, Pf.round)
    bg = next(frames_of(loop_file("Delta Praise 1"), W, H))
    full = np.clip(bg + tint(Pf.light(lk.bright(0.9)), cols["delta-praise-1"]), 0, 1)
    cv2.imwrite(os.path.join(folder, "rope-light-corner.png"), u8(full[0:300, W - 700:W]))

    def clip(name, loop, key, lyr, plan, seconds, fps=30):
        out = os.path.join(folder, name)
        cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps),
               "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "2",
               "-movflags", "+faststart", out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            import psutil
            psutil.Process(p.pid).nice(psutil.IDLE_PRIORITY_CLASS)
        except Exception:
            pass
        src, rgb = frames_of(loop_file(loop), w, h), colour(key)
        for i in range(int(seconds * fps)):
            t = i / fps
            # the frame layer changes look with a half-second cross-fade, as Resolume's layer transition would
            k = next(j for j in range(len(plan)) if j == len(plan) - 1 or t < plan[j + 1][0])
            name_now, text = plan[k][1], plan[k][2]
            light = P.light(looks[name_now].bright(t))
            if k and t - plan[k][0] < 0.5:
                q = (t - plan[k][0]) / 0.5
                light = light * q + P.light(looks[plan[k - 1][1]].bright(t)) * (1 - q)
            bg = next(src)
            if fps == 30:
                next(src)                                   # the loops are 60 fps
            img = np.clip(over(bg, lyr) + tint(light, rgb), 0, 1)
            p.stdin.write(label(u8(img), text).tobytes())
        p.stdin.close()
        p.wait()
        print("clip", name, "done", flush=True)

    if os.environ.get("ROPE_STILLS") == "1":
        return
    clip("rope-light-praise.mp4", "Delta Praise 1", "delta-praise-1", lyrics("delta-praise-1"),
         [(0, "glow", "PRAISE, calm: glow"), (4, "chase", "PRAISE, groove: the run on every 1 (120 BPM here)"),
          (12, "peak", "PRAISE, build and peak: pulse on every beat")], 18)
    clip("rope-light-worship.mp4", "Delta Worship 3", "delta-worship-3", lyrics("delta-worship-3"),
         [(0, "breathe", "WORSHIP: breathing, very faint"), (16, "swell", "WORSHIP, the band swells: a light carried round")], 32)


# ----------------------------------------------------------------------------------------------------- the clips themselves
_W = {}


def _work(job):
    """One frame of a look, full size, white on black (RGB bytes). Each worker keeps its own drawing tools."""
    name, i = job
    if "P" not in _W:
        _W["P"] = Painter(1.0)
    P = _W["P"]
    if name not in _W:
        _W[name] = LOOKS[name](P.n, P.short, P.round)
    g = (np.clip(P.light(_W[name].bright(i / FPS)), 0, 1) * 255 + 0.5).astype(np.uint8)
    return np.repeat(g[..., None], 3, axis=2).tobytes()


def render(names, workers=2):
    """The looks as Resolume's DXV .mov (no alpha needed: the layer adds its light, so black shows nothing)."""
    import time
    from multiprocessing import Pool
    os.makedirs(OUT, exist_ok=True)
    for name in names:
        cls = LOOKS[name]
        n = round(cls.seconds * FPS)
        P = Painter(1.0)
        look = cls(P.n, P.short, P.round)
        seam = float(np.abs(look.bright(0.0) - look.bright(cls.seconds)).max())
        if seam > 1e-4:
            raise SystemExit(f"{cls.title} does not loop (seam {seam})")
        mov = os.path.join(OUT, cls.title + ".mov")
        part = mov + ".part"
        cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "dxv", "-pix_fmt", "rgba", "-f", "mov", part]
        t0 = time.time()
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            import psutil
            psutil.Process(p.pid).nice(psutil.IDLE_PRIORITY_CLASS)
        except Exception:
            pass
        with Pool(workers, initializer=idle) as pool:
            for k, buf in enumerate(pool.imap(_work, [(name, i) for i in range(n)], chunksize=4)):
                p.stdin.write(buf)
                if k % 240 == 0:
                    print(f"{cls.title}: frame {k}/{n}  {time.time() - t0:.0f}s", flush=True)
        p.stdin.close()
        if p.wait() != 0:
            raise SystemExit(f"ffmpeg failed on {cls.title}")
        os.replace(part, mov)
        print(f"done {cls.title} in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    idle()
    if "--render" in sys.argv:
        render([a for a in sys.argv[1:] if a in LOOKS] or list(LOOKS))
    elif "--preview" in sys.argv:
        rest = [a for a in sys.argv[1:] if a != "--preview"]
        preview(rest[0] if rest else os.path.join(os.path.dirname(HERE), "Archive", "Design stills", "Rope light preview"),
                rest[1] if len(rest) > 1 else os.environ.get("ROPE_WEB", ""))
    else:
        print(__doc__)
