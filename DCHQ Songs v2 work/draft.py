"""Draft a batch automatically: for each song (a group of copies in inventory.json) pick the best copy, clean its
text by the rules, find the repeats and build the parts and the song order. The draft is a starting point: the
songs are then read one by one and the draft corrected by hand (see HOW-TO-CONTINUE.md).

    python draft.py 3            -> batch-3.json (the next ~50 songs not yet done) and batch-3-sources.txt
    python draft.py 3 --size 40
"""
import collections
import json
import os
import re
import sys
import time
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from proread import read_pro  # noqa: E402

OLD = r"C:\Users\tochy\OneDrive\Documents\ProPresenter Backups\DCHQ Songs (old, retired 28 Nov 2026)"   # moved out of ProPresenter on 28 Nov 2026
STANDARD = ["Intro", "Verse", "Pre-Chorus", "Chorus", "Bridge", "Vamp", "Tag", "Instrumental", "Outro"]
REPEAT_MARK = re.compile(r"[\(\[]?\s*(?:(?:x|×)\s*(\d+)|(\d+)\s*(?:x|×)|(\d+)\s*ce|(twice)|(thrice)|repeat(?:\s+(?:twice|thrice|\d+x?))?|refrain)\s*[\)\]]?\s*$", re.I)
LABEL = re.compile(r"^\s*(leader|lead|response|call|choir|congregation|all|both|men|women|ladies|guys|aladdin|princess jasmine)\s*:\s*", re.I)
PART_LINE = re.compile(r"^\s*[\[\(]?\s*(intro|verse\s*\d*|pre-?\s*chorus|chorus\s*\d*|bridge|vamp|tag|outro|ending|refrain|instrumental)\s*(?:\(?x\s*\d\)?)?\s*[:\]\)]?\s*$", re.I)
INSTR = re.compile(r"^\s*\(?\s*(instruments?|instrumental|music|solo|verse solo|interlude)\s*\)?\s*$", re.I)
NAMES = ["God", "Lord", "Jesus", "Christ", "Jehovah", "El Shaddai", "Elshadai", "Adonai", "Elohim", "Yahweh", "Abba",
         "Holy Spirit", "Abasi", "Chineke", "Chukwu", "Olorun", "Oluwa", "Jesu", "Yesu", "Emmanuel", "Immanuel", "Messiah",
         "Hallelujah", "Halleluyah", "Alleluia", "Hosanna", "Lamb", "Zion", "Israel", "Calvary", "Eledumare", "Olodumare"]


def plain(s):
    s = unicodedata.normalize("NFD", s.lower())
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", "".join(c for c in s if not unicodedata.combining(c)).replace("'", "")).split())


def slide_list(p):
    out = []
    for g in p["groups"]:
        for s in g["slides"]:
            out.append((g["name"].strip(), max((x for _, x in s["texts"]), key=len, default="")))
    return out


def part_kind(name):
    """'Verse 2' for a standard part name, '' for Group / Slide 3 / empty, None for anything else (a meaning)."""
    n = re.sub(r"[\[\]:]", "", name).strip()
    if not n or re.fullmatch(r"(group|slide\s*\d*|repeat.*|x\s*\d+|\d+\s*x)", n, re.I):
        return ""
    m = re.fullmatch(r"(verse|chorus)\s*(\d*)\s*(?:x\s*\d+)?", n, re.I)
    if m:
        k, d = m.group(1).title(), m.group(2)
        return f"{k} {d}" if d and (k == "Verse" or d != "1") else (k if k == "Chorus" else "Verse")
    for s in STANDARD:
        if re.fullmatch(re.escape(s).replace(r"\-", "-?\\s*") + r"\s*(?:x\s*\d+|\d+\s*x)?", n, re.I):
            return s
    if re.fullmatch(r"(refrain|response|hook)", n, re.I):
        return "Chorus"
    if re.fullmatch(r"(ending|coda)", n, re.I):
        return "Outro"
    if re.fullmatch(r"interlude", n, re.I):
        return "Instrumental"
    return None


def caps_fix(line):
    letters = [c for c in line if c.isalpha()]
    if len(letters) < 5 or sum(c.isupper() for c in letters) / len(letters) < 0.8:
        return line
    s = line.lower()
    for n in NAMES:
        s = re.sub(r"\b" + re.escape(n.lower()) + r"\b", n, s)
    s = re.sub(r"\bi\b", "I", s)
    return s


def clean_line(ln, notes, log):
    s = ln.replace("\u200e", "").replace("\u200b", "").replace("\ufeff", "")
    s = s.replace("’", "'").replace("‘", "'").replace("`", "'").replace("“", '"').replace("”", '"')
    s2 = re.sub(r"(\w)\?(s|re|ve|ll|d|t|m)\b", r"\1'\2", s)
    if s2 != s:
        log["? in place of an apostrophe fixed"] += 1
        s = s2
    m = LABEL.match(s)
    if m:
        notes.append(f"{m.group(1).title()}: {LABEL.sub('', s).strip()[:40]}")
        s = LABEL.sub("", s)
        log["singer labels (Leader:, Response:...) moved to the slide notes"] += 1
    m = REPEAT_MARK.search(s)
    if m and m.start() > 0 or (m and len(s.strip()) == m.end() - m.start() and s.strip()):
        n = next((g for g in m.groups()[:3] if g), None) or {"twice": "2", "thrice": "3"}.get((m.group(4) or m.group(5) or "").lower(), "")
        notes.append(f"Sung {n} times" if n else "Repeat")
        s = s[:m.start()]
        log["repeat marks like (x2) moved to the slide notes"] += 1
    s = re.sub(r"\s+([,;:!?])", r"\1", s)
    s = re.sub(r"([,;])(?=[A-Za-z])", r"\1 ", s)
    s = re.sub(r"!{2,}", "!", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    s2 = re.sub(r"(\.{2,}|…|[,;:.])+$", "", s).rstrip()
    if s2 != s:
        log["full stops and commas at line ends removed"] += 1
        s = s2
    c = caps_fix(s)
    if c != s:
        log["ALL CAPITALS changed to normal capitals (the screens still show capitals)"] += 1
        s = c
    i = next((k for k, ch in enumerate(s) if ch.isalpha()), None)
    if i is not None and s[i].islower() and (i == 0 or s[:i].strip() in ("(", "{", '"', "'")):
        s = s[:i] + s[i].upper() + s[i + 1:]
    return s


def clean_slide(text, log):
    notes, lines, label = [], [], None
    for ln in text.split("\n"):
        if not ln.strip():
            continue
        m = PART_LINE.match(ln)
        if m:
            label = part_kind(m.group(1)) or label
            log["part names typed into slides removed"] += 1
            continue
        if INSTR.match(ln):
            return {"instr": True}
        c = clean_line(ln, notes, log)
        if c:
            lines.append(c)
    return {"text": "\n".join(lines), "notes": notes, "label": label}


def key(text):
    return plain(text)


def segment(seq):
    """seq: slide keys in order. Returns tokens [(start, length, times)]: a block of slides and how many times it is
    sung in a row. The longest block that repeats right away wins."""
    out, i = [], 0
    while i < len(seq):
        best = (1, 1)
        for L in range(1, 7):
            if i + 2 * L > len(seq):
                break
            k = 1
            while seq[i + k * L:i + (k + 1) * L] == seq[i:i + L]:
                k += 1
            if k > 1 and k * L > best[0] * best[1]:
                best = (L, k)
        out.append((i, best[0], best[1]))
        i += best[0] * best[1]
    return out


def title_case(s):
    small = {"a", "an", "the", "of", "in", "on", "to", "and", "for", "but", "at", "by", "with", "from", "or", "is"}
    words = s.split()
    out = []
    for k, w in enumerate(words):
        core = w.lstrip("(\"'")
        pre = w[:len(w) - len(core)]
        if not core:
            out.append(w)
            continue
        if k and core.lower() in small and not pre:
            out.append(pre + core.lower())
        else:
            out.append(pre + core[0].upper() + core[1:])
    return " ".join(out)


def make_title(item, first_line):
    names = [n for n in item["names"]]
    best = ""
    for n in names:
        n2 = re.sub(r"-LAPTOP-A36PNDUE$|\s+\d+$|^\s*[\d\W_]+(?=[A-Za-z])|\(?\s*x\s*\d\)?\s*$", "", n).strip(" -_.…")
        bad = (not n2 or len(n) in (29, 30, 31) or re.match(r"^\[?(verse|chorus|slide|group)\b", n2, re.I)
               or n.endswith(("…", "...")) or len(n2.split()) < 2)
        if not bad and len(n2) > len(best):
            best = n2
    t = best or first_line
    t = t.replace("’", "'").replace("_", "'") if "_re" in t or "_s" in t else t.replace("’", "'")
    t = re.sub(r"[,;:.!?]+$", "", re.sub(r"\s+", " ", t)).strip()
    return title_case(caps_fix(t)) if t else "Untitled"


def draft_item(item, log_all):
    copies = []
    for f in item["files"]:
        p = read_pro(os.path.join(OLD, f))
        sl = slide_list(p)
        words = set(plain(" ".join(t for _, t in sl)).split())
        named = sum(1 for g, _ in sl if part_kind(g))
        cut = sum(1 for _, t in sl for ln in t.split("\n") if ln.count("(") > ln.count(")"))
        caps = sum(1 for _, t in sl if t.isupper())
        mtime = os.path.getmtime(os.path.join(OLD, f))
        score = len(words) + (5 if named else 0) - 5 * cut - 2 * caps + (0 if "LAPTOP" in f else 1)
        copies.append((score, mtime, f, sl))
    copies.sort(key=lambda c: (-c[0], -c[1]))
    base_file, base = copies[0][2], copies[0][3]
    log = collections.Counter()
    slides = []      # (part name or "" or meaning, cleaned)
    for g, t in base:
        if not t.strip():
            log["empty slides removed"] += 1
            continue
        c = clean_slide(t, log)
        if c.get("instr"):
            slides.append(("Instrumental", {"text": "", "notes": [], "label": "Instrumental"}, g))
            continue
        if not c["text"]:
            continue
        kind = part_kind(g)
        name = c["label"] or (kind if kind else "")
        first_of_group = not slides or slides[-1][2] != g
        if kind is None and first_of_group:
            meaning = re.sub(r"[\[\]]", "", g).strip()
            if plain(meaning) not in plain(c["text"]):
                c["notes"].append("Meaning: " + meaning)
                log["English meanings from the old part names moved to the slide notes"] += 1
        slides.append((name, c, g))
    keys = [key(c["text"]) or ("instrumental" if n == "Instrumental" else "") for n, c, _ in slides]
    named = any(n for n, _, _ in slides)
    parts, order = [], []
    part_of = {}
    if named:
        # the old part names lead: each run of slides under one name is a part; the same run sung again is the same part
        runs = []
        for i, (n, c, _) in enumerate(slides):
            if runs and runs[-1][0] == n:
                runs[-1][1].append(i)
            else:
                runs.append([n, [i]])
        for n, idx in runs:
            # the whole run is one part; if the run is one block sung k times in a row, the part is that block
            rk = [keys[i] for i in idx]
            L = next(L for L in range(1, len(rk) + 1) if len(rk) % L == 0 and rk == rk[:L] * (len(rk) // L))
            block = tuple(rk[:L])
            if block not in part_of:
                part_of[block] = len(parts)
                parts.append({"name": n or "", "slides": [slides[idx[j]][1] for j in range(L)]})
            order += [part_of[block]] * (len(rk) // L)
    else:
        tokens = segment(keys)
        # singles in a row that are each sung once become one part; repeated blocks are parts of their own
        free = []
        def flush():
            if free:
                block = tuple(keys[i] for i in free)
                if block not in part_of:
                    part_of[block] = len(parts)
                    parts.append({"name": "", "slides": [slides[i][1] for i in free]})
                order.append(part_of[block])
                free.clear()
        for st, L, k in tokens:
            block = tuple(keys[st:st + L])
            if k == 1 and block not in part_of:
                free.extend(range(st, st + L))
                continue
            flush()
            if block not in part_of:
                part_of[block] = len(parts)
                parts.append({"name": "", "slides": [slides[st + j][1] for j in range(L)]})
            order += [part_of[block]] * k
        flush()
    # 2 lines a slide: one-line slides are paired, slides of 4 lines or more are cut into 2-line slides
    for p in parts:
        sl = [s for s in p["slides"] if s["text"]]
        if len(sl) >= 2 and len(sl) == len(p["slides"]) and all("\n" not in s["text"] and len(s["text"]) <= 42 for s in sl):
            paired = []
            for j in range(0, len(sl), 2):
                pair = sl[j:j + 2]
                paired.append({"text": "\n".join(s["text"] for s in pair), "notes": sum((s["notes"] for s in pair), []), "label": None})
            p["slides"] = paired
            log["one-line slides joined into 2-line slides"] += 1
        out = []
        for s in p["slides"]:
            ls = s["text"].split("\n") if s["text"] else []
            if len(ls) >= 4:
                chunks = [ls[j:j + 2] for j in range(0, len(ls), 2)]
                if len(chunks[-1]) == 1:
                    last = chunks.pop()
                    chunks[-1] = chunks[-1] + last
                for k2, ch in enumerate(chunks):
                    out.append({"text": "\n".join(ch), "notes": s["notes"] if k2 == 0 else [], "label": None})
                log["slides of 4 lines or more cut into 2-line slides"] += 1
            else:
                out.append(s)
        p["slides"] = out
    # names for parts that have none: the most sung part is the Chorus, the rest are verses in order
    count = collections.Counter(order)
    unnamed = [i for i, p in enumerate(parts) if not p["name"]]
    if unnamed:
        if len(parts) == 1:
            parts[0]["name"] = "Chorus"
        else:
            top = max(unnamed, key=lambda i: (count[i], -i))
            if count[top] >= 2:
                parts[top]["name"] = "Chorus"
            v = 0
            for i in unnamed:
                if not parts[i]["name"]:
                    v += 1
                    parts[i]["name"] = f"Verse {v}"
            log["parts named (Chorus = the part sung most; please check)"] += 1
    # unique part names: Verse -> Verse 1 when there are more verses; two different parts with one name get 2, 3
    seen = collections.Counter(p["name"] for p in parts)
    if seen.get("Verse") and any(p["name"].startswith("Verse ") for p in parts):
        pass
    used = collections.Counter()
    for p in parts:
        n = p["name"]
        if seen[n] > 1 or (n == "Verse" and len([q for q in parts if q["name"].startswith("Verse")]) > 1):
            used[n] += 1
            base_n = "Verse" if n.startswith("Verse") else n
            p["name"] = f"{base_n} {used[n]}" if not re.search(r"\d$", n) or seen[n] > 1 else n
    names = [p["name"] for p in parts]
    dup = [n for n, c in collections.Counter(names).items() if c > 1]
    for n in dup:
        k = 0
        for p in parts:
            if p["name"] == n:
                k += 1
                if k > 1:
                    p["name"] = f"{n} ({k})"
    first = next((c["text"].split("\n")[0] for _, c, _ in slides if c["text"]), "")
    first_title = re.sub(r"\s*\(.*$", "", first) if not first.startswith("(") else first
    song = {
        "title": make_title(item, first if len(first) < 60 else first_title),
        "from": item["files"],
        "base": base_file,
        "details": {},
        "parts": [{"name": p["name"], "slides": [s["text"] for s in p["slides"]],
                   "notes": ["; ".join(s["notes"]) for s in p["slides"]]} for p in parts],
        "order": [parts[i]["name"] for i in order] if len(order) > len(parts) else None,
        "changes": [],
        "check": [],
    }
    for p in song["parts"]:
        if not any(p["notes"]):
            del p["notes"]
    if len(item["files"]) > 1:
        song["changes"].append(f"{len(item['files'])} copies made into one (best copy: {base_file}).")
    n_old = len([1 for _, t in base if t.strip()])
    n_new = sum(len(p["slides"]) for p in song["parts"])
    if n_new < n_old:
        song["changes"].append(f"{n_old} slides became {n_new}: each part written once" + (", the sung order saved as the song order." if song["order"] else "."))
    song["changes"] += [f"{k} ({v})" for k, v in log.items()]
    for p in song["parts"]:
        for t in p["slides"]:
            for ln in t.split("\n"):
                if ln.count("(") > ln.count(")"):
                    song["check"].append(f"{p['name']}: a line is cut off in your copy after \"{ln[-25:]}\" (the text after an apostrophe was lost). Please supply the rest.")
    log_all.update(log)
    return song


def main():
    n = int(sys.argv[1])
    size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 50
    items = json.load(open(os.path.join(HERE, "inventory.json"), encoding="utf-8"))
    prog_path = os.path.join(HERE, "progress.json")
    prog = json.load(open(prog_path, encoding="utf-8")) if os.path.exists(prog_path) else {"done_files": [], "batches": {}}
    done = set(prog["done_files"])
    kind = "medley" if "--medleys" in sys.argv else "song"   # the medleys are drafted last, with --medleys
    pick = [it for it in items if it["kind"] == kind and not set(it["files"]) & done][:size]
    if not pick:
        sys.exit(f"no {kind}s left to draft")
    log_all = collections.Counter()
    songs = [draft_item(it, log_all) for it in pick]
    import safejson   # one old file name holds half an emoji: see safejson.py
    safejson.dump(songs, os.path.join(HERE, f"batch-{n}.json"))
    with open(os.path.join(HERE, f"batch-{n}-sources.txt"), "w", encoding="utf-8", errors="replace") as out:
        for it in pick:
            out.write(f"\n##### {len(it['files'])} file(s)\n")
            for f in it["files"]:
                p = read_pro(os.path.join(OLD, f))
                out.write(f"=== {f} | name: {p['name']}\n")
                for g in p["groups"]:
                    out.write(f"  [{g['name']}]\n")
                    for s in g["slides"]:
                        t = max((x for _, x in s["texts"]), key=len, default="")
                        out.write("    " + (t.replace("\n", " / ") if t.strip() else "(empty)") + "\n")
    print(f"batch-{n}.json: {len(songs)} songs drafted ({pick[0]['key'][:20]} .. {pick[-1]['key'][:20]})")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
