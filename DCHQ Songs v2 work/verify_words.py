"""The "no guessing" check for a batch file. A batch may only be built when this passes.

    python verify_words.py batch-2.json

Fails (exit 1) when:
  - a song uses a word that is in none of its source copies (song["from"]) and not in song["added_words"]
    (added_words is only for public-domain hymn words restored from hymnary.org, and each must be explained in changes);
  - the song order names a part that does not exist, or two parts share a name;
  - a slide is empty (except Instrumental), a line has "/" joining lines, a repeat mark like (x2), or ends in , . ; :
  - two songs in DCHQ Songs v2 (this batch, earlier batches, or files already in the library) get the same title.
Warns (does not fail) about lines of the old copies that are missing from the new song, so they can be looked at.
"""
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from proread import read_pro  # noqa: E402

OLD = r"C:\Users\tochy\OneDrive\Documents\ProPresenter Backups\DCHQ Songs (old, retired 28 Nov 2026)"   # moved out of ProPresenter on 28 Nov 2026
NEW = r"C:\Users\tochy\OneDrive\Documents\ProPresenter\Libraries\DCHQ Songs v2"


def plain(s):
    s = unicodedata.normalize("NFD", s.lower().replace("’", "'"))
    s = "".join(c for c in s if not unicodedata.combining(c)).replace("'", "")
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", s).split())


def words(s):
    return set(plain(s).split())


def source_text(files):
    out = []
    for f in files:
        try:
            p = read_pro(os.path.join(OLD, f))
        except Exception:   # a damaged file: the text rescued from its raw bytes
            from salvage_damaged import salvage
            out.append(f[:-4])
            out += salvage(f)
            continue
        out.append(p["name"])
        for g in p["groups"]:
            out.append(g["name"])
            for s in g["slides"]:
                out += [t for _, t in s["texts"]]
    return "\n".join(out)


def main(path):
    batch = json.load(open(os.path.join(HERE, path), encoding="utf-8"))
    errors, warns = [], []
    prog = json.load(open(os.path.join(HERE, "progress.json"), encoding="utf-8"))
    taken = {t.lower(): f"batch {b}" for b, v in prog.get("batches", {}).items() if str(b) != re.sub(r"\D", "", path) for t in v.get("songs", [])}
    if os.path.isdir(NEW):
        for f in os.listdir(NEW):
            if f.endswith(".pro"):
                taken.setdefault(f[:-4].lower(), "the library")
    seen = {}
    for s in batch:
        t = s["title"]
        if t.lower() in seen:
            errors.append(f"{t}: two songs in this batch have this title")
        seen[t.lower()] = 1
        if t.lower() in taken and not s.get("replaces"):
            errors.append(f"{t}: this title is already used in {taken[t.lower()]}")
        src = source_text(s["from"])
        allowed = words(src) | {plain(w) for w in s.get("added_words", [])}
        names = [p["name"] for p in s["parts"]]
        if len(set(names)) != len(names):
            errors.append(f"{t}: two parts share a name ({names})")
        for o in (s.get("order") or []):
            if o not in names:
                errors.append(f"{t}: the song order names a part that does not exist: {o}")
        new_text = []
        for p in s["parts"]:
            for k, sl in enumerate(p["slides"]):
                if not sl.strip() and p["name"] != "Instrumental":
                    errors.append(f"{t} / {p['name']}: slide {k + 1} is empty")
                for ln in sl.split("\n"):
                    new_text.append(ln)
                    if " / " in ln:
                        errors.append(f"{t} / {p['name']}: a line joins lines with '/': {ln[:40]}")
                    if re.search(r"[\(\[]\s*(x\s*\d|\d\s*x|repeat|refrain)", ln, re.I):
                        errors.append(f"{t} / {p['name']}: a repeat mark is still on the slide: {ln[:40]}")
                    if re.search(r"[,.;:]$", ln.strip()):
                        errors.append(f"{t} / {p['name']}: a line ends in punctuation: {ln[-30:]}")
                    if len(ln) > 64:
                        warns.append(f"{t} / {p['name']}: a long line ({len(ln)} letters)")
                    extra = words(ln) - allowed
                    if extra:
                        errors.append(f"{t} / {p['name']}: words not in any of your copies: {sorted(extra)}")
        have = plain(" ".join(new_text))
        lost = []
        for ln in src.split("\n"):
            q = plain(ln)
            if len(q) > 12 and q not in have and not re.search(r"\b(x\d|\dx|repeat|refrain|instruments?)\b", q):
                lost.append(ln.strip()[:50])
        if lost:
            warns.append(f"{t}: {len(lost)} line(s) of the old copies are not in the new song (look at them): " + " | ".join(lost[:4]))
    for e in errors:
        print("ERROR  ", e)
    for w in warns:
        print("warning", w)
    print(f"{len(batch)} songs: {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1]))
