"""Praise Lyrics: runs Resolume Arena for the show (the "director"), through Resolume's own web control.

Setup (once, with the Set up Resolume button): a deck called "Praise & Worship" (before 3.10: "Praise Lyrics"), and on top of the composition a layer
group "Praise Lyrics" with four layers, bottom to top:
  Wall base  a black picture, so nothing from other decks shows through when the background is dimmed
  Worship    the worship backgrounds (slow, soft)
  Praise     the praise backgrounds (bright, on the tempo)
  Lyrics     the Praise Lyrics NDI source
Any loop dropped into the Worship or Praise layer of that deck is used; no special names are needed.
Other decks are never touched, and the four layers are emptied when another deck is selected.

During the service, and only while that deck is the one selected in Resolume:
- each song gets its own background (the same one every week), and a second one for its choruses and vamps;
- Praise and Worship crossfade between the two layers, each loop keeps running through the fade;
- Resolume's tempo is kept on the band's, so beat-synced loops stay in step;
- worship backgrounds play slower and brighten as the worship rises; quiet moments (prayer, preaching) dim them;
- in Praise, the background punches on the beat and flashes at the drop (never a strobe, unless switched on).
The letters of the picture looks are windows onto this background (the app cuts them out and darkens the rest itself).

3.11:
- Going to the Manual deck (the Manual button on the control page, or the Manual tab clicked in Resolume) fades the
  whole layer group out over 4 seconds, like the end of a film, before the app lets go; coming back fades it in.
- Intro clips: when a section is picked, the DC Angels logo plays once, then (Praise only) the hype clip plays once,
  then the section's own background, each one starting on the last frame of the one before. They sit in the Intros
  folder next to the backgrounds and are loaded into the Praise layer by themselves; a missing one is skipped.
"""
import http.client
import json
import math
import os
import struct
import threading
import time
import urllib.parse
import zlib

DECK = "Praise & Worship"   # 3.10: the clean composition names it so; the old name still works
DECK_NAMES = (DECK, "Praise Lyrics")
GROUP = "Praise Lyrics"
BASE, WORSHIP, PRAISE, LYRICS = "Wall base", "Worship", "Praise", "Lyrics"
STACK = (BASE, WORSHIP, PRAISE, LYRICS)   # bottom to top
# looks where the letters are full of a picture: without letter windows, the background is dimmed behind them
DIM_LOOKS = ("window", "glowwin", "giantname", "holymix", "dropmix", "namewall", "callresp")
PEAK_LOOKS = ("shout", "drop", "stadium", "slam", "party", "dropmix", "slice", "speed")
BRIGHT = ("BrightnessContrast", "Bright.Contrast")   # Resolume 7.23 lists it as Bright.Contrast but names it BrightnessContrast
FADE = 2.0   # seconds for Praise <-> Worship
# the effects that follow the band: added to every loop, bypassed whenever they are not in use (no cost then)
BAND_FX = {"Hue Rotate": "HueRotate", "Saturation": "Saturation", "Tint": "Tint", "Shift RGB": "ShiftRGB", "RadialBlur": "RadialBlur"}
PRAISE_ONLY = ("ShiftRGB", "RadialBlur")      # never blur or colour-split in Worship
STORM = ("#04060dff", "#a9b8ffff")            # the thunderstorm tint: night blue
FLASH_LIMIT = 3                               # flashes in any one second, at most (photosensitive safety)
LAYER_FADE = 1.5          # the Worship and Praise layers' own crossfade (set by Set up Resolume)
MANUAL = "Manual"         # the deck for everything else: the app fades out and hands Resolume over to it
FADE_OUT = 4.0            # seconds: going to Manual, the wall fades out like the end of a film
FADE_IN = 2.0             # seconds: and fades back in when a section is picked again
# the intro clips: in the Intros folder next to the backgrounds; any of them may be missing (that step is skipped)
INTROS = "Intros"
INTRO_FILES = (("logo", "DC Angels logo", 5.0), ("hype", "Praise hype", 30.0))   # key, file name, length if Resolume does not say
INTRO = "Intro: "         # their clip names in the Praise layer (never used as backgrounds)
INTRO_NAMES = {base.lower() for _, base, _ in INTRO_FILES}
INTRO_STEPS = {"praise": ("logo", "hype"), "worship": ("logo",), "call": ("logo",)}
INTRO_IN = 0.5            # the first intro clip comes in over this; after that each clip starts on the last frame of the one before
LEAD = 0.02               # the next clip is started this much early (about the time Resolume takes to answer)
SILENT = -192.0           # Resolume's lowest clip volume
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
        if not low.endswith((".mov", ".mp4")) or low.rsplit(".", 1)[0] in INTRO_NAMES:
            continue   # (an intro clip left next to the backgrounds is never one of them)
        key = next((k for k in known if low.startswith(k)), None)
        mode = known.get(key) or ("worship" if "worship" in low else "praise")
        title = n.split(" - ")[0].split(" (")[0].rsplit(".", 1)[0].strip()
        if title not in found or low.endswith(".mov"):
            found[title] = (mode, title, os.path.join(folder, n))
    order = {"praise": 0, "worship": 1}
    return sorted(found.values(), key=lambda x: (order[x[0]], x[1]))


def black_png(path, w, h):
    """A plain black picture the size of the wall (a few hundred bytes)."""
    raw = b"".join(b"\x00" + bytes(w * 3) for _ in range(h))
    chunk = lambda tag, data: struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def find(comp):
    """Our deck, and whether it is the selected one."""
    for d in comp.get("decks", []):
        if (v(d.get("name")) or "").strip() in DECK_NAMES:
            return d, bool(v(d.get("selected")))
    return None, False


def our_layers(comp):
    """The four layers of our group by name ({} when the group is not there yet)."""
    for g in comp.get("layergroups", []) or []:
        if (v(g.get("name")) or "").strip() == GROUP:
            got = {}
            for L in g.get("layers", []) or []:
                name = (v(L.get("name")) or "").strip()
                if name in STACK and name not in got:
                    got[name] = L
            return got
    return {}


def filled(layer):
    """The clips that hold something, in slot order."""
    return [c for c in layer.get("clips", []) or [] if v(c.get("connected")) not in (None, "Empty")]


def is_intro(clip):
    return (v(clip.get("name")) or "").strip().startswith(INTRO)


def clip_path(clip):
    return (((clip.get("video") or {}).get("fileinfo") or {}).get("path")) or ""


def intro_files(folder):
    """The intro clips: {key: path}, from the Intros folder (or else the backgrounds folder itself).
    Resolume's own DXV .mov is preferred over .mp4."""
    found = {}
    for d in (os.path.join(folder or "", INTROS), folder or ""):
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for key, base, _ in INTRO_FILES:
            for ext in (".mov", ".mp4"):
                hit = next((n for n in names if n.lower() == (base + ext).lower()), None)
                if hit and key not in found:
                    found[key] = os.path.join(d, hit)
                    break
    return found


def load_intros(api, comp, folder):
    """Opens the intro clips of the Intros folder into empty slots of the Praise layer (once, and again when the file
    changes), set to play once at their own speed and silent. Nothing is shown: a clip that is opened is not played.
    Returns True when it opened one."""
    files = intro_files(folder)
    L = our_layers(comp).get(PRAISE)
    if not files or not L:
        return False
    opened = False
    for key, base, _ in INTRO_FILES:
        path = files.get(key)
        if not path:
            continue
        name = INTRO + base
        have = next((c for c in filled(L) if (v(c.get("name")) or "").strip() == name), None)
        if have and (os.path.normcase(clip_path(have)) == os.path.normcase(path) or v(have.get("connected")) == "Connected"):
            continue   # loaded already (and never swapped while it plays)
        slot = have or next((c for c in L.get("clips", []) if v(c.get("connected")) in (None, "Empty")), None)
        if slot is None:
            if api.post("/composition/columns/add") not in (200, 204):
                continue
            L = our_layers(api.get("/composition"))[PRAISE]
            slot = next((c for c in L.get("clips", []) if v(c.get("connected")) in (None, "Empty")), None)
            if slot is None:
                continue
        if api.post(f"/composition/clips/by-id/{slot['id']}/open", file_url(path)) not in (200, 204):
            continue
        time.sleep(0.3)
        clip = api.get(f"/composition/clips/by-id/{slot['id']}")
        api.set(clip["name"]["id"], name)
        controls = (clip.get("transport") or {}).get("controls") or {}
        for p, val in ((clip.get("transporttype"), "Timeline"), (clip.get("beatsnap"), "None"),
                       (controls.get("playmode"), "Play Once & Hold"), ((clip.get("audio") or {}).get("volume"), SILENT),
                       ((clip.get("video") or {}).get("resize"), "Fit")):   # as big as the wall allows, nothing cut off
            if isinstance(p, dict) and p.get("id") is not None:
                api.set(p["id"], val)
        opened = True
        L = our_layers(api.get("/composition"))[PRAISE]
    return opened


def setup(port, folder, width=2560, height=768):
    """Builds (or refreshes) the Praise Lyrics deck and layer group. Returns a short note for the control page.
    Resolume is left on the deck that was selected before, so nothing on the wall changes."""
    api = Api(port)
    comp = api.get("/composition")
    was = next((d["id"] for d in comp.get("decks", []) if v(d.get("selected"))), None)
    deck, _ = find(comp)
    if not deck:
        if api.post("/composition/decks/add") not in (200, 204):
            raise OSError("Resolume would not add a deck (is the composition locked?)")
        comp = api.get("/composition")
        deck = comp["decks"][-1]
        api.set(deck["name"]["id"], DECK)
    ndi, moved = None, 0
    try:
        api.post(f"/composition/decks/by-id/{deck['id']}/select")
        time.sleep(0.5)
        comp = api.get("/composition")

        # the group on top of the composition, with its four layers in order
        group = next((g for g in comp.get("layergroups", []) or [] if (v(g.get("name")) or "").strip() == GROUP), None)
        if not group:
            if api.post("/composition/layergroups/add") not in (200, 204):
                raise OSError("Resolume would not add a layer group (is the composition locked?)")
            comp = api.get("/composition")
            group = comp["layergroups"][-1]
            api.set(group["name"]["id"], GROUP)
        gi = [g["id"] for g in comp["layergroups"]].index(group["id"]) + 1
        for _ in range(8):
            comp = api.get("/composition")
            group = comp["layergroups"][gi - 1]
            if len(group.get("layers", [])) >= len(STACK):
                break
            if api.post(f"/composition/layergroups/{gi}/add-layer") not in (200, 204):
                raise OSError("Resolume would not add a layer to the group")
        layers = group["layers"]
        have = {(v(L.get("name")) or "").strip() for L in layers}
        if not set(STACK) <= have:
            # a new group: name its layers bottom to top (the group lists them in composition order, bottom first)
            for L, name in zip(layers, STACK):
                api.set(L["name"]["id"], name)
        comp = api.get("/composition")
        mine = our_layers(comp)
        if set(mine) != set(STACK):
            raise OSError("the Praise Lyrics layer group is missing some of its layers (Wall base, Worship, Praise, Lyrics)")

        def put_clip(layer_name, url, name, praise=False, effects=True):
            """Opens a clip into the layer's first empty slot, unless one with that name is there already."""
            L = our_layers(api.get("/composition"))[layer_name]
            if any((v(c.get("name")) or "").strip() == name for c in filled(L)):
                return False
            slot = next((c for c in L.get("clips", []) if v(c.get("connected")) in (None, "Empty")), None)
            if slot is None:
                api.post("/composition/columns/add")
                L = our_layers(api.get("/composition"))[layer_name]
                slot = next(c for c in L.get("clips", []) if v(c.get("connected")) in (None, "Empty"))
            if api.post(f"/composition/clips/by-id/{slot['id']}/open", url) not in (200, 204):
                raise OSError(f"Resolume could not open {name}")
            time.sleep(0.3)
            clip = api.get(f"/composition/clips/by-id/{slot['id']}")
            api.set(clip["name"]["id"], name)
            if praise and "transporttype" in clip:
                api.set(clip["transporttype"]["id"], "BPM Sync")   # the loops are 16 beats long: they follow the tempo
            have = {e.get("name") for e in (clip.get("video") or {}).get("effects", [])}
            if effects and not have & set(BRIGHT):
                api.post(f"/composition/clips/by-id/{slot['id']}/effects/video/add", "effect:///video/Bright.Contrast")
            if effects and "Exposure" not in have:
                api.post(f"/composition/clips/by-id/{slot['id']}/effects/video/add", "effect:///video/Exposure")
            return True

        loops = backgrounds(folder)
        if not loops:
            raise OSError(f"no background videos found in {folder}")
        for mode, title, path in loops:
            put_clip(PRAISE if mode == "praise" else WORSHIP, file_url(path), title, praise=mode == "praise")
        black = os.path.join(folder, "Wall base - black.png")
        if not os.path.isfile(black):
            black_png(black, int(width), int(height))
        put_clip(BASE, file_url(black), "Black", effects=False)
        sources = api.get("/sources").get("video", [])
        ndi = next((s.get("name") for s in sources if (s.get("name") or "").endswith("(Praise Lyrics)")), None)
        if ndi:
            put_clip(LYRICS, "source:///video/" + urllib.parse.quote(ndi, safe=""), "Lyrics", effects=False)
        comp = api.get("/composition")
        mine = our_layers(comp)
        for name in (WORSHIP, PRAISE):
            api.set(mine[name]["transition"]["duration"]["id"], 1.5)
        for name in STACK:   # Resolume gives layers added to a group half opacity
            api.set(mine[name]["video"]["opacity"]["id"], 1.0)
        # the 3.3/3.4 setup kept everything on the composition's first and last layers of this deck: those clips move here
        group_ids = {L["id"] for L in mine.values()}
        for L in comp.get("layers", []):
            if L["id"] in group_ids:
                continue
            for c in filled(L):
                n = (v(c.get("name")) or "").strip().lower()
                if n.startswith(("praise:", "worship:")) or n == "lyrics":
                    api.post(f"/composition/clips/by-id/{c['id']}/clear")
                    moved += 1
        load_intros(api, comp, folder)
        mine = our_layers(api.get("/composition"))
        p, w = len([c for c in filled(mine[PRAISE]) if not is_intro(c)]), len(filled(mine[WORSHIP]))
        intros = len([c for c in filled(mine[PRAISE]) if is_intro(c)])
    finally:
        if was and was != deck["id"]:
            api.post(f"/composition/decks/by-id/{was}/select")   # back to the deck that was showing
    note = f"Ready: layer group {GROUP} with {p} praise and {w} worship backgrounds" + (f" and {intros} intro clip{'s' * (intros != 1)}" if intros else "") \
        + ("" if ndi else ", but the Praise Lyrics NDI source was not found")
    if moved:
        note += f" (the old clips of the {DECK} deck were moved into it)"
    return note + ". Drop more loops into its Praise or Worship layer any time. Save the composition in Resolume (Ctrl+S) to keep it."


def song_pick(song, part, n):
    """Which of n backgrounds a song uses: the same every week, the next one for its choruses."""
    return (zlib.crc32((song or "song").encode()) + part) % n if n else 0


class Director:
    """Runs in the background. read() gives the app's state: cfg, holes, mode, song, slide, slide time, music."""

    RATE = 25   # updates a second while running

    def __init__(self, read, report):
        self.read, self.report = read, report
        self.api = None
        self.map = None
        self.sent = {}
        self.mix = None          # how much of the Praise layer shows over Worship (0..1)
        self.live = {PRAISE: None, WORSHIP: None}   # the clip playing on each background layer
        self.master = None
        self.resync_beat = None
        self.burst_bar = None    # the bar the last strobe burst started on
        self.deck_check = 0.0
        self.picked = (None, None, 0.0)   # song, mode and time of the last background change
        self.light = None                 # Exposure on the playing loops (0.5 = as it is)
        # following the band: flash times (for the 3-a-second limit), the flash now (start, strength), the storm's
        # start, the moments already used, smoothed values, and the rush burst after a drop
        self.bfx = {"flashes": [], "flash": (0.0, 0.0), "storm": None, "seen": set(), "sm": {}, "rush": None}
        # 3.11: handing over to the Manual deck and back, and the intro clips
        self.cmd_seq = None      # the last command from the control page (a section picked, Manual, Skip intro)
        self.gfade = None        # the whole layer group fading: {"a": from, "b": to, "t0", "dur", "then"}
        self.group = None        # the group's opacity {"id", "value"}
        self.away = False        # the app has handed Resolume over to another deck
        self.fade_in = None      # how fast the next takeover fades in (None: FADE_IN)
        self.group_back = None   # when the group goes back to full opacity, after its emptied layers (unseen)
        self.intro = None        # the intro playing: {"steps", "i", "slide_at", "t", "end", "fixed", "tried", "skip"}
        self.intro_wait = None   # the section whose intro starts as soon as the app runs the deck
        self.intro_out = None    # an intro cut short over the Worship background: (start, seconds) of its fade
        self.trans_back = None   # when the Praise layer gets its own crossfade back after an intro's cut
        self.pvol = None         # the Praise layer's own volume in Resolume (an intro with its sound opens it, then puts it back)
        threading.Thread(target=self.run, daemon=True).start()

    def where(self):
        """Where Resolume is for the control page: pw (the app runs it), fadeout, fadein, away (handed over)."""
        g = self.gfade
        if g:
            return "fadeout" if g["b"] < g["a"] else "fadein"
        return "pw" if self.map else "away" if self.away else ""

    def note(self, ok, text, bg=False, clip=""):
        it = self.intro
        self.report(ok, text, bg, clip, deck=self.where(), intro=it["steps"][it["i"]]["title"] if it and it["i"] >= 0 else "")

    def clip_info(self, cl):
        fx = {e.get("name"): e for e in (cl.get("video") or {}).get("effects", [])}
        tp = (fx.get("Transform") or {}).get("params", {})
        bc = (fx.get(BRIGHT[0]) or fx.get(BRIGHT[1]) or {}).get("params", {})
        ex = (fx.get("Exposure") or {}).get("params", {})

        def pid(effect, param):
            return (((fx.get(effect) or {}).get("params") or {}).get(param) or {}).get("id")

        band = {}
        for e in BAND_FX.values():
            if e in fx:
                band[e] = {"op": pid(e, "Opacity"), "by": ((fx[e].get("bypassed") or {}).get("id"))}
        if "HueRotate" in band:
            band["HueRotate"]["value"] = pid("HueRotate", "Hue Rotate")
        if "Saturation" in band:
            band["Saturation"]["value"] = pid("Saturation", "Saturation")
        return {"band": band, "contrast": (bc.get("Contrast") or {}).get("id"), "has": set(fx),
                "id": cl["id"], "name": (v(cl.get("name")) or "").strip(), "exposure": (ex.get("Exposure") or {}).get("id"),
                "scale": (tp.get("Scale") or {}).get("id"), "bright": (bc.get("Brightness") or {}).get("id"),
                "speed": ((cl.get("transport") or {}).get("controls", {}).get("speed") or {}).get("id"),
                # each clip dims itself, so the crossfade between the two layers stays separate from the dimming
                "opacity": ((cl.get("video") or {}).get("opacity") or {}).get("id"),
                "connected": v(cl.get("connected")) == "Connected"}

    def refresh(self, folder=None):
        """Learns where everything is in our deck (ids change when clips are loaded)."""
        comp = self.api.get("/composition")
        deck, selected = find(comp)
        mine = our_layers(comp)
        grp = next((g for g in comp.get("layergroups", []) or [] if (v(g.get("name")) or "").strip() == GROUP), None)
        op = ((grp or {}).get("video") or {}).get("opacity") or {}
        self.group = {"id": op["id"], "value": op.get("value")} if op.get("id") is not None else None
        if not deck or set(mine) != set(STACK):
            if self.map:
                self.let_go(clear=False)
            self.map = None
            return "Press Set up Resolume on this page first"
        if not selected:
            if self.map:
                # the Manual tab clicked in Resolume itself: the wall fades out like the end of a film, then the app lets go
                if not (self.gfade and self.gfade["b"] < self.gfade["a"]):
                    self.start_fade_out(time.time(), select=False)
                return None
            return (f"Handed over to the {MANUAL} deck. Pick a section on this page to bring {DECK} back" if self.away
                    else f"Select the {DECK} deck in Resolume to let the app run it")
        if folder and load_intros(self.api, comp, folder):
            comp = self.api.get("/composition")
            mine = our_layers(comp)
        bgs = {name: [self.clip_info(c) for c in filled(mine[name]) if not is_intro(c)] for name in (PRAISE, WORSHIP)}
        # every loop gets Resolume's Exposure effect (0.5 changes nothing): it adds light inside window letters
        missing = [c["id"] for name in (PRAISE, WORSHIP) for c in bgs[name] if c["exposure"] is None]
        for cid in missing:
            self.api.post(f"/composition/clips/by-id/{cid}/effects/video/add", "effect:///video/Exposure")
        # and the effects that follow the band (Brightness/Contrast too, for loops added by hand). Each one is set to
        # do nothing and bypassed straight away, before the loop can ever be seen with it.
        added = set()
        for name in (PRAISE, WORSHIP):
            for c in bgs[name]:
                if not (set(BRIGHT) & c["has"]):
                    self.api.post(f"/composition/clips/by-id/{c['id']}/effects/video/add", "effect:///video/Bright.Contrast")
                    added.add(c["id"])
                for add, shown in BAND_FX.items():
                    # Tint and RadialBlur show something at Resolume's own defaults (a red tint, a blur): they are only
                    # ever added to a loop that is not playing, so not even one wrong frame reaches the wall
                    if c["connected"] and shown in ("Tint", "RadialBlur"):
                        continue
                    if shown not in c["has"] and (name == PRAISE or shown not in PRAISE_ONLY):
                        self.api.post(f"/composition/clips/by-id/{c['id']}/effects/video/add", "effect:///video/" + add.replace(" ", "%20"))
                        added.add(c["id"])
        for cid in added:
            self.settle_new(cid)
        if missing or added:
            comp = self.api.get("/composition")
            mine = our_layers(comp)
            bgs = {name: [self.clip_info(c) for c in filled(mine[name]) if not is_intro(c)] for name in (PRAISE, WORSHIP)}
        intros = {}
        for c in filled(mine[PRAISE]):
            nm = (v(c.get("name")) or "").strip()
            for key, base, secs in INTRO_FILES:
                if nm == INTRO + base:
                    fi = (c.get("video") or {}).get("fileinfo") or {}
                    ms = fi.get("duration_ms") or ((c.get("transport") or {}).get("position") or {}).get("max")
                    intros[key] = {"id": c["id"], "title": base, "path": clip_path(c), "secs": float(ms) / 1000 if ms else secs,
                                   "opacity": ((c.get("video") or {}).get("opacity") or {}).get("id"),
                                   "volume": ((c.get("audio") or {}).get("volume") or {}).get("id")}
        tc = comp.get("tempocontroller") or comp.get("tempo_controller") or {}
        first = self.map is None
        self.map = {"deck": deck["id"], "bgs": bgs, "layer": {n: mine[n]["id"] for n in STACK}, "intros": intros,
                    "praise_opacity": ((mine[PRAISE].get("video") or {}).get("opacity") or {}).get("id"),
                    "praise_trans": ((mine[PRAISE].get("transition") or {}).get("duration") or {}).get("id"),
                    "praise_vol": ((mine[PRAISE].get("audio") or {}).get("volume") or {}).get("id"),
                    "base": next((c["id"] for c in filled(mine[BASE])), None),
                    "base_on": any(v(c.get("connected")) == "Connected" for c in filled(mine[BASE])),
                    "lyrics": next((c["id"] for c in filled(mine[LYRICS])), None),
                    "lyrics_on": any(v(c.get("connected")) == "Connected" for c in filled(mine[LYRICS])),
                    "tempo": (tc.get("tempo") or {}).get("id"), "resync": (tc.get("resync") or {}).get("id")}
        if self.sent.get("pvol") is None:   # the Praise layer's volume as set in Resolume (not while an intro has it open)
            self.pvol = ((mine[PRAISE].get("audio") or {}).get("volume") or {}).get("value")
        if first:
            # taking over: when our layers were empty (back from another deck) they fill up unseen and the wall fades in,
            # never a cut; a group left part-faded (the app was restarted in a fade) comes back up too
            self.away, self.group_back = False, None
            if self.group:
                gv = self.group["value"] if isinstance(self.group["value"], (int, float)) else 1.0
                if not self.map["base_on"]:
                    self.api.set(self.group["id"], 0.0)
                    gv = 0.0
                self.gfade = {"a": gv, "b": 1.0, "t0": time.time(), "dur": self.fade_in or FADE_IN, "then": None} if gv < 0.99 else None
            self.fade_in = None
        # the base, the worship layer and the lyrics start at full opacity (Resolume gives layers added to a group half),
        # and the base and the lyrics are always on while the app runs Resolume
        for name in (BASE, WORSHIP, LYRICS) if first else ():   # when taking over (a fade made by hand later is left alone)
            op = (mine[name].get("video") or {}).get("opacity") or {}
            if op.get("id") is not None and op.get("value") != 1.0:
                self.api.set(op["id"], 1.0)
        for key in ("base", "lyrics"):
            if self.map[key] and not self.map[key + "_on"]:
                self.api.post(f"/composition/clips/by-id/{self.map[key]}/connect")
        for name in (PRAISE, WORSHIP):
            self.live[name] = next((c for c in bgs[name] if c["connected"]), None)
        if first:
            self.sent = {}
            self.mix = None
            self.bfx["clean"] = set()     # after taking over (or Resolume restarted), every loop is checked again
        return None

    def settle_new(self, cid):
        """Newly added band effects: set to do nothing (and the colour split, rush and storm tint made ready)."""
        cl = self.api.get(f"/composition/clips/by-id/{cid}")
        for e in (cl.get("video") or {}).get("effects", []):
            p, n = e.get("params") or {}, e.get("name")
            pid = lambda k: (p.get(k) or {}).get("id")
            if n in BAND_FX.values():
                self.api.set(pid("Opacity"), 0.0)
                if (e.get("bypassed") or {}).get("id") is not None:
                    self.api.set(e["bypassed"]["id"], True)
            if n == "Saturation":
                self.api.set(pid("Saturation"), 0.5)
            elif n == "ShiftRGB":
                for k, val in (("R", 0.025), ("G", 0.0), ("B", -0.025), ("Distance", 1.0)):
                    self.api.set(pid(k), val)
            elif n == "RadialBlur":
                self.api.set(pid("Distance"), 0.12)
            elif n == "Tint":
                self.api.set(pid("Black To"), STORM[0])
                self.api.set(pid("White To"), STORM[1])
            elif n in BRIGHT:
                self.api.set(pid("Brightness"), 0.0)
                self.api.set(pid("Contrast"), 0.0)

    def run(self):
        last_map_try = 0.0
        while True:
            try:
                s = self.read()
                cfg = s["cfg"]
                cmd = s.get("cmd") or {}
                if cfg.get("resolume") != "auto":
                    if self.map and self.api:
                        self.let_go(clear=False)   # run by hand from now on: everything stays as it is, at normal settings
                    elif self.api and self.group and self.gfade:
                        self.api.set(self.group["id"], 1.0)   # (a fade cut off half way: the group back to full)
                    self.map, self.api = None, None
                    self.gfade = self.intro_wait = None
                    self.cmd_seq = cmd.get("seq", 0)   # what was pressed while the app was not running Resolume is not done later
                    self.note(False, "Off: Resolume is run by hand")
                    time.sleep(0.5)
                    continue
                if self.api is None or self.api.port != s["port"]:
                    self.api = Api(s["port"])
                now = time.time()
                if self.cmd_seq is None:
                    self.cmd_seq = cmd.get("seq", 0)   # (after a restart, an old command is not done again)
                elif cmd.get("seq", 0) != self.cmd_seq:
                    self.cmd_seq = cmd.get("seq", 0)
                    if self.command(cmd, cfg, now):
                        last_map_try = 0.0
                if self.group_back and now >= self.group_back:
                    self.group_back = None
                    if not self.map and self.group:
                        self.api.set(self.group["id"], 1.0)   # our layers are empty now, so this shows nothing
                if self.gfade and self.fade_group(now):
                    # fading out to the Manual deck: nothing else is sent, the picture just fades
                    self.note(True, f"Fading out to the {MANUAL} deck")
                    time.sleep(1 / self.RATE)
                    continue
                if self.map and now - self.deck_check > 0.5:
                    # switching to another deck is noticed within half a second, so our layers never cover it for long
                    self.deck_check = now
                    if not v(self.api.get(f"/composition/decks/by-id/{self.map['deck']}", 2).get("selected")):
                        last_map_try = 0.0
                if now - last_map_try > 3:
                    last_map_try = now
                    problem = self.refresh(s.get("folder"))
                    if problem:
                        self.note(False, problem)
                if not self.map:
                    time.sleep(0.25)
                    continue
                if self.gfade and self.gfade["b"] < self.gfade["a"]:
                    continue   # (the fade out has just begun)
                self.step(s, now)
                # an intro hands over on the last frame of its clip: the loop wakes up just in time for it
                wait = 1 / self.RATE
                if self.intro:
                    wait = max(0.0, min(wait, self.intro["end"] - LEAD - time.time()))
                time.sleep(wait)
            except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException) as e:
                self.map, self.api = None, None
                self.gfade = self.intro = self.intro_out = self.trans_back = None
                self.note(False, "Resolume is not answering. Is it open, with its web server on?" if isinstance(e, OSError) else f"Resolume: {e}")
                time.sleep(2)

    def command(self, cmd, cfg, now):
        """A button on the control page. Returns True when the deck should be looked at again straight away."""
        do = cmd.get("do")
        fading_out = bool(self.gfade and self.gfade["b"] < self.gfade["a"])
        if do == "skip":
            if self.intro:
                self.intro["skip"] = True
            self.intro_wait = None
            return False
        if do == "manual":
            self.intro_wait = None
            if fading_out:
                return False
            if self.map:
                self.start_fade_out(now, select=True)
            elif self.select_manual():
                self.away = True   # nothing of the app's was showing: only the deck changes
            return False
        if do != "section":
            return False
        mode = cmd.get("mode")
        comp = self.api.get("/composition")
        deck, selected = find(comp)
        if not deck:
            return False
        back = fading_out or not selected or not self.map or self.away
        if not selected:
            self.api.post(f"/composition/decks/by-id/{deck['id']}/select")
        intro = cfg.get("intros", True) and mode in INTRO_STEPS and (back or cmd.get("changed"))
        if fading_out:
            # picked again before the fade had ended: it turns round and comes back up
            self.gfade = {"a": self.sent.get("group", 1.0), "b": 1.0, "t0": now, "dur": 1.0, "then": None}
        elif back:
            self.fade_in = INTRO_IN if intro else FADE_IN   # with an intro, the wall comes up with the logo's first frames
        if intro:
            self.intro, self.intro_out, self.intro_wait = None, None, mode
        return True

    def select_manual(self):
        """Selects the Manual deck (or else the first deck that is not ours). True when there was one."""
        comp = self.api.get("/composition")
        ours, _ = find(comp)
        decks = comp.get("decks", [])
        target = next((d for d in decks if (v(d.get("name")) or "").strip().lower() == MANUAL.lower()), None) \
            or next((d for d in decks if not ours or d["id"] != ours["id"]), None)
        if target:
            self.api.post(f"/composition/decks/by-id/{target['id']}/select")
        return bool(target)

    def start_fade_out(self, now, select):
        """The wall fades out like the end of a film (the loops, lyrics and any intro keep playing as it fades)."""
        self.intro = self.intro_out = self.intro_wait = None   # (an intro's sound stops when the app lets go)
        cur = self.sent.get("group", 1.0)
        if not self.group:
            return self.hand_over(now, select)
        self.gfade = {"a": cur, "b": 0.0, "t0": now, "dur": FADE_OUT * max(0.25, cur), "then": "manual" if select else "away"}

    def fade_group(self, now):
        """One step of the group's fade. True while it is fading out."""
        g = self.gfade
        out = g["b"] < g["a"]
        if out and g["then"] == "away" and self.map and now - self.deck_check > 0.5:
            # the Manual tab was clicked in Resolume; if our deck is picked again there, the fade turns round
            self.deck_check = now
            if v(self.api.get(f"/composition/decks/by-id/{self.map['deck']}", 2).get("selected")):
                g = self.gfade = {"a": self.sent.get("group", 0.0), "b": 1.0, "t0": now, "dur": 1.0, "then": None}
                out = False
        x = min(1.0, (now - g["t0"]) / g["dur"]) if g["dur"] > 0 else 1.0
        e = 0.5 - 0.5 * math.cos(math.pi * x)    # slow at the start and at the end, like a film fade
        if self.group:
            self.put("group", self.group["id"], round(g["a"] + (g["b"] - g["a"]) * e, 3), 0.004 if x < 1 else 0.0)
        if x >= 1:
            self.gfade = None
            if out:
                self.hand_over(now, g["then"] == "manual")
        return out

    def hand_over(self, now, select):
        """The end of the fade out: the Manual deck is selected, our layers are emptied (unseen), the app lets go."""
        if select:
            self.select_manual()
        if self.map:
            self.let_go(clear=True)
        self.map, self.away = None, True
        if self.group:
            self.sent["group"] = 0.0
            self.group_back = now + LAYER_FADE + 0.5   # full opacity again once the emptied layers have finished their own fade

    def let_go(self, clear):
        """The app stops running Resolume: its clips go back to normal (full brightness, normal size, no flash), and
        when another deck was selected our four layers are emptied so they never cover that deck."""
        m = self.map
        try:
            for name in (PRAISE, WORSHIP):
                for c in m["bgs"][name]:
                    for key, pid, val in ((f"opacity{c['id']}", c["opacity"], 1.0), (f"scale{c['id']}", c["scale"], 100.0),
                                          (f"bright{c['id']}", c["bright"], 0.0), (f"exposure{c['id']}", c["exposure"], 0.5)):
                        if pid is not None and self.sent.get(key) not in (None, val):
                            self.api.set(pid, val)
                    self.band_off(c)
            if m["praise_opacity"] is not None:
                self.api.set(m["praise_opacity"], 1.0)
            if m.get("praise_trans") is not None and self.sent.get("ptrans") not in (None, LAYER_FADE):
                self.api.set(m["praise_trans"], LAYER_FADE)   # (an intro's cut leaves it at 0)
            if self.sent.get("pvol") is not None:
                self.layer_volume_back()
            if not clear and self.group and self.sent.get("group") not in (None, 1.0):
                self.api.set(self.group["id"], 1.0)           # (run by hand in the middle of a fade)
            if clear:
                for name in STACK:
                    self.api.post(f"/composition/layers/by-id/{m['layer'][name]}/clear")
        finally:
            self.intro = self.intro_out = self.trans_back = None
            self.sent, self.master, self.mix, self.light = {}, None, None, None
            self.bfx = {"flashes": [], "flash": (0.0, 0.0), "storm": None, "seen": set(), "sm": {}, "rush": None}
            self.live = {PRAISE: None, WORSHIP: None}

    def put(self, key, pid, value, close=0.0):
        """Sends a value only when it changed (by more than close), so Resolume is not flooded."""
        if pid is None:
            return
        old = self.sent.get(key)
        if old is not None and (old == value or close and isinstance(value, float) and abs(old - value) <= close):
            return
        self.sent[key] = value
        self.api.set(pid, value)

    def play(self, name, clip, mode):
        """Starts a background on its layer (the layer's own 1.5 s crossfade takes over from the one before)."""
        if self.master is not None:   # it comes in at the brightness the wall has now
            self.put(f"opacity{clip['id']}", clip["opacity"], round(self.master, 3))
        if self.light is not None:
            self.put(f"exposure{clip['id']}", clip["exposure"], round(self.light, 3))
        self.api.post(f"/composition/clips/by-id/{clip['id']}/connect")
        self.put(f"speed{clip['id']}", clip["speed"], 0.6 if mode == "worship" else 1.0)
        self.live[name] = clip

    def band_off(self, c):
        """A clip's band effects back to doing nothing (and bypassed)."""
        for e, ids in (c.get("band") or {}).items():
            self.put(f"op{e}{c['id']}", ids.get("op"), 0.0)
            self.put(f"by{e}{c['id']}", ids.get("by"), True)
        self.put(f"contrast{c['id']}", c.get("contrast"), 0.0)

    def smooth(self, key, target, rate):
        """Moves a value towards its target a little each update (rate: share of the way, per update)."""
        sm = self.bfx["sm"]
        sm[key] = target if key not in sm else sm[key] + (target - sm[key]) * rate
        return sm[key]

    def allow_flash(self, now):
        fl = [t for t in self.bfx["flashes"] if now - t < 1.0]
        if len(fl) >= FLASH_LIMIT:
            self.bfx["flashes"] = fl
            return False
        self.bfx["flashes"] = fl + [now]
        return True

    def band(self, s, now, mode, beat, bpm):
        """What the band asks of the background now: zoom, flash, colour, rush, storm, loop speed, dimming.
        None when the app is not hearing the band (then the beat clock drives the punch, as before)."""
        music, cfg = s["music"], s["cfg"]
        if not (cfg.get("music") != "off" and music.get("ok") and music.get("on") and not music.get("silent")) \
                or not cfg.get("rsFx", True) or "scene" not in music:
            return None
        b, scene, fam = self.bfx, music.get("scene", ""), music.get("family", "")
        fast = float(music.get("fast", 0.5))
        out = {"flash": 0.0, "fx": {}, "dim": 1.0, "speed": 1.0, "contrast": 0.0, "scale": None}
        # big moments heard by the band listener: lightning (Praise), thunder (Worship). Each is used once.
        for ms, kind in music.get("moments") or []:
            key = (ms, kind)
            if key in b["seen"] or now - ms / 1000 > 1.0:
                continue
            b["seen"].add(key)
            if kind == "lightning" and mode == "praise" and self.allow_flash(now):
                b["flash"] = (now, 0.55)
            elif kind == "drop" and mode == "praise":
                b["rush"] = now
            elif kind == "thunder" and mode == "worship":
                b["storm"], b["flicks"] = now, set()
        if len(b["seen"]) > 200:
            b["seen"] = set(sorted(b["seen"])[-100:])
        t0, amp = b["flash"]
        flash = amp * math.exp(-(now - t0) / 0.12) if now - t0 < 0.6 else 0.0
        since = now - (music.get("sceneSince") or now * 1000) / 1000
        if mode == "praise":
            gain = {"Jubilation": 1.4, "Peak": 1.25, "Build": 1.1, "Groove": 1.0, "Breakdown": 0.25, "Stop": 0.0}.get(scene, 1.0)
            pat = music.get("pattern") or {}
            eighth = beat * 2
            cur, ph = int(eighth) % 8, eighth % 1
            env = math.exp(-(ph * 30 / max(40.0, bpm)) / 0.09)          # up on the hit, gone in about a tenth of a second
            kick = (pat.get("kick") or [0] * 8)[cur]
            if cur % 2:                                                  # off-beat kicks only when they are really there
                kick = kick if kick > 0.75 else 0.0
            snare = (pat.get("snare") or [0] * 8)[cur]
            out["scale"] = 100 * (1 + 0.045 * kick * env * gain * (1.2 if cur == 0 else 1.0))
            jolt = min(0.85, 0.9 * max(0.0, snare - 0.35) / 0.65 * env * gain) if scene not in ("Breakdown", "Stop") else 0.0
            out["fx"]["ShiftRGB"] = (jolt, None)
            sat = {"Groove": 0.56, "Build": 0.6, "Peak": 0.64, "Jubilation": 0.7, "Breakdown": 0.22, "Stop": 0.3}.get(scene, 0.55)
            out["fx"]["Saturation"] = (1.0, self.smooth("sat", sat, 0.08))
            build = min(1.0, since / 8) if scene == "Build" else 0.0
            rush = 0.15 + 0.3 * build if scene == "Build" else 0.0
            if b["rush"] and now - b["rush"] < 0.6:
                rush = max(rush, 0.5 * (1 - (now - b["rush"]) / 0.6))
            out["fx"]["RadialBlur"] = (rush, None)
            warm = 0.35 * fast if scene == "Build" else 0.4 if scene == "Jubilation" else 0.0
            out["fx"]["HueRotate"] = (self.smooth("warm", warm, 0.06), 0.97)
            out["contrast"] = self.smooth("contrast", {"Jubilation": 0.12, "Peak": 0.07, "Build": 0.05 * build, "Breakdown": -0.05}.get(scene, 0.0), 0.08)
            out["speed"] = {"Breakdown": 0.6, "Stop": 0.4}.get(scene, 1.0)
            out["fx"]["Tint"] = (0.0, None)
        else:
            if fam == "praise":            # Worship chosen on the page while the band plays a beat: keep it calm
                scene = "Calm"
            sat = {"Calm": 0.45, "Swell": 0.5 + 0.12 * fast, "Cry-out": 0.62, "Prayer": 0.35}.get(scene, 0.45)
            out["fx"]["Saturation"] = (1.0, self.smooth("sat", sat, 0.03))
            zoom = 4 * fast if scene == "Swell" else 4.0 if scene == "Cry-out" else 0.0
            out["scale"] = 100 + self.smooth("wzoom", zoom, 0.02)       # slow: about two seconds to follow
            warm = 0.5 * fast if scene == "Swell" else 0.4 if scene == "Cry-out" else 0.0
            out["fx"]["HueRotate"] = (self.smooth("warm", warm, 0.03), 0.975)
            out["dim"] = self.smooth("wdim", {"Prayer": 0.5, "Calm": 0.9}.get(scene, 1.0), 0.03)
            # the thunderstorm: about 7 seconds, the wall darkens under a night-blue tint, 2-3 distant flickers
            storm = 0.0
            if b["storm"] is not None:
                d = now - b["storm"]
                storm = min(1.0, d / 0.8) if d < 0.8 else 1.0 if d < 5.5 else max(0.0, 1 - (d - 5.5) / 1.5)
                done = b.setdefault("flicks", set())
                for k, (at, a) in enumerate(((0.7, 0.45), (0.95, 0.3), (3.2, 0.5))):
                    if d >= at and k not in done:          # each flicker once, even if an update steps past its moment
                        done.add(k)
                        if self.allow_flash(now):
                            b["flash"] = (now, a)
                            t0, amp = b["flash"]
                            flash = amp
                if d > 7:
                    b["storm"] = None
                    b["flicks"] = set()
            out["fx"]["Tint"] = (0.55 * storm, None)
            out["dim"] *= 1 - 0.45 * storm
            out["fx"]["ShiftRGB"] = (0.0, None)
            out["fx"]["RadialBlur"] = (0.0, None)
        out["flash"] = flash
        return out

    def apply_band(self, c, out, now):
        """Sends one clip its band effects. An effect is bypassed only after 2.5 s unused (not between two snare
        hits): switching an effect in and out on every hit could make the picture hitch."""
        last = self.bfx.setdefault("last_on", {})
        for e, ids in (c.get("band") or {}).items():
            op, value = out["fx"].get(e, (0.0, None))
            if op > 0.003:
                last[(e, c["id"])] = now
            on = now - last.get((e, c["id"]), -99) < 2.5
            self.put(f"by{e}{c['id']}", ids.get("by"), not on)
            self.put(f"op{e}{c['id']}", ids.get("op"), round(op, 3) if op > 0.003 else 0.0, 0.01)
            if on and value is not None and ids.get("value") is not None:
                self.put(f"val{e}{c['id']}", ids["value"], round(value, 3), 0.004)
        self.put(f"contrast{c['id']}", c.get("contrast"), round(out["contrast"], 3), 0.005)

    def start_intro(self, section, s, now):
        """The section's intro clips that are there (file and clip both): the logo, and for Praise the hype clip."""
        m = self.map
        steps = [m["intros"][k] for k in INTRO_STEPS.get(section, ()) if k in m.get("intros", {}) and os.path.isfile(m["intros"][k]["path"])]
        if not steps or m.get("praise_trans") is None or m.get("praise_opacity") is None:
            return   # no intro clips: straight to the background, as before
        self.intro = {"steps": steps, "i": -1, "slide_at": s.get("shown_at", s["slide_at"])}   # (a new choice on the page does not move it)
        self.intro_out = None
        self.next_clip(now, s["cfg"])

    def next_clip(self, now, cfg):
        """Starts the next intro clip: the first comes in over half a second, each one after it is a cut on the last
        frame of the one before (Play Once & Hold: if the cut is a moment late, the last frame holds, nothing jumps)."""
        it, m = self.intro, self.map
        it["i"] += 1
        c = it["steps"][it["i"]]
        self.put("ptrans", m["praise_trans"], INTRO_IN if it["i"] == 0 else 0.0)
        self.mix = 1.0
        self.put("mix", m["praise_opacity"], 1.0)
        self.put(f"opacity{c['id']}", c["opacity"], 1.0)
        sound = bool(cfg.get("introSound"))
        self.put(f"vol{c['id']}", c["volume"], 0.0 if sound else SILENT)
        if sound and isinstance(self.pvol, (int, float)):
            self.put("pvol", m.get("praise_vol"), 0.0)   # the layer is opened for the intro only (Resolume keeps it almost silent)
        prev = self.live[PRAISE]
        if prev:   # the background it covers goes back to normal (it is not playing any more)
            self.put(f"scale{prev['id']}", prev["scale"], 100.0)
            self.put(f"bright{prev['id']}", prev["bright"], 0.0)
            self.live[PRAISE] = None
        self.api.post(f"/composition/clips/by-id/{c['id']}/connect")
        it.update(t=now, end=now + c["secs"], fixed=0, tried=0.0)

    def run_intro(self, s, now, name, want, mode):
        it, sl = self.intro, s["slide"]
        if it.get("skip") or (s.get("shown_at", s["slide_at"]) != it["slide_at"] and (sl.get("text") or "").strip()):
            return self.end_intro(s, now, name, want, mode, soft=True)   # Skip, or the first lyric is up: it gives way at once
        if now >= it["end"] - LEAD:
            if it["i"] + 1 < len(it["steps"]):
                return self.next_clip(now, s["cfg"])
            return self.end_intro(s, now, name, want, mode, soft=False)
        # Resolume says where the clip is: the end is measured again once it has started and just before it ends,
        # so the next clip starts on the last frame even if this one started late
        c, left = it["steps"][it["i"]], it["end"] - now
        if ((it["fixed"] == 0 and now - it["t"] > 0.4) or (it["fixed"] == 1 and left < 1.2)) and now - it["tried"] > 0.3:
            it["tried"] = now
            cl = self.api.get(f"/composition/clips/by-id/{c['id']}", 2)
            tr = cl.get("transport") or {}
            pos, speed = tr.get("position") or {}, v((tr.get("controls") or {}).get("speed")) or 1.0
            val, top = pos.get("value"), pos.get("max")
            if isinstance(val, (int, float)) and isinstance(top, (int, float)) and 0 < val < top:
                it["end"] = now + (top - val) / 1000 / max(0.05, float(speed))
                it["fixed"] += 1
            elif now - it["t"] > 2:
                it["fixed"] += 1   # Resolume did not say: the length it gave when the clip was loaded is used

    def layer_volume_back(self):
        """The Praise layer's volume back to how it was in Resolume, after an intro with its sound."""
        if self.map and self.sent.get("pvol") is not None and isinstance(self.pvol, (int, float)):
            self.api.set(self.map.get("praise_vol"), self.pvol)
        self.sent.pop("pvol", None)

    def end_intro(self, s, now, name, want, mode, soft):
        """The section's background takes over: on the clip's last frame (a cut), or over half a second when cut short."""
        m = self.map
        self.intro = None
        self.layer_volume_back()
        if want and name == PRAISE:
            self.put("ptrans", m["praise_trans"], INTRO_IN if soft else 0.0)
            self.play(PRAISE, want, mode)
            self.picked = (s["song"], mode, now)
        elif want and soft:
            self.intro_out = (now, INTRO_IN)          # the Worship background is already running underneath
        else:
            self.mix = 0.0 if want else self.mix
            self.put("mix", m["praise_opacity"], 0.0 if want else 1.0)
            self.api.post(f"/composition/layers/by-id/{m['layer'][PRAISE]}/clear")
        self.trans_back = now + (INTRO_IN if soft else 0.0) + 0.3

    def step(self, s, now):
        m, cfg, music = self.map, s["cfg"], s["music"]
        mode = s["mode"]
        # total silence means no input is connected: that is not a quiet moment, so nothing is dimmed for it
        hearing = cfg.get("music") != "off" and music.get("ok") and music.get("on") and not music.get("silent")
        energy = music.get("energy", 0.5) if hearing else 0.5
        quiet = hearing and music.get("quiet")
        bpm, anchor = cfg["bpm"], cfg["anchor"]
        sl = s["slide"]

        # each song has its own background on the layer of its mode (Praise or Worship), another for its choruses
        name = PRAISE if mode == "praise" else WORSHIP
        if not m["bgs"][name]:
            name = WORSHIP if name == PRAISE else PRAISE   # only one layer has loops: it serves both
        pool = m["bgs"][name]
        want = pool[song_pick(s["song"], int(sl.get("part") or 0), len(pool))] if pool else None
        # the intro clips play on the Praise layer, over the background; then the section's own background takes over
        if self.intro_wait and not self.intro:
            self.start_intro(self.intro_wait, s, now)
            self.intro_wait = None
        if self.intro:
            self.run_intro(s, now, name, want, mode)
        intro = self.intro is not None
        if self.trans_back and now >= self.trans_back:
            self.trans_back = None
            self.put("ptrans", m["praise_trans"], LAYER_FADE)
        if want and not (intro and name == PRAISE):   # (in Worship its background runs on under the intro)
            cur = self.live[name]
            # within one song the background changes at most every 12 seconds (a new song or Praise/Worship at once)
            settled = self.picked[:2] == (s["song"], mode) and now - self.picked[2] < 12
            if not cur or (cur["id"] != want["id"] and not settled):
                self.play(name, want, mode)
                self.picked = (s["song"], mode, now)
        # Praise over Worship: the Praise layer fades in and out over the Worship one, both loops keep running
        if intro:
            self.mix = 1.0                    # the intro covers the background
        elif self.intro_out:
            t0, d = self.intro_out            # an intro cut short (a lyric came up, or Skip): it fades off the Worship background
            self.mix = max(0.0, 1 - (now - t0) / d)
            if self.mix <= 0.0:
                self.intro_out = None
                self.api.post(f"/composition/layers/by-id/{m['layer'][PRAISE]}/clear")
        else:
            target = 1.0 if name == PRAISE else 0.0
            if self.mix is None:
                self.mix = target
            step = 1 / (FADE * self.RATE)
            self.mix = min(target, self.mix + step) if target > self.mix else max(target, self.mix - step)
        self.put("mix", m["praise_opacity"], round(self.mix, 3), 0.004 if 0.0 < self.mix < 1.0 else 0.0)
        hidden = WORSHIP if self.mix >= 1.0 else PRAISE if self.mix <= 0.0 else None
        if hidden and hidden != name and self.live[hidden]:
            # the faded-out layer is stopped, so the graphics card only plays what is seen
            self.api.post(f"/composition/layers/by-id/{m['layer'][hidden]}/clear")
            self.live[hidden] = None
        show = self.live[name] or (want if intro else None)
        if intro:
            it = self.intro
            text = "Intro: " + ", then ".join([x["title"] for x in it["steps"][it["i"]:]] + [f"the {'Praise' if name == PRAISE else 'Worship'} background"])
        else:
            text = f"Running: {show['name']}" if show else "Running, but the Praise and Worship layers have no loops"
        self.note(True, text, bool(show), show["name"] if show else "")

        # Resolume's tempo follows the app's (unless the app is following Resolume), and is lined up on a downbeat now and then
        if cfg.get("tempo") != "resolume" and m["tempo"]:
            self.put("tempo", m["tempo"], round(float(bpm), 2), 0.05)
            beat = (now * 1000 - anchor) * bpm / 60000
            bar = int(beat // 16) * 16
            if self.resync_beat != bar and beat - bar < 0.15 and m["resync"]:
                self.resync_beat = bar
                self.api.set(m["resync"], True)

        beat = (now * 1000 - anchor) * bpm / 60000
        band = self.band(s, now, mode, beat, float(bpm))
        # how bright the background is: dim when the music stops; in Worship it grows with the swell
        only = s.get("lettersOnly") and cfg.get("dimWall", True)
        if only:
            target = 0.3 if quiet else 0.85 + 0.15 * energy   # letters only: the app darkens the wall, the loop stays up
        else:
            target = 0.3 if quiet else (0.45 + 0.5 * energy if mode == "worship" else 1.0)
        look = sl.get("look") or cfg.get("pattern")
        windows = s.get("holes") and look in DIM_LOOKS
        if not s.get("holes") and not only and cfg.get("dimWall", True) and look in DIM_LOOKS and not quiet:
            # (with letter windows the app darkens the wall around the letters itself, in step with each word)
            target *= 0.45 if mode == "praise" else 0.6
        if band:
            target *= band["dim"]
        self.master = target if self.master is None else self.master + (target - self.master) * 0.06
        # letters that are windows onto the loop: more light in the loop while they show (the wall around is darkened)
        light = 0.5 + 0.5 * float(cfg.get("letterLight", 0.45)) if (windows or (s.get("holes") and only)) and sl.get("text") else 0.5
        self.light = light if self.light is None else self.light + max(-0.04, min(0.04, light - self.light))
        for c in self.live.values():
            if c:
                self.put(f"opacity{c['id']}", c["opacity"], round(self.master, 3), 0.01)
                self.put(f"exposure{c['id']}", c["exposure"], round(self.light, 3), 0.004)

        # Praise only: a small punch on every beat (more on the first of the bar), a flash when the drop lands,
        # and, only if switched on, the safe strobe at the party peak
        c = self.live[name]
        beat = (now * 1000 - anchor) * bpm / 60000
        at = s["slide_at"]
        fx = c and mode == "praise" and not quiet
        if c and band and band["scale"] is not None and not (mode == "praise" and quiet):
            self.put(f"scale{c['id']}", c["scale"], round(band["scale"], 2), 0.15)
        elif fx and cfg.get("rsFx", True):
            ph, bar_start = beat % 1, int(beat) % 4 == 0
            env = math.exp(-5 * ph)   # up on the beat, then dying away
            scale = 100 * (1 + (0.035 if bar_start else 0.02) * env * (0.5 + 0.5 * energy))
            self.put(f"scale{c['id']}", c["scale"], round(scale, 2), 0.15)
        elif c:
            self.put(f"scale{c['id']}", c["scale"], 100.0)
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
        if band:
            flash = max(flash, band["flash"])
        # a loop that is no longer the one following the band drops its band effects (they would show in a fade)
        for other in [x for name in (PRAISE, WORSHIP) for x in m["bgs"][name] if x["id"] in self.bfx.setdefault("on", set())]:
            if not c or other["id"] != c["id"]:
                self.band_off(other)
                self.bfx["on"].discard(other["id"])
        if c:
            self.put(f"bright{c['id']}", c["bright"], round(max(flash, strobe), 3), 0.02)
            clean = self.bfx.setdefault("clean", set())
            if band:
                self.bfx.setdefault("on", set()).add(c["id"])
                clean.discard(c["id"])
                self.apply_band(c, band, now)
                self.put(f"speed{c['id']}", c["speed"], round(band["speed"] * (0.6 if mode == "worship" else 1.0), 2), 0.02)
            elif c["id"] not in clean:
                # the band is not heard: the playing loop's band effects are switched off, once. This also undoes effects
                # left on when the sound stopped, saved on in the composition, or still on after Resolume was restarted.
                self.band_off(c)
                self.put(f"speed{c['id']}", c["speed"], 0.6 if mode == "worship" else 1.0)
                clean.add(c["id"])
                self.bfx["sm"] = {}
