"""List every song in DCHQ Songs (read from disk, never through ProPresenter), group the copies of the same song,
mark medleys and things that are not songs, and sort A to Z. Writes inventory.json.

A song's copies: files whose lyric lines mostly match the FIRST file of the group (no chaining through a third file,
so two different songs that share a "Hallelujah" line do not end up together)."""
import collections
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from proread import read_pro  # noqa: E402

OLD = r"C:\Users\tochy\OneDrive\Documents\ProPresenter Backups\DCHQ Songs (old, retired 28 Nov 2026)"   # moved out of ProPresenter on 28 Nov 2026
DONE = {"ABOVE ALL.pro", "Above all powers,.pro", "Onise Iyanu-LAPTOP-A36PNDUE.pro", "Onise Iyanu.pro",
        "You Are Great - Steve Crown.pro", "You are great, yes you are.pro", "Great is thy faithfulness,.pro",
        "To God be the glory, great thi.pro"}
NOT_SONGS = re.compile(r"account details|acount details|^__xml", re.I)


def plain(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", s.replace("’", "'").replace("'", "")).split())


def slides(p):
    for g in p["groups"]:
        for s in g["slides"]:
            t = max((x for _, x in s["texts"]), key=len, default="")
            yield g["name"], t


def lines_of(p):
    out = []
    for _, t in slides(p):
        for ln in t.split("\n"):
            q = plain(ln)
            if len(q) > 5:
                out.append(q)
    return out


def sort_key(title):
    return plain(re.sub(r"^[^A-Za-z\u00C0-\u024F]+", "", title)) or "~"


def main():
    songs = []
    for f in sorted(os.listdir(OLD)):
        if not f.lower().endswith(".pro"):
            continue
        try:
            p = read_pro(os.path.join(OLD, f))
        except Exception as e:
            songs.append({"file": f, "name": f[:-4], "broken": repr(e)[:80], "lines": [], "slides": 0})
            continue
        ls = lines_of(p)
        songs.append({"file": f, "name": p["name"], "lines": ls, "slides": sum(1 for _ in slides(p)),
                      "first": next((t for _, t in slides(p) if t.strip()), "")})
    # runs of three words, so the same song typed with other line breaks still matches
    def trigrams(lines):
        w = " ".join(lines).split()
        return {" ".join(w[k:k + 3]) for k in range(len(w) - 2)} if len(w) >= 3 else ({" ".join(w)} if w else set())
    sets = [trigrams(s["lines"]) for s in songs]
    # a medley: a long file that holds most of two or more other songs
    holds = collections.defaultdict(set)
    for i, a in enumerate(sets):
        for j, b in enumerate(sets):
            if i != j and len(b) >= 3 and len(a) > len(b) * 1.8 and len(a & b) / len(b) >= 0.7:
                holds[i].add(j)
    medley = {i for i, h in holds.items() if len(h) >= 2 and songs[i]["slides"] >= 25}
    # copies: greedy groups around a seed, biggest songs first so the fullest copy seeds the group
    order = sorted(range(len(songs)), key=lambda i: -len(sets[i]))
    group_of, groups = {}, []
    for i in order:
        if i in group_of or not sets[i] or i in medley:
            continue
        g = [i]
        group_of[i] = len(groups)
        for j in order:
            if j in group_of or not sets[j] or j in medley:
                continue
            inter = len(sets[i] & sets[j])
            if inter / max(1, min(len(sets[i]), len(sets[j]))) >= 0.6 and inter / max(1, max(len(sets[i]), len(sets[j]))) >= 0.3:
                g.append(j)
                group_of[j] = len(groups)
        groups.append(g)
    # a short item that is mostly inside a bigger song: maybe a part of it typed alone, maybe its own short chorus.
    # Never merged automatically; listed with the bigger song for a decision.
    related = collections.defaultdict(set)
    for a in range(len(groups)):
        for b in range(len(groups)):
            if a != b:
                A, B = sets[groups[a][0]], sets[groups[b][0]]
                if 3 <= len(B) < len(A) and len(A & B) / len(B) >= 0.8:
                    related[a].add(b)
                    related[b].add(a)
    items = []
    for gi, g in enumerate(groups):
        files = [songs[i]["file"] for i in g]
        kind = "song"
        if any(f in DONE for f in files):
            kind = "done"
        elif any(NOT_SONGS.search(songs[i]["name"]) for i in g):
            kind = "not a song"
        seed = songs[g[0]]
        items.append({"kind": kind, "files": files, "names": [songs[i]["name"] for i in g],
                      "slides": [songs[i]["slides"] for i in g], "first": seed["first"].split("\n")[0][:60],
                      "related": sorted(songs[groups[r][0]]["file"] for r in related[gi])})
    for i in medley:
        items.append({"kind": "medley", "files": [songs[i]["file"]], "names": [songs[i]["name"]],
                      "slides": [songs[i]["slides"]], "first": songs[i]["first"].split("\n")[0][:60]})
    for i, s in enumerate(songs):
        if not sets[i] and i not in medley:
            items.append({"kind": "broken" if s.get("broken") else "empty", "files": [s["file"]], "names": [s["name"]],
                          "slides": [s["slides"]], "first": s.get("first", "")[:60]})
    for it in items:
        it["key"] = sort_key(it["first"] or it["names"][0])
    items.sort(key=lambda it: it["key"])
    json.dump(items, open(os.path.join(HERE, "inventory.json"), "w", encoding="utf-8"), ensure_ascii=True, indent=0)
    c = collections.Counter(it["kind"] for it in items)
    print(dict(c), "| files:", sum(len(it["files"]) for it in items), "| songs with copies:",
          sum(1 for it in items if it["kind"] == "song" and len(it["files"]) > 1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
