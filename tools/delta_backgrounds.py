"""Niger Delta background loops for Resolume: 5 for praise, 5 for worship. No logos, emblems or symbols anywhere.

Same frame and rules as the Hausa loops (tools/hausa_backgrounds.py, whose tools this borrows): 2560x768, 60 fps,
seamless. Praise loops are 8 s (480 frames = 16 beats at 120 BPM) and move on the beat; worship loops are 16 s and slow.
Each is written as Resolume's DXV .mov plus a spare H.264 .mp4 into Videos\\Praise Backgrounds\\Delta.

    python tools/delta_backgrounds.py --preview <folder> [p1 w2 ...]   stills + a seam check
    python tools/delta_backgrounds.py p1 p2 ...                        render (or: all)

Runs at idle priority: ProPresenter, Resolume and Praise Lyrics always come first.
"""
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hausa_backgrounds as hb  # noqa: E402
from hausa_backgrounds import W, H, f32, TAU, grid, C, sstep, lerp, env, pnoise, bloom, local, L3, HV  # noqa: E402

OUT = os.path.join(os.path.expanduser("~"), "Videos", "Praise Backgrounds", "Delta")


# ---------------------------------------------------------------------------------------------------------------- tools
def gradient(stops, y01):
    """Colour stops [(position 0..1, (r, g, b))] down the frame."""
    out = np.zeros(y01.shape + (3,), f32)
    for (a0, c0), (a1, c1) in zip(stops, stops[1:]):
        k = np.clip((y01 - a0) / (a1 - a0), 0, 1)[..., None]
        msk = ((y01 >= a0) & (y01 <= a1))[..., None]
        out = np.where(msk, lerp(C(*c0), C(*c1), k), out)
    out = np.where((y01 < stops[0][0])[..., None], C(*stops[0][1]), out)
    out = np.where((y01 > stops[-1][0])[..., None], C(*stops[-1][1]), out)
    return out.astype(f32)


def drift(n, t, dist, axis=1):
    """A noise field drifting dist pixels over the loop, seamless (two copies, crossfaded)."""
    sA, sB = int(round(dist * t)), int(round(dist * (t - 1)))
    wA, wB = math.cos(math.pi * t / 2) ** 2, math.sin(math.pi * t / 2) ** 2
    return (np.roll(n, sA, axis) * wA + np.roll(n, sB, axis) * wB) / math.sqrt(wA * wA + wB * wB)


class Ink:
    """Anti-aliased drawing at twice the size, read back as 0..1 coverage (or colour, with ch=3)."""

    def __init__(self, ss=2, ch=1):
        self.ss = ss
        self.m = np.zeros((H * ss, W * ss) + ((ch,) if ch > 1 else ()), np.uint8)

    def _p(self, x, y):
        return int(round(x * self.ss * 16)), int(round(y * self.ss * 16))

    def _w(self, wd):
        return max(1, int(round(wd * self.ss)))

    def poly(self, pts, col=255):
        cv2.fillPoly(self.m, [np.round(np.asarray(pts, np.float64) * self.ss * 16).astype(np.int32)], col, cv2.LINE_AA, shift=4)

    def line(self, p, q, wd, col=255):
        cv2.line(self.m, self._p(*p), self._p(*q), col, self._w(wd), cv2.LINE_AA, 4)

    def path(self, pts, wd, col=255):
        cv2.polylines(self.m, [np.round(np.asarray(pts, np.float64) * self.ss * 16).astype(np.int32)], False, col,
                      self._w(wd), cv2.LINE_AA, 4)

    def disc(self, c, r, col=255):
        cv2.circle(self.m, self._p(*c), max(1, int(round(r * self.ss * 16))), col, -1, cv2.LINE_AA, 4)

    def oval(self, c, ax, ay, ang=0.0, col=255):
        cv2.ellipse(self.m, self._p(*c), (max(1, int(round(ax * self.ss * 16))), max(1, int(round(ay * self.ss * 16)))),
                    ang, 0, 360, col, -1, cv2.LINE_AA, 4)

    def get(self):
        return cv2.resize(self.m, (W, H), interpolation=cv2.INTER_AREA).astype(f32) / 255


def normal(hx, hy, k=1.0):
    nn = np.sqrt((hx * k) ** 2 + (hy * k) ** 2 + 1)
    return -hx * k / nn, -hy * k / nn, 1 / nn


def light(nx, ny, nz, L, p):
    """Diffuse and a highlight of sharpness p for light from direction L (towards the light)."""
    L = np.asarray(L, f32)
    L = L / np.linalg.norm(L)
    Hh = L + C(0, 0, 1)
    Hh /= np.linalg.norm(Hh)
    dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    sp = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1) ** p
    return dif, sp


def sphere(img, cx, cy, r, col, spec=0.9, glint=0.0, shadow=0.55):
    """A polished bead: its soft shadow on what is behind, then the bead."""
    sl, u, v, dx, dy = local(cx, cy, 1.0, 0.0, r + 15)
    if u.size == 0:
        return
    reg = img[sl]
    sd = ((dx - 6) ** 2 + (dy - 10) ** 2) / (r * r)
    reg *= (1 - shadow * np.exp(-sd * 1.1))[..., None]
    d2 = dx * dx + dy * dy
    cov = np.clip(r - np.sqrt(d2) + 0.5, 0, 1)
    nz = np.sqrt(1 - np.clip(d2 / (r * r), 0, 1))
    nx, ny = dx / r, dy / r
    dif = np.clip(nx * L3[0] + ny * L3[1] + nz * L3[2], 0, 1)
    sp = np.clip(nx * HV[0] + ny * HV[1] + nz * HV[2], 0, 1) ** 40
    rim = (1 - nz) ** 2.5
    c = (col * (0.14 + 0.95 * dif)[..., None] + ((spec + glint) * sp)[..., None] * C(1.0, 0.95, 0.88)
         + (0.35 * rim)[..., None] * col * C(1.0, 0.75, 0.70))
    reg += (c - reg) * cov[..., None]




def palm(ink, x, y, hgt, s, rng, fronds=9, wd=2.0):
    """A small coconut or oil palm, standing at (x, y): a leaning trunk and a crown of drooping fronds."""
    lean = rng.uniform(-0.2, 0.2) * hgt
    pts = [(x + lean * q * q, y - hgt * q) for q in np.linspace(0, 1, 9)]
    ink.path(pts, wd * s * 1.25)
    tx, ty = pts[-1]
    for k in range(fronds):
        a = math.pi * (0.03 + 0.94 * k / (fronds - 1)) + rng.uniform(-0.12, 0.12)
        out = 1 if k < fronds / 2 else -1                 # right-hand fronds droop to the right, the others to the left
        L = hgt * rng.uniform(0.40, 0.55)
        px, py, ang = tx, ty, a
        fp = [(px, py)]
        for _ in range(7):
            px += math.cos(ang) * L / 7
            py -= math.sin(ang) * L / 7
            ang -= out * 0.17 * (1 + abs(math.cos(a)))
            fp.append((px, py))
        ink.path(fp, wd * s)


def treeline(ink, y, x0=-40, x1=W + 40, rmin=6, rmax=16, step=10, seed=0, palms=0, ph=(26, 44), ps=1.0):
    """The flat Delta horizon: a low line of rounded tree crowns, a few palms standing above it."""
    rng = np.random.default_rng(seed)
    x = x0
    while x < x1:
        r = rng.uniform(rmin, rmax)
        ink.disc((x, y - r * rng.uniform(0.75, 0.95)), r)
        x += step * rng.uniform(0.6, 1.3)
    ink.poly([(x0, y - rmin * 0.6), (x1, y - rmin * 0.6), (x1, y + 2), (x0, y + 2)])
    for _ in range(palms):
        palm(ink, rng.uniform(x0 + 40, x1 - 40), y - rmin, rng.uniform(*ph), ps, rng)


def kick(t, delay=0.0, beats=16):
    """A swing that starts on the beat and dies away before the next one (0 at both ends: no jump)."""
    ph = (t * beats - delay) % 1.0
    return math.exp(-3.2 * ph) * math.sin(TAU * ph)


# =========================================================================================================== PRAISE
class Regatta:
    """Praise 1: a boat regatta on a Delta river at sunset: long canoes, the paddlers pulling as one on every beat, the
    spray flying, pennants streaming; dark against a gold river, with their reflections."""
    title = "Delta Praise 1 - Regatta canoes, sunset"
    frames = 480
    YH = 432
    SUN = (W * 0.30, 398.0)
    # (waterline, scale, canoes in the cycle, canoe length, paddlers, pennant colours)
    ROWS = ((522, 0.55, 3, 560, 8, ((40, 175, 95), (250, 250, 238))),
            (664, 1.0, 2, 980, 11, ((235, 45, 35), (255, 192, 35))))

    def setup(self):
        X, Y = grid()
        y01 = Y / H
        sky = gradient([(0.0, (0.06, 0.04, 0.17)), (0.22, (0.26, 0.09, 0.30)), (0.40, (0.72, 0.25, 0.24)),
                        (0.50, (0.92, 0.50, 0.28)), (self.YH / H, (0.98, 0.70, 0.42))], y01)
        sx, sy = self.SUN
        ds = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2)
        cl = pnoise(H, W, 6, 311, sx=10, sy=1) * 0.7 + pnoise(H, W, 18, 312, sx=6, sy=1) * 0.5
        clouds = sstep(0.3, 1.4, cl) * np.exp(-((y01 - 0.27) / 0.11) ** 2)
        sky = sky * (1 - 0.3 * clouds[..., None]) + (clouds * 0.26)[..., None] * C(1.0, 0.55, 0.45)
        self.sky = sky.astype(f32)
        self.glow = (np.exp(-(ds / 230) ** 2) * 0.45 + np.exp(-(ds / 900) ** 2) * 0.20).astype(f32)
        self.sun = np.clip((72 - ds) / 1.5 + 0.5, 0, 1).astype(f32)
        ink = Ink()
        treeline(ink, self.YH, rmin=5, rmax=13, step=10, seed=313, palms=14, ph=(30, 54))
        self.shore = ink.get()
        # the water: the sky upside down, a little darker; the sun's path on it
        yi = np.clip(2 * self.YH - Y.astype(np.int32), 0, H - 1)
        self.water_base = (self.sky[yi, X.astype(np.int32)] * C(0.62, 0.52, 0.58)).astype(f32)
        self.below = (Y > self.YH)[..., None]
        dep = np.clip((Y - self.YH) / (H - self.YH), 0, 1)
        self.path = (np.exp(-((X - sx) / (36 + 300 * dep)) ** 2) * (Y > self.YH)).astype(f32)
        self.rip = (pnoise(H, W, 2.0, 314, sx=8, sy=1) * 0.6 + pnoise(H, W, 6, 315, sx=6, sy=1) * 0.4).astype(f32)
        self.spark = pnoise(H, W, 1.0, 316, sx=4, sy=1).astype(f32)
        self.wob = ((1.2 + 5 * dep) * (Y > self.YH)).astype(f32)
        self.wph = (2.0 * pnoise(H, W, 40, 318)).astype(f32)
        rng = np.random.default_rng(317)
        self.spray = [[(rng.uniform(-80, 60), rng.uniform(-280, -160), rng.uniform(1.6, 2.8)) for _ in range(7)]
                      for _ in range(12)]

    # the stroke as key poses: (part of the beat, torso lean, top hand forward and down from the hip, paddle angle):
    # reach and plant the blade far forward on the beat, drive it back to the hip, lift it and swing it forward low
    STROKE = ((0.00, 30, 34, -30, 28), (0.22, 12, 24, -30, 0), (0.45, -6, 14, -32, -22),
              (0.58, 2, 20, -46, 30), (0.80, 22, 32, -44, 45), (1.00, 30, 34, -30, 28))

    def stroke(self, ph):
        K = self.STROKE
        for k0, k1 in zip(K, K[1:]):
            if ph <= k1[0]:
                f = float(sstep(0, 1, (ph - k0[0]) / (k1[0] - k0[0])))
                return [a + (b - a) * f for a, b in zip(k0[1:], k1[1:])]
        return list(K[-1][1:])

    def canoe(self, sil, fl, fa, spr, xb, yw, L, s, n, flags, t):
        def gun(u):
            f = max(0.0, (u - 0.86) / 0.14) ** 2
            b = max(0.0, (0.08 - u) / 0.08) ** 2
            return f, yw - s * (15 + 46 * f + 24 * b)

        top, bot = [], []
        for k in range(49):
            u = k / 48
            f, y = gun(u)
            top.append((xb + u * L + 18 * s * f, y))
            bot.append((xb + u * L, yw + s * 6 * math.sin(math.pi * u) ** 0.5))
        sil.poly(top + bot[::-1])
        for u, col in ((0.955, flags[0]), (0.035, flags[1])):           # pennants on poles at both ends, streaming back
            px = xb + u * L
            base_y = gun(u)[1]
            py = base_y - 80 * s
            sil.line((px, base_y), (px, py), 2.4 * s)
            fl_ = [math.sin(TAU * (4 * t + q * 0.3) + u * 5) for q in range(4)]
            pts = [(px, py), (px - 20 * s, py + 2 * s + 3 * s * fl_[1]), (px - 44 * s, py + 8 * s + 5 * s * fl_[2]),
                   (px - 20 * s, py + 16 * s + 3 * s * fl_[3]), (px, py + 21 * s)]
            fl.poly(pts, col)
            fa.poly(pts)
        def ik(a, b, l1, l2):
            """The elbow between shoulder a and hand b (upper arm l1, forearm l2), bent down and forward."""
            dx, dy = b[0] - a[0], b[1] - a[1]
            d = max(1e-3, math.hypot(dx, dy))
            dd = min(d, l1 + l2 - 1e-3)
            k = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd)
            h = math.sqrt(max(0.0, l1 * l1 - k * k))
            ux, uy = dx / d, dy / d
            return a[0] + ux * k - uy * h, a[1] + uy * k + ux * h

        def person(hip, lean, head=7.0):
            """A seated or standing body from the hip up: tapered torso, round shoulders, neck, head. Returns the shoulder."""
            lr = math.radians(lean)
            td = (math.sin(lr), -math.cos(lr))
            nx_, ny_ = -td[1], td[0]
            S = (hip[0] + 29 * s * td[0], hip[1] + 29 * s * td[1])
            sil.poly([(hip[0] - 6.5 * s * nx_, hip[1] - 6.5 * s * ny_), (hip[0] + 6.5 * s * nx_, hip[1] + 6.5 * s * ny_),
                      (S[0] + 7.5 * s * nx_, S[1] + 7.5 * s * ny_), (S[0] - 7.5 * s * nx_, S[1] - 7.5 * s * ny_)])
            sil.disc(S, 7.2 * s)
            sil.disc(hip, 6.5 * s)
            sil.line(S, (S[0] + 8 * s * td[0], S[1] + 8 * s * td[1]), 5.2 * s)
            sil.disc((S[0] + 15 * s * td[0] + 1.5 * s, S[1] + 15 * s * td[1]), head * s)
            return S

        def paddle(G, d, Lp, wide=9.5):
            """A Delta paddle from the grip G along d: a round shaft and a long leaf-shaped blade."""
            sil.line(G, (G[0] + 0.66 * Lp * d[0], G[1] + 0.66 * Lp * d[1]), 2.8 * s)
            nx_, ny_ = -d[1], d[0]
            left, right = [], []
            for q in np.linspace(0, 1, 12):
                c = 0.60 + 0.40 * q
                w = wide * s * math.sin(math.pi * min(1.0, 0.15 + 0.85 * q)) ** 0.7 if q < 1 else 0.0
                cx_, cy_ = G[0] + c * Lp * d[0], G[1] + c * Lp * d[1]
                left.append((cx_ + w * nx_, cy_ + w * ny_))
                right.append((cx_ - w * nx_, cy_ - w * ny_))
            sil.poly(left + right[::-1])

        def arm(S, hand):
            e = ik(S, hand, 18 * s, 18 * s)
            sil.line(S, e, 5.6 * s)
            sil.line(e, hand, 4.6 * s)
            sil.disc(hand, 3.0 * s)

        beat = t * 16
        Lp = 70 * s                                           # a short race paddle
        for i in range(n):
            u = 0.17 + 0.68 * i / (n - 1)
            hip = (xb + u * L, yw - 13 * s)                    # sitting on the gunwale, facing the bow
            ph = (beat - 0.012 * (n - 1 - i)) % 1.0           # all together, the stroke passed back a hair
            lean, gx, gy, phi = self.stroke(ph)
            S = person(hip, lean)
            d = (math.sin(math.radians(phi)), math.cos(math.radians(phi)))
            G = (hip[0] + gx * s, hip[1] + gy * s)              # top hand on the grip
            Hb = (G[0] + 20 * s * d[0], G[1] + 20 * s * d[1])   # bottom hand down the shaft
            paddle(G, d, Lp, 7.5)
            arm(S, Hb)
            arm(S, G)
            if ph < 0.25 and d[1] > 0.3:                       # the spray where the blade goes in
                tau = ph / 0.25
                ex = G[0] + (yw - G[1]) / d[1] * d[0]
                for (vx, vy, rr) in self.spray[i % 12][:5]:
                    dx, dy = vx * s * ph, vy * s * ph + 0.5 * 1100 * s * ph * ph
                    if dy < 2:
                        spr.disc((ex + dx, yw + dy), 0.8 * rr * s * (1 - 0.5 * tau))
        # the steersman, standing at the stern with the long steering paddle
        hx = xb + 0.075 * L
        deck = gun(0.075)[1]
        sway = math.sin(TAU * 2 * t)
        hip = (hx, deck - 30 * s)
        sil.line((hx - 5 * s, deck), (hip[0] - 1 * s, hip[1]), 6 * s)
        sil.line((hx + 6 * s, deck), (hip[0] + 2 * s, hip[1]), 6 * s)
        S = person(hip, 4 + 3 * sway)
        d = (math.sin(math.radians(-28 + 4 * sway)), math.cos(math.radians(-28 + 4 * sway)))
        Hb = (S[0] - 14 * s, S[1] + 30 * s)
        G = (Hb[0] - 0.18 * 1.6 * Lp * d[0], Hb[1] - 0.18 * 1.6 * Lp * d[1])
        paddle(G, d, 1.6 * Lp, 9.5)
        arm(S, Hb)
        arm(S, G)

    def frame(self, t):
        X, Y = grid()
        e = env(t)
        img = self.sky.copy()
        img += (self.glow * (0.92 + 0.08 * e))[..., None] * C(1.0, 0.66, 0.32)
        img += self.sun[..., None] * (C(1.0, 0.94, 0.75) - img)
        img = img * (1 - self.shore[..., None]) + C(0.15, 0.05, 0.09) * self.shore[..., None]
        rip = drift(self.rip, t, 300)
        water = self.water_base * (0.84 + 0.26 * rip[..., None])
        sp = drift(self.spark, t, 240, axis=0)
        glit = np.clip((sp - 1.25) * 2.5, 0, 1) * self.path * (0.75 + 0.45 * e)
        water += (self.path * 0.28 + glit * 1.4)[..., None] * C(1.0, 0.78, 0.45)
        img = np.where(self.below, water, img)
        mx = (X + self.wob * np.sin(0.42 * Y + self.wph - TAU * 2 * t)).astype(f32)
        for yw, s, slots, L, n, flags in self.ROWS:
            sil, fl, fa, spr = Ink(), Ink(ch=3), Ink(), Ink()
            D = (W + L + 400) / slots
            for j in range(slots):
                xb = -L - 200 + ((j + t) % slots) * D
                if xb < W + 60 and xb + L > -120:
                    self.canoe(sil, fl, fa, spr, xb, yw, L, s, n, flags, t)
            M = sil.get()
            M[int(yw + 3 * s):] = 0                     # what is under the water is not seen
            R = np.zeros_like(M)
            rows = np.arange(int(yw), H)
            R[int(yw):] = M[np.clip(2 * int(yw) - rows, 0, H - 1)]
            R = cv2.remap(R, mx, Y, cv2.INTER_LINEAR) * np.exp(-np.maximum(Y - yw, 0) / (140 * s))
            col = lerp(C(0.035, 0.012, 0.025), C(0.20, 0.08, 0.11), (1 - s) / 0.45)
            img = img * (1 - 0.72 * R[..., None]) + col * 0.72 * R[..., None]
            img = img * (1 - M[..., None]) + col * M[..., None]
            A = fa.get()[..., None]
            img = img * (1 - A) + fl.get() * (0.85 if s == 1.0 else 0.6) * A
            img += spr.get()[..., None] * C(1.0, 0.88, 0.66) * 0.95
        return bloom(img, 0.8, 0.4, 26)



def crown(ink, cx, cy, n, L, a0, a1, ph, t, bounce=0.0, leaf=None, wd=5.0, ll0=80):
    """A big palm crown of n fronds fanning from a0 to a1 degrees: arching stems, long leaflets hanging from them."""
    for i in range(n):
        f = i / (n - 1)
        base = math.radians(a0 + (a1 - a0) * f)
        sway = (math.radians(2.6) * math.sin(TAU * t + ph * TAU + f * 2.0) + math.radians(1.0) * math.sin(TAU * 2 * t + f * 5)
                + math.radians(2.2) * bounce * (1 if math.cos(base) >= 0 else -1))
        ang = base + sway
        Lf = L * (0.72 + 0.28 * math.sin(math.pi * f)) * (leaf[i] if leaf is not None else 1.0)
        droop = 1.45 * (0.35 + 0.65 * abs(math.cos(base)))
        sgn = 1 if math.cos(ang) >= 0 else -1
        pts, x, y = [], cx, cy
        for k in range(31):
            q = k / 30
            a = ang - droop * q ** 1.6 * sgn
            if k:
                x += math.cos(a) * Lf / 30
                y -= math.sin(a) * Lf / 30
            pts.append((x, y, a, q))
        for k in range(30):
            ink.line(pts[k][:2], pts[k + 1][:2], wd * (1 - 0.75 * pts[k][3]))
        for (x, y, a, q) in pts[2:]:
            ll = ll0 * (1 - 0.55 * q) + 10
            flut = 0.08 * math.sin(TAU * (2 * t + q * 2 + i * 0.37))
            for side in (-1, 1):
                la = a + side * (0.85 - 0.25 * q) + flut
                mx_, my_ = x + math.cos(la) * ll * 0.45, y - math.sin(la) * ll * 0.45 + ll * 0.08
                ex, ey = mx_ + math.cos(la) * ll * 0.35, my_ - math.sin(la) * ll * 0.35 + ll * 0.52
                ink.path([(x, y), (mx_, my_), (ex, ey)], 2.2 * (1 - 0.4 * q))


def trunk(ink, base, top, w0, w1, bow):
    """A tapered, gently bowed palm trunk from base to top."""
    left, right = [], []
    dx, dy = top[0] - base[0], top[1] - base[1]
    ln = math.hypot(dx, dy)
    nx_, ny_ = -dy / ln, dx / ln
    for q in np.linspace(0, 1, 18):
        b = bow * math.sin(math.pi * q)
        x, y = base[0] + dx * q + nx_ * b, base[1] + dy * q + ny_ * b
        w = (w0 + (w1 - w0) * q) / 2
        left.append((x - nx_ * w, y - ny_ * w))
        right.append((x + nx_ * w, y + ny_ * w))
    ink.poly(left + right[::-1])
    for q in np.linspace(0.05, 0.95, 26):                      # the rings of old leaf scars along the trunk
        b = bow * math.sin(math.pi * q)
        x, y = base[0] + dx * q + nx_ * b, base[1] + dy * q + ny_ * b
        w = (w0 + (w1 - w0) * q) / 2 + 1.5
        ink.line((x - nx_ * w, y - ny_ * w), (x + nx_ * w, y + ny_ * w), 2.0)


class RiverOfLight:
    """Praise 1 (idea A): ribbons of gold, coral and a little Delta green flowing over a dark river at dusk and mirrored
    in it; light runs along them on the beat and sparks rise. No people, nothing that reads as a sign."""
    title = "Delta Praise 1 - River of light, gold"
    frames = 480
    YH = 560
    GOLD, CORAL, AMBER, GREEN, WHITE = C(1.0, 0.70, 0.30), C(1.0, 0.36, 0.22), C(1.0, 0.52, 0.16), C(0.22, 0.85, 0.50), C(1.0, 0.92, 0.75)
    # y, (amplitude, wavelength, cycles per loop) x2, width, colours, strength, delay (beats)
    RIBBONS = ((468, 60, 1900, 1, 25, 700, -1, 22, "AMBER", "GOLD", 0.55, 0.00),
               (472, 48, 1500, -1, 30, 900, 2, 9, "CORAL", "GOLD", 0.9, 0.25),
               (455, 70, 2300, 1, 20, 620, 1, 13, "GOLD", "CORAL", 0.8, 0.50),
               (490, 36, 1250, 2, 18, 520, -1, 6, "WHITE", "GOLD", 0.9, 0.75),
               (480, 55, 2600, -1, 22, 800, 1, 10, "GREEN", "GOLD", 0.7, 0.12),
               (120, 40, 2200, 1, 15, 900, -1, 12, "CORAL", "GOLD", 0.35, 0.40),
               (165, 30, 1700, -1, 12, 760, 1, 7, "GOLD", "AMBER", 0.30, 0.62))

    def setup(self):
        X, Y = grid()
        y01 = Y / H
        rng = np.random.default_rng(1101)
        sky = gradient([(0.0, (0.015, 0.012, 0.05)), (0.40, (0.05, 0.025, 0.10)), (self.YH / H, (0.20, 0.06, 0.12))], y01)
        sky += (np.exp(-(((X - W * 0.5) / 900) ** 2 + ((Y - self.YH) / 110) ** 2)) * 0.22)[..., None] * C(1.0, 0.45, 0.25)
        far = Ink()
        treeline(far, self.YH, rmin=4, rmax=11, step=9, seed=1102, palms=12, ph=(24, 40), ps=0.8)
        fm = far.get()[..., None]
        self.sky = (sky * (1 - fm) + C(0.03, 0.012, 0.03) * fm).astype(f32)
        self.below = (Y > self.YH)[..., None]
        self.my = (2 * self.YH - Y).astype(f32)
        self.wob = (0.8 + 0.03 * np.maximum(Y - self.YH, 0)).astype(f32)
        self.wph = (2.0 * pnoise(H, W, 30, 1103)).astype(f32)
        self.rip = pnoise(H, W, 1.4, 1104, sx=12, sy=1)
        self.xs = np.arange(W, dtype=f32)
        self.sparks = [(rng.uniform(0, W), int(rng.integers(0, 5)), rng.uniform(-30, 20), rng.random(), int(rng.integers(1, 3)),
                        rng.uniform(0.4, 1.0)) for _ in range(150)]

    def yc(self, r, t):
        y0, a1, l1, c1, a2, l2, c2 = r[:7]
        return (y0 + a1 * np.sin(TAU * self.xs / l1 + f32(TAU * c1 * t) + y0) +
                a2 * np.sin(TAU * self.xs / l2 + f32(TAU * c2 * t) + 2 * y0)).astype(f32)

    def frame(self, t):
        X, Y = grid()
        e = env(t)
        img = self.sky.copy()
        for k, r in enumerate(self.RIBBONS):
            y0, a1, l1, c1, a2, l2, c2, w0, ca, cb, st, dl = r
            yc = self.yc(r, t)
            w = (w0 * (0.7 + 0.3 * np.sin(TAU * self.xs / 1100 + f32(TAU * t) + k))).astype(f32)
            mix = (0.5 + 0.5 * np.sin(TAU * self.xs / 1400 + f32(TAU * t) + 3 * k)).astype(f32)[:, None]
            col = getattr(self, ca) * (1 - mix) + getattr(self, cb) * mix
            xp = -400 + (W + 800) * ((t * 8 + dl) % 1.0)                 # light runs along it, a run every two beats
            run = 1.0 + 1.4 * np.exp(-((self.xs - xp) / 260) ** 2)
            y_a, y_b = int(max(0, yc.min() - 4 * w.max())), int(min(H, yc.max() + 4 * w.max()))
            d = (Y[y_a:y_b] - yc[None, :]) / w[None, :]
            g = np.exp(-d * d) * 0.30 + np.exp(-(d * 3.5) ** 2) * 0.55
            img[y_a:y_b] += (g * (run * st * (0.8 + 0.35 * e))[None, :])[..., None] * col[None, :, :]
        for (x0, k, off, ph, c, a) in self.sparks:                       # sparks rising from the ribbons
            f = (c * t + ph) % 1.0
            r = self.RIBBONS[k]
            x = x0 + 30 * math.sin(TAU * (t + ph))
            y = (r[0] + r[1] * math.sin(TAU * x / r[2] + TAU * r[3] * t + r[0]) + r[4] * math.sin(TAU * x / r[5] + TAU * r[6] * t + 2 * r[0])
                 + off - 140 * f)
            b = a * math.sin(math.pi * f) * (0.45 + 0.9 * e)
            sl, u, v, dx, dy = local(x, y, 1.0, 0.0, 10)
            if u.size and b > 0.01:
                img[sl] += (np.exp(-(dx * dx + dy * dy) / 3.0) * b)[..., None] * self.WHITE
        mx = (X + self.wob * np.sin(0.30 * Y + self.wph - TAU * 2 * t)).astype(f32)
        refl = cv2.remap(img, mx, self.my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        dash = np.clip(0.55 + 0.45 * drift(self.rip, t, 160, axis=0), 0.1, 1.4)[..., None]
        img = np.where(self.below, refl * 0.55 * dash, img)
        return bloom(img, 0.55, 0.6, 22)


class PalmRiver(Regatta):
    """Praise 1 (idea B): the Delta river at sunset with no boats or people: great palms framing both sides and bouncing
    on the beat, the sun's rays pulsing, the water sparkling on every beat."""
    title = "Delta Praise 1 - Palm river, sunset glow"
    PALMS = (((-60, H + 30), (215, 150), 46, 28, 40, 15, 470, -30, 210, 0.0),
             ((250, H + 30), (420, 300), 34, 22, 24, 12, 330, -25, 205, 0.45),
             ((W + 60, H + 30), (W - 215, 160), 46, 28, -40, 15, 470, -30, 210, 0.25),
             ((W - 260, H + 30), (W - 440, 320), 32, 20, -22, 12, 320, -25, 205, 0.7))

    def setup(self):
        super().setup()
        X, Y = grid()
        sx, sy = self.SUN
        self.ang = np.arctan2(Y - sy, X - sx).astype(f32)
        self.dsun = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2).astype(f32)
        self.above = (Y < self.YH).astype(f32)
        trunks = Ink()
        for (base, top, w0, w1, bow, n, L, a0, a1, ph) in self.PALMS:
            trunk(trunks, base, top, w0, w1, bow)
        self.trunks = trunks.get()
        self.leaf = np.random.default_rng(1201).uniform(0.85, 1.15, 64)

    def frame(self, t):
        X, Y = grid()
        e = env(t)
        img = self.sky.copy()
        img += (self.glow * (0.90 + 0.15 * e))[..., None] * C(1.0, 0.66, 0.32)
        rays = (0.5 + 0.5 * np.cos(16 * self.ang + f32(TAU * t))) ** 8 * np.exp(-self.dsun / 760) * self.above
        img += (rays * (0.05 + 0.10 * e))[..., None] * C(1.0, 0.70, 0.40)
        img += self.sun[..., None] * (C(1.0, 0.94, 0.75) - img)
        img = img * (1 - self.shore[..., None]) + C(0.15, 0.05, 0.09) * self.shore[..., None]
        rip = drift(self.rip, t, 300)
        water = self.water_base * (0.84 + 0.26 * rip[..., None])
        sp = drift(self.spark, t, 240, axis=0)
        glit = np.clip((sp - 1.25) * 2.5, 0, 1) * self.path * (0.55 + 1.0 * e)
        water += (self.path * 0.28 + glit * 1.5)[..., None] * C(1.0, 0.78, 0.45)
        img = np.where(self.below, water, img)
        ink = Ink()
        for (base, top, w0, w1, bow, n, L, a0, a1, ph) in self.PALMS:
            crown(ink, top[0], top[1], n, L, a0, a1, ph, t, bounce=kick(t, 0.05), leaf=self.leaf, wd=6.0, ll0=95)
        m = np.maximum(ink.get(), self.trunks)[..., None]
        img = img * (1 - m) + C(0.03, 0.012, 0.025) * m
        return bloom(img, 0.8, 0.4, 26)


class Coral:
    """Praise 2: coral beads, the royal beads of the Delta: strands of polished coral with gold spacers hanging down both
    sides like a beaded curtain and swagged across the top, on deep wine velvet; they swing and bounce on every beat and
    the light runs along them. The middle stays open for the words."""
    title = "Delta Praise 2 - Coral beads, wine gold"
    frames = 480
    HOOKS = (0, 640, 1280, 1920, 2560)
    LAYERS = ((80, 12.0, 0.00), (125, 13.5, 0.12))                       # swags: sag, bead radius, delay (beats)

    def setup(self):
        X, Y = grid()
        g = np.exp(-(((X - W / 2) / (W * 0.42)) ** 2 + ((Y - H * 0.45) / (H * 0.75)) ** 2))[..., None]
        base = lerp(C(0.02, 0.002, 0.006), C(0.22, 0.02, 0.055), g)
        velvet = 0.86 + 0.10 * pnoise(H, W, 30, 301) + 0.05 * pnoise(H, W, 1.4, 302)
        self.bg = (base * velvet[..., None]).astype(f32)
        self.spot = np.exp(-(((X - W / 2) / 760) ** 2 + ((Y - 330) / 400) ** 2)).astype(f32)
        rng = np.random.default_rng(303)
        corals = (C(0.97, 0.42, 0.30), C(0.74, 0.10, 0.08), C(0.95, 0.30, 0.18))

        def beads(length, r, every=5):
            out, s, k = [], 0.0, 0
            while s < length:
                gold = k % every == every - 1
                rr = r * (0.6 if gold else rng.uniform(0.92, 1.06))
                col = C(1.0, 0.74, 0.30) if gold else lerp(C(0.92, 0.26, 0.14), corals[k % 3], rng.uniform(0.0, 0.6))
                out.append((s + rr, rr, col, gold))
                s += 2 * rr * 1.04
                k += 1
            return out

        self.swags = [[beads(760, r) for (_sag, r, _dl) in self.LAYERS] for _ in range(4)]
        # hanging strands: (anchor x, anchor y, length, phase, delay, swing sign, beads)
        self.strands = []
        for side in (-1, 1):
            for k in range(3):
                ax = 54 + 80 * k + rng.uniform(-6, 6)
                Ls = 560 - 95 * k + rng.uniform(-20, 20)
                bl = beads(Ls, 11.5 + rng.uniform(-0.8, 0.8))
                last = bl[-1][0] + bl[-1][1]
                bl.append((last + 17, 15.5, C(0.80, 0.14, 0.09), False))          # a bigger coral drop at the end
                bl.append((last + 17 + 15.5 + 7, 6.5, C(1.0, 0.74, 0.30), True))
                self.strands.append((ax if side < 0 else W - ax, -10, Ls, rng.random(), 0.07 * k, side, bl))
        self.bokeh = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(18, 55), rng.random(), rng.uniform(0.03, 0.08))
                      for _ in range(18)]

    BLEND = 0.42       # how strongly the beads show (the church wants them to sit back, 9 Dec)

    def frame(self, t):
        e = env(t)
        base = self.bg.copy()
        base += (self.spot * (0.05 + 0.09 * e))[..., None] * C(1.0, 0.55, 0.40)
        img = base
        for (bx, by, br, ph, a) in self.bokeh:
            x = bx + 30 * math.sin(TAU * (t + ph))
            y = by + 20 * math.cos(TAU * (t + ph))
            sl, u, v, dx, dy = local(x, y, 1.0, 0.0, br + 2)
            if u.size:
                d = np.sqrt(dx * dx + dy * dy) / br
                img[sl] += (np.clip(1.2 - d ** 6, 0, 1) * a * (0.7 + 0.5 * e))[..., None] * C(1.0, 0.62, 0.35)
        sweep = -300 + (W + 600) * ((t * 8) % 1)       # light runs along the beads every two beats
        base = img
        img = base.copy()

        def bead(x, y, rr, col, gold):
            if -40 < x < W + 40 and -40 < y < H + 40:
                sphere(img, x, y, rr, col, 0.9 if gold else 0.5, 0.7 * math.exp(-((x - sweep) / 160) ** 2), 0.35)

        for (ax, ay, Ls, ph, dl, side, bl) in self.strands:         # the hanging strands swing out on the beat
            th = 0.028 * math.sin(TAU * (t + ph)) - side * 0.06 * kick(t, dl)
            for (s_, rr, col, gold) in bl:
                q = min(s_ / Ls, 1.1)
                bend = th * (0.5 + 0.5 * q)
                bead(ax + s_ * bend, ay + s_ * (1 - 0.5 * bend * bend), rr, col, gold)
        xs = np.linspace(0, 1, 500)
        for j in range(4):                                         # the swags bounce on the beat
            x0, x1 = self.HOOKS[j], self.HOOKS[j + 1]
            for (sag, r, dl), bl in zip(self.LAYERS, self.swags[j]):
                px = x0 + (x1 - x0) * xs
                py = -8 + sag * (1 + 0.10 * kick(t, dl + 0.05 * j)) * 4 * xs * (1 - xs)
                cum = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(px), np.diff(py)))])
                mid = cum[-1] / 2
                for (o, rr, col, gold) in bl:
                    for s_ in (mid + o - bl[0][0], mid - o + bl[0][0]) if o > bl[0][0] else (mid,):
                        if 0 <= s_ <= cum[-1]:
                            bead(float(np.interp(s_, cum, px)), float(np.interp(s_, cum, py)), rr, col, gold)
        for hx in self.HOOKS:                                      # a gold cap over each hook
            sphere(img, hx, 4, 19, C(1.0, 0.72, 0.28), 0.9, 0.7 * math.exp(-((hx - sweep) / 160) ** 2), 0.35)
        img = base + self.BLEND * cv2.GaussianBlur(img - base, (0, 0), 1.8)     # soft focus, half strength
        return bloom(img, 0.85, 0.3, 22)


def lace_tile(T=200, ss=2):
    """One repeat of the lace: eyelet flowers (centre hole, six petal holes, a scalloped edge, a ring of small eyelets
    with sequins between them) on a fine diamond net. Returns alpha, height, sequin cover and sequin phase, T x T."""
    n = T * ss
    yy, xx = (np.mgrid[0:n, 0:n].astype(f32) + 0.5) / ss
    best = None
    for (cx, cy) in ((T / 2, T / 2), (0, 0), (T, 0), (0, T), (T, T)):
        d = np.hypot(xx - cx, yy - cy)
        if best is None:
            best, bx, by = d, np.full_like(d, cx), np.full_like(d, cy)
        else:
            m = d < best
            best, bx, by = np.where(m, d, best), np.where(m, cx, bx), np.where(m, cy, by)
    dx, dy = xx - bx, yy - by
    rho, th = best, np.arctan2(dy, dx)
    pet = np.full_like(rho, 9.0)
    for k in range(6):
        a = TAU * k / 6 + math.pi / 6
        al = dx * math.cos(a) + dy * math.sin(a) - 31
        ac = -dx * math.sin(a) + dy * math.cos(a)
        pet = np.minimum(pet, np.sqrt((al / 15) ** 2 + (ac / 7.5) ** 2))
    eye = np.full_like(rho, 99.0)
    seq = np.full_like(rho, 99.0)
    sid = np.zeros_like(rho)
    for j in range(12):
        a = TAU * j / 12
        eye = np.minimum(eye, np.hypot(dx - 61 * math.cos(a), dy - 61 * math.sin(a)))
        a2 = a + TAU / 24
        dq = np.hypot(dx - 61 * math.cos(a2), dy - 61 * math.sin(a2))
        sid = np.where(dq < seq, j, sid)
        seq = np.minimum(seq, dq)
    rs = 49 + 3.5 * np.cos(12 * th)
    hole = (pet < 1) | (rho < 9) | (eye < 4.2)
    inner = rho < rs
    md = np.minimum(np.abs((xx + yy) / 10 - np.round((xx + yy) / 10)), np.abs((xx - yy) / 10 - np.round((xx - yy) / 10))) * 10 / 1.414
    mesh = np.clip(1.25 - md, 0, 1) * 0.8
    cord_d = np.minimum.reduce([np.abs(pet - 1) * 9, np.abs(rho - 9), np.abs(eye - 4.2), np.abs(rho - rs)])
    cord = np.clip(2.4 - cord_d, 0, 1)
    stitch = 0.75 + 0.25 * np.cos(th * 96)
    alpha = np.where(inner, 0.94, mesh)
    alpha = np.where(hole, 0.0, alpha)
    alpha = np.maximum(alpha, cord)
    sq = np.clip((3.9 - seq) * ss + 0.5, 0, 1) * (~inner)
    alpha = np.maximum(alpha, sq)
    hgt = np.where(inner & ~hole, 0.55 * stitch, mesh * 0.35) + 1.4 * np.sqrt(np.clip(1 - (cord_d / 2.4) ** 2, 0, 1)) * (cord > 0)
    hgt = hgt + 0.6 * sq
    down = lambda a: cv2.resize(a.astype(f32), (T, T), interpolation=cv2.INTER_AREA)
    phase = ((sid * 0.6180339 + (bx * 0.013 + by * 0.029)) % 1.0)[::ss, ::ss]
    return down(alpha), cv2.GaussianBlur(down(hgt), (0, 0), 0.6), down(sq), phase.astype(f32)


class Lace:
    """Praise 3: Nigerian lace, champagne gold over an emerald lining, its sequins flashing in waves on the beat while the
    cloth breathes and folds."""
    title = "Delta Praise 3 - Lace and sequins, emerald"
    frames = 480
    T = 200

    def setup(self):
        self.alpha, hgt, self.seq, self.phase = lace_tile(self.T)
        gy, gx = np.gradient(hgt)
        self.gx, self.gy = gx.astype(f32), gy.astype(f32)
        self.hg = grid(W // 2, H // 2)
        rng = np.random.default_rng(321)
        self.comps = []
        for lam, ang, cyc, A in ((520, 0.35, 1, 16), (340, -0.5, -1, 10), (230, 1.2, 1, 6), (760, 2.6, 1, 12)):
            k = TAU / lam
            self.comps.append((A / 2, k * 2 * math.cos(ang), k * 2 * math.sin(ang), cyc, rng.uniform(0, TAU)))
        X, Y = grid()
        self.vig = (1 - 0.35 * sstep(0.2, 1.2, ((X - W / 2) / (W * 0.6)) ** 2 + ((Y - H / 2) / H) ** 2)).astype(f32)

    def frame(self, t):
        X, Y = grid()
        e = env(t)
        Xh, Yh = self.hg
        h = np.zeros_like(Xh)
        hx = np.zeros_like(Xh)
        hy = np.zeros_like(Xh)
        breathe = 1 + 0.35 * e
        for A, kx, ky, cyc, ph in self.comps:
            arg = kx * Xh + ky * Yh + f32(TAU * cyc * t + ph)
            s_, c_ = np.sin(arg), np.cos(arg)
            h += A * breathe * s_
            hx += A * breathe * kx * c_ / 2
            hy += A * breathe * ky * c_ / 2
        up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
        h, hx, hy = up(h), up(hx), up(hy)
        T = self.T
        mx = np.mod(X + 0.9 * h, T).astype(f32)
        my = np.mod(Y + 0.4 * h, T).astype(f32)
        rm = lambda a, i=cv2.INTER_LINEAR: cv2.remap(a, mx, my, i, borderMode=cv2.BORDER_WRAP)
        al, gx, gy, sq = rm(self.alpha), rm(self.gx), rm(self.gy), rm(self.seq)
        ph = rm(self.phase, cv2.INTER_NEAREST)
        Lt = (-0.5 + 0.35 * math.sin(TAU * t), -0.6, 0.62)
        nx, ny, nz = normal(hx, hy)
        dif, sp = light(nx, ny, nz, Lt, 14)
        _, sp2 = light(nx, ny, nz, Lt, 60)
        lining = (C(0.012, 0.20, 0.11) * (0.18 + 1.05 * dif)[..., None] + (sp * 0.35)[..., None] * C(0.25, 0.85, 0.55)
                  + (sp2 * 0.35)[..., None] * C(0.7, 1.0, 0.85))
        lx, ly, lz = normal(hx + 0.9 * gx, hy + 0.9 * gy)
        ldif, lsp = light(lx, ly, lz, Lt, 26)
        lace = C(0.93, 0.77, 0.48) * (0.22 + 0.9 * ldif)[..., None] + (lsp * 0.75)[..., None] * C(1.0, 0.92, 0.75)
        # lace casts a little shadow on the lining just below it
        sh = cv2.GaussianBlur(np.roll(al, (3, 2), (0, 1)), (0, 0), 2.0)
        lining = lining * (1 - 0.45 * sh)[..., None]
        img = lining * (1 - al[..., None]) + lace * al[..., None]
        # the sequins flash in four groups, one after another on the beat
        tile = (np.floor((X + 0.9 * h) / T) * 0.731 + np.floor((Y + 0.4 * h) / T) * 0.419) % 1.0
        grp = np.floor(((ph + tile) % 1.0) * 4)
        flash = np.exp(-6.0 * np.mod(t * 16 - grp, 4.0))
        img += (sq * (0.25 * ldif + 2.6 * flash))[..., None] * C(1.0, 0.93, 0.72)
        sweep = np.exp(-((X - (-500 + (W + 1000) * ((t * 8) % 1))) / 420) ** 2) * 0.18
        img *= (self.vig * (0.95 + 0.10 * e) + sweep)[..., None]
        return bloom(img, 0.85, 0.45, 18)


class Waterfront:
    """Praise 4: a Delta waterfront at night: wooden houses on stilts over the river with lit windows and open doors,
    strings of coloured bulbs along the eaves and across the top of the frame chasing on the beat, the far shore's
    lights, and every light drawn long across the moving water."""
    title = "Delta Praise 4 - Waterfront at night, stilt houses"
    frames = 480
    YH = 430      # the far shore
    YS = 655      # where the stilts stand in the water
    COLS = ((1.0, 0.30, 0.25), (1.0, 0.80, 0.30), (0.35, 0.95, 0.50), (0.45, 0.65, 1.0), (1.0, 0.96, 0.88),
            (0.95, 0.45, 0.90))

    def setup(self):
        X, Y = grid()
        y01 = Y / H
        rng = np.random.default_rng(401)
        blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
        sky = gradient([(0.0, (0.012, 0.02, 0.075)), (0.40, (0.04, 0.055, 0.16)), (0.50, (0.12, 0.08, 0.20)),
                        (self.YH / H, (0.30, 0.14, 0.21))], y01)
        st = np.zeros((H, W), f32)
        for _ in range(170):
            sx, sy = int(rng.uniform(0, W)), int(rng.uniform(0, self.YH - 80))
            st[sy, sx] = rng.uniform(0.3, 1.0) * (1 - sy / self.YH)
        sky += (blur(st, 0.8) * 1.4)[..., None] * C(0.85, 0.9, 1.0)
        far = Ink()
        treeline(far, self.YH, rmin=4, rmax=10, step=8, seed=402, palms=9, ph=(18, 30), ps=0.7)
        for _ in range(22):                                   # a few low buildings on the far shore
            x, w, h = rng.uniform(0, W), rng.uniform(20, 70), rng.uniform(8, 22)
            far.poly([(x, self.YH + 1), (x, self.YH - h), (x + w, self.YH - h), (x + w, self.YH + 1)])
        fm = far.get()[..., None]
        base = sky * (1 - fm) + C(0.03, 0.022, 0.05) * fm
        fl = np.zeros((H, W, 3), f32)
        prof_far = np.zeros((1, W, 3), f32)
        for _ in range(150):
            lx, ly = rng.uniform(0, W), self.YH - rng.uniform(2, 15)
            r = rng.random()
            col = C(1.0, 0.75, 0.42) if r < 0.7 else (C(0.75, 0.88, 1.0) if r < 0.9 else C(1.0, 0.40, 0.30))
            a = rng.uniform(0.3, 1.0)
            fl[int(ly), int(lx)] += col * a
            prof_far[0, int(lx)] += col * a
        self.far_lights = (blur(fl, 0.8) * 6 + blur(fl, 5) * 10).astype(f32)
        self.prof_far = blur(prof_far, 1.2)
        self.base = base.astype(f32)
        # the river: the sky upside down and dark
        yi = np.clip(2 * self.YH - Y.astype(np.int32), 0, H - 1)
        self.mirror = (base[yi, X.astype(np.int32)] * 0.32).astype(f32)
        # the stilt houses, left and right, with a boardwalk; windows, doors, bulbs along the eaves
        hs, rim, win = Ink(), Ink(), Ink(ch=3)
        prof_near = np.zeros((1, W, 3), f32)
        eaves = []
        for (x0, x1) in ((-40, 900), (1660, W + 40)):
            x = x0 + rng.uniform(0, 30)
            while x < x1 - 60:
                w, hw = rng.uniform(170, 250), rng.uniform(85, 120)
                deck = self.YS - rng.uniform(52, 68)
                for px in np.arange(x + 4, x + w, 30):
                    hs.line((px, deck), (px + rng.uniform(-2, 2), self.YS + 4), 5)
                hs.poly([(x - 18, deck - 6), (x + w + 18, deck - 6), (x + w + 18, deck + 4), (x - 18, deck + 4)])
                hs.poly([(x, deck), (x, deck - hw), (x + w, deck - hw), (x + w, deck)])
                peak, rx, ov = rng.uniform(26, 42), x + w * rng.uniform(0.4, 0.6), 16
                roof = [(x - ov, deck - hw + 6), (rx, deck - hw - peak), (x + w + ov, deck - hw + 6)]
                hs.poly(roof)
                rim.path(roof, 2.2)
                slots = max(2, int(w // 62))
                door = int(rng.integers(0, slots))
                for k in range(slots):
                    cx = x + (k + 0.5) * w / slots
                    if k == door:
                        x_, y_, ww, hh = cx - 14, deck - 56, 28, 56
                        lit = rng.random() < 0.6
                        col, a = (1.0, 0.62, 0.30), (rng.uniform(0.45, 0.7) if lit else 0.0)
                    else:
                        x_, y_, ww, hh = cx - 12, deck - hw * 0.62 - 14, 24, 28
                        r = rng.random()
                        col = (1.0, 0.70, 0.34) if r < 0.75 else (0.55, 0.72, 1.0)
                        a = rng.uniform(0.6, 1.0) if r < 0.92 else 0.0
                    if a > 0:
                        win.poly([(x_, y_), (x_ + ww, y_), (x_ + ww, y_ + hh), (x_, y_ + hh)], tuple(int(255 * c * a) for c in col))
                        prof_near[0, max(0, int(x_)):max(0, int(x_ + ww))] += C(*col) * a * 0.9
                for (p0, p1) in ((roof[0], roof[1]), (roof[1], roof[2])):     # bulbs along the eaves
                    nb = max(2, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 22))
                    for j in range(nb):
                        f = j / nb
                        eaves.append((p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f + 4))
                x += w + rng.uniform(40, 80)
        hm = hs.get()
        self.hmask = hm[..., None]
        self.win = win.get()
        spill = blur(self.win, 14) * 1.6
        self.housecol = (C(0.022, 0.018, 0.03) + spill * hm[..., None] + rim.get()[..., None] * C(0.20, 0.13, 0.24)).astype(f32)
        # two strings of bulbs across the top of the frame
        wire = Ink()
        tops = []
        for (y0, y1, sag) in ((16, 30, 150), (62, 50, 150)):
            xs = np.linspace(-60, W + 60, 400)
            u = (xs - xs[0]) / (xs[-1] - xs[0])
            ys = y0 + (y1 - y0) * u + sag * 4 * u * (1 - u)
            wire.path(list(zip(xs, ys)), 1.6)
            cum = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))])
            for s_ in np.arange(14, cum[-1], 40):
                tops.append((float(np.interp(s_, cum, xs)), float(np.interp(s_, cum, ys)) + 5))
        self.wire = wire.get()[..., None]
        self.G, self.P = [], []
        allb = [(x, y, 2.4) for (x, y) in eaves] + [(x, y, 3.2) for (x, y) in tops]
        for g in range(4):
            core = Ink(ch=3)
            prof = np.zeros((1, W, 3), f32)
            for j, (bx, by, r) in enumerate(allb):
                if j % 4 != g:
                    continue
                col = self.COLS[(j // 4) % len(self.COLS)]
                core.disc((bx, by), r, tuple(int(255 * c) for c in col))
                if r < 3 and 0 <= int(bx) < W:
                    prof[0, int(bx)] += C(*col) * 1.4
            c = core.get()
            self.G.append((c + blur(c, 4) * 3 + blur(c, 18) * 7).astype(f32))
            self.P.append(blur(prof, 2.5))
        self.prof_win = blur(prof_near, 2.0)
        below = Y > self.YH
        self.below = below[..., None]
        self.fall_far = (np.exp(-np.maximum(Y - self.YH, 0) / 120) * below).astype(f32)[..., None]
        self.fall_near = (np.exp(-np.maximum(Y - self.YS, 0) / 170) * (Y > self.YS)).astype(f32)[..., None]
        self.wob = ((1.5 + 0.06 * np.maximum(Y - self.YH, 0)) * below).astype(f32)
        self.wph = (2.5 * pnoise(H, W, 25, 403)).astype(f32)
        self.rip = pnoise(H, W, 1.4, 404, sx=12, sy=1)
        self.zero = np.zeros((H, W), f32)

    def frame(self, t):
        X, Y = grid()
        e = env(t)
        b = [0.35 + 0.65 * math.exp(-4.0 * ((t * 16 - g) % 4)) for g in range(4)]       # the bulbs chase, a group a beat
        img = self.base.copy()
        img += self.far_lights * (0.92 + 0.08 * math.sin(TAU * 4 * t))
        mx = (X + self.wob * np.sin(0.5 * Y + self.wph + TAU * 2 * t)).astype(f32)
        water = cv2.remap(self.mirror, mx, Y, cv2.INTER_LINEAR)
        dash = np.clip(0.30 + 0.85 * drift(self.rip, t, 160, axis=0), 0, 1.6)[..., None]
        far = cv2.remap(self.prof_far, mx, self.zero, cv2.INTER_LINEAR)
        prof = (self.prof_win + sum(bg * P for bg, P in zip(b, self.P))).astype(f32)
        near = cv2.remap(prof, (X + 1.5 * (mx - X)).astype(f32), self.zero, cv2.INTER_LINEAR)
        water += (far * self.fall_far * 1.8 + near * self.fall_near * (1.2 + 0.2 * e)) * dash
        img = np.where(self.below, water, img)
        img = img * (1 - 0.8 * self.wire) + C(0.01, 0.01, 0.02) * 0.8 * self.wire
        img = img * (1 - self.hmask) + self.housecol * self.hmask
        img += self.win
        for bg, G in zip(b, self.G):
            img += G * bg
        return bloom(img, 0.6, 0.5, 20)


class Injiri:
    """Praise 5: injiri, the red madras check of the Ijaw and Kalabari, hanging in deep folds; a wave snaps through the
    cloth every two beats and the light runs over it."""
    title = "Delta Praise 5 - Injiri madras, red check"
    frames = 480
    STRIPES = ((70, (0.62, 0.035, 0.05)), (14, (0.035, 0.05, 0.22)), (5, (0.92, 0.90, 0.84)), (14, (0.035, 0.05, 0.22)),
               (38, (0.62, 0.035, 0.05)), (5, (0.95, 0.72, 0.10)), (38, (0.62, 0.035, 0.05)), (12, (0.03, 0.28, 0.13)),
               (4, (0.92, 0.90, 0.84)), (12, (0.03, 0.28, 0.13)), (40, (0.62, 0.035, 0.05)))
    ANG = math.radians(9)

    def setup(self):
        seq = []
        for wdt, col in self.STRIPES:
            seq += [col] * (wdt * 2)
        P = len(seq)
        cols = np.array(seq, f32)
        i = np.arange(P)
        I, J = np.meshgrid(i, i)
        warp, weft = cols[I], cols[J]
        twill = (((I // 3) + (J // 3)) % 4) < 2
        tex = np.where(twill[..., None], warp, weft)
        rng = np.random.default_rng(501)
        tex *= (0.92 + 0.08 * rng.random((P, P), dtype=f32))[..., None]
        self.tex = cv2.GaussianBlur(tex.astype(f32), (0, 0), 0.9)
        self.P = P
        self.hg = grid(W // 2, H // 2)
        X, Y = grid()
        self.vig = (1 - 0.30 * sstep(0.2, 1.2, ((X - W / 2) / (W * 0.6)) ** 2 + ((Y - H / 2) / H) ** 2)).astype(f32)

    def frame(self, t):
        X, Y = grid()
        e = env(t)
        Xh, Yh = self.hg
        xf = Xh * 2
        ph = (t * 8) % 1.0
        h = np.zeros_like(Xh)
        hx = np.zeros_like(Xh)
        for lam, A, cyc, p0 in ((300, 26, 1, 0.3), (170, 11, -1, 1.7), (620, 20, 1, 4.0)):
            k = TAU / lam
            arg = k * (xf + 0.12 * Yh * 2) + f32(TAU * cyc * t + p0)
            h += A * np.sin(arg)
            hx += A * k * np.cos(arg)
        c0 = -500 + (W + 1000) * ph                      # the wave that runs through the cloth every two beats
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
        P = self.P
        mx = np.mod(uu * 2, P).astype(f32)
        my = np.mod(vv * 2, P).astype(f32)
        col = cv2.remap(self.tex, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        nx, ny, nz = normal(hx, np.zeros_like(hx), 1.0)
        dif, sp = light(nx, ny, nz, (-0.55, -0.45, 0.70), 18)
        ao = 0.80 + 0.20 * np.clip(h / 40 + 0.5, 0, 1)
        img = col * (0.22 + 0.95 * dif * ao)[..., None] + (sp * 0.22)[..., None] * C(1.0, 0.92, 0.85)
        sweep = np.exp(-((X - c0) / 380) ** 2) * 0.22 * math.exp(-1.2 * ph)
        img *= (self.vig * (0.96 + 0.08 * e) + sweep)[..., None]
        return bloom(img, 0.85, 0.35, 18)


# =========================================================================================================== WORSHIP
class Mangrove:
    """Worship 1: a mangrove creek at dusk: still dark water between banks of mangroves standing on their roots, the
    last light low down the creek, the first stars; mist drifting low over the water, a lone fisherman resting in his
    canoe. Dark, like the other worship loops (the user asked for that, 9 Dec)."""
    title = "Delta Worship 1 - Mangrove creek, dusk"
    frames = 960
    YH = 400
    XE = 880          # how far each bank reaches in from its edge of the frame

    def setup(self):
        X, Y = grid()
        y01 = Y / H
        rng = np.random.default_rng(601)
        sky = gradient([(0.0, (0.015, 0.02, 0.07)), (0.25, (0.05, 0.06, 0.15)), (0.42, (0.17, 0.11, 0.22)),
                        (self.YH / H, (0.46, 0.24, 0.24))], y01)
        st = np.zeros((H, W), f32)
        for _ in range(150):
            sx_, sy_ = int(rng.uniform(0, W)), int(rng.uniform(0, 230))
            st[sy_, sx_] = rng.uniform(0.25, 0.9) * (1 - sy_ / 260)
        sky += (cv2.GaussianBlur(st, (0, 0), 0.8) * 1.4)[..., None] * C(0.85, 0.9, 1.0)
        sx, sy = W * 0.5, self.YH + 30
        ds = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2)
        self.ds, self.ang = ds, np.arctan2(Y - sy, X - sx)
        self.glow = (np.exp(-(ds / 260) ** 2) * 0.20 + np.exp(-(ds / 900) ** 2) * 0.08).astype(f32)
        far = Ink()
        treeline(far, self.YH, rmin=5, rmax=12, step=9, seed=602, palms=8, ph=(22, 36), ps=0.8)
        scene = sky * (1 - far.get()[..., None]) + C(0.16, 0.10, 0.15) * far.get()[..., None]
        mist_c, dark_c = C(0.15, 0.11, 0.18), C(0.010, 0.012, 0.020)
        xs = np.arange(W, dtype=f32)
        fx = np.clip(1 - np.minimum(xs, W - 1 - xs) / self.XE, 0, 1)        # 0 down the creek, 1 at the frame edges
        wl = self.YH + 2 + 250 * fx ** 1.5                                   # each bank's waterline comes towards us
        canopy, under, roots = Ink(), Ink(), Ink()
        for side in (-1, 1):
            top, bot = [], []
            d = 0.0
            ph1, ph2 = rng.uniform(0, TAU, 2)
            while d <= self.XE + 10:
                f = max(0.0, 1 - d / self.XE)
                x = d if side < 0 else W - 1 - d
                w_ = self.YH + 2 + 250 * f ** 1.5
                cb = w_ - (6 + 80 * f ** 1.2)                                # the canopy's lower edge, over the roots
                tall = 0.5 + 0.3 * math.sin(d / 97 + ph1) + 0.2 * math.sin(d / 41 + ph2)    # some stands taller
                yt = self.YH - 14 - (210 + 150 * tall) * f ** 1.2
                r = (12 + 95 * f) * rng.uniform(0.6, 1.4)
                canopy.disc((x, yt + r * rng.uniform(0.4, 0.9)), r)          # crowns along the top
                rr = (4 + 26 * f) * rng.uniform(0.6, 1.3)
                canopy.disc((x, cb - rr * 0.3), rr)                          # and hanging along the bottom edge
                top.append((x, yt + r * 0.8))
                bot.append((x, cb))
                band = 6 + 80 * f ** 1.2
                for _ in range(4):                                           # prop roots arching into the water
                    x0 = x + rng.uniform(-10, 10) * (0.3 + f)
                    y0 = cb + rng.uniform(-0.1, 0.35) * band
                    dx = rng.choice([-1, 1]) * rng.uniform(0.05, 0.25) * band
                    cx_, cy_ = x0 + 0.8 * dx, y0 + 0.5 * (w_ + 2 - y0)          # a gentle bow down into the water
                    pts = [((1 - q) ** 2 * x0 + 2 * (1 - q) * q * cx_ + q * q * (x0 + dx),
                            (1 - q) ** 2 * y0 + 2 * (1 - q) * q * cy_ + q * q * (w_ + 2)) for q in np.linspace(0, 1, 10)]
                    roots.path(pts, 1.0 + 4.0 * f * rng.uniform(0.6, 1.2))
                d += 6 + 26 * f
            canopy.poly(top + bot[::-1])
            under.poly(bot + [(x, self.YH + 3 + 250 * max(0.0, 1 - min(x, W - 1 - x) / self.XE) ** 1.5) for x, _ in bot[::-1]])
        ccol = lerp(mist_c, dark_c, (fx ** 0.7)[None, :, None])
        for ink, col in ((canopy, ccol), (under, lerp(ccol, mist_c * 1.2, 0.16)), (roots, ccol * 0.8)):
            m = ink.get()[..., None]
            scene = scene * (1 - m) + col * m
        # a fisherman resting in his canoe, out on the water
        boat = Ink()
        bx, by, s = 1215.0, self.YH + 40, 0.42
        boat.poly([(bx - 120 * s, by - 10 * s), (bx + 130 * s, by - 13 * s), (bx + 112 * s, by + 3 * s), (bx - 105 * s, by + 3 * s)])
        boat.line((bx - 20 * s, by - 10 * s), (bx - 14 * s, by - 52 * s), 14 * s)
        boat.disc((bx - 12 * s, by - 62 * s), 8 * s)
        boat.line((bx - 10 * s, by - 44 * s), (bx + 60 * s, by + 4 * s), 3 * s)
        self.boat = boat.get()
        self.scene = scene.astype(f32)
        self.water = (Y > wl[None, :])[..., None]
        self.my = (2 * wl[None, :] - Y).astype(f32)
        self.wob = (0.8 + 0.010 * np.maximum(Y - wl[None, :], 0)).astype(f32)
        self.wph = (2.0 * pnoise(H, W, 30, 603)).astype(f32)
        self.mist = (0.6 * pnoise(H, W, 16, 604, sx=6, sy=1) + 0.5 * pnoise(H, W, 40, 605, sx=4, sy=1)).astype(f32)
        self.mb = ((np.exp(-((Y - self.YH - 10) / 60) ** 2) * 0.9 + 0.4 * np.exp(-((Y - 520) / 110) ** 2))
                   * (1 - 0.95 * fx[None, :])).astype(f32)                 # mist down the creek, not on the near trees
        self.dark = (C(0.62, 0.66, 0.78) * (1 - 0.35 * np.clip((Y - wl[None, :]) / 300, 0, 1))[..., None]).astype(f32)

    def frame(self, t):
        X, Y = grid()
        br = 0.93 + 0.07 * math.sin(TAU * t)
        scene = self.scene.copy()
        rays = (0.5 + 0.5 * np.cos(9 * self.ang + TAU * t)) ** 6 * np.exp(-self.ds / 650) * (Y < self.YH + 30)
        scene += (self.glow * br + rays * 0.02)[..., None] * C(1.0, 0.62, 0.42)
        boat = np.roll(self.boat, int(round(1.5 * math.sin(TAU * 2 * t))), 0)[..., None]
        scene = scene * (1 - boat) + C(0.06, 0.045, 0.08) * boat
        mx = (X + self.wob * np.sin(0.30 * Y + self.wph - TAU * t)).astype(f32)
        refl = cv2.remap(scene, mx, self.my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * self.dark
        img = np.where(self.water, refl, scene)
        m = np.clip(self.mb * (0.45 + 0.35 * drift(self.mist, t, 260)), 0, 1) * 0.26
        img += (C(0.30, 0.22, 0.30) - img) * m[..., None]
        return bloom(img, 0.85, 0.30, 30)


class RiverLight:
    """Worship 2: a wide Delta river in the evening: slow, soft swells in dark water, the low sun hidden in haze and
    its last light lying gently on the water; the first stars. Dark, like the other worship loops (9 Dec)."""
    title = "Delta Worship 2 - River light, evening calm"
    frames = 960
    YH = 175
    SUN = (W * 0.68, 153.0)
    F = 900.0

    def setup(self):
        X, Y = grid()
        y01 = Y / H
        rng = np.random.default_rng(701)
        sky = gradient([(0.0, (0.02, 0.02, 0.08)), (0.10, (0.09, 0.055, 0.17)), (self.YH / H, (0.50, 0.25, 0.22))], y01)
        st = np.zeros((H, W), f32)
        for _ in range(110):
            sx_, sy_ = int(rng.uniform(0, W)), int(rng.uniform(0, 110))
            st[sy_, sx_] = rng.uniform(0.25, 0.85) * (1 - sy_ / 130)
        sky += (cv2.GaussianBlur(st, (0, 0), 0.8) * 1.4)[..., None] * C(0.85, 0.9, 1.0)
        sx, sy = self.SUN
        ds = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2)
        sky += (np.exp(-(ds / 90) ** 2) * 0.42 + np.exp(-(ds / 520) ** 2) * 0.16)[..., None] * C(1.0, 0.60, 0.38)
        shore = Ink()
        treeline(shore, self.YH, rmin=3, rmax=8, step=8, seed=702, palms=9, ph=(12, 22), ps=0.6)
        sm = shore.get()
        self.sky = (sky * (1 - sm[..., None]) + C(0.09, 0.05, 0.08) * sm[..., None]).astype(f32)
        w, h = W // 2, H // 2
        Xh, Yh = grid(w, h)
        yy = Yh * 2 + 1
        self.wmask = yy > self.YH + 1
        dz = np.maximum(yy - self.YH, 0.5)
        self.z = (self.F / dz).astype(f32)
        self.xw = ((Xh * 2 - W / 2) * self.z / self.F).astype(f32)
        self.comps = []
        for lam, ang, a, cyc in ((7.0, 0.20, 0.050, 1), (4.3, -0.35, 0.032, 1), (2.7, 0.62, 0.018, 2), (11.0, -0.08, 0.060, 1),
                                 (1.7, 1.1, 0.008, 2), (1.3, -0.9, 0.006, 3)):
            k = TAU / lam
            self.comps.append((a, k * math.sin(ang), k * math.cos(ang), cyc, rng.uniform(0, TAU)))
        d = np.stack([self.xw, -np.ones_like(self.xw), self.z], -1)
        self.d = (d / np.linalg.norm(d, axis=-1, keepdims=True)).astype(f32)
        s = np.array([(sx - W / 2) / self.F, (self.YH - sy) / self.F, 1.0], f32)
        self.sdir = s / np.linalg.norm(s)
        self.fade = np.clip((yy - self.YH) / 30, 0, 1).astype(f32)

    def frame(self, t):
        hx = np.zeros_like(self.xw)
        hz = np.zeros_like(self.xw)
        for a, kx, kz, cyc, ph in self.comps:
            arg = kx * self.xw + kz * self.z - f32(TAU * cyc * t) + f32(ph)
            c_ = np.cos(arg)
            hx += a * kx * c_
            hz += a * kz * c_
        n = np.stack([-hx, np.ones_like(hx), -hz], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        d = self.d
        dn = np.sum(d * n, -1, keepdims=True)
        r = d - 2 * dn * n
        el = np.clip(r[..., 1], 0, 1)
        skyc = lerp(C(0.58, 0.32, 0.25), C(0.07, 0.05, 0.13), np.clip(el * 5, 0, 1)[..., None])
        fres = 0.03 + 0.97 * (1 - np.clip(-dn[..., 0], 0, 1)) ** 5
        sun = np.clip(np.sum(r * self.sdir, -1), 0, 1)
        glit = sun ** 900 * 2.2 + sun ** 120 * 0.40 + sun ** 25 * 0.08
        deep = C(0.012, 0.016, 0.03)
        col = deep * (1 - fres[..., None]) + skyc * fres[..., None] + glit[..., None] * C(1.0, 0.70, 0.45)
        col *= self.fade[..., None] * 0.92 + 0.08
        water = cv2.resize(col.astype(f32), (W, H), interpolation=cv2.INTER_CUBIC)
        wm = cv2.resize(self.wmask.astype(f32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        img = self.sky * (1 - wm) + water * wm
        return bloom(img, 0.85, 0.35, 26)


class Raffia:
    """Worship 3: raffia palms on a riverbank at twilight: great fronds swaying very slowly against a deepening sky and
    mirrored in the still water, fireflies drifting, the first stars."""
    title = "Delta Worship 3 - Raffia palms, twilight"
    frames = 960
    YB = 600          # the riverbank
    # crown x, crown y, fronds, frond length, first angle, last angle, phase, trunk width, lean
    PALMS = ((170, 300, 15, 430, -25, 205, 0.0, 30, -26), (590, 390, 13, 345, -20, 200, 0.4, 24, 18),
             (1990, 400, 12, 335, -20, 200, 0.7, 24, -16), (2400, 315, 15, 420, -25, 205, 0.2, 30, 24))

    def setup(self):
        X, Y = grid()
        y01 = Y / H
        rng = np.random.default_rng(801)
        self.sky = gradient([(0.0, (0.02, 0.025, 0.10)), (0.40, (0.13, 0.09, 0.27)), (0.66, (0.48, 0.24, 0.37)),
                             (self.YB / H, (0.90, 0.50, 0.35))], y01).astype(f32)
        self.stars = [(rng.uniform(0, W), rng.uniform(0, H * 0.5), 0.0, rng.random()) for _ in range(170)]
        self.stars = [(x, y, rng.uniform(0.25, 0.9) * (1 - y / (H * 0.55)), ph) for (x, y, _a, ph) in self.stars]
        bank = Ink()
        treeline(bank, self.YB, rmin=8, rmax=24, step=14, seed=802, palms=7, ph=(40, 64), ps=1.1)
        for (cx, cy, n, L, a0, a1, ph, tw, lean) in self.PALMS:          # trunks: tapered, gently bowed
            bx = cx + lean
            left, right = [], []
            for q in np.linspace(0, 1, 16):                              # q = 0 at the ground, 1 at the crown
                x = bx + (cx - bx) * q + 10 * math.sin(math.pi * q) * (1 if lean > 0 else -1)
                y = self.YB + 6 + (cy + 12 - self.YB - 6) * q
                w = tw * (1 - 0.38 * q) * (1 + 0.35 * max(0.0, 0.12 - q) / 0.12)
                left.append((x - w / 2, y))
                right.append((x + w / 2, y))
            bank.poly(left + right[::-1])
            bank.disc((cx, cy + 8), tw * 0.55)
        self.bank = bank.get()
        self.flies = [(rng.uniform(100, W - 100), rng.uniform(420, 590), rng.random(), rng.random(), rng.uniform(0.5, 1.0))
                      for _ in range(26)]
        self.leaf = rng.uniform(0.85, 1.15, 400)
        self.below = (Y > self.YB + 2)[..., None]
        self.my = (2 * (self.YB + 2) - Y).astype(f32)
        self.wob = (0.6 + 0.012 * np.maximum(Y - self.YB, 0)).astype(f32)
        self.wph = (2.0 * pnoise(H, W, 30, 803)).astype(f32)
        self.tint = (C(0.62, 0.62, 0.74) * (1 - 0.35 * np.clip((Y - self.YB) / 170, 0, 1))[..., None]).astype(f32)

    def fronds(self, ink, t):
        for (cx, cy, n, L, a0, a1, ph, tw, lean) in self.PALMS:
            for i in range(n):
                f = i / (n - 1)
                base = math.radians(a0 + (a1 - a0) * f)
                sway = math.radians(3.2) * math.sin(TAU * t + ph * TAU + f * 2.0) + math.radians(1.2) * math.sin(TAU * 2 * t + f * 5)
                ang = base + sway
                Lf = L * (0.75 + 0.25 * math.sin(math.pi * f)) * self.leaf[i]
                droop = 1.25 * (0.4 + 0.6 * abs(math.cos(base)))
                sgn = 1 if math.cos(ang) >= 0 else -1
                pts = []
                x, y = cx, cy
                for k in range(31):
                    q = k / 30
                    a = ang - droop * q ** 1.6 * sgn
                    if k:
                        x += math.cos(a) * Lf / 30
                        y -= math.sin(a) * Lf / 30
                    pts.append((x, y, a, q))
                for k in range(30):                                           # the stem, thinning to the tip
                    ink.line(pts[k][:2], pts[k + 1][:2], 5.0 * (1 - 0.75 * pts[k][3]))
                for (x, y, a, q) in pts[2:]:
                    ll = 72 * (1 - 0.6 * q) + 10
                    flut = 0.10 * math.sin(TAU * (3 * t + q * 2 + i * 0.37))
                    for side in (-1, 1):                                      # leaflets go out, then hang
                        la = a + side * (1.0 - 0.3 * q) + flut
                        mx_, my_ = x + math.cos(la) * ll * 0.5, y - math.sin(la) * ll * 0.5 + ll * 0.05
                        ex, ey = mx_ + math.cos(la) * ll * 0.42, my_ - math.sin(la) * ll * 0.42 + ll * 0.36
                        ink.path([(x, y), (mx_, my_), (ex, ey)], 2.0 * (1 - 0.4 * q))

    def frame(self, t):
        X, Y = grid()
        img = self.sky.copy()
        for (sx, sy, a, ph) in self.stars:
            tw = a * (0.65 + 0.35 * math.sin(TAU * (2 * t + ph)))
            xi, yi = int(sx), int(sy)
            img[yi, xi] += tw * C(0.9, 0.92, 1.0)
            if xi + 1 < W:
                img[yi, xi + 1] += tw * 0.35 * C(0.9, 0.92, 1.0)
        ink = Ink()
        self.fronds(ink, t)
        m = np.maximum(ink.get(), self.bank)[..., None]
        img = img * (1 - m) + C(0.015, 0.012, 0.035) * m
        mx = (X + self.wob * np.sin(0.16 * Y + self.wph - TAU * t)).astype(f32)
        refl = cv2.remap(img, mx, self.my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * self.tint
        img = np.where(self.below, refl, img)
        for (fx, fy, ph, ph2, a) in self.flies:
            x = fx + 60 * math.sin(TAU * (t + ph))
            y = fy + 22 * math.sin(TAU * (2 * t + ph2))
            blink = (0.5 + 0.5 * math.sin(TAU * (3 * t + ph * 2))) ** 3 * a
            for (yy, k) in ((y, 1.0), (2 * (self.YB + 2) - y, 0.45)):         # the fly and its reflection
                sl, u, v, dx, dy = local(x, yy, 1.0, 0.0, 16)
                if u.size:
                    g = np.exp(-(dx * dx + dy * dy) / 5.0) * 1.1 + np.exp(-(dx * dx + dy * dy) / 60.0) * 0.18
                    img[sl] += (g * blink * k)[..., None] * C(1.0, 0.85, 0.40)
        return bloom(img, 0.6, 0.45, 16)


class Lanterns:
    """Worship 4: fishermen's canoes resting on still water at night, each with a lantern glowing at the bow, its light
    lying long on the water; soft rings spreading from the hulls, mist, the far shore's few lights."""
    title = "Delta Worship 4 - Lantern canoes, still night"
    frames = 960
    YH = 372
    # x, waterline, scale, phase, facing
    BOATS = ((470, 622, 1.15, 0.00, 1), (1060, 466, 0.56, 0.35, -1), (1690, 518, 0.76, 0.62, 1), (2180, 672, 1.35, 0.85, -1))
    LAMP = C(1.0, 0.64, 0.28)

    def setup(self):
        X, Y = grid()
        y01 = Y / H
        rng = np.random.default_rng(901)
        blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
        sky = gradient([(0.0, (0.010, 0.016, 0.060)), (0.30, (0.04, 0.06, 0.15)), (self.YH / H, (0.17, 0.19, 0.31))], y01)
        st = np.zeros((H, W), f32)
        for _ in range(240):
            sx, sy = int(rng.uniform(0, W)), int(rng.uniform(0, self.YH - 40))
            st[sy, sx] = rng.uniform(0.25, 1.0) * (1 - sy / self.YH)
        sky += (blur(st, 0.8) * 1.5)[..., None] * C(0.85, 0.9, 1.0)
        self.cl = (sstep(0.3, 1.6, pnoise(H, W, 26, 902, sx=6, sy=1)) * np.exp(-((y01 - 0.18) / 0.14) ** 2)
                   * (0.35 + 0.65 * X / W)).astype(f32)
        far = Ink()
        treeline(far, self.YH, rmin=4, rmax=12, step=9, seed=903, palms=11, ph=(22, 36), ps=0.8)
        fm = far.get()[..., None]
        scene = sky * (1 - fm) + C(0.02, 0.025, 0.05) * fm
        fl = np.zeros((H, W, 3), f32)
        prof = np.zeros((1, W, 3), f32)
        for _ in range(16):                                         # a few lights in the far village
            lx, ly = rng.uniform(0, W), self.YH - rng.uniform(3, 10)
            a = rng.uniform(0.4, 1.0)
            fl[int(ly), int(lx)] += self.LAMP * a
            prof[0, int(lx)] += self.LAMP * a
        scene += blur(fl, 0.8) * 6 + blur(fl, 6) * 14
        self.scene = scene.astype(f32)
        below = Y > self.YH
        yi = np.clip(2 * self.YH - Y.astype(np.int32), 0, H - 1)
        self.mirror = (scene[yi, X.astype(np.int32)] * C(0.55, 0.58, 0.68)).astype(f32)
        p = np.clip((Y - self.YH) / (H - self.YH), 0, 1)
        self.sheen = (np.exp(-((X - 1350) / (700 + 700 * p)) ** 2) * np.clip((Y - self.YH) / 40, 0, 1) * (0.5 + 0.5 * p)
                      * below).astype(f32)[..., None]
        self.prof = blur(prof, 1.2)
        self.below = below[..., None]
        self.fall = (np.exp(-np.maximum(Y - self.YH, 0) / 140) * below).astype(f32)[..., None]
        self.wob = ((0.8 + 0.02 * np.maximum(Y - self.YH, 0)) * below).astype(f32)
        self.wph = (2.0 * pnoise(H, W, 30, 904)).astype(f32)
        self.rip = pnoise(H, W, 1.4, 905, sx=12, sy=1)
        self.mist = (0.6 * pnoise(H, W, 18, 906, sx=6, sy=1) + 0.5 * pnoise(H, W, 44, 907, sx=4, sy=1)).astype(f32)
        self.mb = (np.exp(-((Y - self.YH - 12) / 50) ** 2) * 0.9).astype(f32)
        self.zero = np.zeros((H, W), f32)

    def boat(self, ink, x, yw, s, fc):
        L = 300 * s
        top, bot = [], []
        for k in range(25):
            u = k / 24
            up = ((u - 0.5) * 2) ** 6 * 12 * s
            top.append((x - L / 2 + u * L, yw - 9 * s - up))
            bot.append((x - L / 2 + u * L, yw + 3 * s * math.sin(math.pi * u) ** 0.5))
        ink.poly(top + bot[::-1])
        px = x - fc * 0.22 * L                                       # the fisherman, sitting at the stern
        ink.line((px, yw - 9 * s), (px + 3 * s * fc, yw - 40 * s), 13 * s)
        ink.disc((px + 4 * s * fc, yw - 50 * s), 7 * s)
        ink.line((px + 6 * s * fc, yw - 30 * s), (px + 60 * s * fc, yw + 3 * s), 3 * s)
        lx = x + fc * 0.36 * L                                       # the lantern on its pole at the bow
        ink.line((lx, yw - 9 * s), (lx, yw - 44 * s), 2.5 * s)
        ink.poly([(lx - 5 * s, yw - 62 * s), (lx + 5 * s, yw - 62 * s), (lx + 3 * s, yw - 66 * s), (lx - 3 * s, yw - 66 * s)])
        return lx, yw - 53 * s

    def frame(self, t):
        X, Y = grid()
        img = self.scene + (drift(self.cl, t, 320) * 0.10)[..., None] * C(0.45, 0.50, 0.70)
        mx = (X + self.wob * np.sin(0.35 * Y + self.wph - TAU * t)).astype(f32)
        water = cv2.remap(self.mirror, mx, Y, cv2.INTER_LINEAR)
        dash = np.clip(0.30 + 0.85 * drift(self.rip, t, 120, axis=0), 0, 1.6)[..., None]
        water += cv2.remap(self.prof, mx, self.zero, cv2.INTER_LINEAR) * self.fall * 1.6 * dash
        water += self.sheen * dash * 0.12 * C(0.45, 0.55, 0.80)
        ink = Ink()
        lamps = []
        for (x, yw, s, ph, fc) in self.BOATS:
            bob = 1.6 * s * math.sin(TAU * (2 * t + ph))
            lx, ly = self.boat(ink, x + 4 * s * math.sin(TAU * (t + ph)), yw + bob, s, fc)
            fk = 0.92 + 0.05 * math.sin(TAU * (9 * t + ph)) + 0.03 * math.sin(TAU * (23 * t + 2 * ph))
            lamps.append((lx, ly, yw + bob, s, fk))
            for k in range(3):                                          # soft rings spreading from the hull
                a = (2 * t + k / 3 + ph) % 1.0
                r = 40 * s + 260 * s * a
                sl, u, v, dx, dy = local(x, yw + 3 * s, 1.0, 0.0, r + 12 * s)
                if u.size:
                    d = np.sqrt(dx * dx + (dy / (0.11 + 0.05 * s)) ** 2)
                    ring = np.exp(-((d - r) / (3.0 * s)) ** 2) * (1 - a) ** 2 * 0.07 * (dy > 0)
                    water[sl] += ring[..., None] * C(0.45, 0.50, 0.70)
        for (lx, ly, yw, s, fk) in lamps:                                # each lantern's light, long on the water
            sl, u, v, dx, dy = local(lx, yw + 160 * s, 1.0, 0.0, 170 * s)
            if u.size:
                yy = dy + 160 * s
                streak = np.exp(-(dx / (6 + 7 * s)) ** 2) * np.exp(-np.maximum(yy, 0) / (120 * s)) * (yy > 0)
                water[sl] += (streak * fk * 0.9)[..., None] * dash[sl] * self.LAMP
                pool = np.exp(-(dx / (120 * s)) ** 2 - ((yy - 4 * s) / (16 * s)) ** 2) * 0.10 * fk
                water[sl] += pool[..., None] * self.LAMP
        img = np.where(self.below, water, img)
        m = ink.get()
        R = np.zeros_like(m)
        for (x, yw, s, ph, fc) in self.BOATS:                           # each boat upside down in the water
            y0, y1 = int(yw - 90 * s), int(yw + 3 * s)
            span = min(H - y1, y1 - y0)
            xa, xb = max(0, int(x - 200 * s)), min(W, int(x + 200 * s))
            R[y1:y1 + span, xa:xb] = np.maximum(R[y1:y1 + span, xa:xb], m[y1 - 1:y1 - 1 - span:-1, xa:xb])
        R = cv2.remap(R, mx, Y, cv2.INTER_LINEAR) * 0.75
        img = img * (1 - R[..., None]) + C(0.01, 0.012, 0.025) * R[..., None]
        img = img * (1 - m[..., None]) + C(0.012, 0.012, 0.022) * m[..., None]
        for (lx, ly, yw, s, fk) in lamps:
            sl, u, v, dx, dy = local(lx, ly, 1.0, 0.0, 280 * s)
            if u.size:
                d2 = dx * dx + dy * dy
                g = (np.exp(-d2 / (2 * (3.5 * s) ** 2)) * 1.8 + np.exp(-d2 / (2 * (34 * s) ** 2)) * 0.42
                     + np.exp(-d2 / (2 * (95 * s) ** 2)) * 0.13)
                img[sl] += (g * fk)[..., None] * self.LAMP
        mist = np.clip(self.mb * (0.45 + 0.35 * drift(self.mist, t, 240)), 0, 1) * 0.22
        img += (C(0.30, 0.33, 0.45) - img) * mist[..., None]
        return bloom(img, 0.7, 0.45, 22)


class Rain:
    """Worship 5: soft rain on a Delta creek: rings opening and fading on the water, the misty far bank mirrored and
    trembling in it, fine rain falling."""
    title = "Delta Worship 5 - Rain on the creek, soft blue"
    frames = 960
    YH = 318
    LIFE = 0.075

    def setup(self):
        X, Y = grid()
        y01 = Y / H
        rng = np.random.default_rng(951)
        sky = gradient([(0.0, (0.06, 0.09, 0.15)), (0.25, (0.15, 0.20, 0.28)), (self.YH / H, (0.34, 0.40, 0.47))], y01)
        sky += (np.exp(-(((X - W * 0.62) / 560) ** 2 + ((Y - self.YH) / 130) ** 2)) * 0.17)[..., None] * C(1.0, 0.76, 0.55)
        sky *= (0.94 + 0.06 * pnoise(H, W, 40, 952, sx=4, sy=1))[..., None]
        far = Ink()
        treeline(far, self.YH, rmin=6, rmax=16, step=10, seed=953, palms=14, ph=(34, 60))
        near = Ink()                                                 # a nearer bank coming in from the left
        rng2 = np.random.default_rng(954)
        top = []
        x = -40.0
        while x < 660:
            f = max(0.0, 1 - (x + 40) / 700)
            r = (14 + 70 * f) * rng2.uniform(0.6, 1.5)
            yt = self.YH - 14 - 170 * f
            near.disc((x, yt + r * 0.2), r)
            top.append((x, yt + r * 0.8))
            x += 12 + 30 * f
        near.poly(top + [(660, self.YH + 2), (-40, self.YH + 2)])
        for _ in range(5):
            px = rng2.uniform(40, 520)
            palm(near, px, self.YH - 4 - 170 * (1 - (px + 40) / 700), rng2.uniform(110, 170), 1.8, rng2)
        scene = sky * (1 - far.get()[..., None]) + C(0.25, 0.28, 0.34) * far.get()[..., None]
        scene = scene * (1 - near.get()[..., None]) + C(0.13, 0.15, 0.20) * near.get()[..., None]
        self.scene = scene.astype(f32)
        self.below = (Y > self.YH)[..., None]
        self.my = (2 * self.YH - Y).astype(f32)
        self.tint = (C(0.68, 0.76, 0.84) * (1 - 0.40 * np.clip((Y - self.YH) / (H - self.YH), 0, 1))[..., None]).astype(f32)
        self.wph = (2.0 * pnoise(H, W, 30, 955)).astype(f32)
        self.drops = []
        for _ in range(380):
            v = rng.random() ** 1.7                                   # more of them far away, where they are smaller
            self.drops.append((rng.uniform(0, W), self.YH + 6 + (H - self.YH - 6) * v, rng.random()))
        self.streaks = [(rng.uniform(-120, W + 40), rng.random(), int(rng.integers(5, 8)), rng.uniform(16, 34),
                         rng.uniform(0.06, 0.14)) for _ in range(260)]
        self.mist = (0.6 * pnoise(H, W, 18, 956, sx=6, sy=1) + 0.5 * pnoise(H, W, 44, 957, sx=4, sy=1)).astype(f32)
        self.mb = (np.exp(-((Y - self.YH + 10) / 70) ** 2) * 0.8).astype(f32)
        # the frond: (angle, length, droop); drips fall from points along it
        self.FR = ((196, 760, 0.55), (214, 640, 0.75), (236, 520, 0.85), (182, 600, 0.40))
        tips = []
        ink = Ink(ss=1)
        self.frond(ink, 0.0, tips)
        pick = rng.choice(len(tips), 14, replace=False)
        self.drips = [(tips[k][0], tips[k][1], int(rng.integers(1, 4)), rng.random()) for k in pick]

    def frame_frond(self, img, t):
        ink = Ink()
        self.frond(ink, t, None)
        m = ink.get()[..., None]
        img = img * (1 - m) + C(0.025, 0.035, 0.05) * m
        dr = Ink(ss=1)
        for (x, y, n, ph) in self.drips:                             # drops falling from the leaves
            tau = (n * t + ph) % 1.0
            yy = y + 2400 * tau * tau
            if yy < H + 20:
                dr.line((x, yy - 10), (x, yy), 1.6, 150)
        return img + dr.get()[..., None] * C(0.75, 0.82, 0.92)

    def frond(self, ink, t, tips):
        cx, cy = W + 50, -70
        for i, (deg, L, droop) in enumerate(self.FR):
            ang = math.radians(deg) + math.radians(1.6) * math.sin(TAU * (t + 0.2 * i))
            pts, x, y = [], cx, cy
            for k in range(31):
                q = k / 30
                a = ang + droop * q ** 1.6
                if k:
                    x += math.cos(a) * L / 30
                    y -= math.sin(a) * L / 30
                pts.append((x, y, a, q))
            for k in range(30):
                ink.line(pts[k][:2], pts[k + 1][:2], 7.0 * (1 - 0.75 * pts[k][3]))
            for (x, y, a, q) in pts[3:]:
                ll = 100 * (1 - 0.6 * q) + 14
                flut = 0.06 * math.sin(TAU * (2 * t + q * 2 + i * 0.37))
                for side in (-1, 1):
                    la = a + side * (1.0 - 0.3 * q) + flut
                    mx_, my_ = x + math.cos(la) * ll * 0.5, y - math.sin(la) * ll * 0.5 + ll * 0.05
                    ex, ey = mx_ + math.cos(la) * ll * 0.42, my_ - math.sin(la) * ll * 0.42 + ll * 0.40
                    ink.path([(x, y), (mx_, my_), (ex, ey)], 2.6 * (1 - 0.4 * q))
                    if tips is not None and 0 < ex < W and 0 < ey < H * 0.7:
                        tips.append((ex, ey))

    def frame(self, t):
        X, Y = grid()
        disp = np.zeros((H, W), f32)
        lite = np.zeros((H, W), f32)
        for (x, y, t0) in self.drops:
            a = ((t - t0) % 1.0) / self.LIFE
            if a >= 1:
                continue
            p = (y - self.YH) / (H - self.YH)
            Rm, asp, w = 14 + 95 * p, 0.16 + 0.22 * p, 1.2 + 2.6 * p
            R, amp = Rm * a ** 0.6, (1 - a) ** 2
            sl, u, v, dx, dy = local(x, y, 1.0, 0.0, Rm + 4 * w)
            if not u.size:
                continue
            d = np.sqrt(dx * dx + (dy / asp) ** 2)
            ring = (np.exp(-((d - R) / w) ** 2) - 0.6 * np.exp(-((d - R + 2.2 * w) / w) ** 2)
                    + 0.5 * np.exp(-((d - 0.55 * R) / w) ** 2)) * amp
            disp[sl] += ring * (2 + 6 * p)
            lite[sl] += ring * 0.24
            if a < 0.1:                                               # the splash
                lite[sl] += np.exp(-(dx * dx + (dy + 2 * p) ** 2) / (1 + 2 * p)) * 0.8 * (1 - a / 0.1)
        mx = (X + (0.6 + 0.01 * np.maximum(Y - self.YH, 0)) * np.sin(0.3 * Y + self.wph - TAU * t)).astype(f32)
        refl = cv2.remap(self.scene, mx, self.my + disp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * self.tint
        water = refl + lite[..., None] * C(0.85, 0.90, 1.0)
        img = np.where(self.below, water, self.scene)
        m = np.clip(self.mb * (0.45 + 0.35 * drift(self.mist, t, 260)), 0, 1) * 0.30
        img += (C(0.42, 0.45, 0.52) - img) * m[..., None]
        ink = Ink(ss=1)
        for (x0, y0, n, ln, a) in self.streaks:                      # the falling rain
            y = ((y0 + n * t) % 1.0) * (H + 80) - 40
            x = x0 + 0.10 * y
            ink.line((x, y), (x + 0.10 * ln, y + ln), 1.0, int(255 * a))
        img += ink.get()[..., None] * C(0.75, 0.80, 0.90)
        img = self.frame_frond(img, t)
        return bloom(img, 0.85, 0.30, 24)


LOOKS = {"p1": RiverOfLight, "p2": Coral, "p3": Lace, "p4": Waterfront, "p5": Injiri,
         "w1": Mangrove, "w2": RiverLight, "w3": Raffia, "w4": Lanterns, "w5": Rain}
hb.LOOKS = LOOKS      # the Hausa tool's renderer and preview do the rest (also in the worker processes)
hb.OUT = OUT


# 3.14.2: the letter pictures. While a Delta loop plays, Praise Lyrics fills the big words with a picture made from that
# same loop (as it does for the church's first four loops), so the words match the background. Each is part of the loop
# (box x0, y0, x1, y1 on the wall), lifted so the letters stay brighter than the dimmed loop behind them.
# Patterns are zoomed in (a few big shapes), so the words never get lost in a pattern as busy as the wall behind them,
# and the darkest part of each picture is lifted (the floor), so every part of a letter stays brighter than the wall.
LETTERS = {"p1": ((0, 395, 2560, 585), 0.45, 0.18), "p2": ((420, 260, 2140, 760), 0.40, 0.15),
           "p3": ((960, 288, 1600, 480), 0.55, 0.40), "p4": ((0, 0, 2560, 300), 0.36, 0.18), "p5": ((880, 264, 1680, 504), 0.50, 0.30),
           "w1": ((560, 240, 2000, 640), 0.38, 0.18), "w2": ((1150, 170, 2350, 530), 0.45, 0.30), "w3": ((900, 60, 1620, 276), 0.42, 0.15),
           "w4": ((200, 380, 2400, 760), 0.36, 0.20), "w5": ((0, 120, 1800, 660), 0.42, 0.18)}


def letter_picture(key, t=0.31):
    """The 1600 x 480 letter picture of one loop (RGB bytes), and its two colours: the bar (dark) and the light."""
    look = LOOKS[key]()
    look.setup()
    img = hb.finish(look.frame(t)).astype(f32) / 255
    (x0, y0, x1, y1), mean, floor = LETTERS[key]
    x = cv2.resize(img[y0:y1, x0:x1], (1600, 480), interpolation=cv2.INTER_AREA)
    wl = np.array([0.2126, 0.7152, 0.0722], f32)
    x = np.clip(x / max(float(np.percentile(x @ wl, 99.6)), 0.05) * 0.98, 0, 1)        # the brightest part near white
    m = float((x @ wl).mean())
    x = np.clip(x, 1e-4, 1) ** (math.log(mean) / math.log(min(max(m, 1e-3), 0.95)))  # and the middle lifted
    gray = (x @ wl)[..., None]
    x = np.clip(gray + (x - gray) * 1.15, 0, 1)
    x = floor + (1 - floor) * x
    lum = x @ wl
    top = x[lum >= np.percentile(lum, 80)].mean(0)
    hi = 0.55 * top + 0.45
    avg = x.reshape(-1, 3).mean(0)
    bar = np.clip(avg / max(float(avg @ wl), 1e-3) * 0.22, 0, 1)
    hexc = lambda c: "#%02X%02X%02X" % tuple(int(round(255 * float(v))) for v in c)
    return (x * 255 + 0.5).astype(np.uint8), hexc(bar), hexc(hi), img


def letter_pictures(folder, keys=None):
    """Writes tex-delta-praise-1.jpg ... into folder (the app's web folder), with a sheet of them as big letters over
    their dimmed loop, and prints the colours for the app's list of pictures."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(r"C:\Windows\Fonts\seguibl.ttf", 200)
    tiles = []
    for key in keys or LETTERS:
        pic, bar, hi, wall = letter_picture(key)
        name = LOOKS[key].title.split(" - ")[0]
        slug = name.lower().replace(" ", "-")
        cv2.imwrite(os.path.join(folder, f"tex-{slug}.jpg"), cv2.cvtColor(pic, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(f"  '{slug}': {{ name: '{name}', bar: '{bar}', hi: '{hi}', loop: true }},")
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).text((W / 2, H / 2), "PRAISE THE LORD", font=font, fill=255, anchor="mm")
        m = np.asarray(mask, np.float32)[..., None] / 255
        fill = cv2.resize(pic, (W, H), interpolation=cv2.INTER_LINEAR).astype(f32) / 255
        out = wall * 0.5 * (1 - m) + fill * m
        tiles.append(cv2.resize(cv2.cvtColor((out * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), (1280, 384), interpolation=cv2.INTER_AREA))
        tiles.append(cv2.resize(cv2.cvtColor(pic, cv2.COLOR_RGB2BGR), (1280, 384), interpolation=cv2.INTER_AREA))
    rows = [np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]
    cv2.imwrite(os.path.join(folder, "letter pictures - sheet.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])


if __name__ == "__main__":
    args = sys.argv[1:]
    hb.idle()
    if args and args[0] == "--letters":
        letter_pictures(args[1], args[2:] or None)
    elif args and args[0] == "--preview":
        hb.preview(args[1], args[2:] or list(LOOKS))
    else:
        hb.render(list(LOOKS) if args == ["all"] else args, int(os.environ.get("HB_WORKERS", "8")))
