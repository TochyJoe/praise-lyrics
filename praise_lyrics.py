"""Praise Lyrics: live animated lyrics from ProPresenter 7 to Resolume Arena.

Follows the live ProPresenter slide, draws it with the engine in web/, and sends
the result as an NDI source with a transparent background. It can also listen to the
band (music.py) to follow the real beat and the swell of the worship. Standard library,
plus numpy for the listening.
"""
import collections
import ctypes
import http.client
import json
import math
import os
import queue
import re
import socket
import subprocess
import sys
import threading
import time
import unicodedata
import webbrowser
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import music
import resolume

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "web")
SETTINGS = os.environ.get("PRAISE_SETTINGS") or os.path.join(HERE, "settings.json")
PORT = int(os.environ.get("PRAISE_PORT", "8777"))
NDI_NAME = os.environ.get("PRAISE_NDI_NAME", "Praise Lyrics")
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
VERSION = "3.11.0"  # the control page checks this, and a second start compares it
VIDEOS = os.path.join(os.path.expanduser("~"), "Videos")
# where rehearsal recordings are looked for
RECORDINGS = [os.path.join(HERE, "recordings"), os.path.join(VIDEOS, "Praise Recordings", "Tests"), os.path.join(VIDEOS, "Praise Recordings")]

NAMES = ("God Lord Jesus Christ Jehovah Yahweh Yeshua Messiah Emmanuel Immanuel Abba Father King "
         "Hallelujah Alleluia Baba Oluwa Olorun Olodumare Eledumare Eleda Jesu Oba Kabiyesi "
         "Chineke Chukwu Chi Eze Nna Jisos Jizos Ubangiji Yesu Allah Abasi Oghene Osanobua "
         "Osanobwa Osalobua Tamuno").split()

DEFAULTS = {
    "bpm": 120.0, "anchor": 0, "feel": "straight", "energy": "auto", "pattern": "auto", "layout": "auto", "style": "auto",
    "big": True, "top": True, "palette": "gold", "topSize": 68, "bigScale": 1.0,
    "width": 2560, "height": 768, "names": NAMES, "ppHost": "127.0.0.1", "ppPort": 0, "tempo": "tap", "gpu": False, "font": "auto",
    "mode": "auto", "wlook": "auto", "music": "off", "musicDevice": -1, "musicFile": "", "musicSound": True,
    "resolume": "off", "rsFx": True, "rsStrobe": False, "lines": "off", "record": True,
    "family": "mix", "theme": "auto", "dimWall": True, "inside": "auto", "wDark": True, "letterLight": 0.45, "linesEnd": "hold",
    "wTrans": "auto", "intros": True, "introSound": False,
}
BACKGROUNDS = os.path.join(VIDEOS, "Praise Backgrounds")
SERVICES = os.path.join(VIDEOS, "Praise Recordings", "Services")   # live services recorded for learning songs
LEARNED = os.environ.get("PRAISE_LEARNED") or os.path.join(HERE, "learned.json")   # how long each slide usually stays up
PRAISE_MOVES = ("drum", "answer", "flip", "wave", "clap", "echo", "stomp", "shout", "slam", "jump", "giant", "stadium", "drop")
WORSHIP_LOOKS = ("majesty", "horizon", "word", "rising", "stack", "holy", "cry")
# version 3.4, the Mix: a font voice, what fills the letters, how the words stack and how they move, mixed by rules
MIX_MOVES = ("window", "party", "speed", "karaoke", "callresp", "giantname", "cutbar", "dropmix", "slice")
MIX_LAYOUTS = ("namewall", "posterlong")
MIX_WORSHIP = ("glowwin", "majgold", "risefocus", "holymix", "breath", "dawn", "bow", "lift", "depth", "cloud", "engraved", "echo")
# Worship in the Mix: what the words say chooses the look first (matched without marks, lower case) ...
W_MEANING = (
    ("bow", r"\b(bow|bowing|kneel|kneeling|surrender|lay (it )?(all )?down|humble|at your feet|here i am|i give|fall (down|on)|broken|empty|yield)\b"),
    ("lift", r"\b(lift|lifted|raise|higher|exalt|exalted|arise|rise|rising|above|ascend|soar|magnify|glorify|on high)\b"),
    ("cloud", r"\b(glory|glorious|presence|fill|filled|cloud|spirit|pour|rain|breathe|breath|fire|ebube|ogo|oxygen|atmosphere|anointing)\b"),
    ("dawn", r"\b(light|shine|shining|morning|sun|sunrise|bright|dawn|new day|awake|imole|ihe|star|lamp)\b"),
    ("engraved", r"\b(holy|great|faithful|faithfulness|mighty|majesty|throne|ancient|rock|eternal|everlasting|mimo|nso|kabiyesi|king of kings|lord of lords|worthy)\b"),
)
# ... otherwise the part of the song: verses intimate, choruses fuller, bridges and vamps building
W_PLAN = {"verse": ("breath", "dawn", "bow"), "pre": ("lift", "breath"), "chorus": ("glowwin", "depth", "engraved", "cloud"),
          "bridge": ("lift", "cloud", "dawn"), "vamp": ("echo", "cloud", "glowwin"), "intro": ("dawn", "breath"),
          "other": ("breath", "glowwin", "depth", "dawn", "lift", "engraved")}
W_UP = ("cloud", "echo", "glowwin", "depth")   # a slide sung a third time and more builds up
THEMES = ("adire", "akwete", "gele", "gangan", "nebula", "glory", "fire", "ocean")
# each song gets two pictures for inside the letters: one for the verses, one for the choruses and vamps
PRAISE_THEMES = (("adire", "akwete"), ("gele", "gangan"), ("nebula", "fire"), ("akwete", "gangan"), ("ocean", "nebula"),
                 ("gangan", "adire"), ("fire", "gele"), ("adire", "nebula"))
WORSHIP_THEMES = (("glory", "nebula"), ("gangan", "glory"), ("ocean", "glory"), ("adire", "glory"), ("nebula", "ocean"))
# the energy each Mix look suits (0 worship .. 4 celebration)
MIX_LEVELS = {"window": (0, 4), "karaoke": (0, 3), "giantname": (0, 4), "callresp": (1, 4), "party": (2, 4), "speed": (2, 4),
              "cutbar": (2, 4), "dropmix": (3, 4), "slice": (4, 4)}
# the story of a praise song: the look each part keeps (one of these, chosen per song) ...
MIX_PLAN = {"verse": ("giantname", "window", "karaoke"), "pre": ("karaoke", "window"), "chorus": ("party", "window", "cutbar", "speed"),
            "bridge": ("window", "giantname"), "vamp": ("callresp", "speed", "party"), "intro": ("window", "giantname"),
            "other": ("party", "window", "speed", "karaoke", "giantname", "cutbar")}
# ... and what a slide steps up to each time it is sung again
MIX_UP = ("party", "speed", "callresp", "cutbar", "party")


# Yoruba and Igbo praise words often written without their marks that end in a sounded e (not the silent e of English)
SOUNDED_E = {"chineke", "ebube", "dike", "eze", "nne", "ese", "ope", "imole", "ile", "ore", "oke", "ike", "ekele", "olise",
             "mmuo", "kabiyesi", "ayeraye", "alagbara", "mimo", "oluwa", "jesu", "ose", "imela", "nkemjika", "ike", "ebe"}


def syllables(word):
    """About how many syllables a word has when sung. Yoruba, Igbo and Hausa words written with their marks
    (Ọ, Ẹ, Ị, Ụ, tones) sound every vowel; English vowel groups count once, without the silent e (praise, made)."""
    d = unicodedata.normalize("NFD", word.lower())
    marked = any(unicodedata.combining(c) for c in d)
    w = re.sub(r"[^a-z0-9]", "", "".join(c for c in d if not unicodedata.combining(c)))
    if not w:
        return 0
    if w.isdigit():
        return len(w)
    n = len(re.findall(r"[aeiou]", w)) if marked else len(re.findall(r"[aeiou]+|y(?![aeiou])", w))
    if not marked and n > 1 and re.search(r"[^aeiouy]e$", w) and not w.endswith("le") and w not in SOUNDED_E:
        n -= 1
    return max(1, n)


def repeat_run(words):
    """A word or short phrase sung again and again at the start or the end of a slide ("ah ah ah", "holy, holy, holy"):
    (from, to) of its words, or None. Words that only come back inside a sentence do not count (the engine's repeatRun)."""
    n, best = len(words), None
    for L in (1, 2, 3):
        k = 1
        while (k + 1) * L <= n and words[k * L:(k + 1) * L] == words[:L]:
            k += 1
        if k >= 2 and (not best or k * L > best[1] - best[0]):
            best = (0, k * L)
        k = 1
        while (k + 1) * L <= n and words[n - (k + 1) * L:n - k * L] == words[n - L:]:
            k += 1
        if k >= 2 and (not best or k * L > best[1] - best[0]):
            best = (n - k * L, n)
    return best


def plain_words(text):
    """The words of a slide without marks or punctuation, lower case, as the engine compares them."""
    plain = "".join(c for c in unicodedata.normalize("NFD", (text or "").lower()) if not unicodedata.combining(c))
    plain = re.sub(r"[,;]", " ", re.sub(r"[(\[{][^)\]}]*[)\]}]?", " ", plain))   # "ah,ah,ah" counts as three words
    return [w for w in (re.sub(r"[^a-z]", "", x) for x in plain.split()) if w]


def line_syllables(line):
    return sum(syllables(w) for w in line.split())


def section_kind(section):
    """Verse, pre-chorus, chorus, bridge, vamp, intro or other, from the ProPresenter group name."""
    s = (section or "").lower()
    if "pre" in s and "chorus" in s:
        return "pre"
    for kind, words in (("chorus", ("chorus", "refrain", "hook", "response")), ("verse", ("verse",)), ("bridge", ("bridge",)),
                        ("vamp", ("vamp", "tag", "outro", "ending", "coda")), ("intro", ("intro",))):
        if any(w in s for w in words):
            return kind
    return "other"
# How one worship slide gives way to the next (web/engine.js WT): the first four within a part of the song, the
# rest when the song moves to another part. "simple" = the plain dissolve only.
W_TRANS = ("dissolve", "rise", "drift", "zoom", "curtain", "wipe", "split", "iris", "flip", "slats", "cascade")
CHOICES = {
    "feel": {"straight", "triplet"}, "energy": {"auto", "0", "1", "2", "3", "4"},
    "pattern": {"auto", "rise", *PRAISE_MOVES, *MIX_MOVES},
    "layout": {"auto", "columns", "ribbons", "hero", "build", *MIX_LAYOUTS},
    "style": {"auto", "bold", "ankara", "gold", "glow", "signboard", "royal", "sticker", "hollow"},
    "palette": {"gold", "fire", "naija", "white"}, "tempo": {"tap", "resolume", "music"},
    # fonts on this PC that show every Igbo, Yoruba and Hausa mark (see FONT_CHOICES in web/engine.js)
    "font": {"auto", "big", "bahn", "black", "blackit", "display", "light", "ebrima", "corbel", "candara", "calibri", "serif", "sitka", "hand"},
    "mode": {"auto", "call", "praise", "worship"}, "wTrans": {"auto", "simple", *W_TRANS}, "wlook": {"auto", *WORSHIP_LOOKS, *MIX_WORSHIP}, "music": {"off", "live", "rehearsal"},
    "family": {"mix", "classic"}, "theme": {"auto", *THEMES}, "inside": {"auto", "resolume", "app"},
    "resolume": {"off", "auto"}, "lines": {"off", "auto"}, "linesEnd": {"hold", "last", "loop"},
}
# Choosing a section on the control page also sets what shows (unless the same click sets it): Call to Worship has
# the top line only, Praise and Worship (and Auto) the big lyrics only. The operator can still switch either by hand.
SECTION_SHOWS = {"call": (False, True), "praise": (True, False), "worship": (True, False), "auto": (True, False)}
# Auto style: one style per song, chosen from the ones that suit its tempo.
STYLE_POOLS = {0: ("glow", "royal"), 1: ("bold", "gold", "royal", "glow"),
               2: ("bold", "ankara", "signboard", "sticker", "gold"), 3: ("ankara", "signboard", "bold", "hollow", "gold", "sticker")}
LIFT = ("chorus", "refrain", "vamp", "tag", "hook", "response")
RANGES = {"bpm": (50, 220), "topSize": (36, 110), "bigScale": (0.5, 1.05), "width": (640, 4096),
          "height": (360, 2160), "ppPort": (0, 65535), "musicDevice": (-1, 64), "letterLight": (0.0, 1.0)}

DEMO = [
    "Daalụ, Chineke\nWe thank you, Lord", "Hallelujah!", "Chineke, ị dị mma", "Baba, a dúpẹ́ o (x3)",
    "Mun gode, Ubangiji\nMun gode, Yesu", "Everybody dance for the Lord\nClap your hands and shout for joy",
    "Olúwa ṣeun", "Our God is good, our God is strong", "Eze! Eze!",
    "I will lift up mine eyes to the hills\nFrom whence cometh my help",
    "Wetin I go give to You, my Lord?\nNa praise I go give to You o",
    "I will lift up mine eyes to the hills\nFrom whence cometh my help, The Lord which made Heaven and Earth",
]


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- shared state
class State:
    def __init__(self):
        self.lock = threading.RLock()
        self.cfg = dict(DEFAULTS)
        try:
            with open(SETTINGS, encoding="utf-8") as f:
                self.apply(json.load(f))
        except (OSError, ValueError):
            pass
        self.cfg["anchor"] = int(time.time() * 1000)
        self.slide = {"id": 0, "text": "", "next": "", "song": "", "section": "", "count": 0, "level": 2, "style": "bold",
                      "mode": "praise", "look": ""}
        self.song, self.song_n, self.seen, self.last_show, self.song_style = "", 0, {}, 0.0, {}
        # what the band sounds like (music.py), and what was heard over the last seconds: (time, steady, bpm, energy)
        self.music = {"ok": False, "on": False, "note": "Off"}
        self.heard = collections.deque(maxlen=40)
        # Praise or Worship for this song; a guess made without enough music may be corrected once, early in the song
        self.mode, self.mode_sure, self.song_start = "praise", True, 0.0
        self.looks, self.last_drop, self.song_set, self.song_set_w = [], 0.0, (), ()
        self.song_set_mix, self.song_set_mw, self.part_looks = (), (), {}
        self.hot = False   # a song without named parts has reached its repeats (see part_of)
        if self.cfg["mode"] != "auto":   # Praise or Worship chosen by hand holds from the start
            self.mode = self.hand_mode()
        # which beat starts the bar: from the drums, set by a person (D), or learned from when slides change
        self.bar_by, self.bar_ref, self.last_beat_n = "drums", None, -1
        self.slide_phases = collections.deque(maxlen=12)
        # how long each slide stays up, from earlier services, so long slides can go line by line
        try:
            with open(LEARNED, encoding="utf-8") as f:
                self.learned = json.load(f)
        except (OSError, ValueError):
            self.learned = {}
        self._save_learned = None
        self.slide_at = 0.0                        # when the current slide came up (the Resolume director times the drop from it)
        self.shown_at = 0.0                        # when ProPresenter put the current slide up (a new choice on the page does not move it)
        self.slide_live = False                    # the current slide came from ProPresenter while the band was heard live
        self.rsd = {"ok": False, "note": "Off", "bg": False, "clip": "", "deck": "", "intro": ""}    # the Resolume director (bg: our loop is playing, clip: its name)
        # what the control page asks of the Resolume director (a section picked, Manual, Skip intro); seq counts the presses
        self.rs_cmd = {"seq": 0}
        self.taps = []
        self.tap_count = 0
        self.demo = False
        self.pp = {"ok": False, "note": "Looking for ProPresenter"}
        self.ndi = {"ok": False, "note": "Starting", "fps": 0, "viewers": 0, "late": 0, "worst": 0}
        self.rs = {"ok": False, "note": "Off"}
        self.clients = []
        self._save = None

    def apply(self, data):
        for k, v in data.items():
            if k in CHOICES:
                if str(v) in CHOICES[k]:
                    self.cfg[k] = str(v)
            elif k in RANGES:
                lo, hi = RANGES[k]
                v = min(hi, max(lo, float(v)))
                self.cfg[k] = v if isinstance(DEFAULTS[k], float) else int(v)
            elif k in ("big", "top", "musicSound", "rsFx", "rsStrobe", "record", "dimWall", "wDark", "intros", "introSound"):
                self.cfg[k] = bool(v)
            elif k == "names" and isinstance(v, list):
                self.cfg[k] = [str(x)[:40] for x in v][:200]
            elif k == "ppHost" and re.fullmatch(r"[A-Za-z0-9.\-]{1,80}", str(v)):
                self.cfg[k] = str(v)
            elif k == "musicFile" and (v == "" or re.fullmatch(r"[^\\/:*?\"<>|]{1,200}\.wav", str(v), re.I)):
                self.cfg[k] = str(v)

    def set(self, data):
        with self.lock:
            if "bpm" in data:
                now = int(time.time() * 1000)
                old = self.cfg["bpm"]
                self.apply({"bpm": data["bpm"]})
                beat = (now - self.cfg["anchor"]) * old / 60000
                self.cfg["anchor"] = now - beat * 60000 / self.cfg["bpm"]
                data = {k: v for k, v in data.items() if k != "bpm"}
            keys = ("mode", "wlook", "pattern", "layout", "lines", "family", "theme")
            before = tuple(self.cfg[k] for k in keys)
            self.apply(data)
            if "mode" in data and str(data["mode"]) == self.cfg["mode"]:
                # every section press goes to the Resolume director too: it brings the deck back from Manual and plays
                # the intro when the section changed (the same section pressed again plays nothing)
                self.rs_cmd = {"seq": self.rs_cmd["seq"] + 1, "do": "section", "mode": self.cfg["mode"], "changed": self.cfg["mode"] != before[0]}
            if "mode" in data and self.cfg["mode"] != before[0]:
                # a section chosen on the page brings what that section shows (big lyrics, top line)
                big, top = SECTION_SHOWS.get(self.cfg["mode"], (True, False))
                if "big" not in data:
                    self.cfg["big"] = big
                if "top" not in data:
                    self.cfg["top"] = top
            if "family" in data and self.cfg["family"] != before[5]:
                # a look picked by hand from the other set gives way to Auto, so the new set really shows
                mix = self.cfg["family"] == "mix"
                for k, own in (("pattern", MIX_MOVES), ("layout", MIX_LAYOUTS), ("wlook", MIX_WORSHIP)):
                    if self.cfg[k] != "auto" and (self.cfg[k] in own) != mix:
                        self.cfg[k] = "auto"
            if tuple(self.cfg[k] for k in keys) != before:
                # a new choice shows on the slide that is up now, not only on the next one
                if self.cfg["mode"] != "auto":
                    self.mode, self.mode_sure = self.hand_mode(), True
                elif before[0] != "auto":
                    self.mode, self.mode_sure = self.decide_mode()
                self.replan()
            self.save_soon()
        self.push()

    def rs_command(self, do):
        with self.lock:
            self.rs_cmd = {"seq": self.rs_cmd["seq"] + 1, "do": do}

    def hand_mode(self):
        """The look family for a section chosen by hand: Call to Worship is calm, like Worship."""
        return "worship" if self.cfg["mode"] in ("call", "worship") else "praise"

    def replan(self):
        """Shows the current slide again with the mode and look chosen now."""
        s = self.slide
        if s.get("text"):
            look = self.look_for(s["text"], s.get("section", ""), s.get("count", 1), again=True)
            if self.looks and look:
                self.looks[-1] = look
            theme, themes = self.theme_for(s.get("section", ""), s.get("count", 1))
            self.slide = {**s, "id": s["id"] + 1, "mode": self.mode, "look": look, "level": self.level_for(s.get("count", 1), s.get("section", "")),
                          "lines": self.lines_for(s["text"], look), "theme": theme, "themes": themes,
                          "part": self.part_of(s.get("section", ""), s.get("count", 1))}
            self.slide_at = time.time()

    # ------------------------------------------------ listening, Praise or Worship, and the look of each slide
    def hearing(self):
        # total silence means no input is connected (or the wrong device), so it counts as not listening at all
        return self.cfg["music"] != "off" and self.music.get("ok") and self.music.get("on") and not self.music.get("silent")

    def music_update(self, rep):
        """About four times a second from music.py."""
        now = time.time()
        with self.lock:
            self.music = rep
            # only real music counts: silence (nothing plugged in) or a quiet moment must never decide Praise or Worship
            if rep.get("on") and "steady" in rep and not rep.get("quiet") and not rep.get("silent") and (not self.heard or now - self.heard[-1][0] >= 1):
                self.heard.append((now, rep["steady"], rep.get("bpm") or 0, rep.get("fast", 0)))
            if rep.get("on") and rep.get("beatN", 0) < self.last_beat_n - 8:
                # the listening started again, so its beat numbers did too: the chosen bar start no longer applies
                self.bar_by, self.bar_ref = "drums", None
                self.slide_phases.clear()
            self.last_beat_n = rep.get("beatN", self.last_beat_n)
            # the tempo from the music: only small, steady corrections, and only while the beat is clear
            if self.cfg["tempo"] == "music" and rep.get("downbeat") and rep.get("bpm") and rep.get("steady", 0) >= 0.2 and not rep.get("quiet"):
                bpm = float(rep["bpm"])
                down = rep["downbeat"]
                if self.bar_ref is not None and rep.get("beat"):
                    # keep the "1" a person set (or the slides taught), and only follow the speed
                    down = rep["beat"] + ((self.bar_ref - rep["beatN"]) % 4) * 60000 / bpm
                while bpm > 180:
                    bpm /= 2
                while bpm < 60:
                    bpm *= 2
                bar = 4 * 60000 / bpm
                drift = (down - self.cfg["anchor"]) % bar
                drift = min(drift, bar - drift)
                if abs(bpm - self.cfg["bpm"]) > 0.2 or drift > 15:
                    self.cfg["bpm"], self.cfg["anchor"] = round(bpm, 2), int(down)
            # an early guess of Praise or Worship is checked once there is enough music to judge
            if self.cfg["mode"] == "auto" and not self.mode_sure and now - self.song_start < 30 and self.hearing():
                mode, sure = self.decide_mode()
                if sure:
                    self.mode_sure = True
                    if mode != self.mode:
                        self.mode = mode
                        log("The music sounds like", mode, "- changing the look")
                        self.replan()
        self.push()

    def decide_mode(self):
        """Praise or Worship for the song that is starting: from the music when it is heard (worship has no steady
        beat, or a slow one), otherwise from the tempo. Returns (mode, sure)."""
        if self.cfg["mode"] != "auto":
            return self.hand_mode(), True
        recent = [h for h in self.heard if time.time() - h[0] < 25]
        if self.hearing() and len(recent) >= 8:
            steady = sorted(h[1] for h in recent)[len(recent) // 2]
            bpm = sorted(h[2] for h in recent)[len(recent) // 2]
            return ("worship" if steady < 0.3 or 0 < bpm < 80 else "praise"), len(recent) >= 15
        return ("worship" if self.cfg["bpm"] < 88 else "praise"), False

    @staticmethod
    def words_of(text):
        lines = [" ".join(re.sub(r"[(\[{][^)\]}]*[)\]}]?", " ", ln).split()) for ln in text.split("\n")]
        lines = [ln for ln in lines if ln]
        words = " ".join(lines).split()
        return words, len(lines), len(" ".join(words))

    def look_for(self, text, section, count, again=False):
        """The look for this slide, like a visuals operator would choose it. "" lets the engine choose."""
        words, lines, chars = self.words_of(text)
        n = len(words)
        if not n:
            return ""
        lift = any(w in section.lower() for w in LIFT)
        e = self.music.get("fast") if self.hearing() else None
        prev = self.looks[-2 if again and len(self.looks) > 1 else -1] if self.looks else ""
        turn = len(self.looks) - (1 if again and self.looks else 0)

        def pick(order):
            order = [o for o in order if o] or ["drum"]
            for k in range(len(order)):
                o = order[(turn + k) % len(order)]
                if o != prev or len(order) == 1:
                    return o
            return order[0]

        if self.cfg["family"] == "mix":
            return self.mix_look(n, lines, chars, section, count, e, lift, pick, turn, " ".join(words))
        if self.mode == "worship":
            if self.cfg["wlook"] != "auto":
                return self.cfg["wlook"]
            fits = {"majesty": True, "horizon": n >= 2, "word": n <= 8, "rising": True, "stack": chars <= 40, "holy": n >= 2, "cry": True}
            if (e is not None and e > 0.8) or (e is None and lift and count >= 4):
                return "cry"     # the church and band rise up
            if e is not None and e < 0.15 and fits["word"]:
                return "word"    # very quiet: one word at a time
            return pick([o for o in self.song_set_w if fits[o]] or ["majesty"])
        if n > 12 or chars > 72:   # longer slides get a designed layout; ribbons are left out of the praise mix
            return "" if self.cfg["layout"] != "auto" else pick(["build", "hero", "columns"])
        if self.cfg["pattern"] != "auto":
            return ""
        fits = {"drum": True, "answer": n >= 2 and (lines >= 2 or n >= 4), "flip": True, "wave": chars <= 48, "clap": n >= 2,
                "echo": chars <= 30 and lines <= 2, "stomp": n <= 9 and lines <= 3, "shout": n <= 3 and chars <= 18,
                "slam": True, "jump": chars <= 40, "giant": n >= 2, "stadium": chars <= 40, "drop": n <= 9}
        now = time.time()
        if count >= 4 and fits["drop"] and (e is None or e >= 0.7) and now - self.last_drop > 60:
            self.last_drop = now
            return "drop"        # the peak of a vamp: saved for real peaks, about once a minute at most
        if count >= 3:           # a slide sung again and again builds up, bigger each time
            ladder = ["drum", "stomp", "stadium", "giant", "shout", "slam"]
            step = min(count - 3, len(ladder) - 1)
            return pick([o for o in ladder[step:] + ladder[:step] if fits[o]])
        strong = lift or (e is not None and e >= 0.7)
        group = ["slam", "stomp", "shout", "clap", "giant", "stadium"] if strong else ["wave", "drum", "jump", "echo", "clap", "flip"]
        mine = [o for o in self.song_set if o in group and fits[o]]
        rest = [o for o in group if fits[o] and o not in mine]
        if fits["shout"] and strong:
            mine = ["shout"] + [o for o in mine if o != "shout"]   # the favourite comes first when it fits
        return pick(mine + rest)

    def meaning(self, text, n):
        """The Worship look the words ask for: bowing, lifting, glory, light or holiness; a line that repeats a word
        echoes; a name of God gets depth. None when the words do not say."""
        plain = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))
        words = plain_words(text)
        run = repeat_run(words)
        if run and 3 <= run[1] - run[0] < len(words):
            return "echo"   # sung three times or more ("ah ah ah", "holy, holy, holy"): the answer row comes first
        for look, pat in W_MEANING:
            if re.search(pat, plain):
                return look
        if run and run[1] - run[0] < len(words):
            return "echo"   # a word or phrase sung again, and the rest of the line beside it
        names = {"".join(c for c in unicodedata.normalize("NFD", x.lower()) if not unicodedata.combining(c)) for x in self.cfg["names"]}
        if n >= 3 and any(w in names for w in re.findall(r"[a-z]+", plain)):
            return "depth"
        return None

    def mix_look(self, n, lines, chars, section, count, e, lift, pick, turn, text=""):
        """The Mix: one look per part of the song (the verse keeps its look, the chorus its own), a step livelier each time
        a slide is sung again, the drop and the slice only at real peaks, and only looks that suit the energy."""
        kind = section_kind(section)
        if self.mode == "worship":
            if self.cfg["wlook"] != "auto":
                return self.cfg["wlook"]
            fits = {"glowwin": n <= 14, "majgold": chars <= 64, "risefocus": True, "holymix": n >= 2, "word": n <= 8,
                    "breath": n <= 14, "dawn": n <= 14, "bow": n <= 12, "lift": n <= 12, "depth": 2 <= n <= 14, "cloud": n <= 10,
                    "engraved": chars <= 64, "echo": n <= 12 and bool(repeat_run(plain_words(text)))}
            if e is not None and e < 0.15 and fits["word"]:
                return "word"        # very quiet: one word at a time
            if (e is not None and e > 0.8) or (e is None and lift and count >= 4):
                return "cloud" if fits["cloud"] and turn % 2 else "glowwin"   # the swell: light fills the letters
            if count >= 3:           # sung a third time and more: it builds, a step further each time
                up = [o for o in W_UP if fits[o]]
                if up:
                    k = (count - 3) % len(up)
                    return pick(up[k:] + up[:k])
            said = self.meaning(text, n)
            prev = self.looks[-1] if self.looks else ""
            key = "w" + kind
            got = self.part_looks.get(key)
            since = turn - self.part_looks.get(key + "@", -99)
            # one look per part of the song, chosen by its first slide's words (or by the part); a song with no named
            # parts keeps a look at least two slides, then changes when its words ask for another (or after four slides)
            fresh = not got or (kind == "other" and since >= 2 and ((said and said != got) or since >= 4))
            if fresh:
                if said and fits.get(said) and said != prev:
                    got = said
                else:
                    plan = [o for o in W_PLAN[kind] if fits[o] and o != prev] or [o for o in W_PLAN[kind] if fits[o]] or ["risefocus"]
                    got = plan[zlib.crc32((self.song + kind + str(turn)).encode()) % len(plan)]
                self.part_looks[key], self.part_looks[key + "@"] = got, turn
            if not fits.get(got):   # this slide cannot take the part's look: the nearest that can, for this slide only
                alt = [o for o in (said,) + W_PLAN[kind] + ("breath", "risefocus") if o and fits.get(o)]
                return alt[0] if alt else "risefocus"
            return got
        level = self.level_for(count, section)
        if n > 12 or chars > 72:
            if self.cfg["layout"] != "auto":
                return ""
            # like the Worthy verses: only the key words big, the full line in the normal lyrics
            return "namewall" if kind in ("verse", "bridge", "intro") or (kind == "other" and turn % 2 == 0) else "posterlong"
        if self.cfg["pattern"] != "auto":
            return ""
        fits = {"window": n <= 12, "party": True, "speed": chars <= 64, "karaoke": n <= 10, "callresp": n >= 3 and (lines >= 2 or n >= 4),
                "giantname": n >= 2, "cutbar": n <= 8, "dropmix": n <= 9, "slice": n <= 6}
        ok = lambda o: fits[o] and MIX_LEVELS[o][0] <= level <= MIX_LEVELS[o][1]
        now = time.time()
        if count >= 4 and ok("dropmix") and (e is None or e >= 0.7) and now - self.last_drop > 60:
            self.last_drop = now
            return "dropmix"     # the peak of a vamp: about once a minute at most
        if count >= 5 and ok("slice") and e is not None and e >= 0.85:
            return "slice"
        up = [o for o in MIX_UP if ok(o)]
        if kind == "other":      # no part names in the song: the song's own few looks, taking turns
            order = [o for o in self.song_set_mix if ok(o)] + [o for o in MIX_PLAN["other"] if ok(o) and o not in self.song_set_mix]
            if count >= 2 and up:
                order = up[(count - 2) % len(up):] + order
            return pick(order or ["window"])
        suits = lambda o: MIX_LEVELS[o][0] <= level <= MIX_LEVELS[o][1]
        base = self.part_looks.get(kind)
        if not base or not suits(base):   # the part keeps its look; it changes only when the energy no longer suits it
            plan = [o for o in MIX_PLAN[kind] if suits(o)] or [o for o in ("window", "party", "karaoke") if suits(o)] or ["window"]
            base = plan[zlib.crc32((self.song + kind).encode()) % len(plan)]
            self.part_looks[kind] = base
        if count >= 2:           # sung again: one step livelier each time
            up = [o for o in up if o != base]
            if up:
                return up[(count - 2) % len(up)]
        if fits[base]:
            return base
        # this slide does not fit the part's look (too long, say): the nearest that does, for this slide only
        return next((o for o in MIX_PLAN[kind] + ("window", "party", "karaoke") if ok(o)), "party")

    def theme_for(self, section, count):
        """The picture inside the letters, and the song's two pictures (so they are ready before they are needed)."""
        pool = WORSHIP_THEMES if self.mode == "worship" else PRAISE_THEMES
        a, b = pool[zlib.crc32((self.song or "song").encode()) % len(pool)]
        if self.cfg["theme"] != "auto":
            return self.cfg["theme"], [self.cfg["theme"]]
        return (b if self.part_of(section, count) else a), [a, b]

    def part_of(self, section, count):
        """0 for the verses, 1 for the choruses, pre-choruses and vamps. A song whose parts have no names (just "Group")
        moves to 1 the first time a slide is sung a third time, and stays there: its background never swaps back and
        forth from one slide to the next."""
        kind = section_kind(section)
        if kind == "other":
            self.hot = self.hot or count >= 3
            return 1 if self.hot else 0
        return 1 if kind in ("chorus", "vamp", "pre") else 0

    def letters_only(self):
        """Worship, letters only: the wall goes dark and only the letters hold the picture."""
        return self.mode == "worship" and self.cfg.get("wDark", True)

    def holes(self):
        """Letters as windows onto the Resolume loop itself: only when chosen. It suits bright loops with big soft shapes;
        on dark or busy loops (like the church's first four) the letters hide, so Auto uses the app's pictures."""
        return self.cfg.get("inside", "auto") == "resolume"

    def loop_theme(self):
        """Auto: the app's picture made from the Resolume loop that is playing (Gangan drum -> gangan), so the
        letters match the background; "" when the loop has no picture of its own or the app is not running Resolume."""
        if self.cfg.get("inside", "auto") != "auto" or self.cfg.get("theme") != "auto" or self.cfg.get("resolume") != "auto" or not self.rsd.get("bg"):
            return ""
        words = re.findall(r"[a-z]+", (self.rsd.get("clip") or "").lower())
        return next((t for t in THEMES if t in words[:2]), "")

    def save_soon(self):
        if self._save:
            self._save.cancel()
        self._save = threading.Timer(1.0, self.save)
        self._save.daemon = True
        self._save.start()

    def save(self):
        with self.lock:
            data = {k: v for k, v in self.cfg.items() if k != "anchor"}
        try:
            with open(SETTINGS, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=1, ensure_ascii=False)
        except OSError as e:
            log("Could not save settings:", e)

    def tap(self, t):
        if self.cfg["tempo"] == "music" and self.hearing():
            # the band sets the tempo, so a tap would be undone at once: it marks the "1" of the bar instead
            self.downbeat(t)
            return
        with self.lock:
            if self.cfg["tempo"] == "resolume":
                # Resolume sets the tempo; a tap only puts the beat in the right place.
                ms = 60000 / self.cfg["bpm"]
                self.cfg["anchor"] = t - round((t - self.cfg["anchor"]) / ms) * ms
                self.push()
                return
            if self.taps and (t - self.taps[-1] > 2000 or t <= self.taps[-1]):
                self.taps, self.tap_count = [], 0
            self.taps = (self.taps + [t])[-9:]
            self.tap_count += 1
            if len(self.taps) >= 3:
                self.cfg["bpm"] = min(220.0, max(50.0, round(60000 * (len(self.taps) - 1) / (self.taps[-1] - self.taps[0]), 1)))
                self.save_soon()
            # Keep the count inside the bar, but put this tap exactly on a beat.
            ms = 60000 / self.cfg["bpm"]
            self.cfg["anchor"] = t - (self.tap_count - 1) * ms
        self.push()

    def downbeat(self, t):
        with self.lock:
            self.cfg["anchor"] = t
            m = self.music
            if self.hearing() and m.get("beat") and m.get("bpm"):
                # while the app follows the music, this is the "1" it keeps: the beat nearest to the press
                ms = 60000 / m["bpm"]
                self.bar_ref = (m["beatN"] + round((t - m["beat"]) / ms)) % 4
                self.bar_by = "you"
                log("Bar start set by hand")
        self.push()

    def base(self):
        """How lively the song is: from how full the music sounds when it is heard, otherwise from its tempo.
        0 worship, 1 warm, 2 hot, 3 fire."""
        if self.mode == "worship":
            return 0
        if self.hearing() and "fast" in self.music:
            e = self.music["fast"]
            return 1 if e < 0.3 else 2 if e < 0.6 else 3
        b = self.cfg["bpm"]
        return 0 if b < 88 else 1 if b < 108 else 2 if b < 124 else 3

    def level_for(self, count, section):
        """Energy for this slide: from the tempo, a lift on choruses, and more each time a slide comes back."""
        if self.cfg["energy"] != "auto":
            return int(self.cfg["energy"])
        base = self.base()
        lift = 1 if any(w in section.lower() for w in LIFT) else 0
        return min({0: 1, 1: 3}.get(base, 4), base + lift + (count >= 3) + (count >= 6))

    def style_for(self):
        if self.cfg["style"] != "auto":
            return self.cfg["style"]
        if self.song not in self.song_style:
            pool = STYLE_POOLS[self.base()]
            self.song_style = {self.song: pool[zlib.crc32(self.song.encode()) % len(pool)]}
        return self.song_style[self.song]

    # ------------------------------------------------ learning from the service
    def learn(self, text, secs):
        """Remembers how long a slide stayed up (and at what tempo), keeping the last six times."""
        key = " ".join(text.lower().split())
        got = self.learned.setdefault(key, [])
        got.append([round(secs, 1), round(self.cfg["bpm"], 1)])
        del got[:-6]
        while len(self.learned) > 3000:
            self.learned.pop(next(iter(self.learned)))
        if self._save_learned:
            self._save_learned.cancel()
        self._save_learned = threading.Timer(5.0, self.save_learned)
        self._save_learned.daemon = True
        self._save_learned.start()

    def save_learned(self):
        with self.lock:
            data = json.dumps(self.learned, ensure_ascii=False)
        try:
            with open(LEARNED, "w", encoding="utf-8") as f:
                f.write(data)
        except OSError as e:
            log("Could not save what was learned:", e)

    def hint_bar(self, now):
        """The operator changes the slide just before a new line, and lines mostly start on the 1:
        over many slide changes, the beat that follows them most often is taken as the bar start."""
        m = self.music
        if self.bar_by == "you" or self.cfg["tempo"] != "music" or not self.hearing() or not m.get("beat") or m.get("steady", 0) < 0.3:
            return
        n = m["beatN"] + (now * 1000 - m["beat"]) / (60000 / m["bpm"])
        self.slide_phases.append(math.ceil(n + 0.1) % 4)
        if len(self.slide_phases) >= 8:
            best = max(range(4), key=self.slide_phases.count)
            if self.slide_phases.count(best) >= 0.6 * len(self.slide_phases) and best != self.bar_ref:
                self.bar_ref, self.bar_by = best, "slides"
                log("Bar start learned from the slide changes")

    # how fast the words of a line are sung (syllables a second) and the breath after it (seconds), by mode
    SING = {"praise": (2.2, 0.4), "worship": (1.7, 0.9)}

    def lines_for(self, text, look):
        """Long slides, line by line: the total time of the slide, in bars (Praise, and Worship with a steady beat, so
        lines start on the "1") or in seconds (free-flowing Worship). The engine shares it out between the lines by
        their syllables, so a long line stays longer than a short one. The total comes from the syllables at a usual
        singing pace, corrected by how long the slide stayed up at earlier services."""
        if self.cfg["lines"] != "auto":
            return None
        words, lines, chars = self.words_of(text)
        if lines < 2 or (len(words) <= 12 and chars <= 72):
            return None
        rows = [ln for ln in (" ".join(re.sub(r"[(\[{][^)\]}]*[)\]}]?", " ", x).split()) for x in text.split("\n")) if ln]
        seen = self.learned.get(" ".join(text.lower().split())) or []
        mix = self.cfg["family"] == "mix"
        worship = self.mode == "worship"
        rate, breath = self.SING["worship" if worship else "praise"]
        secs = [min(9.0, max(2.2 if worship else 0.0, line_syllables(r) / rate + breath)) for r in rows]
        bars = not worship or (self.hearing() and self.music.get("steady", 0) >= 0.3 and self.cfg["tempo"] == "music")
        bar = 240 / max(40.0, float(self.cfg["bpm"]))
        if bars:
            est = sum(max(1, round(t / bar)) for t in secs)
            learned = sorted(s * b / 240 for s, b in seen)[len(seen) // 2] if seen else None
        else:
            est = sum(secs)
            learned = sorted(s for s, _ in seen)[len(seen) // 2] if seen else None
        total = est
        if learned:
            # the slide may have been sung twice, or held after its last line: keep the learned time near the syllables
            total = learned
            while total > 1.7 * est and total / 2 >= 0.6 * est:
                total /= 2
            total = min(max(total, 0.6 * est), 1.7 * est)
        if bars:
            total = max(len(rows), round(total))
        else:
            total = round(total, 2)
        if worship:
            wl = look or ("glowwin" if mix else "majesty")
        elif mix:
            order = [o for o in self.song_set_mix if o in ("party", "window", "speed", "karaoke")] + ["party", "window"]
            wl = order[len(self.looks) % len(order)]
        else:
            order = [o for o in self.song_set if o in ("slam", "drum", "jump", "stomp", "wave", "clap")] + ["slam", "drum", "jump", "wave"]
            wl = order[len(self.looks) % len(order)]
        return {"unit": "bars" if bars else "sec", "total": total, "every": round(total / max(1, len(rows)), 2), "look": wl,
                "learned": bool(seen)}

    def show(self, text, nxt="", ctx=None, real=True):
        """real: the slide came from ProPresenter (not the test box or the demo)."""
        with self.lock:
            now, ctx = time.time(), ctx or {}
            prev = self.slide
            # how long a slide stays up is learned from real services only: ProPresenter while the band is heard live,
            # never from the test box, the demo, or clicking through songs at home
            if prev.get("text") and self.slide_live and 1.5 < now - self.shown_at < 900:
                secs, lm = now - self.shown_at, prev.get("lines")
                if lm and lm.get("total"):
                    # line by line holds after its last line: time spent holding is not singing, so what is learned from
                    # such a slide may only grow a little (up to 30% more than its lines took)
                    took = float(lm["total"]) * (240 / max(40.0, float(self.cfg["bpm"])) if lm.get("unit") == "bars" else 1)
                    secs = min(secs, took * 1.3)
                self.learn(prev["text"], secs)
            if text and real:
                self.hint_bar(now)
            self.shown_at = now
            self.slide_live = real and self.cfg["music"] == "live" and bool(self.hearing())
            song = ctx.get("song") or ""
            new_song = False
            if song and song != self.song:
                self.song, self.seen, new_song = song, {}, True
            elif not song and now - self.last_show > 150:
                self.song_n += 1
                self.song, self.seen, new_song = f"song-{self.song_n}", {}, True
            if new_song or not self.song_set:
                # a new song: Praise or Worship, and its own small set of looks so each song looks planned
                self.mode, self.mode_sure = self.decide_mode()
                self.song_start, self.looks = now, []
                h = zlib.crc32(self.song.encode())
                pool = ["slam", "stomp", "shout", "clap", "giant", "stadium", "wave", "drum", "jump", "echo", "flip"]
                self.song_set = tuple(pool[(h + k * 3) % len(pool)] for k in range(5))
                wpool = ["majesty", "horizon", "rising", "stack", "holy"]
                self.song_set_w = tuple(wpool[(h // 7 + k) % len(wpool)] for k in range(4))
                mpool = ["party", "window", "speed", "karaoke", "giantname", "cutbar"]
                self.song_set_mix = tuple(mpool[(h + k * 2) % len(mpool)] for k in range(3))
                wmpool = ["glowwin", "majgold", "risefocus", "holymix"]
                self.song_set_mw = tuple(wmpool[(h // 5 + k) % len(wmpool)] for k in range(3))
                self.part_looks, self.hot = {}, False
            self.last_show = now
            key = " ".join(text.lower().split())
            count = self.seen.get(key, 0) + 1 if key else 0
            if key:
                self.seen[key] = count
            section = ctx.get("section") or ""
            look = self.look_for(text, section, count) if text else ""
            if look:
                self.looks = (self.looks + [look])[-12:]
            theme, themes = self.theme_for(section, count)
            self.slide = {"id": self.slide["id"] + 1, "text": text, "next": nxt or "", "song": ctx.get("name") or "",
                          "section": section, "count": count, "level": self.level_for(count, section), "style": self.style_for(),
                          "mode": self.mode, "look": look, "lines": self.lines_for(text, look) if text else None,
                          "theme": theme, "themes": themes, "part": self.part_of(section, count)}
            self.slide_at = now
            rec = LISTENER.recording if LISTENER else None
            if rec and text:   # the slides, next to the service recording, so the songs can be learned from it later
                try:
                    with open(rec[:-4] + ".slides.jsonl", "a", encoding="utf-8") as f:
                        f.write(json.dumps({"t": round(now, 3), "text": text, "song": self.slide["song"], "section": section,
                                            "mode": self.mode, "look": look}, ensure_ascii=False) + "\n")
                except OSError:
                    pass
        self.push()

    def snapshot(self):
        with self.lock:
            return json.dumps({"version": VERSION, "cfg": {**self.cfg, "holes": self.holes(), "loopTheme": self.loop_theme()}, "slide": self.slide, "demo": self.demo,
                               "pp": self.pp, "ndi": self.ndi, "rs": self.rs, "music": self.music, "mode": self.mode,
                               "rsd": self.rsd, "bar": self.bar_by}, ensure_ascii=False)

    def push(self):
        msg = self.snapshot()
        with self.lock:
            for q in self.clients:
                q.put(msg)

    def status(self, key, **kw):
        with self.lock:
            cur = getattr(self, key)
            if all(cur.get(k) == v for k, v in kw.items()):
                return
            cur.update(kw)
        self.push()


STATE = State()


# ---------------------------------------------------------------- NDI sender
class SendCreate(ctypes.Structure):
    _fields_ = [("name", ctypes.c_char_p), ("groups", ctypes.c_char_p),
                ("clock_video", ctypes.c_bool), ("clock_audio", ctypes.c_bool)]


class VideoFrame(ctypes.Structure):
    _fields_ = [("xres", ctypes.c_int), ("yres", ctypes.c_int), ("fourcc", ctypes.c_int),
                ("rate_n", ctypes.c_int), ("rate_d", ctypes.c_int), ("aspect", ctypes.c_float),
                ("format", ctypes.c_int), ("timecode", ctypes.c_int64), ("data", ctypes.c_void_p),
                ("stride", ctypes.c_int), ("metadata", ctypes.c_char_p), ("timestamp", ctypes.c_int64)]


RGBA = int.from_bytes(b"RGBA", "little")


def find_ndi():
    places = [os.environ.get(f"NDI_RUNTIME_DIR_V{v}", "") for v in (6, 5)]
    places += [r"C:\Program Files\NDI\NDI 6 Tools\Runtime", r"C:\Program Files\NDI\NDI 5 Tools\Runtime",
               r"C:\Program Files\NDI\NDI 6 Runtime\v6", r"C:\Program Files\Renewed Vision\ProPresenter"]
    for p in places:
        f = os.path.join(p, "Processing.NDI.Lib.x64.dll") if p else ""
        if f and os.path.isfile(f):
            return f
    return None


class NDI:
    def __init__(self, name):
        path = find_ndi()
        if not path:
            raise RuntimeError("NDI is not installed on this computer")
        self.lib = ctypes.WinDLL(path)
        self.lib.NDIlib_initialize.restype = ctypes.c_bool
        self.lib.NDIlib_send_create.argtypes = [ctypes.POINTER(SendCreate)]
        self.lib.NDIlib_send_create.restype = ctypes.c_void_p
        self.lib.NDIlib_send_send_video_async_v2.argtypes = [ctypes.c_void_p, ctypes.POINTER(VideoFrame)]
        self.lib.NDIlib_send_send_video_async_v2.restype = None
        self.lib.NDIlib_send_get_no_connections.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        self.lib.NDIlib_send_get_no_connections.restype = ctypes.c_int
        self.lib.NDIlib_send_destroy.argtypes = [ctypes.c_void_p]
        if not self.lib.NDIlib_initialize():
            raise RuntimeError("NDI could not start")
        self.inst = self.lib.NDIlib_send_create(ctypes.byref(SendCreate(name.encode(), None, False, False)))
        if not self.inst:
            raise RuntimeError("NDI could not create the source (is Praise Lyrics already running?)")
        self.lock = threading.Lock()
        self.pool, self.size, self.last, self.held = [], 0, 0, None
        self.open = {}
        self.times = []
        self.gaps = []
        self.last_busy = self.last_when = 0.0

    def take(self, size, n):
        """The buffer for frame n. All strips of a frame share one."""
        with self.lock:
            if size != self.size or n == 1 and 1 not in self.open:
                self.pool, self.open, self.size, self.last = [], {}, size, 0
            if n not in self.open:
                self.open[n] = [self.pool.pop() if self.pool else (ctypes.c_char * size)(), 0]
            return self.open[n][0]

    def finish(self, buf, w, h, n, parts, busy=True, when=0.0):
        with self.lock:
            entry = self.open.get(n)
            if not entry or entry[0] is not buf:
                return
            entry[1] += 1
            if entry[1] < parts:
                return
            del self.open[n]
            for k in [k for k in self.open if k < n - 8]:
                del self.open[k]
            done = buf
            if n > self.last:
                self.last = n
                frame = VideoFrame(w, h, RGBA, 60000, 1000, w / h, 1, 2 ** 63 - 1, ctypes.addressof(buf), w * 4, None, 0)
                # NDI reads this buffer until the next send, so only the one before it is free again.
                self.lib.NDIlib_send_send_video_async_v2(self.inst, ctypes.byref(frame))
                done, self.held = self.held, buf
                now = time.time()
                self.times = [t for t in self.times if now - t < 2] + [now]
                if busy and self.last_busy and now - self.last_busy < 1:
                    # frames that were due but never drawn, from the frame times on the 60-a-second grid
                    missed = round((when - self.last_when) * 0.06) - 1 if when and self.last_when else 0
                    self.gaps.append((now, now - self.last_busy, max(0, missed)))
                self.last_busy, self.last_when = (now, when) if busy else (0.0, 0.0)
            if done is not None and len(done) == self.size and len(self.pool) < 4:
                self.pool.append(done)

    def fps(self):
        now = time.time()
        with self.lock:
            return round(sum(now - t < 2 for t in self.times) / 2)

    def smoothness(self):
        """Skipped frames in the last minute, and the longest wait between frames in the last ten seconds (ms)."""
        now = time.time()
        with self.lock:
            self.gaps = [x for x in self.gaps if now - x[0] < 60]
            late = sum(x[2] for x in self.gaps)
            worst = max((x[1] for x in self.gaps if now - x[0] < 10), default=0)
        return late, round(worst * 1000)

    def viewers(self):
        return self.lib.NDIlib_send_get_no_connections(self.inst, 0)


NDI_OUT = None


def ndi_status():
    while True:
        if NDI_OUT:
            late, worst = NDI_OUT.smoothness()
            STATE.status("ndi", fps=NDI_OUT.fps(), viewers=NDI_OUT.viewers(), late=late, worst=worst)
        time.sleep(1)


def find_browser():
    roots = [os.environ.get("PROGRAMFILES", ""), os.environ.get("PROGRAMFILES(X86)", ""), os.environ.get("LOCALAPPDATA", "")]
    for tail in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe"):
        for r in roots:
            p = os.path.join(r, tail)
            if r and os.path.isfile(p):
                return p
    return None


class JobLimits(ctypes.Structure):
    _fields_ = [("process_time", ctypes.c_int64), ("job_time", ctypes.c_int64), ("flags", ctypes.c_uint32),
                ("min_set", ctypes.c_size_t), ("max_set", ctypes.c_size_t), ("active", ctypes.c_uint32),
                ("affinity", ctypes.c_size_t), ("priority", ctypes.c_uint32), ("scheduling", ctypes.c_uint32),
                ("io", ctypes.c_uint64 * 6), ("memory", ctypes.c_size_t * 4)]


def make_job():
    """A Windows job that closes the hidden Chrome whenever this program ends, however it ends."""
    k = ctypes.WinDLL("kernel32")
    k.CreateJobObjectW.restype = ctypes.c_void_p
    k.SetInformationJobObject.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
    k.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    k.QueryInformationJobObject.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p]
    job = k.CreateJobObjectW(None, None)
    limits = JobLimits(flags=0x2000 | 0x20, priority=0x8000)  # end with us, and keep Chrome above normal priority
    k.SetInformationJobObject(job, 9, ctypes.byref(limits), ctypes.sizeof(limits))

    def adopt(proc):
        k.AssignProcessToJobObject(job, int(proc._handle))

    def members():
        """Every process in the job: the browser and all the helpers it starts."""
        got = JobPids()
        ok = k.QueryInformationJobObject(job, 3, ctypes.byref(got), ctypes.sizeof(got), None)
        return list(got.ids[:got.listed]) if ok else []

    adopt.members = members
    return adopt


class JobPids(ctypes.Structure):
    _fields_ = [("assigned", ctypes.c_uint32), ("listed", ctypes.c_uint32), ("ids", ctypes.c_size_t * 512)]


class Throttle(ctypes.Structure):
    _fields_ = [("version", ctypes.c_uint32), ("control", ctypes.c_uint32), ("state", ctypes.c_uint32)]


def not_background(pids):
    """Windows 11 treats a program with no visible window as background work: it may run it on the slow
    efficiency cores and ignore its request for a precise clock, so frames come out uneven. This opts it out."""
    k = ctypes.WinDLL("kernel32")
    k.OpenProcess.restype = ctypes.c_void_p
    k.SetProcessInformation.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
    k.CloseHandle.argtypes = [ctypes.c_void_p]
    want = Throttle(1, 0x1 | 0x4, 0)  # full speed, and keep the precise clock: never throttled
    done = 0
    for pid in pids:
        h = k.OpenProcess(0x0200 | 0x1000, False, int(pid))  # set information, query limited information
        if h:
            done += bool(k.SetProcessInformation(h, 4, ctypes.byref(want), ctypes.sizeof(want)))
            k.CloseHandle(h)
    return done


def close_stale_renderers(profile):
    """Closes hidden Chromes an earlier copy left on our profile. A new Chrome on that profile would hand over to one of them and quit."""
    tag = os.path.basename(profile)
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='chrome.exe' or Name='msedge.exe'\" | "
          f"Where-Object {{ $_.CommandLine -like '*--user-data-dir=*{tag}*' -and $_.CommandLine -notlike '*--type=*' }} | ForEach-Object {{ $_.ProcessId }}")
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], capture_output=True, text=True,
                             timeout=30, creationflags=NO_WINDOW).stdout
    except (OSError, subprocess.SubprocessError):
        return
    pids = [p for p in out.split() if p.isdigit()]
    for pid in pids:
        subprocess.run(["taskkill", "/PID", pid, "/T", "/F"], creationflags=NO_WINDOW, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if pids:
        log("Closed a hidden drawing browser left over from an earlier start")
        time.sleep(1)


def run_renderer(stop):
    """Keeps a hidden Chrome running that draws the frames."""
    adopt = make_job()
    exe = find_browser()
    if not exe:
        STATE.status("ndi", ok=False, note="Chrome or Edge was not found")
        return
    profile = os.path.join(os.environ.get("LOCALAPPDATA", HERE), "PraiseLyrics", f"renderer-{PORT}")
    close_stale_renderers(profile)
    while not stop.is_set():
        gpu = STATE.cfg["gpu"]
        started = time.time()
        p = subprocess.Popen(
            [exe, "--headless=new", "--user-data-dir=" + profile, "--no-first-run", "--no-default-browser-check",
             *([] if gpu else ["--disable-gpu"]), "--disable-extensions", "--disable-sync", "--mute-audio", "--hide-scrollbars",
             "--disable-background-timer-throttling", "--disable-features=CalculateNativeWinOcclusion,IntensiveWakeUpThrottling", "--disable-renderer-backgrounding",
             "--disable-backgrounding-occluded-windows", "--window-size=640,360",
             f"http://127.0.0.1:{PORT}/output.html?ndi=1"],
            creationflags=NO_WINDOW, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        adopt(p)
        tick = 0
        while p.poll() is None and not stop.is_set() and STATE.cfg["gpu"] == gpu:
            if tick % 10 == 2:  # a second after it starts, then every five seconds for helpers it adds later
                not_background(adopt.members())
            tick += 1
            time.sleep(0.5)
        if p.poll() is None and not stop.is_set():
            log("Drawing on the", "graphics card" if STATE.cfg["gpu"] else "processor", "from now on")
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], creationflags=NO_WINDOW,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1)
            continue
        if stop.is_set():
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], creationflags=NO_WINDOW,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            log("Renderer stopped, starting it again")
            if time.time() - started < 10:
                close_stale_renderers(profile)
            time.sleep(2)


# ---------------------------------------------------------------- ProPresenter
def pp_get(host, port, path, timeout=2):
    c = http.client.HTTPConnection(host, port, timeout=timeout)
    try:
        c.request("GET", path, headers={"Accept": "application/json"})
        r = c.getresponse()
        body = r.read()
        return r.status, body
    finally:
        c.close()


def pp_check(host, port):
    try:
        status, body = pp_get(host, port, "/version", 1.5)
        return status == 200 and "api_version" in json.loads(body)
    except (OSError, ValueError, http.client.HTTPException):
        return False


def pp_find():
    """Finds the ProPresenter network port on this computer. Returns (running, port)."""
    run = lambda *a: subprocess.run(a, capture_output=True, text=True, creationflags=NO_WINDOW, errors="replace").stdout
    # The network port belongs to a helper ("ProPresenter Helper - Network.exe"), not to ProPresenter itself.
    found = re.findall(r'"(ProPresenter[^"]*)","([0-9]+)"', run("tasklist", "/FO", "CSV", "/NH", "/FI", "IMAGENAME eq ProPresenter*"))
    if not any(name == "ProPresenter.exe" for name, _ in found):
        return False, 0
    pids = {pid for _, pid in found}
    for line in run("netstat", "-ano", "-p", "TCP").splitlines():
        f = line.split()
        if len(f) == 5 and f[3] == "LISTENING" and f[4] in pids:
            port = int(f[1].rsplit(":", 1)[1])
            if not 5960 <= port <= 5999 and pp_check("127.0.0.1", port):
                return True, port
    return True, 0


def slide_text(obj):
    obj = obj.get("data", obj) if isinstance(obj, dict) else {}
    cur = obj.get("current") or {}
    return (cur.get("uuid") or "", cur.get("text") or "")


def next_text(obj):
    obj = obj.get("data", obj) if isinstance(obj, dict) else {}
    return (obj.get("next") or {}).get("text") or ""


def norm(t):
    return " ".join((t or "").split()).lower()


class Context:
    """Which song is on, and which section (Verse, Chorus, Bridge...) the slide belongs to."""

    def __init__(self):
        self.uuid, self.groups = None, []

    def get(self, host, port, text):
        try:
            status, body = pp_get(host, port, "/v1/presentation/slide_index", 0.4)
            info = (json.loads(body).get("presentation_index") or {}) if status == 200 else {}
            pid = info.get("presentation_id") or {}
            uuid = pid.get("uuid") or ""
            if not uuid:
                return None
            want = norm(text)
            if uuid != self.uuid or not any(t == want for _, t in self.groups):
                status, body = pp_get(host, port, "/v1/presentation/active", 0.8)
                pres = (json.loads(body).get("presentation") or {}) if status == 200 else {}
                self.uuid = uuid
                self.groups = [(g.get("name") or "", norm(sl.get("text"))) for g in pres.get("groups") or []
                               for sl in g.get("slides") or []]
            index, section = info.get("index"), ""
            if isinstance(index, int) and 0 <= index < len(self.groups) and self.groups[index][1] == want:
                section = self.groups[index][0]
            else:
                section = next((name for name, t in self.groups if t == want), "")
            return {"song": uuid, "name": pid.get("name") or "", "section": section}
        except (OSError, ValueError, AttributeError, TypeError, http.client.HTTPException):
            return None


CONTEXT = Context()


def json_stream(r):
    """The JSON objects of one of ProPresenter's chunked status streams, as they come."""
    decoder = json.JSONDecoder()
    buf = b""
    while True:
        chunk = r.read1(65536)
        if not chunk:
            raise OSError("ProPresenter closed the connection")
        buf += chunk
        while True:
            text = buf.lstrip()
            if not text:
                buf = b""
                break
            try:
                s = text.decode("utf-8")
                obj, end = decoder.raw_decode(s)
            except (UnicodeDecodeError, ValueError):
                buf = text
                break
            buf = s[end:].encode("utf-8")
            yield obj


class ProView:
    """What ProPresenter really puts out: the selected slide, but only while its slide layer is on. Clear Slide and
    Clear All take the layer off and leave the slide selected (its status does not change), so both are followed."""

    def __init__(self):
        self.lock = threading.RLock()
        self.cur, self.nxt, self.where = None, "", None   # the selected slide (uuid, text), the next one's text, host and port
        self.on = None        # the slide layer: None until ProPresenter has said (an older one never does: then it counts as on)
        self.given = None     # what the app was last given
        self.wait = None
        self.raw, self.raw_at, self.given_at = None, 0.0, 0.0   # ProPresenter's last report, when it last changed (or the
        # same slide was clicked again), and when the app was last given a slide

    def _timer(self, secs):
        if self.wait:
            self.wait.cancel()
        self.wait = threading.Timer(secs, self.later)
        self.wait.daemon = True
        self.wait.start()

    def slide(self, cur, nxt, host, port, raw=None, first=False):
        with self.lock:
            now = time.time()
            if raw is not None and raw == self.raw and not first:
                # ProPresenter sends every report twice, about 0.2 s apart, and nothing at all while nobody clicks: a
                # repeat well after the last click is the same slide clicked again, so it starts again (a long slide
                # goes line by line from its first line)
                if now - self.raw_at > 1.5 and self.on is not False and self.given == cur:
                    log("ProPresenter: the same slide again")
                    self.given, self.raw_at = None, now
            else:
                self.raw_at = now
            self.raw = raw
            self.cur, self.nxt, self.where = cur, nxt, (host, port)
            if self.on is None:
                self._timer(0.6)   # just connected: a moment for the layer report, so a cleared slide does not flash up
                return
            if self.wait:
                self.wait.cancel()
                self.wait = None
            self.apply()

    def layer(self, on):
        with self.lock:
            was, self.on = self.on, on
            if on == was:
                return
            if on and was is False:
                # clicking a slide after a clear turns the layer on and changes the slide at almost the same moment:
                # a short wait, so the slide that was cleared never flashes up before the new one
                self._timer(0.15)
                return
            if self.wait:
                self.wait.cancel()
                self.wait = None
            self.apply()

    def later(self):
        with self.lock:
            self.wait = None
            self.apply()

    def apply(self):
        if self.cur is None:
            return
        live = self.on is not False
        key = self.cur if live else ("", "")
        if key == self.given:
            return
        self.given, self.given_at = key, time.time()
        STATE.demo = False
        text = key[1]
        host, port = self.where
        STATE.show(text, self.nxt if live else "", CONTEXT.get(host, port, text) if text else None)


PROVIEW = ProView()


def follow_pp_layers():
    """Follows ProPresenter's layers (is the slide layer on?) on the port the slide follower found."""
    failing = False
    while True:
        where = PROVIEW.where
        if not where:
            time.sleep(0.5)
            continue
        conn = http.client.HTTPConnection(where[0], where[1], timeout=5)
        try:
            conn.request("GET", "/v1/status/layers?chunked=true", headers={"Accept": "application/json"})
            r = conn.getresponse()
            if r.status != 200:
                log("ProPresenter has no layer report (answered", r.status, "): a clear there will not clear the wall")
                PROVIEW.layer(True)
                time.sleep(30)
                continue
            conn.sock.settimeout(None)
            failing = False
            for obj in json_stream(r):
                d = obj.get("data", obj) if isinstance(obj, dict) else None
                if isinstance(d, dict) and isinstance(d.get("slide"), bool):
                    PROVIEW.layer(d["slide"])
        except (OSError, http.client.HTTPException) as e:
            if not failing:   # once, not every second while ProPresenter is closed
                log("ProPresenter layers:", e)
            failing = True
            time.sleep(2)
        finally:
            conn.close()


def follow_propresenter():
    threading.Thread(target=follow_pp_layers, daemon=True).start()
    while True:
        host, port = STATE.cfg["ppHost"], STATE.cfg["ppPort"]
        if host in ("127.0.0.1", "localhost") and not (port and pp_check(host, port)):
            running, found = pp_find()
            if not found:
                STATE.status("pp", ok=False, note="Turn on Network in ProPresenter preferences" if running else "ProPresenter is not open")
                time.sleep(3)
                continue
            port = found
        if not port:
            STATE.status("pp", ok=False, note="Enter the ProPresenter port")
            time.sleep(2)
            continue
        conn = http.client.HTTPConnection(host, port, timeout=5)
        try:
            conn.request("GET", "/v1/status/slide?chunked=true", headers={"Accept": "application/json"})
            r = conn.getresponse()
            if r.status != 200:
                raise OSError(f"ProPresenter answered {r.status}")
            conn.sock.settimeout(None)
            STATE.status("pp", ok=True, note=f"Connected on port {port}")
            log("Connected to ProPresenter on port", port)
            first = True
            for obj in json_stream(r):
                PROVIEW.slide(slide_text(obj), next_text(obj), host, port, json.dumps(obj, sort_keys=True), first)
                first = False
        except (OSError, http.client.HTTPException) as e:
            STATE.status("pp", ok=False, note="Connection lost, trying again")
            log("ProPresenter:", e)
            time.sleep(1)
        finally:
            conn.close()


def resolume_server():
    """Reads Resolume's web server setting: (switched on or None if unknown, port)."""
    try:
        buf = ctypes.create_unicode_buffer(260)
        ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)
        with open(os.path.join(buf.value, "Resolume Arena", "Preferences", "server.xml"), encoding="utf-8", errors="replace") as f:
            m = re.search(r'<ServerController[^>]*?enabled="(\d)"[^>]*?port="(\d+)"', f.read())
        if m:
            return m.group(1) == "1", int(m.group(2))
    except OSError:
        pass
    return None, 8080


def follow_resolume():
    """When asked, keeps the tempo the same as Resolume's, so it is tapped in one place only."""
    pid = None
    while True:
        if STATE.cfg["tempo"] != "resolume":
            pid = None
            STATE.status("rs", ok=False, note="Off")
            time.sleep(0.3)
            continue
        on, port = resolume_server()
        try:
            if pid is None:
                status, body = pp_get("127.0.0.1", port, "/api/v1/composition", 3)
                comp = json.loads(body)
                pid = (comp.get("tempocontroller") or comp.get("tempo_controller"))["tempo"]["id"]  # Resolume 7.23 writes "tempocontroller"
            status, body = pp_get("127.0.0.1", port, f"/api/v1/parameter/by-id/{pid}", 1)
            if status != 200:
                raise OSError(f"Resolume answered {status}")
            bpm = float(json.loads(body)["value"])
            while bpm > 180:
                bpm /= 2
            while bpm < 55:
                bpm *= 2
            bpm = round(bpm, 2)
            if abs(bpm - STATE.cfg["bpm"]) > 0.04:
                STATE.set({"bpm": bpm})
            STATE.status("rs", ok=True, note=f"Following Resolume, {bpm:g} BPM")
            time.sleep(0.5)
        except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException):
            pid = None
            STATE.status("rs", ok=False, note="Turn on Resolume's web server: Preferences, Webserver"
                         if on is False else "Resolume is not answering. Is it open?")
            time.sleep(2)


def find_recording(name):
    """The full path of a rehearsal recording chosen by its file name, or None."""
    for d in RECORDINGS:
        p = os.path.join(d, os.path.basename(name or ""))
        if name and os.path.isfile(p):
            return p
    return None


LISTENER = None


def follow_music():
    """Keeps the listener on the sound chosen on the control page: off, the live input, or a rehearsal recording."""
    global LISTENER
    listener = LISTENER = music.Listener(STATE.music_update)
    while True:
        c = STATE.cfg
        if c["music"] == "live":
            listener.use("live", c["musicDevice"], True, SERVICES if c["record"] else None)
        elif c["music"] == "rehearsal":
            path = find_recording(c["musicFile"])
            if path:
                listener.use("rehearsal", path, c["musicSound"])
            else:
                listener.use("off")
                if STATE.music.get("note") != "Choose a recording to rehearse with":
                    STATE.music_update({"ok": False, "on": False, "note": "Choose a recording to rehearse with"})
        else:
            listener.use("off")
        time.sleep(0.3)


_RS_PORT = [8080, 0.0]


def rs_port():
    """Resolume's web port, read from its preferences at most every five seconds."""
    if os.environ.get("PRAISE_RS_PORT"):   # test copies can talk to a pretend Resolume
        return int(os.environ["PRAISE_RS_PORT"])
    if time.time() - _RS_PORT[1] > 5:
        _RS_PORT[:] = [resolume_server()[1], time.time()]
    return _RS_PORT[0]


def director_state():
    """What the Resolume director needs to know, many times a second."""
    with STATE.lock:
        return {"cfg": dict(STATE.cfg), "holes": STATE.holes(), "lettersOnly": STATE.letters_only(), "mode": STATE.mode, "song": STATE.song, "slide": dict(STATE.slide),
                "slide_at": STATE.slide_at, "shown_at": STATE.shown_at, "music": dict(STATE.music), "port": rs_port(),
                "cmd": dict(STATE.rs_cmd), "folder": BACKGROUNDS}


DIRECTOR = None


def run_director():
    global DIRECTOR
    DIRECTOR = resolume.Director(director_state, lambda ok, note, bg=False, clip="", **kw: STATE.status("rsd", ok=ok, note=note, bg=bool(bg), clip=clip or "", **kw))


def run_demo():
    i = 0
    while True:
        if STATE.demo:
            STATE.show(DEMO[i % len(DEMO)], real=False)
            i += 1
            words = len(DEMO[(i - 1) % len(DEMO)].split())
            beats = 8 if words <= 4 else 16
            end = time.time() + beats * 60 / STATE.cfg["bpm"]
            while STATE.demo and time.time() < end:
                time.sleep(0.05)
        else:
            i = 0
            time.sleep(0.1)


# ---------------------------------------------------------------- web server
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".jpg": "image/jpeg"}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True

    def log_message(self, *a):
        pass

    def reply(self, code, body=b"", ctype="application/json"):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        ok = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
        origin = self.headers.get("Origin")
        return self.headers.get("Host") in ok and (origin is None or urlparse(origin).netloc in ok)

    def do_GET(self):
        if not self.local():
            return self.reply(403)
        path = urlparse(self.path).path
        if path == "/events":
            return self.events()
        if path == "/api/version":
            return self.reply(200, json.dumps({"version": VERSION}))
        if path == "/api/music/devices":
            return self.reply(200, json.dumps({"devices": [{"id": i, "name": n} for i, n in music.devices()]}, ensure_ascii=False))
        if path == "/api/music/files":
            return self.reply(200, json.dumps({"files": [n for n, _ in music.recordings(RECORDINGS)]}, ensure_ascii=False))
        name = "control.html" if path == "/" else os.path.basename(path)
        full = os.path.join(WEB, name)
        ext = os.path.splitext(name)[1]
        if ext not in TYPES or not os.path.isfile(full):
            return self.reply(404)
        with open(full, "rb") as f:
            self.reply(200, f.read(), TYPES[ext])

    def events(self):
        q = queue.Queue()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        with STATE.lock:
            STATE.clients.append(q)
        q.put(STATE.snapshot())
        try:
            while True:
                try:
                    msg = q.get(timeout=5)
                    while not q.empty():
                        msg = q.get_nowait()
                    self.wfile.write(f"data: {msg}\n\n".encode())
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")
                self.wfile.flush()
        except OSError:
            pass
        finally:
            with STATE.lock:
                STATE.clients.remove(q)

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        url = urlparse(self.path)
        if not self.local():
            self.close_connection = True
            return self.reply(403)
        if url.path == "/frame":
            return self.frame(size, parse_qs(url.query))
        if size > 65536:
            self.close_connection = True
            return self.reply(413)
        try:
            data = json.loads(self.rfile.read(size) or b"{}")
            now = int(time.time() * 1000)
            t = data.get("t", now) if abs(data.get("t", now) - now) < 5000 else now
            if url.path == "/api/set":
                STATE.set(data)
            elif url.path == "/api/tap":
                STATE.tap(t)
            elif url.path == "/api/downbeat":
                STATE.downbeat(t)
            elif url.path == "/api/text":
                STATE.demo = False
                STATE.show(str(data.get("text", ""))[:2000], str(data.get("next", ""))[:2000], real=False)
            elif url.path == "/api/demo":
                STATE.demo = bool(data.get("on"))
                if not STATE.demo:
                    STATE.show("", real=False)
            elif url.path == "/api/resolume/cmd":
                if data.get("do") not in ("manual", "skip"):
                    return self.reply(400)
                STATE.rs_command(data["do"])
            elif url.path == "/api/resolume/setup":
                try:
                    note = resolume.setup(rs_port(), BACKGROUNDS, STATE.cfg["width"], STATE.cfg["height"])
                    log("Resolume:", note)
                    STATE.status("rsd", ok=True, note=note)
                    return self.reply(200, json.dumps({"ok": True, "note": note}))
                except (OSError, KeyError, IndexError, http.client.HTTPException) as e:
                    note = f"Could not set up Resolume: {e}"
                    STATE.status("rsd", ok=False, note=note)
                    return self.reply(200, json.dumps({"ok": False, "note": note}))
            else:
                return self.reply(404)
        except (ValueError, TypeError, AttributeError):
            return self.reply(400)
        self.reply(200, "{}")

    def frame(self, size, qs):
        """One strip of a frame, cut down to the box that has lettering in it."""
        keys = ("w", "h", "n", "parts", "top", "rows", "x", "y", "cw", "ch")
        busy = qs.get("b", ["1"])[0] != "0"
        try:
            when = float(qs.get("t", ["0"])[0])
        except ValueError:
            when = 0.0
        try:
            w, h, n, parts, top, rows, x, y, cw, ch = (int(qs[k][0]) for k in keys)
            ok = (NDI_OUT and 0 < w <= 4096 and 0 < h <= 2160 and 0 < parts <= 8 and top >= 0 and rows > 0
                  and top + rows <= h and min(x, y, cw, ch) >= 0 and x + cw <= w and y + ch <= rows and size == cw * ch * 4)
        except (KeyError, ValueError):
            ok = False
        if not ok:
            self.close_connection = True
            return self.reply(409)
        buf = NDI_OUT.take(w * h * 4, n)
        if x == 0 and cw == w:
            # Whole rows: read them straight into the picture, and clear only the rows of the strip left empty.
            base, line = ctypes.addressof(buf), w * 4
            if y:
                ctypes.memset(base + top * line, 0, y * line)
            if rows - y - ch:
                ctypes.memset(base + (top + y + ch) * line, 0, (rows - y - ch) * line)
            out, got = memoryview(buf).cast("B"), 0
            dest = out[(top + y) * line:(top + y) * line + size]
            while got < size:
                k = self.rfile.readinto(dest[got:])
                if not k:
                    dest.release(); out.release()
                    self.close_connection = True
                    return
                got += k
            dest.release(); out.release()
            NDI_OUT.finish(buf, w, h, n, parts, busy, when)
            return self.reply(204)
        data = bytearray(size)
        got, view = 0, memoryview(data)
        while got < size:
            k = self.rfile.readinto(view[got:])
            if not k:
                self.close_connection = True
                return
            got += k
        ctypes.memset(ctypes.addressof(buf) + top * w * 4, 0, rows * w * 4)
        out, line = memoryview(buf).cast("B"), cw * 4
        at = ((top + y) * w + x) * 4
        for src in range(0, size, line or 1):
            out[at:at + line] = view[src:src + line]
            at += w * 4
        out.release()
        NDI_OUT.finish(buf, w, h, n, parts, busy, when)
        self.reply(204)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False  # on Windows this would let a second copy share the port
    request_queue_size = 32

    def server_bind(self):
        # Room for a whole frame, so big frames arrive in few pieces.
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8 << 20)
        super().server_bind()

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], OSError):
            super().handle_error(request, client_address)


def port_owners(port):
    """Programs other than us that listen on the port."""
    try:
        out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, timeout=15, creationflags=NO_WINDOW).stdout
    except (OSError, subprocess.SubprocessError):
        return set()
    pids = set()
    for line in out.splitlines():
        p = line.split()
        if len(p) >= 5 and p[1].endswith(f":{port}") and p[2] in ("0.0.0.0:0", "[::]:0") and p[4].isdigit():
            pids.add(int(p[4]))
    pids.discard(os.getpid())
    return pids


def is_python(pid):
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], capture_output=True, text=True,
                             timeout=15, creationflags=NO_WINDOW).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return "python" in out.lower()


def running_version():
    try:
        status, body = pp_get("127.0.0.1", PORT, "/api/version", 2)
        return json.loads(body).get("version") if status == 200 else None
    except (OSError, ValueError, AttributeError, http.client.HTTPException):
        return None


def open_port():
    """Our web port. If another copy already has it, the same version keeps running (so a show never blinks) and its
    control panel opens. An older version is closed, because two copies side by side split the buttons between them."""
    for _ in range(8):
        try:
            return Server(("127.0.0.1", PORT), Handler)
        except OSError:
            pass
        if running_version() == VERSION:
            log("Praise Lyrics is already running. Opening its control panel.")
            if "--no-open" not in sys.argv:
                webbrowser.open(f"http://localhost:{PORT}/")
            return False
        old = [p for p in port_owners(PORT) if is_python(p)]
        if old:
            log("An older Praise Lyrics is still running. Closing it so this version can start.")
            for pid in old:
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], creationflags=NO_WINDOW,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.5)
    log(f"Port {PORT} is still taken by another program, so Praise Lyrics cannot start.")
    return None


def main():
    global NDI_OUT
    server = open_port()
    if server is False:
        return 0
    if server is None:
        return 1
    not_background([os.getpid()])  # this program too, in case its window is minimised
    stop = threading.Event()
    if "--no-ndi" in sys.argv:
        STATE.status("ndi", ok=False, note="NDI is switched off")
    else:
        try:
            NDI_OUT = NDI(NDI_NAME)
            STATE.status("ndi", ok=True, note=NDI_NAME)
        except (RuntimeError, OSError) as e:
            STATE.status("ndi", ok=False, note=str(e))
            log("NDI:", e)
    jobs = [follow_propresenter, run_demo, ndi_status, follow_resolume, follow_music, run_director]
    if "--no-propresenter" in sys.argv:
        jobs.remove(follow_propresenter)
    for job in jobs:
        threading.Thread(target=job, daemon=True).start()
    renderer = threading.Thread(target=run_renderer, args=(stop,), daemon=True)
    if NDI_OUT:
        renderer.start()
    log(f"Praise Lyrics is running. Control panel: http://localhost:{PORT}/")
    if "--no-open" not in sys.argv:
        threading.Timer(0.8, webbrowser.open, (f"http://localhost:{PORT}/",)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    stop.set()
    if NDI_OUT:
        renderer.join(5)
    STATE.save()


if __name__ == "__main__":
    sys.exit(main())
