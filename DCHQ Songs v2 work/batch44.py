"""Batch 44: the Hausa worship set the user pasted on Tuesday 8 Dec 2026 (service-list-2026-12-08-hausa-worship.txt),
key F#, for a new playlist "Hausa Worship".

Three new songs; song 2 ("Ubangiji Yesu / Na baka godiya / Sarkin duniya / Na gode") is the library's
"Ubangiji (Sovereign God)", used as it is. Same layout as batch 43: native lines keep their English meaning in brackets
(Praise Lyrics leaves bracketed words off the big screen), short call/response pairs with the meaning on the same line.

    python batch44.py              -> writes batch-44.json (then: python verify_list.py batch-44.json)
    python batch44.py --build      -> also builds out/batch-44/*.pro and checks them (library untouched)
    python batch44.py --install    -> also installs them (never over a file)
    python batch44.py --playlists  -> makes and fills the playlist through ProPresenter's API (a few light calls)
    python batch44.py --record     -> adds batch 44 to progress.json and REVIEW.md
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_v2 import make_song, safe_name, LIBRARY   # noqa: E402
from proread import read_pro                         # noqa: E402
from batch43 import P, call                          # noqa: E402
import safejson                                      # noqa: E402

LIST = "service-list-2026-12-08-hausa-worship.txt"
OUT = os.path.join(HERE, "out", "batch-44")
NEW_NOTE = "New song from the Hausa worship set the user pasted on 8 Dec 2026 (not in DCHQ Songs v2 before)."
KEPT = "Native words spelled as the list has them; only capitals and spacing tidied."
PLAYLIST = "Hausa Worship"


def song(title, sections, parts, order, changes, check=()):
    return {"title": title, "from": [f"list:{x}" for x in sections], "list_file": LIST, "details": {},
            "parts": parts, "order": order, "changes": [NEW_NOTE] + list(changes), "check": list(check)}


SONGS = []

SONGS.append(song(
    "Yahweh, Godiya Garai Ka (You Alone Deserve Our Thanksgiving)", ["w-1"],
    [P("Chorus", ["Yahweh, eh, eh, eh\nGodiya garai ka\n(You alone deserve our thanksgiving)"])],
    ["Chorus"],
    ["\"Yahweh.. eh.. eh.. eh\" written \"Yahweh, eh, eh, eh\".", KEPT],
    ["Hausa spelling kept as typed: \"Godiya garai ka\". Should it be \"Godiya gare Ka\"?"]))

UBANGIJI = "Ubangiji (Sovereign God)"   # song 2: used as it is (see USED_AS_IS)

SONGS.append(song(
    "Sabon Rai Ka Ba Ni (New Life You Gave to Me)", ["w-3"],
    [P("Chorus", ["Sabon rai ka ba ni (New life You gave to me)\nNa gode (Thank You Lord)\n"
                  "Ceto ka ba ni (Salvation You gave to me)\nNa gode (Thank You Lord)",
                  "Nasara ka ba ni (Victory You gave to me)\nNa gode (Thank You Lord)\n"
                  "Abokane ka ba ni (Good friends, You have given to me)\nNa gode (Thank You Lord)"],
       ["Leader: the \"ka ba ni\" lines; All: Na gode", "Leader: the \"ka ba ni\" lines; All: Na gode"]),
     P("Call/Response", ["Sujada ne na ke (Worship is all I bring my Lover)\nSujada, sujada (Worship, worship)",
                         "Godiya ne na ke (My thanksgiving is all I bring my Lover)\nGodiya, godiya (Thanks, thanks)"],
       ["Call: Sujada ne na ke; Response: Sujada, sujada", "Call: Godiya ne na ke; Response: Godiya, godiya"])],
    ["Chorus", "Call/Response"],
    ["The four \"ka ba ni\" lines, each answered \"Na gode\", are two slides (two gifts a slide), each line with its "
     "meaning, as in \"Ko Mai Na Naka Ne\".",
     "\"Call:\" and \"Rsp:\" moved to the notes; the Sujada and Godiya calls are the Call/Response part.", KEPT],
    ["Part names: the \"ka ba ni / Na gode\" lines as the Chorus, \"Sujada ne na ke\" as Call/Response. Right?"]))

SONGS.append(song(
    "Ga Shi Nan (The King of Glory Is Here)", ["w-4"],
    [P("Chorus", ["Ga shi nan\nGa mu nan\nSarki aljana yanana\n(The King of glory is here)"]),
     P("Chorus 2", ["Sarkin sarakuna\n(King of glory)\nYa na nan, ya na nan, ya na nan\n(He is here)"],
       ["\"Ya na nan\" is sung 3 times"])],
    ["Chorus", "Chorus 2"],
    ["\"Ya na nan\", three lines in the list, written once on one line: \"Ya na nan, ya na nan, ya na nan\".", KEPT],
    ["Hausa spelling kept as typed: \"Sarki aljana yanana\". Should it be \"Sarkin aljanna yana nan\"?",
     "\"Sarkin sarakuna\" keeps the list's meaning \"(King of glory)\"; word for word it is \"King of kings\". Change it?"]))

USED_AS_IS = {
    UBANGIJI: "Song 2 of the set. The library's words are the list's (\"Nabaka godiya\" / \"Nagode\" written as one word) "
              "and are kept, with the library's meanings: \"Sovereign God\", \"Jesus\", \"I give You thanks\", \"The King of "
              "all the Earth\", \"Thank You\". The list's meanings are \"Lord Jesus\", \"We give you thanks\", \"King of all "
              "the earth\", \"Thank You Sir\".",
}
CONFIRM_AS_IS = {
    UBANGIJI: "Keep the library's meanings, or change them to the list's (\"Lord Jesus\", \"We give You thanks\", \"Thank You Sir\")?",
}

ORDER = [SONGS[0]["title"], UBANGIJI, SONGS[1]["title"], SONGS[2]["title"]]


def playlist():
    libs = call("GET", "/v1/libraries")
    lib = next(x for x in libs if x["name"] == "DCHQ Songs v2")
    by_name = {x["name"]: x for x in call("GET", f"/v1/library/{lib['uuid']}")["items"]}
    missing = [t for t in ORDER if safe_name(t) not in by_name]
    assert not missing, f"ProPresenter does not list these yet: {missing}"
    have = {p["id"]["name"]: p for p in call("GET", "/v1/playlists")}
    if PLAYLIST not in have:
        call("POST", "/v1/playlists", {"name": PLAYLIST, "type": "playlist"})
        have = {p["id"]["name"]: p for p in call("GET", "/v1/playlists")}
    uid = have[PLAYLIST]["id"]["uuid"]
    before = [x["id"]["name"] for x in call("GET", f"/v1/playlist/{uid}")["items"]]
    assert not before, f"{PLAYLIST} already has songs: {before}"
    body = [{"id": {"uuid": by_name[safe_name(t)]["uuid"], "name": safe_name(t), "index": i}, "type": "presentation",
             "is_hidden": False, "is_pco": False} for i, t in enumerate(ORDER)]
    call("PUT", f"/v1/playlist/{uid}", body)
    got = [x["id"]["name"] for x in call("GET", f"/v1/playlist/{uid}")["items"]]
    assert got == [safe_name(t) for t in ORDER], got
    print(f"playlist {PLAYLIST}: {len(got)} songs")
    for t in got:
        print("   ", t)
    print("all playlists:", [p for p in have])


def record():
    b = json.load(open(os.path.join(HERE, "batch-44.json"), encoding="utf-8"))
    pp = os.path.join(HERE, "progress.json")
    prog = json.load(open(pp, encoding="utf-8"))
    assert "44" not in prog["batches"], "batch 44 is already in progress.json"
    prog["batches"]["44"] = {"songs": [s["title"] for s in b], "installed": True,
                             "source": f"{LIST} (the Hausa worship set the user pasted on 8 Dec 2026 ~17:15); no old library files",
                             "used_as_is": USED_AS_IS, "playlists": {PLAYLIST: ORDER}}
    safejson.dump(prog, pp)
    L = ["", "## Batch 44 (Hausa worship set, added 8 Dec 2026)", "",
         f"Made from the Hausa worship set the user pasted (saved in {LIST}), not from old copies. New playlist "
         f"\"{PLAYLIST}\" ({len(ORDER)} songs, key F#) made in ProPresenter, in the list's order.", "",
         "New songs: " + "; ".join(s["title"] for s in b) + ".", "",
         "Used as it is: " + "; ".join(USED_AS_IS) + ".", ""]
    for s in b:
        if s["check"]:
            L.append(f"**{s['title']}**")
            L += [f"- Confirm: {c}" for c in s["check"]]
            L.append("")
    for t, note in USED_AS_IS.items():
        L += [f"**{t}** (used as it is)", f"- Note: {note}", f"- Confirm: {CONFIRM_AS_IS[t]}", ""]
    rp = os.path.join(HERE, "REVIEW.md")
    text = open(rp, encoding="utf-8").read().rstrip("\n") + "\n" + "\n".join(L).rstrip("\n") + "\n"
    open(rp, "w", encoding="utf-8").write(text)
    print("recorded batch 44:", len(b), "songs;", sum(len(s["check"]) for s in b) + len(CONFIRM_AS_IS), "things to confirm")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--playlists" in sys.argv:
        playlist()
        sys.exit(0)
    if "--record" in sys.argv:
        record()
        sys.exit(0)
    for t in USED_AS_IS:
        assert os.path.exists(os.path.join(LIBRARY, safe_name(t) + ".pro")), t
    if not any(a in sys.argv for a in ("--build", "--install")):
        json.dump(SONGS, open(os.path.join(HERE, "batch-44.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote batch-44.json:", len(SONGS), "songs")
        sys.exit(0)
    b = json.load(open(os.path.join(HERE, "batch-44.json"), encoding="utf-8"))   # build exactly what was verified
    os.makedirs(OUT, exist_ok=True)
    for s in b:
        f = os.path.join(OUT, safe_name(s["title"]) + ".pro")
        open(f, "wb").write(make_song(s))
        p = read_pro(f)
        got = [(g["name"], len(g["slides"])) for g in p["groups"]]
        want = [(x["name"], len(x["slides"])) for x in s["parts"]]
        assert got == want, (s["title"], got, want)
        assert p["arrangements"] and p["arrangements"][0]["order"] == s["order"], (s["title"], p["arrangements"])
        print("built", os.path.basename(f), got)
    if "--install" in sys.argv:
        clash = [s["title"] for s in b if os.path.exists(os.path.join(LIBRARY, safe_name(s["title"]) + ".pro"))]
        assert not clash, f"not installed: already in the library: {clash}"
        for s in b:
            f = safe_name(s["title"]) + ".pro"
            shutil.copy2(os.path.join(OUT, f), os.path.join(LIBRARY, f))
            print("installed", f)
