"""Praise Lyrics: hears what the band is doing, moment by moment, from the one full-mix input.

On top of the beat finder in music.py it hears:
  hits       kick drum, snare/clap, hi-hat/shaker, cymbal crash, drum fills
  character  how sustained the sound is (keyboard pads, organ) and how bright (strummed guitar, cymbals)
  movement   energy now and where it is going, the tempo speeding up or slowing down
  scenes     Praise: Groove, Build, Jubilation, Peak, Breakdown, Stop
             Worship: Calm, Swell, Cry-out, Prayer
  moments    drop (Praise), thunder (Worship, rare), lightning (on crashes), tempo up / down

It only ever uses the sound heard so far, so it runs the same live as on a recording. It never names an instrument
it cannot really hear in a full mix: it hears hits, sustain and brightness, which is what the screen reacts to.
"""
import collections
import math

import numpy as np

import music

SR = 22050              # the live input and the recordings both give this; it hears up to 11 kHz (hi-hats, cymbals)
N, HOP = 1024, 256      # each look covers 46 ms and moves on by 11.6 ms
FPS = SR / HOP
BANDS = {"kick": (40, 120), "low": (120, 800), "mid": (200, 2000), "snare": (1800, 5000), "hat": (6000, 10500)}
GAP = {"kick": 0.12, "snare": 0.10, "hat": 0.06}       # the shortest time between two hits of one kind
PRAISE = ("Groove", "Build", "Jubilation", "Peak", "Breakdown", "Stop")
WORSHIP = ("Calm", "Swell", "Cry-out", "Prayer")


class Band:
    """Finds the hits in one band: a jump in sound that stands out from the last moments, at its peak."""

    def __init__(self, kind):
        self.kind = kind
        self.hist = collections.deque(maxlen=int(FPS * 2))
        self.peaks = collections.deque(maxlen=64)
        self.last = -9.0
        self.prev2 = self.prev1 = 0.0

    def push(self, flux, t):
        """flux of this look; returns the strength (0..1) of a hit at the PREVIOUS look, or 0."""
        h = self.hist
        hit = 0.0
        if len(h) >= FPS * 0.5:
            arr = np.fromiter(h, float)
            med = float(np.median(arr[-int(FPS * 0.5):]))
            mad = float(np.median(np.abs(arr - np.median(arr)))) + 1e-6
            thr = med + 4.0 * mad
            p = self.prev1
            if p > thr and p >= self.prev2 and p >= flux and t - self.last >= GAP[self.kind]:
                self.last = t
                ref = float(np.percentile(self.peaks, 80)) if len(self.peaks) >= 8 else p
                hit = float(min(1.0, (p - thr) / max(1e-6, ref - thr))) if ref > thr else 1.0
                self.peaks.append(p)
        h.append(flux)
        self.prev2, self.prev1 = self.prev1, flux
        return hit


class Scenes:
    def __init__(self, beat=None):
        """beat: the app's own music.Analyser, already fed by the app (live). Without one, Scenes runs its own."""
        self.own_beat = beat is None
        self.beat = beat or music.Analyser()  # the beat, the speed, how full the music is (works at 11025)
        # where in the bar the drummer plays: 8 slots (eighth notes) for the kick and for the snare/clap, learned
        # from the hits and slowly forgotten, so the screen can hit ON the beat instead of after it
        self.pattern = {"kick": np.zeros(8), "snare": np.zeros(8)}
        self.win = np.hanning(N).astype(np.float32)
        f = np.fft.rfftfreq(N, 1 / SR)
        self.mask = {k: (f >= a) & (f < b) for k, (a, b) in BANDS.items()}
        self.freqs = f
        self.buf = np.zeros(0, np.float32)
        self.prev = None
        self.t = 0.0
        self.bands = {k: Band(k) for k in GAP}
        self.events = []                      # (time, kind, strength)
        self.hat_level = collections.deque(maxlen=int(FPS * 4))
        self.crash_on, self.last_crash = 0, -9.0
        self.snare_times = collections.deque(maxlen=16)
        self.last_fill = -9.0
        self.mid_e, self.mid_f, self.cent = [], [], []
        self.sustain_hist = collections.deque(maxlen=600)
        self.sustain = self.bright = 0.0
        self.fast_hist = collections.deque(maxlen=120)      # energy now, 4 times a second, 30 s
        self.bpm_hist = collections.deque(maxlen=80)        # (time, bpm) while the beat is steady
        self.steady_avg = 0.0
        self.family, self.family_for = None, 0.0   # undecided until the band has been heard
        self.scene, self.cand, self.cand_for, self.scene_since = "Calm", "Calm", 0.0, 0.0
        self.trend = 0.0
        self.trend_said = 0
        self.last_thunder = -999.0
        self.last_light = -9.0
        self.rates = {k: 0.0 for k in GAP}
        self.timeline = []
        self.next_tick = 0.0
        self.hat_prev = 0.0
        self.last_kick, self.crash_start = -9.0, -9.0
        self.last_trend_event = -99.0
        self.last_swell = -999.0

    # ------------------------------------------------------------------ sound in
    def feed(self, x, t_end=None):
        """x: mono float samples at 22050 a second, following on from the last ones. t_end: the analysis clock at
        the end of x (live, the app's clock, so the hits line up with its beats); without it, counted from the samples."""
        if not len(x):
            return
        if t_end is not None:
            self.t = t_end - len(x) / SR
        if self.own_beat:
            self.beat.feed(x[: len(x) // 2 * 2].reshape(-1, 2).mean(1), self.t + len(x) / SR)
        self.buf = np.concatenate([self.buf, x])
        n = (len(self.buf) - N) // HOP + 1
        if n <= 0:
            self.t += len(x) / SR
            return
        idx = np.arange(n)[:, None] * HOP + np.arange(N)[None, :]
        fr = self.buf[idx]
        self.buf = self.buf[n * HOP:]
        mag = np.abs(np.fft.rfft(fr * self.win, axis=1))
        lm = np.log1p(100 * mag)
        prev = self.prev if self.prev is not None else lm[:1]
        d = np.maximum(np.diff(np.vstack([prev, lm]), axis=0), 0)
        self.prev = lm[-1:]
        flux = {k: d[:, m].sum(1) for k, m in self.mask.items()}
        p2 = mag ** 2
        hat_db = 10 * np.log10(p2[:, self.mask["hat"]].sum(1) + 1e-12)
        mid_e = p2[:, self.mask["mid"]].sum(1)
        tot = p2.sum(1) + 1e-12
        cent = (p2 * self.freqs).sum(1) / tot
        t_end = self.t + len(x) / SR
        t0 = t_end - (len(self.buf) + n * HOP - N / 2) / SR     # the middle of the first of these looks
        for k in range(n):
            t = t0 + k / FPS
            hat_now = float(flux["hat"][k])
            hat_usual = float(np.median(self.bands["hat"].hist)) if len(self.bands["hat"].hist) > 10 else hat_now
            for kind, band in self.bands.items():
                s = band.push(float(flux[kind][k]), t)
                if s > 0.15:
                    # a snare or clap is a burst of noise: the top band jumps with it (a sung note or a strum does not)
                    if kind == "snare" and max(self.hat_prev, hat_now) < 1.6 * hat_usual:
                        continue
                    self.hit(kind, t - 1 / FPS, s)
            self.hat_prev = hat_now
            self.crash(t, float(hat_db[k]))
            self.mid_e.append(float(mid_e[k])); self.mid_f.append(float(flux["mid"][k])); self.cent.append(float(cent[k]))
            if t >= self.next_tick:
                self.next_tick = t + 0.25
                self.tick(t)
        self.t = t_end

    def hit(self, kind, t, s):
        if kind == "hat" and self.events and self.events[-1][1] == "snare" and t - self.events[-1][0] < 0.03:
            return                                     # the hi-hat band of a snare hit, not a hi-hat
        self.events.append((round(t, 3), kind, round(s, 2)))
        self.rates[kind] += 1
        b = self.beat
        db = b.downbeat()
        if kind in self.pattern and db is not None and b.period and b.steady >= 0.3:
            slot = int(round(((t - db) / b.period % 4) * 2)) % 8
            self.pattern[kind][slot] += s
        if kind == "kick":
            self.last_kick = t
        if kind == "snare":
            self.snare_times.append(t)
            # a drum fill: hits much closer together than this band usually plays (the usual rate is per second)
            recent = [u for u in self.snare_times if t - u <= 0.8]
            usual = self.rates["snare"] / 4
            if len(recent) >= 5 and len(recent) >= 2.5 * usual * 0.8 and t - self.last_fill > 4.0:
                self.last_fill = t
                self.events.append((round(t, 3), "fill", 1.0))

    def crash(self, t, db):
        """A cymbal crash: the top band jumps above its usual level WITH a kick, and rings on (a hi-hat or a sung
        "s" dies away at once, and does not land with the kick)."""
        h = self.hat_level
        base = float(np.median(h)) if len(h) >= FPS else db
        h.append(db)
        if db > base + 5:
            if self.crash_on == 0:
                self.crash_start = t
            self.crash_on += 1
            if (self.crash_on == int(FPS * 0.35) and t - self.last_crash > 1.5
                    and abs(self.last_kick - self.crash_start) <= 0.08):
                self.last_crash = t
                self.events.append((round(self.crash_start, 3), "crash", 1.0))
        else:
            self.crash_on = 0

    # ------------------------------------------------------------------ four times a second: the moment
    def tick(self, t):
        b = self.beat
        if self.mid_e:
            e, fl = float(np.mean(self.mid_e)), float(np.mean(self.mid_f))
            ratio = math.log10(e + 1e-12) - math.log10(fl + 1e-3)
            self.sustain_hist.append(ratio)
            lo, hi = np.percentile(self.sustain_hist, [10, 90]) if len(self.sustain_hist) > 20 else (ratio - 1, ratio + 1)
            self.sustain += (float(np.clip((ratio - lo) / max(1e-6, hi - lo), 0, 1)) - self.sustain) * 0.3
            self.bright += (float(np.clip((np.mean(self.cent) - 800) / 2200, 0, 1)) - self.bright) * 0.3
            self.mid_e, self.mid_f, self.cent = [], [], []
        for k in self.rates:            # hits per second, smoothed over about 4 s
            self.rates[k] *= math.exp(-0.25 / 4)
        bar = 4 * (b.period or 0.5)
        for p in self.pattern.values():  # the drum pattern is forgotten over about two bars
            p *= math.exp(-0.25 / (2 * bar))
        fast, slow, quiet = b.fast, b.energy, b.quiet
        self.fast_hist.append(fast)
        self.steady_avg += (b.steady - self.steady_avg) * 0.08
        # the tempo: speeding up or slowing down over the last ~16 seconds, only while the beat is steady
        if b.steady >= 0.3 and b.bpm:
            self.bpm_hist.append((t, b.bpm))
        old = [bp for tt, bp in self.bpm_hist if 14 <= t - tt <= 20]
        if old and self.bpm_hist and b.steady >= 0.3:
            self.trend = (b.bpm - float(np.median(old))) / float(np.median(old))
            # a clear change only (4%), said once, and not again within 20 s (the speed reading wobbles a little)
            way = 1 if self.trend > 0.04 else -1 if self.trend < -0.04 else 0
            if way and way != self.trend_said and t - self.last_trend_event >= 20:
                self.last_trend_event = t
                self.events.append((round(t, 2), "tempo up" if way > 0 else "tempo down", round(abs(self.trend), 3)))
                self.trend_said = way
            elif not way:
                self.trend_said = 0
        else:
            self.trend = 0.0
        # Praise when there has been a steady beat for a while, Worship when there has not (changes take 6 s).
        # The first 8 seconds are undecided: nothing big happens until the band has been heard.
        want = "praise" if self.steady_avg >= 0.33 else "worship"
        if self.family is None:
            # undecided at first: Praise as soon as a clear beat is heard (8 s on), Worship only after 20 s without one
            if t >= 8 and b.steady >= 0.4:
                self.family = "praise"
            elif t >= 20:
                self.family = want
        elif want != self.family:
            self.family_for += 0.25
            if self.family_for >= 6:
                self.family, self.family_for = want, 0.0
        else:
            self.family_for = 0.0
        fh = list(self.fast_hist)
        slope8 = fast - fh[-33] if len(fh) >= 33 else 0.0
        slope12 = fast - fh[-49] if len(fh) >= 49 else 0.0
        jump = fast - min(fh[-7:-1]) if len(fh) >= 7 else 0.0
        cur, held = self.scene, t - self.scene_since
        if self.family is None:
            want = "Groove" if self.steady_avg >= 0.33 else "Calm"
        elif self.family == "praise":
            if quiet:
                want = "Stop"
            elif cur in ("Build", "Breakdown") and fast > 0.55 and (jump > 0.18 or self.last_crash > t - 0.5):
                want = "Jubilation"           # the drop: after a build or a breakdown, the band comes in full
            elif cur in ("Groove", "Peak") and fast > 0.6 and (jump > 0.28 or (self.last_crash > t - 0.5 and jump > 0.12)):
                want = "Jubilation"           # or a big crash-and-hit out of the groove
            elif cur == "Jubilation" and held < 8 and fast > 0.5:
                want = "Jubilation"
            elif slow - fast > 0.22 or (self.rates["kick"] < 0.15 * 4 and fast < 0.45 and self.rates["snare"] + self.rates["hat"] > 0.5 * 4):
                want = "Breakdown"
            elif slope8 > 0.12 and fast < 0.88 or (cur == "Build" and slope8 > 0.04 and fast < 0.9):
                want = "Build"
            elif fast > 0.8 or (cur == "Peak" and fast > 0.68):
                want = "Peak"                 # in at 0.8, out below 0.68: no flicking at the edge
            else:
                want = "Groove"
        else:
            if quiet or fast < 0.1 or (cur == "Prayer" and fast < 0.18):
                want = "Prayer"
            elif (fast > 0.85 and slow > 0.6) or (cur == "Cry-out" and fast > 0.66):
                want = "Cry-out"              # the peak of worship: high AND held, out only when it really comes down
            elif slope12 > 0.08 or (cur == "Swell" and slope12 > 0.02):
                want = "Swell"
            else:
                want = "Calm"
        # a new scene must hold before it shows: 1.5 s in Praise, 4 s in Worship, and the current scene keeps the
        # screen for at least 4 s (6 s in Worship). Jubilation and Stop show at once: they are moments.
        need, keep = (1.5, 4.0) if self.family == "praise" else (4.0, 6.0)
        if want == cur:
            self.cand, self.cand_for = want, 0.0
        else:
            self.cand_for = self.cand_for + 0.25 if want == self.cand else 0.25
            self.cand = want
            if want in ("Jubilation", "Stop") or (self.cand_for >= need and held >= keep):
                if want == "Jubilation":
                    self.events.append((round(t, 2), "drop", 1.0))
                if want == "Swell":
                    self.last_swell = t
                # thunder: a cry-out that comes out of a swell, at most once every 3 minutes
                if want == "Cry-out" and t - self.last_thunder > 180 and t - self.last_swell < 40:
                    self.last_thunder = t
                    self.events.append((round(t, 2), "thunder", 1.0))
                self.scene, self.scene_since, self.cand_for = want, t, 0.0
        # lightning: on a crash or a drop in Praise when the music is full, never more than one every 0.6 s
        for et, kind, _ in self.events[-6:]:
            if kind in ("crash", "drop") and t - 0.26 <= et <= t + 0.01 and self.family == "praise" and fast > 0.5 and et - self.last_light >= 0.6:
                self.last_light = et
                self.events.append((et, "lightning", 1.0))
        self.timeline.append([round(t, 2), (self.family or "-")[0], self.scene, round(fast, 3), round(slow, 3), round(b.bpm, 1),
                              round(b.steady, 2), round(self.trend, 3), round(self.sustain, 2), round(self.bright, 2),
                              round(self.rates["kick"] / 4, 2), round(self.rates["snare"] / 4, 2), round(self.rates["hat"] / 4, 2)])

    # ------------------------------------------------------------------ for the app
    def pattern_now(self):
        """The drum pattern, 8 slots a bar for kick and snare, each 0..1 (1 = hit there every bar lately).
        Empty when the beat is not steady enough to know where the bar starts."""
        if self.beat.steady < 0.3:
            return {}
        bar = 4 * (self.beat.period or 0.5)
        full = 1.0 / (1 - math.exp(-bar / (2 * bar)))    # what a slot reaches when hit at full strength every bar
        return {k: [round(min(1.0, float(v) / full * 1.4), 2) for v in p] for k, p in self.pattern.items()}
