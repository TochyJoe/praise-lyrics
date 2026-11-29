"""3.11 test, nothing touches the real Resolume, ProPresenter or the wall:
a pretend Resolume (web API) made from a saved copy of the real composition (comp-3.10.json, read once), with both
decks, live clip positions and the layer group's opacity; the TEST copy's director (dev-3.11) drives it while this
script presses the control page's buttons (sections, Manual, Skip intro) and changes things in "Resolume" by hand.

    python preview/test_3_11.py
The intro clips are dummy files here and are made short: logo 2 s, hype 3 s."""
import copy
import json
import os
import re
import shutil
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.join(os.environ["LOCALAPPDATA"], "PraiseLyrics", "dev-3.11")
sys.path.insert(0, DEV)
import resolume  # noqa: E402  (the test copy's)

PORT = 8093
BG = os.path.join(os.environ.get("TEMP", HERE), "praise-3.11-test-bgs")
LOGO_S, HYPE_S = 2.0, 3.0

# ------------------------------------------------------------------ the pretend Resolume
COMP = json.load(open(os.path.join(HERE, "resolume-composition-3.10.json"), encoding="utf-8"))
_by = {L["id"]: L for L in COMP["layers"]}
for g in COMP["layergroups"]:
    g["layers"] = [_by[L["id"]] for L in g["layers"]]
NEXT = [9_000_000_000]
LOCK = threading.RLock()
LOG = []
T0 = [time.time()]


def nid():
    NEXT[0] += 1
    return NEXT[0]


def renumber(o):
    if isinstance(o, dict):
        if "id" in o:
            o["id"] = nid()
        for v in o.values():
            renumber(v)
    elif isinstance(o, list):
        for v in o:
            renumber(v)
    return o


MANUAL_ID, PW_ID = COMP["decks"][0]["id"], COMP["decks"][1]["id"]
GROUP_LAYERS = [L["id"] for L in COMP["layergroups"][0]["layers"]]
NAME = {L["id"]: L["name"]["value"] for L in COMP["layers"]}
EMPTY = copy.deepcopy(COMP["layergroups"][0]["layers"][0]["clips"][0])
FULL = copy.deepcopy(next(c for L in COMP["layers"] for c in L["clips"] if c["connected"]["value"] != "Empty" and c.get("transport")))
FULL["video"]["effects"] = []


def empty():
    return renumber(copy.deepcopy(EMPTY))


def make_clip(name, path, ms, cid=None, audio=False):
    c = renumber(copy.deepcopy(FULL))
    if cid:
        c["id"] = cid
    c["name"]["value"] = name
    c["connected"]["value"] = "Disconnected"
    c["video"]["fileinfo"] = {"path": path, "exists": True, "duration": "", "duration_ms": float(ms)}
    c["transport"]["position"].update(max=float(ms), value=0.0)
    c["transport"]["controls"]["playmode"]["value"] = "Loop"
    c["transporttype"]["value"] = "Timeline"
    c["audio"] = {"volume": {"id": nid(), "valuetype": "ParamRange", "min": -192.0, "max": 12.0, "value": 0.0}} if audio else None
    return c


COLS = 8
DECK = {MANUAL_ID: {L["id"]: L["clips"] for L in COMP["layers"]}, PW_ID: {}}
for L in COMP["layers"]:
    DECK[PW_ID][L["id"]] = [empty() for _ in range(COLS)]
pw = DECK[PW_ID]
base, wor, pra, lyr = GROUP_LAYERS
pw[base][0] = make_clip("Black", r"C:\bg\Wall base - black.png", 1000)
pw[wor][0] = make_clip("Adire", r"C:\bg\Adire.mov", 16000)
pw[wor][1] = make_clip("Gele", r"C:\bg\Gele.mov", 16000)
pw[pra][0] = make_clip("Gangan", r"C:\bg\Gangan.mov", 8000)
pw[pra][1] = make_clip("Akwete", r"C:\bg\Akwete.mov", 8000)
pw[lyr][0] = make_clip("Lyrics", "", 0)
PLAY = {}      # layer id -> (clip, start time)
INDEX = {}
GROUP_OP = COMP["layergroups"][0]["video"]["opacity"]["id"]
PRAISE_L = _by[pra]
PRAISE_OP = PRAISE_L["video"]["opacity"]["id"]
PRAISE_TR = PRAISE_L["transition"]["duration"]["id"]
PRAISE_VOL = PRAISE_L["audio"]["volume"]["id"]
PRAISE_VOL0 = PRAISE_L["audio"]["volume"]["value"]


def selected():
    return next(d["id"] for d in COMP["decks"] if d["selected"]["value"])


def show_deck():
    sel = selected()
    for L in COMP["layers"]:
        L["clips"] = DECK[sel][L["id"]]


def index(o):
    if isinstance(o, dict):
        if "id" in o and "value" in o:
            INDEX[o["id"]] = o
        for v in o.values():
            index(v)
    elif isinstance(o, list):
        for v in o:
            index(v)


def rebuild():
    INDEX.clear()
    index(COMP)
    index(DECK)


def all_clips():
    for d, layers in DECK.items():
        for lid, cl in layers.items():
            for c in cl:
                yield d, lid, c


def now():
    return round(time.time() - T0[0], 3)


def log(kind, *a):
    LOG.append((now(), kind) + a)


def label(pid):
    if pid == GROUP_OP:
        return "group"
    if pid == PRAISE_OP:
        return "praise-op"
    if pid == PRAISE_TR:
        return "praise-trans"
    if pid == PRAISE_VOL:
        return "praise-vol"
    for d, lid, c in all_clips():
        g = lambda *ks: (lambda o: o if isinstance(o, dict) else {})(__import__("functools").reduce(lambda o, k: (o or {}).get(k) if isinstance(o, dict) else None, ks, c))
        for k, p in (("playmode", g("transport", "controls", "playmode")), ("transporttype", g("transporttype")),
                     ("beatsnap", g("beatsnap")), ("volume", g("audio", "volume")), ("name", g("name")),
                     ("opacity", g("video", "opacity")), ("resize", g("video", "resize"))):
            if p.get("id") == pid:
                return f"{c['name']['value']}/{k}"
    return None


show_deck()
rebuild()
for d in COMP["decks"]:
    d["selected"]["value"] = d["id"] == PW_ID
show_deck()


def position(lid, c):
    p = c["transport"]["position"]
    if lid in PLAY and PLAY[lid][0] is c:
        ms = (time.time() - PLAY[lid][1]) * 1000
        top = p["max"] or 1
        p["value"] = min(ms, top) if c["transport"]["controls"]["playmode"]["value"] != "Loop" else ms % top
    return c


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def send(self, code, obj=None):
        body = b"" if obj is None else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def do_GET(self):
        p = self.path.split("?")[0]
        with LOCK:
            show_deck()
            if p == "/api/v1/composition":
                return self.send(200, COMP)
            if p == "/api/v1/sources":
                return self.send(200, {"video": []})
            m = re.match(r"/api/v1/composition/decks/by-id/(\d+)$", p)
            if m:
                return self.send(200, next(d for d in COMP["decks"] if d["id"] == int(m.group(1))))
            m = re.match(r"/api/v1/composition/clips/by-id/(\d+)$", p)
            if m:
                d, lid, c = next(x for x in all_clips() if x[2]["id"] == int(m.group(1)))
                return self.send(200, position(lid, c))
        self.send(404)

    def do_PUT(self):
        b = json.loads(self.body() or b"{}")
        m = re.match(r"/api/v1/parameter/by-id/(\d+)$", self.path)
        with LOCK:
            if m and int(m.group(1)) in INDEX:
                pid = int(m.group(1))
                INDEX[pid]["value"] = b.get("value")
                lab = label(pid)
                if lab:
                    log("set", lab, b.get("value"))
                return self.send(204)
        self.send(404)

    def do_POST(self):
        b = self.body().decode()
        p = self.path
        with LOCK:
            show_deck()
            m = re.match(r"/api/v1/composition/decks/by-id/(\d+)/select$", p)
            if m:
                for d in COMP["decks"]:
                    d["selected"]["value"] = d["id"] == int(m.group(1))
                log("select", "Manual" if int(m.group(1)) == MANUAL_ID else "P&W")
                show_deck()
                return self.send(204)
            m = re.match(r"/api/v1/composition/clips/by-id/(\d+)/(connect|open|effects/video/add)$", p)
            if m:
                cid = int(m.group(1))
                d, lid, c = next(x for x in all_clips() if x[2]["id"] == cid)
                if m.group(2) == "connect":
                    for c2 in DECK[d][lid]:
                        if c2["connected"]["value"] != "Empty":
                            c2["connected"]["value"] = "Connected" if c2 is c else "Disconnected"
                    PLAY[lid] = (c, time.time())
                    c["transport"]["position"]["value"] = 0.0
                    log("connect", NAME[lid], c["name"]["value"], _by[lid]["transition"]["duration"]["value"])
                elif m.group(2) == "open":
                    path = urllib.parse.unquote(b.replace("file:///", "")).replace("/", "\\")
                    base_name = os.path.basename(path).rsplit(".", 1)[0]
                    ms = (LOGO_S if "logo" in base_name.lower() else HYPE_S) * 1000
                    new = make_clip(base_name, path, ms, cid=cid, audio=True)
                    DECK[d][lid][DECK[d][lid].index(c)] = new
                    rebuild()
                    log("open", NAME[lid], base_name)
                else:
                    name = b.rsplit("/", 1)[-1].replace("%20", "").replace(" ", "").replace("Bright.Contrast", "BrightnessContrast")
                    e = {"id": nid(), "name": name, "bypassed": {"id": nid(), "value": False, "valuetype": "ParamBoolean"},
                         "params": {k: {"id": nid(), "value": 0.0} for k in ("Opacity", "Brightness", "Contrast", "Exposure", "Scale",
                                                                               "Hue Rotate", "Saturation", "R", "G", "B", "Distance",
                                                                               "Black To", "White To")}}
                    c["video"].setdefault("effects", []).append(e)
                    rebuild()
                    log("addfx", c["name"]["value"], name)
                return self.send(204)
            m = re.match(r"/api/v1/composition/layers/by-id/(\d+)/clear$", p)
            if m:
                lid = int(m.group(1))
                for d in DECK:   # a layer is emptied whatever deck is showing
                    for c in DECK[d][lid]:
                        if c["connected"]["value"] == "Connected":
                            c["connected"]["value"] = "Disconnected"
                PLAY.pop(lid, None)
                log("clear", NAME[lid])
                return self.send(204)
            if p == "/api/v1/composition/columns/add":
                for lid in DECK[selected()]:
                    DECK[selected()][lid].append(empty())
                rebuild()
                log("column")
                return self.send(204)
        self.send(404)


def by_hand_select(which):
    """Clicking a deck tab in Resolume itself (not through the web API)."""
    with LOCK:
        for d in COMP["decks"]:
            d["selected"]["value"] = d["id"] == (MANUAL_ID if which == "Manual" else PW_ID)
        show_deck()
        log("BY HAND", which)


# ------------------------------------------------------------------ the app's side
cfg = {"resolume": "auto", "rsFx": True, "rsStrobe": False, "music": "off", "tempo": "tap", "bpm": 120.0,
       "anchor": int(time.time() * 1000), "pattern": "auto", "dimWall": True, "letterLight": 0.45, "mode": "worship",
       "intros": True, "introSound": False}
S = {"slide": {"text": "", "look": "", "part": 0, "count": 0}, "slide_at": 0.0, "shown_at": 0.0, "cmd": {"seq": 0}}
NOTES = []


def read():
    with LOCK:
        mode = "worship" if cfg["mode"] in ("call", "worship") else "praise"
        return {"cfg": dict(cfg), "holes": False, "lettersOnly": False, "mode": mode, "song": "Test song",
                "slide": dict(S["slide"]), "slide_at": S["slide_at"], "shown_at": S["shown_at"], "music": {"ok": False},
                "port": PORT, "cmd": dict(S["cmd"]), "folder": BG}


def report(ok, note, bg=False, clip="", **kw):
    item = (note, kw.get("deck"), kw.get("intro"))
    if not NOTES or NOTES[-1][1:] != item:
        NOTES.append((now(),) + item)


def press(mode):
    with LOCK:
        changed = mode != cfg["mode"]
        cfg["mode"] = mode
        S["cmd"] = {"seq": S["cmd"]["seq"] + 1, "do": "section", "mode": mode, "changed": changed}
        log("PRESS", mode, changed)


def button(do):
    with LOCK:
        S["cmd"] = {"seq": S["cmd"]["seq"] + 1, "do": do}
        log("PRESS", do)


def slide(text):
    with LOCK:
        t = time.time()
        S["slide"] = {"text": text, "look": "", "part": 0, "count": 1}
        S["slide_at"] = S["shown_at"] = t
        log("SLIDE", text)


# ------------------------------------------------------------------ checks
FAILS, PASSES = [], []


def check(ok, what):
    (PASSES if ok else FAILS).append(what)
    print(("  ok    " if ok else "  FAIL  ") + what, flush=True)


def since(t):
    return [e for e in LOG if e[0] >= t]


def connects(t, layer="Praise"):
    return [e for e in since(t) if e[1] == "connect" and e[2] == layer]


def sets(t, what):
    return [e for e in since(t) if e[1] == "set" and e[2] == what]


def wait(s):
    time.sleep(s)


def mark():
    return now()


def intro_files(logo=True, hype=True):
    d = os.path.join(BG, "Intros")
    os.makedirs(d, exist_ok=True)
    for name, want in (("DC Angels logo.mp4", logo), ("Praise hype.mp4", hype)):
        f = os.path.join(d, name)
        if want and not os.path.exists(f):
            open(f, "wb").write(b"dummy")
        if not want and os.path.exists(f):
            os.remove(f)


def main():
    shutil.rmtree(BG, ignore_errors=True)
    intro_files()
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    T0[0] = time.time()
    resolume.Director(read, report)

    print("1. takeover with empty layers (P&W deck already selected): loads the intros, fades in over 2 s")
    wait(4.5)
    opened = [e[3] for e in LOG if e[1] == "open"]
    check(sorted(opened) == ["DC Angels logo", "Praise hype"], f"both intro clips loaded into the Praise layer: {opened}")
    st = {e[2]: e[3] for e in LOG if e[1] == "set" and "/" in e[2] and e[2].split("/")[0] in ("Intro: DC Angels logo", "Intro: Praise hype")}
    check(st.get("Intro: DC Angels logo/playmode") == "Play Once & Hold" and st.get("Intro: Praise hype/playmode") == "Play Once & Hold", "intros set to Play Once & Hold")
    check(st.get("Intro: DC Angels logo/transporttype") == "Timeline" and st.get("Intro: DC Angels logo/beatsnap") == "None", "intros at their own speed, no beat snap")
    check(st.get("Intro: DC Angels logo/volume") == -192.0 and st.get("Intro: Praise hype/volume") == -192.0, "intros silent")
    check(st.get("Intro: DC Angels logo/resize") == "Fit" and st.get("Intro: Praise hype/resize") == "Fit", "intros sized to fit the wall")
    check(not [e for e in LOG if e[1] == "addfx" and e[2].startswith("Intro:")], "no band effects added to the intro clips")
    g = sets(0, "group")
    check(g and g[0][3] == 0.0 and g[-1][3] == 1.0 and 1.7 < g[-1][0] - g[0][0] < 2.4, f"fade in 0 -> 1 over {g[-1][0] - g[0][0]:.2f} s" if g else "fade in")
    first_base = next((e for e in LOG if e[1] == "connect" and e[2] == "Wall base"), None)
    check(first_base and g and first_base[0] >= g[0][0], "the group was at 0 before the black base came on (no cut)")

    print("2. Worship -> Praise: logo once, hype once, Praise background, each on the last frame")
    t = mark()
    press("praise")
    wait(LOGO_S + HYPE_S + 1.5)
    c = connects(t)
    names = [e[3] for e in c]
    check(names[:3] == ["Intro: DC Angels logo", "Intro: Praise hype", "Gangan"] or names[:3] == ["Intro: DC Angels logo", "Intro: Praise hype", "Akwete"],
          f"order: {names}")
    if len(c) >= 3:
        d1, d2 = c[1][0] - c[0][0] - LOGO_S, c[2][0] - c[1][0] - HYPE_S
        check(abs(d1) < 0.08 and abs(d2) < 0.08, f"hand-offs on the last frame: logo->hype {d1 * 1000:+.0f} ms, hype->background {d2 * 1000:+.0f} ms")
        check(c[0][4] == 0.5 and c[1][4] == 0.0 and c[2][4] == 0.0, f"logo blends in (0.5 s), then cuts: transitions {[e[4] for e in c[:3]]}")
        tb = sets(c[2][0], "praise-trans")
        check(tb and tb[-1][3] == 1.5 and tb[-1][0] - c[2][0] >= 0.25, "the Praise layer gets its 1.5 s crossfade back afterwards")
    po = sets(t, "praise-op")
    check(all(e[3] == 1.0 for e in po), "the Praise layer stayed fully up (no dip)")
    check(any(n[3] == "DC Angels logo" for n in NOTES) and any(n[3] == "Praise hype" for n in NOTES), "the control page was told which intro is playing")

    print("3. Praise pressed again: nothing replays")
    t = mark()
    press("praise")
    wait(1.5)
    check(not [e for e in connects(t) if e[3].startswith("Intro:")], "no intro on the same section")

    print("4. Praise -> Worship: logo once over the Worship background, then a cut to it")
    t = mark()
    press("worship")
    wait(LOGO_S + 1.2)
    c = connects(t)
    check(c and c[0][3] == "Intro: DC Angels logo", f"logo first: {[e[3] for e in c]}")
    wc = connects(t, "Worship")
    check(bool(wc) and wc[0][0] < t + 0.5, "the Worship background starts underneath at once")
    cl = [e for e in since(t) if e[1] == "clear" and e[2] == "Worship"]
    check(not cl, "the Worship layer is never cleared under the intro")
    po = sets(t, "praise-op")
    zero = next((e for e in po if e[3] == 0.0), None)
    if c and zero:
        check(abs(zero[0] - c[0][0] - LOGO_S) < 0.08, f"Praise layer off on the logo's last frame ({(zero[0] - c[0][0] - LOGO_S) * 1000:+.0f} ms)")
    else:
        check(False, "Praise layer off at the end of the logo")
    pc = [e for e in since(t) if e[1] == "clear" and e[2] == "Praise"]
    check(bool(pc) and zero and pc[0][0] >= zero[0], "then the Praise layer is emptied, unseen")

    print("5. Skip intro during the hype: the Praise background takes over over half a second")
    t = mark()
    press("praise")
    wait(LOGO_S + 0.8)
    t_skip = mark()
    button("skip")
    wait(1.2)
    c = connects(t_skip)
    check(c and c[0][3] in ("Gangan", "Akwete") and c[0][4] == 0.5 and c[0][0] - t_skip < 0.2, f"skip: {[(e[3], e[4], round(e[0] - t_skip, 2)) for e in c]}")

    print("6. a lyric slide comes up during the logo (Worship): the intro gives way at once")
    t = mark()
    press("worship")
    wait(0.8)
    ts = mark()
    slide("HALLELUJAH")
    wait(1.2)
    po = sets(ts, "praise-op")
    check(po and po[0][0] - ts < 0.15 and po[-1][3] == 0.0 and 0.35 < po[-1][0] - po[0][0] < 0.7, f"Praise layer fades off in {po[-1][0] - po[0][0]:.2f} s" if po else "fade off")
    check(any(e[1] == "clear" and e[2] == "Praise" for e in since(ts)), "then emptied")

    print("7. a missing logo file: Call to Worship goes straight to its background; Praise plays the hype only")
    intro_files(logo=False)
    t = mark()
    press("call")
    wait(1.0)
    check(not [e for e in connects(t) if e[3].startswith("Intro:")], "Call to Worship: no intro (its only clip is missing)")
    t = mark()
    press("praise")
    wait(HYPE_S + 1.0)
    c = connects(t)
    check([e[3] for e in c][:1] == ["Intro: Praise hype"] and len(c) >= 2 and abs(c[1][0] - c[0][0] - HYPE_S) < 0.08,
          f"Praise: hype then background: {[(e[3], round(e[0] - t, 2)) for e in c]}")
    intro_files()

    print("8. intros switched off, and Auto: no intro")
    with LOCK:
        cfg["intros"] = False
    t = mark()
    press("worship")
    wait(1.0)
    check(not [e for e in connects(t) if e[3].startswith("Intro:")], "intros off: none")
    with LOCK:
        cfg["intros"] = True
    t = mark()
    press("auto")
    wait(1.0)
    check(not [e for e in connects(t) if e[3].startswith("Intro:")], "Auto: none")
    wait(2.0)

    print("9. the Manual button: a 4 s film fade, then the Manual deck, the layers emptied unseen")
    t = mark()
    button("manual")
    wait(4.0 + 3.0)
    g = sets(t, "group")
    sel = [e for e in since(t) if e[1] == "select"]
    clears = [e for e in since(t) if e[1] == "clear"]
    zero = next((e for e in g if e[3] == 0.0), None)
    vals = [e[3] for e in g[:g.index(zero) + 1]] if zero else []
    check(bool(zero) and 3.7 < zero[0] - t < 4.4, f"faded to 0 in {zero[0] - t:.2f} s" if zero else "faded to 0")
    check(vals == sorted(vals, reverse=True) and len(vals) > 20, f"smooth and only downwards ({len(vals)} steps)")
    if len(vals) > 20:
        q = [vals[len(vals) // 10], vals[len(vals) // 2], vals[9 * len(vals) // 10]]
        check(q[0] > 0.9 and 0.3 < q[1] < 0.7 and q[2] < 0.1, f"eased like a film fade (10%/50%/90% of the way: {q})")
    check(sel and sel[0][2] == "Manual" and zero and sel[0][0] >= zero[0], "then the Manual deck is selected")
    check(len({e[2] for e in clears}) == 4 and zero and all(e[0] >= zero[0] for e in clears), f"and our 4 layers emptied after the fade ({sorted({e[2] for e in clears})})")
    back = [e for e in g if e[3] == 1.0 and zero and e[0] > zero[0]]
    check(bool(back) and back[0][0] - zero[0] > 1.5, "the group goes back to full only once its layers are empty")
    check(NOTES[-1][2] == "away", f"control page: {NOTES[-1][1]!r} ({NOTES[-1][2]})")

    print("10. back from Manual with Praise: P&W deck selected, fades in with the logo, then hype, then background")
    t = mark()
    press("praise")
    wait(0.2 + LOGO_S + HYPE_S + 1.2)
    sel = [e for e in since(t) if e[1] == "select"]
    g = sets(t, "group")
    c = connects(t)
    check(sel and sel[0][2] == "P&W", "the Praise & Worship deck is selected again")
    check(g and g[0][3] == 0.0 and g[-1][3] == 1.0 and g[-1][0] - g[0][0] < 0.8, f"fades in over {g[-1][0] - g[0][0]:.2f} s with the intro" if g else "fades in")
    names = [e[3] for e in c]
    check(names[:2] == ["Intro: DC Angels logo", "Intro: Praise hype"] and len(c) >= 3, f"intro order: {names}")
    if len(c) >= 3:
        check(abs(c[1][0] - c[0][0] - LOGO_S) < 0.08 and abs(c[2][0] - c[1][0] - HYPE_S) < 0.08, "hand-offs on the last frame")

    print("11. the Manual tab clicked in Resolume itself: the same 4 s fade before the app lets go")
    t = mark()
    by_hand_select("Manual")
    wait(0.8 + 4.0 + 1.0)
    g = sets(t, "group")
    zero = next((e for e in g if e[3] == 0.0), None)
    clears = [e for e in since(t) if e[1] == "clear"]
    check(bool(zero) and 3.7 < zero[0] - g[0][0] < 4.4 and g[0][0] - t < 0.8, f"noticed in {g[0][0] - t:.2f} s, faded in {zero[0] - g[0][0]:.2f} s" if zero else "fade")
    check(clears and zero and clears[0][0] >= zero[0], "layers emptied only after the fade")
    check(not [e for e in since(t) if e[1] == "select"], "the app does not change the deck itself")

    print("12. the Praise & Worship tab clicked in Resolume: the app takes over with a 2 s fade in, no intro")
    t = mark()
    by_hand_select("P&W")
    wait(3.5 + 2.5)
    g = sets(t, "group")
    g = g[next((i for i, e in enumerate(g) if e[3] == 0.0), 0):]   # (step 11's unseen reset to full may land here first)
    c = connects(t)
    base_on = next((e for e in c if e[2] == "Wall base"), None) or next((e for e in connects(t, "Wall base")), None)
    check(g and g[0][3] == 0.0 and g[-1][3] == 1.0 and 1.7 < g[-1][0] - g[0][0] < 2.4, f"fade in over {g[-1][0] - g[0][0]:.2f} s" if g else "fade in")
    check(base_on and g and base_on[0] >= g[0][0], "the group was at 0 before the black base came on")
    check(not [e for e in c if e[3].startswith("Intro:")], "no intro")

    print("13. Manual pressed, then Worship pressed during the fade: it turns round, no Manual deck")
    t = mark()
    button("manual")
    wait(1.5)
    tw = mark()
    press("worship")
    wait(LOGO_S + 1.5)
    g = sets(tw, "group")
    check(not [e for e in since(t) if e[1] == "select" and e[2] == "Manual"], "the Manual deck is never selected")
    check(g and g[-1][3] == 1.0 and g[-1][0] - tw < 1.3 and min(e[3] for e in sets(t, "group")) > 0.3, "the fade turns round and comes back up within a second")
    check([e[3] for e in connects(tw)][:1] == ["Intro: DC Angels logo"], "and the Worship intro plays")

    print("14. intro sound switched on: the Praise layer is opened for the intro only, then put back")
    with LOCK:
        cfg["introSound"] = True
    t = mark()
    press("praise")
    wait(LOGO_S + HYPE_S + 1.0)
    pv, c = sets(t, "praise-vol"), connects(t)
    cv = [e for e in sets(t, "Intro: DC Angels logo/volume")]
    check(cv and cv[-1][3] == 0.0, "the logo clip plays with its sound")
    check(len(pv) >= 2 and pv[0][3] == 0.0 and pv[-1][3] == PRAISE_VOL0 and len(c) >= 3 and abs(pv[-1][0] - c[2][0]) < 0.1,
          f"layer volume 0 dB during the intro, back to {PRAISE_VOL0:.1f} dB when the background takes over: {[(round(e[0] - t, 2), e[3]) for e in pv]}")
    with LOCK:
        cfg["introSound"] = False
    t = mark()
    press("worship")
    wait(LOGO_S + 1.0)
    check(not sets(t, "praise-vol") and [e[3] for e in sets(t, "Intro: DC Angels logo/volume")][-1:] == [-192.0], "switched off again: silent, the layer untouched")

    print()
    print(f"{len(PASSES)} passed, {len(FAILS)} failed")
    for n in NOTES[-6:]:
        print("   note:", n)
    json.dump({"log": LOG, "notes": NOTES}, open(os.path.join(os.environ.get("TEMP", HERE), "praise-3.11-test-log.json"), "w"), indent=0)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
