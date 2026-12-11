"""Hausa (Northern Nigeria) background loops for Resolume: 5 for praise, 3 for worship.

Same frame as the other praise backgrounds: 2560x768, 60 fps, seamless loops.
Praise loops are 8 s (480 frames = 16 beats at 120 BPM, like Akwete and Gangan) and move on the beat.
Worship loops are 16 s (960 frames) and move slowly.
Each loop is written as Resolume's DXV .mov plus a spare H.264 .mp4, into Videos\\Praise Backgrounds\\Hausa
(a folder of its own, so the backgrounds Praise Lyrics picks for each song stay as they are).

    python tools/hausa_backgrounds.py --preview        stills of every look + a seam check (scratch folder)
    python tools/hausa_backgrounds.py p1 p2 w1 ...     render those looks
    python tools/hausa_backgrounds.py all

Runs at idle priority: ProPresenter, Resolume and Praise Lyrics always come first.
"""
import math
import os
import subprocess
import sys
import time

import cv2
import numpy as np

W, H, FPS = 2560, 768, 60
f32 = np.float32
OUT = os.path.join(os.path.expanduser("~"), "Videos", "Praise Backgrounds", "Hausa")
TAU = 2 * math.pi


# ---------------------------------------------------------------------------------------------------------------- tools
_GRID = {}


def grid(w=W, h=H):
    if (w, h) not in _GRID:
        _GRID[(w, h)] = tuple(a.astype(f32) for a in np.meshgrid(np.arange(w, dtype=f32), np.arange(h, dtype=f32)))
    return _GRID[(w, h)]


def C(*rgb):
    return np.array(rgb, f32)


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def env(t, beats=16, decay=4.0):
    """Beat pulse: 1 on the beat, dying away before the next."""
    return math.exp(-decay * ((t * beats) % 1.0))


def ease_back(u, s=1.2):
    u = min(max(u, 0.0), 1.0) - 1.0
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def steps(t, n, dur=0.45, s=1.2):
    """n eased steps over the loop (one every len/n), each landing with a small overshoot; 0 -> n."""
    x = (t % 1.0) * n
    i = math.floor(x)
    return i + ease_back((x - i) / dur, s)


def pnoise(h, w, sigma, seed, sx=1.0, sy=1.0):
    """Smooth noise that tiles (wraps) on both edges; sigma is the feature size in pixels."""
    rng = np.random.default_rng(seed)
    F = np.fft.rfft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    G = np.exp(-2 * math.pi ** 2 * sigma ** 2 * ((fx * sx) ** 2 + (fy * sy) ** 2))
    n = np.fft.irfft2(F * G, s=(h, w))
    return ((n - n.mean()) / (n.std() + 1e-9)).astype(f32)


def bloom(img, thr=0.75, strength=0.5, sigma=24.0, down=4):
    b = np.maximum(img - thr, 0)
    h, w = img.shape[:2]
    small = cv2.resize(b, (w // down, h // down), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), sigma / down)
    return img + strength * cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)


_VIG = {}
_DITHER = []


def finish(img, vig=0.3, seed=0):
    """Vignette, a soft shoulder instead of hard clipping, and dither (no banding on the LED wall) -> RGB bytes."""
    if vig not in _VIG:
        X, Y = grid()
        d = ((X - W / 2) / (W * 0.55)) ** 2 + ((Y - H / 2) / (H * 0.9)) ** 2
        _VIG[vig] = (255 * (1 - vig * sstep(0.15, 1.3, d))).astype(f32)[..., None]
    if not _DITHER:
        rng = np.random.default_rng(99)
        _DITHER.extend((rng.random((H, W, 1), dtype=f32) - rng.random((H, W, 1), dtype=f32) + 0.5) for _ in range(6))
    over = np.maximum(img - 0.82, 0)
    img = img - over + over * 0.18 / (over + 0.18)            # soft shoulder above 0.82
    img *= _VIG[vig]
    img += _DITHER[0]   # the same grain every frame: H.264 would drop changing grain and put it back at the loop point
    np.clip(img, 0, 255, out=img)
    return img.astype(np.uint8)


L3 = C(-0.45, -0.55, 0.70)
L3 /= np.linalg.norm(L3)
HV = L3 + C(0, 0, 1)
HV /= np.linalg.norm(HV)


def local(cx, cy, S, ang, half):
    """A box around (cx, cy), with coordinates turned by ang and scaled by S (pixels per unit)."""
    x0, x1 = max(int(math.floor(cx - half)), 0), min(int(math.ceil(cx + half)), W)
    y0, y1 = max(int(math.floor(cy - half)), 0), min(int(math.ceil(cy + half)), H)
    X, Y = grid()
    dx = X[y0:y1, x0:x1] - f32(cx)
    dy = Y[y0:y1, x0:x1] - f32(cy)
    c, s = f32(math.cos(ang)), f32(math.sin(ang))
    return (slice(y0, y1), slice(x0, x1)), (dx * c + dy * s) / f32(S), (-dx * s + dy * c) / f32(S), dx, dy


# =========================================================================================================== PRAISE
# No knots, emblems or symbols anywhere: the Arewa knot is not acceptable in this church (8 Dec 2026).
class Kakaki:
    """Praise 1: kakaki, the long royal trumpets of the Hausa emirs' courts, raised from both sides and sounding on the
    beat: a glint runs up each one to its bell, the bell flares and sound rings roll out."""
    title = "Hausa Praise 1 - Kakaki trumpets, royal blue"
    frames = 480
    # left side, outermost first: (base x, angle from the ground in degrees, length); the right side mirrors it
    HORNS = ((-60, 62, 820), (170, 57, 800), (400, 52, 760), (620, 47, 700))
    BASE_Y = H + 60
    W0, WB = 8.0, 38.0
    GOLD, DARK = C(1.0, 0.74, 0.30), C(0.28, 0.13, 0.03)

    def setup(self):
        X, Y = grid()
        dx, dy = X - W / 2, Y - H * 1.05
        self.r, self.th = np.sqrt(dx * dx + dy * dy), np.arctan2(dy, dx)
        g = np.exp(-(((X - W / 2) / (W * 0.40)) ** 2 + ((Y - H * 0.55) / (H * 0.9)) ** 2))[..., None]
        base = lerp(C(0.004, 0.008, 0.05), C(0.04, 0.10, 0.36), g)
        mott = 0.88 + 0.12 * pnoise(H, W, 50, 101) + 0.04 * pnoise(H, W, 2.5, 102)
        self.bg = (base * mott[..., None]).astype(f32)
        rng = np.random.default_rng(103)
        self.dust = [(rng.uniform(0, W), rng.random(), rng.uniform(1.5, 4.0), rng.random(), int(rng.integers(1, 3)))
                     for _ in range(60)]
        self.horns = []
        for p, (bx, deg, L) in enumerate(self.HORNS):
            self.horns.append((p, bx, math.radians(deg), L))
            self.horns.append((p, W - bx, math.pi - math.radians(deg), L))
        self.hg = grid(W // 2, H // 2)

    @staticmethod
    def since(t, p):
        """Beats since this pair last sounded: all of them on the first beat of every bar, then pair 1, 2 and 3."""
        x = t * 16
        b = math.floor(x)
        for back in range(8):
            k = b - back
            if k % 4 == 0 or k % 4 == p:
                return x - k
        return 8.0

    def horn(self, img, bx, by, ang, L, sinc):
        blow = math.exp(-4.0 * sinc)
        lift = math.radians(2.5) * math.exp(-4.5 * sinc) * min(sinc / 0.08, 1.0)
        ang = ang + (lift if math.cos(ang) > 0 else -lift)      # raised a little as it sounds
        ca, sa = math.cos(ang), -math.sin(ang)
        ex, ey = bx + ca * L, by + sa * L
        W0, WB = self.W0, self.WB
        pad = WB * 1.7
        x0, x1 = int(max(min(bx, ex) - pad, 0)), int(min(max(bx, ex) + pad, W))
        y0, y1 = int(max(min(by, ey) - pad, 0)), int(min(max(by, ey) + pad, H))
        if x1 <= x0 or y1 <= y0:
            return ex, ey, ca, sa
        X, Y = grid()
        dx, dy = X[y0:y1, x0:x1] - f32(bx), Y[y0:y1, x0:x1] - f32(by)
        a = dx * f32(ca) + dy * f32(sa)              # along the trumpet, pixels
        n = -dx * f32(sa) + dy * f32(ca)             # across it
        s = a / f32(L)
        sb = np.clip((s - 0.80) / 0.20, 0, 1)
        w = W0 * (1 - 0.12 * np.clip(s, 0, 1)) + (WB - W0) * sb ** 2.6
        for sk in (0.30, 0.52, 0.70):                # the joints of the tube
            w = w + W0 * 0.55 * np.exp(-(((s - sk) * L) / 5.0) ** 2)
        an = np.abs(n)
        endc = np.clip(L - a + 0.5, 0, 1)
        cov = np.clip(w - an + 0.5, 0, 1) * endc
        q = np.clip(an / w, 0, 1)
        hz = np.sqrt(1 - q * q)
        k = np.clip(n / w, -1, 1)
        nx, ny = f32(-sa) * k, f32(ca) * k
        dif = np.clip(nx * L3[0] + ny * L3[1] + hz * L3[2], 0, 1)
        sp = np.clip(nx * HV[0] + ny * HV[1] + hz * HV[2], 0, 1) ** 24
        if sinc < 0.9:
            g = 2.2 * math.exp(-2.5 * sinc) * np.exp(-((s - sinc * 1.7) / 0.05) ** 2)   # the glint running up to the bell
        else:
            g = np.zeros_like(s)
        col = (self.DARK + (self.GOLD - self.DARK) * dif[..., None] + (sp * (1 + g))[..., None] * C(1.0, 0.93, 0.78)
               + (0.35 * g * hz)[..., None] * C(1.0, 0.85, 0.55))
        col = col * (1 - 0.55 * sstep(0.80, 0.98, q))[..., None]
        reg = img[y0:y1, x0:x1]
        halo = np.exp(-(np.maximum(an - w, 0) / 8.0) ** 2) * (an > w) * endc * 0.5
        reg *= (1 - halo)[..., None]
        reg += (col - reg) * cov[..., None]
        # the mouth of the bell, seen a little from the side
        m = np.sqrt((n / WB) ** 2 + ((a - L) / (0.30 * WB)) ** 2)
        inside = np.clip((1 - m) * WB * 0.30 + 0.5, 0, 1)
        throat = C(0.22, 0.10, 0.02) + C(1.0, 0.85, 0.55) * (1.4 * blow)
        reg += (throat - reg) * inside[..., None]
        rim = np.exp(-(((m - 1) * WB * 0.30) / 1.4) ** 2)
        reg += (rim * (0.8 + 0.8 * blow))[..., None] * C(1.0, 0.84, 0.50)
        return ex, ey, ca, sa

    def rings(self, hits):
        """The bell flares and the sound rings rolling out of them (worked out at half size, over the whole frame)."""
        Xh, Yh = self.hg
        acc = np.zeros(Xh.shape, f32)
        R = 330
        for ex, ey, ca, sa, sinc in hits:
            if sinc > 1.6:
                continue
            cx, cy = ex / 2, ey / 2
            x0, x1 = int(max(cx - R, 0)), int(min(cx + R, W // 2))
            y0, y1 = int(max(cy - R, 0)), int(min(cy + R, H // 2))
            if x1 <= x0 or y1 <= y0:
                continue
            dx, dy = (Xh[y0:y1, x0:x1] - f32(cx)) * 2, (Yh[y0:y1, x0:x1] - f32(cy)) * 2
            r = np.sqrt(dx * dx + dy * dy) + 1e-3
            cone = sstep(0.35, 0.85, (dx * f32(ca) + dy * f32(sa)) / r)     # the rings go forwards, out of the bell
            out = np.zeros_like(r)
            for j in range(3):
                u = (sinc - 0.14 * j) / 1.3
                if 0 < u < 1:
                    rr = 20 + 600 * u ** 0.8
                    out += np.exp(-((r - rr) / (5 + 14 * u)) ** 2) * (1 - u) ** 2 * (1 - 0.25 * j)
            acc[y0:y1, x0:x1] += out * cone * 0.55 + np.exp(-(r / 70) ** 2) * (1.2 * math.exp(-4 * sinc))
        return cv2.resize(acc, (W, H), interpolation=cv2.INTER_LINEAR)

    def frame(self, t):
        e = env(t)
        bar = env(t, beats=4, decay=2.5)
        img = self.bg.copy()
        rays = (0.5 + 0.5 * np.cos(18 * self.th + TAU * 2 * t)) ** 12 * np.exp(-self.r / 800)
        halo = np.exp(-(self.r / 520) ** 2)
        img += (rays * (0.05 + 0.15 * e) + halo * (0.06 + 0.16 * e + 0.10 * bar))[..., None] * C(1.0, 0.70, 0.30)
        hits = []
        for p, bx, ang, L in self.horns:
            sinc = self.since(t, p)
            hits.append(self.horn(img, bx, self.BASE_Y, ang, L, sinc) + (sinc,))
        img += self.rings(hits)[..., None] * C(1.0, 0.80, 0.42)
        for (x0, off, sz, ph, cyc) in self.dust:
            y = H + 20 - (H + 40) * ((t * cyc + off) % 1)
            x = x0 + 25 * math.sin(TAU * (t + ph))
            sl, u, v, dx, dy = local(x, y, 1.0, 0.0, sz * 3)
            if u.size == 0:
                continue
            tw = 0.35 + 0.65 * e
            img[sl] += (np.exp(-(dx * dx + dy * dy) / (sz * sz)) * 0.5 * tw)[..., None] * C(1.0, 0.82, 0.45)
        return bloom(img, 0.8, 0.45, 26)


class Riga:
    """Praise 2: babban riga embroidery: a spiral medallion and the 'two knives' (aska biyu), silver on green."""
    title = "Hausa Praise 2 - Babban riga, green silver"
    frames = 480

    def setup(self):
        X, Y = grid()
        cx, cy = W / 2, H / 2
        g = np.exp(-(((X - cx) / (W * 0.45)) ** 2 + ((Y - cy) / (H * 0.8)) ** 2))[..., None]
        base = lerp(C(0.004, 0.06, 0.03), C(0.02, 0.30, 0.15), g)
        twill = 0.95 + 0.05 * np.sin((X + Y) * (TAU / 4.0))
        mott = 0.9 + 0.1 * pnoise(H, W, 30, 5)
        self.bg = (base * (twill * mott)[..., None]).astype(f32)
        self.sheen_c = (0.6 * X + Y).astype(f32)
        kcov = np.zeros((H, W), f32)
        klum = np.zeros((H, W), f32)
        kpos = np.zeros((H, W), f32)
        kgold = np.zeros((H, W), f32)
        L, B = 760.0, 92.0
        cphi = 1 / math.sqrt(1 + (B / L) ** 2)
        for side in (-1, 1):
            xb = cx + side * 400
            for yy in (cy - 118, cy + 118):
                u, v = (X - xb) * side, Y - yy
                hw = B * (1 - u / L)
                d = np.maximum(np.maximum(-u, u - L), (np.abs(v) - hw) * cphi)
                cov = np.clip(-d + 0.5, 0, 1)
                satin = 0.62 + 0.38 * (0.5 + 0.5 * np.cos(TAU * (u + 0.45 * v) / 6.0))
                rim = sstep(-1.0, -3.0, d) * sstep(-11.0, -8.0, d)
                inner = np.exp(-((d + 20) / 2.2) ** 2)
                spine = np.exp(-(v / 2.0) ** 2) * ((u > 8) & (u < L - 60))
                lum = satin * (0.7 + 0.3 * sstep(0, -14, d))
                lum = np.maximum(lum, rim * (0.8 + 0.2 * np.abs(np.cos(TAU * u / 9))))
                lum = np.maximum(lum, inner * 1.05)
                lum = np.maximum(lum, spine * 1.1)
                m = cov > kcov
                klum = np.where(m, lum, klum)
                kpos = np.where(m, np.clip(u / L, 0, 1), kpos)
                kgold = np.where(m, np.maximum(spine, inner * 0.0), kgold)
                kcov = np.maximum(kcov, cov)
        self.kcov, self.klum, self.kpos, self.kgold = kcov, klum, kpos, kgold
        self.kshadow = np.roll(cv2.GaussianBlur(kcov, (0, 0), 4), (6, 5), (0, 1))
        half = 345
        self.msl = (slice(int(cy - half) if cy - half > 0 else 0, min(int(cy + half), H)), slice(int(cx - half), int(cx + half)))
        self.mdx = X[self.msl] - f32(cx)
        self.mdy = Y[self.msl] - f32(cy)

    @staticmethod
    def medallion(r, th, xr, yr, ph1, ph2):
        cov = np.zeros_like(r)
        lum = np.zeros_like(r)
        gold = np.zeros_like(r)

        def put(c, l, gm):
            nonlocal cov, lum, gold
            m = c > cov
            lum = np.where(m, l, lum)
            gold = np.where(m, gm, gold)
            cov = np.maximum(cov, c)

        P = 25.0
        s = (r / P - th / np.pi + ph1) % 1.0
        q = np.abs(s - 0.5) / 0.30
        c = np.clip((1 - q) * 0.30 * P + 0.5, 0, 1) * sstep(42, 50, r) * sstep(238, 230, r)
        l = (0.55 + 0.45 * np.sqrt(np.clip(1 - q * q, 0, 1))) * (0.8 + 0.2 * np.cos(TAU * (xr * 0.7 + yr * 0.7) / 4.2))
        put(c, l, 0.0)
        for r0, hw, gm in ((252, 5.0, 1.0), (271, 3.5, 0.0), (334, 4.0, 1.0)):
            dd = np.abs(r - r0)
            k = round(r0 * TAU / 9)
            c = np.clip(hw - dd + 0.5, 0, 1)
            qq = np.clip(dd / hw, 0, 1)
            l = (0.55 + 0.45 * np.sqrt(1 - qq * qq)) * (0.78 + 0.22 * np.abs(np.cos(th * k / 2)))
            put(c, l, gm)
        a = (th * (32 / TAU) + ph2) % 1.0
        e_ = (1 - (r - 280) / 46) - np.abs(a - 0.5) * 2
        c = np.clip(e_ * (np.pi * r / 32) + 0.5, 0, 1) * sstep(279, 281, r) * sstep(327, 325, r)
        l = 0.6 + 0.4 * (0.5 + 0.5 * np.cos(TAU * (xr * 0.8 - yr * 0.6) / 4.0))
        put(c, l, 1.0)
        c = np.clip(40 - r + 0.5, 0, 1) * (1 - np.clip(9 - r + 0.5, 0, 1))
        l = 0.6 + 0.4 * (0.5 + 0.5 * np.cos(th * 28))
        put(c, l, 1.0)
        return cov, lum, gold

    def border(self, img, y0, shift):
        sl = slice(max(int(y0 - 40), 0), min(int(y0 + 40), H))
        X, Y = grid()
        X, Y = X[sl], Y[sl]
        cov = np.zeros_like(X)
        lum = np.zeros_like(X)
        per, amp = 56.0, 12.0
        for ph in (0.0, 0.5):
            z = (X - shift) / per + ph
            yp = y0 + amp * (4 * np.abs(z % 1 - 0.5) - 1)
            d = np.abs(Y - yp) * 0.76
            c = np.clip(3.2 - d + 0.5, 0, 1)
            l = 0.6 + 0.4 * np.sqrt(np.clip(1 - (d / 3.2) ** 2, 0, 1))
            lum = np.where(c > cov, l, lum)
            cov = np.maximum(cov, c)
        for off in (-24, 24):
            d = np.abs(Y - (y0 + off))
            c = np.clip(2.0 - d + 0.5, 0, 1)
            l = 0.7 + 0.3 * np.abs(np.cos(TAU * (X - shift) / 14))   # 14 px: whole repeats over the loop
            lum = np.where(c > cov, l, lum)
            cov = np.maximum(cov, c)
        hp = per / 2
        dxp = ((X - shift) / hp - np.round((X - shift) / hp)) * hp
        dd = np.sqrt(dxp * dxp + (Y - y0) ** 2)
        dot = np.clip(3.6 - dd + 0.5, 0, 1)
        reg = img[sl]
        col = C(0.92, 0.93, 0.88) * lum[..., None]
        reg += (col - reg) * cov[..., None]
        reg += (C(1.0, 0.78, 0.35) * (0.7 + 0.3 * np.sqrt(np.clip(1 - (dd / 3.6) ** 2, 0, 1)))[..., None] - reg) * dot[..., None]

    def frame(self, t):
        e = env(t)
        f = (t * 16) % 1
        img = self.bg.copy()
        pos = -1300 + 4900 * t
        sheen = np.exp(-((self.sheen_c - pos) / 420) ** 2)
        img *= (1 + 0.55 * sheen * (1 + 0.3 * e))[..., None]
        img *= (1 - 0.55 * self.kshadow)[..., None]
        gl = np.exp(-((self.kpos - (f * 1.4 - 0.2)) / 0.07) ** 2) * (self.kcov > 0)
        kc = lerp(C(0.80, 0.82, 0.76), C(1.0, 0.78, 0.35), self.kgold[..., None])
        kc = kc * (self.klum * (0.82 + 0.25 * e))[..., None] + (0.9 * gl)[..., None] * C(1.0, 0.97, 0.9)
        img += (kc - img) * self.kcov[..., None]
        shift = 56.0 * 16 * t
        self.border(img, 46, shift)
        self.border(img, H - 46, -shift)
        k = 1 + 0.03 * e
        dx, dy = self.mdx / k, self.mdy / k
        r = np.sqrt(dx * dx + dy * dy)
        th = np.arctan2(dy, dx)
        ph1 = steps(t, 16, 0.5, 1.0) * 0.25
        ph2 = -steps(t, 16, 0.5, 1.0) * 0.5
        rot = -ph1 * np.pi
        xr = dx * math.cos(rot) - dy * math.sin(rot)
        yr = dx * math.sin(rot) + dy * math.cos(rot)
        cov, lum, gold = self.medallion(r, th, xr, yr, ph1, ph2)
        reg = img[self.msl]
        sh = np.roll(cv2.GaussianBlur(cov, (0, 0), 3.0), (4, 3), (0, 1))
        reg *= (1 - 0.6 * sh)[..., None]
        col = lerp(C(0.92, 0.93, 0.88), C(1.0, 0.78, 0.35), gold[..., None]) * (lum * (1 + 0.3 * e))[..., None]
        reg += (col - reg) * cov[..., None]
        return bloom(img, 0.85, 0.35, 18)


class Lifidi:
    """Praise 3: Durbar horse quilting (lifidi): padded diamonds in chevrons, brass studs, moving on the beat."""
    title = "Hausa Praise 3 - Durbar lifidi, red gold"
    frames = 480
    PAL = np.array([(0.80, 0.08, 0.06), (0.97, 0.70, 0.12), (0.04, 0.035, 0.035), (0.04, 0.46, 0.20),
                    (0.92, 0.88, 0.80), (0.10, 0.14, 0.48)], f32)

    def setup(self):
        self.s = 2560 / 24.0                     # 6 colours x 2 cells = 640 px a repeat; the loop moves 1280 px
        n = pnoise(H, 1280, 1.6, 12) * 0.6 + pnoise(H, 1280, 14, 13) * 0.4
        self.tex = np.tile(0.9 + 0.1 * n, (1, 2))
        X, Y = grid()
        self.rc = np.sqrt((X - W / 2) ** 2 + ((Y - H / 2) * 1.6) ** 2)

    def frame(self, t):
        X, Y = grid()
        e = env(t)
        fb = (t * 16) % 1
        s = self.s
        shift = 80.0 * steps(t, 16, 0.5, 0.6)
        p, q = X - shift, Y - H / 2
        u, v = (p + q) / s, (p - q) / s
        i, j = np.floor(u), np.floor(v)
        fu, fv = u - i - 0.5, v - j - 0.5
        c, rr = i + j, i - j
        idx = (((c + np.abs(rr)) // 2) % 6).astype(np.int32)
        col = self.PAL[idx]
        A = 0.14 * s
        cu, cv = np.cos(np.pi * fu), np.cos(np.pi * fv)
        dhu = -A * np.pi * np.sin(np.pi * fu) * cv
        dhv = -A * np.pi * cu * np.sin(np.pi * fv)
        hX, hY = (dhu + dhv) / s, (dhu - dhv) / s
        nn = np.sqrt(hX * hX + hY * hY + 1)
        nx, ny, nz = -hX / nn, -hY / nn, 1 / nn
        dif = np.clip(nx * L3[0] + ny * L3[1] + nz * L3[2], 0, 1)
        sp = np.clip(nx * HV[0] + ny * HV[1] + nz * HV[2], 0, 1) ** 20
        tex = np.roll(self.tex, int(round(shift)), 1)
        img = col * ((0.3 + 0.85 * dif) * tex)[..., None] + (0.22 * sp)[..., None]
        m = np.maximum(np.abs(fu), np.abs(fv))
        img *= (1 - 0.7 * sstep(0.44, 0.5, m))[..., None]
        along = np.where(np.abs(fu) > np.abs(fv), fv, fu)
        dash = sstep(0.3, 0.5, 0.5 + 0.5 * np.cos(TAU * along * 7))
        stitch = sstep(0.02, 0.008, np.abs(m - 0.40)) * dash
        img += (C(0.95, 0.90, 0.75) * (0.7 + 0.3 * dif)[..., None] - img) * (stitch * 0.85)[..., None]
        du, dv = u - np.round(u), v - np.round(v)
        ox, oy = (du + dv) * s / 2, (du - dv) * s / 2
        rp = np.sqrt(ox * ox + oy * oy)
        R = 8.5
        scov = np.clip(R - rp + 0.5, 0, 1)
        z = np.sqrt(np.clip(1 - (rp / R) ** 2, 0, 1))
        sl = np.clip((ox / R) * L3[0] + (oy / R) * L3[1] + z * L3[2], 0, 1)
        sspec = np.clip((ox / R) * HV[0] + (oy / R) * HV[1] + z * HV[2], 0, 1) ** 30
        hsh = (np.sin(np.round(u) * 12.9898 + np.round(v) * 78.233) * 43758.5453) % 1.0
        spark = (hsh < 0.3) * e
        brass = C(0.85, 0.62, 0.22) * (0.25 + 0.9 * sl)[..., None] + (sspec * (0.8 + 2.5 * spark))[..., None]
        img *= (1 - 0.5 * np.clip(R + 3 - rp, 0, 1) * (1 - scov))[..., None]
        img += (brass - img) * scov[..., None]
        wave = np.exp(-((self.rc - fb * 2000) / 150) ** 2) * (1 - fb)
        img *= (1 + 0.45 * wave + 0.08 * e)[..., None]
        return bloom(img, 0.85, 0.4, 20)


class Kwarya:
    """Praise 4: carved calabashes (kwarya) turning on the beat, on a woven zana mat."""
    title = "Hausa Praise 4 - Kwarya calabash, amber"
    frames = 480
    BOWLS = [(W / 2, H / 2, 345.0, "c"), (W / 2 - 700, H / 2, 245.0, "m"), (W / 2 + 700, H / 2, 245.0, "m"),
             (W / 2 - 1100, H / 2, 165.0, "s"), (W / 2 + 1100, H / 2, 165.0, "s")]

    def setup(self):
        X, Y = grid()
        blk, sw = 40, 10
        horiz = ((X // blk + Y // blk) % 2) == 0
        across = np.where(horiz, Y % sw, X % sw)
        shade = 0.45 + 0.55 * np.sin(np.pi * (across + 0.5) / sw)
        nh = pnoise(H, W, 2.0, 51, sx=12, sy=1)
        nv = pnoise(H, W, 2.0, 52, sx=1, sy=12)
        fib = 0.82 + 0.18 * np.where(horiz, nh, nv)
        edge = np.minimum(np.minimum(X % blk, blk - 1 - X % blk), np.minimum(Y % blk, blk - 1 - Y % blk))
        gap = 0.65 + 0.35 * sstep(0, 2.5, edge)
        g = np.exp(-(((X - W / 2) / (W * 0.5)) ** 2 + ((Y - H / 2) / (H * 0.9)) ** 2))
        self.mat = (C(0.62, 0.46, 0.24) * (shade * fib * gap * (0.14 + 0.2 * g))[..., None]).astype(f32)
        shadow = np.zeros((H, W), f32)
        for cx, cy, R, _ in self.BOWLS:
            shadow = np.maximum(shadow, np.clip((R * 1.02 - np.sqrt((X - cx - R * 0.06) ** 2 + (Y - cy - R * 0.09) ** 2)) / 2 + 0.5, 0, 1))
        self.shadow = cv2.GaussianBlur(shadow, (0, 0), 18)
        self.fiber = {}
        for _, _, R, kind in self.BOWLS:
            n = int(R * 2.3)
            self.fiber[kind] = (0.9 + 0.06 * pnoise(n, n, 1.5, 61, sx=1, sy=6) + 0.05 * pnoise(n, n, 20, 62)).astype(f32)
        self.X, self.Y = X, Y

    @staticmethod
    def pattern(rr, th, xr, yr, pxr):
        ink = np.zeros_like(rr)
        red = np.zeros_like(rr)

        def ring(r0, hw):
            return np.clip((hw - np.abs(rr - r0)) / pxr + 0.5, 0, 1)

        def band(r0, r1):
            return np.clip((rr - r0) / pxr + 0.5, 0, 1) * np.clip((r1 - rr) / pxr + 0.5, 0, 1)

        hatch1 = sstep(0.55, 0.8, 0.5 + 0.5 * np.cos(TAU * (xr + yr) / (pxr * 7)))
        hatch2 = sstep(0.55, 0.8, 0.5 + 0.5 * np.cos(TAU * (xr - yr) / (pxr * 7)))
        rp = 0.125 * (0.45 + 0.55 * np.abs(np.cos(4 * th)))
        petal = np.clip((rp - rr) / pxr + 0.5, 0, 1)
        red = np.maximum(red, petal * 0.9)
        ink = np.maximum(ink, np.clip((0.004 - np.abs(rr - rp)) / pxr + 0.5, 0, 1) * (rr < 0.13))
        ink = np.maximum(ink, np.clip((0.022 - rr) / pxr + 0.5, 0, 1))
        for r0, hw in ((0.135, 0.005), (0.152, 0.003), (0.455, 0.005), (0.47, 0.003), (0.75, 0.004), (0.77, 0.003),
                       (0.955, 0.006)):
            ink = np.maximum(ink, ring(r0, hw))
        a = (th * (12 / TAU)) % 1.0
        k = np.floor(th * (12 / TAU)) % 2
        e_ = (0.44 - rr) / 0.28 - np.abs(a - 0.5) * 2
        epx = e_ * (np.pi * rr / 12) / pxr
        inside = np.clip(epx + 0.5, 0, 1) * band(0.16, 0.44)
        ink = np.maximum(ink, np.clip(1.6 - np.abs(epx), 0, 1) * band(0.16, 0.44))
        ink = np.maximum(ink, inside * (k == 0) * hatch1)
        red = np.maximum(red, inside * (k == 1))
        z = th * (24 / TAU)
        for ph in (0.0, 0.5):
            path = 0.61 + 0.10 * (4 * np.abs((z + ph) % 1 - 0.5) - 1)
            ink = np.maximum(ink, np.clip((0.006 - np.abs(rr - path)) / pxr + 0.5, 0, 1) * band(0.49, 0.73))
        zz = z * 2
        dth = (zz - np.round(zz)) * (TAU / 48) * rr / pxr
        ddr = (rr - 0.61) / pxr
        rd = 0.012 / pxr
        ink = np.maximum(ink, np.clip(rd - np.sqrt(dth * dth + ddr * ddr) + 0.5, 0, 1))
        a = (th * (36 / TAU)) % 1.0
        e_ = (rr - 0.78) / 0.16 - np.abs(a - 0.5) * 2
        epx = e_ * (np.pi * rr / 36) / pxr
        inside = np.clip(epx + 0.5, 0, 1) * band(0.78, 0.94)
        ink = np.maximum(ink, np.clip(1.4 - np.abs(epx), 0, 1) * band(0.78, 0.94))
        ink = np.maximum(ink, inside * np.maximum(hatch1, hatch2))
        return ink, red

    def bowl(self, img, cx, cy, R, ang, kind, glow):
        sl, u, v, dx, dy = local(cx, cy, R, ang, R + 3)
        rr = np.sqrt(u * u + v * v)
        th = np.arctan2(v, u)
        pxr = 1.0 / R
        ink, red = self.pattern(rr, th, u, v, pxr)
        fib = self.fiber[kind]
        n = fib.shape[0]
        M = cv2.getRotationMatrix2D((n / 2, n / 2), -math.degrees(ang), 1.0)
        fib = cv2.warpAffine(fib, M, (n, n), borderMode=cv2.BORDER_WRAP)
        hh, ww = u.shape
        oy, ox = int(n / 2 - (cy - sl[0].start)), int(n / 2 - (cx - sl[1].start))
        fib = fib[max(oy, 0):max(oy, 0) + hh, max(ox, 0):max(ox, 0) + ww]
        if fib.shape != u.shape:
            fib = np.ones_like(u)
        base = C(0.92, 0.68, 0.34) * fib[..., None]
        col = lerp(base, C(0.58, 0.19, 0.07), (red * 0.85)[..., None])
        col = lerp(col, C(0.20, 0.09, 0.035), (np.clip(ink, 0, 1) * 0.92)[..., None])
        rimb = sstep(0.962, 0.975, rr)
        col = lerp(col, C(0.98, 0.78, 0.45), (rimb * 0.6)[..., None])
        xn, yn = dx / R, dy / R
        zz = np.sqrt(np.clip(1 - xn * xn - yn * yn, 0, 1))
        dif = np.clip(xn * L3[0] + yn * L3[1] + zz * L3[2], 0, 1)
        sp = np.clip(xn * HV[0] + yn * HV[1] + zz * HV[2], 0, 1) ** 36
        col = col * (0.22 + 0.9 * dif)[..., None] + (sp * (0.45 + 0.4 * glow))[..., None] * C(1.0, 0.92, 0.75)
        col += (sstep(0.9, 1.0, rr) * glow * 0.35)[..., None] * C(1.0, 0.6, 0.2)
        cov = np.clip((1 - rr) / pxr + 0.5, 0, 1)
        reg = img[sl]
        reg += (col - reg) * cov[..., None]

    def frame(self, t):
        e = env(t)
        e2 = env((t + 1 / 32) % 1)
        img = self.mat.copy()
        X, Y = self.X, self.Y
        pool = np.exp(-(((X - W / 2) / 900) ** 2 + ((Y - H / 2) / 600) ** 2))
        img *= (1 + (0.6 + 0.5 * e) * pool)[..., None]
        img *= (1 - 0.75 * self.shadow)[..., None]
        angs = {"c": math.radians(22.5) * steps(t, 16, 0.4, 1.2),
                "m": -math.radians(45) * steps((t + 1 / 32) % 1, 8, 0.4, 1.2),
                "s": math.radians(360) * t}
        for cx, cy, R, kind in self.BOWLS:
            pop = 1 + 0.025 * (e if kind == "c" else e2)
            self.bowl(img, cx, cy, R * pop, angs[kind], kind, e if kind == "c" else e2)
        return bloom(img, 0.8, 0.35, 22)


class Skyline:
    """Praise 5: old Kano at sunset: mud houses with zanko horns and doum palms against a pulsing sun."""
    title = "Hausa Praise 5 - Kano skyline, sunset"
    frames = 480
    SUN = (W / 2, 560.0)

    def setup(self):
        X, Y = grid()
        S2 = 2
        m = np.zeros((H * S2, W * S2), np.uint8)
        glow = np.zeros((H * S2, W * S2), np.uint8)

        def poly(pts, img=m, val=255):
            cv2.fillPoly(img, [np.round(np.array(pts, np.float64) * S2 * 16).astype(np.int32)], val, cv2.LINE_AA, shift=4)

        def block(x0, x1, top, base, rng):
            poly([(x0, base), (x0 + 2, top + 6), (x0 + 6, top), (x1 - 6, top), (x1 - 2, top + 6), (x1, base)])
            for hx, side in ((x0 + 6, -1), (x1 - 6, 1)):
                hh = rng.uniform(28, 42)
                poly([(hx - 7, top + 3), (hx + 7, top + 3), (hx + side * 10, top - hh)])
            n = int((x1 - x0) // 55)
            for k in range(1, n):
                hx = x0 + k * (x1 - x0) / n
                poly([(hx - 5, top + 2), (hx + 5, top + 2), (hx, top - rng.uniform(12, 20))])

        rng = np.random.default_rng(7)
        poly([(0, 712), (W, 708), (W, H), (0, H)])
        x = -40.0
        lights = []
        while x < W + 40:
            w = rng.uniform(120, 260)
            mid = x + w / 2
            top = rng.uniform(585, 640) if abs(mid - W / 2) < 230 else rng.uniform(470, 610)
            block(x, x + w, top, 712, rng)
            if rng.random() < 0.35 and w > 150 and abs(mid - W / 2) > 230:
                ww = w * rng.uniform(0.4, 0.55)
                block(mid - ww / 2, mid + ww / 2, top - rng.uniform(45, 80), top + 4, rng)
            if rng.random() < 0.45:
                dxo = rng.uniform(-w * 0.3, w * 0.3)
                lights.append((mid + dxo - 8, 712 - 30, mid + dxo + 8, 712))
            if rng.random() < 0.4:
                wx = rng.uniform(x + 20, x + w - 20)
                lights.append((wx - 4, top + 40, wx + 4, top + 50))
            x += w + rng.uniform(-10, 30)
        for (px, h0) in ((330, 300), (1880, 280), (2330, 320)):
            fork = (px + 8, 712 - h0 * 0.62)
            cv2.line(m, (int(px * S2 * 16), int(712 * S2 * 16)), (int(fork[0] * S2 * 16), int(fork[1] * S2 * 16)), 255, 14 * S2 // 2, cv2.LINE_AA, 4)
            for bx, by in ((px - 34, 712 - h0), (px + 46, 712 - h0 * 0.95)):
                cv2.line(m, (int(fork[0] * S2 * 16), int(fork[1] * S2 * 16)), (int(bx * S2 * 16), int(by * S2 * 16)), 255, 10 * S2 // 2, cv2.LINE_AA, 4)
                for k in range(26):
                    a = TAU * k / 26 + rng.uniform(-0.08, 0.08)
                    Lf = rng.uniform(52, 76)
                    ex, ey = bx + Lf * math.cos(a), by + Lf * (0.75 * math.sin(a) + 0.35)
                    nx, ny = -math.sin(a) * 4.5, math.cos(a) * 4.5
                    poly([(bx + nx, by + ny), (bx - nx, by - ny), (ex, ey)])
        for (x0, y0, x1, y1) in lights:
            poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], glow, 255)
        M = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(f32) / 255
        G = cv2.resize(glow, (W, H), interpolation=cv2.INTER_AREA).astype(f32) / 255
        self.M = M
        self.lights = G * M
        self.lights_glow = cv2.GaussianBlur(G, (0, 0), 10)
        above = np.roll(M, 3, 0)
        sx, sy = self.SUN
        ds = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2)
        self.rim = cv2.GaussianBlur(np.clip(M - above, 0, 1), (0, 0), 0.8) * np.exp(-ds / 750)
        gy = Y / 712
        stops = [(0.0, (0.05, 0.025, 0.15)), (0.33, (0.28, 0.06, 0.30)), (0.6, (0.82, 0.24, 0.22)),
                 (0.82, (1.0, 0.55, 0.20)), (1.0, (1.0, 0.80, 0.42))]
        sky = np.zeros((H, W, 3), f32)
        for (a0, c0), (a1, c1) in zip(stops, stops[1:]):
            k = np.clip((gy - a0) / (a1 - a0), 0, 1)[..., None]
            msk = ((gy >= a0) & (gy <= a1))[..., None] if a1 < 1.0 else (gy >= a0)[..., None]
            sky = np.where(msk, lerp(C(*c0), C(*c1), k), sky)
        cl = pnoise(H, W, 7, 71, sx=9, sy=1) * 0.7 + pnoise(H, W, 20, 72, sx=6, sy=1) * 0.5
        band = np.exp(-((gy - 0.42) / 0.17) ** 2)
        clouds = sstep(0.4, 1.5, cl) * band
        sky = sky * (1 - 0.25 * clouds[..., None]) + (clouds * 0.32)[..., None] * C(1.0, 0.5, 0.42)
        self.sky = sky.astype(f32)
        self.ds, self.ang = ds, np.arctan2(Y - sy, X - sx)
        rng = np.random.default_rng(9)
        self.birds = [(rng.uniform(90, 330), rng.random(), rng.uniform(9, 15), int(rng.integers(10, 15)), rng.random())
                      for _ in range(7)]

    def frame(self, t):
        e = env(t)
        img = self.sky.copy()
        ds, ang = self.ds, self.ang
        rays = ((0.5 + 0.5 * np.cos(14 * ang + TAU * 2 * t)) ** 10
                + 0.6 * (0.5 + 0.5 * np.cos(9 * ang - TAU * t)) ** 14) * np.exp(-ds / 850)
        img += (rays * (0.18 + 0.45 * e))[..., None] * C(1.0, 0.72, 0.38)
        sun = np.clip((125 - ds) / 1.5 + 0.5, 0, 1)
        img += (np.exp(-(ds / 240) ** 2) * (0.45 + 0.45 * e) + np.exp(-(ds / 700) ** 2) * 0.2)[..., None] * C(1.0, 0.66, 0.30)
        img += (sun * (0.75 + 0.25 * e))[..., None] * (C(1.0, 0.93, 0.70) - img)
        sil = C(0.045, 0.018, 0.03)
        img = img * (1 - self.M[..., None]) + sil * self.M[..., None]
        img += (self.rim * (1.2 + 0.8 * e))[..., None] * C(1.0, 0.58, 0.25)
        flick = 0.85 + 0.15 * math.sin(TAU * 3 * t)
        img += (self.lights * flick)[..., None] * C(1.0, 0.62, 0.22) + (self.lights_glow * 0.35 * flick)[..., None] * C(1.0, 0.5, 0.15)
        bm = np.zeros((H, W), np.uint8)
        for (y, off, sz, flaps, ph) in self.birds:
            x = W + 80 - (W + 160) * ((t + off) % 1)
            fl = math.sin(TAU * (flaps * t + ph))
            pts = [(x - sz, y - sz * 0.45 * fl), (x - sz * 0.4, y - sz * 0.05), (x, y + sz * 0.18),
                   (x + sz * 0.4, y - sz * 0.05), (x + sz, y - sz * 0.45 * fl)]
            cv2.polylines(bm, [np.round(np.array(pts) * 16).astype(np.int32)], False, 255, 2, cv2.LINE_AA, 4)
        img *= (1 - 0.85 * bm.astype(f32)[..., None] / 255)
        return bloom(img, 0.75, 0.5, 30)


# =========================================================================================================== WORSHIP
class Shuni:
    """Worship 1: shuni, the shiny beaten indigo cloth of Kano, folding slowly with a soft metallic sheen."""
    title = "Hausa Worship 1 - Shuni indigo cloth"
    frames = 960

    def setup(self):
        w, h = W // 2, H // 2
        rng = np.random.default_rng(21)
        # long folds, nearly parallel, running down the cloth at a slant; each fold swells and fades along its length
        self.a0 = 0.30
        self.comps = []
        for lam, slope, cyc in ((95, 0.55, 1), (150, 0.48, -1), (230, 0.40, 1), (340, 0.32, -1), (60, 0.18, 2)):
            k = TAU / lam
            da = rng.uniform(-0.06, 0.06)
            Lm = rng.uniform(260, 560)
            self.comps.append((f32(slope / k), f32(k), da, cyc, rng.uniform(0, TAU), f32(TAU / Lm), rng.uniform(0, TAU),
                               1 if rng.random() < 0.5 else -1))
        X, Y = grid()
        self.weave = (0.94 + 0.04 * np.sin(X * (TAU / 3)) * np.sin(Y * (TAU / 3)) + 0.03 * pnoise(H, W, 1.2, 22)).astype(f32)
        self.hgrid = grid(w, h)

    def frame(self, t):
        X, Y = self.hgrid
        hx = np.zeros_like(X)
        hy = np.zeros_like(X)
        for A, k, da, cyc, ph, km, pm, cm in self.comps:
            ca, sa = math.cos(self.a0 + da), math.sin(self.a0 + da)
            xp = X * ca + Y * sa                 # across the folds
            yp = -X * sa + Y * ca                # along the folds
            arg = k * xp + f32(TAU * cyc * t + ph)
            marg = km * yp + f32(TAU * cm * t + pm)
            amp = A * (0.62 + 0.38 * np.sin(marg))
            dxp = amp * k * np.cos(arg)          # slope across the fold
            dyp = A * 0.38 * km * np.cos(marg) * np.sin(arg)
            hx += dxp * ca - dyp * sa
            hy += dxp * sa + dyp * ca
        nn = np.sqrt(hx * hx + hy * hy + 1)
        nx, ny, nz = -hx / nn, -hy / nn, 1 / nn
        Ld = C(-0.62, -0.30, 0.72)
        Ld /= np.linalg.norm(Ld)
        Hd = Ld + C(0, 0, 1)
        Hd /= np.linalg.norm(Hd)
        dif = np.clip(nx * Ld[0] + ny * Ld[1] + nz * Ld[2], 0, 1)
        hdot = np.clip(nx * Hd[0] + ny * Hd[1] + nz * Hd[2], 0, 1)
        h2 = hdot * hdot
        h4 = h2 * h2
        h8 = h4 * h4
        h24 = h8 * h8 * h8
        sky = 0.7 + 0.4 * np.exp(-(((X - 250) / 900) ** 2 + ((Y + 50) / 500) ** 2))
        col = (C(0.03, 0.045, 0.21) * ((0.12 + 1.15 * dif) * sky)[..., None]
               + (h4 * h2 * 0.32 * sky)[..., None] * C(0.18, 0.24, 0.78)
               + (h24 * 0.42)[..., None] * C(0.68, 0.58, 0.95))
        img = cv2.resize(col, (W, H), interpolation=cv2.INTER_CUBIC) * self.weave[..., None]
        return bloom(img, 0.55, 0.35, 30)


class SahelDawn:
    """Worship 2: dawn over the Sahel: harmattan haze drifting slowly past a quiet Hausa village (flat-roofed mud houses
    with zanko horns, round thatched huts), doum palms, a baobab and acacias."""
    title = "Hausa Worship 2 - Sahel dawn, harmattan"
    frames = 960
    SUN = (W * 0.70, 612.0)
    DRIFT = 420          # pixels the haze drifts over the loop

    def setup(self):
        X, Y = grid()
        S2 = 2
        rng = np.random.default_rng(201)

        def canvas():
            return np.zeros((H * S2, W * S2), np.uint8)

        def P(x, y):
            return int(round(x * S2 * 16)), int(round(y * S2 * 16))

        def poly(img, pts):
            cv2.fillPoly(img, [np.round(np.array(pts, np.float64) * S2 * 16).astype(np.int32)], 255, cv2.LINE_AA, shift=4)

        def ell(img, cx, cy, ax, ay):
            cv2.ellipse(img, P(cx, cy), (int(ax * S2 * 16), int(ay * S2 * 16)), 0, 0, 360, 255, -1, cv2.LINE_AA, 4)

        def line(img, p, q, wd):
            cv2.line(img, P(*p), P(*q), 255, max(1, int(round(wd * S2))), cv2.LINE_AA, 4)

        def down(m):
            return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(f32) / 255

        # far ridge with the village on it, left of the sun
        far = canvas()
        xs = np.linspace(-20, W + 20, 90)
        ridge = 634 + 9 * np.sin(xs / 230 + 1.0) + 5 * np.sin(xs / 83)
        poly(far, [(x, y) for x, y in zip(xs, ridge)] + [(W + 20, H), (-20, H)])
        x = 240.0
        while x < 1180:
            if rng.random() < 0.35:     # a round hut with a thatched cone roof
                r = rng.uniform(11, 16)
                poly(far, [(x, 642), (x, 628), (x + 2 * r, 628), (x + 2 * r, 642)])
                poly(far, [(x - 3, 629), (x + r, 629 - r * 1.25), (x + 2 * r + 3, 629)])
                x += 2 * r + rng.uniform(6, 26)
            else:                        # a flat-roofed mud house with zanko horns at its corners
                w = rng.uniform(28, 56)
                top = 632 - rng.uniform(12, 28)
                poly(far, [(x, 642), (x, top), (x + w, top), (x + w, 642)])
                for hx, side in ((x + 2, -1), (x + w - 2, 1)):
                    poly(far, [(hx - 2.5, top + 1), (hx + 2.5, top + 1), (hx + side * 2, top - rng.uniform(6, 9))])
                x += w + rng.uniform(4, 28)
        # middle ground: a baobab, acacias, doum palms and scrub
        mid = canvas()
        xs = np.linspace(-20, W + 20, 90)
        gl = 694 + 7 * np.sin(xs / 170 + 2.0) + 4 * np.sin(xs / 61)
        poly(mid, [(x, y) for x, y in zip(xs, gl)] + [(W + 20, H), (-20, H)])
        bx = 560                         # the baobab: a fat bottle trunk and a wide crown of bare, forking limbs
        poly(mid, [(bx - 36, 700), (bx - 40, 660), (bx - 34, 610), (bx - 24, 578), (bx + 24, 578), (bx + 34, 610),
                   (bx + 40, 660), (bx + 36, 700)])

        def limb(x, y, ang, L, wd, depth):
            ex, ey = x + L * math.cos(ang), y - L * math.sin(ang)
            line(mid, (x, y), (ex, ey), wd)
            if depth:
                for da in (-0.42, 0.38):
                    limb(ex, ey, ang + da + rng.uniform(-0.12, 0.12), L * rng.uniform(0.55, 0.7), max(wd * 0.6, 1.6), depth - 1)

        for ang, L in ((2.75, 78), (2.35, 70), (1.95, 58), (1.6, 50), (1.25, 60), (0.85, 72), (0.42, 80)):
            limb(bx + 18 * math.cos(ang), 582, ang, L, 9, 2)
        for ax_, top in ((1330, 600), (2390, 612)):
            line(mid, (ax_, 700), (ax_ - 4, top + 26), 6)
            line(mid, (ax_ - 4, top + 26), (ax_ - 40, top + 8), 3)
            line(mid, (ax_ - 4, top + 26), (ax_ + 36, top + 6), 3)
            ell(mid, ax_ - 2, top, 82, 14)
            ell(mid, ax_ - 30, top + 6, 40, 9)
            ell(mid, ax_ + 30, top + 4, 44, 9)
        for (px, h0) in ((1860, 230), (2080, 205)):
            fork = (px + 6, 700 - h0 * 0.6)
            line(mid, (px, 700), fork, 7)
            for (cx_, cy_) in ((px - 30, 700 - h0), (px + 38, 700 - h0 * 0.94)):
                line(mid, fork, (cx_, cy_), 5)
                for k in range(22):
                    a = TAU * k / 22 + rng.uniform(-0.08, 0.08)
                    Lf = rng.uniform(40, 58)
                    ex, ey = cx_ + Lf * math.cos(a), cy_ + Lf * (0.7 * math.sin(a) + 0.3)
                    nx, ny = -math.sin(a) * 3.5, math.cos(a) * 3.5
                    poly(mid, [(cx_ + nx, cy_ + ny), (cx_ - nx, cy_ - ny), (ex, ey)])
        for _ in range(26):
            sx_ = rng.uniform(0, W)
            ell(mid, sx_, 694 + rng.uniform(-2, 4), rng.uniform(14, 40), rng.uniform(6, 13))
        near = canvas()
        xs = np.linspace(-20, W + 20, 60)
        nl = 738 + 6 * np.sin(xs / 140) + 4 * np.sin(xs / 47 + 1)
        poly(near, [(x, y) for x, y in zip(xs, nl)] + [(W + 20, H), (-20, H)])
        self.far, self.mid, self.near = down(far), down(mid), down(near)

        gy = Y / H
        stops = [(0.0, (0.06, 0.07, 0.20)), (0.35, (0.30, 0.22, 0.42)), (0.62, (0.85, 0.55, 0.50)),
                 (0.80, (1.0, 0.76, 0.55)), (1.0, (1.0, 0.86, 0.64))]
        sky = np.zeros((H, W, 3), f32)
        for (a0, c0), (a1, c1) in zip(stops, stops[1:]):
            k = np.clip((gy - a0) / (a1 - a0), 0, 1)[..., None]
            msk = ((gy >= a0) & (gy <= a1))[..., None]
            sky = np.where(msk, lerp(C(*c0), C(*c1), k), sky)
        self.sky = sky.astype(f32)
        sx, sy = self.SUN
        ds = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2)
        self.ds, self.ang = ds, np.arctan2(Y - sy, X - sx)
        self.glow = (np.exp(-(ds / 260) ** 2) * 0.5 + np.exp(-(ds / 820) ** 2) * 0.22).astype(f32)
        self.sun = np.clip((62 - ds) / 1.5 + 0.5, 0, 1).astype(f32)
        hor = lerp(C(1.0, 0.80, 0.60), C(0.52, 0.32, 0.38), 0.55)
        rim = np.clip(self.far - np.roll(self.far, 2, 0), 0, 1) * np.exp(-ds / 520)
        self.farcol = (hor * (1 - 0.15 * gy)[..., None] + (rim * 0.9)[..., None] * C(1.0, 0.72, 0.45)).astype(f32)
        self.midcol, self.nearcol = C(0.17, 0.085, 0.11), C(0.05, 0.03, 0.05)
        self.hz = (0.7 * pnoise(H, W, 5, 205, sx=12, sy=1) + 0.5 * pnoise(H, W, 18, 206, sx=5, sy=1)).astype(f32)
        self.hb = (np.exp(-((Y - 610) / 110) ** 2) * 0.95 + 0.30 * np.exp(-((Y - 330) / 80) ** 2)).astype(f32)
        self.hb2 = np.exp(-((Y - 700) / 60) ** 2).astype(f32)
        self.birds = [(rng.uniform(170, 380), rng.random(), rng.uniform(7, 11), int(rng.integers(3, 6)), rng.random())
                      for _ in range(5)]

    def frame(self, t):
        img = self.sky.copy()
        br = 0.92 + 0.08 * math.sin(TAU * t)
        rays = (0.5 + 0.5 * np.cos(10 * self.ang + TAU * t)) ** 6 * np.exp(-self.ds / 700)
        img += (self.glow * br + rays * 0.06 * br)[..., None] * C(1.0, 0.70, 0.40)
        img += self.sun[..., None] * (C(1.0, 0.93, 0.74) - img)
        img = img * (1 - self.far[..., None]) + self.farcol * self.far[..., None]
        sA, sB = int(round(self.DRIFT * t)), int(round(self.DRIFT * (t - 1)))
        wA, wB = math.cos(math.pi * t / 2) ** 2, math.sin(math.pi * t / 2) ** 2
        n = (np.roll(self.hz, sA, 1) * wA + np.roll(self.hz, sB, 1) * wB) / math.sqrt(wA * wA + wB * wB)
        haze = np.clip(self.hb * (0.55 + 0.30 * n), 0, 1) * 0.55
        hcol = C(1.0, 0.80, 0.62)
        img += (hcol - img) * haze[..., None]
        img = img * (1 - self.mid[..., None]) + self.midcol * self.mid[..., None]
        img += (hcol * 0.6 - img) * (self.hb2 * 0.10)[..., None]
        img = img * (1 - self.near[..., None]) + self.nearcol * self.near[..., None]
        bm = np.zeros((H, W), np.uint8)
        for (y, off, sz, flaps, ph) in self.birds:
            x = W + 100 - (W + 200) * ((t + off) % 1)
            y = y + 10 * math.sin(TAU * (t + ph))
            fl = math.sin(TAU * (flaps * t + ph))
            pts = [(x - sz, y - sz * 0.4 * fl), (x - sz * 0.4, y - sz * 0.05), (x, y + sz * 0.15),
                   (x + sz * 0.4, y - sz * 0.05), (x + sz, y - sz * 0.4 * fl)]
            cv2.polylines(bm, [np.round(np.array(pts) * 16).astype(np.int32)], False, 255, 2, cv2.LINE_AA, 4)
        img *= (1 - 0.6 * bm.astype(f32)[..., None] / 255)
        return bloom(img, 0.7, 0.35, 30)


class ZaureWall:
    """Worship 3: a carved Hausa entrance-hall wall (zayyana: zigzag bands, ribs and a diamond lattice with small round
    bosses in the middle panel; no emblem), in slow, warm dusk light."""
    title = "Hausa Worship 3 - Zaure wall, carved dusk"
    frames = 960

    def setup(self):
        X, Y = grid()
        h = 2.6 * pnoise(H, W, 40, 41) + 0.7 * pnoise(H, W, 4, 42) + 0.3 * pnoise(H, W, 1.2, 43)
        cx, cy = W / 2, H * 0.5

        def tube(D, w, hgt):
            q = np.clip(D / w, 0, 1)
            return hgt * np.sqrt(np.clip(1 - q * q, 0, 1))

        relief = np.zeros((H, W), f32)
        # the middle panel: a lattice of diamonds with a small round boss in each
        inside_c = (np.abs(X - cx) < 368) & (Y > 168) & (Y < 600)
        Pd = 112.0
        d1, d2 = ((X - cx) + (Y - cy)) / Pd, ((X - cx) - (Y - cy)) / Pd
        lat = np.minimum(np.abs(d1 - np.round(d1)), np.abs(d2 - np.round(d2))) * Pd / 1.414
        relief = np.maximum(relief, tube(lat, 6, 6.0) * inside_c)
        g1, g2 = d1 - np.floor(d1) - 0.5, d2 - np.floor(d2) - 0.5
        relief = np.maximum(relief, tube(np.sqrt(g1 * g1 + g2 * g2) * Pd / 1.414, 11, 6.5) * inside_c)
        mid_band = np.abs(X - cx) < 372
        for yy in (150, 618):
            relief = np.maximum(relief, tube(np.abs(Y - yy), 6, 6.0) * mid_band)
        for side in (-1, 1):
            xa, xb = cx + side * 390, cx + side * 1190
            x0, x1 = min(xa, xb), max(xa, xb)
            for xp in (xa, xb):
                relief = np.maximum(relief, tube(np.abs(X - xp), 17, 12.0) * (Y > 120) * (Y < 650))
            inside = (X > x0 + 20) & (X < x1 - 20)
            for k, yy in enumerate((230, 384, 538)):
                z = (X - x0) / 110 + 0.5 * k
                yp = yy + 42 * (4 * np.abs(z % 1 - 0.5) - 1)
                relief = np.maximum(relief, tube(np.abs(Y - yp) * 0.79, 9, 7.0) * inside)
            for yy in (150, 618):
                relief = np.maximum(relief, tube(np.abs(Y - yy), 6, 6.0) * inside)
        z = X / 64
        teeth = (Y > 30) & (Y < 96)
        tw = (1 - (Y - 30) / 66) * 0.5 - np.abs(z % 1 - 0.5)
        relief = np.maximum(relief, teeth * sstep(-0.02, 0.04, tw) * 7.0)
        relief = np.maximum(relief, tube(np.abs(Y - 690), 14, 10.0))
        relief = np.maximum(relief, tube(np.abs(Y - 20), 8, 7.0))
        h = cv2.GaussianBlur(h + relief, (0, 0), 1.4)
        gy, gx = np.gradient(h)
        k = 0.9
        nn = np.sqrt((gx * k) ** 2 + (gy * k) ** 2 + 1)
        self.nx, self.ny, self.nz = -gx * k / nn, -gy * k / nn, 1 / nn
        self.ao = np.clip((cv2.GaussianBlur(h, (0, 0), 14) - h) / 5.0, 0, 1)
        alb = C(0.70, 0.43, 0.26) * (0.88 + 0.12 * pnoise(H, W, 25, 44) + 0.05 * pnoise(H, W, 3, 45))[..., None]
        alb = lerp(alb, C(0.80, 0.58, 0.40), (np.clip(relief / 10, 0, 1) * 0.35)[..., None])
        self.alb = alb.astype(f32)
        rng = np.random.default_rng(46)
        self.motes = [(rng.uniform(0, W), rng.random(), rng.uniform(1.5, 3.5), rng.random()) for _ in range(34)]

    def frame(self, t):
        X, Y = grid()
        az = math.pi + 0.45 * math.sin(TAU * t)
        el = 0.42 + 0.10 * math.sin(TAU * t + 1.3)
        lx, ly, lz = math.cos(az) * math.cos(el), math.sin(az) * math.cos(el) * 0.6 - 0.35 * math.cos(el), math.sin(el)
        n = math.sqrt(lx * lx + ly * ly + lz * lz)
        lx, ly, lz = lx / n, ly / n, lz / n
        shade = np.clip(self.nx * lx + self.ny * ly + self.nz * lz, 0, 1)
        px = W / 2 + 520 * math.sin(TAU * t)
        pool = 0.45 + 0.75 * np.exp(-(((X - px) / 950) ** 2 + ((Y - 300) / 700) ** 2))
        light = C(0.20, 0.16, 0.24) + (shade * pool)[..., None] * C(1.0, 0.70, 0.42)
        img = self.alb * light * (1 - 0.55 * self.ao)[..., None]
        for (x0, off, sz, ph) in self.motes:
            y = H + 20 - (H + 40) * ((t + off) % 1)
            x = x0 + 30 * math.sin(TAU * (t + ph))
            sl, u, v, dx, dy = local(x, y, 1.0, 0.0, sz * 3)
            if u.size == 0:
                continue
            img[sl] += (np.exp(-(dx * dx + dy * dy) / (sz * sz)) * 0.25 * (0.5 + 0.5 * math.sin(TAU * (t + ph))))[..., None] * C(1.0, 0.8, 0.5)
        return img


LOOKS = {"p1": Kakaki, "p2": Riga, "p3": Lifidi, "p4": Kwarya, "p5": Skyline,
         "w1": Shuni, "w2": SahelDawn, "w3": ZaureWall}
_CACHE = {}


def get(name):
    if name not in _CACHE:
        look = LOOKS[name]()
        look.setup()
        _CACHE[name] = look
    return _CACHE[name]


def work(job):
    name, i = job
    look = get(name)
    return finish(look.frame(i / look.frames), seed=i).tobytes()


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    cv2.setNumThreads(1)


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def render(names, workers):
    from multiprocessing import Pool
    import psutil
    os.makedirs(OUT, exist_ok=True)
    for name in names:
        cls = LOOKS[name]
        n = cls.frames
        mov, mp4 = os.path.join(OUT, cls.title + ".mov"), os.path.join(OUT, cls.title + " (spare).mp4")
        tmov, tmp4 = mov + ".part", mp4 + ".part"
        only_mp4 = os.environ.get("HB_MP4_ONLY") == "1"      # remake just the spare .mp4
        cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-"]
        if not only_mp4:
            cmd += ["-map", "0", "-c:v", "dxv", "-pix_fmt", "rgba", "-f", "mov", tmov]
        cmd += ["-map", "0", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium",
                "-crf", "15", "-x264-params", f"keyint={n}:min-keyint={n}:scenecut=0", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
                "-f", "mp4", tmp4]
        t0 = time.time()
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            psutil.Process(p.pid).nice(psutil.IDLE_PRIORITY_CLASS)
        except Exception:
            pass
        with Pool(workers, initializer=idle) as pool:
            for k, buf in enumerate(pool.imap(work, [(name, i) for i in range(n)], chunksize=2)):
                p.stdin.write(buf)
                if k % 120 == 0:
                    print(f"{cls.title}: frame {k}/{n}  {time.time() - t0:.0f}s", flush=True)
        p.stdin.close()
        if p.wait() != 0:
            raise SystemExit(f"ffmpeg failed on {cls.title}")
        if not only_mp4:
            os.replace(tmov, mov)
        os.replace(tmp4, mp4)
        print(f"done {cls.title} in {time.time() - t0:.0f}s", flush=True)


def preview(folder, names):
    os.makedirs(folder, exist_ok=True)
    rows = []
    for name in names:
        look = get(name)
        t0 = time.time()
        a = look.frame(0.0)
        dt = time.time() - t0
        b = look.frame(1.0)
        seam = float(np.abs(a - b).max())
        mid = look.frame(0.37)
        print(f"{name}: {look.title}  {dt * 1000:.0f} ms/frame  seam diff {seam:.4f}", flush=True)
        for tag, img in (("a", a), ("b", mid)):
            u8 = finish(img)
            cv2.imwrite(os.path.join(folder, f"{name}-{tag}.png"), cv2.cvtColor(u8, cv2.COLOR_RGB2BGR))
        small = [cv2.resize(finish(x), (1280, 384), interpolation=cv2.INTER_AREA) for x in (a, mid)]
        rows.append(np.hstack(small))
    sheet = np.vstack(rows)
    cv2.imwrite(os.path.join(folder, "sheet.png"), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR))


if __name__ == "__main__":
    args = sys.argv[1:]
    idle()
    if args and args[0] == "--preview":
        names = args[2:] or list(LOOKS)
        preview(args[1], names)
    else:
        names = list(LOOKS) if args == ["all"] else args
        render(names, int(os.environ.get("HB_WORKERS", "8")))
