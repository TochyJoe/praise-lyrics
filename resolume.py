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
import colorsys
import ctypes
import http.client
import json
import math
import os
import struct
import threading
import time
import urllib.parse
import zlib

import looppics

try:
    import psutil   # 3.16.2: Resolume's memory watch (without it the watch is simply off)
except ImportError:
    psutil = None

DECK = "Praise & Worship"   # 3.10: the clean composition names it so; the old name still works
DECK_NAMES = (DECK, "Praise Lyrics")
GROUP = "Praise Lyrics"
BASE, WORSHIP, PRAISE, LYRICS = "Wall base", "Worship", "Praise", "Lyrics"
STACK = (BASE, WORSHIP, PRAISE, LYRICS)   # bottom to top
# looks where the letters are full of a picture: without letter windows, the background is dimmed behind them
DIM_LOOKS = ("window", "glowwin", "giantname", "holymix", "dropmix", "namewall", "callresp")
# 3.18: a busy loop (the lace and sequins, the Durbar quilt, the Babban riga) is dimmed while lyrics show, by how busy its pattern is, or the
# letters hide in it: the busiest to BUSY_DIM, a calm loop (the waterfront, the creeks) not at all
BUSY_DIM = 0.55
BUSY_FROM, BUSY_TO = 0.12, 0.57   # looppics' measure of the pattern: no dimming up to BUSY_FROM, all of it from BUSY_TO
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
# 3.13.2: the Hausa loops sit in their own folder next to the backgrounds. The app loads them into the Praise and Worship
# layers by itself, and plays them only for the songs listed in that folder (those songs get only them)
# 3.14.0: the same for every such group: each is a folder, and the first word of its loops' clip names; in the folder,
# "<group> songs.txt" lists its songs (one title a line; the part before " (" is enough)
# 3.19.0: Igbo (Videos\Praise Backgrounds\Igbo, tools/igbo_backgrounds.py), 5 praise + 5 worship
GROUPS = ("Hausa", "Delta", "Igbo")
# 3.14.1: "Loops in Resolume" on the control page can hold the Praise and Worship layers to one group's loops (Delta only):
# every other loop is set aside (its clip emptied, never while it plays) and every song plays that group's loops. The
# loops set aside are written down here, and come back when the setting goes back to all loops
SET_ASIDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "loops-set-aside.json")
# 3.20: the edge light round the wall (tools/edge_light.py), in place of 3.17's neon tube and bulbs: a thin line of
# light on the wall's very edge with a short soft glow, stronger on the two ends, the middle of the top left dark behind
# the small top lines. Its two layers sit just UNDER the Lyrics layer (blend "50 Add"), so a word is never covered.
# What it does follows the song:
#   ProPresenter's group names   the plan: verse glow, pre-chorus and bridge rise, chorus opens (a soft bloom as it
#                                comes in), the last chorus (after the bridge, or sung a third time) comets, tag/vamp/
#                                ending sparkle. Songs with no group names: the band (or the slide's energy) alone.
#   the band (the listener)      the energy and the timing: changes land on the start of a bar; Groove pulses a verse,
#                                Peak brings the comets, Jubilation the sparkle, a soft band keeps it calmer; the band
#                                stopping drops it at once to a thin line, its return brings one warm flash.
#   Praise or Worship            the family: praise looks follow the beat; worship looks never do (dawn on the verses,
#                                still glow, breath when the worship swells, side light for prayer, the slow tide when a
#                                worship song goes on a long time).
#   the playing loop             the colour (Hue Rotate: the loop's own, lifted) and the strength (a brighter loop gets
#                                a little more), and the control page's Soft / Normal / Bright on top.
# 3.21: the line twice as thick (the glow just as short; fuller in the chorus and the peak, thin when the band stops)
# and a SECOND colour, picked by the app from the playing loop itself (any loop: looppics.second_of): the ends keep the
# main colour, the middle of the top and bottom melts into the second, and the moving parts (the sweep, the comet heads,
# the rise's front, the tide) carry it. One colour on the verses and the groove, two from the build up; Worship one
# colour or two close shades. Each look is a pair of clips started together on two layers, "Edge colour 1" and
# "Edge colour 2", each with its own Hue Rotate; a one-colour look plays "Off" on colour 2 (then the layer is emptied).
EDGE_DIR = "Edge light 2"        # the folder of its clips, in the backgrounds folder (3.20's one-colour clips: "Edge light")
EDGE_LAYERS = {"light": "Edge colour 1", "second": "Edge colour 2", "accents": "Edge hits"}
EDGE_FILES = {"light": "Colour 1", "second": "Colour 2", "accents": "Hits"}   # "<this> - <title>.mov"
EDGE_CLIP = {"light": "Edge: ", "second": "Edge 2: ", "accents": "Edge: "}   # their clip names in Resolume
EDGE_LOOKS = {"light": (("verse", "Verse glow"), ("pulse", "Bar pulse"), ("rise", "Rise"), ("open", "Open"),
                        ("comets", "Comets"), ("sparkle", "Sparkle base"), ("hold", "Hold"), ("still", "Worship still"),
                        ("breath", "Worship breath"), ("dawn", "Worship dawn"), ("sides", "Worship side light"),
                        ("tide", "Worship tide")),
              "second": (("rise", "Rise"), ("open", "Open"), ("comets", "Comets"), ("sparkle", "Sparkle base"),
                         ("still", "Worship still"), ("breath", "Worship breath"), ("dawn", "Worship dawn"),
                         ("tide", "Worship tide"), ("off", "Off")),
              "accents": (("points", "Sparkle points"), ("bloom", "Chorus bloom"), ("flash", "Comeback flash"))}
OLD_EDGE = ("Edge light", "Edge accents")   # 3.20's layers: taken away
EDGE_SYNC = {"pulse", "rise", "open", "comets", "sparkle", "points"}   # 16 beats long, played with BPM Sync
EDGE_ONCE = {"rise": None, "bloom": 2.0, "flash": 1.5}   # played once and held (their last frame: rise full, hits black)
EDGE_WORSHIP = {"still", "breath", "dawn", "sides", "tide"}
EDGE_XFADE = {"praise": 0.5, "worship": 3.0}   # seconds from one look to the next (the band stopping or back: a cut)
EDGE_OUT = 2.0                   # seconds for the whole light to come or go (song start and end, intros, the Holy name)
EDGE_SETTLE = {"praise": 3.0, "worship": 6.0}   # a look the band asks for, only once the band has stayed there this long
EDGE_GAP = {"praise": 4.0, "worship": 15.0}     # and at most one such change in this long (a new part of the song: at once)
EDGE_HIT_GAP = 20.0              # at most one bloom or flash in this long
EDGE_LONG = 240.0                # a worship song on the wall this long moves from the still glow to the slow tide
OLD_FRAME = ("Frame tube", "Frame bulbs", *OLD_EDGE)   # 3.17's (and 3.20's) layers: taken away (their clips stay in Praise Backgrounds\Frame light)
OLD_ROPE = "Rope light"
ROPE_LEVEL = {"soft": 0.8, "normal": 1.0, "bright": 1.2}   # 3.20: x the loop's strength (the clips are drawn at full)
ROPE_HOLD = 12.0                 # seconds the light stays up on a blank slide inside a song
# 3.16.1: the Lyrics layer covers what is below it (blend Alpha), so the app's dark backdrops (the Holy name's navy wall)
# and its solid letters show as drawn. The composition had it on Add, which can only add light: the loop showed through
# the letters and the navy never appeared. The director keeps it on Alpha while it runs Resolume.
LYRICS_BLEND = "Alpha"
# The frame light's kill switch (True: the director never adds or plays it, whatever the setting says). On 9 Dec
# 13:32-13:40 Resolume's memory climbed about 130 MB a second until it froze, and the rope light was paused (3.16.1).
# Guarded tests then cleared it: with the rope light running, Resolume's memory stays flat. What climbed was most
# likely an effect (Slice Transform) left showing in Resolume's Preview Monitor. Since 3.16.2 the MemWatch below
# warns on the control page, and takes the rope light away, whenever Resolume's memory climbs fast again.
ROPE_PAUSED = False
# 3.16.3: Resolume's plain "Add" is a crossfader: above 50% it fades out everything under the layer (at 80% the lyrics
# and the loop kept only 40%, and white letters looked grey). "50 Add" only adds the rope's light: the wall stays as it is.
ROPE_BLEND = "50 Add"


class GB_PERF(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_ulong), ("CommitTotal", ctypes.c_size_t), ("CommitLimit", ctypes.c_size_t),
                ("CommitPeak", ctypes.c_size_t), ("PhysicalTotal", ctypes.c_size_t), ("PhysicalAvailable", ctypes.c_size_t),
                ("SystemCache", ctypes.c_size_t), ("KernelTotal", ctypes.c_size_t), ("KernelPaged", ctypes.c_size_t),
                ("KernelNonpaged", ctypes.c_size_t), ("PageSize", ctypes.c_size_t), ("HandleCount", ctypes.c_ulong),
                ("ProcessCount", ctypes.c_ulong), ("ThreadCount", ctypes.c_ulong)]


def commit_used():
    """How full the computer's memory is (committed / commit limit, 0..1), or None."""
    try:
        pi = GB_PERF()
        pi.cb = ctypes.sizeof(pi)
        if ctypes.windll.psapi.GetPerformanceInfo(ctypes.byref(pi), pi.cb) and pi.CommitLimit:
            return pi.CommitTotal / pi.CommitLimit
    except (AttributeError, OSError):
        pass
    return None


class MemWatch:
    """3.16.2: keeps an eye on Resolume's memory (Arena.exe), every 2 s. It warns when the memory climbs fast and keeps
    climbing (40 MB a second over 16 s, in both halves of that time, so a clip being loaded does not count), when
    Resolume holds more than 20 GB (it runs at about 4), or when the computer's memory is nearly full. While it warns,
    the rope light stays off. It stops warning once the climb stops and the memory is back in bounds, or Resolume is
    started again."""
    EVERY, SPAN = 2.0, 16.0
    FAST, CALM = 40.0, 10.0       # MB a second
    BIG = 20 * 1024               # MB
    FULL, FINE = 0.88, 0.82       # of the commit limit

    def __init__(self):
        self.proc, self.pts, self.t, self.look_t = None, [], 0.0, 0.0
        self.climb = self.high = False
        self.rate, self.text, self.kind, self.shown = 0.0, "", "", 0.0

    @property
    def alarm(self):
        return self.climb or self.high

    def arena(self, now):
        if self.proc is not None:
            try:
                if self.proc.is_running():
                    return self.proc
            except psutil.Error:
                pass
            self.proc, self.pts, self.climb, self.high = None, [], False, False   # Resolume closed: a new one starts afresh
        if now - self.look_t < 10.0:
            return None
        self.look_t = now
        try:
            self.proc = next((p for p in psutil.process_iter(["name"]) if (p.info["name"] or "").lower() == "arena.exe"), None)
        except psutil.Error:
            self.proc = None
        return self.proc

    def check(self, now):
        """The warning to show ("" for none) when it changes, and every 10 s while it shows (its numbers move); else None."""
        if psutil is None or now - self.t < self.EVERY:
            return None
        self.t = now
        p, mb = self.arena(now), None
        if p is not None:
            try:
                mb = p.memory_info().private / 2**20
            except psutil.Error:
                self.proc = None
        if mb is None:
            self.pts, self.climb, self.high = [], False, False
        else:
            self.pts = [x for x in self.pts if now - x[0] <= self.SPAN + 1] + [(now, mb)]
            rate = lambda a, b: (b[1] - a[1]) / max(1e-6, b[0] - a[0])
            if self.pts[-1][0] - self.pts[0][0] >= self.SPAN - 1:
                first, last = self.pts[0], self.pts[-1]
                mid = min(self.pts, key=lambda x: abs(x[0] - (first[0] + last[0]) / 2))
                r1, r2, self.rate = rate(first, mid), rate(mid, last), rate(first, last)
                if r1 > self.FAST * 0.6 and r2 > self.FAST * 0.6 and self.rate > self.FAST:
                    self.climb = True
                elif r2 < self.CALM:
                    self.climb = False
            full = commit_used()
            if mb > self.BIG or (full is not None and full > self.FULL):
                self.high = True
            elif mb < self.BIG * 0.9 and (full is None or full < self.FINE):
                self.high = False
        if self.climb:
            self.text = (f"Resolume's memory is climbing fast: {mb / 1024:.1f} GB, up {self.rate:.0f} MB a second. "
                         "If an effect is showing in Resolume's Preview Monitor, click something else. Save and restart "
                         "Resolume when you can. The rope light is off until it settles.")
        elif self.high:
            self.text = (f"Resolume is using {mb / 1024:.0f} GB of memory" + (" and the computer is nearly full" if full and full > self.FULL else "")
                         + ". Save and restart Resolume when you can. The rope light is off until then.")
        else:
            self.text = ""
        kind = "climb" if self.climb else "high" if self.high else ""
        if kind != self.kind or (kind and now - self.shown >= 10.0):
            self.kind, self.shown = kind, now
            return self.text
        return None


def keep_lyrics_blend(api, layer):
    """Puts the Lyrics layer back on Alpha if it is on anything else. True when it changed it."""
    mx = ((layer.get("video") or {}).get("mixer") or {}).get("Blend Mode") or {}
    if mx.get("id") is not None and mx.get("value") != LYRICS_BLEND:
        api.set(mx["id"], LYRICS_BLEND)
        return True
    return False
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


def loop_group(clip):
    """The group a loop belongs to (its clip name starts with "Hausa ", "Delta "...), or None for the usual loops."""
    name = (clip.get("name") or "").strip().lower()
    return next((g for g in GROUPS if name.startswith(g.lower() + " ")), None)


def song_key(name):
    """A song title as the group lists compare it: the part before " (", small letters, no commas."""
    return " ".join((name or "").split(" (")[0].lower().replace(",", " ").split())


_LISTS = {}


def group_songs(folder, group):
    """The songs of a group's list, read again when the file changes (looked at every 5 seconds at most)."""
    path = os.path.join(folder or "", group, f"{group} songs.txt")
    st = _LISTS.setdefault(group, {"path": None, "mtime": None, "titles": frozenset(), "checked": 0.0})
    now = time.time()
    if st["path"] == path and now - st["checked"] < 5:
        return st["titles"]
    st.update(path=path, checked=now)
    try:
        mt = os.path.getmtime(path)
    except OSError:
        st.update(mtime=None, titles=frozenset())
        return st["titles"]
    if mt != st["mtime"]:
        try:
            with open(path, encoding="utf-8-sig", errors="replace") as f:
                lines = [ln.strip() for ln in f]
        except OSError:
            lines = []
        st.update(mtime=mt, titles=frozenset(song_key(ln) for ln in lines if ln and not ln.startswith("#")))
    return st["titles"]


def song_group(folder, song):
    """The group whose list has this song (the first one, if two do), or None."""
    key = song_key(song)
    return next((g for g in GROUPS if key and key in group_songs(folder, g)), None)


def group_loops(folder, only=None):
    """Every group folder's loops (or only that group's), as backgrounds() gives them."""
    return [x for g in GROUPS if only in (None, g) for x in backgrounds(os.path.join(folder or "", g))]


def only_group(name, folder):
    """The group the layers are held to ("Delta"...), or None for all loops. A group with no loops in its folder is
    never used, so the wall is never left with nothing."""
    return name if name in GROUPS and backgrounds(os.path.join(folder or "", name)) else None


def _read_set_aside():
    try:
        with open(SET_ASIDE, encoding="utf-8") as f:
            got = json.load(f)
        return got if isinstance(got, list) else []
    except (OSError, ValueError):
        return []


def set_aside(api, comp, only):
    """Empties every clip of the Praise and Worship layers that is not one of the group's loops (the intro clips stay;
    never one that plays), writing each down first so it can come back. True when it emptied one."""
    mine = our_layers(comp)
    kept = _read_set_aside()
    changed = False
    for layer in (PRAISE, WORSHIP):
        for c in filled(mine.get(layer) or {}):
            name = (v(c.get("name")) or "").strip()
            if is_intro(c) or loop_group({"name": name}) == only or v(c.get("connected")) == "Connected":
                continue
            path = clip_path(c)
            if path and not any((k.get("layer"), k.get("name"), k.get("path")) == (layer, name, path) for k in kept):
                bpm = v(c.get("transporttype")) == "BPM Sync"
                kept.append({"layer": layer, "name": name, "path": path, "bpm": bpm})
                tmp = SET_ASIDE + ".part"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(kept, f, indent=1)
                os.replace(tmp, SET_ASIDE)
            if api.post(f"/composition/clips/by-id/{c['id']}/clear") in (200, 204):
                changed = True
    return changed


def bring_back(api, comp):
    """The loops set aside go back into empty slots of their layers (those whose video is still there and that are not
    there already), and the list is removed. True when it opened one."""
    kept = _read_set_aside()
    if not kept:
        return False
    mine = our_layers(comp)
    if not (mine.get(PRAISE) and mine.get(WORSHIP)):
        return False
    opened = False
    for k in kept:
        layer, name, path = k.get("layer"), k.get("name") or "", k.get("path") or ""
        if layer not in (PRAISE, WORSHIP) or not os.path.isfile(path):
            continue
        if any((v(c.get("name")) or "").strip() == name or clip_path(c) == path for c in filled(mine[layer])):
            continue
        slot = next((c for c in mine[layer].get("clips", []) if v(c.get("connected")) in (None, "Empty")), None)
        if slot is None:
            if api.post("/composition/columns/add") not in (200, 204):
                continue
            mine = our_layers(api.get("/composition"))
            slot = next((c for c in mine[layer].get("clips", []) if v(c.get("connected")) in (None, "Empty")), None)
            if slot is None:
                continue
        if api.post(f"/composition/clips/by-id/{slot['id']}/open", file_url(path)) not in (200, 204):
            continue
        time.sleep(0.3)
        clip = api.get(f"/composition/clips/by-id/{slot['id']}")
        if name:
            api.set(clip["name"]["id"], name)
        if k.get("bpm") and isinstance(clip.get("transporttype"), dict):
            api.set(clip["transporttype"]["id"], "BPM Sync")
        opened = True
        mine = our_layers(api.get("/composition"))
    try:
        os.remove(SET_ASIDE)
    except OSError:
        pass
    return opened


def tidy_groups(api, comp, folder):
    """3.13.3: a group's loop taken out of its folder (its file moved away) leaves Resolume too. A clip of the Praise
    or Worship layer whose video was in a group folder and is gone is emptied; one of the app's own loops that had such a
    file dropped on it by hand (Gele...) gets its own video back. Never while it plays. True when it changed one."""
    gdirs = {os.path.normcase(os.path.join(folder or "", g)) for g in GROUPS}
    own = {title: (mode, path) for mode, title, path in backgrounds(folder)}
    mine = our_layers(comp)
    changed = False
    for layer in (PRAISE, WORSHIP):
        for c in filled(mine.get(layer) or {}):
            path = clip_path(c)
            if not path or os.path.normcase(os.path.dirname(path)) not in gdirs or os.path.isfile(path):
                continue
            if v(c.get("connected")) == "Connected":
                continue
            name = (v(c.get("name")) or "").strip()
            if name in own and api.post(f"/composition/clips/by-id/{c['id']}/open", file_url(own[name][1])) in (200, 204):
                time.sleep(0.3)
                clip = api.get(f"/composition/clips/by-id/{c['id']}")
                api.set(clip["name"]["id"], name)
                if layer == PRAISE and isinstance(clip.get("transporttype"), dict):
                    api.set(clip["transporttype"]["id"], "BPM Sync")
            else:
                api.post(f"/composition/clips/by-id/{c['id']}/clear")
            changed = True
    return changed


def load_groups(api, comp, folder, only=None):
    """Opens the loops of the group folders (or only that group's) into empty slots of the Praise and Worship layers,
    each once (a clip that is opened is not played, so nothing shows). Returns True when it opened one."""
    loops = group_loops(folder, only)
    mine = our_layers(comp)
    if not loops or not (mine.get(PRAISE) and mine.get(WORSHIP)):
        return False
    opened = False
    for mode, title, path in loops:
        layer = PRAISE if mode == "praise" else WORSHIP
        if any((v(c.get("name")) or "").strip() == title for c in filled(mine[layer])):
            continue
        slot = next((c for c in mine[layer].get("clips", []) if v(c.get("connected")) in (None, "Empty")), None)
        if slot is None:
            if api.post("/composition/columns/add") not in (200, 204):
                continue
            mine = our_layers(api.get("/composition"))
            slot = next((c for c in mine[layer].get("clips", []) if v(c.get("connected")) in (None, "Empty")), None)
            if slot is None:
                continue
        if api.post(f"/composition/clips/by-id/{slot['id']}/open", file_url(path)) not in (200, 204):
            continue
        time.sleep(0.3)
        clip = api.get(f"/composition/clips/by-id/{slot['id']}")
        api.set(clip["name"]["id"], title)
        if mode == "praise" and isinstance(clip.get("transporttype"), dict):
            api.set(clip["transporttype"]["id"], "BPM Sync")   # 16 beats long, like the other praise loops
        opened = True
        mine = our_layers(api.get("/composition"))
    return opened


def edge_files(folder):
    """The edge light's clips that are there: {(layer, key): path}."""
    d = os.path.join(folder or "", EDGE_DIR)
    out = {}
    for layer, looks in EDGE_LOOKS.items():
        for key, title in looks:
            path = os.path.join(d, f"{EDGE_FILES[layer]} - {title}.mov")
            if os.path.isfile(path):
                out[(layer, key)] = path
    return out


def group_of(comp):
    return next((g for g in comp.get("layergroups", []) or [] if (v(g.get("name")) or "").strip() == GROUP), None)


def layer_named(comp, name):
    """A layer of our group by name (None when it is not there), and the group."""
    g = group_of(comp)
    if not g:
        return None, None
    return next((L for L in g.get("layers", []) or [] if (v(L.get("name")) or "").strip() == name), None), g


def drop_layer(api, comp, name):
    """Takes one of our group's layers away (stopped first). Never while the layer or one of its clips is selected:
    deleting a layer shown in Resolume's Preview Monitor froze Resolume on 9 Dec. Then the selection is moved to the
    Lyrics clip (selecting plays nothing) and the layer goes on the next look. True when it was deleted."""
    L, _ = layer_named(comp, name)
    if L is None:
        return False
    if v(L.get("selected")) or any(v(c.get("selected")) for c in L.get("clips", []) or []):
        lyr, _ = layer_named(comp, LYRICS)
        clip = next(iter(filled(lyr)), None) if lyr else None
        if clip:
            api.post(f"/composition/clips/by-id/{clip['id']}/select")
        return False
    api.post(f"/composition/layers/by-id/{L['id']}/clear")
    time.sleep(0.3)
    api.req("DELETE", f"/composition/layers/by-id/{L['id']}")
    return True


def drop_old_rope(api, comp):
    """3.16's rope light and (3.20) 3.17's tube and bulbs layers go. True when one was deleted."""
    return any([drop_layer(api, comp, name) for name in (OLD_ROPE, *OLD_FRAME)])


def ensure_edge(api, comp, folder):
    """The edge light's three layers just under the Lyrics layer (colour 1, colour 2, the hits on top), set up (blend
    50 Add, Hue Rotate on the two colours) and holding their clips (opened, not played: nothing shows). Called while
    our deck is selected. True when something was changed."""
    files = edge_files(folder)
    if len(files) < sum(len(x) for x in EDGE_LOOKS.values()):
        return False   # (until all its clips are made)
    changed = False
    for layer in ("light", "second", "accents"):
        name = EDGE_LAYERS[layer]
        L, g = layer_named(comp, name)
        if g is None:
            return changed
        if L is None:
            lyr, _ = layer_named(comp, LYRICS)
            if lyr is None:
                return changed
            gi = [x["id"] for x in comp["layergroups"]].index(g["id"]) + 1
            before = {x["id"] for x in g.get("layers", []) or []}
            # a new layer just under the Lyrics layer (so the light is never over a word)
            if api.post(f"/composition/layergroups/{gi}/add-layer", f"/composition/layers/by-id/{lyr['id']}") not in (200, 204):
                return changed
            new = next((x for x in (group_of(api.get("/composition")) or {}).get("layers", []) or [] if x["id"] not in before), None)
            if not new:
                return changed
            api.set(new["name"]["id"], name)
            api.set(new["video"]["opacity"]["id"], 0.0)   # unseen until the director brings it up
            changed = True
            L, _ = layer_named(api.get("/composition"), name)
            if L is None:
                return changed
        vid = L.get("video") or {}
        blend = (vid.get("mixer") or {}).get("Blend Mode") or {}
        if blend.get("id") is not None and blend.get("value") != ROPE_BLEND:
            api.set(blend["id"], ROPE_BLEND)
        if layer != "accents" and not any(e.get("name") == "HueRotate" for e in vid.get("effects", []) or []):
            api.post(f"/composition/layers/by-id/{L['id']}/effects/video/add", "effect:///video/Hue%20Rotate")
            changed = True
        have = {(v(c.get("name")) or "").strip() for c in filled(L)}
        for key, title in EDGE_LOOKS[layer]:
            cname = EDGE_CLIP[layer] + title
            if cname in have:
                continue
            slot = next((c for c in L.get("clips", []) if v(c.get("connected")) in (None, "Empty")), None)
            if slot is None:
                if api.post("/composition/columns/add") not in (200, 204):
                    continue
                L, _ = layer_named(api.get("/composition"), name)
                slot = next((c for c in (L or {}).get("clips", []) if v(c.get("connected")) in (None, "Empty")), None)
                if slot is None:
                    continue
            if api.post(f"/composition/clips/by-id/{slot['id']}/open", file_url(files[(layer, key)])) not in (200, 204):
                continue
            time.sleep(0.3)
            clip = api.get(f"/composition/clips/by-id/{slot['id']}")
            api.set(clip["name"]["id"], cname)
            if key in EDGE_SYNC and isinstance(clip.get("transporttype"), dict):
                api.set(clip["transporttype"]["id"], "BPM Sync")   # 16 beats: it follows the band's tempo
            pm = ((clip.get("transport") or {}).get("controls") or {}).get("playmode") or {}
            if key in EDGE_ONCE and pm.get("id") is not None:
                api.set(pm["id"], "Play Once & Hold")
            changed = True
            L, _ = layer_named(api.get("/composition"), name)
        comp = api.get("/composition")
    return changed


def edge_map(comp):
    """Where the edge light's layers, the colours' Hue Rotates and the clips are (None until all have all their clips)."""
    out = {}
    for layer, name in EDGE_LAYERS.items():
        L, _ = layer_named(comp, name)
        if L is None:
            return None
        vid = L.get("video") or {}
        fx = next((e for e in vid.get("effects", []) or [] if e.get("name") == "HueRotate"), None)
        prm = (fx or {}).get("params") or {}
        ids = {k: (prm.get(k) or {}).get("id") for k in ("Hue Rotate", "Sat. Scale", "Hue Scale", "Opacity")}
        clips = {}
        for c in filled(L):
            nm = (v(c.get("name")) or "").strip()
            key = next((k for k, t in EDGE_LOOKS[layer] if nm == EDGE_CLIP[layer] + t), None)
            if key:
                clips[key] = {"id": c["id"], "connected": v(c.get("connected")) == "Connected"}
        op = vid.get("opacity") or {}
        if len(clips) < len(EDGE_LOOKS[layer]) or op.get("id") is None or (layer != "accents" and ids["Hue Rotate"] is None):
            return None
        out[layer] = {"layer": L["id"], "opacity": op["id"],
                      "op_now": op.get("value") if isinstance(op.get("value"), (int, float)) else 0.0,
                      "trans": ((L.get("transition") or {}).get("duration") or {}).get("id"),
                      "hue": ids["Hue Rotate"], "sat": ids["Sat. Scale"], "huescale": ids["Hue Scale"], "mix": ids["Opacity"],
                      "bypass": ((fx or {}).get("bypassed") or {}).get("id"), "clips": clips,
                      "playing": next((k for k, c in clips.items() if c["connected"]), None)}
    return out


def edge_hue(rgb, fam, keep_red=False):
    """Hue Rotate's settings for a loop colour (r, g, b 0..1): the hue (0..1) and Sat. Scale. Measured in Resolume:
    Hue Rotate works in HSL (white and greys stay) and multiplies the saturation by twice Sat. Scale. The clips are
    drawn at HSV saturation 0.75, so k = 1.667 s / (2 - s) gives saturation s: the loop's own, lifted toward white for
    Praise (x 0.8) and a little deeper for Worship (x 0.95). keep_red (3.21, the second colour): a red one stays red
    in Praise (lifted toward white, red reads as pink)."""
    h, s, _ = colorsys.rgb_to_hsv(*rgb)
    s = min(0.75, s * (0.80 if fam == "praise" else 0.95))
    if keep_red and fam == "praise" and (h < 15 / 360 or h > 345 / 360):
        s = max(s, 0.80)
    return h, min(2.0, 1.6667 * s / (2 - s)) / 2


_EDGE_LUMA = {}


def edge_luma(path):
    """How bright a loop is along its edges, where the light lands (0..1). Worked out once, in the background, from one
    frame (None until then)."""
    if not path:
        return None
    if path not in _EDGE_LUMA:
        _EDGE_LUMA[path] = None

        def work():
            val = 0.1
            try:
                fr = looppics.frame_of(path)
                if fr is not None:
                    h, w = fr.shape[:2]
                    b = max(2, round(120 * w / 2560))
                    y = fr[..., 0] * 0.2126 + fr[..., 1] * 0.7152 + fr[..., 2] * 0.0722
                    ring = float(y.sum() - y[b:h - b, b:w - b].sum()) / max(1, h * w - (h - 2 * b) * (w - 2 * b))
                    val = round(ring, 3)
            except Exception:
                pass
            _EDGE_LUMA[path] = val
        threading.Thread(target=work, daemon=True).start()
    return _EDGE_LUMA[path]


def edge_gain(luma, fam):
    """The light's strength for the playing loop: a brighter loop gets a little more (the same presence on each);
    Worship is lower again."""
    g = min(1.0, max(0.80, 0.80 + 0.5 * (0.1 if luma is None else luma)))
    return g * (0.70 if fam == "worship" else 1.0)


def edge_kind(section):
    """Verse, pre-chorus, chorus, bridge, vamp, intro or other, from the ProPresenter group name (as praise_lyrics)."""
    s = (section or "").lower()
    if "pre" in s and "chorus" in s:
        return "pre"
    for kind, words in (("chorus", ("chorus", "refrain", "hook", "response")), ("verse", ("verse",)), ("bridge", ("bridge",)),
                        ("vamp", ("vamp", "tag", "outro", "ending", "coda")), ("intro", ("intro",))):
        if any(w in s for w in words):
            return kind
    return "other"


def edge_look(fam, kind, scene, heard, quiet, level, last, long_song):
    """The look for this moment of the song: the plan from the group name, the energy from the band."""
    if fam != "praise":
        if heard and (quiet or scene in ("Prayer", "Stop")):
            return "sides"
        if heard and scene in ("Swell", "Cry-out"):
            return "breath"
        if kind == "verse":
            return "dawn"
        return "tide" if long_song else "still"
    if heard and scene == "Stop":
        return "hold"
    plan = {"verse": "verse", "intro": "verse", "pre": "rise", "bridge": "rise", "chorus": "comets" if last else "open",
            "vamp": "sparkle"}.get(kind)
    if not heard:   # no band: the group names, or else the slide's energy
        return plan or ("open" if level >= 4 else "pulse" if level >= 3 else "verse")
    soft = quiet or scene == "Breakdown"
    if plan is None:   # no group names: the band alone
        return "verse" if soft else {"Groove": "pulse", "Build": "rise", "Peak": "comets", "Jubilation": "sparkle"}.get(scene, "verse")
    if soft:           # a soft band keeps it calmer than the plan
        return {"open": "pulse", "comets": "open", "sparkle": "open", "rise": "verse", "pulse": "verse"}.get(plan, plan)
    if scene == "Jubilation":
        return "sparkle"
    if scene == "Peak" and plan == "open":
        return "comets"
    if plan == "verse":
        return {"Groove": "pulse", "Build": "rise", "Peak": "pulse"}.get(scene, "verse")
    return plan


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


def setup(port, folder, width=2560, height=768, only=None):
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

        only = only_group(only, folder)
        loops = group_loops(folder, only) if only else backgrounds(folder) + group_loops(folder)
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
        keep_lyrics_blend(api, mine[LYRICS])   # 3.16.1: the lyrics cover what is below (Alpha), not add onto it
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
    if only:
        set_aside(api, api.get("/composition"), only)   # (the director does this too, while the deck is selected)
        mine = our_layers(api.get("/composition"))
        p, w = len([c for c in filled(mine[PRAISE]) if not is_intro(c)]), len(filled(mine[WORSHIP]))
    note = f"Ready: layer group {GROUP} with {p} praise and {w} worship {only + ' ' if only else ''}backgrounds" + (f" and {intros} intro clip{'s' * (intros != 1)}" if intros else "") \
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

    def __init__(self, read, report, warn=None):
        self.read, self.report, self.warn = read, report, warn
        self.mem = MemWatch()   # 3.16.2
        self.api = None
        self.map = None
        self.sent = {}
        self.mix = None          # how much of the Praise layer shows over Worship (0..1)
        self.live = {PRAISE: None, WORSHIP: None}   # the clip playing on each background layer
        self.busy = {}                    # 3.18: loop file -> how far it is dimmed under lyrics (busy_dim)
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
        self.rp = self.frame_fresh(None)   # 3.17: the frame light now (moment, brightness of each light, colour)
        threading.Thread(target=self.run, daemon=True).start()

    def where(self):
        """Where Resolume is for the control page: pw (the app runs it), fadeout, fadein, away (handed over)."""
        g = self.gfade
        if g:
            return "fadeout" if g["b"] < g["a"] else "fadein"
        return "pw" if self.map else "away" if self.away else ""

    def note(self, ok, text, bg=False, clip="", path=""):
        it = self.intro
        self.report(ok, text, bg, clip, path=path, deck=self.where(), intro=it["steps"][it["i"]]["title"] if it and it["i"] >= 0 else "")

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
                "path": clip_path(cl),
                "scale": (tp.get("Scale") or {}).get("id"), "bright": (bc.get("Brightness") or {}).get("id"),
                "speed": ((cl.get("transport") or {}).get("controls", {}).get("speed") or {}).get("id"),
                # each clip dims itself, so the crossfade between the two layers stays separate from the dimming
                "opacity": ((cl.get("video") or {}).get("opacity") or {}).get("id"),
                "connected": v(cl.get("connected")) == "Connected"}

    def refresh(self, folder=None, only=None, rope=False):
        """Learns where everything is in our deck (ids change when clips are loaded). only: the group the Praise and
        Worship layers are held to (None: all loops). rope: the rope light is switched on (its layer is made if needed)."""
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
        if folder and tidy_groups(self.api, comp, folder):  # (loops taken out of a group folder leave first)
            comp = self.api.get("/composition")
            mine = our_layers(comp)
        if folder and only and set_aside(self.api, comp, only):  # (first, so the group's loops can use the slots it frees)
            comp = self.api.get("/composition")
            mine = our_layers(comp)
        if folder and load_groups(self.api, comp, folder, only):  # (after the intros, on the composition as it is now)
            comp = self.api.get("/composition")
            mine = our_layers(comp)
        if folder and not only and bring_back(self.api, comp):
            comp = self.api.get("/composition")
            mine = our_layers(comp)
        if folder and rope and ensure_edge(self.api, comp, folder):   # 3.20 (only once its clips have been made)
            comp = self.api.get("/composition")
            mine = our_layers(comp)
        if drop_old_rope(self.api, comp):   # 3.16's rope light and 3.17's tube and bulbs go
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
        keep_lyrics_blend(self.api, mine[LYRICS])   # 3.16.1: the lyrics cover what is below them
        if looppics.MAKER:   # 3.15: each loop's letter picture is made once, in the background, before it is needed
            looppics.MAKER.want([c["path"] for name in (PRAISE, WORSHIP) for c in bgs[name]])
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
                    "tempo": (tc.get("tempo") or {}).get("id"), "resync": (tc.get("resync") or {}).get("id"),
                    "frame": edge_map(comp)}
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
            # 3.18: in a layer's crossfade BOTH loops say "Connected" (measured: for about 1.4 of its 1.5 s). The first
            # one in the row was taken before, often the OLD loop, so for a few seconds the letters and the frame
            # light went back to the old loop's picture and colour. The loop the app started itself is kept now.
            on, was = [c for c in bgs[name] if c["connected"]], self.live.get(name)
            keep = next((c for c in on if was and (c["id"] == was["id"] or (c["path"] and c["path"] == was.get("path")))), None)
            self.live[name] = keep or (on[0] if on else None)
        if first:
            self.sent = {}
            self.mix = None
            self.bfx["clean"] = set()     # after taking over (or Resolume restarted), every loop is checked again
            self.rp = self.frame_fresh(self.map["frame"])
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
                said = self.mem.check(time.time())   # 3.16.2: Resolume's memory, every 2 s
                if said is not None and self.warn:
                    self.warn(said)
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
                    problem = self.refresh(s.get("folder"), only_group(cfg.get("loopSet"), s.get("folder")), cfg.get("rope", "off") != "off" and not ROPE_PAUSED and not self.mem.alarm)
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
                for R in (m.get("frame") or {}).values():   # (layers are shared by every deck: the frame must not stay over the Manual deck)
                    self.api.post(f"/composition/layers/by-id/{R['layer']}/clear")
        finally:
            self.intro = self.intro_out = self.trans_back = None
            self.sent, self.master, self.mix, self.light = {}, None, None, None
            self.bfx = {"flashes": [], "flash": (0.0, 0.0), "storm": None, "seen": set(), "sm": {}, "rush": None}
            self.live = {PRAISE: None, WORSHIP: None}
            self.rp = self.frame_fresh(None)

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

    def busy_dim(self, clip):
        """3.18: how far a loop is dimmed under lyrics for how busy its pattern is (1.0: not at all). Remembered per file."""
        path = (clip or {}).get("path") or ""
        if not path:
            return 1.0
        k = self.busy.get(path)
        if k is None:
            pic = looppics.ready(path)
            if not pic:
                return 1.0   # its picture is not made yet (asked again next time)
            u = max(0.0, min(1.0, (pic.get("busy", 0.0) - BUSY_FROM) / (BUSY_TO - BUSY_FROM)))
            k = self.busy[path] = round(1.0 - (1.0 - BUSY_DIM) * u, 3)
        return k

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

    @staticmethod
    def frame_fresh(F):
        """The edge light's state. Found playing in Resolume (the app restarted), it carries on from where it is."""
        st = {"look": None, "want": None, "want_t": 0.0, "why": "", "changed_t": -1e9, "bar": None, "t": None,
              "text_t": 0.0, "up": 0.0, "rgb": None, "gain": None, "song": None, "song_t": 0.0, "bridge": False,
              "kind": "", "bloom": False, "part_t": 0.0, "hit_t": -1e9, "acc": None, "acc_t": 0.0, "ashare": 0.0, "dark_t": None,
              "c2": None, "c2_t": 0.0, "rgb2": None}
        R, R2, A = (F or {}).get("light"), (F or {}).get("second"), (F or {}).get("accents")
        if R and R["playing"]:
            st["look"], st["up"] = R["playing"], 1.0
        if R2 and R2["playing"]:
            st["c2"], st["c2_t"] = R2["playing"], time.time()
        if A and A["playing"]:
            st["acc"], st["acc_t"], st["ashare"] = A["playing"], time.time(), 1.0
        return st

    def frame(self, s, now, mode, band, quiet, intro, loop=None):
        """3.20/3.21: the edge light round the wall (see EDGE_LOOKS): while a song is on the wall (not under an intro,
        not between songs), stepping aside for the Holy name. The look follows the song's plan (ProPresenter's group
        names) and the band; it changes on the start of a bar, in the playing loop's two colours."""
        F = self.map.get("frame")
        st = self.rp
        held = ROPE_PAUSED or self.mem.alarm   # (3.16.2: Resolume's memory climbing: the light goes away)
        if not F or (held and st["up"] <= 0.0 and not st["look"] and not st["acc"]):
            return
        R, R2, A = F["light"], F["second"], F["accents"]
        cfg, sl, music = s["cfg"], s["slide"], s["music"]
        fam = "praise" if mode == "praise" else "worship"
        sw = "off" if held else cfg.get("rope", "off")
        level = ROPE_LEVEL.get(cfg.get("ropeLevel"), ROPE_LEVEL["soft"])
        dt = min(0.25, now - st["t"]) if st["t"] else 1 / self.RATE
        st["t"] = now
        text = bool((sl.get("text") or "").strip())
        if text:
            st["text_t"] = now
        show = (sw == "both" or (sw == "praise" and mode == "praise")) and not intro and not sl.get("end") \
            and (text or now - st["text_t"] < ROPE_HOLD) and sl.get("look") != "holyname"

        # the song's plan, from ProPresenter's group names (a blank slide keeps the part it is in)
        song = sl.get("song") or ""
        if sl.get("end"):
            st["song"] = None   # (the same song sung again later starts afresh)
        elif text and song and song != st["song"]:   # (a blank slide may carry no song name: it keeps the song)
            st.update(song=song, song_t=now, bridge=False, kind="", bloom=False)
        kind = edge_kind(sl.get("section")) if text else st["kind"]
        new_part = text and kind != st["kind"]
        if kind == "bridge":
            st["bridge"] = True
        last = kind == "chorus" and (st["bridge"] or int(sl.get("count") or 0) >= 3)
        heard = band is not None
        scene = music.get("scene", "") if heard else ""
        raw = edge_look(fam, kind, scene, heard, bool(quiet), int(sl.get("level") or 2), last, now - st["song_t"] > EDGE_LONG)
        if new_part:
            st["bloom"] = fam == "praise" and kind == "chorus" and not quiet   # a soft bloom as the chorus comes in
            st["part_t"] = now
        if text:
            st["kind"] = kind
        if raw != st["want"]:
            st["want"], st["want_t"], st["why"] = raw, now, "part" if new_part else "band"

        # when it changes: a new part of the song on the next bar; what the band asks for once it has stayed there;
        # the band stopping, and its return, at once (a cut); Worship never on the beat, slowly
        bpm, anchor = cfg.get("bpm") or 120.0, cfg.get("anchor") or 0.0
        bar = math.floor((now * 1000 - anchor) * bpm / 60000 / 4)
        new_bar = st["bar"] is not None and bar != st["bar"]
        st["bar"] = bar
        cur, want = st["look"], st["want"]
        go = cut = False
        if want and want != cur and show:
            if cur is None or st["up"] <= 0.0 or (want in EDGE_WORSHIP) != (cur in EDGE_WORSHIP):
                go = True
            elif "hold" in (want, cur):
                go = cut = True
            else:
                settled = now - st["want_t"] >= (0.0 if st["why"] == "part" else EDGE_SETTLE[fam])
                spaced = st["why"] == "part" or now - st["changed_t"] >= EDGE_GAP[fam]
                go = settled and spaced and (fam == "worship" or new_bar)
        if go:
            # the pair started together (so they stay in step), with the same crossfade
            k2 = want if want in R2["clips"] and want != "off" else "off"
            for X in (R, R2):
                self.put(f"edge_tr{X['layer']}", X["trans"], 0.0 if cut else EDGE_XFADE[fam])
            self.api.post(f"/composition/clips/by-id/{R['clips'][want]['id']}/connect")
            if k2 != "off" or st["c2"] not in (None, "off"):
                self.api.post(f"/composition/clips/by-id/{R2['clips'][k2]['id']}/connect")
                st["c2"], st["c2_t"] = k2, now
            st["look"], st["changed_t"] = want, now
            st["dark_t"] = None
            hit = None
            if cur == "hold" and fam == "praise":
                hit = "flash"                                      # the band crashes back in
            elif st["bloom"] and want in ("open", "comets") and now - st["part_t"] < 4.0:   # (only as it comes in)
                hit = "bloom"
            if want in ("open", "comets", "sparkle") or hit:
                st["bloom"] = False
            if hit and now - st["hit_t"] >= EDGE_HIT_GAP:
                self.put(f"edge_tr{A['layer']}", A["trans"], 0.0)
                self.api.post(f"/composition/clips/by-id/{A['clips'][hit]['id']}/connect")
                st["acc"], st["acc_t"], st["hit_t"], st["ashare"] = hit, now, now, 1.0

        # colour 2 faded to "Off": once the crossfade is over, the layer is emptied (nothing plays unseen)
        if st["c2"] == "off" and now - st["c2_t"] > EDGE_XFADE["worship"] + 0.5:
            self.api.post(f"/composition/layers/by-id/{R2['layer']}/clear")
            st["c2"] = None

        # the accents: a hit plays once and then the layer is emptied (so the next one starts from its first frame);
        # the gold points twinkle while the look is the sparkle
        if st["acc"] in ("bloom", "flash") and now - st["acc_t"] > EDGE_ONCE[st["acc"]] + 0.2:
            self.api.post(f"/composition/layers/by-id/{A['layer']}/clear")
            st["acc"], st["ashare"] = None, 0.0
        points = show and st["look"] == "sparkle"
        if points and st["acc"] is None:
            self.put(f"edge_tr{A['layer']}", A["trans"], 1.0)
            self.api.post(f"/composition/clips/by-id/{A['clips']['points']['id']}/connect")
            st["acc"], st["acc_t"] = "points", now
        if st["acc"] == "points":
            st["ashare"] = min(1.0, st["ashare"] + dt / 0.8) if points else max(0.0, st["ashare"] - dt / 0.8)
            if st["ashare"] <= 0.0 and not points:
                self.api.post(f"/composition/layers/by-id/{A['layer']}/clear")
                st["acc"] = None

        # how strong: the control page's level x the loop's strength, coming and going with the song
        up_t = 1.0 if show else 0.0
        st["up"] = min(up_t, st["up"] + dt / EDGE_OUT) if up_t > st["up"] else max(up_t, st["up"] - dt / EDGE_OUT)
        gain = edge_gain(edge_luma((loop or {}).get("path")), fam)
        st["gain"] = gain if st["gain"] is None else st["gain"] + (gain - st["gain"]) * min(1.0, dt / 2.0)
        op = min(1.0, level * st["gain"] * st["up"])
        for X in (R, R2):
            self.put(f"frame_op{X['layer']}", X["opacity"], round(op, 3), 0.004 if 0.0 < op < 1.0 else 0.0)
        aop = op * st["ashare"]
        self.put(f"frame_op{A['layer']}", A["opacity"], round(aop, 3), 0.004 if 0.0 < aop < 1.0 else 0.0)
        if st["up"] <= 0.0 and not show and (st["look"] or st["acc"]):
            st["dark_t"] = st["dark_t"] or now
            if now - st["dark_t"] > 1.0:   # gone for a second: the clips stop, so the graphics card does not play them unseen
                for X in (R, R2, A):
                    self.api.post(f"/composition/layers/by-id/{X['layer']}/clear")
                st["look"], st["acc"], st["ashare"], st["dark_t"], st["want"], st["c2"] = None, None, 0.0, None, None, None
        elif show:
            st["dark_t"] = None

        # the colours: each Hue Rotate turns its layer to one of the loop's two colours (the second picked by the app
        # from the loop itself, in the background: until then both are the main one); each glides to a new colour in ~2 s
        hexc = s.get("rope") or "#ffd18cff"
        tgt = tuple(int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
        tgt2 = looppics.second_of((loop or {}).get("path"), tgt, fam) or tgt
        for key, goal, X, red in (("rgb", tgt, R, False), ("rgb2", tgt2, R2, True)):
            rgb = st[key]
            rgb = goal if rgb is None or st["up"] <= 0.0 else tuple(a + (b - a) * min(1.0, 2.0 * dt) for a, b in zip(rgb, goal))
            st[key] = rgb
            hue, sat = edge_hue(rgb, fam, keep_red=red)
            self.put(f"frame_hue{X['layer']}", X["hue"], round(hue, 4), 0.002)
            self.put(f"frame_sat{X['layer']}", X["sat"], round(sat, 4), 0.002)
            self.put(f"frame_hs{X['layer']}", X["huescale"], 1.0)
            self.put(f"frame_mix{X['layer']}", X["mix"], 1.0)
            self.put(f"frame_bypass{X['layer']}", X["bypass"], False)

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
        # 3.13.2: a song on a group's list (Hausa, Delta) gets only that group's loops, every other song only the usual
        # ones (so its usual pick)
        # 3.14.1: held to one group's loops (Delta only), every song plays them
        only = cfg.get("loopSet") if cfg.get("loopSet") in GROUPS else None
        group = only or song_group(s.get("folder"), sl.get("song"))
        pool = [c for c in pool if loop_group(c) == group] or (not only and [c for c in pool if loop_group(c) is None]) or pool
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
        self.note(True, text, bool(show), show["name"] if show else "", show.get("path", "") if show else "")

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
        if not s.get("holes") and not only and cfg.get("dimWall", True) and not quiet:
            # (with letter windows the app darkens the wall around the letters itself, in step with each word)
            dim = (0.45 if mode == "praise" else 0.6) if look in DIM_LOOKS else 1.0
            if (sl.get("text") or "").strip():
                dim = min(dim, self.busy_dim(self.live[name]))   # 3.18 (back to full between lyrics)
            target *= dim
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
        self.frame(s, now, mode, band, quiet, intro, c)
