"""Edge light (proposed for Praise Lyrics 3.20): light round the wall, not a frame drawn on it.

What it is
  A crisp thin line of light right on the wall's edge, with a soft glow spilling about 120 px inward and fading to
  nothing, as if the wall were lit from behind. Strongest on the two short ends (like side light on a stage), lighter
  along the long top and bottom; along the top it fades out in the middle, behind the small top lines, so the light
  never touches a word. No glass, no bulbs. It sits UNDER the lyrics (between the loop and the words): the words stay
  clean, the light is only seen around them.

Colour
  base     the loop's colour, lifted toward white (praise) or a little deeper (worship), so it reads as light from the
           scene and still shows against it (3.17 copied the loop's colour exactly: a red line on red cloth).
  accent   warm gold-white: only for the sparkle and the hits.

Brightness
  set for each loop from how bright the loop is along its edges, so the light looks the same on a bright ivory loop and
  on a dark indigo one.

The looks (one idea each; praise ones locked to the bar; worship ones never on the beat)
  worship   still      even glow, breathing very slightly (12 s)
            breath     a slow swell in and out (8 s)                         the worship rising
            dawn       only the bottom and lower sides, top dark            intimate songs
            sides      only the two ends lit                                 prayer, quiet
            tide       a soft brightening drifting once round per minute     long worship
  praise    verse      steady, no movement                                   verses
            pulse      a soft swell on beat 1 of each bar (not every beat)   groove
            rise       climbs from the bottom corners up the sides over 4 bars, brighter each bar   pre-chorus, build
            open       full, a sweep out from the bottom centre every 2 bars  chorus
            comets     light splits from the bottom centre, runs up both sides, meets in the top     peak
            sparkle    open, with gold points twinkling along the edge       last chorus, jubilation
            hold       a thin dim line                                       the band stops
  hits      bloom      a soft bloom on the first beat of a chorus
            comeback   one warm flash on the downbeat when the band comes back in after a stop

    python tools/edge_light.py --preview [folder]     stills and the preview video (half size), Archive\\Design stills\\Edge light
    python tools/edge_light.py --preview2 [folder]    v2 (thicker line, two colours): stills and video, same folder
    python tools/edge_light.py --render [looks]       the clips for Resolume (CLIPS), into Praise Backgrounds\\Edge light 2

Runs at idle priority, one process: ProPresenter, Resolume and Praise Lyrics always come first.
"""
import colorsys
import glob
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASEDIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, BASEDIR)
import rope_frames as rf                        # noqa: E402  (ffmpeg, idle, loop frames)
from frame_designs import blur, smooth         # noqa: E402
from looppics import rope_colour, second_colour   # noqa: E402  (3.21: the second colour is picked by the app)

cv2.setNumThreads(1)
W, H, FPS = rf.W, rf.H, rf.FPS
f32 = np.float32
TAU = 2 * math.pi
BEAT = rf.BEAT                                  # 120 BPM in the preview (Resolume plays the praise clips with BPM Sync)
BAR = 4 * BEAT
WHITE = np.ones(3, f32)
ACCENT = np.array((1.0, 0.85, 0.60), f32)       # warm gold-white
IGBO = os.path.join(os.path.expanduser("~"), "Videos", "Praise Backgrounds", "Igbo")

# the shape (px at full size)
CORE = 6.0                                      # the bright line on the edge
# 11 Dec ("hall" strength): on the real 10 x 3 m wall the 3.21 light hardly showed (the line ~5 cm, the top and bottom
# at half, then the soft level x0.8 on top). Between that and the first preview (too strong, ~150 px of wash): a line
# about twice as thick and brighter, top and bottom nearly as strong as the ends, a glow a little wider but still
# hugging the edge. (3.21: SPILL (3,.30)(12,.30)(30,.25)(60,.06), LONG_W .50, TH2 12, core x.85, no STRENGTH)
SPILL = ((4, 0.30), (16, 0.30), (40, 0.25), (90, 0.08))     # the glow: (blur size, how much), each 1.0 at the edge
# (10 Dec: the first preview reached ~150 px in and covered too much of the wall; now it hugs the edge)
SIDE_W, LONG_W = 1.0, 0.80                      # the two short ends; the long top and bottom
CORE_K = 1.0                                    # the line's own brightness (3.21: 0.85)
STRENGTH = 1.25                                 # the clips' light x this (3.21: 1)
W_STRENGTH = 1.35                               # and the worship looks x this again (Resolume plays them at 70%: dark loops)
GAP_IN, GAP_OUT = 430, 900                      # along the top: dark within GAP_IN of the centre, full from GAP_OUT
TH_MAX = 40.0                                   # the deepest line any look draws (px in from the edge; 3.21: 26)


def env(dt, attack=0.05, decay=0.55):
    """A soft hit: swells in `attack` seconds, dies away over `decay` (0 before it starts)."""
    dt = np.asarray(dt, f32)
    return np.where(dt < 0, 0.0, (1 - np.exp(-np.maximum(dt, 0) / attack)) * np.exp(-np.maximum(dt, 0) / decay)).astype(f32)


def cosb(t, period):
    return 0.5 - 0.5 * math.cos(TAU * t / period)


class Edge:
    """The wall's edge at one size: where the line is, and for each of its pixels where it is along the edge."""

    def __init__(self, S, core=CORE):
        self.S, self.th0 = S, core
        self.w, self.h = w, h = round(W * S), round(H * S)
        yy, xx = np.mgrid[0:h, 0:w].astype(f32)
        X, Y = (xx + 0.5) / S, (yy + 0.5) / S                          # full-size px
        dl, dr, dt, db = X, W - X, Y, H - Y
        d = np.minimum(np.minimum(dl, dr), np.minimum(dt, db))
        self.idx = np.nonzero(d < max(TH_MAX, core))
        self.d = d[self.idx].astype(f32)
        X, Y = X[self.idx], Y[self.idx]
        dl, dr, dt, db = dl[self.idx], dr[self.idx], dt[self.idx], db[self.idx]
        side = np.argmin(np.stack([db, dr, dt, dl]), axis=0)            # 0 bottom, 1 right, 2 top, 3 left
        ax = np.abs(X - W / 2)
        # q: from the bottom centre along the bottom, up the side, along the top to the top centre (both halves alike)
        q = np.where(side == 0, ax, np.where(side == 2, W / 2 + H + (W / 2 - ax), W / 2 + (H - Y)))
        self.qn = (q / (W + H)).astype(f32)
        self.u = np.where(X >= W / 2, q / (2 * (W + H)), 1 - q / (2 * (W + H))).astype(f32)   # once round
        # climb: 0 at the bottom corners, up the sides (and on along the top); the bottom is below 0
        self.climb = ((q - W / 2) / (H + W / 2)).astype(f32)
        self.hgt = np.where(side == 0, 0.0, np.where(side == 2, 1.0, 1 - Y / H)).astype(f32)
        ends = np.minimum(X, W - X)
        self.ends = np.where((side == 1) | (side == 3), 1.0, np.exp(-ends / 340)).astype(f32)
        wgt = np.where((side == 1) | (side == 3), SIDE_W, LONG_W)
        wgt = np.where(side == 2, wgt * smooth(GAP_IN, GAP_OUT, ax), wgt)
        self.wgt = wgt.astype(f32)
        # v2: where along the line the second colour sits: none on the two ends, melting in toward the middle of the
        # top and bottom
        self.mix = np.where((side == 1) | (side == 3), 0.0, smooth(160, 900, ends)).astype(f32)
        self.mid, self.wnorm, self._prof = (h // 2, 1), {}, {}
        self.core, self.norm, self.one = self.profile(core)
        # the middle, where the words sit: the deep glow is kept a little darker there (1 in the middle, 0 outside)
        yy, xx = np.mgrid[0:h, 0:w].astype(f32)
        r = np.sqrt((((xx + 0.5) / S - W / 2) / (0.36 * W)) ** 2 + (((yy + 0.5) / S - H / 2) / (0.40 * H)) ** 2)
        self.centre = smooth(1.25, 0.45, r).astype(f32)
        # the sparkle's points: every 70 px along the edge, a little in from it
        self.points = self._points(S)

    def profile(self, th):
        """The line `th` px thick: its brightness on each edge pixel, and each glow blur's strength at the edge (so
        SPILL's numbers are what is seen there, whatever the thickness: a thicker line, the same short glow)."""
        th = round(float(th), 2)
        if th not in self._prof:
            core = smooth(th, th * 0.35, self.d).astype(f32)
            one = np.zeros((self.h, self.w), f32)
            one[self.idx] = core
            self._prof[th] = (core, [float(blur(one, s * self.S)[self.mid]) for s, _ in SPILL], one)
        return self._prof[th]

    def _points(self, S):
        pts, step, ins = [], 70.0, 24.0
        for x in np.arange(step / 2, W, step):
            pts.append((x, H - ins)); pts.append((x, ins))
        for y in np.arange(step / 2, H, step):
            pts.append((ins, y)); pts.append((W - ins, y))
        P = np.array(pts, f32)
        ax = np.abs(P[:, 0] - W / 2)
        top = P[:, 1] < H / 2
        keep = ~(top & (ax < GAP_OUT) & (P[:, 1] < 40))                 # not in the top gap
        P = P[keep]
        rng = np.random.default_rng(11)
        return {"xy": (P * S).astype(np.int32), "seed": rng.integers(0, 1 << 30, len(P)), "n": len(P)}

    def light(self, I, spread=1.0, reach=0.0, protect=0.55, deep=None, th=None):
        """Grey light (core, spill, wash) for one brightness per edge pixel (or one number for all). reach 0..1: how
        far the deep glow goes into the wall (0: none; 0.4 about a third; 1 almost all of it), kept `protect` darker
        in the middle where the words are. deep: the wash's strength at the edge (default from reach). th: the line's
        thickness (default: the Edge's own)."""
        prof, norm, _ = self.profile(self.th0 if th is None else th)
        img = np.zeros((self.h, self.w), f32)
        img[self.idx] = prof * self.wgt * I
        core = img * CORE_K
        spill = np.zeros_like(img)
        for (s, k), n in zip(SPILL, norm):
            spill += blur(img, s * self.S * spread) * (k / n)
        wash = None
        if reach > 0.0:
            sw = round(110 + 330 * reach)                                  # px at full size
            if sw not in self.wnorm:
                self.wnorm[sw] = float(blur(self.one, sw * self.S)[self.mid])
            k = (0.30 + 0.45 * reach * reach) if deep is None else deep
            wash = blur(img, sw * self.S) * (k / self.wnorm[sw]) * (1 - protect * self.centre)
        return core, spill, wash

    def sparkle(self, t, colour_gain=1.0):
        """Gold points twinkling on the eighth notes (each point ~ one time in 7), as light on black (h, w)."""
        P = self.points
        img = np.zeros((self.h, self.w), f32)
        half = BEAT / 2
        step = math.floor(t / half)
        b = np.zeros(P["n"], f32)
        for k in range(step - 3, step + 1):                         # the last few eighths still dying away
            r = (P["seed"] * 2654435761 + (k % 32) * 40503) % 1000 / 1000.0
            on = r < 0.14
            b = np.maximum(b, np.where(on, env(t - k * half, 0.03, 0.28), 0))
        img[P["xy"][:, 1], P["xy"][:, 0]] = b
        dot = blur(img, 3.5 * self.S) * (2 * math.pi * (3.5 * self.S) ** 2) * 1.4
        glow = blur(img, 14 * self.S) * (2 * math.pi * (14 * self.S) ** 2) * 0.16
        return dot + glow


# ---------------------------------------------------------------------------------------------------------- the looks
# Each gives the brightness of every edge pixel at time t (seconds from the look's start). 0..1, before the weights.
def still(E, t):
    return 0.58 + 0.04 * math.sin(TAU * t / 12)


def breath(E, t):
    return 0.30 + 0.48 * cosb(t, 8.0) ** 1.3


def dawn(E, t):
    return 0.80 * (1 - smooth(0.0, 0.85, E.hgt)) ** 1.4 * (0.86 + 0.14 * cosb(t, 10.0))


def sides(E, t):
    return 0.78 * E.ends * (0.9 + 0.1 * cosb(t, 14.0))


def tide(E, t):
    dist = np.abs((E.u - t / 60.0 + 0.5) % 1.0 - 0.5)
    return 0.30 + 0.42 * np.exp(-(dist / 0.10) ** 2)


def verse(E, t):
    return 0.60 + 0.02 * np.sin(TAU * (2 * E.u - t / 16))


def pulse(E, t):
    return 0.46 + 0.40 * float(env(t % BAR, 0.05, 0.55))


def rise(E, t, bars=4):
    p = min(1.0, t / (bars * BAR))
    front = 1.05 * (1 - (1 - p) ** 1.6) - 0.02
    lit = smooth(front + 0.07, front - 0.02, E.climb)
    lvl = 0.40 + 0.13 * min(bars - 1, math.floor(t / BAR)) + 0.10 * float(env(t % BAR, 0.05, 0.4))
    return lvl * lit + 0.12 * (1 - lit)


def open_(E, t):
    ph = t % (2 * BAR)
    front = ph / (1.5 * BEAT)
    band = np.exp(-((E.qn - front) / 0.08) ** 2) * (1.0 if front < 1.2 else 0.0)
    return 0.55 + 0.45 * band + 0.08 * float(env(t % BAR, 0.05, 0.4))


def comets(E, t):
    out = np.zeros_like(E.qn)
    for off in (0.0, 0.5):
        head = (t / (2 * BAR) + off) % 1.0
        behind = (head - E.qn) % 1.0
        out = np.maximum(out, np.exp(-behind / 0.06) * smooth(0.0, 0.06, head) + np.exp(-((E.qn - head) / 0.015) ** 2))
    return 0.15 + 0.95 * np.minimum(out, 1.0)


def sparkle_base(E, t):
    return 0.45 + 0.06 * float(env(t % BAR, 0.05, 0.4))


def hold(E, t):
    return 0.16


LOOKS = {"still": still, "breath": breath, "dawn": dawn, "sides": sides, "tide": tide, "verse": verse, "pulse": pulse,
         "rise": rise, "open": open_, "comets": comets, "sparkle": sparkle_base, "hold": hold}


# ------------------------------------------------------------------------------------------------- colour, brightness
def base_colour(loop_rgb, mode):
    """The loop's colour as light: lifted toward white for praise, a little deeper for worship."""
    h, s, _ = colorsys.rgb_to_hsv(*loop_rgb)
    return np.array(colorsys.hsv_to_rgb(h, s * (0.80 if mode == "praise" else 0.95), 1.0), f32)


def edge_luma(frames):
    """How bright the loop is where the light lands (the outer 120 px), 0..1."""
    vals = []
    for fr in frames:
        h, w = fr.shape[:2]
        b = max(2, round(120 * w / W))
        y = fr @ np.array((0.2126, 0.7152, 0.0722), f32)
        m = np.ones((h, w), bool)
        m[b:h - b, b:w - b] = False
        vals.append(float(y[m].mean()))
    return float(np.mean(vals))


def gain_for(luma, mode):
    """The light's strength for this loop: more on a bright loop, less on a dark one (the same presence on each)."""
    g = float(np.clip(0.80 + 0.5 * luma, 0.80, 1.0))
    return g * (0.70 if mode == "worship" else 1.0)


def deep_colour(base):
    """The deep glow's colour: the base a little richer (no white), so it colours the room rather than whitening it."""
    h, s, _ = colorsys.rgb_to_hsv(*[float(c) for c in base])
    return np.array(colorsys.hsv_to_rgb(h, min(1.0, s * 1.3 + 0.05), 1.0), f32)


def paint(E, look, t, base, gain, accent_hit=0.0, accent_spread=1.0, sparkle=0.0, t_abs=None, reach=0.0, protect=0.55, deep=None):
    """The light for one moment: (h, w, 3), to be added under the words."""
    I = LOOKS[look](E, t)
    core, spill, wash = E.light(np.asarray(I, f32), 1.0, reach, protect, deep)
    rgb = core[..., None] * (base * 0.75 + WHITE * 0.25) + spill[..., None] * base
    if wash is not None:
        rgb += wash[..., None] * deep_colour(base)
    if accent_hit > 0.0:
        c2, s2, _ = E.light(np.float32(accent_hit), accent_spread)
        rgb += c2[..., None] * WHITE * 0.8 + s2[..., None] * ACCENT
    if sparkle > 0.0:
        rgb += E.sparkle(t if t_abs is None else t_abs)[..., None] * ACCENT * sparkle
    return rgb * gain


# ---------------------------------------------------------------------------------------------------------- preview
LOOPFILES = {"p1": "Igbo Praise 1 - ", "p2": "Igbo Praise 2 - ", "p3": "Igbo Praise 3 - ", "p4": "Igbo Praise 4 - ",
             "p5": "Igbo Praise 5 - ", "w1": "Igbo Worship 1 - ", "w2": "Igbo Worship 2 - ", "w3": "Igbo Worship 3 - ",
             "w4": "Igbo Worship 4 - ", "w5": "Igbo Worship 5 - "}
# how bright Resolume plays the loop under these words (3.18: the director's master; looks that dim, busy loops)
DIM = {"giantname": 0.45, "window": 0.45}


def loop_path(key):
    for f in sorted(os.listdir(IGBO)):
        if f.startswith(LOOPFILES[key]) and f.endswith(".mov"):
            return os.path.join(IGBO, f)
    raise SystemExit("no loop " + key)


def loop_pic(path):
    name = os.path.basename(path)
    for f in glob.glob(os.path.join(BASEDIR, "loop-pictures", "auto-*.json")):
        d = json.load(open(f, encoding="utf-8"))
        if d.get("file") == name:
            return d
    return {}


def busy_dim(pic):
    u = max(0.0, min(1.0, (pic.get("busy", 0.0) - 0.12) / (0.57 - 0.12)))
    return 1.0 - 0.45 * u


class Loop:
    def __init__(self, key, w, h, mode, path=None):
        self.key, self.mode = key, mode
        self.path = path or loop_path(key)
        self.pic = loop_pic(self.path)
        tex = os.path.join(BASEDIR, "loop-pictures", f"tex-{self.pic.get('key')}.jpg")
        if self.pic.get("key") and os.path.isfile(tex):
            pic = cv2.cvtColor(cv2.imread(tex), cv2.COLOR_BGR2RGB)
        else:   # (a loop the app has not made its letter picture for yet: one of its own frames)
            import looppics
            pic = (looppics.frame_of(self.path) * 255).astype(np.uint8)
        self.rgb = rope_colour(pic)
        self.base = base_colour(self.rgb, mode)
        self.src = rf.frames_of(self.path, w, h)
        first = [next(self.src) for _ in range(3)]
        self.luma = edge_luma(first)
        self.gain = gain_for(self.luma, mode)
        self.busy = busy_dim(self.pic)
        self.cur = first[0]

    def frame(self, skip=1):
        for _ in range(skip):
            self.cur = next(self.src)
        return self.cur


def words(folder, name, w, h):
    img = cv2.imread(os.path.join(folder, f"lyr-{name}.png"), cv2.IMREAD_UNCHANGED)
    img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA).astype(f32) / 255
    return np.dstack([img[..., 2::-1], img[..., 3:4]])


def over(bg, lyr):
    a = lyr[..., 3:4]
    return bg * (1 - a) + lyr[..., :3] * a


def u8(x):
    return cv2.cvtColor((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)


def caption(img, title, sub=""):
    """The picture with a caption strip under it (nothing drawn over the wall itself)."""
    h, w = img.shape[:2]
    strip = np.full((44, w, 3), 18, np.uint8)
    cv2.putText(strip, title, (12, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    if sub:
        cv2.putText(strip, sub, (12, 37), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (190, 190, 190), 1, cv2.LINE_AA)
    return np.vstack([img, strip])


# The praise song, at 120 BPM (a bar is 2 s): (from bar, to bar, section, look, words, what it is)
SONG = [
    (0, 8, "VERSE", "verse", "verse-p3", "Verse glow: steady, no movement"),
    (8, 12, "PRE-CHORUS", "rise", "pre-p3", "Rise: climbs up from the bottom corners, a little brighter each bar"),
    (12, 20, "CHORUS", "open", "chorus-p3", "Open: full light, a sweep from the bottom centre every 2 bars (soft bloom on the first beat)"),
    (20, 26, "VERSE 2, THE BAND GROOVING", "pulse", "verse-p3", "Bar pulse: a soft swell on beat 1 only"),
    (26, 28, "THE BAND STOPS", "hold", "chorus-p3", "Hold: drops at once to a thin dim line"),
    (28, 36, "LAST CHORUS, THE BAND CRASHES BACK IN", "comets", "chorus-p3", "Comets: one warm flash on the downbeat, then light splits from the bottom centre and runs up both sides"),
    (36, 42, "JUBILATION", "sparkle", "chorus-p3", "Sparkle: full light with gold points twinkling along the edge"),
    (42, 45, "THE SONG ENDS", "verse", "", "The light fades away with the last slide"),
]
# The worship song, slow (seconds): (from, to, moment, look, what it is)
WORSHIP = [
    (0, 14, "WORSHIP", "still", "Still glow: even, breathing very slightly"),
    (14, 30, "THE WORSHIP RISES", "breath", "Breath: a slow swell in and out, about 8 s"),
    (30, 44, "AN INTIMATE SONG", "dawn", "Dawn: light only along the bottom and lower sides, the top dark"),
    (44, 58, "PRAYER, QUIET", "sides", "Side light: only the two ends lit, the long edges dark"),
    (58, 80, "LONG WORSHIP", "tide", "Slow tide: a soft brightening drifting round, once a minute (barely seen moving)"),
]


def preview(folder, fps=30):
    rf.idle()
    os.makedirs(folder, exist_ok=True)
    S = 0.5
    E = Edge(S)
    w, h = E.w, E.h
    print(f"edge: {len(E.core)} line px, {E.points['n']} sparkle points", flush=True)

    # 1. stills: every look at a telling moment, on its own loop, with the words
    p3, w2 = Loop("p3", w, h, "praise"), Loop("w2", w, h, "worship")
    print(f"P3 colour {p3.rgb} luma {p3.luma:.2f} gain {p3.gain:.2f} | W2 colour {w2.rgb} luma {w2.luma:.2f} gain {w2.gain:.2f}", flush=True)
    bgp, bgw = p3.frame(), w2.frame()
    lyr = {n: words(folder, n, w, h) for n in ("verse-p3", "pre-p3", "chorus-p3", "worship-w2")}
    dims = {"verse-p3": DIM["giantname"], "pre-p3": DIM["window"], "chorus-p3": 1.0}
    rows = []
    for look, t, n, what in (("verse", 1.0, "verse-p3", "VERSE: verse glow"), ("rise", 5.5, "pre-p3", "PRE-CHORUS: rise (3rd bar)"),
                             ("open", 0.35, "chorus-p3", "CHORUS: open, the sweep passing"), ("pulse", 0.25, "verse-p3", "GROOVE: bar pulse on beat 1"),
                             ("comets", 1.4, "chorus-p3", "PEAK: comets"), ("sparkle", 3.1, "chorus-p3", "JUBILATION: sparkle"),
                             ("hold", 0.0, "chorus-p3", "BAND STOPS: hold")):
        bg = bgp * dims[n] * p3.busy
        rows.append(caption(u8(over(bg + paint(E, look, t, p3.base, p3.gain, sparkle=1.0 if look == "sparkle" else 0.0), lyr[n])), what))
    for look, t, what in (("still", 3.0, "WORSHIP: still glow"), ("breath", 4.0, "WORSHIP RISING: breath (full)"), ("dawn", 0.0, "INTIMATE: dawn"),
                          ("sides", 0.0, "PRAYER: side light"), ("tide", 8.0, "LONG WORSHIP: slow tide")):
        bg = bgw * 0.7 * w2.busy
        rows.append(caption(u8(over(bg + paint(E, look, t, w2.base, w2.gain), lyr["worship-w2"])), what))
    cv2.imwrite(os.path.join(folder, "edge-light-looks.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("looks sheet done", flush=True)

    # 2. the same light on all ten loops (open on praise loops, still on worship loops): the same presence on each
    tiles = []
    for k in ("p1", "p2", "p3", "p4", "p5", "w1", "w2", "w3", "w4", "w5"):
        mode = "praise" if k[0] == "p" else "worship"
        L = Loop(k, w, h, mode)
        n = f"chorus-{k}" if mode == "praise" else f"worship-{k}"
        bg = L.frame() * (1.0 if mode == "praise" else 0.7) * L.busy
        img = over(bg + paint(E, "open" if mode == "praise" else "still", 1.2, L.base, L.gain), words(folder, n, w, h))
        tiles.append(caption(u8(img), os.path.basename(L.path)[:-4], f"edge brightness {L.luma:.2f} -> light x{L.gain:.2f}"))
        print("tile", k, flush=True)
    grid = np.vstack([np.hstack([cv2.resize(a, (640, 214), interpolation=cv2.INTER_AREA), cv2.resize(b, (640, 214), interpolation=cv2.INTER_AREA)])
                      for a, b in zip(tiles[:5], tiles[5:])])
    cv2.imwrite(os.path.join(folder, "edge-light-every-loop.jpg"), grid, [cv2.IMWRITE_JPEG_QUALITY, 92])

    # 3. before and after: 3.17's tube and bulbs (groove, as on the wall today, Soft) and the new light, same moment
    try:
        import frame_light as fl
        F = fl.Frame(S)
        bg = bgp * p3.busy
        hp = fl.hue_params(p3.rgb)
        old = fl.hue_rotate(F.clip("tube-glow", 1.3), *hp) * 0.55 * (1 - 0.45 * 0.8) + fl.hue_rotate(F.clip("bulbs-wave", 1.3), *hp) * 0.55 * 0.8
        before = caption(u8(over(bg, lyr["chorus-p3"]) + old), "BEFORE (3.17, today): neon tube + bulbs, the loop's own colour, on top of the words")
        after = caption(u8(over(bg + paint(E, "open", 1.2, p3.base, p3.gain), lyr["chorus-p3"])), "AFTER: light on the edge, spilling in, under the words")
        cv2.imwrite(os.path.join(folder, "edge-light-before-after.jpg"), np.vstack([before, after]), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print("before/after done", flush=True)
    except Exception as e:   # (only a comparison)
        print("before/after skipped:", e, flush=True)

    if os.environ.get("EDGE_STILLS") == "1":
        return

    # 4. the video: a praise song from start to end, then a worship song
    out = os.path.join(folder, "edge-light-preview.mp4")
    cmd = [rf.ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h + 44}", "-r", str(fps),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "1",
           "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        import psutil
        psutil.Process(p.pid).nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    dt = 1 / fps
    p3 = Loop("p3", w, h, "praise")
    end = SONG[-1][1] * BAR
    prev, fade, cur_dim = None, 1.0, 1.0
    seg_start = 0.0
    for i in range(int(end * fps)):
        t = i * dt
        bar = t / BAR
        k = next(j for j, s in enumerate(SONG) if s[0] <= bar < s[1])
        b0, b1, sec, look, n, what = SONG[k]
        start = b0 * BAR
        if prev is None or prev[0] != k:
            prev = (k, look, start, SONG[k - 1] if k else None)
        lt = t - start
        # each look's light; the one before crossfades out over one beat (changes land on the bar)
        light = paint(E, look, lt, p3.base, p3.gain, sparkle=1.0 if look == "sparkle" else 0.0, t_abs=t)
        if k and lt < BEAT and SONG[k - 1][3] != "hold" and look != "hold":
            q = lt / BEAT
            pk = SONG[k - 1]
            light = light * q + paint(E, pk[3], t - pk[0] * BAR, p3.base, p3.gain, sparkle=1.0 if pk[3] == "sparkle" else 0.0, t_abs=t) * (1 - q)
        if sec == "CHORUS":
            hit = float(env(lt, 0.06, 0.9)) * 0.40
            if hit > 0.002:
                light += paint(E, "hold", 0, p3.base, p3.gain, accent_hit=hit, accent_spread=1.1) - paint(E, "hold", 0, p3.base, p3.gain)
        if sec.startswith("LAST CHORUS"):
            hit = float(env(lt, 0.04, 0.6)) * 0.75
            if hit > 0.002:
                light += paint(E, "hold", 0, p3.base, p3.gain, accent_hit=hit, accent_spread=1.2) - paint(E, "hold", 0, p3.base, p3.gain)
        if sec == "THE SONG ENDS":
            light *= max(0.0, 1 - lt / 3.0)
        want_dim = (DIM.get("giantname") if n == "verse-p3" else DIM["window"] if n == "pre-p3" else 1.0) if n else 1.0
        cur_dim += (want_dim - cur_dim) * 0.06
        bg = p3.frame(2) * cur_dim * p3.busy
        img = bg + light
        if n:
            img = over(img, lyr[n] if n in lyr else words(folder, n, w, h))
        p.stdin.write(caption(u8(img), f"PRAISE  {sec}  (bar {int(bar) + 1})", what).tobytes())
        if i % 300 == 0:
            print(f"praise {t:.0f}/{end:.0f} s", flush=True)
    w2 = Loop("w2", w, h, "worship")
    end = WORSHIP[-1][1]
    for i in range(int(end * fps)):
        t = i * dt
        k = next(j for j, s in enumerate(WORSHIP) if s[0] <= t < s[1])
        a, b, sec, look, what = WORSHIP[k]
        lt = t - a
        light = paint(E, look, lt, w2.base, w2.gain)
        if k and lt < 3.0:   # worship looks cross over slowly (3 s)
            q = lt / 3.0
            q = q * q * (3 - 2 * q)
            pa = WORSHIP[k - 1]
            light = light * q + paint(E, pa[3], t - pa[0], w2.base, w2.gain) * (1 - q)
        if t < 2.0:
            light *= t / 2.0
        if t > end - 2.0:
            light *= max(0.0, (end - t) / 2.0)
        bg = w2.frame(2) * 0.7 * w2.busy
        img = over(bg + light, lyr["worship-w2"])
        p.stdin.write(caption(u8(img), f"WORSHIP  {sec}", what).tobytes())
        if i % 300 == 0:
            print(f"worship {t:.0f}/{end:.0f} s", flush=True)
    p.stdin.close()
    p.wait()
    print("video done", flush=True)


# ------------------------------------------------------------------------------------- v2: thicker line, two colours
# 10 Dec (after 3.20.0 went live): the user found the line too thin and asked about a second matching colour. Advice
# agreed: the line about twice as thick with the glow just as short (energy shows as a fuller line, not a wider glow);
# a second colour taken from the loop's own picture, used as a slow blend along the line (the ends keep the main
# colour, the middle of the top and bottom melts into the second) and carried by the moving parts (the sweep, the
# comet heads, the rise's front, the tide). More colour as the song lifts; worship keeps one colour or two close shades.
TH2 = 26.0                                      # the line (3.20: CORE, 6 px; 3.21: 12 px; 11 Dec hall: 26 px, ~10 cm)
THICK = {"verse": 1.0, "pulse": 1.0, "rise": 1.05, "open": 1.2, "comets": 1.3, "sparkle": 1.3, "hold": 0.6,
         "still": 1.0, "breath": 1.0, "dawn": 1.0, "sides": 0.9, "tide": 1.0}
BLEND = {"verse": 0.0, "pulse": 0.0, "hold": 0.0, "rise": 0.35, "open": 0.8, "comets": 0.8, "sparkle": 0.8,
         "still": 0.7, "breath": 0.5, "dawn": 0.7, "sides": 0.0, "tide": 0.4}


def parts(E, look, t):
    """A look as (steady light, moving light): the moving part is drawn in the second colour."""
    if look == "open":
        front = (t % (2 * BAR)) / (1.5 * BEAT)
        band = np.exp(-((E.qn - front) / 0.08) ** 2) * (1.0 if front < 1.2 else 0.0)
        return 0.55 + 0.08 * float(env(t % BAR, 0.05, 0.4)), 0.45 * band
    if look == "comets":
        out = np.zeros_like(E.qn)
        for off in (0.0, 0.5):
            head = (t / (2 * BAR) + off) % 1.0
            behind = (head - E.qn) % 1.0
            out = np.maximum(out, np.exp(-behind / 0.06) * smooth(0.0, 0.06, head) + np.exp(-((E.qn - head) / 0.015) ** 2))
        return 0.15, 0.95 * np.minimum(out, 1.0)
    if look == "rise":   # (and a soft glow leading the climb)
        p = min(1.0, t / (4 * BAR))
        front = 1.05 * (1 - (1 - p) ** 1.6) - 0.02
        return rise(E, t), 0.30 * np.exp(-((E.climb - front) / 0.05) ** 2)
    if look == "tide":
        dist = np.abs((E.u - t / 60.0 + 0.5) % 1.0 - 0.5)
        return 0.30, 0.42 * np.exp(-(dist / 0.10) ** 2)
    return LOOKS[look](E, t), 0.0


def paint2(E, look, t, base, second, gain, th=TH2, two=True, accent_hit=0.0, accent_spread=1.0, sparkle=0.0, t_abs=None):
    """v2's light for one moment: the line TH2 x THICK[look] thick, the main colour blended into the second along
    the line (BLEND[look]) and the moving part in the second colour. two=False: all in the main colour."""
    Is, Im = parts(E, look, t)
    tk = th * THICK[look]
    m = BLEND[look] * E.mix if two else 0.0
    A = np.asarray(Is * (1 - m), f32) if two else np.asarray(Is + Im, f32)
    cA, sA, _ = E.light(A, th=tk)
    rgb = cA[..., None] * (base * 0.75 + WHITE * 0.25) + sA[..., None] * base
    if two:
        B = Is * m + Im
        if np.any(np.asarray(B) > 0):
            cB, sB, _ = E.light(np.asarray(B, f32) * np.ones_like(E.mix), th=tk)
            rgb += cB[..., None] * (second * 0.75 + WHITE * 0.25) + sB[..., None] * second
    if accent_hit > 0.0:
        c2, s2, _ = E.light(np.float32(accent_hit), accent_spread, th=tk)
        rgb += c2[..., None] * WHITE * 0.8 + s2[..., None] * ACCENT
    if sparkle > 0.0:
        rgb += E.sparkle(t if t_abs is None else t_abs)[..., None] * ACCENT * sparkle
    return rgb * gain


def colours_of(L):
    """The loop's two light colours (v2), worked out from three frames across it."""
    import looppics
    frames = [f for f in (looppics.frame_of(L.path, a) for a in (0.15, 0.5, 0.85)) if f is not None]
    raw, own = second_colour(frames, L.rgb, L.mode)
    L.second, L.own2 = base_colour(raw, L.mode), own
    h, sat, _ = colorsys.rgb_to_hsv(*[float(c) for c in L.second])
    if L.mode == "praise" and (h < 15 / 360 or h > 345 / 360) and sat < 0.80:   # red stays red (lifted, it reads as pink)
        L.second = np.array(colorsys.hsv_to_rgb(h, 0.80, 1.0), f32)
    return L


def caption2(img, title, sub="", swatches=()):
    """caption(), with small colour swatches (r, g, b 0..1) on the right of the strip."""
    out = caption(img, title, sub)
    h = img.shape[0]
    x = out.shape[1] - 12
    for c in reversed(list(swatches)):
        x -= 30
        cv2.rectangle(out, (x, h + 8), (x + 26, h + 36), tuple(int(v * 255) for v in c[::-1]), -1)
    return out


def hue_name(rgb):
    h, s, _ = colorsys.rgb_to_hsv(*[float(c) for c in rgb])
    names = ((15, "red"), (40, "orange"), (52, "amber"), (68, "gold"), (95, "yellow-green"), (150, "green"), (190, "teal"),
             (215, "sky blue"), (250, "blue"), (280, "indigo"), (310, "violet"), (340, "magenta"), (361, "red"))
    return next(n for lim, n in names if h * 360 < lim) if s > 0.12 else "white"


def preview2(folder, fps=30):
    """v2's preview: the thickness compared (wall and close-up), one colour against two on all ten loops, every look,
    and the video of the same praise song and worship song as before."""
    rf.idle()
    os.makedirs(folder, exist_ok=True)
    S = 0.5
    E = Edge(S)
    w, h = E.w, E.h
    loops = {k: colours_of(Loop(k, w, h, "praise" if k[0] == "p" else "worship")) for k in LOOPFILES}
    for k, L in loops.items():
        print(f"{k}: main {hue_name(L.base)} {np.round(L.base, 2)}  second {hue_name(L.second)} {np.round(L.second, 2)}"
              f"  ({'its own second colour' if L.own2 else 'a close shade'})", flush=True)
    p3, w2 = loops["p3"], loops["w2"]
    bgp, bgw = p3.frame(), w2.frame()
    lyr = {n: words(folder, n, w, h) for n in ("verse-p3", "pre-p3", "chorus-p3", "worship-w2")}

    # 1. thickness: today's line, twice (recommended), three times; one colour, so only the thickness changes
    rows = []
    for th, what in ((CORE, "TODAY: 6 px line"), (TH2, "RECOMMENDED: twice as thick (12 px; the chorus 14, the peak 16), the glow just as short"),
                     (18.0, "THICKER STILL: 18 px (for comparison)")):
        light = paint2(E, "open", 1.2, p3.base, p3.second, p3.gain, th=th / THICK["open"], two=False)
        rows.append(caption2(u8(over(bgp * p3.busy + light, lyr["chorus-p3"])), what))
    cv2.imwrite(os.path.join(folder, "edge-light-v2-thickness.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
    # ... and a corner at the wall's own pixels (one pixel here is one LED pixel on the wall)
    EF = Edge(1.0)
    bgf = next(rf.frames_of(p3.path, W, H)) * p3.busy
    crops = []
    for th, what in ((CORE, "today, 6 px"), (TH2 * THICK["open"], "recommended, chorus 14 px"), (18.0 * THICK["open"], "thicker still, chorus 22 px")):
        img = bgf + paint2(EF, "open", 1.2, p3.base, p3.second, p3.gain, th=th / THICK["open"], two=False)
        crops.append(caption2(u8(img[H - 300:, :620]), f"CORNER, ACTUAL PIXELS: {what}"))
    cv2.imwrite(os.path.join(folder, "edge-light-v2-closeup.jpg"), np.hstack(crops), [cv2.IMWRITE_JPEG_QUALITY, 92])
    del EF
    print("thickness sheets done", flush=True)

    # 2. one colour against two, on all ten loops (praise: the chorus with its sweep passing; worship: still glow);
    # the words left out here so the light itself is seen (the looks sheet and the video have them)
    for fam, keys in (("praise", ("p1", "p2", "p3", "p4", "p5")), ("worship", ("w1", "w2", "w3", "w4", "w5"))):
        rows = []
        for k in keys:
            L = loops[k]
            bg = L.frame() * (1.0 if fam == "praise" else 0.7) * L.busy
            look, t = ("open", 0.45) if fam == "praise" else ("still", 3.0)
            pair = []
            for two in (False, True):
                img = bg + paint2(E, look, t, L.base, L.second, L.gain, two=two)
                title = (f"{os.path.basename(L.path)[:-4]}: ONE COLOUR ({hue_name(L.base)}), words hidden" if not two else
                         f"TWO COLOURS: {hue_name(L.base)} + {hue_name(L.second)} ({'from the loop' if L.own2 else 'a close shade'})")
                pair.append(caption2(u8(img), title, "", (L.base,) if not two else (L.base, L.second)))
            rows.append(np.hstack(pair))
        cv2.imwrite(os.path.join(folder, f"edge-light-v2-colours-{fam}.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(f"colours {fam} done", flush=True)

    # 2b. any background: the same rules on loops from outside the Igbo set (nothing chosen by hand)
    bgdir = os.path.dirname(IGBO)
    others = [("Adire - blue.mov", "praise"), ("Gele - green.mov", "praise"), ("Akwete - wine.mov", "praise"),
              ("Gangan drum - amber.mov", "praise"), ("Delta/Delta Praise 3 - Lace and sequins, emerald.mov", "praise"),
              ("Delta/Delta Praise 5 - Injiri madras, red check.mov", "praise"), ("Hausa/Hausa Praise 1 - Kakaki trumpets, royal blue.mov", "praise"),
              ("Hausa/Hausa Praise 3 - Durbar lifidi, red gold.mov", "praise"), ("Hausa/Hausa Praise 5 - Kano skyline, sunset.mov", "praise"),
              ("Delta/Delta Worship 1 - Mangrove creek, dusk.mov", "worship"), ("Delta/Delta Worship 5 - Rain on the creek, soft blue.mov", "worship"),
              ("Hausa/Hausa Worship 2 - Sahel dawn, harmattan.mov", "worship")]
    tiles = []
    for f, fam in others:
        path = os.path.join(bgdir, f)
        if not os.path.isfile(path):
            continue
        L = colours_of(Loop(None, w, h, fam, path))
        look, t = ("open", 0.45) if fam == "praise" else ("still", 3.0)
        img = L.frame() * (1.0 if fam == "praise" else 0.7) * L.busy + paint2(E, look, t, L.base, L.second, L.gain)
        tiles.append(cv2.resize(caption2(u8(img), f"{fam.upper()}: {os.path.basename(path)[:-4]}",
                                         f"{hue_name(L.base)} + {hue_name(L.second)} ({'from the loop' if L.own2 else 'a close shade'})",
                                         (L.base, L.second)), (960, 321), interpolation=cv2.INTER_AREA))
        print("any loop:", os.path.basename(path), hue_name(L.base), "+", hue_name(L.second), flush=True)
    if len(tiles) % 2:
        tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(os.path.join(folder, "edge-light-v2-any-loop.jpg"), np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]),
                [cv2.IMWRITE_JPEG_QUALITY, 90])

    # 3. every look, v2 (colour grows with the song: verse one colour, chorus two, jubilation two + gold)
    rows = []
    dims = {"verse-p3": DIM["giantname"], "pre-p3": DIM["window"], "chorus-p3": 1.0}
    for look, t, n, what in (("verse", 1.0, "verse-p3", "VERSE: verse glow, one colour"), ("rise", 5.5, "pre-p3", "PRE-CHORUS: rise, the climbing front in the second colour"),
                             ("open", 0.45, "chorus-p3", "CHORUS: open, two colours, the sweep in the second"), ("pulse", 0.25, "verse-p3", "GROOVE: bar pulse, one colour"),
                             ("comets", 1.4, "chorus-p3", "PEAK: comets, the heads in the second colour, fuller line"), ("sparkle", 3.1, "chorus-p3", "JUBILATION: two colours + gold sparkle"),
                             ("hold", 0.0, "chorus-p3", "BAND STOPS: hold, thin, one colour")):
        bg = bgp * dims[n] * p3.busy
        light = paint2(E, look, t, p3.base, p3.second, p3.gain, sparkle=1.0 if look == "sparkle" else 0.0)
        rows.append(caption2(u8(over(bg + light, lyr[n])), what, "", (p3.base, p3.second) if BLEND[look] or look in ("rise", "comets") else (p3.base,)))
    for look, t, what in (("still", 3.0, "WORSHIP: still glow, two close shades"), ("breath", 4.0, "WORSHIP RISING: breath (full)"),
                          ("dawn", 0.0, "INTIMATE: dawn"), ("sides", 0.0, "PRAYER: side light, one colour"), ("tide", 8.0, "LONG WORSHIP: slow tide, the drift in the close shade")):
        bg = bgw * 0.7 * w2.busy
        rows.append(caption2(u8(over(bg + paint2(E, look, t, w2.base, w2.second, w2.gain), lyr["worship-w2"])), what, "",
                             (w2.base, w2.second) if BLEND[look] or look == "tide" else (w2.base,)))
    cv2.imwrite(os.path.join(folder, "edge-light-v2-looks.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("looks sheet done", flush=True)
    if os.environ.get("EDGE_STILLS") == "1":
        return

    # 4. the video: the same praise song and worship song as the first preview, v2
    out = os.path.join(folder, "edge-light-v2-preview.mp4")
    cmd = [rf.ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h + 44}", "-r", str(fps),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "1",
           "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        import psutil
        psutil.Process(p.pid).nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    dt = 1 / fps
    P = Loop("p3", w, h, "praise")
    P.second = p3.second
    sw = (P.base, P.second)

    def L2(look, lt, ta, hit=0.0, spread=1.0):
        return paint2(E, look, lt, P.base, P.second, P.gain, sparkle=1.0 if look == "sparkle" else 0.0, t_abs=ta,
                      accent_hit=hit, accent_spread=spread)
    end = SONG[-1][1] * BAR
    cur_dim = 1.0
    for i in range(int(end * fps)):
        t = i * dt
        bar = t / BAR
        k = next(j for j, x in enumerate(SONG) if x[0] <= bar < x[1])
        b0, b1, sec, look, n, what = SONG[k]
        lt = t - b0 * BAR
        hit = 0.0
        if sec == "CHORUS":
            hit = float(env(lt, 0.06, 0.9)) * 0.40
        if sec.startswith("LAST CHORUS"):
            hit = float(env(lt, 0.04, 0.6)) * 0.75
        light = L2(look, lt, t, hit if hit > 0.002 else 0.0, 1.1 if sec == "CHORUS" else 1.2)
        if k and lt < BEAT and SONG[k - 1][3] != "hold" and look != "hold":
            q = lt / BEAT
            pk = SONG[k - 1]
            light = light * q + L2(pk[3], t - pk[0] * BAR, t) * (1 - q)
        if sec == "THE SONG ENDS":
            light *= max(0.0, 1 - lt / 3.0)
        want_dim = (DIM.get("giantname") if n == "verse-p3" else DIM["window"] if n == "pre-p3" else 1.0) if n else 1.0
        cur_dim += (want_dim - cur_dim) * 0.06
        img = P.frame(2) * cur_dim * P.busy + light
        if n:
            img = over(img, lyr[n] if n in lyr else words(folder, n, w, h))
        cols = sw if (BLEND[look] or look in ("rise", "comets")) else sw[:1]
        p.stdin.write(caption2(u8(img), f"PRAISE  {sec}  (bar {int(bar) + 1})", what, cols).tobytes())
        if i % 300 == 0:
            print(f"praise {t:.0f}/{end:.0f} s", flush=True)
    # the same chorus on three loops with clear second colours, so the two colours are seen moving (8 s each)
    for k, look, what in (("p1", "open", "Chorus, open: green ends, gold along the top and bottom, the sweep in gold"),
                          ("p4", "comets", "Peak, comets: orange ends, the sky's violet along the edges and in the comet heads"),
                          ("p2", "sparkle", "Jubilation: ivory-orange ends, the cloth's red, gold sparkle")):
        Lv = Loop(k, w, h, "praise")
        Lv.second = loops[k].second
        lw = words(folder, f"chorus-{k}", w, h)
        for i in range(int(8 * fps)):
            t = i * dt
            fade = min(1.0, t / 0.5, (8 - t) / 0.5)
            light = paint2(E, look, t, Lv.base, Lv.second, Lv.gain, sparkle=1.0 if look == "sparkle" else 0.0, t_abs=t) * fade
            img = over(Lv.frame(2) * Lv.busy + light, lw)
            p.stdin.write(caption2(u8(img), f"PRAISE  TWO COLOURS ON OTHER LOOPS: {os.path.basename(Lv.path)[:-4]}", what,
                                   (Lv.base, Lv.second)).tobytes())
        print("other loop", k, flush=True)
    Wl = Loop("w2", w, h, "worship")
    Wl.second = w2.second
    end = WORSHIP[-1][1]
    for i in range(int(end * fps)):
        t = i * dt
        k = next(j for j, x in enumerate(WORSHIP) if x[0] <= t < x[1])
        a, b, sec, look, what = WORSHIP[k]
        lt = t - a
        light = paint2(E, look, lt, Wl.base, Wl.second, Wl.gain)
        if k and lt < 3.0:
            q = lt / 3.0
            q = q * q * (3 - 2 * q)
            pa = WORSHIP[k - 1]
            light = light * q + paint2(E, pa[3], t - pa[0], Wl.base, Wl.second, Wl.gain) * (1 - q)
        if t < 2.0:
            light *= t / 2.0
        if t > end - 2.0:
            light *= max(0.0, (end - t) / 2.0)
        img = over(Wl.frame(2) * 0.7 * Wl.busy + light, lyr["worship-w2"])
        cols = (Wl.base, Wl.second) if (BLEND[look] or look == "tide") else (Wl.base,)
        p.stdin.write(caption2(u8(img), f"WORSHIP  {sec}", what, cols).tobytes())
        if i % 300 == 0:
            print(f"worship {t:.0f}/{end:.0f} s", flush=True)
    p.stdin.close()
    p.wait()
    print("video done", flush=True)


# ------------------------------------------------------------------------------------------------ the clips (DXV)
# 3.21: v2 in Resolume. Each look is a pair of clips played together on two layers: "Colour 1" (the main colour's share)
# and "Colour 2" (the second colour's share and the moving parts), each turned to its colour by its own Hue Rotate.
# One-colour looks play "Off" (black) on Colour 2. The hits (gold, not turned) are on their own layer.
# (3.20's clips, one layer, 6 px, are in Praise Backgrounds\\Edge light.)
OUT = os.environ.get("EDGE_OUT") or os.path.join(os.path.expanduser("~"), "Videos", "Praise Backgrounds", "Edge light 2")
BASE0 = np.array(colorsys.hsv_to_rgb(0.0, 0.75, 1.0), f32)   # the clips' colour; Hue Rotate turns it to the loop's
FILES = {"c1": "Colour 1", "c2": "Colour 2", "hits": "Hits"}
SECOND = ("rise", "open", "comets", "sparkle", "still", "breath", "dawn", "tide")   # the looks with a Colour 2 clip
_LOOK = {   # look: (title, seconds, fps, BPM Sync, plays once). Praise ones: 16 beats at 120 BPM, BPM Sync.
    "verse": ("Verse glow", 16.0, 30, False, False), "pulse": ("Bar pulse", 16 * BEAT, 60, True, False),
    "rise": ("Rise", 16 * BEAT, 60, True, True), "open": ("Open", 16 * BEAT, 60, True, False),
    "comets": ("Comets", 16 * BEAT, 60, True, False), "sparkle": ("Sparkle base", 16 * BEAT, 60, True, False),
    "hold": ("Hold", 2.0, 30, False, False), "still": ("Worship still", 12.0, 30, False, False),
    "breath": ("Worship breath", 8.0, 30, False, False), "dawn": ("Worship dawn", 10.0, 30, False, False),
    "sides": ("Worship side light", 14.0, 30, False, False), "tide": ("Worship tide", 60.0, 30, False, False)}
CLIPS = {("c1", k): v for k, v in _LOOK.items()}
CLIPS.update({("c2", k): _LOOK[k] for k in SECOND})
CLIPS[("c2", "off")] = ("Off", 1.0, 30, False, False)
CLIPS.update({("hits", "points"): ("Sparkle points", 16 * BEAT, 60, True, False),
              ("hits", "bloom"): ("Chorus bloom", 2.0, 60, False, True),
              ("hits", "flash"): ("Comeback flash", 1.5, 60, False, True)})


def fade_end(t, T, last=0.5):
    """1, then down to exactly 0 over the last `last` seconds (a one-shot ends black: its held last frame shows nothing)."""
    return float(smooth(T, T - last, t))


def clip_frame(E, layer, key, t):
    """One frame of a clip at full strength (the director sets the strength for each loop), as light on black."""
    secs = CLIPS[(layer, key)][1]
    if layer == "hits":
        if key == "points":
            return E.sparkle(t)[..., None] * ACCENT
        hit = (float(env(t, 0.06, 0.9)) * 0.40 if key == "bloom" else float(env(t, 0.04, 0.6)) * 0.75) * STRENGTH
        hit *= fade_end(t, secs)
        c, sp, _ = E.light(np.float32(hit), 1.1 if key == "bloom" else 1.2, th=TH2 * THICK["open"])
        return c[..., None] * WHITE * 0.8 + sp[..., None] * ACCENT
    if key == "off":
        return np.zeros((E.h, E.w, 3), f32)
    Is, Im = parts(E, key, t)
    m = BLEND[key] * E.mix
    if layer == "c1":
        I = Is * (1 - m) + (0.0 if key in SECOND else Im)
    else:
        I = Is * m + Im
    k = STRENGTH * (W_STRENGTH if key in ("still", "breath", "dawn", "sides", "tide") else 1.0)
    c, sp, _ = E.light(np.asarray(I, f32) * k * np.ones_like(E.mix), th=TH2 * THICK[key])
    return c[..., None] * (BASE0 * 0.75 + WHITE * 0.25) + sp[..., None] * BASE0


_WK = {}


def _work(job):
    layer, key, i = job
    if "E" not in _WK:
        _WK["E"] = Edge(1.0)
    fps = CLIPS[(layer, key)][2]
    return (np.clip(clip_frame(_WK["E"], layer, key, i / fps), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


def clip_path(layer, key):
    return os.path.join(OUT, f"{FILES[layer]} - {CLIPS[(layer, key)][0]}.mov")


def render(jobs, workers=2):
    """The clips for Resolume, into the Edge light 2 folder of the backgrounds (written as .part, then put in place)."""
    import time
    from multiprocessing import Pool
    os.makedirs(OUT, exist_ok=True)
    E = Edge(0.25)
    for layer, key in jobs:
        title, secs, fps, _, once = CLIPS[(layer, key)]
        n = round(secs * fps)
        if not once:   # a loop must join up: its first frame and the one after its last are the same
            seam = float(np.abs(clip_frame(E, layer, key, 0.0) - clip_frame(E, layer, key, n / fps)).max())
            if seam > 0.02:
                raise SystemExit(f"{FILES[layer]} {title} does not loop (seam {seam:.3f})")
        mov = clip_path(layer, key)
        part = mov + ".part"
        cmd = [rf.ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
               "-i", "-", "-c:v", "dxv", "-pix_fmt", "rgba", "-f", "mov", part]
        t0 = time.time()
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            import psutil
            psutil.Process(p.pid).nice(psutil.IDLE_PRIORITY_CLASS)
        except Exception:
            pass
        with Pool(workers, initializer=rf.idle) as pool:
            for k, buf in enumerate(pool.imap(_work, [(layer, key, i) for i in range(n)], chunksize=4)):
                p.stdin.write(buf)
                if k % 300 == 0:
                    print(f"{FILES[layer]} {title}: frame {k}/{n}  {time.time() - t0:.0f}s", flush=True)
        p.stdin.close()
        if p.wait() != 0:
            raise SystemExit(f"ffmpeg failed on {FILES[layer]} {title}")
        os.replace(part, mov)
        print(f"done {FILES[layer]} {title} ({n} frames) in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    rf.idle()
    if "--render" in sys.argv:   # (looks named: their clips on every layer; none named: all)
        want = [a for a in sys.argv[1:] if not a.startswith("--")]
        render([j for j in CLIPS if not want or j[1] in want])
    elif "--preview2" in sys.argv:
        rest = [a for a in sys.argv[1:] if a != "--preview2"]
        preview2(rest[0] if rest else os.path.join(BASEDIR, "Archive", "Design stills", "Edge light"))
    elif "--preview" in sys.argv:
        rest = [a for a in sys.argv[1:] if a != "--preview"]
        preview(rest[0] if rest else os.path.join(BASEDIR, "Archive", "Design stills", "Edge light"))
    else:
        print(__doc__)
