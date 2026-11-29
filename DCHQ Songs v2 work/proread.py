"""Read a ProPresenter 7 .pro file into plain data: title, groups with their slides' text, arrangements, CCLI details."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pb import parse, get  # noqa: E402

CP1252 = {i: bytes([i]).decode("cp1252", "replace") for i in range(128, 256)}


def rtf_text(rtf):
    """The visible text of ProPresenter's RTF: paragraphs become lines."""
    s = rtf.decode("latin-1") if isinstance(rtf, bytes) else rtf
    out, i, depth, skip_at, uc = [], 0, 0, None, 1
    pending_skip = 0
    while i < len(s):
        c = s[i]
        if c == "{":
            depth += 1
            if s.startswith("{\\*", i) or re.match(r"\{\\(fonttbl|colortbl|stylesheet|info|listtable|listoverridetable|expandedcolortbl)", s[i:]):
                if skip_at is None:
                    skip_at = depth
            i += 1
            continue
        if c == "}":
            if skip_at == depth:
                skip_at = None
            depth -= 1
            i += 1
            continue
        if c == "\\":
            m = re.match(r"\\([a-zA-Z]+)(-?\d+)? ?", s[i:])
            if m:
                word, arg = m.group(1), m.group(2)
                i += m.end()
                if skip_at is not None:
                    continue
                if word == "par" or word == "line":
                    out.append("\n")
                elif word == "tab":
                    out.append("\t")
                elif word == "uc":
                    uc = int(arg or 1)
                elif word == "u":
                    n = int(arg)
                    if n < 0:
                        n += 65536
                    out.append(chr(n))
                    pending_skip = uc
                    # skip the fallback character(s)
                    while pending_skip and i < len(s):
                        if s[i] == "\\" and s[i + 1:i + 2] == "'":
                            i += 4
                        elif s[i] in "{}":
                            break
                        else:
                            i += 1
                        pending_skip -= 1
                continue
            nxt = s[i + 1:i + 2]
            if nxt == "'":
                if skip_at is None:
                    out.append(CP1252.get(int(s[i + 2:i + 4], 16), "?") if int(s[i + 2:i + 4], 16) >= 128 else chr(int(s[i + 2:i + 4], 16)))
                i += 4
                continue
            if nxt in "\\{}":
                if skip_at is None:
                    out.append(nxt)
                i += 2
                continue
            if nxt == "\n" or nxt == "\r":
                if skip_at is None:
                    out.append("\n")
                i += 2
                continue
            i += 2
            continue
        if c in "\r\n":
            i += 1
            continue
        if skip_at is None:
            out.append(c)
        i += 1
    t = "".join(out)
    t = t.encode("utf-16", "surrogatepass").decode("utf-16", "replace")   # emoji come as two \u halves
    t = re.sub("[\ud800-\udfff]", "�", t)
    t = t.replace("\u2028", "\n").replace("\r", "\n")
    return "\n".join(ln.rstrip() for ln in t.split("\n")).strip("\n")


def uuid_of(b):
    v = get(parse(b), 1)
    return v[0].decode() if v else ""


def slide_texts(cue_bytes):
    """(slide label, text, notes) of a cue's presentation slide."""
    cue = parse(cue_bytes)
    label = (get(cue, 2) or [b""])[0].decode("utf-8", "replace")
    for a in get(cue, 10):
        act = parse(a)
        for st in get(act, 23):
            for ps in get(parse(st), 2):
                pslide = parse(ps)
                texts = []
                for sl in get(pslide, 1):
                    for el in get(parse(sl), 1):
                        e = parse(el)
                        for g in get(e, 1):
                            ge = parse(g)
                            name = (get(ge, 2) or [b""])[0].decode("utf-8", "replace")
                            for t in get(ge, 13):
                                for r in get(parse(t), 5):
                                    txt = rtf_text(r)
                                    if txt.strip():
                                        texts.append((name, txt))
                notes = ""
                for n in get(pslide, 2):
                    for r in get(parse(n), 1):
                        notes = rtf_text(r)
                return label, texts, notes
    return label, [], ""


def read_pro(path):
    b = open(path, "rb").read()
    top = parse(b)
    p = {"file": os.path.basename(path), "uuid": uuid_of(get(top, 2)[0]) if get(top, 2) else "",
         "name": (get(top, 3) or [b""])[0].decode("utf-8", "replace"), "groups": [], "arrangements": [], "ccli": {}}
    cues = {}
    for c in get(top, 13):
        cues[uuid_of(get(parse(c), 1)[0])] = slide_texts(c)
    gid = {}
    for cg in get(top, 12):
        g = parse(cg)
        grp = parse(get(g, 1)[0])
        name = (get(grp, 2) or [b""])[0].decode("utf-8", "replace")
        u = uuid_of(get(grp, 1)[0]) if get(grp, 1) else ""
        gid[u] = name
        slides = []
        for ci in get(g, 2):
            cu = uuid_of(ci)
            lab, texts, notes = cues.get(cu, ("", [], ""))
            slides.append({"label": lab, "texts": texts, "notes": notes})
        p["groups"].append({"name": name, "slides": slides})
    for a in get(top, 11):
        ar = parse(a)
        p["arrangements"].append({"name": (get(ar, 2) or [b""])[0].decode("utf-8", "replace"),
                                  "order": [gid.get(uuid_of(x), "?") for x in get(ar, 3)]})
    for c in get(top, 14):
        cc = parse(c)
        p["ccli"] = {f: (v.decode("utf-8", "replace") if isinstance(v, bytes) else v) for f, w, v in cc}
    return p


if __name__ == "__main__":
    import json
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(read_pro(sys.argv[1]), ensure_ascii=False, indent=1))
