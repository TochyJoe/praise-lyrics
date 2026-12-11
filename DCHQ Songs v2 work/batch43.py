"""Batch 43: the two Hausa praise sets the user pasted on Tuesday 8 Dec 2026 (service-list-2026-12-08-hausa-praise.txt),
for the playlists "First Service Praise" (the first set, in C#) and "Second Service Praise" (the second set).

All but one song are new: "Mu na godiya ga Allah" is the library's "Munna Godiya Ka Allah Ah", used as it is. The first
set's opening song and the second set's song 3 are one song ("Kai Kadai Ka Isa Yabo"): made once, in both playlists.
Lines the list writes out more than once are written once; native lines keep their English meaning in brackets on the
same slide (Praise Lyrics leaves bracketed words off the big screen).

    python batch43.py              -> writes batch-43.json (then: python verify_list.py batch-43.json)
    python batch43.py --build      -> also builds out/batch-43/*.pro and checks them (library untouched)
    python batch43.py --install    -> also installs them (never over a file)
    python batch43.py --playlists  -> fills the two playlists through ProPresenter's API (a few light calls)
    python batch43.py --record     -> adds batch 43 to progress.json and REVIEW.md
"""
import json
import os
import shutil
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_v2 import make_song, safe_name, LIBRARY   # noqa: E402
from proread import read_pro                         # noqa: E402
import safejson                                      # noqa: E402

LIST = "service-list-2026-12-08-hausa-praise.txt"
OUT = os.path.join(HERE, "out", "batch-43")
API = "http://127.0.0.1:1025"
NEW_NOTE = "New song from the Hausa praise sets the user pasted on 8 Dec 2026 (not in DCHQ Songs v2 before)."
KEPT = "Native words spelled as the list has them; only capitals and spacing tidied."


def P(name, slides, notes=None):
    p = {"name": name, "slides": slides}
    if notes:
        p["notes"] = notes
    return p


def song(title, sections, parts, order, changes, check=(), added=()):
    s = {"title": title, "from": [f"list:{x}" for x in sections], "list_file": LIST, "details": {},
         "parts": parts, "order": order, "changes": [NEW_NOTE] + list(changes), "check": list(check)}
    if added:
        s["added_words"] = list(added)
    return s


KAI_KADAI = song(
    "Kai Kadai Ka Isa Yabo (You Alone Deserve the Praise)", ["h1-1", "h2-3"],
    [P("Chorus", ["Kai kadai, Ubangiji\n(Only You, my Lord)\nKai kadai ka isa yabo\n(You alone deserve all the praise)"]),
     P("Chorus 2", ["Yesu, mun gode maka yau\n(Jesus, we thank You)\nUbangiji, Kai kadai ka isa yabo\n(Lord, You alone deserve all the praise)"],
       ["The first Hausa praise set sings only this part (its opening song)"])],
    ["Chorus", "Chorus 2"],
    ["One song in both sets: the first set opens with \"Yesu mungode ma ka yau / Ubangiji Kai kadai ka isa yabo\", and the "
     "second set's song 3 sings \"Kai kadai\" first, then the same lines. Made once, in both playlists.",
     "\"Kai ka-dai\" written \"Kai kadai\" (the hyphen only showed the sung syllables). \"Yesu mungode ma ka yau\" "
     "(first set) written as the second set has it: \"Yesu, mun gode maka yau\".",
     "The second set's last line \"Kai kadai ka isa\" written whole, \"Kai kadai ka isa yabo\", as the first set has it.",
     "Meaning \"(Jesus, we thank You)\" from the first set (the second set has \"we are thankful Lord\").",
     KEPT],
    ["The first set spells it \"mungode ma ka yau\", the second \"mun gode maka yau\"; the second is on the slide. Right?",
     "The second set ends \"Kai kadai ka isa\" (no \"yabo\"); the slide says \"Kai kadai ka isa yabo\" as in the first set. Right?"])

ONE, TWO = [], []

# ---- First Service Praise (Hausa First Praise, C#) ----------------------------------------------------------------
ONE.append(KAI_KADAI)

ONE.append(song(
    "Godiya Ga Allah (Thank You Lord)", ["h1-2"],
    [P("Chorus", ["Godiya\nGodiya ga Allah\n(Thank You, Lord)",
                  "Mun ka wo godiya mu\nAgabar ka ya Yesu\n(We bring You our sacrifices of thanks)"])],
    ["Chorus"],
    ["The two lines and their meanings on two slides, as the list has them.", KEPT],
    ["Hausa spelling kept as typed: \"Mun ka wo godiya mu / Agabar ka ya Yesu\". Should it be \"Mun kawo godiyarmu / "
     "A gabanka ya Yesu\"?"]))

ONE.append(song(
    "Ko Mai Na Naka Ne (Everything I Have Is Yours)", ["h1-3"],
    [P("Chorus", ["Ko mai na naka ne, ya Yesu\n(Everything I have is Yours)",
                  "Yeshua Hamashiach\nKo mai na naka ne\n(Everything I have is Yours)"]),
     P("Call/Response", ["Alheri (Grace)\nMun gode (We thank You)\nKa ba ni (You gave us)\nMun gode (We thank You)",
                         "Salama (Peace of mind)\nMun gode (We thank You)\nKa ba ni (You gave us)\nMun gode (We thank You)"],
       ["Call: Alheri; Response: Mun gode; Call: Ka ba ni; Response: Mun gode",
        "Call: Salama; Response: Mun gode; Call: Ka ba ni; Response: Mun gode"])],
    ["Chorus", "Call/Response"],
    ["The list's four calls (Alheri, Ka ba ni, Salama, Ka ba ni), each answered \"Mun gode\", are two slides: one for "
     "grace, one for peace. \"Call:\" and \"Res:\" moved to the notes; the \"....\" after the calls taken out.",
     KEPT],
    ["\"Ka ba ni\" keeps the list's meaning \"(You gave us)\"; word for word it is \"You gave me\". Change it?"]))

ONE.append("Munna Godiya Ka Allah Ah (We Are Grateful to You, Oh Lord)")   # used as it is: see USED_AS_IS

ONE.append(song(
    "Do Wo We (Thank You Lord)", ["h1-5"],
    [P("Chorus", ["Do wo we\n(Thank You, Lord)"]),
     P("Verse 1", ["Ojo ki Chile\n(God of creation)\nNadugwa unwe\n(I give You glory)",
                   "Ugefileyi enenedu kidabuweno\n(Looking at the world, there's none like You)",
                   "Ojo odoba\n(Mighty God of glory)\nOdoba ogalagwu\n(Eternal Rock of Ages)",
                   "Ukpa ihiu chakaaa\nEdo wo we\n(All power is in Your hands)"])],
    ["Chorus", "Verse 1"],
    ["\"Do wo we\" as the Chorus and the list's \"Verse\" as Verse 1, two native lines a slide with their meanings.",
     "Meaning \"(Internal rock of ages)\" written \"(Eternal Rock of Ages)\": a slip in the list.",
     KEPT],
    ["After the verse, back to \"Do wo we\"? (The list shows it once, before the verse; the arrangement stops after "
     "the verse.)",
     "Meaning \"Internal rock of ages\" changed to \"Eternal Rock of Ages\". Right?"],
    added=["Eternal"]))

ONE.append(song(
    "Ye Ye Yesu Ya Ko Ma Lo (The Love of Christ Has No End)", ["h1-6"],
    [P("Chorus", ["Ye ye ooo\nYe ye Yesu ya ko ma lo\n(The love of Christ has no end)"]),
     P("Vamp", ["Yabo, yabo, yabo\n(Praise, praise, praise)"])],
    ["Chorus", "Vamp"],
    ["\"Yabo yabo yabo...\" is a Vamp (sung over and over); the \"...\" taken off the slide.", KEPT],
    ["Part names: \"Yabo, yabo, yabo\" as a Vamp. Right?"]))

ONE.append(song(
    "Ojo Kia Chubione Agba (God Who Takes Care of Us, Thank You)", ["h1-7"],
    [P("Chorus", ["Ojo kia chubione agba ooh\n(God who takes care of us, thank You)",
                  "Ewola eju ke do tewa wayini\n(Thank You for taking care of us until now)\nAchubione agba ooh\n(Care giver, thank You)"],
       ["Sung 2 times", ""])],
    ["Chorus"],
    ["\"- 2time\" taken off the slide: the first slide's notes say \"Sung 2 times\". The comma and full stop at the line "
     "ends taken out.",
     "Meaning \"(Thank for thanking care of us until now)\" written \"(Thank You for taking care of us until now)\": "
     "slips in the list.",
     KEPT],
    ["Meaning \"Thank for thanking care of us\" changed to \"Thank You for taking care of us\". Right?"],
    added=["taking"]))

ONE.append(song(
    "Yesu Shokwe Ga Mi Lo (Father, We Bring You Praise)", ["h1-8"],
    [P("Chorus", ["Oh ah, oh ah\nYesu shokwe ga mi lo\n(Father, we bring You praise)"])],
    ["Chorus"],
    ["Meaning \"(Fther we bring you priase)\" written \"(Father, we bring You praise)\": typing slips in the list.",
     "\"Oh ah....oh ah\" written \"Oh ah, oh ah\"."],
    ["The meaning says \"Father\" for \"Yesu\" (Jesus), as the list has it. Right?"],
    added=["Father", "praise"]))

ONE.append(song(
    "Ah Eh Wana Allah (This Kind God, Another One No De)", ["h1-9"],
    [P("Chorus", ["Ah eh, wana Allah\nBa bu wa ni kar ba ka\n(Ah eh, this kind God, another one no de)"])],
    ["Chorus"],
    ["The list's one long line split after \"wana Allah\", with its meaning under it.", KEPT],
    ["Hausa spelling kept as typed: \"wana Allah, ba bu wa ni kar ba ka\". Should it be \"Wannan Allah, babu wani kamar "
     "ka\"?"]))

# ---- Second Service Praise (second praise session, Hausa) ----------------------------------------------------------
TWO.append(song(
    "Ya Ubangiji Na, Allah Mun Gode (My Lord, We Are Grateful)", ["h2-1"],
    [P("Chorus", ["Ya Ubangiji na\n(My Lord)\nAllah, mun gode\n(Lord, we are grateful)",
                  "Mun gode Allah Uba\n(We are grateful, Lord)\nAllah, mun gode\n(Lord, we are grateful)"]),
     P("Verse 1", ["Shi ya sa chikin zuciyata\nChike da murna\n(You fill my heart with so much joy)",
                   "Allah Uba\n(My Lord and King)\nAllah, mun gode\n(Lord, we are grateful)"])],
    ["Chorus", "Verse 1"],
    ["The list's eight lines on four slides, each with its meaning. \"Shi ya sa chikin zuciyata / Chike da murna\" "
     "share one meaning line.", KEPT],
    ["Part names: \"Ya Ubangiji na\" as Chorus, \"Shi ya sa chikin zuciyata\" as Verse 1. Right?"]))

TWO.append(song(
    "Kaunar Yesu Ba Iyaka (The Love of Christ Has No End)", ["h2-2"],
    [P("Chorus", ["Hallelujah, hallelujah\nKaunar Yesu ba iyaka\n(The love of Christ is overwhelming, it has no end)"]),
     P("Verse 1", ["Yesu ya cece ni\n(The Lord saved me)\nBan biya komai ba\n(I didn't have to pay anything)",
                   "Yesu ya cece ni\n(The Lord saved me)\nYa wanke zunubai na\n(Washed away all my sin and poured out His love on me)"])],
    ["Chorus", "Verse 1"],
    ["\"Hallelujah, hallelujah / Kaunar Yesu ba iyaka\" as the Chorus, \"Yesu ya cece ni\" as Verse 1.",
     "The second \"(The Lord saved)\" written \"(The Lord saved me)\" like the first; \"pay a anything\" written "
     "\"pay anything\".", KEPT],
    ["After the verse, back to \"Hallelujah, hallelujah\"? (The list shows it once, before the verse.)"]))

TWO.append(KAI_KADAI)

TWO.append(song(
    "Yan Uwana, Alherin Allah Ne (It's the Grace of God)", ["h2-5"],
    [P("Call/Response", ["Yan uwana\nAlherin Yesu ne\nAlherin Allah ne\n(It's the grace of God)",
                         "Shi ya kawo mu yau\nShi ya kawo mu yau\n(That is what has brought us thus far)",
                         "Ba iyawan mu ba\nAlherin Allah ne\n(It is not by our power nor by our might)\n(It's the grace of God)",
                         "Ya kawo mu\nMuna godiya\n(That brought us)\n(We are eternally grateful)"],
       ["Call: Yan uwana, alherin Yesu ne; Response: Alherin Allah ne",
        "Call: Shi ya kawo mu yau; Response: the same",
        "Call: Ba iyawan mu ba; Response: Alherin Allah ne",
        "Call: Ya kawo mu, muna godiya (the list gives no response here)"])],
    ["Call/Response"],
    ["Call and response on one slide, call first, with the English meaning under them; \"Call-:\" and \"Res-:\" moved "
     "to the notes.",
     "The response \"Shi ya kawu mu yau\" written \"Shi ya kawo mu yau\", the same as the call; \"Ya ka-wo mu\" written "
     "\"Ya kawo mu\" (the hyphen only showed the sung syllables).", KEPT],
    ["The call says \"Alherin Yesu ne\", the response \"Alherin Allah ne\", as the list has them. Right?",
     "The response \"kawu\" written \"kawo\" like the call. Right?"]))

USED_AS_IS = {   # in the playlists, not rebuilt (questions go to REVIEW.md)
    "Munna Godiya Ka Allah Ah (We Are Grateful to You, Oh Lord)":
        "The first set's song 4. The library's words are kept: \"Munna godiya ka Allah ah / Muna godiya ga Yesu mu\" "
        "with the meanings \"We are grateful to You oh Lord / We are grateful to You our Lord\". The list writes \"Mu na "
        "godiya ga Allah\" and the meanings \"We thank You Lord / We thank You our Savior\".",
}
CONFIRM_AS_IS = {
    "Munna Godiya Ka Allah Ah (We Are Grateful to You, Oh Lord)":
        "The list writes \"Mu na godiya ga Allah\"; the song says \"Munna godiya ka Allah ah\" (kept). Change it to the list's words?",
}

PLAYLISTS = {
    "First Service Praise": [s if isinstance(s, str) else s["title"] for s in ONE],
    "Second Service Praise": [s["title"] for s in TWO],
}


def batch():
    out, seen = [], set()
    for s in ONE + TWO:
        if isinstance(s, dict) and s["title"] not in seen:
            seen.add(s["title"])
            out.append(s)
    return out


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
        before = [x["id"]["name"] for x in call("GET", f"/v1/playlist/{uid}")["items"]]
        print(f"playlist {name}: had {len(before)} songs {before}")
        body = [{"id": {"uuid": by_name[safe_name(t)]["uuid"], "name": safe_name(t), "index": i}, "type": "presentation",
                 "is_hidden": False, "is_pco": False} for i, t in enumerate(titles)]
        call("PUT", f"/v1/playlist/{uid}", body)
        got = [x["id"]["name"] for x in call("GET", f"/v1/playlist/{uid}")["items"]]
        assert got == [safe_name(t) for t in titles], (name, got)
        print(f"playlist {name}: now {len(got)} songs")
        for t in got:
            print("   ", t)


def record():
    b = json.load(open(os.path.join(HERE, "batch-43.json"), encoding="utf-8"))
    pp = os.path.join(HERE, "progress.json")
    prog = json.load(open(pp, encoding="utf-8"))
    assert "43" not in prog["batches"], "batch 43 is already in progress.json"
    prog["batches"]["43"] = {"songs": [s["title"] for s in b], "installed": True,
                             "source": f"{LIST} (the two Hausa praise sets the user pasted on 8 Dec 2026 ~14:50); no old library files",
                             "used_as_is": USED_AS_IS, "playlists": PLAYLISTS}
    safejson.dump(prog, pp)
    L = ["", "## Batch 43 (Hausa praise sets, added 8 Dec 2026)", "",
         f"Made from the two Hausa praise sets the user pasted (saved in {LIST}), not from old copies. Playlists \"First "
         f"Service Praise\" ({len(PLAYLISTS['First Service Praise'])} songs, the first set, in C#) and \"Second Service "
         f"Praise\" ({len(PLAYLISTS['Second Service Praise'])} songs) filled in ProPresenter, in the list's order. Both "
         "were empty. The first set's opening song and the second set's song 3 are one song, \"Kai Kadai Ka Isa Yabo\", "
         "in both playlists. The second list has no song 4 (it goes 1, 2, 3, 5).", "",
         "New songs: " + "; ".join(s["title"] for s in b) + ".", "",
         "Used as it is: " + "; ".join(USED_AS_IS) + ".", ""]
    for s in b:
        if s["check"]:
            L.append(f"**{s['title']}**")
            L += [f"- Confirm: {c}" for c in s["check"]]
            L.append("")
    for t, note in USED_AS_IS.items():
        L += [f"**{t}** (used as it is)", f"- Note: {note}"]
        if t in CONFIRM_AS_IS:
            L.append(f"- Confirm: {CONFIRM_AS_IS[t]}")
        L.append("")
    rp = os.path.join(HERE, "REVIEW.md")
    text = open(rp, encoding="utf-8").read().rstrip("\n") + "\n" + "\n".join(L).rstrip("\n") + "\n"
    open(rp, "w", encoding="utf-8").write(text)
    print("recorded batch 43:", len(b), "songs;", sum(len(s["check"]) for s in b) + len(CONFIRM_AS_IS), "things to confirm")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--playlists" in sys.argv:
        playlists()
        sys.exit(0)
    if "--record" in sys.argv:
        record()
        sys.exit(0)
    for t in USED_AS_IS:
        assert os.path.exists(os.path.join(LIBRARY, safe_name(t) + ".pro")), t
    if not any(a in sys.argv for a in ("--build", "--install")):
        b = batch()
        json.dump(b, open(os.path.join(HERE, "batch-43.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump({"playlists": PLAYLISTS, "used_as_is": USED_AS_IS}, open(os.path.join(HERE, "playlists-2026-12-08.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("wrote batch-43.json:", len(b), "songs")
        sys.exit(0)
    b = json.load(open(os.path.join(HERE, "batch-43.json"), encoding="utf-8"))   # build exactly what was verified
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
