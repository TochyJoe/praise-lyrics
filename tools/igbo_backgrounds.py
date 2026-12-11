"""Igbo (South-East Nigeria) background loops for Resolume: 5 for praise, 5 for worship. No logos, emblems, masks or
religious/cultural symbols anywhere, no drawn people: Igbo music, cloth, wall painting, carving and the land, kept mostly
to light and pattern.

Same frame and rules as the Hausa and Delta loops (tools/hausa_backgrounds.py does the rendering): 2560x768, 60 fps,
seamless. Praise loops are 8 s (480 frames = 16 beats at 120 BPM) and move on the beat; worship loops are 16 s, slow
and DARK (night, low light). Each is written as Resolume's DXV .mov plus a spare H.264 .mp4 into
Videos\\Praise Backgrounds\\Igbo.

    python tools/igbo_backgrounds.py --preview <folder> [p1 w2 ...]   stills + a seam check
    python tools/igbo_backgrounds.py p1 p2 ...                        render (or: all)

Runs at idle priority: ProPresenter, Resolume and Praise Lyrics always come first.
"""
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hausa_backgrounds as hb  # noqa: E402
import delta_backgrounds as db  # noqa: E402  (its drawing tools; it sets hb.LOOKS too, so ours are set after it)
from hausa_backgrounds import W, H, f32, TAU, grid, C, sstep, lerp, env, pnoise, bloom, local  # noqa: E402
from delta_backgrounds import gradient, drift, Ink, normal, light, palm, treeline  # noqa: E402

OUT = os.path.join(os.path.expanduser("~"), "Videos", "Praise Backgrounds", "Igbo")


# ---------------------------------------------------------------------------------------------------------------- tools
def ridge(seed, sigma, amp):
    """A smooth line across the frame (wraps at the edges), as heights in pixels."""
    rng = np.random.default_rng(seed)
    F = np.fft.rfft(rng.standard_normal(W))
    f = np.fft.rfftfreq(W)
    n = np.fft.irfft(F * np.exp(-2 * math.pi ** 2 * sigma ** 2 * f ** 2), n=W)
    return ((n - n.mean()) / (n.std() + 1e-9) * amp).astype(f32)


def hill(seed, base, a1, a2, a3):
    """The top edge of one range of hills: broad shapes, smaller shoulders and a little roughness."""
    return (base + ridge(seed, 280, a1) + ridge(seed + 1, 70, a2) + ridge(seed + 2, 10, a3)).astype(f32)


def cover(top):
    """0..1 cover of the land under a hill line (smooth edge)."""
    _, Y = grid()
    return np.clip(Y - top[None, :] + 0.5, 0, 1).astype(f32)


def stars(rng, n, y1, a=(0.25, 0.9)):
    return [(rng.uniform(0, W), rng.uniform(0, y1), rng.uniform(*a) * (1 - rng.uniform(0, 1) * 0.3), rng.random())
            for _ in range(n)]


def draw_stars(img, st, t, col=C(0.88, 0.92, 1.0), speed=2):
    for (sx, sy, a, ph) in st:
        tw = a * (0.65 + 0.35 * math.sin(TAU * (speed * t + ph)))
        xi, yi = int(sx), int(sy)
        img[yi, xi] += tw * col
        if xi + 1 < W:
            img[yi, xi + 1] += tw * 0.3 * col
        if yi + 1 < H:
            img[yi + 1, xi] += tw * 0.3 * col


def glow_dot(img, x, y, core, wide, col, r=None):
    """A small light: a sharp core and a soft glow (core and wide are strengths; r: the glow's size)."""
    r = r or 14
    sl, u, v, dx, dy = local(x, y, 1.0, 0.0, 3 * r)
    if u.size:
        d2 = dx * dx + dy * dy
        img[sl] += (np.exp(-d2 / 3.0) * core + np.exp(-d2 / (r * r)) * wide)[..., None] * col


def ease_out(u):
    u = np.clip(u, 0, 1)
    return 1 - (1 - u) ** 3


def ease_inout(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


# =========================================================================================================== PRAISE
def bell(O, ang, L, w0, w1, ham):
    """An ogene bell lying along ang, from its closed top O to its open mouth: the box it is in, its cover, its colour
    without shine, its shine, and its lip (the parts that flash when it is struck)."""
    a = (math.cos(ang), math.sin(ang))
    cx, cy = O[0] + a[0] * (L - 120) / 2, O[1] + a[1] * (L - 120) / 2
    sl, u, v, dx, dy = local(cx, cy, 1.0, ang, (L + 120) / 2 + w1 + 30)
    uu = u + (L + 120) / 2 - 120                          # 0 at the closed top, L at the mouth, the handle behind 0
    q = np.clip(uu / L, 0, 1)
    w = w0 + (w1 - w0) * q ** 1.15 + 5 * q ** 12          # straight flaring sides, a little lip
    body = np.clip(w - np.abs(v) + 0.5, 0, 1) * np.clip(uu + 0.5, 0, 1) * np.clip(L - uu + 0.5, 0, 1)
    wm = w0 + (w1 - w0) + 5
    md = ((uu - L) / (0.20 * wm)) ** 2 + (v / wm) ** 2     # the open mouth, seen nearly side-on
    mouth = np.clip((1 - np.sqrt(md)) * wm * 0.3 + 0.5, 0, 1)
    handle = np.clip(5.5 - np.abs(v) + 0.5, 0, 1) * np.clip(-uu + 0.5, 0, 1) * np.clip(uu + 120.5, 0, 1)
    cov = np.maximum(np.maximum(body, mouth), handle)
    px, py = -math.sin(ang), math.cos(ang)
    s = np.clip(v / np.maximum(w, 1) + 0.03 * ham[sl], -0.99, 0.99)        # hammered, hand-forged metal
    sh = np.clip(v / 5.5, -0.99, 0.99)
    s = np.where(handle > body, sh, s)
    nz = np.sqrt(1 - s * s)
    nx, ny = s * px, s * py
    dif, sp = light(nx, ny, nz, (-0.30, -0.80, 0.55), 30)
    brass = C(0.80, 0.56, 0.24)
    base = brass * (0.08 + 0.78 * dif)[..., None] + ((1 - nz) ** 3 * 0.22)[..., None] * C(0.10, 0.55, 0.32)
    base = np.where((handle > body)[..., None], base * 0.45, base)
    shine = (sp * 0.85)[..., None] * C(1.0, 0.93, 0.78)
    inside = md < 1.0
    rim = sstep(0.55, 0.95, md)
    dark = lerp(C(0.03, 0.02, 0.012), C(0.20, 0.12, 0.05), np.clip(1 - md, 0, 1)[..., None] * 0.4)
    lipc = brass * (0.55 + 0.45 * np.clip(-np.cos(np.arctan2(v, uu - L)) * 0.5 + 0.5, 0, 1))[..., None]
    base = np.where(inside[..., None], lerp(dark, lipc, rim[..., None]), base)
    shine = np.where(inside[..., None], 0, shine)
    lip = (rim * inside)[..., None] * C(1.0, 0.82, 0.45)
    mx_, my_ = O[0] + a[0] * L, O[1] + a[1] * L
    qc = 0.70                                              # where the stick strikes it: on the lower side
    if py < 0:
        px, py = -px, -py
    wc = w0 + (w1 - w0) * qc ** 1.15 + 3
    contact = (O[0] + a[0] * L * qc + px * wc, O[1] + a[1] * L * qc + py * wc)
    return sl, cov[..., None].astype(f32), base.astype(f32), shine.astype(f32), lip.astype(f32), (mx_, my_), contact, (px, py)


class Ogene:
    """Praise 1: the ogene, the Igbo metal gong that drives the praise: the low bell and the high bell, hand-forged
    brass, lie in the lower corners; every beat one of them is struck (the low bell on the strong beats, the high bell
    answering, a small extra note off the beat), it flashes, and a ring of gold light goes out from its mouth over a
    deep emerald ground, catching glitter as it passes."""
    title = "Igbo Praise 1 - Ogene bells, gold on emerald"
    frames = 480
    BELLS = (((150, 712), math.radians(-34), 250, 20, 68), ((W - 150, 718), math.radians(214), 215, 17, 57))
    GOLD, DEEP, WHITE = C(1.0, 0.74, 0.32), C(0.95, 0.52, 0.16), C(1.0, 0.95, 0.82)
    SHOW = 0.85                                         # how strongly the bells show over the ground

    def setup(self):
        X, Y = grid()
        rng = np.random.default_rng(1201)
        bg = gradient([(0.0, (0.003, 0.016, 0.012)), (0.55, (0.010, 0.060, 0.042)), (1.0, (0.025, 0.150, 0.095))], Y / H)
        bg *= (0.85 + 0.15 * pnoise(H, W, 40, 1202))[..., None]
        ham = pnoise(H, W, 1.6, 1206)
        self.bells = [bell(O, ang, L, w0, w1, ham) for (O, ang, L, w0, w1) in self.BELLS]
        self.SRC = [b[5] for b in self.bells]
        self.sticks = []                                 # each bell's striking stick, held from below the frame
        for b in self.bells:
            (cxp, cyp), (px, py) = b[6], b[7]
            ang = math.atan2(py, px) + (0.45 if px > 0 else -0.45)
            self.sticks.append(((cxp, cyp), (px, py), (cxp + math.cos(ang) * 230, cyp + math.sin(ang) * 230)))
        for sx, sy in self.SRC:
            bg += (np.exp(-(((X - sx) / 520) ** 2 + ((Y - sy) / 420) ** 2)) * 0.10)[..., None] * C(0.30, 0.85, 0.55)
        self.bg = bg.astype(f32)
        glit = np.zeros((H, W), f32)                     # fine gold glitter, lit only where a ring passes
        n = int(H * W * 0.0016)
        glit[rng.integers(0, H, n), rng.integers(0, W, n)] = rng.uniform(0.3, 1.0, n) ** 2
        self.spark = (cv2.GaussianBlur(glit, (0, 0), 0.7) * 4.0).astype(f32)
        Xh, Yh = grid(W // 2, H // 2)
        self.d = [(np.sqrt((Xh * 2 - sx) ** 2 + (Yh * 2 - sy) ** 2) / 2).astype(f32) for sx, sy in self.SRC]
        self.strikes = [(b, b % 2, 1.0 if b % 4 == 0 else 0.72) for b in range(16)]
        self.strikes += [(b + 0.5, 1, 0.42) for b in (3, 7, 11, 15)]
        self.motes = [(rng.uniform(0, W), rng.uniform(0, H), rng.random(), int(rng.integers(1, 3)), rng.uniform(0.3, 1.0))
                      for _ in range(110)]

    def frame(self, t):
        beat = 16 * t
        e = env(t)
        core = np.zeros((H // 2, W // 2), f32)
        halo = np.zeros_like(core)
        near = np.zeros_like(core)
        flash = [0.0, 0.0]
        for (b, s, a0) in self.strikes:
            age = (beat - b) % 16
            if age >= 4:
                continue
            flash[s] += a0 * math.exp(-4.0 * age)
            r = (60 + 1650 * (1 - math.exp(-0.65 * age))) / 2
            w = (3 + 5 * age) / 2
            a = a0 * math.exp(-0.85 * age) * (1 - float(sstep(3.0, 4.0, age))) * float(sstep(0.0, 0.08, age))
            if a < 0.005:
                continue
            x = self.d[s] - f32(r)
            core += f32(a) * np.exp(-(x / f32(w)) ** 2)
            halo += f32(a) * np.exp(-(x / f32(w * 7 + 26)) ** 2)
            near += f32(a) * np.exp(-(x / f32(w * 2.2 + 6)) ** 2)
        up = lambda z: cv2.resize(z, (W, H), interpolation=cv2.INTER_LINEAR)
        core, halo, near = up(core), up(halo), up(near)
        img = self.bg.copy()
        img += halo[..., None] * 0.20 * self.DEEP
        img += core[..., None] * 1.05 * self.GOLD
        img += (self.spark * np.minimum(near, 1.0) * (0.8 + 0.6 * e))[..., None] * self.WHITE
        ink, hil = Ink(), Ink()                                    # the sticks lift away and come down on each note
        for k, (P, (px, py), G) in enumerate(self.sticks):
            mine = sorted({b for (b, s, _a) in self.strikes if s == k})
            since = min((beat - b) % 16 for b in mine)
            until = min(((b - beat) % 16) or 16 for b in mine)
            lift = math.sin(math.pi * since / (since + until)) ** 0.8
            T = (P[0] + px * 75 * lift, P[1] + py * 75 * lift)
            ink.line(T, G, 8.0)
            hil.line((T[0] - 1.5, T[1] - 1.5), (G[0] - 1.5, G[1] - 1.5), 2.0)
        stick = (ink.get() * self.SHOW)[..., None]
        img = img * (1 - stick) + (C(0.11, 0.065, 0.035) + hil.get()[..., None] * C(0.20, 0.13, 0.07)) * stick
        for k, (sl, cov, base, shine, lip, _m, _p, _d) in enumerate(self.bells):     # the bells, flashing when struck
            f = min(flash[k], 1.5)
            col = base * (1 + 0.35 * f) + shine * (1 + 2.2 * f) + lip * (0.25 + 1.4 * f)
            c = cov * self.SHOW
            img[sl] = img[sl] * (1 - c) + col * c
        for (x0, y0, ph, c, a) in self.motes:                       # gold dust drifting up, brighter on the beat
            f = (c * t + ph) % 1.0
            x = x0 + 25 * math.sin(TAU * (t + ph))
            y = (y0 - H * c * t) % H
            b = a * (0.25 + 0.75 * e) * math.sin(math.pi * f) * 0.5
            if b > 0.01:
                glow_dot(img, x, y, b, b * 0.12, self.GOLD, 6)
        return bloom(img, 0.6, 0.5, 20)


class AkwaOcha:
    """Praise 2: akwa ocha, the white cloth woven by Igbo women, ivory with red and black bands and a row of woven red
    diamonds; it hangs in deep folds, a wave snaps through it every two beats and the light runs over it."""
    title = "Igbo Praise 2 - Akwa ocha, ivory and red"
    frames = 480
    IV, RED, BLK, GOLD = (0.90, 0.84, 0.70), (0.60, 0.05, 0.05), (0.05, 0.04, 0.04), (0.95, 0.70, 0.22)
    WARP = ((150, IV), (10, RED), (4, IV), (4, BLK), (4, IV), (10, RED), (110, IV), (6, GOLD), (110, IV))   # 408 wide
    PH = 384
    ANG = math.radians(-5)

    def setup(self):
        warp = np.array(sum(([c] * w for w, c in self.WARP), []), f32)
        Pw, Ph = len(warp), self.PH
        weft = np.array([self.IV] * Ph, f32)
        for y0, h, c in ((136, 5, self.RED), (146, 3, self.BLK), (233, 3, self.BLK), (241, 5, self.RED)):
            weft[y0:y0 + h] = c
        I, J = np.meshgrid(np.arange(Pw), np.arange(Ph))
        twill = (((I // 2) + (J // 2)) % 3) == 0
        tex = np.where(twill[..., None], warp[I], weft[J])
        thr = np.where(twill, 0.84 + 0.16 * np.cos(TAU * I / 3) ** 2, 0.84 + 0.16 * np.cos(TAU * J / 3) ** 2)
        # the woven diamonds: red, a black edge, a gold heart (weft floats: little streaks across)
        dx = ((I % 68) - 34).astype(f32)
        dy = (J - 190).astype(f32)
        dd = np.abs(dx) + np.abs(dy) * 1.15
        band = (J > 150) & (J < 231)
        for lim, c in ((30, self.BLK), (26, self.RED), (9, self.BLK), (6, self.GOLD)):
            m = band & (dd <= lim)
            tex = np.where(m[..., None], np.array(c, f32), tex)
        thr = np.where(band & (dd <= 30), 0.80 + 0.20 * np.cos(TAU * J / 2) ** 2, thr)
        rng = np.random.default_rng(1301)
        tex = tex * (thr * (0.94 + 0.06 * rng.random((Ph, Pw))))[..., None]
        self.tex = cv2.GaussianBlur(tex.astype(f32), (0, 0), 0.7)
        self.Pw, self.Ph = Pw, Ph
        self.hg = grid(W // 2, H // 2)
        X, Y = grid()
        self.vig = (1 - 0.34 * sstep(0.2, 1.2, ((X - W / 2) / (W * 0.6)) ** 2 + ((Y - H / 2) / H) ** 2)).astype(f32)

    def frame(self, t):
        X, Y = grid()
        e = env(t)
        Xh, Yh = self.hg
        xf = Xh * 2
        ph = (t * 8) % 1.0
        h = np.zeros_like(Xh)
        hx = np.zeros_like(Xh)
        for lam, A, cyc, p0 in ((330, 28, 1, 0.9), (190, 10, -1, 2.3), (700, 22, 1, 5.1)):
            k = TAU / lam
            arg = k * (xf - 0.10 * Yh * 2) + f32(TAU * cyc * t + p0)
            h += A * np.sin(arg)
            hx += A * k * np.cos(arg)
        c0 = W + 500 - (W + 1000) * ph                  # the wave runs right to left through the cloth every two beats
        dd = (xf - c0) / 70
        env_w = 18 * math.exp(-1.8 * ph) * np.exp(-((xf - c0) / 300) ** 2)
        h += env_w * np.sin(dd)
        hx += env_w * np.cos(dd) / 70 + env_w * np.sin(dd) * (-2 * (xf - c0) / 300 ** 2)
        up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
        h, hx = up(h), up(hx)
        u = X + 0.6 * h
        v = Y.copy()
        ca, sa = math.cos(self.ANG), math.sin(self.ANG)
        uu, vv = u * ca - v * sa, u * sa + v * ca
        mx = np.mod(uu, self.Pw).astype(f32)
        my = np.mod(vv + 40, self.Ph).astype(f32)
        col = cv2.remap(self.tex, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        nx, ny, nz = normal(hx, np.zeros_like(hx), 1.0)
        dif, sp = light(nx, ny, nz, (0.55, -0.45, 0.70), 18)
        ao = 0.78 + 0.22 * np.clip(h / 40 + 0.5, 0, 1)
        img = col * (0.10 + 0.86 * dif * ao)[..., None] + (sp * 0.16)[..., None] * C(1.0, 0.94, 0.86)
        sweep = np.exp(-((X - c0) / 380) ** 2) * 0.20 * math.exp(-1.2 * ph)
        img *= (self.vig * (0.80 + 0.07 * e) + sweep)[..., None]
        return bloom(img, 0.85, 0.30, 18)


# ---- uli: flowing lines in the manner of Igbo uli wall painting (spirals, waves, arcs, dot rows, zigzags) ----------
def _spiral(cx, cy, r0, r1, turns, a0, sgn, sy=0.92):
    th = np.linspace(0, turns * TAU, int(turns * 220))
    q = th / th[-1]
    r = r0 + (r1 - r0) * q
    return np.stack([cx + r * np.cos(a0 + sgn * th), cy + sy * r * np.sin(a0 + sgn * th)], 1)


def _wave(x0, x1, y0, A, lam, ph, A2=0.0, lam2=1.0):
    xs = np.arange(x0, x1, 2.0)
    return np.stack([xs, y0 + A * np.sin(TAU * xs / lam + ph) + A2 * np.sin(TAU * xs / lam2 + 2 * ph)], 1)


def _arc(cx, cy, r, a0, a1, sy=1.0):
    th = np.linspace(a0, a1, max(8, int(abs(a1 - a0) * r / 2)))
    return np.stack([cx + r * np.cos(th), cy + sy * r * np.sin(th)], 1)


def _zigzag(x0, x1, y0, amp, n):
    xs = np.linspace(x0, x1, 2 * n + 1)
    ys = y0 + amp * np.array([(-1) ** k for k in range(2 * n + 1)], np.float64)
    out = []
    for k in range(2 * n):
        for q in np.linspace(0, 1, 12, endpoint=False):
            out.append((xs[k] + (xs[k + 1] - xs[k]) * q, ys[k] + (ys[k + 1] - ys[k]) * q))
    out.append((xs[-1], ys[-1]))
    return np.array(out)


def _len(p):
    seg = np.hypot(*np.diff(p, axis=0).T)
    return np.concatenate([[0.0], np.cumsum(seg)])


def uli_curves(mirror=False, sparse=False):
    """The motifs, as curves; each is a list of strokes (points, s 0..1 along the motif, width, dot)."""
    out = []

    def line(p, wd=3.2):
        s = _len(p)
        out.append([(p, s / max(s[-1], 1), wd, False)])

    def dots_on(p, every=22, r=3.6, off=(0.0, 0.0)):
        s = _len(p)
        n = max(2, int(s[-1] // every))
        st = []
        for k in range(n + 1):
            q = k / n
            x, y = np.interp(q * s[-1], s, p[:, 0]) + off[0], np.interp(q * s[-1], s, p[:, 1]) + off[1]
            st.append((np.array([[x, y]]), np.array([q]), r, True))
        out.append(st)

    def ladder(p, every=18, ln=12, wd=2.4):
        s = _len(p)
        st = [(p, s / s[-1], wd + 0.6, False)]
        n = int(s[-1] // every)
        for k in range(1, n):
            q = k / n
            i = int(np.searchsorted(s, q * s[-1]))
            i = min(max(i, 1), len(p) - 1)
            d = p[i] - p[i - 1]
            nrm = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9)
            st.append((np.array([p[i], p[i] + nrm * ln]), np.array([q, q]), wd, False))
        out.append(st)

    # left: a big spiral ringed with dots, crescents above it, a zigzag column
    sp = _spiral(300, 390, 16, 185, 2.6, 0.3, 1)
    line(sp, 3.6)
    dots_on(_arc(300, 390, 222, -2.6, 2.2, 0.92), 24)
    line(_wave(450, 680, 150, 16, 230, 0.0), 3.0)
    line(_wave(450, 680, 122, 16, 230, 0.0), 2.4)
    line(_zigzag(70, 640, 700, 22, 9), 2.8)
    if not sparse:
        ladder(_arc(700, 420, 120, -1.2, 1.2))
    # right: a spiral the other way, rainbow arcs rising from the bottom, a ladder line
    line(_spiral(2250, 360, 14, 170, 2.4, 2.6, -1), 3.6)
    for r in (90, 125, 160) if not sparse else (110, 150):
        line(_arc(1950, 790, r, math.pi + 0.08, TAU - 0.08), 3.0)
    dots_on(_arc(1950, 790, 195, math.pi + 0.15, TAU - 0.15), 22)
    ladder(_wave(2050, 2540, 90, 26, 260, 1.0))
    if not sparse:
        dots_on(_arc(2250, 360, 205, 0.4, 5.6, 0.92), 26)
    # top and bottom: long waves across, dots riding under the top one, ticks on the bottom one
    top = _wave(760, 1830, 70, 18, 330, 0.4, 6, 90)
    line(top, 3.0)
    dots_on(top, 26, 3.2, (0.0, 30.0))
    ladder(_wave(720, 1840, 712, 16, 290, 2.0, 5, 110), 20, 14)
    # a few small ones nearer the middle (the words sit over these)
    line(_spiral(1010, 250, 6, 52, 1.8, 0.0, 1), 2.6)
    line(_spiral(1560, 520, 6, 52, 1.8, 3.0, -1), 2.6)
    if not sparse:
        line(_zigzag(1150, 1410, 600, 12, 5), 2.4)
        dots_on(_wave(1210, 1390, 170, 10, 180, 0.0), 18)
    if mirror:
        for st in out:
            for k, (p, s, wd, dot) in enumerate(st):
                q = p.copy()
                q[:, 0] = W - q[:, 0]
                st[k] = (q, s, wd, dot)
    return out


class Uli:
    """Praise 3: uli, the flowing line painting of Igbo women, in white chalk light on a red-earth wall: spirals, waves,
    arcs and rows of dots draw themselves one after another on the beat, glow, and slowly fade, while their painted
    lines stay faintly on the wall. Decoration only: no figures, no signs."""
    title = "Igbo Praise 3 - Uli lines, white on red earth"
    frames = 480
    UNITS = 16                     # the loop in beats; the timings below are in beats
    DRAW, HOLD, FADE = 1.5, 6.0, 4.0
    LINE, HEAD = C(1.0, 0.92, 0.80), C(1.0, 0.78, 0.45)
    HALO = C(1.0, 0.55, 0.28)
    GHOST = 0.10
    BEAT = True
    MIRROR, SPARSE = False, False
    EASE = staticmethod(ease_out)
    HEADK = 1.6                    # how bright the drawing tip is
    GROUP = 1                      # curves that start together (neighbours in uli_curves)

    def wall(self):
        X, Y = grid()
        base = gradient([(0.0, (0.15, 0.045, 0.025)), (0.6, (0.22, 0.07, 0.035)), (1.0, (0.17, 0.05, 0.028))], Y / H)
        plaster = 0.80 + 0.14 * pnoise(H, W, 45, 1401) + 0.06 * pnoise(H, W, 2.0, 1402)
        lit = 0.75 + 0.35 * np.exp(-(((X - W * 0.5) / 1300) ** 2 + ((Y + 100) / 700) ** 2))
        return (base * (plaster * lit)[..., None]).astype(f32)

    def setup(self):
        self.bg = self.wall()
        curves = uli_curves(self.MIRROR, self.SPARSE)
        n = len(curves)
        ids = np.full((H, W), -1, np.int16)
        smap = np.zeros((H, W), f32)
        cov = np.zeros((H, W), f32)
        lens = np.zeros(n, f32)
        for i, strokes in enumerate(curves):
            ink = Ink()
            sm = np.full((H, W), -1.0, f32)
            total = 0.0
            for (p, s, wd, dot) in strokes:
                if dot:
                    ink.disc(tuple(p[0]), wd)
                    cv2.circle(sm, (int(round(p[0][0])), int(round(p[0][1]))), int(wd + 3), float(s[0]), -1)
                    continue
                total = max(total, float(_len(p)[-1]))
                for k in range(len(p) - 1):
                    wk = wd * (0.55 + 0.45 * math.sin(math.pi * min(max(s[k], 0.02), 0.98)) ** 0.5)
                    ink.line(tuple(p[k]), tuple(p[k + 1]), wk)
                    cv2.line(sm, (int(round(p[k][0])), int(round(p[k][1]))), (int(round(p[k + 1][0])), int(round(p[k + 1][1]))),
                             float(s[k]), int(wk + 5))
            c = ink.get()
            m = (c > cov) & (sm >= 0)
            ids[m] = i
            smap[m] = sm[m]
            cov = np.where(m, c, cov)
            lens[i] = max(total, 400.0)
        keep = np.flatnonzero((cov > 0.004).ravel())
        self.keep = keep
        self.cid = ids.ravel()[keep].astype(np.int32)
        self.s = smap.ravel()[keep]
        self.cov = cov.ravel()[keep]
        m = -(-n // self.GROUP)
        order = np.random.default_rng(1403).permutation(m)
        gstart = np.zeros(m, f32)
        gstart[order] = (np.arange(m) * self.UNITS / m).astype(f32)
        self.start = gstart[np.arange(n) // self.GROUP]
        self.lens = lens

    def frame(self, t):
        u = t * self.UNITS
        e = env(t) if self.BEAT else 0.0
        age = (u - self.start) % self.UNITS
        prog = self.EASE(age / self.DRAW)
        fade = 1 - sstep(self.DRAW + self.HOLD, self.DRAW + self.HOLD + self.FADE, age)
        head = 1 - sstep(self.DRAW, self.DRAW + 0.5, age)
        P, Fd, Hd, L = prog[self.cid], fade[self.cid], head[self.cid], self.lens[self.cid]
        s = self.s
        drawn = sstep(P + 0.006, P - 0.006, s)
        hd = np.exp(-((s - P) * L / 46) ** 2) * Hd * (s <= P + 0.02)
        lit = drawn * Fd * (0.72 + 0.35 * e)
        val = np.zeros(H * W, f32)
        val[self.keep] = self.cov * (self.GHOST + lit)
        hv = np.zeros(H * W, f32)
        hv[self.keep] = self.cov * hd
        val, hv = val.reshape(H, W), hv.reshape(H, W)
        small = cv2.resize(val + 1.5 * hv, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        halo = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3.0), (W, H), interpolation=cv2.INTER_LINEAR)
        img = self.bg.copy()
        img += halo[..., None] * 0.55 * self.HALO
        img += val[..., None] * self.LINE + (hv * self.HEADK)[..., None] * self.HEAD
        return bloom(img, 0.7, 0.4, 16)


class UdiMorning:
    """Praise 4: the Udi hills of Enugu at sunrise: ranges of green hills fading into the gold, mist lying in the
    valleys, a few oil palms on the near ridge; the sun's rays pulse on the beat and gold motes rise in the light."""
    title = "Igbo Praise 4 - Udi hills, morning gold"
    frames = 480
    SUN = (W * 0.74, 392.0)
    # seed, base, amplitudes, colour (far to near)
    LAYERS = ((1501, 400, 30, 9, 1.6, (0.66, 0.40, 0.34)), (1511, 452, 38, 13, 2.2, (0.42, 0.25, 0.24)),
              (1521, 520, 46, 15, 2.6, (0.22, 0.15, 0.13)), (1531, 600, 50, 16, 3.0, (0.08, 0.075, 0.055)),
              (1541, 690, 40, 14, 3.4, (0.022, 0.030, 0.020)))

    def setup(self):
        X, Y = grid()
        rng = np.random.default_rng(1550)
        sky = gradient([(0.0, (0.07, 0.07, 0.20)), (0.22, (0.22, 0.15, 0.30)), (0.40, (0.62, 0.36, 0.34)),
                        (0.56, (1.0, 0.64, 0.32))], Y / H)
        sx, sy = self.SUN
        ds = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2)
        sky += (np.exp(-(ds / 45) ** 4) * 1.6 + np.exp(-(ds / 160) ** 2) * 0.45 + np.exp(-(ds / 700) ** 2) * 0.22)[..., None] * C(1.0, 0.78, 0.45)
        self.ds, self.ang = ds.astype(f32), np.arctan2(Y - sy, X - sx).astype(f32)
        self.sky = sky.astype(f32)
        self.tops, self.covs, self.cols = [], [], []
        for k, (seed, base, a1, a2, a3, col) in enumerate(self.LAYERS):
            top = hill(seed, base, a1, a2, a3)
            cv = cover(top)
            depth = np.clip((Y - top[None, :]) / 160, 0, 1)
            near = np.exp(-np.abs(X - sx) / 900) * (1 - k / len(self.LAYERS))
            c = lerp(C(*col) * 1.25, C(*col) * 0.7, depth[..., None]) + (np.exp(-np.maximum(Y - top[None, :], 0) / 3) * near * 0.35)[..., None] * C(1.0, 0.70, 0.40)
            if k == len(self.LAYERS) - 1:                               # a few oil palms on the near ridge
                ink = Ink()
                for x in (180, 330, 2050, 2290, 2440):
                    xi = int(x)
                    palm(ink, x, float(top[xi]) + 4, rng.uniform(55, 85), 1.5, rng, fronds=9, wd=2.2)
                cv = np.maximum(cv, ink.get())
            self.tops.append(top)
            self.covs.append(cv[..., None].astype(f32))
            self.cols.append(c.astype(f32))
        self.mist = (0.6 * pnoise(H, W, 18, 1560, sx=6, sy=1) + 0.5 * pnoise(H, W, 46, 1561, sx=4, sy=1)).astype(f32)
        self.mb = []
        for k in range(1, 4):
            nxt = self.tops[k + 1] if k + 1 < len(self.tops) else self.tops[k] + 60
            self.mb.append((np.exp(-((Y - (nxt[None, :] - 12)) / 26) ** 2)).astype(f32))
        self.motes = [(rng.normal(sx, 520), rng.uniform(0, H), rng.random(), int(rng.integers(1, 3)), rng.uniform(0.3, 1.0))
                      for _ in range(90)]

    def frame(self, t):
        e = env(t)
        img = self.sky.copy()
        rays = (0.5 + 0.5 * np.cos(15 * self.ang + f32(0.6 * math.sin(TAU * t)))) ** 6 * np.exp(-self.ds / 760)
        img += (rays * (0.07 + 0.12 * e))[..., None] * C(1.0, 0.72, 0.42)
        img += (np.exp(-(self.ds / 230) ** 2) * 0.10 * e)[..., None] * C(1.0, 0.70, 0.40)
        for k, (cv, col) in enumerate(zip(self.covs, self.cols)):
            img = img * (1 - cv) + col * cv
            if 1 <= k <= 3:
                m = np.clip(self.mb[k - 1] * (0.45 + 0.40 * drift(self.mist, t, 220 + 60 * k)), 0, 1) * (0.30 - 0.05 * k)
                img += (C(1.0, 0.80, 0.62) - img) * m[..., None]
        for (x0, y0, ph, c, a) in self.motes:
            f = (c * t + ph) % 1.0
            x = x0 + 20 * math.sin(TAU * (t + ph))
            y = (y0 - H * c * t) % H
            b = a * (0.3 + 0.7 * e) * math.sin(math.pi * f) * 0.35
            if b > 0.01:
                glow_dot(img, x, y, b, b * 0.15, C(1.0, 0.80, 0.50), 6)
        return bloom(img, 0.75, 0.45, 22)


class Carved:
    """Praise 5: carved wood in the manner of the Igbo carved doors of Awka: panels of chip-carved triangles, ringed
    rosettes, herringbone grooves and zigzag ridges in warm polished wood; a low light swings across, a gold gleam runs
    over the carving every two beats and the light lifts on the beat."""
    title = "Igbo Praise 5 - Carved wood, Awka panels"
    frames = 480
    PANEL, RAIL, BAND = 512, 34, 96

    def setup(self):
        X, Y = grid()
        Xi, Yi = X.astype(np.int32), Y.astype(np.int32)
        pan = Xi // self.PANEL
        u = (Xi % self.PANEL).astype(f32)
        b = Yi // self.BAND
        v = (Yi % self.BAND).astype(f32)
        hgt = np.zeros((H, W), f32)
        r2 = self.RAIL / 2
        rail = (u < r2) | (u > self.PANEL - r2)
        du = np.minimum(u, self.PANEL - u)
        hgt += np.where(rail, 6.0 * np.sqrt(np.clip(1 - (np.maximum(du - 4, 0) / (r2 - 4)) ** 2, 0, 1)), 0)
        bead = (~rail) & (v < 8)
        hgt += np.where(bead, 3.5 * np.sqrt(np.clip(1 - ((v - 4) / 4) ** 2, 0, 1)), 0)
        up = u - r2                       # inside the panel
        vp = v - 8                         # inside the band, 0..88
        kind = (b + pan) % 4
        field = (~rail) & (~bead)
        hgt += np.where(field, -1.2, 0)
        # 0: chip-carved triangles, up and down in turn
        tw = 44.0
        j = np.floor(up / tw)
        uu = up - (j + 0.5) * tw
        vv = (vp - 44) * np.where(j % 2 == 0, 1, -1)
        e1 = 36 - vv                                                   # the base
        e2 = ((vv + 36) * 18 - np.abs(uu) * 72) / math.hypot(18, 72)    # the two sides (apex 36 up, base 18 wide)
        d = np.minimum(e1, e2)
        tri = -0.55 * np.clip(d, 0, None)
        # 1: rosettes: ring grooves, petals cut between the inner rings, a boss in the middle
        rj = np.floor(up / 96)
        ru, rv = up - (rj + 0.5) * 96, vp - 44
        rr = np.sqrt(ru * ru + rv * rv)
        ra = np.arctan2(rv, ru)
        ros = (-3.5 * np.exp(-((rr - 15) / 1.8) ** 2) - 3.5 * np.exp(-((rr - 27) / 1.8) ** 2) - 3.8 * np.exp(-((rr - 38) / 2.0) ** 2)
               + 5 * np.sqrt(np.clip(1 - (rr / 8) ** 2, 0, 1)))
        pet = np.abs(((ra / TAU * 12) % 1.0) - 0.5) * TAU / 12 * rr
        ros += np.where((rr > 16) & (rr < 26), -3.0 * np.clip(1 - pet / 2.2, 0, 1), 0)
        ros = np.where(rr < 44, ros, 0)
        # 2: herringbone grooves, turning every 44 px
        hj = np.floor(up / 44)
        q = np.where(hj % 2 == 0, up + vp, up - vp)
        hd = np.abs((q % 12) - 6)
        her = -3.4 * np.clip(1 - hd / 2.4, 0, 1)
        # 3: zigzag ridges
        tri_w = 2 * np.abs((up / 64) % 1.0 - 0.5) * 2 - 1
        yc = 44 + 14 * tri_w
        zz = np.zeros_like(up)
        for o in (-15, 15):
            zz = np.maximum(zz, 3.8 * np.clip(1 - np.abs(vp - yc - o) / 4.2, 0, 1))
        zz = np.where((vp > 3) & (vp < 85), zz, 0)
        pat = np.select([kind == 0, kind == 1, kind == 2, kind == 3], [tri, ros, her, zz], 0)
        hgt += np.where(field & (up > 2) & (up < self.PANEL - self.RAIL - 2), pat, 0)
        grain_n = pnoise(H, W, 2.2, 1601, sx=1, sy=10)
        hgt += 0.25 * grain_n
        hgt = cv2.GaussianBlur(hgt.astype(f32), (0, 0), 0.8)
        gy, gx = np.gradient(hgt)
        self.n = normal(gx, gy, 0.9)
        self.ao = np.clip(1 + hgt * 0.07, 0.55, 1.12).astype(f32)
        g = 0.5 + 0.5 * np.tanh(0.8 * pnoise(H, W, 3.0, 1602, sx=1, sy=14) + 0.6 * pnoise(H, W, 30, 1603, sx=1, sy=4))
        self.wood = lerp(C(0.19, 0.095, 0.040), C(0.46, 0.25, 0.11), g[..., None]).astype(f32)
        self.vig = (1 - 0.40 * sstep(0.2, 1.2, ((X - W / 2) / (W * 0.6)) ** 2 + ((Y - H / 2) / H) ** 2)).astype(f32)

    def frame(self, t):
        X, _ = grid()
        e = env(t)
        az = math.radians(-140 + 28 * math.sin(TAU * t))
        el = math.radians(32)
        L = (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))
        nx, ny, nz = self.n
        dif, sp = light(nx, ny, nz, L, 26)
        img = self.wood * (0.08 + 1.05 * dif * self.ao * (0.90 + 0.18 * e))[..., None]
        img += (sp * 0.20 * self.ao)[..., None] * C(1.0, 0.86, 0.62)
        ph = (t * 8) % 1.0
        c0 = -400 + (W + 800) * ph
        sweep = np.exp(-((X - c0) / 230) ** 2) * math.exp(-1.0 * ph)
        _, sp2 = light(nx, ny, nz, (L[0] * 0.6, L[1] * 0.6, 0.8), 40)
        img += (sp2 * sweep * 1.4)[..., None] * C(1.0, 0.76, 0.34)
        img *= self.vig[..., None]
        return bloom(img, 0.8, 0.35, 16)


# =========================================================================================================== WORSHIP
class UdiNight:
    """Worship 1: the Udi hills at night under the stars: range behind range in deep blue, silver mist moving slowly in
    the valleys, a few village lights glowing warm far off. Dark and still."""
    title = "Igbo Worship 1 - Udi hills, starlit mist"
    frames = 960
    LAYERS = ((1701, 372, 26, 8, 1.4, (0.075, 0.090, 0.150)), (1711, 430, 34, 12, 2.0, (0.050, 0.062, 0.110)),
              (1721, 500, 44, 14, 2.4, (0.030, 0.038, 0.072)), (1731, 585, 50, 16, 2.8, (0.016, 0.020, 0.040)),
              (1741, 690, 42, 14, 3.2, (0.006, 0.008, 0.016)))

    def setup(self):
        X, Y = grid()
        rng = np.random.default_rng(1750)
        sky = gradient([(0.0, (0.004, 0.008, 0.026)), (0.30, (0.020, 0.030, 0.075)), (0.50, (0.060, 0.075, 0.140))], Y / H)
        band = np.exp(-(((Y - 0.30 * X + 280) / 120) ** 2)) * (0.6 + 0.4 * pnoise(H, W, 20, 1751)) * 0.05
        sky += band[..., None] * C(0.55, 0.60, 0.85)
        self.sky = sky.astype(f32)
        self.st = stars(rng, 300, 380)
        self.covs, self.cols, self.tops = [], [], []
        for k, (seed, base, a1, a2, a3, col) in enumerate(self.LAYERS):
            top = hill(seed, base, a1, a2, a3)
            depth = np.clip((Y - top[None, :]) / 200, 0, 1)
            self.tops.append(top)
            self.covs.append(cover(top)[..., None])
            self.cols.append(lerp(C(*col) * 1.15, C(*col) * 0.65, depth[..., None]).astype(f32))
        self.mist = (0.6 * pnoise(H, W, 20, 1760, sx=6, sy=1) + 0.5 * pnoise(H, W, 52, 1761, sx=4, sy=1)).astype(f32)
        self.mb = []
        for k in range(len(self.LAYERS) - 1):
            nxt = self.tops[k + 1]
            self.mb.append(np.exp(-((Y - (nxt[None, :] - 10)) / 24) ** 2).astype(f32))
        self.lights = []
        for k in (1, 2, 3):
            for _ in range(5):
                x = rng.uniform(150, W - 150)
                y = float(self.tops[k][int(x)]) + rng.uniform(10, 40)
                self.lights.append((x, y, rng.random(), rng.uniform(0.35, 0.8) * (0.6 + 0.2 * k)))

    def frame(self, t):
        img = self.sky.copy()
        draw_stars(img, self.st, t)
        for k, (cv, col) in enumerate(zip(self.covs, self.cols)):
            img = img * (1 - cv) + col * cv
            for (x, y, ph, a) in self.lights:
                if self.tops[k][int(x)] < y and (k == len(self.covs) - 1 or self.tops[k + 1][int(x)] > y):
                    f = a * (0.85 + 0.15 * math.sin(TAU * (3 * t + ph)))
                    glow_dot(img, x, y, f * 1.1, f * 0.16, C(1.0, 0.66, 0.32), 16)
            if k < len(self.mb):
                m = np.clip(self.mb[k] * (0.40 + 0.40 * drift(self.mist, t, 160 + 50 * k)), 0, 1) * 0.40
                img += (C(0.32, 0.38, 0.55) - img) * m[..., None]
        return bloom(img, 0.6, 0.45, 18)


class HarmattanMoon:
    """Worship 2: a harmattan night (the dry-season haze of December): a great soft amber moon low in the dusty air,
    the haze drifting slowly across it, oil palms and trees black on the horizon, dust glinting in the moonlight."""
    title = "Igbo Worship 2 - Harmattan moon, amber haze"
    frames = 960
    MOON = (W * 0.30, 262.0, 64.0)
    YH = 590

    def setup(self):
        X, Y = grid()
        rng = np.random.default_rng(1801)
        sky = gradient([(0.0, (0.012, 0.008, 0.012)), (0.45, (0.070, 0.040, 0.030)), (self.YH / H, (0.200, 0.110, 0.055))], Y / H)
        mx_, my_, mr = self.MOON
        dm = np.sqrt((X - mx_) ** 2 + (Y - my_) ** 2)
        self.halo = (np.exp(-(dm / 170) ** 2) * 0.26 + np.exp(-(dm / 620) ** 2) * 0.10).astype(f32)
        disc = np.clip((mr - dm) / 3.0 + 0.5, 0, 1)
        mott = 0.95 - 0.06 * np.clip(pnoise(H, W, 18, 1802), 0, None)
        self.disc = (disc * mott).astype(f32)
        self.sky = sky.astype(f32)
        far = Ink()
        treeline(far, self.YH - 8, rmin=4, rmax=9, step=8, seed=1806, palms=6, ph=(18, 30), ps=0.75)
        self.far = far.get()[..., None]
        land = Ink()
        treeline(land, self.YH, rmin=3, rmax=8, step=7, seed=1803, palms=8, ph=(36, 66), ps=1.0)
        land.poly([(-10, self.YH), (W + 10, self.YH), (W + 10, H + 5), (-10, H + 5)])
        self.land = land.get()[..., None]
        self.ground = gradient([(self.YH / H, (0.040, 0.020, 0.012)), (1.0, (0.008, 0.005, 0.004))], Y / H).astype(f32)
        self.haze = (0.6 * pnoise(H, W, 30, 1804, sx=5, sy=1) + 0.5 * pnoise(H, W, 80, 1805, sx=3, sy=1)).astype(f32)
        self.hb = (0.35 + 0.65 * np.exp(-((Y - self.YH + 40) / 200) ** 2)).astype(f32)
        self.dust = [(rng.uniform(0, W), rng.uniform(60, self.YH), rng.random(), rng.uniform(0.2, 0.8)) for _ in range(70)]

    def frame(self, t):
        hz = drift(self.haze, t, 420)
        thick = np.clip(0.5 + 0.35 * hz, 0, 1)
        img = self.sky + (self.halo * (0.85 + 0.25 * thick))[..., None] * C(1.0, 0.62, 0.32)
        mx_, my_, mr = self.MOON
        img += (self.disc * (1.0 - 0.38 * thick))[..., None] * C(1.0, 0.66, 0.36)       # the haze drifts across it
        img += ((thick * self.hb) * 0.10)[..., None] * C(0.85, 0.50, 0.26)
        img = img * (1 - self.far) + C(0.085, 0.045, 0.026) * self.far
        img = img * (1 - self.land) + self.ground * self.land
        for (x0, y0, ph, a) in self.dust:
            f = (t + ph) % 1.0                                    # each mote drifts 160 px and fades out, then again
            x = (x0 + 160 * f) % W
            y = y0 + 12 * math.sin(TAU * (t + ph))
            near = math.exp(-(((x - mx_) / 700) ** 2 + ((y - my_) / 400) ** 2))
            b = a * math.sin(math.pi * f) * (0.15 + 0.85 * near) * 0.35
            if b > 0.01 and self.land[int(min(y, H - 1)), int(x) % W, 0] < 0.5:
                glow_dot(img, x, y, b, b * 0.1, C(1.0, 0.75, 0.45), 5)
        return bloom(img, 0.7, 0.40, 26)


class NigerNight:
    """Worship 3: the River Niger at Onitsha by night: the long bridge low across the water with its lamps, a car's
    lights crossing now and then, the city's lights along the far bank, all of it lying long and trembling on the wide
    dark river."""
    title = "Igbo Worship 3 - River Niger, Onitsha lights"
    frames = 960
    YH = 402
    BR = (110, 1540)             # the bridge, left to right
    LAMP, COOL = C(1.0, 0.68, 0.32), C(0.80, 0.88, 1.0)

    def setup(self):
        X, Y = grid()
        rng = np.random.default_rng(1901)
        blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
        sky = gradient([(0.0, (0.006, 0.010, 0.040)), (0.32, (0.030, 0.040, 0.100)), (self.YH / H, (0.120, 0.090, 0.130))], Y / H)
        sky += (np.exp(-(((X - 2100) / 700) ** 2 + ((Y - self.YH) / 150) ** 2)) * 0.10)[..., None] * C(1.0, 0.60, 0.32)
        self.st = stars(rng, 110, 230, (0.2, 0.6))
        ink = Ink()
        # the far bank: low trees to the left, the city's blocks (flat roofs only) to the right
        treeline(ink, self.YH, x0=-40, x1=W + 40, rmin=3, rmax=9, step=9, seed=1902, palms=0)
        x = 1460.0
        blocks = []
        while x < W + 30:
            bw, bh = rng.uniform(22, 70), rng.uniform(8, 46) * (1.25 if x > 1900 else 0.8)
            ink.poly([(x, self.YH + 1), (x, self.YH - bh), (x + bw, self.YH - bh), (x + bw, self.YH + 1)])
            blocks.append((x, bw, bh))
            x += bw + rng.uniform(-6, 10)
        # the bridge: deck, piers, and a steel truss over each span
        x0, x1 = self.BR
        dy = self.YH - 13
        ink.line((x0, dy), (x1, dy), 4.0)
        spans = 10
        sw = (x1 - x0) / spans
        for k in range(spans + 1):
            px = x0 + k * sw
            ink.line((px, dy), (px, self.YH + 1), 5.0)
        for k in range(spans):
            a = x0 + k * sw
            ink.line((a + 6, dy - 24), (a + sw - 6, dy - 24), 1.8)
            for m in range(4):
                p0 = a + 6 + m * (sw - 12) / 4
                p1 = p0 + (sw - 12) / 8
                p2 = p0 + (sw - 12) / 4
                ink.line((p0, dy), (p1, dy - 24), 1.3)
                ink.line((p1, dy - 24), (p2, dy), 1.3)
        sil = ink.get()[..., None]
        scene = sky * (1 - sil) + C(0.010, 0.012, 0.025) * sil
        lights = np.zeros((H, W, 3), f32)
        prof = np.zeros((1, W, 3), f32)
        for k in range(int((x1 - x0) / 38) + 1):                     # the bridge lamps
            lx = x0 + 8 + k * 38
            c = self.LAMP * rng.uniform(0.6, 1.0)
            lights[int(dy - 4), int(lx)] += c
            prof[0, int(lx)] += c * 0.9
        for (bx, bw, bh) in blocks:                                    # windows and street lights in the city
            for _ in range(int(bw * bh / 260) + 1):
                wx, wy = min(rng.uniform(bx + 2, bx + bw - 2), W - 1), self.YH - rng.uniform(2, bh - 2)
                c = (self.LAMP if rng.random() < 0.7 else self.COOL) * rng.uniform(0.25, 0.8)
                lights[int(wy), int(wx)] += c
                prof[0, int(wx)] += c * 0.5
        for _ in range(22):                                            # a few along the rest of the shore
            lx = rng.uniform(0, 1450)
            c = self.LAMP * rng.uniform(0.2, 0.6)
            lights[int(self.YH - rng.uniform(2, 6)), int(lx)] += c
            prof[0, int(lx)] += c * 0.6
        scene += blur(lights, 0.7) * 5 + blur(lights, 5) * 9
        self.scene = scene.astype(f32)
        yi = np.clip(2 * self.YH - Y.astype(np.int32), 0, H - 1)
        self.mirror = (scene[yi, X.astype(np.int32)] * C(0.45, 0.48, 0.60)).astype(f32)
        self.prof = blur(prof, 1.1)
        below = Y > self.YH
        self.below = below[..., None]
        self.fall = (np.exp(-np.maximum(Y - self.YH, 0) / 170) * below).astype(f32)[..., None]
        self.wob = ((0.6 + 0.014 * np.maximum(Y - self.YH, 0)) * below).astype(f32)
        self.wph = (2.0 * pnoise(H, W, 30, 1903)).astype(f32)
        self.rip = pnoise(H, W, 1.4, 1904, sx=12, sy=1)
        self.zero = np.zeros((H, W), f32)
        self.cars = [(rng.random(), int(rng.choice([-1, 1])), int(rng.integers(1, 3))) for _ in range(5)]
        self.sheen = (np.exp(-((X - 1250) / 900) ** 2) * np.clip((Y - self.YH) / 50, 0, 1) * below).astype(f32)[..., None]

    def frame(self, t):
        X, Y = grid()
        img = self.scene.copy()
        draw_stars(img, self.st, t, speed=1)
        x0, x1 = self.BR
        dy = self.YH - 13
        prof = self.prof.copy()
        for (ph, d, n) in self.cars:                                   # cars crossing the bridge
            f = (n * t + ph) % 1.0
            x = x0 + (x1 - x0) * (f if d > 0 else 1 - f)
            col = C(1.0, 0.95, 0.85) if d > 0 else C(1.0, 0.25, 0.15)
            a = math.sin(math.pi * f) ** 0.3
            glow_dot(img, x, dy - 3, 0.9 * a, 0.05 * a, col, 8)
            prof[0, int(x) % W] += col * 0.6 * a
        prof = cv2.GaussianBlur(prof, (0, 0), 1.1)
        mx = (X + self.wob * (0.65 * np.sin(0.19 * Y + self.wph - TAU * t) + 0.35 * np.sin(0.43 * Y + 1.7 * self.wph + TAU * 2 * t))).astype(f32)
        water = cv2.remap(self.mirror, mx, Y, cv2.INTER_LINEAR)
        dash = np.clip(0.40 + 0.70 * drift(self.rip, t, 120, axis=0), 0, 1.5)[..., None]
        water += cv2.remap(prof, mx, self.zero, cv2.INTER_LINEAR) * self.fall * 1.5 * dash
        water += self.sheen * dash * 0.05 * C(0.40, 0.50, 0.80)
        img = np.where(self.below, water, img)
        return bloom(img, 0.7, 0.45, 20)


class Udu:
    """Worship 4: the udu, the Igbo clay pot drum with its deep round voice: the pot sits low in the middle, terracotta
    with a ring of raised dots and its side hole, lit by a dim lamp; every four seconds its deep note rises from the
    mouth as a slow soft ring of rose and amber light spreading through the dark violet haze."""
    title = "Igbo Worship 4 - Udu pot, deep slow rings"
    frames = 960
    POT = (W * 0.5, H + 46.0, 215.0)
    LIP = 552.0
    RINGS = 4

    def setup(self):
        X, Y = grid()
        rng = np.random.default_rng(2001)
        bg = gradient([(0.0, (0.006, 0.004, 0.014)), (0.6, (0.030, 0.014, 0.045)), (1.0, (0.070, 0.028, 0.070))], Y / H)
        self.bg = bg.astype(f32)
        self.haze = (0.6 * pnoise(H, W, 40, 2002, sx=3, sy=1) + 0.5 * pnoise(H, W, 110, 2003)).astype(f32)
        Xh, Yh = grid(W // 2, H // 2)
        cx, cy, R = self.POT
        self.d = (np.sqrt((Xh * 2 - cx) ** 2 + ((Yh * 2 - self.LIP) * 1.15) ** 2) / 2).astype(f32)
        self.motes = [(rng.uniform(0, W), rng.uniform(0, 520), rng.random(), rng.uniform(0.2, 0.8)) for _ in range(70)]
        # the pot
        ry = 0.92 * R
        dxp, dyp = (X - cx) / R, (Y - cy) / ry
        rr = np.sqrt(dxp * dxp + dyp * dyp)
        body = np.clip((1 - rr) * R + 0.5, 0, 1)
        nz = np.sqrt(np.clip(1 - rr * rr, 0, 1))
        nx, ny = dxp, dyp
        ytop = cy - ry
        tq = np.clip((Y - self.LIP) / (ytop + 14 - self.LIP), 0, 1)
        hw = 44 + 20 * tq ** 2
        neck = np.clip(hw - np.abs(X - cx) + 0.5, 0, 1) * np.clip(Y - self.LIP + 0.5, 0, 1) * (Y < ytop + 30)
        sN = np.clip((X - cx) / hw, -0.99, 0.99)
        on_neck = neck > body * 0.999
        nx = np.where(on_neck, sN, nx)
        ny = np.where(on_neck, -0.15, ny)
        nz = np.where(on_neck, np.sqrt(1 - sN * sN), nz)
        lipd = ((X - cx) / 54) ** 2 + ((Y - self.LIP) / 13) ** 2
        lip = np.clip((1 - np.sqrt(lipd)) * 10 + 0.5, 0, 1)
        hole = ((X - cx) / 40) ** 2 + ((Y - self.LIP - 1) / 8.5) ** 2
        opening = np.clip((1 - np.sqrt(hole)) * 8 + 0.5, 0, 1)
        cov = np.maximum(np.maximum(body, neck), lip)
        dif, sp = light(nx, ny, nz, (-0.55, -0.55, 0.63), 14)
        clay = C(0.42, 0.17, 0.08) * (0.95 + 0.05 * pnoise(H, W, 10, 2004))[..., None]
        col = clay * (0.05 + 0.60 * dif)[..., None] + (sp * 0.07)[..., None] * C(1.0, 0.80, 0.60)
        col += ((1 - nz) ** 2.2 * 0.30)[..., None] * C(0.55, 0.28, 0.65)                 # violet light from behind
        on_lip = (lip > 0) & (lipd < 1)
        col = np.where(on_lip[..., None], clay * (0.20 + 0.45 * np.clip(1 - lipd, 0, 1))[..., None], col)
        col = col * (1 - opening[..., None]) + C(0.012, 0.006, 0.006) * opening[..., None]
        # the side hole on the shoulder, and a ring of raised dots and two grooves round it
        ink, sh, gr = Ink(), Ink(), Ink()
        lam = math.radians(50)
        for ph in np.linspace(-1.35, 1.35, 31):
            x = cx + R * math.sin(lam) * math.sin(ph)
            y = cy - ry * math.cos(lam) + ry * math.sin(lam) * 0.22 * math.cos(ph)
            rad = 5.5 * math.cos(ph) ** 0.5
            ink.disc((x, y), rad)
            sh.disc((x + 1.8, y + 2.2), rad)
        for lam2 in (math.radians(34), math.radians(64)):
            pts = [(cx + R * math.sin(lam2) * math.sin(p), cy - ry * math.cos(lam2) + ry * math.sin(lam2) * 0.22 * math.cos(p))
                   for p in np.linspace(-1.5, 1.5, 120)]
            gr.path(pts, 2.0)
        hx, hy = cx + R * 0.66, cy - ry * 0.66
        phi = math.degrees(math.atan2(hy - cy, hx - cx)) + 90
        hm = Ink()
        hm.oval((hx, hy), 30, 15, phi)
        hr = Ink()
        hr.oval((hx, hy), 35, 19, phi)
        dots, shd, grv, hmk, hrk = ink.get(), sh.get(), gr.get(), hm.get(), hr.get()
        col = col * (1 - 0.55 * shd * (1 - dots))[..., None] * (1 - 0.6 * grv)[..., None]
        col = col * (1 - dots[..., None]) + col * 1.55 * dots[..., None]
        col = col * (1 - 0.35 * (hrk - hmk))[..., None] + (hrk - hmk)[..., None] * clay * 0.10
        col = col * (1 - hmk[..., None]) + C(0.010, 0.005, 0.005) * hmk[..., None]
        box = (slice(int(ytop - 140), H), slice(int(cx - R - 20), int(cx + R + 20)))
        self.box = (slice(max(0, box[0].start), H), box[1])
        self.cov = cov[self.box][..., None].astype(f32)
        self.pot = col[self.box].astype(f32)
        self.open = (opening + 0.6 * hmk)[self.box][..., None].astype(f32)
        self.mglow = np.exp(-(((X - cx) / 70) ** 2 + ((Y - self.LIP + 18) / 30) ** 2))[self.box][..., None].astype(f32)

    def frame(self, t):
        X, Y = grid()
        img = self.bg.copy()
        hz = np.clip(0.5 + 0.35 * drift(self.haze, t, 300), 0, 1)
        img += (hz * 0.05)[..., None] * C(0.55, 0.25, 0.55)
        ring = np.zeros((H // 2, W // 2), f32)
        glow = np.zeros_like(ring)
        voice = 0.0
        for k in range(self.RINGS):
            age = (t * self.RINGS - k) % self.RINGS / 2          # 0..2 (each ring lives 8 s, a new one every 4 s)
            voice += math.exp(-5.0 * age)
            r = (70 + 1450 * (1 - math.exp(-0.9 * age))) / 2
            w = (14 + 40 * age) / 2
            a = math.sin(math.pi * age / 2) ** 1.5
            x = self.d - f32(r)
            ring += f32(a) * np.exp(-(x / f32(w)) ** 2)
            glow += f32(a) * np.exp(-(x / f32(w * 5 + 40)) ** 2)
        up = lambda z: cv2.resize(z, (W, H), interpolation=cv2.INTER_LINEAR)
        ring, glow = up(ring), up(glow)
        warm = np.clip(Y / H, 0, 1)[..., None]
        col = lerp(C(0.70, 0.40, 0.85), C(1.0, 0.55, 0.30), warm)
        img += (ring * 0.30)[..., None] * col + (glow * 0.09)[..., None] * col
        for (x0, y0, ph, a) in self.motes:
            f = (t + ph) % 1.0                                    # rises 90 px and fades out, then again
            x = x0 + 30 * math.sin(TAU * (t + ph))
            y = (y0 - 90 * f) % H
            b = a * math.sin(math.pi * f) * 0.25
            if b > 0.01:
                glow_dot(img, x, y, b, b * 0.12, C(1.0, 0.72, 0.55), 5)
        reg = img[self.box]
        pot = self.pot + self.open * (0.05 + 0.10 * voice) * C(1.0, 0.55, 0.30)
        reg = reg * (1 - self.cov) + pot * self.cov
        reg += self.mglow * (0.04 + 0.08 * voice) * C(1.0, 0.55, 0.35) * (1 - self.cov * 0.5)
        img[self.box] = reg
        return bloom(img, 0.6, 0.40, 24)


class IgboUkwu:
    """Worship 1: bronze in the manner of the Igbo-Ukwu bronzes (cast in Igboland over a thousand years ago, famous for
    their fine work): fields of tiny granules, twisted-rope bands, domed bosses ringed with threads and granules,
    raised spirals; green patina in the hollows. A single lamp moves slowly across it in the dark and the granules
    glint. Pattern only: none of the figures or creatures of those bronzes."""
    title = "Igbo Worship 1 - Igbo-Ukwu bronze, soft lamp"
    frames = 960
    ROPES = (85, 265, 503, 685)
    BOSSES = ((175, 100), (595, 200))           # row y, first x (every 200 px)

    def setup(self):
        X, Y = grid()
        def gran(x, y, pitch=9.0, r=3.4, hgt=2.6):
            sy = pitch * math.sqrt(3)
            best = None
            for ox, oy in ((0, 0), (pitch / 2, sy / 2)):
                fx, fy = (x - ox) / pitch, (y - oy) / sy
                dd = np.hypot((fx - np.round(fx)) * pitch, (fy - np.round(fy)) * sy)
                best = dd if best is None else np.minimum(best, dd)
            return hgt * np.sqrt(np.clip(1 - (best / r) ** 2, 0, 1))
        h = gran(X, Y) * 0.85
        for yc in self.ROPES:                                     # twisted rope bands
            m = np.abs(Y - yc) < 16
            rope = 6.0 * np.sqrt(np.clip(1 - ((Y - yc) / 15.5) ** 2, 0, 1)) * (0.55 + 0.45 * np.cos(TAU * (X + 1.3 * (Y - yc)) / 17))
            h = np.where(m, rope, h)
            h = np.where(np.abs(Y - yc) - 16 < 3.5, np.where(m, h, h * 0.2), h)
        for (yc, x0) in self.BOSSES:
            for k, bx in enumerate(np.arange(x0, W + 100, 200)):
                sl, u, v, dx, dy = local(float(bx), float(yc), 1.0, 0.0, 80)
                if u.size == 0:
                    continue
                r = np.hypot(dx, dy)
                th = np.arctan2(dy, dx)
                hb_ = np.zeros_like(r)
                if k % 2 == 0:                                     # a smooth dome
                    hb_ += 15 * np.sqrt(np.clip(1 - (r / 44) ** 2, 0, 1))
                else:                                              # a raised spiral thread round a small dome
                    q = (r / 9.0 - th / TAU) % 1.0
                    hb_ += np.where(r < 44, 4.2 * np.clip(1 - np.abs(q - 0.5) * 9.0 / 2.3, 0, 1), 0)
                    hb_ += 9 * np.sqrt(np.clip(1 - (r / 10) ** 2, 0, 1))
                for rt in (52, 60):
                    hb_ += 2.6 * np.clip(1 - np.abs(r - rt) / 2.2, 0, 1)
                n = int(round(TAU * 70 / 8.5))
                ta = np.round(th / (TAU / n)) * (TAU / n)
                gd = np.hypot(dx - 70 * np.cos(ta), dy - 70 * np.sin(ta))
                hb_ += 3.0 * np.sqrt(np.clip(1 - (gd / 3.3) ** 2, 0, 1))
                inside = r < 76
                h[sl] = np.where(inside, hb_, h[sl])
        h = cv2.GaussianBlur(h.astype(f32), (0, 0), 0.7)
        gy, gx = np.gradient(h)
        self.n = normal(gx, gy, 0.9)
        cav = np.clip((cv2.GaussianBlur(h, (0, 0), 5) - h) / 2.0, 0, 1)
        patch = np.clip(0.5 + 0.6 * pnoise(H, W, 50, 2201), 0, 1)
        self.pat = np.clip(0.65 * cav + 0.30 * patch * (0.4 + 0.6 * cav), 0, 1).astype(f32)
        bronze = C(0.62, 0.40, 0.18) * (0.88 + 0.12 * pnoise(H, W, 8, 2202))[..., None]
        self.alb = lerp(bronze, C(0.10, 0.27, 0.21), self.pat[..., None]).astype(f32)
        self.X, self.Y = X, Y

    def frame(self, t):
        X, Y = self.X, self.Y
        # 10 Dec: the lamp used to sweep the whole wall every 16 s and the granules sparkled as it passed ("a little
        # distracting"): now it sways a little, slowly, higher up and further off, and the sheen is broad and soft
        lx = W / 2 + 0.06 * W * math.sin(TAU * t)
        ly = 330 + 35 * math.sin(TAU * t + 1.0)
        fl = 1.0
        Lx, Ly, Lz = (lx - X), (ly - Y), f32(460.0)
        dist2 = Lx * Lx + Ly * Ly
        inv = 1 / np.sqrt(dist2 + Lz * Lz)
        Lx, Ly, Lzn = Lx * inv, Ly * inv, Lz * inv
        nx, ny, nz = self.n
        dif = np.clip(nx * Lx + ny * Ly + nz * Lzn, 0, 1)
        hx, hy, hz = Lx, Ly, Lzn + 1
        hn = 1 / np.sqrt(hx * hx + hy * hy + hz * hz)
        sp = np.clip((nx * hx + ny * hy + nz * hz) * hn, 0, 1) ** 16
        att = fl / (1 + dist2 / (1000.0 ** 2))
        img = self.alb * (0.03 + 0.80 * dif * att)[..., None]
        img += (sp * att * 0.30 * (1 - self.pat))[..., None] * C(1.0, 0.82, 0.55)
        return bloom(img, 0.6, 0.40, 18)


class Akwete:
    """Worship 2: akwete, the cloth woven only by the women of Akwete in Igboland: deep indigo with gold and ivory
    stripes, a row of big woven lozenges and a zigzag band; it hangs in slow folds while a warm lamp passes slowly
    over it in the dark. Geometric motifs only (no tortoise or other figures)."""
    title = "Igbo Worship 2 - Akwete weave, indigo night"
    frames = 960
    IND, GOLD, IV, RED = (0.035, 0.050, 0.180), (0.92, 0.66, 0.20), (0.88, 0.84, 0.72), (0.62, 0.08, 0.07)
    WARP = ((6, GOLD), (4, IND), (3, IV), (4, IND), (6, GOLD), (180, IND), (4, RED), (3, IND), (4, RED), (206, IND))   # 420
    PH = 384
    ANG = math.radians(4)

    def setup(self):
        warp = np.array(sum(([c] * w for w, c in self.WARP), []), f32)
        Pw, Ph = len(warp), self.PH
        weft = np.array([self.IND] * Ph, f32)
        for y0, hh, c in ((40, 6, self.IV), (52, 4, self.GOLD), (186, 5, self.RED), (300, 6, self.GOLD), (312, 4, self.IV)):
            weft[y0:y0 + hh] = c
        I, J = np.meshgrid(np.arange(Pw), np.arange(Ph))
        twill = (((I // 2) + (J // 2)) % 3) == 0
        tex = np.where(twill[..., None], warp[I], weft[J])
        thr = np.where(twill, 0.84 + 0.16 * np.cos(TAU * I / 3) ** 2, 0.84 + 0.16 * np.cos(TAU * J / 3) ** 2)
        # big lozenges (gold edge, ivory, red heart), weft floats: little streaks across
        dx = ((I % 105) - 52.5).astype(f32)
        dy = (J - 120).astype(f32)
        dd = np.abs(dx) + np.abs(dy) * 1.05
        band = (J > 70) & (J < 172)
        for lim, c in ((46, self.GOLD), (39, self.IND), (33, self.IV), (14, self.RED), (6, self.GOLD)):
            tex = np.where((band & (dd <= lim))[..., None], np.array(c, f32), tex)
        small = band & (np.hypot(((I + 52) % 105) - 52.5, J - 120.0) < 5)
        tex = np.where(small[..., None], np.array(self.GOLD, f32), tex)
        zz = 245 + 22 * (2 * np.abs(((I / 70.0) % 1.0) - 0.5) * 2 - 1)        # the zigzag band
        zm = (np.abs(J - zz) < 4.5) & (J > 210) & (J < 282)
        tex = np.where(zm[..., None], np.array(self.IV, f32), tex)
        zm2 = (np.abs(J - zz - 13) < 2.5) & (J > 210) & (J < 290)
        tex = np.where(zm2[..., None], np.array(self.GOLD, f32), tex)
        fl = band & (dd <= 46) | zm | zm2
        thr = np.where(fl, 0.80 + 0.20 * np.cos(TAU * J / 2) ** 2, thr)
        rng = np.random.default_rng(2301)
        tex = tex * (thr * (0.94 + 0.06 * rng.random((Ph, Pw))))[..., None]
        self.tex = cv2.GaussianBlur(tex.astype(f32), (0, 0), 0.7)
        self.Pw, self.Ph = Pw, Ph
        self.hg = grid(W // 2, H // 2)
        X, Y = grid()
        self.vig = (1 - 0.40 * sstep(0.2, 1.2, ((X - W / 2) / (W * 0.6)) ** 2 + ((Y - H / 2) / H) ** 2)).astype(f32)

    def frame(self, t):
        X, Y = grid()
        Xh, Yh = self.hg
        xf = Xh * 2
        h = np.zeros_like(Xh)
        hx = np.zeros_like(Xh)
        for lam, A, cyc, p0 in ((360, 26, 1, 0.4), (210, 9, -1, 2.0), (760, 20, 1, 4.4)):
            k = TAU / lam
            arg = k * (xf + 0.08 * Yh * 2) + f32(TAU * cyc * t + p0)
            h += A * np.sin(arg)
            hx += A * k * np.cos(arg)
        up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
        h, hx = up(h), up(hx)
        u = X + 0.6 * h
        ca, sa = math.cos(self.ANG), math.sin(self.ANG)
        uu, vv = u * ca - Y * sa, u * sa + Y * ca
        col = cv2.remap(self.tex, np.mod(uu, self.Pw).astype(f32), np.mod(vv + 60, self.Ph).astype(f32),
                        cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        nx, ny, nz = normal(hx, np.zeros_like(hx), 1.0)
        dif, sp = light(nx, ny, nz, (-0.45, -0.40, 0.75), 16)
        ao = 0.75 + 0.25 * np.clip(h / 40 + 0.5, 0, 1)
        lamp = W / 2 + 0.36 * W * math.sin(TAU * t)                  # a warm lamp passing slowly, there and back
        pool = 0.35 + 0.65 * np.exp(-((X - lamp) / 700) ** 2)
        img = col * (0.05 + 0.62 * dif * ao * pool)[..., None] + (sp * 0.10 * pool)[..., None] * C(1.0, 0.85, 0.62)
        img *= self.vig[..., None]
        return bloom(img, 0.8, 0.30, 18)


class Awhum:
    """Worship 4: Awhum falls (Enugu), the waterfall by the monastery that Igbo Christians go to on pilgrimage, by
    moonlight: "deep calls to deep at the roar of your waterfalls". A slow, silver fall drops from a notch in a dark rock
    cliff into a still pool; spray rises softly from its foot, mist drifts along the cliff, slow rings spread on the
    water and the fall is mirrored in it; forest and oil palms on the cliff top under the stars, a few fireflies.
    No people, no buildings, no signs. (10 Dec: replaced the udu pot, which "looked strange".)"""
    title = "Igbo Worship 4 - Awhum falls, moonlight"
    frames = 960
    XC, YB = 1790.0, 606.0                     # the fall's centre (right of the middle, where the words are), the pool
    MOON = (W * 0.15, 96.0, 30.0)
    TEX = 512

    def setup(self):
        X, Y = grid()
        rng = np.random.default_rng(2401)
        XC, YB = self.XC, self.YB
        mx, my, mr = self.MOON
        # sky, moon and stars
        sky = gradient([(0.0, (0.004, 0.007, 0.024)), (0.35, (0.016, 0.026, 0.066)), (0.62, (0.034, 0.048, 0.096))], Y / H)
        dm = np.hypot(X - mx, Y - my)
        sky += (np.exp(-dm / 170) * 0.10 + np.exp(-dm / 600) * 0.05)[..., None] * C(0.45, 0.55, 0.85)
        face_ = (0.90 + 0.04 * pnoise(H, W, 12, 2402)) * (1 - 0.18 * np.clip(dm / mr, 0, 1) ** 2)
        sky += (np.clip(mr - dm + 0.5, 0, 1) * face_)[..., None] * C(0.80, 0.84, 0.92)
        # far hills (seen at the sides), then the cliff and its forested slopes
        far = hill(2403, 330, 40, 14, 2)
        img = sky * (1 - cover(far)[..., None]) + cover(far)[..., None] * C(0.026, 0.036, 0.072)
        xs = np.arange(W, dtype=f32)
        d1 = np.abs(xs - XC)
        ct = 150 + 250 * sstep(470, 1180, d1) + ridge(2404, 40, 10) + ridge(2405, 8, 3) + 12 * np.exp(-(d1 / 80) ** 2)
        self.y0 = float(ct[int(XC)]) + 2
        st = stars(rng, 320, 380)
        self.st = [s for s in st if s[1] < ct[int(s[0])] - 14 and math.hypot(s[0] - mx, s[1] - my) > 80]
        mass = cover(ct)[..., None]
        d = np.abs(X - XC)
        hr = 0.55 * pnoise(H, W, 5, 2406, sx=9, sy=1) + 0.6 * pnoise(H, W, 26, 2407) + 0.20 * pnoise(H, W, 1.6, 2408)
        crack = np.abs(pnoise(H, W, 5, 2409, sx=1, sy=10))
        hr = hr - 0.35 * np.exp(-(crack / 0.08) ** 2)          # a few long cracks
        gy, gx = np.gradient(hr * 6)
        nx, ny, nz = normal(gx, gy, 1.0)
        dif, sp = light(nx, ny, nz, (-0.55, -0.55, 0.63), 18)
        alb = C(0.11, 0.11, 0.12) * (0.8 + 0.2 * pnoise(H, W, 40, 2410))[..., None]
        wet = np.exp(-((X - XC) / 260) ** 2)
        rock = alb * (0.12 + 0.88 * dif * (1 - 0.35 * wet))[..., None] + (sp * (0.05 + 0.12 * wet))[..., None] * C(0.7, 0.8, 1.0)
        hc = 0.7 * pnoise(H, W, 9, 2411) + 0.4 * pnoise(H, W, 3, 2412)
        gy2, gx2 = np.gradient(hc * 10)
        dif2, _ = light(*normal(gx2, gy2, 1.0), (-0.5, -0.6, 0.6), 8)
        forest = C(0.018, 0.036, 0.032) * (0.25 + 0.95 * dif2)[..., None]
        vp = sstep(0.3, 1.0, pnoise(H, W, 22, 2413)) * sstep(150, 300, d)
        rock = lerp(rock, forest * 1.1, (vp * 0.8)[..., None])
        face = lerp(rock, forest, sstep(430, 640, d)[..., None])
        face *= (0.55 + 0.45 * sstep(0, 90, Y - ct[None, :]))[..., None]          # shade under the cliff top
        img = img * (1 - mass) + face * mass
        ink = Ink()                                                                  # trees and palms on the top
        x = -30.0
        while x < W + 30:
            r = rng.uniform(9, 22) * (1 + 0.5 * float(sstep(600, 1200, abs(x - XC))))
            ink.disc((x, float(ct[int(np.clip(x, 0, W - 1))]) - r * 0.5 - (6 if abs(x - XC) < 120 else 0)), r)
            x += rng.uniform(7, 15)
        for px in (380, 700, 1010, 1240, 2330, 2500):
            palm(ink, px, float(ct[int(px)]) - 8, rng.uniform(80, 120), 1.7, rng, 9, 2.0)
        trees = ink.get()[..., None]
        img = img * (1 - trees) + trees * C(0.006, 0.011, 0.018)
        self.static = img.astype(f32)
        # rocks along the foot of the cliff, and dark banks in the near corners (drawn over the water)
        rk = Ink()
        for x in np.arange(-20, W + 20, 26.0):
            if abs(x - XC) > 210:
                rk.oval((x + rng.uniform(-8, 8), YB + rng.uniform(-2, 6)), rng.uniform(16, 38), rng.uniform(6, 14))
        for (cx, cy, ax, ay) in ((150, 800, 330, 120), (470, 772, 160, 34), (2420, 806, 360, 130), (2080, 776, 170, 32)):
            rk.oval((cx, cy), ax, ay)
        x = -20.0
        while x < 640:                                                               # bushes on the near banks
            r = rng.uniform(12, 30)
            rk.disc((x, 700 + 0.12 * x + rng.uniform(-10, 10)), r)
            rk.disc((W - x, 700 + 0.12 * x + rng.uniform(-10, 10)), r)
            x += rng.uniform(10, 22)
        self.rk = rk.get()[..., None].astype(f32)
        self.rkcol = (C(0.010, 0.013, 0.020) + (np.clip(-gy * 2, 0, 1) * 0.02)[..., None] * C(0.5, 0.6, 0.9)).astype(f32)
        # the fall: texture coordinates in a box round it
        y0 = self.y0
        b0, b1 = int(y0) - 6, int(YB) + 10
        bx0, bx1 = int(XC) - 215, int(XC) + 216
        self.fb = (slice(b0, b1), slice(bx0, bx1))
        BX, BY = np.meshgrid(np.arange(bx0, bx1, dtype=f32), np.arange(b0, b1, dtype=f32))
        q = np.clip((BY - y0) / (YB - y0), 0, 1)
        xc = XC + 10 * np.sin(q * 2.2)
        hw = 72 + 84 * q ** 1.25
        u = (BX - xc) / hw
        self.u = u.astype(f32)
        self.ut = ((BX - xc) * (72 / hw) + 256).astype(f32)
        self.g = (20.5 * np.sqrt(np.maximum(BY - y0, 0) + 64)).astype(f32)
        ej = 0.07 * pnoise(b1 - b0, bx1 - bx0, 6, 2414, sx=1, sy=6)
        ylip = y0 + 7 * u ** 2 + 2 * pnoise(b1 - b0, bx1 - bx0, 4, 2415)            # it comes over a rounded lip
        self.fa = (sstep(1.0, 0.78, np.abs(u) + ej) * sstep(ylip - 2, ylip + 7, BY) * sstep(YB + 10, YB + 2, BY)).astype(f32)
        self.edge = sstep(0.45, 0.95, np.abs(u)).astype(f32)
        self.q = q.astype(f32)
        self.lip = np.exp(-((BY - ylip - 8) / 8) ** 2).astype(f32)
        self.T1 = pnoise(self.TEX, self.TEX, 3.2, 2420, sx=1, sy=8)
        self.T2 = pnoise(self.TEX, self.TEX, 10, 2421, sx=1, sy=3)
        self.T3 = pnoise(self.TEX, self.TEX, 9, 2422, sx=1, sy=14)                 # broad strands, with gaps
        # spray at its foot and mist along the cliff (boxes, so they drift cheaply)
        self.sb = (slice(400, H), slice(int(XC) - 700, int(XC) + 700))
        SX, SY = np.meshgrid(np.arange(int(XC) - 700, int(XC) + 700, dtype=f32), np.arange(400, H, dtype=f32))
        self.senv = ((np.exp(-(((SX - XC) / 230) ** 2 + ((SY - 600) / 60) ** 2))
                      + 0.55 * np.exp(-(((SX - XC) / 420) ** 2 + ((SY - 560) / 130) ** 2))) * sstep(400, 480, SY)).astype(f32)
        self.S1 = pnoise(H - 400, 1400, 14, 2430)
        self.S2 = pnoise(H - 400, 1400, 30, 2431)
        self.mb = slice(360, 700)
        MY = np.arange(360, 700, dtype=f32)[:, None]
        self.menv = ((np.exp(-((MY - 560) / 70) ** 2) + 0.5 * np.exp(-((MY - 450) / 50) ** 2)) * sstep(360, 400, MY)).astype(f32)
        self.M = (0.6 * pnoise(340, W, 22, 2432, sx=6, sy=1) + 0.5 * pnoise(340, W, 60, 2433, sx=4, sy=1)).astype(f32)
        # the pool
        PX, PY = np.meshgrid(np.arange(W, dtype=f32), np.arange(int(YB), H, dtype=f32))
        self.px, self.py = PX, PY
        self.rr = np.hypot(PX - XC, (PY - YB - 3) * 5.0).astype(f32)
        self.R = pnoise(H - int(YB), W, 4, 2440, sx=3, sy=1)
        self.R2 = pnoise(H - int(YB), W, 2, 2441, sx=2, sy=1)
        self.glit = np.exp(-((PX - mx) / 80) ** 2).astype(f32)
        self.flies = [(rng.uniform(300, 1000) if k % 2 else rng.uniform(2200, 2480), rng.uniform(470, 650), rng.random(),
                       rng.random(), rng.uniform(0.4, 1.0)) for k in range(14)]

    def frame(self, t):
        img = self.static.copy()
        draw_stars(img, self.st, t, speed=1)
        # the fall: two layers of streaks, the fine one faster, gathering speed as they fall
        n = self.TEX
        v1 = np.mod(self.g - 2 * n * t, n).astype(f32)
        v2 = np.mod(self.g * 0.8 - n * t, n).astype(f32)
        s1 = cv2.remap(self.T1, self.ut, v1, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        s2 = cv2.remap(self.T2, self.ut * 0.6, v2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        v3 = np.mod(self.g * 0.5 - n * t, n).astype(f32)
        s3 = cv2.remap(self.T3, self.ut * 0.8, v3, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        bright = 0.16 + 0.36 * np.clip(0.5 + 0.30 * s1, 0, 1) ** 2 + 0.22 * np.clip(0.5 + 0.30 * s2, 0, 1)
        bright = bright * (0.86 - 0.16 * self.u) + 0.22 * self.lip + 0.14 * sstep(0.80, 1.0, self.q)
        body = np.clip(0.82 + 0.30 * s3 - 0.45 * self.edge * (1 - np.clip(0.5 + 0.5 * s3, 0, 1)), 0, 1)
        a = (self.fa * body * np.clip(0.75 + 0.25 * s2, 0, 1))[..., None]
        reg = img[self.fb]
        img[self.fb] = reg * (1 - a) + (bright[..., None] * C(0.54, 0.64, 0.82)) * a
        # spray rising from its foot
        sp = np.clip(0.50 + 0.35 * drift(self.S1, t, -140, axis=0) + 0.25 * drift(self.S2, t, 90), 0, 1.3)
        img[self.sb] += (self.senv * sp * 0.34)[..., None] * C(0.55, 0.62, 0.78)
        # mist drifting slowly along the cliff
        m = self.menv * np.clip(0.40 + 0.40 * drift(self.M, t, 260), 0, 1) * 0.12
        img[self.mb] += (C(0.34, 0.40, 0.58) - img[self.mb]) * m[..., None]
        # the pool: the scene mirrored, moved by slow rings from the fall and a light ripple
        YB = int(self.YB)
        disp = np.zeros_like(self.rr)
        for k in range(4):
            age = ((t * 4 - k) % 4) / 4
            r = 90 + 1500 * age ** 0.75
            disp += (1 - age) ** 2 * np.exp(-((self.rr - r) / 60) ** 2) * np.sin(TAU * (self.rr - r) / 40)
        wn = drift(self.R, t, 110)
        sy = np.clip(2 * YB - self.py - 1 + disp * 5 + wn * 2.0 * (0.3 + (self.py - YB) / 160), 0, YB - 1).astype(f32)
        sx = (self.px + wn * 3).astype(f32)
        refl = cv2.remap(img, sx, sy, cv2.INTER_LINEAR)
        pool = C(0.005, 0.009, 0.020) + refl * 0.36 * C(0.78, 0.86, 1.0)
        pool += (np.clip(disp, 0, 1) * 0.03)[..., None] * C(0.6, 0.7, 1.0)
        gl = self.glit * np.clip(drift(self.R2, t, 70) - 1.7, 0, 1) * 0.35
        pool += gl[..., None] * C(0.85, 0.88, 0.95)
        img[YB:] = pool
        img[self.sb][YB - 400:] += (self.senv[YB - 400:] * 0.10)[..., None] * C(0.55, 0.62, 0.78)   # foam on the water
        img = img * (1 - self.rk) + self.rkcol * self.rk
        for (x0, y0, ph, ph2, a) in self.flies:                                     # a few fireflies, slow
            x = x0 + 40 * math.sin(TAU * (t + ph))
            y = y0 + 18 * math.sin(TAU * (2 * t + ph2))
            b = a * max(0.0, math.sin(TAU * (2 * t + ph))) ** 3 * 0.30
            if b > 0.01:
                glow_dot(img, x, y, b, b * 0.15, C(1.0, 0.86, 0.45), 8)
        return bloom(img, 0.55, 0.35, 20)


class Diamonds:
    """Worship 4: the lozenge (diamond) and zigzag of Igbo weaving and carved doors (Akwete, akwa ocha, Awka and Nri
    doors) as a pattern of fine gold lines on a deep wine ground: a row of big nested diamonds with dotted edges and a
    gold heart, small diamonds between them, chains of zigzag diamonds along the top and bottom. Nothing moves across
    the wall: each motif slowly glows brighter and softer again in its own time, once in 16 s, like breathing.
    (10 Dec: replaced the udu pot and then the waterfall: "maybe a pattern will be better".)"""
    title = "Igbo Worship 4 - Diamond pattern, gold on wine"
    frames = 960
    LINE, HALO = C(1.0, 0.80, 0.46), C(0.95, 0.46, 0.16)
    GHOST = 0.22
    S = 320                                     # one big diamond every 320 px

    def setup(self):
        X, Y = grid()
        rng = np.random.default_rng(2501)
        base = gradient([(0.0, (0.018, 0.004, 0.009)), (0.5, (0.040, 0.009, 0.016)), (1.0, (0.022, 0.005, 0.010))], Y / H)
        base *= (0.86 + 0.10 * pnoise(H, W, 70, 2502) + 0.04 * pnoise(H, W, 1.4, 2503, sx=1, sy=5))[..., None]
        self.bg = base.astype(f32)
        S, cy = self.S, 384.0
        units = []                                # (centre x, [(kind, data, width)])

        def diamond(cx, cy, hw, hh):
            return [(cx, cy - hh), (cx + hw, cy), (cx, cy + hh), (cx - hw, cy), (cx, cy - hh)]

        def dots_along(pts, every, r, grow=1.0, cx=0.0, cy=0.0):
            out = []
            for a, b in zip(pts[:-1], pts[1:]):
                n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) // every))
                for k in range(n):
                    q = (k + 0.5) / n
                    x, y = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q
                    out.append(("dot", (cx + (x - cx) * grow, cy + (y - cy) * grow), r))
            return out

        for k in range(W // S):                                   # the big nested diamonds
            cx = S / 2 + k * S
            u = [("path", diamond(cx, cy, 146, 196), 2.6), ("path", diamond(cx, cy, 100, 134), 2.0),
                 ("path", diamond(cx, cy, 56, 75), 1.8), ("dot", (cx, cy), 6.0)]
            u += dots_along(diamond(cx, cy, 146, 196), 24, 2.6, 1.11, cx, cy)
            u += dots_along(diamond(cx, cy, 100, 134), 30, 2.0, 0.83, cx, cy)
            units.append((cx, u))
        for k in range(W // S + 1):                               # small diamonds between them, on a thread
            cx = k * S
            units.append((cx, [("path", diamond(cx, cy, 22, 30), 2.0), ("dot", (cx, cy), 3.2),
                               ("line", ((cx - 22 - 4, cy), (cx - 22 - 30, cy)), 1.4),
                               ("line", ((cx + 22 + 4, cy), (cx + 22 + 30, cy)), 1.4)]))
        band = []                                                 # chains of small diamonds, top and bottom
        for y0, seed in ((78.0, 2504), (690.0, 2505)):
            flow = ridge(seed, 420, 0.28)                         # their timing changes smoothly along the band
            for j in range(W // 40 + 1):
                cx = j * 40.0
                u = [("path", diamond(cx, y0, 20, 26), 2.0)] + ([("dot", (cx, y0), 3.0)] if j % 2 else [])
                band.append((len(units), float(flow[min(int(cx), W - 1)])))
                units.append((cx, u))
        for y in (140.0, 150.0, 618.0, 628.0):                    # straight framing lines (always faint)
            units.append((None, [("line", ((0, y), (W, y)), 1.4)]))
        n = len(units)
        ids = np.full((H, W), -1, np.int16)
        cov = np.zeros((H, W), f32)
        for i, (_, u) in enumerate(units):
            ink = Ink()
            for kind, d, wd in u:
                if kind == "dot":
                    ink.disc(d, wd)
                elif kind == "line":
                    ink.line(d[0], d[1], wd)
                else:
                    ink.path(d, wd)
            c = ink.get()
            m = c > cov
            ids[m] = i
            cov = np.where(m, c, cov)
        keep = np.flatnonzero((cov > 0.004).ravel())
        self.keep, self.cid, self.cov = keep, ids.ravel()[keep].astype(np.int32), cov.ravel()[keep]
        self.ph = rng.random(n).astype(f32)                       # each motif breathes in its own time
        for i, ph in band:
            self.ph[i] = ph % 1.0
        self.static = np.array([u[0] is None for u in units])
        self.motes = [(rng.uniform(0, W), rng.uniform(0, H), rng.random(), rng.uniform(0.2, 0.6)) for _ in range(40)]

    def frame(self, t):
        br = (0.5 - 0.5 * np.cos(TAU * (t - self.ph))) ** 1.5
        lev = np.where(self.static, 0.32, self.GHOST + (1 - self.GHOST) * br).astype(f32)
        val = np.zeros(H * W, f32)
        val[self.keep] = self.cov * lev[self.cid]
        val = val.reshape(H, W)
        small = cv2.resize(val, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        halo = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3.5), (W, H), interpolation=cv2.INTER_LINEAR)
        img = self.bg.copy()
        img += halo[..., None] * 0.45 * self.HALO
        img += val[..., None] * 0.66 * self.LINE
        for (x0, y0, ph, a) in self.motes:                        # a little gold dust, drifting up slowly
            f = (t + ph) % 1.0
            y = (y0 - 60 * f) % H
            b = a * math.sin(math.pi * f) * 0.18
            if b > 0.01:
                glow_dot(img, x0 + 12 * math.sin(TAU * (t + ph)), y, b, b * 0.12, C(1.0, 0.75, 0.45), 5)
        return bloom(img, 0.6, 0.35, 16)


class UliNight(Uli):
    """Worship 5: uli lines in silver light on a deep indigo night: the same flowing spirals, arcs and dots, drawn
    slowly, two neighbours at a time every 4 s, glowing softly and fading; faint stars behind. (10 Dec: the first
    version, 16 s with a new line every second, was "very fast for worship": now 32 s, drawn evenly over 7 s.)"""
    title = "Igbo Worship 5 - Uli lines, slow silver night"
    frames = 1920
    UNITS = 32                     # seconds
    DRAW, HOLD, FADE = 7.0, 10.0, 8.0
    EASE = staticmethod(ease_inout)
    HEADK = 0.7
    GROUP = 2
    LINE, HEAD = C(0.62, 0.70, 0.92), C(0.85, 0.90, 1.0)
    HALO = C(0.35, 0.42, 0.85)
    GHOST = 0.05
    BEAT = False
    MIRROR, SPARSE = True, True

    def wall(self):
        X, Y = grid()
        rng = np.random.default_rng(2101)
        base = gradient([(0.0, (0.004, 0.006, 0.030)), (0.6, (0.014, 0.018, 0.070)), (1.0, (0.010, 0.012, 0.050))], Y / H)
        base *= (0.85 + 0.15 * pnoise(H, W, 60, 2102))[..., None]
        img = base.astype(f32)
        draw_stars(img, stars(rng, 160, H, (0.08, 0.35)), 0.0)
        return img

    def frame(self, t):
        return Uli.frame(self, t)


# 10 Dec (second round, "make them unmistakably Igbo"): the ogene and udu are drawn, Worship 1 and 2 became Igbo-Ukwu
# bronze and akwete weave (UdiNight and HarmattanMoon are kept here but not used; their videos are in Igbo\Not used)
# Third round, same day: the udu pot "looked strange" (like the rejected logo): Worship 4 is Awhum falls; Worship 5
# slowed (32 s); Worship 1's lamp calmed. Then the waterfall "isn't cool, maybe a pattern": Worship 4 is Diamonds.
# (Udu and Awhum are kept here but not used.)
LOOKS = {"p1": Ogene, "p2": AkwaOcha, "p3": Uli, "p4": UdiMorning, "p5": Carved,
         "w1": IgboUkwu, "w2": Akwete, "w3": NigerNight, "w4": Diamonds, "w5": UliNight}
hb.LOOKS = LOOKS      # the Hausa tool's renderer and preview do the rest (also in the worker processes)
hb.OUT = OUT


if __name__ == "__main__":
    args = sys.argv[1:]
    hb.idle()
    if args and args[0] == "--preview":
        hb.preview(args[1], args[2:] or list(LOOKS))
    else:
        hb.render(list(LOOKS) if args == ["all"] else args, int(os.environ.get("HB_WORKERS", "4")))
