"""Batch 42: the two contemporary praise sets the user pasted on Monday 7 Dec 2026
(service-list-2026-12-07-contemporary-praise.txt), for the playlists "CONTEMPORARY PRAISE 1" and "CONTEMPORARY PRAISE 2".

New songs are made from the list. Songs already in DCHQ Songs v2 are used as they are when the list sings them as they
stand, and updated in place (same presentation id) when the list adds or changes words. Lines the list writes out more
than once are written once and repeated by the "Default" arrangement. Parts the list leaves out stay in the song, at
the end of the arrangement, so nothing is hidden from the operator.

    python batch42.py              -> writes batch-42.json (then: python verify_list.py batch-42.json)
    python batch42.py --build      -> also builds out/batch-42/*.pro and checks them (library untouched)
    python batch42.py --install    -> also installs: new songs copied in (never over a file), updated songs replaced
                                      only if the library file is byte for byte the one read when batch-42.json was
                                      written (old files backed up to out/batch-42/replaced)
    python batch42.py --playlists  -> makes/fills the two playlists through ProPresenter's API (a few light calls)
"""
import copy
import hashlib
import json
import os
import shutil
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_v2 import make_song, safe_name, LIBRARY   # noqa: E402
from rebuild_fixed import keep_id                    # noqa: E402
from proread import read_pro                         # noqa: E402

LIST = "service-list-2026-12-07-contemporary-praise.txt"
OUT = os.path.join(HERE, "out", "batch-42")
BACKUP = os.path.join(OUT, "replaced")
API = "http://127.0.0.1:1025"
NEW_NOTE = "New song from the contemporary praise sets the user pasted on 7 Dec 2026 (not in DCHQ Songs v2 before)."


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def P(name, slides, notes=None):
    p = {"name": name, "slides": slides}
    if notes:
        p["notes"] = notes
    return p


def song(title, sections, parts, order, changes, check=(), details=None, added=()):
    s = {"title": title, "from": [f"list:{x}" for x in sections], "list_file": LIST, "details": details or {},
         "parts": parts, "order": order, "changes": [NEW_NOTE] + list(changes), "check": list(check)}
    if added:
        s["added_words"] = list(added)
    return s


def update(batch, title, sections, parts, order, changes, check=()):
    """A song already in the library, rebuilt to the list (same title, same presentation id)."""
    s = copy.deepcopy(next(x for x in json.load(open(os.path.join(HERE, batch), encoding="utf-8")) if x["title"] == title))
    lib = os.path.join(LIBRARY, safe_name(title) + ".pro")
    s["from"] = [f"v2:{safe_name(title)}.pro"] + [f"list:{x}" for x in sections]
    s["list_file"] = LIST
    s["replaces"] = safe_name(title) + ".pro"
    s["source_batch"] = batch
    s["library_parts"] = copy.deepcopy(s["parts"])   # as built before: checked against the library file's words
    s["library_sha256"] = sha(lib)                   # install only over this exact file
    s["parts"] = parts
    s["order"] = order
    s["changes"] = [f"7 Dec 2026: updated to the contemporary praise sets ({LIST}, section {', '.join(sections)})."] + list(changes)
    s["check"] = list(check)
    return s


ONE, TWO = [], []

# ---- CONTEMPORARY PRAISE 1 (1st praise, Rock) -------------------------------------------------------------------
ONE.append(song(
    "When I Think About Jesus (I Could Dance All Night)", ["cp1-chant"],
    [P("Chorus", ["When I think about Jesus\nWhat He's done for me", "When I think about Jesus\nHow He set me free",
                  "I could dance, dance, dance, dance\nDance, dance, dance all night"],
       ["", "", "Leader's cue at the end (not on the screens): Say"])],
    ["Chorus"],
    ["The chant that opens the first set. Two lines a slide, as the list has them; the leader's \"(Say)\" moved to "
     "the notes. \"(I Could Dance All Night)\" added to the title so the operator finds it by either line."],
    ["Is there more to this chant than these six lines?"]))

ONE.append(update(
    "batch-12.json", "I Have Come to Give You Back", ["cp1-1"],
    [P("Verse 1", ["I have come to give back to You\nI have come to say thank You Lord"]),
     P("Chorus", ["Take all the praise, take all the praise\nYou deserve"]),
     P("Tag", ["Take all the praise, take all the praise\nYes, I have come to say thank You Lord"])],
    ["Verse 1", "Verse 1", "Chorus", "Tag"],
    ["Verse 1 as the list sings it: \"I have come to give back to You / I have come to say thank You Lord\", written "
     "once and sung twice by the arrangement. It replaces the two near-copies in the old song (\"Yes I have come...\" "
     "and the mistyped \"I have to come...\").",
     "Chorus as the list sings it: \"Take all the praise, take all the praise / You deserve\" (the old slide had "
     "\"take all the praise\" three times).",
     "The old ending \"Take all the praise, take all the praise / Yes, I have come to say thank You Lord\", which the "
     "list leaves out, is now a Tag at the end of the arrangement."],
    ["The list sings \"I have come to say thank You Lord\"; the old copy had \"Yes, I have come...\". The list's words are "
     "now on the screen. Right?",
     "The list's chorus has \"take all the praise\" twice before \"You deserve\"; the old copy had it three times. "
     "The list's way is now on the screen. Right?"]))

ONE.append(song(
    "You've Done Everything for Me", ["cp1-2"],
    [P("Chorus", ["You've done everything for me\nYou've done everything for me",
                  "You've done everything for me\nSo we give You the glory"], ["Sung 3 times", ""]),
     P("Chorus 2", ["What have You not done for me\nWhat have You not done for me",
                    "I give You the glory\nYou have done so much for me"])],
    ["Chorus", "Chorus 2"],
    ["The list writes \"You've done everything for me\" seven times, then \"So we give you the glory\". Written once: "
     "the first slide is sung 3 times (in its notes), then the line once more with the glory line.",
     "\"You\" with a capital for the Lord."],
    ["The first slide says \"Sung 3 times\" (the list has the line 7 times). Right?",
     "Part names: \"What have You not done for me\" as Chorus 2. Right?"]))

ONE.append(song(
    "What Shall I Say Unto My Father (Thank You Lord)", ["cp1-3"],
    [P("Verse 1", ["What shall I say\nUnto my Father?", "All I have to say\nIs thank You Lord!"]),
     P("Chorus", ["Thank You Lord!\nThank You Lord!", "All I have to say\nIs thank You Lord!"])],
    ["Verse 1", "Chorus"],
    ["The list's \"THANK YOU LORD!!!\" written \"Thank You Lord!\": the theme already shows the words in capitals, and "
     "one \"!\" is enough. Title from the lyrics (\"Unto my Father\"); the heading said \"unto the Lord\"."],
    ["Part names: \"What shall I say\" as Verse 1, \"Thank You Lord!\" as Chorus. Right?"]))

ONE.append(song(
    "Excess Love (Jesus, You Love Me Too Much)", ["cp1-4"],
    [P("Chorus", ["Jesus, You love me too much, oh\nToo much, oh, too much, oh, excess love, oh"])],
    ["Chorus"] * 4,
    ["Real title Excess Love (Mercy Chinwo, 2018, from a web search); the list's first line kept in brackets so the "
     "operator finds it either way.",
     "The list has the two lines four times: written once, the arrangement sings them four times."],
    ["Only the chorus is in the list (the published song also has verses). Add them?"],
    details={"artist": "Mercy Chinwo", "year": 2018}))

ONE.append(song(
    "Can't Stop Praising His Name", ["cp1-5"],
    [P("Chorus", ["Can't stop praising His name\nI just can't stop praising His name",
                  "I just can't stop praising His name\nJesus"]),
     P("Tag", ["Jesus\nHallelujah, Jesus\nPraising His name"])],
    ["Chorus", "Tag"],
    ["Two lines a slide, as the list has them; the closing \"Jesus / Hallelujah, Jesus / Praising His name\" is a Tag."],
    ["Part names: the closing \"Jesus, hallelujah Jesus\" lines as a Tag. Right?"]))

ONE.append(song(
    "You Are Good and We Worship You", ["cp1-6"],
    [P("Chorus", ["You are good and we worship You"])],
    ["Chorus", "Chorus"],
    ["The list has the line twice: written once, sung twice by the arrangement. \"You\" with a capital for the Lord.",
     "Not the library's \"You Are Good (Your Mercy Is Forever)\" or the other \"You Are Good\" songs (other words)."],
    ["Only one line in the list. Is there more to it?"]))

ONE.append(song(
    "Hallelujah, We Praise Your Name", ["cp1-7"],
    [P("Chorus", ["Hallelujah, hallelujah, hallelujah\nWe praise Your name"],
       ["Modulation: the key goes up each time (the list: \"modulation 3ce\")"])],
    ["Chorus"] * 3,
    ["\"(repeat)\" and \"(modulation 3ce)\" taken off the slide: the arrangement sings it three times, and the "
     "modulation is in the notes for the operator."],
    ["Three times, the key going up each time: right? (the list says \"repeat\" and \"modulation 3ce\")."]))

# ---- CONTEMPORARY PRAISE 2 (2nd praise, Amapiano) ---------------------------------------------------------------
TWO.append(song(
    "Let Everything That Has Breath, Praise the Lord", ["cp2-chant", "cp2-chant-b", "cp2-chant-c"],
    [P("Chorus", ["Let everything that has breath\nPraise the Lord"]),
     P("Call/Response", ["Let everything that has breath\nPraise the Lord, praise the Lord"],
       ["Call: Let everything that has breath; Response: Praise the Lord, praise the Lord. "
        "In the second contemporary praise set this call comes back after \"He Has Done Great Things\" and after "
        "\"Jehovah Nissi\""])],
    ["Chorus", "Chorus", "Call/Response"],
    ["The chant that opens the second set: \"(repeat)\" became Chorus, Chorus. The list calls it twice more between "
     "songs as \"Let everything that has breath / Praise the Lord, praise the Lord\": that is the Call/Response part, "
     "so the playlist needs the chant only once.",
     "The list's \"breathe\" written \"breath\" (the noun, as in Psalm 150:6)."],
    ["The playlist has the chant once, at the top; the operator goes back to it for the two later calls. Or should it "
     "be in the playlist at each of the three places?"],
    added=["breath"]))

TWO.append(song(
    "You Are Good (Lord, You Are Good)", ["cp2-1"],
    [P("Verse 1", ["Lord, You are good\nAnd Your mercy endureth forever",
                   "People from every nation and tongue\nFrom generation to generation"], ["Sung 2 times", ""]),
     P("Chorus", ["We worship You\nHallelujah, hallelujah", "We worship You for who You are"]),
     P("Bridge", ["You are good all the time\nAll the time You are good"])],
    ["Verse 1", "Chorus", "Bridge", "Bridge"],
    ["Real title You Are Good (Israel Houghton, 2001; Israel & New Breed), from a web search; the list's first words "
     "kept in brackets. Not the library's other \"You Are Good\" songs.",
     "\"Lord, You are good / And Your mercy endureth forever\" is sung twice (in the notes); \"You are good all the "
     "time\" twice by the arrangement. \"You\" with a capital for the Lord."],
    ["Part names: \"Lord, You are good\" as Verse 1, \"We worship You\" as Chorus, \"You are good all the time\" as "
     "Bridge. Right?"],
    details={"author": "Israel Houghton", "artist": "Israel & New Breed", "year": 2001}))

TWO.append(update(
    "batch-13.json", "Bless His Holy Name (Bless the Lord, Oh My Soul)", ["cp2-2"],
    [P("Verse 1", ["I will bless the Lord, oh my soul\nAnd all that is within me", "Bless His holy name"]),
     P("Chorus", ["He has done great things\nHe has done great things", "He has done great things\nBless His holy name"]),
     P("Tag", ["Hallelujah, hallelujah"]),
     P("Bridge", ["Lord, You're worthy of the glory and the honor\nHallelu", "Can't stop praising\nCan't stop dancing",
                  "Been too good, Lord\nHallelu"], ["Sung 2 times", "", ""]),
     P("Vamp", ["Lord, You're worthy, yes You're worthy\nYou're so worthy, Hallelu"])],
    ["Chorus", "Chorus", "Bridge", "Verse 1", "Tag", "Vamp"],
    ["The list calls it \"He has done great things / Lord you're worthy\": the Chorus twice, then the Bridge.",
     "\"Can't stop praising / Can't stop dancing\" added to the Bridge from the list, before \"Been too good, Lord / "
     "Hallelu\" (now on two lines). The list confirms \"Been too good, Lord\" (no word missing).",
     "\"Lord, You're worthy, yes You're worthy\", which the list leaves out, is now a Vamp at the end; Verse 1 and the "
     "Tag, which the list also leaves out, follow the list's parts in the arrangement."],
    ["The library also has \"Lord, You're Worthy (Hallelu)\" on its own, with the same Bridge lines. Keep both?"]))

TWO.append(song(
    "You Surround Me with Many Victories (Jehovah Nissi)", ["cp2-4"],
    [P("Chorus", ["You surround me with many victories\nJehovah Nissi, You're my banner",
                  "You go before me, You fight my battles\nJehovah Nissi, Jehovah Nissi"],
       ["", "Ad-lib in the list (not on the screens): that is who You are"])],
    ["Chorus", "Chorus"],
    ["The list has the four lines twice: written once, sung twice by the arrangement. The two \"Jehovah Nissi\" lines "
     "at the end of each time share one line. \"(that is who You are)\" moved to the notes.",
     "No published title or writer found (one web search), so the title is the first line."],
    ["Is \"that is who You are\" sung by everyone? Then it should be on the screen."]))

TWO.append(update(
    "batch-3.json", "Praise (As Long As I'm Breathing)", ["cp2-5"],
    [P("Intro", ["Let everything that has breath\nPraise the Lord"]),
     P("Verse 1", ["I'll praise in the valley\nPraise on the mountain", "I'll praise when I'm sure\nAnd praise when I'm doubting",
                   "I'll praise when outnumbered\nPraise when surrounded", "'Cause praise is the water\nMy enemies drown in"],
       ["Ad-lib (not on the screens): yeah", "Ad-lib (not on the screens): yes, sir", "", ""]),
     P("Pre-Chorus", ["As long as I'm breathing\nI've got a reason to"]),
     P("Chorus", ["Praise the Lord (c'mon)\nOh, my soul", "(So I'm gonna) praise the Lord\nOh, my soul (oh)",
                  "I won't be quiet, my God is alive\nSo how could I keep it inside?", "Praise the Lord\nOh, my soul"])],
    ["Intro", "Verse 1", "Pre-Chorus", "Pre-Chorus", "Chorus"],
    ["New Verse 1 from the list: \"I'll praise in the valley... My enemies drown in\", four slides; the ad-libs \"(yeah)\" "
     "and \"(yes, sir)\" in the notes.",
     "\"Let everything that has breath / Praise the Lord\" renamed Intro (it was Verse 1), since the song now has its "
     "real verse. Arrangement as before, with the verse after the Intro. The Chorus stays as it was."],
    ["The list writes \"praise is the water\"; the published words may be \"waters\". Kept as the list has it. Confirm."]))

TWO.append(song(
    "Every Praise", ["cp2-6"],
    [P("Chorus", ["Every praise is to our God\nEvery word of worship, with one accord", "Every praise, every praise\nIs to our God",
                  "Sing hallelujah to our God\nGlory, hallelujah is due our God", "Every praise, every praise\nIs to our God"])],
    ["Chorus"],
    ["Hezekiah Walker's Every Praise (2013; writers Hezekiah Walker and John David Bratton), from a web search.",
     "Two lines a slide, as the list has them. \"Every praise, every praise / Is to our God\" is on two slides on "
     "purpose: the song sings it twice, after different lines."],
    ["Only the chorus is in the list. Add the verse?"],
    details={"author": "Hezekiah Walker, John David Bratton", "artist": "Hezekiah Walker", "year": 2013}))

TWO.append(song(
    "Clap Your Hands If You Love Jesus (Yes, I Love Him)", ["cp2-clap"],
    [P("Chorus", ["Clap your hands if you love Jesus\nClap your hands if you really love Jesus"],
       ["The list marks this chant 3x"]),
     P("Vamp", ["Yes, I love Him\nI really, really love Him"])],
    ["Chorus", "Chorus", "Vamp", "Vamp", "Vamp"],
    ["The list's two Chorus lines twice and \"Yes I love Him - I really really love Him\" three times: each written "
     "once, the arrangement sings them that many times. The dash became a line break.",
     "The same lines are Vamps of \"The Victory Is Ours (As We Sing Unto Jesus)\", but the list sings them as a chant "
     "of their own, so it is a short song of its own (The Victory Is Ours is unchanged)."],
    ["\"3x\" in the list: the whole chant three times? (The arrangement sings it once; the notes say 3x.)"]))

TWO.append(update(
    "batch-33.json", "We Give You All the Glory, We Worship Our Lord", ["cp2-7"],
    [P("Chorus", ["We give You all the glory\nWe worship You, our Lord", "You are worthy to be praised"])],
    ["Chorus"],
    ["\"We worship our Lord\" became \"We worship You, our Lord\", and \"You are worthy to be praised\" was added, as the "
     "list sings it (the same words as this song in the library's medley \"We Give You All the Glory, Jesus Christ...\")."],
    ["The title still says \"We Worship Our Lord\" (kept, so it is found as before). Rename it \"We Give You All the "
     "Glory\"?"]))

USED_AS_IS = {   # in the playlists, not rebuilt: the list sings them as they stand (questions go to REVIEW.md)
    "Forever and Ever": "The list sings only the chorus (\"my God, You are good\"; the library says \"Our God, You are "
                        "good\", kept). Its arrangement starts with the chorus five times, as the list sings it.",
    "I Will Sing of Your Mercy and Your Love": "The list sings only the chorus (\"Oh oh oh, glory to Your name / I shout it "
                                               "loud\"), twice; the song's own arrangement (verse twice, chorus twice) is kept.",
    "Goodness of God (I Love You Lord)": "The list sings only the chorus, the same words (\"'Cause\" / \"And\" at the start "
                                         "of the list's lines and the ad-lib \"(Oh, yes, You have)\" are not on the slides). "
                                         "The song's own arrangement is kept.",
}

PLAYLISTS = {
    "CONTEMPORARY PRAISE 1": [s["title"] for s in ONE] + ["Forever and Ever", "I Will Sing of Your Mercy and Your Love"],
    "CONTEMPORARY PRAISE 2": [TWO[0]["title"], TWO[1]["title"], TWO[2]["title"], "Goodness of God (I Love You Lord)"]
    + [s["title"] for s in TWO[3:]],
}


def same_text(parts, path):
    got = [(g["name"], [" ".join(t for _, t in sl["texts"]).replace("\n", " ") for sl in g["slides"]]) for g in read_pro(path)["groups"]]
    want = [(p["name"], [t.replace("\n", " ") for t in p["slides"]]) for p in parts]
    return got == want


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        txt = r.read().decode("utf-8")
    return json.loads(txt) if txt.strip() else None


def playlists():
    libs = call("GET", "/v1/libraries")
    lib = next(x for x in libs if x["name"] == "DCHQ Songs v2")
    items = call("GET", f"/v1/library/{lib['uuid']}")["items"]
    by_name = {x["name"]: x for x in items}
    have = {p["id"]["name"]: p for p in call("GET", "/v1/playlists")}
    for name, titles in PLAYLISTS.items():
        missing = [t for t in titles if safe_name(t) not in by_name]
        assert not missing, f"{name}: ProPresenter does not list these yet: {missing}"
        if name not in have:
            call("POST", "/v1/playlists", {"name": name, "type": "playlist"})
            have = {p["id"]["name"]: p for p in call("GET", "/v1/playlists")}
        uid = have[name]["id"]["uuid"]
        body = [{"id": {"uuid": by_name[safe_name(t)]["uuid"], "name": safe_name(t), "index": i}, "type": "presentation",
                 "is_hidden": False, "is_pco": False} for i, t in enumerate(titles)]
        call("PUT", f"/v1/playlist/{uid}", body)
        got = [x["id"]["name"] for x in call("GET", f"/v1/playlist/{uid}")["items"]]
        assert got == [safe_name(t) for t in titles], (name, got)
        print(f"playlist {name}: {len(got)} songs")
        for t in got:
            print("   ", t)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    b = ONE + TWO
    if "--playlists" in sys.argv:
        playlists()
        sys.exit(0)
    for t in USED_AS_IS:
        assert os.path.exists(os.path.join(LIBRARY, safe_name(t) + ".pro")), t
    if not any(a in sys.argv for a in ("--build", "--install")):
        for s in b:   # the updates start from the library's own words: check the batch files still describe those files
            if s.get("replaces"):
                assert same_text(s["library_parts"], os.path.join(LIBRARY, s["replaces"])), f"library file differs from {s['source_batch']}: {s['replaces']}"
        json.dump(b, open(os.path.join(HERE, "batch-42.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump({"playlists": PLAYLISTS, "used_as_is": USED_AS_IS}, open(os.path.join(HERE, "playlists-2026-12-07.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("wrote batch-42.json:", len(b), "songs,", sum(1 for s in b if s.get("replaces")), "of them updates")
        sys.exit(0)
    b = json.load(open(os.path.join(HERE, "batch-42.json"), encoding="utf-8"))   # build exactly what was verified
    os.makedirs(OUT, exist_ok=True)
    for s in b:
        data = make_song(s)
        if s.get("replaces"):
            data = keep_id(data, os.path.join(LIBRARY, s["replaces"]))
        f = os.path.join(OUT, safe_name(s["title"]) + ".pro")
        open(f, "wb").write(data)
        p = read_pro(f)
        got = [(g["name"], len(g["slides"])) for g in p["groups"]]
        want = [(x["name"], len(x["slides"])) for x in s["parts"]]
        assert got == want, (s["title"], got, want)
        assert p["arrangements"] and p["arrangements"][0]["order"] == s["order"], (s["title"], p["arrangements"])
        if s.get("replaces"):
            assert p["uuid"] == read_pro(os.path.join(LIBRARY, s["replaces"]))["uuid"]
        print("built", os.path.basename(f), got)
    if "--install" in sys.argv:
        new = [s for s in b if not s.get("replaces")]
        clash = [s["title"] for s in new if os.path.exists(os.path.join(LIBRARY, safe_name(s["title"]) + ".pro"))]
        assert not clash, f"not installed: already in the library: {clash}"
        changed = [s["replaces"] for s in b if s.get("replaces") and sha(os.path.join(LIBRARY, s["replaces"])) != s["library_sha256"]]
        assert not changed, f"not installed: changed in ProPresenter since batch-42.json was written: {changed}"
        os.makedirs(BACKUP, exist_ok=True)
        for s in b:
            f = safe_name(s["title"]) + ".pro"
            if s.get("replaces"):
                shutil.copy2(os.path.join(LIBRARY, s["replaces"]), os.path.join(BACKUP, s["replaces"]))
            shutil.copy2(os.path.join(OUT, f), os.path.join(LIBRARY, f))
            print("replaced" if s.get("replaces") else "installed", f)
        print("old files kept in", BACKUP)
