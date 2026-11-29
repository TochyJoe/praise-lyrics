"""Praise Lyrics: runs Resolume Arena for the show (the "director"), through Resolume's own web control.

Setup (once): a deck called "Praise Lyrics" in the open composition, with the backgrounds on the bottom layer
(their clip names start with "Praise" or "Worship") and the lyrics (the Praise Lyrics NDI source) on the top layer.
Other decks are never touched.

During the service, and only while that deck is the one selected in Resolume:
- each new song gets a background that suits Praise or Worship, with a soft crossfade;
- Resolume's tempo is kept on the band's, so beat-synced loops stay in step;
- worship backgrounds play slower and brighten as the worship rises; quiet moments (prayer, preaching) dim them;
- in Praise, the background punches on the beat and flashes at the drop (never a strobe).
"""
import http.client
import json
import math
import os
import threading
import time
import urllib.parse

DECK = "Praise Lyrics"
# looks where the letters are full of a picture: the background is dimmed behind them, so the letters carry the light
DIM_LOOKS = ("window", "glowwin", "giantname", "holymix", "dropmix", "namewall")
PEAK_LOOKS = ("shout", "drop", "stadium", "slam", "party", "dropmix", "slice", "speed")
BRIGHT = ("BrightnessContrast", "Bright.Contrast")   # Resolume 7.23 lists it as Bright.Contrast but names it BrightnessContrast
v = lambda p: p.get("value") if isinstance(p, dict) else p


class Api:
    """Resolume's web control, over one kept-open connection."""

    def __init__(self, port):
        self.port, self.c = port, None

    def req(self, method, path, body=None, text=False, timeout=4):
        data = None if body is None else (body.encode("utf-8") if text else json.dumps(body).encode("utf-8"))
        for attempt in (1, 2):
            try:
                if self.c is None:
                    self.c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=timeout)
                headers = {"Content-Type": "text/plain" if text else "application/json"} if data is not None else {"Content-Length": "0"}
                self.c.request(method, "/api/v1" + path, body=data, headers=headers)
                r = self.c.getresponse()
                return r.status, r.read()
            except (OSError, http.client.HTTPException):
                try:
                    self.c.close()
                except (OSError, AttributeError):
                    pass
                self.c = None
                if attempt == 2:
                    raise

    def get(self, path, timeout=8):
        status, body = self.req("GET", path, timeout=timeout)
        if status != 200:
            raise OSError(f"Resolume answered {status} for {path}")
        return json.loads(body)

    def set(self, pid, value):
        return self.req("PUT", f"/parameter/by-id/{pid}", {"value": value})[0]

    def post(self, path, text=None):
        return self.req("POST", path, text, text=True)[0]


def file_url(path):
    return "file:///" + urllib.parse.quote(path.replace("\\", "/"), safe=":/")


def backgrounds(folder):
    """The background loops in the folder: [(mode, title, path)]. Resolume's own DXV .mov is preferred over the spare .mp4."""
    known = {"gangan": "praise", "akwete": "praise", "adire": "worship", "gele": "worship"}
    found = {}
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return []
    for n in names:
        low = n.lower()
        if not low.endswith((".mov", ".mp4")):
            continue
        key = next((k for k in known if low.startswith(k)), None)
        mode = known.get(key) or ("worship" if "worship" in low else "praise")
        title = n.split(" - ")[0].split(" (")[0].rsplit(".", 1)[0].strip()
        if title not in found or low.endswith(".mov"):
            found[title] = (mode, title, os.path.join(folder, n))
    order = {"praise": 0, "worship": 1}
    return sorted(found.values(), key=lambda x: (order[x[0]], x[1]))


def find(comp):
    """Our deck, and whether it is the selected one."""
    for d in comp.get("decks", []):
        if v(d.get("name")) == DECK:
            return d, bool(v(d.get("selected")))
    return None, False


def setup(port, folder):
    """Builds (or refreshes) the Praise Lyrics deck. Returns a short note for the control page."""
    api = Api(port)
    comp = api.get("/composition")
    deck, _ = find(comp)
    if not deck:
        if api.post("/composition/decks/add") not in (200, 204):
            raise OSError("Resolume would not add a deck (is the composition locked?)")
        comp = api.get("/composition")
        deck = comp["decks"][-1]
        api.set(deck["name"]["id"], DECK)
    api.post(f"/composition/decks/by-id/{deck['id']}/select")
    time.sleep(0.4)
    comp = api.get("/composition")
    while len(comp["layers"]) < 2:
        api.post("/composition/layers/add")
        comp = api.get("/composition")
    bg, top = 1, len(comp["layers"])
    loops = backgrounds(folder)
    if not loops:
        raise OSError(f"no background videos found in {folder}")
    for col, (mode, title, path) in enumerate(loops, 1):
        while len(comp["columns"]) < col:
            api.post("/composition/columns/add")
            comp = api.get("/composition")
        if api.post(f"/composition/layers/{bg}/clips/{col}/open", file_url(path)) not in (200, 204):
            raise OSError(f"Resolume could not open {os.path.basename(path)}")
        time.sleep(0.3)
        clip = api.get(f"/composition/layers/{bg}/clips/{col}")
        api.set(clip["name"]["id"], f"{mode.title()}: {title}")
        if mode == "praise":
            api.set(clip["transporttype"]["id"], "BPM Sync")   # the loops are 16 beats long: they follow the tempo
        if not any(e.get("name") in BRIGHT for e in (clip.get("video") or {}).get("effects", [])):
            api.post(f"/composition/layers/{bg}/clips/{col}/effects/video/add", "effect:///video/Bright.Contrast")
    sources = api.get("/sources").get("video", [])
    ndi = next((s.get("name") for s in sources if "(Praise Lyrics)" in (s.get("name") or "")), None)
    if ndi:
        api.post(f"/composition/layers/{top}/clips/1/open", "source:///video/" + urllib.parse.quote(ndi, safe=""))
        time.sleep(0.3)
        clip = api.get(f"/composition/layers/{top}/clips/1")
        api.set(clip["name"]["id"], "Lyrics")
        api.post(f"/composition/layers/{top}/clips/1/connect")
    layer = api.get(f"/composition/layers/{bg}")
    api.set(layer["transition"]["duration"]["id"], 1.5)
    api.post(f"/composition/layers/{bg}/clips/1/connect")
    note = f"Ready: {len(loops)} backgrounds on layer {bg}" + (f", lyrics on layer {top}" if ndi else ", but the Praise Lyrics NDI source was not found")
    return note + ". Save the composition in Resolume (Ctrl+S) to keep it."


class Director:
    """Runs in the background. read() gives the app's state: cfg, mode, song, slide, slide time, music."""

    RATE = 25   # updates a second while running

    def __init__(self, read, report):
        self.read, self.report = read, report
        self.api = None
        self.map = None
        self.mapped_at = 0.0
        self.song, self.mode, self.clip = None, None, None
        self.turn = {"praise": 0, "worship": 0}
        self.master = None
        self.sent = {}
        self.resync_beat = None
        self.burst_bar = None   # the bar the last strobe burst started on
        threading.Thread(target=self.run, daemon=True).start()

    def note(self, ok, text):
        self.report(ok, text)

    def refresh(self):
        """Learns where everything is in our deck (ids change when clips are loaded)."""
        comp = self.api.get("/composition")
        deck, selected = find(comp)
        if not deck:
            self.map = None
            return "Press Set up Resolume on this page first"
        if not selected:
            if self.map:
                self.restore()
            self.map = None
            return f"Select the {DECK} deck in Resolume to let the app run it"
        layers = comp["layers"]
        bg = layers[0]
        clips = []
        for i, cl in enumerate(bg.get("clips", []), 1):
            name = (v(cl.get("name")) or "").strip()
            low = name.lower()
            if v(cl.get("connected")) in (None, "Empty") or not (low.startswith("praise") or low.startswith("worship")):
                continue
            fx = {e.get("name"): e for e in (cl.get("video") or {}).get("effects", [])}
            tp = (fx.get("Transform") or {}).get("params", {})
            bc = (fx.get(BRIGHT[0]) or fx.get(BRIGHT[1]) or {}).get("params", {})
            clips.append({"i": i, "name": name, "mode": "worship" if low.startswith("worship") else "praise",
                          "scale": (tp.get("Scale") or {}).get("id"), "bright": (bc.get("Brightness") or {}).get("id"),
                          "speed": ((cl.get("transport") or {}).get("controls", {}).get("speed") or {}).get("id"),
                          # each clip dims itself: the layers are shared with the other decks, so the layer is left alone
                          "opacity": ((cl.get("video") or {}).get("opacity") or {}).get("id"),
                          "connected": v(cl.get("connected")) == "Connected"})
        tc = comp.get("tempocontroller") or comp.get("tempo_controller") or {}
        top = len(layers)
        lyr = next(((i, v(cl.get("connected")) == "Connected") for i, cl in enumerate(layers[-1].get("clips", []), 1)
                    if (v(cl.get("name")) or "").strip().lower() == "lyrics"), None)
        self.map = {"clips": clips, "tempo": (tc.get("tempo") or {}).get("id"),
                    "rs_tempo": v(tc.get("tempo")), "resync": (tc.get("resync") or {}).get("id")}
        if lyr and not lyr[1] and top > 1:   # the lyrics are always on while the app runs Resolume
            self.api.post(f"/composition/layers/{top}/clips/{lyr[0]}/connect")
        live = next((c for c in clips if c["connected"]), None)
        if live and not self.clip:
            self.clip = live
        return None

    def run(self):
        last_map_try = 0.0
        while True:
            try:
                s = self.read()
                cfg = s["cfg"]
                if cfg.get("resolume") != "auto":
                    if self.map and self.api:
                        self.restore()
                    self.map, self.api = None, None
                    self.note(False, "Off: Resolume is run by hand")
                    time.sleep(0.5)
                    continue
                if self.api is None or self.api.port != s["port"]:
                    self.api = Api(s["port"])
                now = time.time()
                if now - last_map_try > 3:
                    last_map_try = now
                    problem = self.refresh()
                    if problem:
                        self.note(False, problem)
                if not self.map:
                    time.sleep(0.5)
                    continue
                self.step(s, now)
                time.sleep(1 / self.RATE)
            except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException) as e:
                self.map, self.api = None, None
                self.note(False, "Resolume is not answering. Is it open, with its web server on?" if isinstance(e, OSError) else f"Resolume: {e}")
                time.sleep(2)

    def restore(self):
        """When the app lets go of Resolume, its clips go back to normal: full brightness, normal size, no flash."""
        for c in self.map["clips"]:
            for key, pid, val in ((f"opacity{c['i']}", c["opacity"], 1.0), (f"scale{c['i']}", c["scale"], 100.0), (f"bright{c['i']}", c["bright"], 0.0)):
                if pid is not None and self.sent.get(key) not in (None, val):
                    self.api.set(pid, val)
                    self.sent[key] = val
        self.master = None

    def put(self, key, pid, value, close=0.0):
        """Sends a value only when it changed (by more than close), so Resolume is not flooded."""
        if pid is None:
            return
        old = self.sent.get(key)
        if old is not None and (old == value or close and isinstance(value, float) and abs(old - value) <= close):
            return
        self.sent[key] = value
        self.api.set(pid, value)

    def step(self, s, now):
        m, cfg, music = self.map, s["cfg"], s["music"]
        mode = s["mode"]
        # total silence means no input is connected: that is not a quiet moment, so nothing is dimmed for it
        hearing = cfg.get("music") != "off" and music.get("ok") and music.get("on") and not music.get("silent")
        energy = music.get("energy", 0.5) if hearing else 0.5
        quiet = hearing and music.get("quiet")
        bpm, anchor = cfg["bpm"], cfg["anchor"]

        # a new song, or Praise turned into Worship: a new background that suits it
        pool = [c for c in m["clips"] if c["mode"] == mode] or m["clips"]
        if pool and (s["song"] != self.song or mode != self.mode or self.clip is None or self.clip["i"] not in [c["i"] for c in m["clips"]]):
            self.song, self.mode = s["song"], mode
            choices = [c for c in pool if not self.clip or c["i"] != self.clip["i"]] or pool
            self.clip = choices[self.turn[mode] % len(choices)]
            self.turn[mode] += 1
            if self.master is not None:   # it comes in at the brightness the wall has now
                self.put(f"opacity{self.clip['i']}", self.clip["opacity"], round(self.master, 3))
            self.api.post(f"/composition/layers/1/clips/{self.clip['i']}/connect")
            self.put(f"speed{self.clip['i']}", self.clip["speed"], 0.6 if mode == "worship" else 1.0)
            self.note(True, f"Running: {self.clip['name']}")

        # Resolume's tempo follows the app's (unless the app is following Resolume), and is lined up on a downbeat now and then
        if cfg.get("tempo") != "resolume" and m["tempo"]:
            self.put("tempo", m["tempo"], round(float(bpm), 2), 0.05)
            beat = (now * 1000 - anchor) * bpm / 60000
            bar = int(beat // 16) * 16
            if self.resync_beat != bar and beat - bar < 0.15 and m["resync"]:
                self.resync_beat = bar
                self.api.set(m["resync"], True)

        # how bright the background is: dim when the music stops; in Worship it grows with the swell
        target = 0.3 if quiet else (0.45 + 0.5 * energy if mode == "worship" else 1.0)
        look = s["slide"].get("look") or cfg.get("pattern")
        if cfg.get("dimWall", True) and look in DIM_LOOKS and not quiet:
            target *= 0.45 if mode == "praise" else 0.6
        self.master = target if self.master is None else self.master + (target - self.master) * 0.06
        if self.clip:
            self.put(f"opacity{self.clip['i']}", self.clip["opacity"], round(self.master, 3), 0.01)

        # Praise only: a small punch on every beat (more on the first of the bar), a flash when the drop lands,
        # and, only if switched on, the safe strobe at the party peak
        c = self.clip
        beat = (now * 1000 - anchor) * bpm / 60000
        sl, at = s["slide"], s["slide_at"]
        fx = c and mode == "praise" and not quiet
        if fx and cfg.get("rsFx", True):
            ph, bar_start = beat % 1, int(beat) % 4 == 0
            env = math.exp(-5 * ph)   # up on the beat, then dying away
            scale = 100 * (1 + (0.035 if bar_start else 0.02) * env * (0.5 + 0.5 * energy))
            self.put(f"scale{c['i']}", c["scale"], round(scale, 2), 0.15)
        elif c:
            self.put(f"scale{c['i']}", c["scale"], 100.0)
        flash = 0.0
        # the drop chosen by the app, or picked by hand on the control page
        if fx and cfg.get("rsFx", True) and (sl.get("look") in ("drop", "dropmix") or cfg.get("pattern") in ("drop", "dropmix")) and at:
            b0 = (at * 1000 - anchor) * bpm / 60000
            t_drop = anchor / 1000 + (-(-b0 // 4) * 4 + 4) * 60 / bpm
            d = now - t_drop
            if 0 <= d < 0.4:
                flash = 0.55 * (1 - d / 0.4)
        strobe = 0.0
        if fx and cfg.get("rsStrobe") and hearing:
            # the safe strobe: bursts of two bars, at most one every 16 bars, one flash a beat but never more than three a
            # second, softened (a brighter picture, not white light), and never in Worship or when the music is quiet
            bar = int(beat // 4)
            peak = music.get("fast", 0) >= 0.85 and (sl.get("look") in PEAK_LOOKS or sl.get("count", 0) >= 4)
            if peak and (self.burst_bar is None or bar >= self.burst_bar + 16 or bar < self.burst_bar):
                self.burst_bar = bar
            if self.burst_bar is not None and self.burst_bar <= bar < self.burst_bar + 2:
                every = 1 if bpm <= 180 else 2
                if int(beat) % every == 0:
                    # 80 ms at full strength, then 80 ms to fade: long enough for every flash to reach Resolume
                    dt = (beat % 1) * 60 / bpm
                    strobe = 0.35 if dt < 0.08 else 0.35 * max(0.0, 1 - (dt - 0.08) / 0.08)
        if c:
            self.put(f"bright{c['i']}", c["bright"], round(max(flash, strobe), 3), 0.02)
