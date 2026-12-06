"""Praise Lyrics: listens to the band and finds the beat, the speed and how full the music is.

The sound comes from a live input (the mixer or the ATEM, through any Windows recording device) or, for rehearsal
at home, from a recording played in real time. Windows' own recording functions are used (winmm), so nothing has
to be installed. The analysis needs numpy; without it the app works as before and says so.
"""
import collections
import ctypes
import ctypes.wintypes as wt
import json
import os
import threading
import time
import wave

try:
    import numpy as np
except ImportError:  # the rest of the app keeps working without it
    np = None
try:
    import scenes   # the band listener: hits, drum pattern, scenes (needs numpy too)
except ImportError:
    scenes = None
MOMENTS = ("drop", "crash", "lightning", "thunder", "fill", "tempo up", "tempo down")

SR = 11025              # the analysis works on this many samples a second
N, HOP = 1024, 128      # each look at the sound covers 93 ms and moves on by 11.6 ms
FPS = SR / HOP

# 3.11.1: a live input that goes dead is opened again by itself. Windows can lose the stream while the device stays
# plugged in (it happened on 29 Nov with the ATEM), and a device plugged in after the app started was never heard.
NO_DATA = 2.0    # seconds with nothing at all from the device: the stream has died
ZEROS = 10.0     # seconds of exact digital silence: a dead stream, or the wrong device under that number
RETRY = 3.0      # how often a device that is not plugged in is looked for again
GAP_MAX = 12.0   # a gap in the sound is filled with silence up to this long, so the beat finder's clock stays right


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- Windows recording (winmm)
class WaveFormat(ctypes.Structure):
    _fields_ = [("tag", wt.WORD), ("channels", wt.WORD), ("rate", wt.DWORD), ("bytes_per_sec", wt.DWORD),
                ("align", wt.WORD), ("bits", wt.WORD), ("size", wt.WORD)]


class WaveHdr(ctypes.Structure):
    _fields_ = [("data", ctypes.c_void_p), ("length", wt.DWORD), ("recorded", wt.DWORD), ("user", ctypes.c_size_t),
                ("flags", wt.DWORD), ("loops", wt.DWORD), ("next", ctypes.c_void_p), ("reserved", ctypes.c_size_t)]


class WaveInCaps(ctypes.Structure):
    _fields_ = [("mid", wt.WORD), ("pid", wt.WORD), ("version", wt.UINT), ("name", wt.WCHAR * 32),
                ("formats", wt.DWORD), ("channels", wt.WORD), ("reserved", wt.WORD)]


WAVE_MAPPER = 0xFFFFFFFF
WHDR_DONE = 1


def _winmm():
    w = ctypes.WinDLL("winmm")
    w.waveInOpen.argtypes = [ctypes.POINTER(ctypes.c_void_p), wt.UINT, ctypes.POINTER(WaveFormat), ctypes.c_size_t, ctypes.c_size_t, wt.DWORD]
    for f in ("waveInPrepareHeader", "waveInUnprepareHeader", "waveInAddBuffer"):
        getattr(w, f).argtypes = [ctypes.c_void_p, ctypes.POINTER(WaveHdr), wt.UINT]
    for f in ("waveInStart", "waveInStop", "waveInReset", "waveInClose"):
        getattr(w, f).argtypes = [ctypes.c_void_p]
    w.waveInGetDevCapsW.argtypes = [ctypes.c_size_t, ctypes.POINTER(WaveInCaps), wt.UINT]
    return w


def devices():
    """The recording devices Windows knows: [(number, name)]. Names are cut to 31 letters by Windows."""
    try:
        w = _winmm()
    except OSError:
        return []
    out = []
    for i in range(w.waveInGetNumDevs()):
        caps = WaveInCaps()
        if w.waveInGetDevCapsW(i, ctypes.byref(caps), ctypes.sizeof(caps)) == 0:
            out.append((i, caps.name))
    return out


class LiveInput:
    """A recording device, read in small pieces. Opened at the first sound format the device accepts."""

    def __init__(self, device):
        self.name = ""
        self.w = _winmm()
        self.h = ctypes.c_void_p()
        dev = WAVE_MAPPER if device is None or device < 0 else device
        for rate, ch in ((22050, 1), (44100, 1), (44100, 2), (48000, 2), (48000, 1)):
            fmt = WaveFormat(1, ch, rate, rate * ch * 2, ch * 2, 16, 0)
            if self.w.waveInOpen(ctypes.byref(self.h), dev, ctypes.byref(fmt), 0, 0, 0) == 0:
                self.rate, self.ch = rate, ch
                break
        else:
            raise OSError("this recording device would not open")
        size = int(self.rate * 0.04) * self.ch * 2   # 40 ms each
        self.bufs = [ctypes.create_string_buffer(size) for _ in range(8)]
        self.hdrs = [WaveHdr(ctypes.cast(b, ctypes.c_void_p), size, 0, 0, 0, 0, None, 0) for b in self.bufs]
        for hd in self.hdrs:
            self.w.waveInPrepareHeader(self.h, ctypes.byref(hd), ctypes.sizeof(hd))
            self.w.waveInAddBuffer(self.h, ctypes.byref(hd), ctypes.sizeof(hd))
        self.next = 0
        self.w.waveInStart(self.h)

    def read(self):
        """Everything recorded since the last read, as int16 samples (channels mixed)."""
        out = []
        for _ in range(len(self.hdrs)):
            hd = self.hdrs[self.next]
            if not hd.flags & WHDR_DONE:
                break
            out.append(ctypes.string_at(hd.data, hd.recorded))
            hd.flags &= ~WHDR_DONE
            self.w.waveInAddBuffer(self.h, ctypes.byref(hd), ctypes.sizeof(hd))
            self.next = (self.next + 1) % len(self.hdrs)
        return b"".join(out)

    def close(self):
        try:
            self.w.waveInReset(self.h)
            for hd in self.hdrs:
                self.w.waveInUnprepareHeader(self.h, ctypes.byref(hd), ctypes.sizeof(hd))
            self.w.waveInClose(self.h)
        except OSError:
            pass


class Missing(OSError):
    """The device chosen on the control page is not plugged in (at the moment)."""


def find_device(dev, name=""):
    """The device's number now. Windows renumbers its inputs when one is plugged in or out, so the name chosen on the
    control page wins over its number. Raises Missing when no device has that name."""
    if name:
        for i, n in devices():
            if n == name:
                return i
        raise Missing(f"Waiting for {name}: is it plugged in?")
    return dev


def open_live(what):
    """Opens the live input. what: a device number, or (number, name) as chosen on the control page."""
    dev, name = what if isinstance(what, (tuple, list)) else (what, "")
    i = find_device(dev, name)
    inp = LiveInput(i)
    inp.name = name or (dict(devices()).get(i, "") if i is not None and i >= 0 else "Windows default")
    return inp


class FileInput:
    """A recording played in real time, for rehearsal at home. It starts again when it ends.
    With sound on, Windows plays it too (in step, as both start together)."""

    def __init__(self, path, sound=True):
        self.path, self.sound = path, sound
        self.f = wave.open(path, "rb")
        if self.f.getsampwidth() != 2:
            raise OSError("the recording must be a 16-bit WAV file")
        self.rate, self.ch = self.f.getframerate(), self.f.getnchannels()
        self.total = self.f.getnframes()
        self.start()

    def start(self):
        self.f.rewind()
        self.done = 0
        self.t0 = time.perf_counter()
        if self.sound:
            try:
                import winsound
                winsound.PlaySound(self.path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
            except (ImportError, RuntimeError):
                pass

    def position(self):
        return self.done / self.rate

    def read(self):
        due = min(self.total, int((time.perf_counter() - self.t0) * self.rate))
        if self.done >= self.total:
            self.start()
            return b""
        want = due - self.done
        if want <= 0:
            return b""
        data = self.f.readframes(want)
        self.done += want
        return data

    def close(self):
        try:
            self.f.close()
            if self.sound:
                import winsound
                winsound.PlaySound(None, 0)
        except (ImportError, RuntimeError, OSError):
            pass


def recordings(folders):
    """WAV files that can be used for rehearsal: [(name, full path)]."""
    out = []
    for d in folders:
        try:
            for n in sorted(os.listdir(d)):
                if n.lower().endswith(".wav") and "click" not in n.lower():
                    out.append((n, os.path.join(d, n)))
        except OSError:
            pass
    return out


# ---------------------------------------------------------------- analysis
class Analyser:
    """Turns the sound into: the beat (speed and where the bars start), how steady it is, how full the music is,
    and whether it has gone quiet. Everything is measured against the last few minutes, so it adapts to any mixer."""

    def __init__(self):
        self.win = np.hanning(N).astype(np.float32)
        freqs = np.fft.rfftfreq(N, 1 / SR)
        self.low = (freqs >= 30) & (freqs < 150)
        self.buf = np.zeros(0, np.float32)
        self.prev = None
        self.frames = 0                       # how many looks so far
        keep = int(FPS * 12)
        self.onset = collections.deque(maxlen=keep)
        self.lowon = collections.deque(maxlen=keep)
        self.flux = collections.deque(maxlen=int(FPS * 0.4))
        self.lflux = collections.deque(maxlen=int(FPS * 0.4))
        self.rms_sec, self.low_sec, self.on_sec = [], [], []
        self.history = collections.deque(maxlen=900)    # one score a second, 15 minutes
        self.loud = collections.deque(maxlen=120)       # loudness a second, 2 minutes
        self.tempos = collections.deque(maxlen=5)
        self.bpm, self.steady, self.energy, self.fast, self.quiet = 0.0, 0.0, 0.0, 0.0, False
        self.level = 0.0
        self.beat_t, self.period = None, None   # time of a beat (seconds, analysis clock) and its length
        self.beat_n = 0                         # that beat's number, counted from the first beat found
        self.bars = [0.0] * 4
        self.bar_phase = 0
        self.last_tempo = 0.0
        self.quiet_for = 0.0

    def feed(self, x, t_end):
        """x: mono float samples at SR, ending at analysis time t_end (seconds)."""
        if not len(x):
            return
        self.level = max(self.level * 0.85, float(np.sqrt(np.mean(x * x))) if len(x) else 0.0)
        self.buf = np.concatenate([self.buf, x])
        n = (len(self.buf) - N) // HOP + 1
        if n <= 0:
            return
        idx = np.arange(n)[:, None] * HOP + np.arange(N)[None, :]
        fr = self.buf[idx]
        self.buf = self.buf[n * HOP:]
        mag = np.abs(np.fft.rfft(fr * self.win, axis=1))
        lm = np.log1p(100 * mag)
        prev = self.prev if self.prev is not None else lm[:1]
        d = np.maximum(np.diff(np.vstack([prev, lm]), axis=0), 0)
        self.prev = lm[-1:]
        flux, lflux = d.sum(1), d[:, self.low].sum(1)
        rms = np.sqrt((fr ** 2).mean(1))
        pw = (mag[:, self.low] ** 2).sum(1)
        t0 = t_end - (len(self.buf) - N / 2) / SR - n / FPS   # the time of the middle of the first of these looks
        for k in range(n):
            self.flux.append(flux[k]); self.lflux.append(lflux[k])
            o = max(0.0, flux[k] - sum(self.flux) / len(self.flux))
            ol = max(0.0, lflux[k] - sum(self.lflux) / len(self.lflux))
            self.onset.append(o); self.lowon.append(ol)
            self.rms_sec.append(rms[k]); self.low_sec.append(pw[k]); self.on_sec.append(o)
            self.frames += 1
            if len(self.rms_sec) >= int(FPS):
                self.second(t0 + k / FPS)
        self.t_last = t0 + (n - 1) / FPS
        if self.t_last - self.last_tempo >= 1.0 and len(self.onset) >= FPS * 6:
            self.last_tempo = self.t_last
            self.tempo()

    def second(self, t):
        """Once a second: how full the music is, and whether it has gone quiet."""
        r = float(np.sqrt(np.mean(np.square(self.rms_sec))))
        db = 20 * np.log10(r + 1e-9)
        # loudness, plus half the loudness of the bass and drums, plus how busy the rhythm is compared with usual
        low_db = 10 * np.log10(float(np.mean(self.low_sec)) + 1e-12)
        busy = min(3.0, float(np.mean(self.on_sec)) / (float(np.mean(self.onset)) + 1e-9))
        score = db + 0.5 * low_db + 6 * busy
        self.rms_sec, self.low_sec, self.on_sec = [], [], []
        self.history.append(score)
        self.loud.append(db)
        if len(self.history) >= 45:
            lo, hi = np.percentile(self.history, 10), np.percentile(self.history, 95)
            now = float(np.clip((score - lo) / max(1e-6, hi - lo), 0, 1))
        else:   # not enough to compare yet: judge from loudness alone
            now = float(np.clip((db + 45) / 30, 0, 1))
        self.fast += (now - self.fast) * (1 - np.exp(-1 / 2.0))
        self.energy += (now - self.energy) * (1 - np.exp(-1 / 6.0))
        usual = float(np.median(self.loud)) if len(self.loud) >= 10 else -20.0
        silent = db < -55 or db < usual - 18
        self.quiet_for = self.quiet_for + 1 if silent else 0
        self.quiet = self.quiet_for >= 2

    def tempo(self):
        """Every second: the speed (from the last 8 seconds), how steady it is, and where the beats fall."""
        o = np.array(self.onset, np.float64)[-int(FPS * 8):]
        o = o / (o.std() + 1e-9)
        W = len(o)
        seg = o - o.mean()
        f = np.fft.rfft(seg, 2 * W)
        ac = np.fft.irfft(f * np.conj(f))[:W]
        if ac[0] <= 0:
            return
        ac /= ac[0]
        bpms = np.arange(55, 190.5, 0.5)
        lag = 60 * FPS / bpms
        grid = np.arange(W)
        sc = np.interp(lag, grid, ac) + 0.5 * np.interp(2 * lag, grid, ac)
        prior = np.exp(-0.5 * (np.log2(bpms / 118) / 0.7) ** 2)
        k = int(np.argmax(np.maximum(sc, 0) * prior))
        conf = float(max(0.0, sc[k]))
        self.steady += (min(1.0, conf) - self.steady) * 0.3
        self.tempos.append(float(bpms[k]))
        med = float(np.median(self.tempos))
        # keep the speed we have unless the new one holds for a few seconds (no flapping between 140 and 93)
        if not self.bpm or abs(med / self.bpm - 1) > 0.03 and sum(abs(b / med - 1) < 0.03 for b in self.tempos) >= 3:
            self.bpm = med
        elif abs(med / self.bpm - 1) <= 0.03:
            self.bpm += (med - self.bpm) * 0.3
        if self.steady < 0.2:
            return
        # where the beats fall: the phase that lines up best with the hits of the last 6 seconds
        P = 60 * FPS / self.bpm
        recent = o[-int(FPS * 6):]
        L = len(recent)
        phases = np.arange(0, P, 1.0)
        score = [np.interp(L - 1 - ph - np.arange(0, L - ph, P), np.arange(L), recent).sum() for ph in phases]
        ph = float(phases[int(np.argmax(score))])
        beat = self.t_last - ph / FPS
        period = 60 / self.bpm
        if self.beat_t is None or self.period is None:
            self.beat_t, self.period, self.beat_n = beat, period, 0
        else:
            # follow gently, like a drummer listening to the band: small corrections, a jump only when far off
            m = round((beat - self.beat_t) / self.period)
            pred = self.beat_t + m * self.period
            err = beat - pred
            self.period = period
            self.beat_t = pred + (0.3 * err if abs(err) < 0.3 * period else err)
            self.beat_n += m
        # which beat starts the bar: the one where the kick drum hits hardest, over the last bars
        lo = np.array(self.lowon, np.float64)[-int(FPS * 8):]
        lo = lo / (lo.std() + 1e-9)
        n_beats = int(8 / period)
        strengths = [0.0] * 4
        for j in range(n_beats):
            tb = self.beat_t - j * period
            i = int(round(len(lo) - 1 - (self.t_last - tb) * FPS))
            if 0 <= i < len(lo):
                strengths[self.beat_index(tb) % 4] += float(lo[max(0, i - 2):i + 3].max())
        self.bars = [0.9 * b + s for b, s in zip(self.bars, strengths)]
        best = int(np.argmax(self.bars))
        # many Nigerian grooves hit the kick on every beat, so the bar start is only moved on clear evidence
        if self.bars[best] > 1.3 * self.bars[self.bar_phase]:
            self.bar_phase = best

    def beat_index(self, t):
        """The number of the beat nearest to time t."""
        return self.beat_n + int(round((t - self.beat_t) / self.period)) if self.period else 0

    def downbeat(self):
        """The time of a beat that starts a bar (analysis clock), or None."""
        if self.beat_t is None:
            return None
        return self.beat_t + ((self.bar_phase - self.beat_n) % 4) * self.period


class Listener:
    """Runs in the background. source: 'live' (device number, or (number, name)) or 'rehearsal' (WAV path).
    report(dict) is called about four times a second with what was heard."""

    def __init__(self, report):
        self.report = report
        self.want = ("off", None, True, None)
        self.lock = threading.Lock()
        self.rec, self.recording = None, None   # the service being recorded (live input only), so songs can be learned later
        self.reconnects = 0                     # how often the live input was opened again (since the app started)
        threading.Thread(target=self.run, daemon=True).start()

    def use(self, source, what=None, sound=True, record=None):
        """record: a folder to record the live input into (one WAV a service, at the analysis rate), or None."""
        with self.lock:
            self.want = (source, what, sound, record)

    def stop_recording(self):
        if self.rec:
            try:
                self.rec.close()
            except (OSError, wave.Error):
                pass
        self.rec, self.recording = None, None

    def record(self, x, folder, t_wall):
        if self.rec is None:
            os.makedirs(folder, exist_ok=True)
            path = os.path.join(folder, time.strftime("%Y-%m-%d %H-%M", time.localtime(t_wall)) + ".wav")
            self.rec = wave.open(path, "wb")
            self.rec.setnchannels(1); self.rec.setsampwidth(2); self.rec.setframerate(SR)
            with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
                json.dump({"start": t_wall, "rate": SR}, f)
            self.recording = path
        self.rec.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())

    @staticmethod
    def band(sc, seen, wall0):
        """What the band listener heard, for the app: the scene, the drum pattern and the big moments of the last
        few seconds (time of day in ms), with how many hits a second of each kind."""
        moments = [[int((wall0 + t) * 1000), k] for t, k, _ in sc.events[-60:] if k in MOMENTS and sc.t - t <= 4]
        if len(sc.events) > 4000:          # keep the list short on a long service (the app only needs the last ones)
            del sc.events[:2000]
        return {"scene": sc.scene, "family": sc.family or "", "sceneSince": int((wall0 + sc.scene_since) * 1000),
                "trend": round(sc.trend, 3), "sustain": round(sc.sustain, 2), "bright": round(sc.bright, 2),
                "rates": {k: round(v / 4, 2) for k, v in sc.rates.items()}, "pattern": sc.pattern_now(),
                "moments": moments}

    @staticmethod
    def fresh_live():
        """The live input's health: when it last gave anything (data), since when only exact zeros (zeros), when it may
        be opened again (next), when a missing device is looked for again (retry), and whether it was just opened again."""
        return {"data": time.perf_counter(), "zeros": None, "next": 0.0, "retry": None, "back": False, "note": ""}

    def fill(self, an, sc, have, secs, t_end, wall0):
        """Silence for the time the input gave nothing, in half seconds as the sound normally comes, so the beat finder,
        the band listener and the recording all keep their clocks. Returns the band listener (None if it failed)."""
        k = max(1, int(round(secs / 0.5)))
        for j in range(k):
            te = t_end - (k - 1 - j) * secs / k
            z = np.zeros(int(SR * secs / k), np.float32)
            an.feed(z, te)
            if sc is not None:
                try:
                    sc.feed(np.zeros(int(scenes.SR * secs / k), np.float32), te)
                except Exception:   # the band listener must never stop the beat finder
                    sc = None
            if have[3]:
                try:
                    self.record(z, have[3], wall0 + te - len(z) / SR)
                except (OSError, wave.Error):
                    self.stop_recording()
        return sc

    def reopen(self, old, have, live, an, sc, clock0, wall0):
        """Opens the live input again, keeping what was learned about the band. Returns (input or None, band listener);
        None means it is tried again in a few seconds."""
        tp = time.perf_counter()
        if old is not None:
            old.close()
        gap = tp - live["data"]
        try:
            inp = open_live(have[1])
        except OSError as e:
            live["retry"] = tp + RETRY
            note = str(e) if isinstance(e, Missing) else f"Could not open the sound: {e}"
            if note != live["note"]:
                live["note"] = note
                log("listening:", note)
                self.report({"ok": False, "on": False, "note": note})
            return None, sc
        self.reconnects += 1
        live.update(data=time.perf_counter(), zeros=None, next=tp + ZEROS, retry=None, back=True, note="")
        if gap > NO_DATA:
            sc = self.fill(an, sc, have, min(gap, GAP_MAX), tp - clock0, wall0)
        return inp, sc

    def check_live(self, inp, raw, have, live, an, sc, clock0, wall0):
        """Watches the live input: nothing at all for 2 s, or exact digital silence for 10 s, and it is opened again
        (at most once every 10 s). Returns (input, band listener); the input is None when it could not be opened."""
        tp = time.perf_counter()
        if raw:
            live["data"] = tp
            if np.frombuffer(raw[:len(raw) // 2 * 2], dtype="<i2").any():
                if live["back"]:
                    log(f"listening: the sound is back after opening {inp.name or 'the input'} again ({self.reconnects} so far)")
                live["zeros"], live["back"] = None, False
            elif live["zeros"] is None:
                live["zeros"] = tp
        nothing = tp - live["data"] > NO_DATA
        if not (nothing or live["zeros"] is not None and tp - live["zeros"] > ZEROS) or tp < live["next"]:
            return inp, sc
        if not live["back"]:   # (said once, not every 10 s through a long silence)
            log(f"listening: {inp.name or 'the input'} gave {'nothing' if nothing else 'only silence'} "
                f"for {NO_DATA if nothing else ZEROS:g} s: opening it again")
        return self.reopen(inp, have, live, an, sc, clock0, wall0)

    def run(self):
        have, inp, an, clock0, wall0 = None, None, None, 0.0, 0.0
        last_report, silent_for = 0.0, 0.0
        sc, seen = None, 0      # the band listener (scenes.py) and how many of its events have been passed on
        live = self.fresh_live()
        while True:
            with self.lock:
                want = self.want
            if want != have:
                if inp:
                    inp.close()
                self.stop_recording()
                inp, an, sc, have, silent_for = None, None, None, want, 0.0
                live = self.fresh_live()
                if want[0] == "off":
                    self.report({"ok": False, "on": False, "note": "Off"})
                elif np is None:
                    self.report({"ok": False, "on": False, "note": "Listening needs numpy (pip install numpy)"})
                else:
                    try:
                        inp = open_live(want[1]) if want[0] == "live" else FileInput(want[1], want[2])
                    except (OSError, EOFError, wave.Error) as e:
                        inp = None
                        note = str(e) if isinstance(e, Missing) else f"Could not open the sound: {e}"
                        if want[0] == "live":   # a live device is looked for again until it opens
                            live.update(retry=time.perf_counter() + RETRY, note=note)
                            log("listening:", note)
                        self.report({"ok": False, "on": False, "note": note})
                    an = Analyser()
                    sc, seen = (scenes.Scenes(beat=an) if scenes else None), 0
                    clock0, wall0 = time.perf_counter(), time.time()
                    live["data"] = clock0
                    if inp:
                        self.report({"ok": True, "on": True, "note": "Listening", "source": want[0]})
            if not inp:
                if live["retry"] and an is not None and time.perf_counter() >= live["retry"]:
                    inp, sc = self.reopen(None, have, live, an, sc, clock0, wall0)
                time.sleep(0.2)
                continue
            try:
                raw = inp.read()
            except (OSError, wave.Error) as e:
                self.report({"ok": False, "on": False, "note": f"Sound stopped: {e}"})
                inp.close()
                inp, have = None, None
                time.sleep(1)
                continue
            if raw:
                x = np.frombuffer(raw[:len(raw) - len(raw) % (2 * inp.ch)], dtype="<i2").astype(np.float32) / 32768
                if inp.ch > 1:
                    x = x.reshape(-1, inp.ch).mean(1)
                # the band listener hears up to 11 kHz (hi-hats, cymbals): it gets the sound at 22050 a second
                if sc is not None:
                    S2 = scenes.SR
                    if inp.rate == S2:
                        x22 = x
                    elif inp.rate % S2 == 0:
                        f2 = inp.rate // S2
                        x22 = x[:len(x) // f2 * f2].reshape(-1, f2).mean(1)
                    else:
                        x22 = np.interp(np.arange(0, len(x), inp.rate / S2), np.arange(len(x)), x).astype(np.float32)
                if inp.rate % SR == 0:
                    f = inp.rate // SR
                    x = x[:len(x) // f * f].reshape(-1, f).mean(1)
                else:
                    x = np.interp(np.arange(0, len(x), inp.rate / SR), np.arange(len(x)), x).astype(np.float32)
                # the analysis clock is seconds since listening started; live sound is about 40 ms old when read
                t_end = time.perf_counter() - clock0 - (0.04 if isinstance(inp, LiveInput) else 0)
                an.feed(x, t_end)
                if sc is not None:
                    try:
                        sc.feed(x22, t_end)
                    except Exception:   # the band listener must never stop the beat finder
                        sc = None
                if isinstance(inp, LiveInput) and have[3]:
                    try:
                        self.record(x, have[3], wall0 + t_end - len(x) / SR)
                    except (OSError, wave.Error):
                        self.stop_recording()
            if isinstance(inp, LiveInput):
                inp, sc = self.check_live(inp, raw, have, live, an, sc, clock0, wall0)
                if inp is None:   # the device has gone: looked for again every few seconds (see above)
                    continue
            now = time.perf_counter()
            # a big moment (a drop, a crash, thunder) is passed on at once, not at the next quarter second
            fresh = sc is not None and any(k in MOMENTS for _, k, _ in sc.events[seen:])
            if now - last_report >= 0.25 or fresh:
                last_report = now
                db = an.downbeat()   # analysis clock: seconds since listening began, so time of day is wall0 + db
                # nothing at all for three seconds: no cable, a muted device, or the wrong device chosen
                silent_for = 0.0 if an.level > 0.002 else silent_for + 0.25
                silent = silent_for >= 3
                note = ("Listening, but no sound is coming in: check the device and the cable" if silent else
                        "Listening" + (f", {an.bpm:.0f} BPM" if an.bpm and an.steady >= 0.2 else ", no steady beat" if an.frames > FPS * 8 else ""))
                self.report({
                    "ok": True, "on": True, "source": have[0], "silent": silent,
                    "note": note,
                    "bpm": round(an.bpm, 2), "steady": round(an.steady, 2), "energy": round(an.energy, 3),
                    "fast": round(an.fast, 3), "quiet": an.quiet, "level": round(min(1.0, an.level * 4), 3),
                    "downbeat": int((wall0 + db) * 1000) if db is not None and an.steady >= 0.2 else 0,
                    # a beat and its number, so the app can keep the bar start a person chose
                    "beat": int((wall0 + an.beat_t) * 1000) if an.beat_t is not None and an.steady >= 0.2 else 0, "beatN": an.beat_n,
                    "recording": os.path.basename(self.recording) if self.recording else "",
                    "pos": round(inp.position(), 1) if isinstance(inp, FileInput) else None,
                    "device": inp.name if isinstance(inp, LiveInput) else "", "reconnects": self.reconnects,
                    "t": int(time.time() * 1000),
                    **(self.band(sc, seen, wall0) if sc is not None else {}),
                })
                if sc is not None:
                    seen = len(sc.events)
            time.sleep(0.01)
