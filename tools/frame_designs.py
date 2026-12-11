"""New designs for the light round the wall (9 Dec, to choose from; preview only, nothing goes to Resolume).

Five ways to frame the wall, each drawn in 3D with real light: shaded glass, bulbs, depth and metal.

  1 Neon glass tube   a glass tube with a white-hot core, the coloured gas glowing round it, the glass catching the
                      light on its top edge, and the glow spilling onto the wall. Energy runs through it on the beat.
  2 Marquee bulbs     round glass bulbs in a thin chrome rail, as round a theatre sign: each bulb shaded like a little
                      ball, with its filament and a reflection. Praise: the classic running chase; Worship: candle-soft.
  3 Cove light        the wall looks set into a recess with hidden lights behind its edge: a fine bright lip, and light
                      washing in over the wall and fading, as in a well-lit building. The quietest of the five.
  4 Infinity mirror   small lights and their reflections going back into the wall, five frames deep, like an infinity
                      mirror. The run of light goes in and comes back out.
  5 Gilded frame      a carved gold frame (a rounded bead, a hollow, a row of small pearls) with a shadow on the wall
                      inside it; a gleam of light travels round the gold, and a thin line of the loop's colour glows
                      inside. The only solid one: it would play with its own see-through edges (HAP Alpha).

Every design takes the loop's colour (the app's own rope colour). Praise shows the "chase" moment (120 BPM here),
Worship the "breathe" one.

    python tools/frame_designs.py [folder] [web]    stills, corner close-ups and two clips, into the folder

Runs at idle priority with one thread: ProPresenter, Resolume and Praise Lyrics always come first.
"""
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
import rope_frames as rf          # noqa: E402  (the loops, the lyrics overlay, today's rope for comparison)
from looppics import rope_colour  # noqa: E402

W, H = rf.W, rf.H
f32 = np.float32
TAU, BEAT = rf.TAU, rf.BEAT
WHITE = np.ones(3, f32)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def unit(*v):
    v = np.array(v, f32)
    return v / np.linalg.norm(v)


def vivid(col, k=1.2):
    """The loop colour a little richer, for coloured glass and gas."""
    c = np.array(col, f32)
    m = c.max()
    return np.clip(m - (m - c) * k, 0, 1)


def mix(a, b, k):
    return a + (b - a) * k


# ------------------------------------------------------------------------------------------------------ the frame's shape
class Geo:
    """For every pixel: its distance d from a rounded rectangle round the wall (+ towards the screen edge, - into the
    wall), how far along the frame its nearest point is (s, from the bottom centre; u the short way, 0 at the bottom
    centre to 1 at the top centre; o the whole way round, 0..1), and the frame's outward normal and its direction."""

    def __init__(self, scale, inset, radius):
        self.S = scale
        w, h = round(W * scale), round(H * scale)
        i, r = inset * scale, radius * scale
        self.w, self.h, self.i, self.r = w, h, i, r
        yy, xx = np.mgrid[0:h, 0:w].astype(f32)
        xx += 0.5
        yy += 0.5
        x0, x1, y0, y1 = i + r, w - i - r, i + r, h - i - r
        cx, cy = np.clip(xx, x0, x1), np.clip(yy, y0, y1)
        vx, vy = xx - cx, yy - cy
        vl = np.sqrt(vx * vx + vy * vy)
        out = vl > 1e-4
        dl, dr, dt, db = xx - i, (w - i) - xx, yy - i, (h - i) - yy
        e = np.argmin(np.stack([dl, dr, dt, db]), axis=0)
        m = np.minimum(np.minimum(dl, dr), np.minimum(dt, db))
        safe = np.maximum(vl, 1e-4)
        nx = np.where(out, vx / safe, np.select([e == 0, e == 1], [-1.0, 1.0], 0.0)).astype(f32)
        ny = np.where(out, vy / safe, np.select([e == 2, e == 3], [-1.0, 1.0], 0.0)).astype(f32)
        self.d = np.where(out, vl - r, -m).astype(f32)
        qx = np.where(out, cx + r * nx, np.select([e == 0, e == 1], [i, w - i], xx))
        qy = np.where(out, cy + r * ny, np.select([e == 2, e == 3], [i, h - i], yy))
        corner = out & ((xx < x0) | (xx > x1)) & ((yy < y0) | (yy > y1))
        a = np.arctan2(ny, nx)
        lh, lv, arc = w - 2 * i - 2 * r, h - 2 * i - 2 * r, math.pi * r / 2
        lb = lh / 2
        total = 2 * lh + 2 * lv + 4 * arc
        s = np.zeros_like(self.d)
        st = ~corner
        s = np.where(st & (ny > 0.5), np.where(qx >= w / 2, qx - w / 2, total - (w / 2 - qx)), s)
        s = np.where(st & (nx > 0.5), lb + arc + (y1 - qy), s)
        s = np.where(st & (ny < -0.5), lb + 2 * arc + lv + (x1 - qx), s)
        s = np.where(st & (nx < -0.5), lb + 3 * arc + lv + lh + (qy - y0), s)
        s = np.where(corner & (nx > 0) & (ny > 0), lb + r * (math.pi / 2 - a), s)
        s = np.where(corner & (nx > 0) & (ny <= 0), lb + arc + lv + r * (-a), s)
        s = np.where(corner & (nx <= 0) & (ny < 0), lb + 2 * arc + lv + lh + r * (-math.pi / 2 - a), s)
        s = np.where(corner & (nx <= 0) & (ny >= 0), lb + 3 * arc + 2 * lv + lh + r * (math.pi - a), s)
        self.s = np.mod(s, total).astype(f32)
        self.total = total
        self.u = (np.minimum(self.s, total - self.s) / (total / 2)).astype(f32)
        self.o = (self.s / total).astype(f32)
        self.nx, self.ny = nx, ny
        self.tx, self.ty = ny, -nx


def path_points(scale, inset, radius, n):
    """n points evenly round a rounded rectangle, from the bottom centre: places (n, 2), u (short way) and o (round)."""
    w, h, i, r = W * scale, H * scale, inset * scale, radius * scale
    lh, lv, arc = w - 2 * i - 2 * r, h - 2 * i - 2 * r, math.pi * r / 2
    total = 2 * lh + 2 * lv + 4 * arc
    segs = [("l", (w / 2, h - i), (w - i - r, h - i)), ("a", (w - i - r, h - i - r), math.pi / 2, 0.0),
            ("l", (w - i, h - i - r), (w - i, i + r)), ("a", (w - i - r, i + r), 0.0, -math.pi / 2),
            ("l", (w - i - r, i), (i + r, i)), ("a", (i + r, i + r), -math.pi / 2, -math.pi),
            ("l", (i, i + r), (i, h - i - r)), ("a", (i + r, h - i - r), math.pi, math.pi / 2),
            ("l", (i + r, h - i), (w / 2, h - i))]

    def at(s):
        for sg in segs:
            if sg[0] == "l":
                (ax, ay), (bx, by) = sg[1], sg[2]
                ln = math.hypot(bx - ax, by - ay)
                if s <= ln:
                    k = s / ln if ln else 0
                    return ax + (bx - ax) * k, ay + (by - ay) * k
                s -= ln
            else:
                (cx, cy), a0, a1 = sg[1], sg[2], sg[3]
                if s <= arc:
                    q = a0 + (a1 - a0) * s / arc
                    return cx + r * math.cos(q), cy + r * math.sin(q)
                s -= arc
        return w / 2, h - i

    s_all = np.arange(n) * total / n
    pts = np.array([at(s) for s in s_all], f32)
    return pts, (np.minimum(s_all, total - s_all) / (total / 2)).astype(f32), (s_all / total).astype(f32)


def blur(img, sig):
    """A Gaussian blur; wide ones are done small and scaled back up (much quicker, the same look)."""
    if sig <= 6:
        return cv2.GaussianBlur(img, (0, 0), sig)
    h, w = img.shape[:2]
    f = int(min(8, max(2, sig // 3)))
    small = cv2.resize(img, (max(1, w // f), max(1, h // f)), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), sig / f)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)


def bloom(em, S, sigs, ws):
    out = np.zeros_like(em)
    for sg, wt in zip(sigs, ws):
        out += blur(em, sg * S) * wt
    return out


# ------------------------------------------------------------------------------------------------------------ the timing
def run(u, t, width=0.03, tail=0.10):
    """The run of light from the bottom centre up both sides on every "1", meeting at the top at the end of the bar
    (as today's rope chase), and the lift on every beat."""
    bar = 4 * BEAT
    head = rf.run_head((t % bar) / bar)
    ahead = np.exp(-((u - head) / width) ** 2)
    behind = np.exp(-np.maximum(head - u, 0) / tail) * (u <= head)
    beat = math.exp(-((t % BEAT) / BEAT) * 6)
    return np.maximum(ahead, behind).astype(f32), beat


def breath(t):
    return 0.5 - 0.5 * math.cos(TAU * t / 8.0)


# ----------------------------------------------------------------------------------------------------------- the designs
class Design:
    name, note = "", ""
    solid = False

    def render(self, t, mode, col):
        """{"add": light added (h, w, 3)} and, for a solid frame, "alpha", "surface" and "shadow"."""
        raise NotImplementedError


class Neon(Design):
    name = "1  NEON GLASS TUBE"
    note = "glass tube, white-hot core, coloured glow spilling onto the wall"

    def __init__(self, S):
        self.S, self.g, self.rt = S, Geo(S, 26, 52), 11.0 * S
        g = self.g
        x = g.d / self.rt
        self.x, self.edge = x, smooth(1.0, 0.80, np.abs(x)).astype(f32)
        z = np.sqrt(np.clip(1 - x * x, 0, 1)).astype(f32)
        self.z = z
        Hh = unit(*(unit(-0.45, -0.80, 0.55) + np.array([0, 0, 1], f32)))
        nd = np.clip(g.nx * x * Hh[0] + g.ny * x * Hh[1] + z * Hh[2], 0, 1)
        H2 = unit(*(unit(0.35, 0.75, 0.55) + np.array([0, 0, 1], f32)))
        nd2 = np.clip(g.nx * x * H2[0] + g.ny * x * H2[1] + z * H2[2], 0, 1)
        self.spec = ((nd ** 70) * 0.70 + (nd2 ** 90) * 0.18) * self.edge
        self.rim = ((1 - z) ** 3) * self.edge * 0.22
        wall = np.abs(np.abs(x) - 1.18)                                # the glass sleeve's two walls
        self.sleeve = (np.exp(-(wall / 0.07) ** 2) * (0.10 + 0.22 * np.clip(-(g.nx * np.sign(x) * 0.45 + g.ny * np.sign(x) * 0.8), 0, 1))).astype(f32)

    def render(self, t, mode, col):
        g, S = self.g, self.S
        if mode == "praise":
            com, beat = run(g.u, t, 0.035, 0.12)
            B = 0.52 + 0.12 * beat + 0.55 * com + 0.012 * np.sin(TAU * 7.3 * t + g.o * 40)
        else:
            B = 0.26 + 0.12 * breath(t) + 0.05 * np.sin(TAU * (2 * g.o - t / 16.0))   # worship: softer
        c = vivid(col, 1.3)
        body = (B * (0.38 + 0.62 * self.z) * self.edge)[..., None] * c
        hot = (np.exp(-(self.x / 0.28) ** 2) * np.clip(B - 0.18, 0, 1) ** 1.3 * 0.9 * self.edge)[..., None] * mix(c, WHITE, 0.65)
        em = (body + hot).astype(f32)
        add = em + self.spec[..., None] * WHITE + self.rim[..., None] * mix(c, WHITE, 0.5) + self.sleeve[..., None] * mix(c, WHITE, 0.6)
        add += bloom(em, S, (5, 18, 55), (0.50, 0.42, 0.24))
        return {"add": add}


class Marquee(Design):
    name = "2  MARQUEE BULBS"
    note = "glass bulbs in a chrome rail, theatre chase; candle-soft in worship"

    def __init__(self, S):
        self.S = S
        g = self.g = Geo(S, 30, 54)
        self.n = 2 * round(g.total / (54 * S) / 2)
        sp = g.total / self.n
        k = np.floor(g.s / sp).astype(int) % self.n
        along = g.s - (k + 0.5) * sp
        self.k = k
        rb = self.rb = 12.5 * S
        rr = np.sqrt(along * along + g.d * g.d) / rb
        self.rr = rr.astype(f32)
        self.inside = smooth(1.0, 0.86, rr).astype(f32)
        self.z = np.sqrt(np.clip(1 - rr * rr, 0, 1)).astype(f32)
        ox, oy = along * g.tx + g.d * g.nx, along * g.ty + g.d * g.ny       # on the screen, from the bulb's centre
        self.spec = (np.exp(-((ox + 0.36 * rb) ** 2 + (oy + 0.40 * rb) ** 2) / (0.20 * rb) ** 2) * 0.60
                     + np.exp(-((ox - 0.30 * rb) ** 2 + (oy - 0.38 * rb) ** 2) / (0.16 * rb) ** 2) * 0.12) * self.inside
        self.glass = (0.07 * self.z + 0.18 * (1 - self.z) ** 3) * self.inside
        rd = np.abs(g.d) - (rb + 4.0 * S)
        self.rail = np.exp(-(rd / (1.1 * S)) ** 2).astype(f32)
        centres = (np.arange(self.n) + 0.5) * sp
        self.uk = (np.minimum(centres, g.total - centres) / (g.total / 2)).astype(f32)
        rng = np.random.default_rng(5)
        self.fk, self.pk = 0.15 + 0.25 * rng.random(self.n), rng.random(self.n) * TAU

    def bulbs(self, t, mode):
        if mode == "praise":
            half = BEAT / 2
            step = math.floor(t / half)
            tau = t - step * half
            idx = np.arange(self.n)
            now, before = (idx - step) % 3 == 0, (idx - step + 1) % 3 == 0
            b = 0.10 + 0.90 * (now * (1 - np.exp(-tau / 0.035)) + before * np.exp(-tau / 0.09))
            b = b + 0.35 * math.exp(-(t % (4 * BEAT)) / 0.15)                # every "1": all the bulbs flash
        else:
            b = 0.30 + 0.07 * np.sin(TAU * (self.fk * t) + self.pk) + 0.06 * breath(t)
        return np.clip(b, 0, 1.3).astype(f32)

    def render(self, t, mode, col):
        S = self.S
        bk = self.bulbs(t, mode)[self.k]
        warm = mix(vivid(col, 1.15), np.array([1.0, 0.86, 0.62], f32), 0.30)
        body = (bk * (0.30 + 0.70 * self.z ** 0.8) * self.inside)[..., None] * warm
        fil = (bk ** 1.2 * np.exp(-(self.rr / 0.33) ** 2) * self.inside)[..., None] * mix(warm, WHITE, 0.75)
        em = (body + fil).astype(f32)
        near = blur(em.mean(axis=2), 9 * S)
        rail = (self.rail * (0.12 + 1.8 * near))[..., None] * mix(WHITE * 0.85, warm, 0.35)
        add = em + (self.glass + self.spec)[..., None] * WHITE + rail
        add += bloom(em, S, (4, 14, 45), (0.50, 0.40, 0.20))
        return {"add": add}


class Cove(Design):
    name = "3  COVE LIGHT"
    note = "the wall set into a recess, hidden lights washing in from its edge"

    def __init__(self, S):
        self.S = S
        g = self.g = Geo(S, 9, 26)
        self.ph = (np.mod(g.s, 70 * S) / (70 * S) - 0.5).astype(f32)
        dist = np.clip(-g.d, 0, None)
        inward = (g.d < 0).astype(f32)
        self.wash = ((0.52 * np.exp(-dist / (40 * S)) + 0.24 * np.exp(-dist / (130 * S)))
                     * (0.80 + 0.20 * np.cos(TAU * self.ph) * np.exp(-dist / (80 * S))) * inward).astype(f32)
        self.near = np.exp(-dist / (10 * S)).astype(f32)
        self.lip = np.exp(-(g.d / (1.6 * S)) ** 2).astype(f32)
        self.face = ((g.d > 0) * np.exp(-np.clip(g.d, 0, None) / (4 * S)) * 0.22).astype(f32)

    def render(self, t, mode, col):
        g, S = self.g, self.S
        if mode == "praise":
            com, beat = run(g.u, t, 0.06, 0.14)
            B = 0.58 + 0.10 * beat + 0.50 * com
        else:
            B = 0.44 + 0.18 * breath(t) + 0.06 * np.sin(TAU * (3 * g.o - t / 16.0))
        c = np.array(col, f32)
        wash_c = c + (1 - c) * (0.35 * self.near)[..., None]
        lip = (self.lip * B * 0.95)[..., None] * mix(c, WHITE, 0.70)
        add = (self.wash * B)[..., None] * wash_c + lip + (self.face * B)[..., None] * c
        add += bloom(lip, S, (3,), (0.5,))
        return {"add": add.astype(f32)}


class Infinity(Design):
    name = "4  INFINITY MIRROR"
    note = "small lights and their reflections going five frames deep into the wall"

    def __init__(self, S):
        self.S = S
        self.w, self.h = round(W * S), round(H * S)
        total = 2 * (W - 28 - 68) + 2 * (H - 28 - 68) + 2 * math.pi * 34
        n = 2 * round(total / 25 / 2)
        self.layers = []
        inset = 14.0
        for k in range(6):
            pts, u, o = path_points(S, inset, 34 * 0.9 ** k, n)
            self.layers.append((pts, u, o, 0.66 ** k, (1.6 + 0.9 * k) * S, (7 + 2.5 * k) * S))
            inset += 13.0 * 0.78 ** k

    def splat(self, pts, b):
        img = np.zeros((self.h, self.w), f32)
        x, y = pts[:, 0], pts[:, 1]
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - x0, y - y0
        for dx, dy, wt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            np.add.at(img, (np.clip(y0 + dy, 0, self.h - 1), np.clip(x0 + dx, 0, self.w - 1)), b * wt)
        return img

    def render(self, t, mode, col):
        light = np.zeros((self.h, self.w), f32)
        for k, (pts, u, o, fade, sc, sh) in enumerate(self.layers):
            tk = t - 0.07 * k                                    # each reflection a moment later: the run goes in
            if mode == "praise":
                com, beat = run(u, tk, 0.022, 0.10)
                b = 0.32 + 0.08 * beat + 0.72 * com
            else:
                b = 0.30 + 0.14 * breath(tk) + 0.04 * np.sin(TAU * (2 * o + tk / 16.0))
            imp = self.splat(pts, (b * fade).astype(f32))
            light += cv2.GaussianBlur(imp, (0, 0), sc) * (TAU * sc * sc) + blur(imp, sh) * (TAU * sh * sh) * 0.22
        return {"add": rf.tint(light, vivid(col, 1.15)).astype(f32)}


class Gilded(Design):
    name = "5  GILDED FRAME"
    note = "carved gold with a travelling gleam, a shadow inside, a thin glow of the loop's colour"
    solid = True

    def __init__(self, S):
        self.S = S
        g = self.g = Geo(S, 20, 32)
        hw, out = 17.0 * S, 20.0 * S
        self.hw = hw
        c = np.clip((out - g.d) / (out + hw), 0, 1)                    # 0 at the screen edge, 1 at the inner edge
        cs = np.linspace(0, 1, 2049)
        # the moulding across, from the screen edge in: a flat lip, a big rounded bead, a hollow, the pearl bead
        prof = np.where(cs < 0.14, 0.30,
               np.where(cs < 0.58, 0.30 + 0.70 * np.sin(np.pi * (cs - 0.14) / 0.44),
               np.where(cs < 0.84, 0.30 - 0.18 * np.sin(np.pi * (cs - 0.58) / 0.26),
                        0.12 + 0.30 * np.sin(np.pi * np.clip((cs - 0.84) / 0.16, 0, 1)))))
        dprof = np.gradient(prof, cs)
        h_c = np.interp(c, cs, prof)
        dh = np.interp(c, cs, dprof)
        pearl_zone = smooth(0.84, 0.88, c) * (1 - smooth(0.98, 1.0, c))
        per = 9.0 * S
        pearl = 0.5 + 0.5 * np.cos(TAU * g.s / per)
        dpearl = -0.5 * TAU / per * np.sin(TAU * g.s / per)
        depth = 11.0 * S                                               # how deep the carving is, in pixels
        gc = dh * (-1.0 / (out + hw)) * depth                          # the slope across (outwards along the normal)
        gs = 0.10 * dpearl * pearl_zone * depth                        # the pearls' slope along the frame
        gx, gy = gc * g.nx + gs * g.tx, gc * g.ny + gs * g.ty
        nl = np.sqrt(gx * gx + gy * gy + 1)
        Nx, Ny, Nz = -gx / nl, -gy / nl, 1 / nl
        L = unit(-0.5, -0.8, 0.7)
        Hh = unit(*(L + np.array([0, 0, 1], f32)))
        diff = np.clip(Nx * L[0] + Ny * L[1] + Nz * L[2], 0, 1)
        spec = np.clip(Nx * Hh[0] + Ny * Hh[1] + Nz * Hh[2], 0, 1)
        ry = 2 * Nz * Ny                                               # the reflected view: up is bright, down is dark
        env = 0.12 + 0.88 * smooth(-0.15, 0.85, -ry)
        A = np.array([1.0, 0.76, 0.36], f32)
        occl = (0.55 + 0.45 * np.clip(h_c / 0.7, 0, 1))[..., None]    # the hollows a little darker
        self.metal = ((A * (0.10 + 0.42 * diff[..., None]) + A * (env[..., None] * 0.48)) * occl
                      + (A * 0.55 + 0.45) * (spec ** 30)[..., None] * 0.95).astype(f32)
        self.sheen = (spec ** 5).astype(f32)
        self.alpha = smooth(-hw - 0.8 * S, -hw + 0.8 * S, g.d).astype(f32)
        inner = np.clip(-hw - g.d, 0, None)
        self.shadow = ((g.d < -hw) * 0.62 * np.exp(-inner / (7 * S))).astype(f32)
        self.glowline = np.exp(-((g.d + hw + 2.5 * S) / (1.8 * S)) ** 2).astype(f32) * (g.d < -hw)

    def render(self, t, mode, col):
        g, S = self.g, self.S
        if mode == "praise":
            bar = 4 * BEAT
            head = rf.run_head((t % bar) / bar)
            gl = np.exp(-((g.u - head) / 0.022) ** 2)
            B = 0.55 + 0.25 * math.exp(-((t % BEAT) / BEAT) * 6)
        else:
            at = (t / 12.0) % 1.0
            dd = np.abs(g.o - at)
            gl = np.exp(-(np.minimum(dd, 1 - dd) / 0.03) ** 2) * 0.6
            B = 0.40 + 0.18 * breath(t)
        gleam = (gl * (0.25 + 0.75 * self.sheen) * self.alpha)[..., None] * np.array([1.0, 0.92, 0.75], f32) * 0.9
        c = vivid(col, 1.2)
        glow = (self.glowline * B * 0.8)[..., None] * c
        add = gleam + glow + bloom(glow, S, (4, 14), (0.5, 0.3))
        return {"add": add.astype(f32), "alpha": self.alpha, "surface": self.metal, "shadow": self.shadow}


class RopeNow(Design):
    name = "NOW  ROPE LIGHT"
    note = "today's rope light, for comparison"

    def __init__(self, S):
        self.P = rf.Painter(S)
        self.looks = {"praise": rf.Chase(self.P.n, self.P.short, self.P.round),
                      "worship": rf.Breathe(self.P.n, self.P.short, self.P.round)}

    def render(self, t, mode, col):
        return {"add": rf.tint(self.P.light(self.looks[mode].bright(t)), col).astype(f32) * 0.8}


DESIGNS = [Neon, Marquee, Cove, Infinity, Gilded]


def compose(base, out):
    img = base
    if "alpha" in out:
        a = out["alpha"][..., None]
        img = img * (1 - a) + out["surface"] * a
        img = img * (1 - out["shadow"][..., None])
    return np.clip(img + out["add"], 0, 1)


# ----------------------------------------------------------------------------------------------------------- the preview
def main(folder, web, lyr_dir):
    rf.idle()
    os.makedirs(folder, exist_ok=True)
    pics = json.load(open(os.path.join(web, "autopics.json"), encoding="utf-8"))

    def colour(key):
        tex = cv2.cvtColor(cv2.imread(os.path.join(web, f"tex-{pics[key]['key']}.jpg")), cv2.COLOR_BGR2RGB)
        return rope_colour(tex)

    def lyrics(key, w, h):
        img = cv2.imread(os.path.join(lyr_dir, f"lyr-{key}.png"), cv2.IMREAD_UNCHANGED)
        img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA).astype(f32) / 255
        return np.dstack([img[..., 2::-1], img[..., 3:4]])

    u8 = lambda x: cv2.cvtColor((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)
    modes = {"praise": ("Delta Praise 5", "delta-praise-5", 0.95, "PRAISE (groove, 120 BPM)"),
             "worship": ("Delta Worship 3", "delta-worship-3", 6.0, "WORSHIP (breathing)")}
    cols = {m: colour(v[1]) for m, v in modes.items()}
    for m, c in cols.items():
        print(m, "colour", "#" + "".join(f"{round(x * 255):02X}" for x in c), flush=True)

    # stills, half size: today's rope and the five designs, for each mode
    S = 0.5
    w, h = round(W * S), round(H * S)
    made = {cls.__name__: cls(S) for cls in [RopeNow] + DESIGNS}
    for m, (loop, key, t, title) in modes.items():
        base = rf.over(next(rf.frames_of(rf.loop_file(loop), w, h)), lyrics(key, w, h))
        rows = []
        for cls in [RopeNow] + DESIGNS:
            d = made[cls.__name__]
            rows.append(rf.label(u8(compose(base, d.render(t, m, cols[m]))), f"{d.name}  -  {d.note}  -  {title}"))
        cv2.imwrite(os.path.join(folder, f"frame-options-{m}.png"), np.vstack(rows))
        print("stills", m, "done", flush=True)

    # close-ups of the top-right corner at full size, where the 3D shaping shows
    loop, key, t, _ = modes["praise"]
    base = rf.over(next(rf.frames_of(rf.loop_file(loop), W, H)), lyrics(key, W, H))
    tiles = []
    for cls in DESIGNS:
        d = cls(1.0)
        img = compose(base, d.render(t, "praise", cols["praise"]))
        tiles.append(rf.label(u8(img[0:300, W - 640:W]), d.name))
        del d
    tiles.append(np.zeros_like(tiles[0]))
    grid = np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, 6, 2)])
    cv2.imwrite(os.path.join(folder, "frame-options-corners.png"), grid)
    print("corners done", flush=True)

    # two clips, half size: each design 5 s in praise, then the same in worship
    def clip(name, mode, seconds=5.0, fps=30):
        loop, key, _, title = modes[mode]
        out = os.path.join(folder, name)
        cmd = [rf.ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps),
               "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "1",
               "-movflags", "+faststart", out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            import psutil
            psutil.Process(p.pid).nice(psutil.IDLE_PRIORITY_CLASS)
        except Exception:
            pass
        src, lyr = rf.frames_of(rf.loop_file(loop), w, h), lyrics(key, w, h)
        for cls in DESIGNS:
            d = made[cls.__name__]
            for i in range(int(seconds * fps)):
                bg = next(src)
                next(src)                                       # the loops are 60 fps
                img = compose(rf.over(bg, lyr), d.render(i / fps, mode, cols[mode]))
                p.stdin.write(rf.label(u8(img), f"{d.name}  -  {title}").tobytes())
        p.stdin.close()
        p.wait()
        print("clip", name, "done", flush=True)

    if os.environ.get("FRAME_STILLS") == "1":
        return
    clip("frame-options-praise.mp4", "praise")
    clip("frame-options-worship.mp4", "worship")


if __name__ == "__main__":
    base = os.path.dirname(HERE)
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(base, "Archive", "Design stills", "Frame options")
    web = sys.argv[2] if len(sys.argv) > 2 else os.path.join(base, "web")
    main(folder, web, os.path.join(base, "Archive", "Design stills", "Rope light preview"))
