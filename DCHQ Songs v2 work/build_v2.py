"""Make ProPresenter 7 song files for DCHQ Songs v2 from a batch file (batch-1.json ...).

Every slide is a copy of the house design slide (the "Lyrics" box, Yu Gothic UI Bold 32, 1920x1080) taken from
"In moments like these, I sing.pro" in DCHQ Songs; only the words, the box height and the ids change.
The old library is only read, never written.

    python build_v2.py batch-1.json            -> files in out/
"""
import json
import os
import struct
import sys
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = r"C:\Users\tochy\OneDrive\Documents\ProPresenter Backups\DCHQ Songs (old, retired 28 Nov 2026)"   # moved out of ProPresenter on 28 Nov 2026
TEMPLATE = os.path.join(OLD, "In moments like these, I sing.pro")


# --- protobuf wire format ---------------------------------------------------------------------------------------
def varint(b, i):
    n = s = 0
    while True:
        x = b[i]
        i += 1
        n |= (x & 0x7F) << s
        s += 7
        if x < 0x80:
            return n, i


def parse(b):
    out, i = [], 0
    while i < len(b):
        k, i = varint(b, i)
        f, w = k >> 3, k & 7
        if w == 0:
            v, i = varint(b, i)
        elif w == 1:
            v, i = b[i:i + 8], i + 8
        elif w == 5:
            v, i = b[i:i + 4], i + 4
        elif w == 2:
            n, i = varint(b, i)
            v, i = b[i:i + n], i + n
        else:
            raise ValueError(f"wire type {w}")
        out.append([f, w, v])
    return out


def enc_varint(n):
    o = bytearray()
    while True:
        x, n = n & 0x7F, n >> 7
        if n:
            o.append(x | 0x80)
        else:
            o.append(x)
            return bytes(o)


def build(fields):
    o = bytearray()
    for f, w, v in fields:
        o += enc_varint((f << 3) | w)
        if w == 0:
            o += enc_varint(v)
        elif w in (1, 5):
            o += v
        else:
            o += enc_varint(len(v)) + v
    return bytes(o)


def one(fields, f):
    return next(v for ff, _, v in fields if ff == f)


def put(fields, f, v, w=2):
    """Replace the first field f (or add it), keeping the order."""
    for x in fields:
        if x[0] == f:
            x[1], x[2] = w, v
            return fields
    fields.append([f, w, v])
    fields.sort(key=lambda x: x[0])
    return fields


def edit(fields, f, fn):
    """Replace the message in field f with fn(parsed message)."""
    for x in fields:
        if x[0] == f:
            x[2] = build(fn(parse(x[2])))
            return fields
    raise KeyError(f)


def new_uuid():
    return build([[1, 2, str(uuid.uuid4()).encode()]])


def dbl(x):
    return struct.pack("<d", x)


def flt(x):
    return struct.pack("<f", x)


def string(s):
    return s.encode("utf-8")


# --- the house slide --------------------------------------------------------------------------------------------
TOP = parse(open(TEMPLATE, "rb").read())
CUE = one(TOP, 13)   # the first slide: 2 lines in the Lyrics box
# the box grows with the lines around one centre: measured in DCHQ Songs (1 line 42.5625 high ... 4 lines 158.83125)
_b = parse(one(parse(one(parse(one(parse(one(parse(one(parse(one(parse(one(parse(CUE), 10)), 23)), 2)), 1)), 1)), 1)), 3))
_y, _h = struct.unpack("<d", one(parse(one(_b, 1)), 2))[0], struct.unpack("<d", one(parse(one(_b, 2)), 2))[0]
CENTRE, STEP, H1 = _y + _h / 2, 38.75625, _h - 38.75625


def rtf_escape(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch in "\\{}":
            out.append("\\" + ch)
        elif 32 <= o < 127:
            out.append(ch)
        else:
            for unit in struct.unpack(f"<{len(ch.encode('utf-16-le')) // 2}H", ch.encode("utf-16-le")):
                out.append(f"\\u{unit if unit < 32768 else unit - 65536} ?")
    return "".join(out)


def make_rtf(template_rtf, lines):
    t = template_rtf.decode("latin-1")
    head = t[:t.index("\\pard")]
    para = t[t.index("\\pard"):t.index("\\cb2 ") + len("\\cb2 ")]
    body = "\\par".join(para + rtf_escape(ln) for ln in lines) if lines else para.rstrip()
    return (head + body + "}").encode("latin-1")


def utf16_len(s):
    return len(s.encode("utf-16-le")) // 2


def text_attrs(attrs, lines):
    """The house style keeps all capitals as a setting for each line's range of letters: one range per line."""
    keep = [x for x in parse(attrs) if x[0] != 13]
    pos, ranges = 0, []
    for ln in (lines or [""]):
        n = utf16_len(ln)
        r = []
        if pos:
            r.append([1, 0, pos])
        if pos + n:
            r.append([2, 0, pos + n])
        ranges.append([13, 2, build([[1, 2, build(r)], [2, 0, 1]])])
        pos += n + 1
    return build(keep + ranges)


def make_notes_rtf(template_rtf, lines):
    """The slide notes (seen by the operator, not on the screens), in the house notes style."""
    t = template_rtf.decode("latin-1")
    head = t[:t.index("\\pard")]
    para = t[t.index("\\pard"):t.rindex("}")] + " "
    return (head + "\\par".join(para + rtf_escape(ln) for ln in lines) + "}").encode("latin-1")


def make_cue(text, notes=""):
    lines = [ln.strip() for ln in text.split("\n")] if text.strip() else []
    n = max(1, len(lines))
    h = round(H1 + STEP * (n - 1), 6)   # ProPresenter stores 42.5625, not 42.56249999999999
    y = CENTRE - h / 2

    def g_text(t):
        put(t, 5, make_rtf(one(t, 5), lines))
        put(t, 3, text_attrs(one(t, 3), lines))
        return t

    def g_bounds(b):
        edit(b, 1, lambda o: put(o, 2, dbl(y), 1))
        edit(b, 2, lambda s: put(s, 2, dbl(h), 1))
        return b

    def g_element(ge):
        put(ge, 1, new_uuid())
        edit(ge, 3, g_bounds)
        edit(ge, 13, g_text)
        return ge

    def slide(sl):
        for x in sl:
            if x[0] == 1:
                x[2] = build(edit(parse(x[2]), 1, g_element))
        put(sl, 7, new_uuid())
        return sl

    def g_notes(nt):
        put(nt, 1, make_notes_rtf(one(nt, 1), [x.strip() for x in notes.split(";") if x.strip()]))
        return nt

    def pslide(ps):
        edit(ps, 1, slide)
        if notes.strip():
            edit(ps, 2, g_notes)
        for x in ps:
            if x[0] == 3:   # the slide's guide line has its own id
                x[2] = build(put(parse(x[2]), 1, new_uuid()))
        return ps

    def action(a):
        put(a, 1, new_uuid())
        edit(a, 23, lambda st: edit(st, 2, pslide))
        return a

    cue = parse(CUE)
    cue_id = new_uuid()
    put(cue, 1, cue_id)
    edit(cue, 10, action)
    return cue_id, build(cue)


# colours of ProPresenter's usual parts, as the songs in DCHQ Songs already use them (Verse blue, Chorus red...)
COLOURS = {"Verse 1": (0, 0.467, 0.8), "Verse 2": (0, 0.349, 0.6), "Verse 3": (0, 0.255, 0.45), "Verse 4": (0, 0.18, 0.33),
           "Verse 5": (0, 0.12, 0.25), "Chorus": (0.8, 0, 0.306), "Chorus 2": (0.6, 0, 0.231), "Pre-Chorus": (0.85, 0.42, 0),
           "Bridge": (0.463, 0, 0.8), "Vamp": (0.85, 0.65, 0), "Tag": (0.55, 0.6, 0), "Intro": (0, 0.6, 0.45),
           "Instrumental": (0.4, 0.4, 0.4), "Outro": (0.3, 0.3, 0.3),
           "Call/Response": (0.75, 0.2, 0.55)}   # 6 Dec 2026: Praise Lyrics reads "response" as a chorus-like part


def colour(name):
    r, g, b = COLOURS.get(name, (0.4, 0.4, 0.4))
    return build([[f, 5, flt(v)] for f, v in ((1, r), (2, g), (3, b), (4, 1.0)) if v])


def make_song(song):
    cues, groups, gid = [], [], {}
    for part in song["parts"]:
        ids = []
        notes = list(part.get("notes") or []) + [""] * len(part["slides"])   # one note per slide; a short list used to drop slides
        for text, note in zip(part["slides"], notes):
            cid, cue = make_cue(text, note or "")
            cues.append([13, 2, cue])
            ids.append(cid)
        assert len(ids) == len(part["slides"]), f"{song['title']} / {part['name']}: slides lost"
        g_uuid = new_uuid()
        gid[part["name"]] = g_uuid
        group = build([[1, 2, g_uuid], [2, 2, string(part["name"])], [3, 2, colour(part["name"])]])
        groups.append([12, 2, build([[1, 2, group]] + [[2, 2, i] for i in ids])])
    arr_id = new_uuid()
    arrangements = []
    if song.get("order"):
        missing = [p for p in song["order"] if p not in gid]
        assert not missing, (song["title"], missing)
        arrangements.append([11, 2, build([[1, 2, arr_id], [2, 2, b"Default"]] + [[3, 2, gid[p]] for p in song["order"]])])
    d = song.get("details") or {}
    ccli = [[1, 2, string(d["author"])]] if d.get("author") else []
    ccli += [[2, 2, string(d["artist"])]] if d.get("artist") else []
    ccli += [[3, 2, string(song["title"])]]
    ccli += [[4, 2, string(d["publisher"])]] if d.get("publisher") else []
    ccli += [[5, 0, int(d["year"])]] if d.get("year") else []
    ccli += [[6, 0, int(d["number"])]] if d.get("number") else []
    now = build([[1, 0, int(time.time())]])
    keep = {f: [x for x in TOP if x[0] == f] for f in (1, 8, 17)}   # app info, background, timeline: as the house file
    fields = keep[1] + [[2, 2, new_uuid()], [3, 2, string(song["title"])], [5, 2, now]] + keep[8] + \
        [[10, 2, arr_id]] + arrangements + groups + cues + [[14, 2, build(ccli)]] + keep[17]
    return build(fields)


def safe_name(title):
    return "".join("-" if c in '<>:"/\\|?*' else c for c in title).strip(" .")


LIBRARY = r"C:\Users\tochy\OneDrive\Documents\ProPresenter\Libraries\DCHQ Songs v2"

if __name__ == "__main__":
    # python build_v2.py batch-2.json             -> out/batch-2/*.pro
    # python build_v2.py batch-2.json --install   -> also copies them into the DCHQ Songs v2 library (never overwrites)
    import shutil
    name = sys.argv[1]
    batch = json.load(open(os.path.join(HERE, name), encoding="utf-8"))
    out = os.path.join(HERE, "out", os.path.splitext(name)[0]) if name != "batch-1.json" else os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    for song in batch:
        path = os.path.join(out, safe_name(song["title"]) + ".pro")
        open(path, "wb").write(make_song(song))
        print("wrote", os.path.basename(path), sum(len(p["slides"]) for p in song["parts"]), "slides")
    if "--install" in sys.argv:
        clash = [s["title"] for s in batch if os.path.exists(os.path.join(LIBRARY, safe_name(s["title"]) + ".pro"))]
        if clash:
            sys.exit(f"not installed: these titles are already in the library: {clash}")
        for song in batch:
            f = safe_name(song["title"]) + ".pro"
            shutil.copy2(os.path.join(out, f), os.path.join(LIBRARY, f))
        print(f"installed {len(batch)} songs into DCHQ Songs v2")
