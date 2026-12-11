"""The light round the wall (Praise Lyrics 3.17): a glass neon tube with marquee bulbs on the same line.

One frame, two kinds of light, so the frame itself never changes:

  the tube    a thin glass neon tube with a white-hot centre and the glass catching the light; always there while a
              song is on the wall: breathing slowly in Worship, a soft glow in Praise, a light pulse on the beat at the
              peak.
  the bulbs   round glass bulbs threaded on the tube like beads. They come in only as the praise lifts: very dim and
              still when calm, a soft wave rolling up both sides in the groove, a gentle chase at the build and peak.
              Off in Worship.

Each light is its own layer in Resolume (blend "50 Add": it only adds light), and the director fades each one up and
down slowly; as the bulbs come up the tube eases down, so the edge never jumps in brightness. The clips are drawn in
one base colour (HSV hue 0, saturation 0.75) with white centres; Resolume's Hue Rotate (HSL: greys and white stay as
they are) turns them to the colour of the loop that is playing.

Six clips, 2560x768, 60 fps, DXV:
  Tube glow 16 s     Tube breathe 16 s     Tube pulse 16 beats (BPM Sync)
  Bulbs glow 16 s    Bulbs wave 16 beats   Bulbs chase 16 beats (BPM Sync)

    python tools/frame_light.py --preview [folder] [web]   a stills sheet and the whole journey as one clip (half size)
    python tools/frame_light.py --render [names]           the clips for Resolume, into Praise Backgrounds\\Frame light

Runs at idle priority: ProPresenter, Resolume and Praise Lyrics always come first.
"""
import colorsys
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import rope_frames as rf          # noqa: E402  (the loops, the lyrics overlay, ffmpeg, idle)
from frame_designs import Geo, smooth, unit, blur, bloom   # noqa: E402  (the frame's shape and the glow)
from looppics import rope_colour  # noqa: E402

W, H, FPS = rf.W, rf.H, rf.FPS
f32 = np.float32
TAU = 2 * math.pi
BEAT = rf.BEAT                         # 120 BPM: the praise clips are 16 beats, played with BPM Sync
BAR = 4 * BEAT
WHITE = np.ones(3, f32)
BASE = np.array(colorsys.hsv_to_rgb(0.0, 0.75, 1.0), f32)   # the clips' colour; Hue Rotate turns it to the loop's
INSET, RADIUS = 26, 52                 # px at full size: the line's distance from the edge, its corners
TUBE_R, BULB_R, BULB_SP = 9.0, 12.0, 54.0
OUT = os.path.join(os.path.expanduser("~"), "Videos", "Praise Backgrounds", "Frame light")


def mix(a, b, k):
    return a + (b - a) * k


def breath(t, period=8.0):
    return 0.5 - 0.5 * math.cos(TAU * t / period)


# ------------------------------------------------------------------------------------------------------------- the tube
class Tube:
    def __init__(self, S):
        self.S = S
        g = self.g = Geo(S, INSET, RADIUS)
        rt = TUBE_R * S
        x = g.d / rt
        self.x = x.astype(f32)
        self.edge = smooth(1.0, 0.78, np.abs(x)).astype(f32)
        z = np.sqrt(np.clip(1 - x * x, 0, 1)).astype(f32)
        self.z = z
        Hh = unit(*(unit(-0.45, -0.80, 0.55) + np.array([0, 0, 1], f32)))      # the room's light from the top left
        nd = np.clip(g.nx * x * Hh[0] + g.ny * x * Hh[1] + z * Hh[2], 0, 1)
        H2 = unit(*(unit(0.35, 0.75, 0.55) + np.array([0, 0, 1], f32)))        # a weaker one from below
        nd2 = np.clip(g.nx * x * H2[0] + g.ny * x * H2[1] + z * H2[2], 0, 1)
        spec = ((nd ** 70) * 0.55 + (nd2 ** 90) * 0.14) * self.edge
        rim = ((1 - z) ** 3) * self.edge * 0.18
        wall = np.abs(np.abs(x) - 1.18)                                       # the glass sleeve's two walls
        sleeve = np.exp(-(wall / 0.07) ** 2) * (0.08 + 0.18 * np.clip(-(g.nx * np.sign(x) * 0.45 + g.ny * np.sign(x) * 0.8), 0, 1))
        self.glass = (spec[..., None] * WHITE + rim[..., None] * mix(BASE, WHITE, 0.5)
                      + sleeve[..., None] * mix(BASE, WHITE, 0.6)).astype(f32)
        self.shade = ((0.38 + 0.62 * z) * self.edge).astype(f32)
        self.core = (np.exp(-(self.x / 0.28) ** 2) * self.edge).astype(f32)
        self.hot = mix(BASE, WHITE, 0.65)

    def image(self, B):
        """The tube with its brightness B (a number, or one per pixel), as light on black (h, w, 3)."""
        body = (B * self.shade)[..., None] * BASE
        hot = (self.core * np.clip(B - 0.18, 0, 1) ** 1.3 * 0.9)[..., None] * self.hot
        em = (body + hot).astype(f32)
        return em + self.glass + bloom(em, self.S, (5, 18, 55), (0.50, 0.42, 0.24))


def tube_glow(g, t):       # Praise, calm and groove: a steady soft glow, a faint shimmer drifting round (16 s)
    return 0.55 + 0.035 * np.sin(TAU * (3 * g.o - t / 16.0))


def tube_breathe(g, t):    # Worship: breathing slowly (8 s), a faint drift round (16 s)
    return 0.40 + 0.18 * breath(t) + 0.035 * np.sin(TAU * (2 * g.o - t / 16.0))


def tube_pulse(g, t):      # Praise, build and peak: a light pulse on every beat, swelling in 40 ms (no flash; 16 beats)
    tau = t % BEAT
    beat = (1 - math.exp(-tau / 0.04)) * math.exp(-tau / BEAT * 4)
    return 0.56 + 0.24 * beat + 0.03 * np.sin(TAU * (3 * g.o - t / (16 * BEAT)))


# ------------------------------------------------------------------------------------------------------------ the bulbs
class Bulbs:
    def __init__(self, S):
        self.S = S
        g = self.g = Geo(S, INSET, RADIUS)
        n = self.n = 4 * round(g.total / (BULB_SP * S) / 4)        # a multiple of 4: the chase steps every 4th bulb
        sp = g.total / n
        k = np.floor(g.s / sp).astype(np.int32) % n
        along = g.s - (k + 0.5) * sp
        self.k = k
        rb = BULB_R * S
        rr = np.sqrt(along * along + g.d * g.d) / rb
        self.rr = rr.astype(f32)
        inside = smooth(1.0, 0.86, rr).astype(f32)
        z = np.sqrt(np.clip(1 - rr * rr, 0, 1)).astype(f32)
        ox, oy = along * g.tx + g.d * g.nx, along * g.ty + g.d * g.ny       # on the screen, from the bulb's centre
        spec = (np.exp(-((ox + 0.36 * rb) ** 2 + (oy + 0.40 * rb) ** 2) / (0.20 * rb) ** 2) * 0.50
                + np.exp(-((ox - 0.30 * rb) ** 2 + (oy - 0.38 * rb) ** 2) / (0.16 * rb) ** 2) * 0.10) * inside
        glass = (0.06 * z + 0.15 * (1 - z) ** 3) * inside
        self.glass = ((spec + glass)[..., None] * WHITE).astype(f32)
        self.shade = ((0.30 + 0.70 * z ** 0.8) * inside).astype(f32)
        self.fil = (np.exp(-(rr / 0.33) ** 2) * inside).astype(f32)
        self.hot = mix(BASE, WHITE, 0.75)
        idx = np.arange(n)
        self.j = np.minimum(idx, n - 1 - idx)                       # steps from the bottom centre, up either side
        self.u = (self.j / (n / 2 - 1)).astype(f32)                 # 0 at the bottom centre, 1 at the top centre
        rng = np.random.default_rng(5)
        self.cyc, self.ph = rng.integers(1, 4, n), rng.random(n) * TAU

    def image(self, bk):
        """The bulbs with their brightnesses bk (one per bulb), as light on black (h, w, 3)."""
        b = bk[self.k]
        body = (b * self.shade)[..., None] * BASE
        fil = (np.clip(b, 0, None) ** 1.2 * self.fil)[..., None] * self.hot
        em = (body + fil).astype(f32)
        return em + self.glass + bloom(em, self.S, (4, 14, 45), (0.50, 0.40, 0.20))


def bulbs_glow(b, t):      # Praise, calm: all on and still, each with a slow candle-like drift (16 s)
    return (0.55 + 0.06 * np.sin(TAU * b.cyc * t / 16.0 + b.ph)).astype(f32)


def bulbs_wave(b, t):      # Praise, groove: one soft, wide wave rolling up both sides every bar (16 beats)
    return (0.25 + 0.75 * (0.5 + 0.5 * np.cos(TAU * (b.u - t / BAR))) ** 1.6).astype(f32)


def bulbs_chase(b, t):     # Praise, build and peak: every 4th bulb, stepping up both sides on the eighth notes
    half = BEAT / 2
    step = math.floor(t / half + 1e-9)
    last = step - np.mod(step - b.j, 4)                    # when each bulb last came on
    dt = t - last * half
    f = (1 - np.exp(-dt / 0.05)) * np.exp(-np.maximum(dt - half, 0) / 0.20)   # a filament: warms fast, cools slowly
    return (0.22 + 0.78 * f).astype(f32)


LOOKS = {   # name: (layer, title, seconds, brightness, BPM Sync)
    "tube-glow": ("tube", "Tube glow", 16.0, tube_glow, False),
    "tube-breathe": ("tube", "Tube breathe", 16.0, tube_breathe, False),
    "tube-pulse": ("tube", "Tube pulse", 16 * BEAT, tube_pulse, True),
    "bulbs-glow": ("bulbs", "Bulbs glow", 16.0, bulbs_glow, False),
    "bulbs-wave": ("bulbs", "Bulbs wave", 16 * BEAT, bulbs_wave, True),
    "bulbs-chase": ("bulbs", "Bulbs chase", 16 * BEAT, bulbs_chase, True),
}


class Frame:
    """Both lights at one size, with their clips."""

    def __init__(self, S):
        self.tube, self.bulbs = Tube(S), Bulbs(S)

    def clip(self, name, t):
        layer, _, secs, fn, _ = LOOKS[name]
        t = t % secs
        return self.tube.image(fn(self.tube.g, t)) if layer == "tube" else self.bulbs.image(fn(self.bulbs, t))


# ------------------------------------------------------------------------------------------------- Resolume's Hue Rotate
def hue_params(rgb, boost=1.2):
    """What the director sets on Hue Rotate for a loop colour (r, g, b 0..1): the hue (0..1) and Sat. Scale (0..1;
    0.5 leaves it as drawn). Sat. Scale multiplies HSL saturation by twice its value; the clips are drawn at HSV
    saturation 0.75, so k = 1.667 s / (2 - s) gives HSV saturation s (it can only come down from 0.75)."""
    h, s, _ = colorsys.rgb_to_hsv(*rgb)
    s = min(0.75, s * boost)
    k = min(1.0, 1.6667 * s / (2 - s))
    return h, k / 2


def hue_rotate(img, hue, sat_scale):
    """Resolume's Hue Rotate as measured: in HSL, the hue turned, the saturation multiplied by 2 x Sat. Scale."""
    hls = cv2.cvtColor(np.clip(img, 0, 1).astype(f32), cv2.COLOR_RGB2HLS)
    hls[..., 0] = (hls[..., 0] + hue * 360.0) % 360.0
    hls[..., 2] = np.clip(hls[..., 2] * 2 * sat_scale, 0, 1)
    return cv2.cvtColor(hls, cv2.COLOR_HLS2RGB)


# ------------------------------------------------------------------------------------------------------------ the preview
# The journey through a song, as the director will play it (Soft): (from, to, label, background, tube clip, bulbs clip,
# bulbs share 0..1). The tube's share is 1 - 0.45 x the bulbs' (the edge stays as bright); worship: bulbs off.
LEVEL = 0.55
JOURNEY = [
    (0, 9, "WORSHIP - the tube breathing, no bulbs", "worship", "tube-breathe", None, 0.0),
    (9, 17, "PRAISE, CALM - tube soft, bulbs very dim and still", "praise", "tube-glow", "bulbs-glow", 0.35),
    (17, 29, "PRAISE, GROOVE - the tube eases down, a soft wave rolls up the bulbs", "praise", "tube-glow", "bulbs-wave", 0.8),
    (29, 41, "PRAISE, BUILD AND PEAK - gentle chase, the tube pulses lightly on the beat", "praise", "tube-pulse", "bulbs-chase", 1.0),
    (41, 46, "THE BAND STOPS - bulbs out in a second, the tube dims", "praise", "tube-pulse", "bulbs-chase", 0.0),
    (46, 55, "BACK IN THE GROOVE", "praise", "tube-glow", "bulbs-wave", 0.8),
    (55, 59, "THE SONG ENDS - both fade away", "praise", "tube-glow", "bulbs-wave", 0.0),
]


def preview(folder, web, lyr_dir, fps=30):
    rf.idle()
    os.makedirs(folder, exist_ok=True)
    pics = json.load(open(os.path.join(web, "autopics.json"), encoding="utf-8"))
    S = 0.5
    w, h = round(W * S), round(H * S)
    fr = Frame(S)

    def colour(key):
        tex = cv2.cvtColor(cv2.imread(os.path.join(web, f"tex-{pics[key]['key']}.jpg")), cv2.COLOR_BGR2RGB)
        return rope_colour(tex)

    def lyrics(key):
        img = cv2.imread(os.path.join(lyr_dir, f"lyr-{key}.png"), cv2.IMREAD_UNCHANGED)
        img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA).astype(f32) / 255
        return np.dstack([img[..., 2::-1], img[..., 3:4]])

    u8 = lambda x: cv2.cvtColor((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)
    scenes = {"praise": ("Delta Praise 5", "delta-praise-5"), "worship": ("Delta Worship 3", "delta-worship-3")}
    cols = {m: colour(k) for m, (_, k) in scenes.items()}
    srcs = {m: rf.frames_of(rf.loop_file(loop), w, h) for m, (loop, _) in scenes.items()}
    lyr = {m: lyrics(k) for m, (_, k) in scenes.items()}

    # stills: each moment at full strength of its mix
    rows = []
    for (a, b, label, m, tc, bc, share) in JOURNEY[:4]:
        t = a + 1.3
        bg = rf.over(next(srcs[m]), lyr[m])
        hp = hue_params(cols[m])
        light = hue_rotate(fr.clip(tc, t), *hp) * LEVEL * (1 - 0.45 * share)
        if bc:
            light += hue_rotate(fr.clip(bc, t), *hp) * LEVEL * share
        rows.append(rf.label(u8(bg + light), label))
    cv2.imwrite(os.path.join(folder, "frame-light-moments.png"), np.vstack(rows))
    for name in LOOKS:   # each clip as drawn (the base colour), for a look at the 3D shaping
        img = fr.clip(name, 1.3)
        cv2.imwrite(os.path.join(folder, f"clip-{name}.png"), rf.label(u8(img[0:220, w - 520:w]), name))
    print("stills done", flush=True)

    # the journey: the shares glide (bulbs 3 s up, 3 s down, 1 s when the band stops; the tube 4 s), clips crossfade
    # over 2 s on a bar, the colour glides in 2 s when the loop changes
    out = os.path.join(folder, "frame-light-journey.mp4")
    cmd = [rf.ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "1",
           "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        import psutil
        psutil.Process(p.pid).nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    end = JOURNEY[-1][1]
    st = {"tube": {"cur": None, "old": None, "x": 1.0}, "bulbs": {"cur": None, "old": None, "x": 1.0}}
    sh = {"tube": 0.0, "bulbs": 0.0}
    rgb = np.array(cols["worship"], f32)
    dt = 1 / fps
    for i in range(int(end * fps)):
        t = i * dt
        a, b, label, m, tc, bc, share = next(j for j in JOURNEY if j[0] <= t < j[1])
        last = JOURNEY.index(next(j for j in JOURNEY if j[0] <= t < j[1])) == len(JOURNEY) - 1
        stop = label.startswith("THE BAND STOPS")
        want_b = share
        want_t = 0.0 if last else (0.3 if stop else 1.0) * (1 - 0.45 * share)
        rb = 1 / 1.0 if stop else 1 / 3.0
        sh["bulbs"] += float(np.clip(want_b - sh["bulbs"], -rb * dt, dt / 3.0))
        rt = 1 / 2.0 if last else 1 / 4.0
        sh["tube"] += float(np.clip(want_t - sh["tube"], -rt * dt, rt * dt))
        on_bar = (t % BAR) < dt
        for layer, want in (("tube", tc), ("bulbs", bc)):
            L = st[layer]
            if want and want != L["cur"] and (L["cur"] is None or on_bar):
                L["old"], L["cur"], L["x"] = L["cur"], want, 0.0 if L["cur"] else 1.0
            L["x"] = min(1.0, L["x"] + dt / 2.0)
        rgb += (np.array(cols[m], f32) - rgb) * 0.06
        hp = hue_params(tuple(rgb))
        bg = rf.over(next(srcs[m]), lyr[m])
        next(srcs[m])                                        # the loops are 60 fps
        light = np.zeros_like(bg)
        for layer in ("tube", "bulbs"):
            L, share_now = st[layer], sh[layer]
            if share_now <= 0.002 or not L["cur"]:
                continue
            img = fr.clip(L["cur"], t) * L["x"]
            if L["old"] and L["x"] < 1.0:
                img += fr.clip(L["old"], t) * (1 - L["x"])
            light += hue_rotate(img, *hp) * LEVEL * share_now
        p.stdin.write(rf.label(u8(bg + light), label).tobytes())
        if i % 300 == 0:
            print(f"journey {t:.0f}/{end} s", flush=True)
    p.stdin.close()
    p.wait()
    print("journey done", flush=True)


# ---------------------------------------------------------------------------------------------------- the clips (DXV)
_W = {}


def _work(job):
    name, i = job
    if "F" not in _W:
        _W["F"] = Frame(1.0)
    return (np.clip(_W["F"].clip(name, i / FPS), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


def render(names, workers=2):
    import time
    from multiprocessing import Pool
    os.makedirs(OUT, exist_ok=True)
    fr = Frame(0.25)
    for name in names:
        layer, title, secs, fn, _ = LOOKS[name]
        n = round(secs * FPS)
        obj = fr.tube.g if layer == "tube" else fr.bulbs
        seam = float(np.abs(np.asarray(fn(obj, 0.0)) - np.asarray(fn(obj, secs - 1e-9))).max())
        if seam > 0.02:
            raise SystemExit(f"{title} does not loop (seam {seam:.3f})")
        mov = os.path.join(OUT, f"Frame light - {title}.mov")
        part = mov + ".part"
        cmd = [rf.ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "dxv", "-pix_fmt", "rgba", "-f", "mov", part]
        t0 = time.time()
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            import psutil
            psutil.Process(p.pid).nice(psutil.IDLE_PRIORITY_CLASS)
        except Exception:
            pass
        with Pool(workers, initializer=rf.idle) as pool:
            for k, buf in enumerate(pool.imap(_work, [(name, i) for i in range(n)], chunksize=4)):
                p.stdin.write(buf)
                if k % 240 == 0:
                    print(f"{title}: frame {k}/{n}  {time.time() - t0:.0f}s", flush=True)
        p.stdin.close()
        if p.wait() != 0:
            raise SystemExit(f"ffmpeg failed on {title}")
        os.replace(part, mov)
        print(f"done {title} in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    rf.idle()
    base = os.path.dirname(HERE)
    if "--render" in sys.argv:
        render([a for a in sys.argv[1:] if a in LOOKS] or list(LOOKS))
    elif "--preview" in sys.argv:
        rest = [a for a in sys.argv[1:] if a != "--preview"]
        preview(rest[0] if rest else os.path.join(base, "Archive", "Design stills", "Frame light"),
                rest[1] if len(rest) > 1 else os.path.join(base, "web"),
                os.path.join(base, "Archive", "Design stills", "Rope light preview"))
    else:
        print(__doc__)
