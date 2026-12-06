"""Batch 40: the praise lists for the two services on Sunday 6 Dec 2026 (service-list-2026-12-06.txt).

8 new songs, and 9 songs already in DCHQ Songs v2 updated to the list (same presentation id, so links to them hold):
parts named by the lyrics, lines that were copied out more than once written once and repeated by the arrangement,
and an arrangement ("Default") for every song in the order the list sings it. Parts the list leaves out stay in the
song, at the end of the arrangement, so nothing is hidden from the operator. Otega, Oghene Tega was already exactly as
the list sings it and is used as it is.

    python batch40.py              -> writes batch-40.json (then: python verify_list.py batch-40.json)
    python batch40.py --build      -> also builds out/batch-40/*.pro and checks them (library untouched)
    python batch40.py --install    -> also installs: new songs copied in (never over a file), updated songs replaced
                                      only if the library file is still the one built before (old files backed up)
"""
import copy
import filecmp
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_v2 import make_song, safe_name, LIBRARY   # noqa: E402
from rebuild_fixed import keep_id                    # noqa: E402
from proread import read_pro                         # noqa: E402

LIST = "service-list-2026-12-06.txt"
OUT = os.path.join(HERE, "out", "batch-40")
BACKUP = os.path.join(OUT, "replaced")


def old_song(batch, title):
    return copy.deepcopy(next(s for s in json.load(open(os.path.join(HERE, batch), encoding="utf-8")) if s["title"] == title))


def song(title, section, parts, order, changes, check=(), details=None, added=()):
    s = {"title": title, "from": [f"list:{section}"], "list_file": LIST, "details": details or {}, "parts": parts,
         "order": order, "changes": ["New song from the praise list the user gave for 6 Dec 2026 (not in DCHQ Songs v2 before)."]
         + list(changes), "check": list(check)}
    if added:
        s["added_words"] = list(added)
    return s


def update(batch, title, section, parts, order, changes, check=(), new_title=None, built=None, added=()):
    """A song already in the library, rebuilt to the list. built: the out/ file the library file must still equal."""
    s = old_song(batch, title)
    s["from"] = [f"v2:{safe_name(title)}.pro", f"list:{section}"]
    s["list_file"] = LIST
    s["replaces"] = safe_name(title) + ".pro"
    s["source_batch"] = batch
    s["built"] = built or os.path.join("out", os.path.splitext(batch)[0], safe_name(title) + ".pro")
    s["library_parts"] = copy.deepcopy(s["parts"])   # as built before: checked against the library file
    if new_title:
        s["title"] = new_title
    s["parts"] = parts if parts is not None else fill_existing_parts(s["parts"], title)
    s["order"] = order
    s["changes"] = [f"6 Dec 2026: updated to the praise list for that day ({LIST}, section {section})."] + list(changes)
    s["check"] = list(check)
    if added:
        s["added_words"] = list(added)
    return s


def P(name, slides, notes=None):
    p = {"name": name, "slides": slides}
    if notes:
        p["notes"] = notes
    return p


def fill_existing_parts(parts, title):
    """For updates that keep the library's slides (parts None): the parts as built before, reworked."""
    p = {x["name"]: x for x in parts}
    if title.startswith("Onwere"):
        return parts
    if title.startswith("Onye Na Eme Mma"):
        ch = p["Chorus"]
        notes = list(ch.get("notes") or []) + [""] * len(ch["slides"])
        assert ch["slides"][0].startswith("Onye na eme mma") and ch["slides"][2].startswith("Chineke idi mma"), ch["slides"]
        assert [x.split("\n")[0] for x in ch["slides"][3:]] == ["Onye oma", "Ebube dike", "Onye oma Igwe", "Igwe"], ch["slides"]
        ebube, onye_oma, onye_oma_igwe = ch["slides"][4], ch["slides"][3], ch["slides"][5]
        return [P("Chorus", ch["slides"][:3], notes[:3]),
                P("Tag", ["Igwe! Igwe!", ebube.replace("Ebube dike", "Ebube dike!", 1), "Otimbodombo", onye_oma, onye_oma_igwe])]
    if title.startswith("Eze Ndi Eze"):
        assert [x["name"] for x in parts] == ["Verse 1", "Chorus", "Verse 2", "Verse 3", "Verse 4"], parts
        assert p["Verse 3"]["slides"][0].startswith("I loro ihe loro enyi") and p["Verse 4"]["slides"][0].startswith("Ibu Oke Muo")
        v5 = dict(p["Verse 3"], name="Verse 5")
        return [P("Intro", ["Eze"]), p["Verse 1"], p["Chorus"], p["Verse 2"],
                P("Verse 3", ["A na-egbu achara, ma na Gi bụ oke achara na-eto o\n"
                              "(You are the great iroko tree that cannot be burnt down)"]),
                p["Verse 4"], v5]
    if title.startswith("You Are the Great I AM"):
        return parts
    raise KeyError(title)


FIRST, SECOND = [], []

# ---- First service ---------------------------------------------------------------------------------------------
FIRST.append(song(
    "You Are Good (Your Mercy Is Forever)", "first-1",
    [P("Intro", ["You are good, You are good"]),
     P("Chorus", ["You are good\nYour mercy is forever\nHallelujah"])],
    ["Intro", "Chorus", "Chorus"],
    ["The same words are the Bridge of \"All Other Gods\", but the list sings them as a song of its own, so it is a short "
     "song of its own (All Other Gods is unchanged).",
     "Intro from the list's heading (\"You are good, you are good...\"). The chorus is written once; the arrangement "
     "sings it twice, as the list has it. \"You\" with a capital for the Lord."],
    ["Intro taken from the list's heading: does the leader sing \"You are good, you are good\" before the chorus?"]))

FIRST.append(song(
    "Lion Essien Judah", "first-2",
    [P("Chorus", ["Lion Essien Judah\nAfo 'modot ndibo itoro"],
       ["Ad-libs between the lines (not on the screens): ee, ah ah, ye eh"])],
    ["Chorus"] * 4,
    ["Efik. The list has the two lines four times: written once, the arrangement sings them four times.",
     "The ad-libs \"(ee)\", \"ah ah\", \"(eeee)\", \"(ye eh)\" moved into the slide's notes. Both apostrophes made straight."],
    ["The list gives no English meaning for the Efik line. Add one?"]))

FIRST.append(update(
    "batch-19.json", "Joy Overflows in My Heart", "first-3",
    [P("Call/Response", ["Let there be praise", "Wetin I go give to You?\nMy praise"],
       ["", "Call: Wetin I go give to You?; Response: My praise"]),
     P("Chorus", ["Joy overflows in my heart\nSing a new song to the Lord", "I will praise Your name\nI will worship You",
                  "Glory, hallelujah\nSing a new song to the Lord"])],
    ["Call/Response", "Chorus", "Call/Response"],
    ["\"Let there be praise\" added from the list, as the start of a Call/Response part.",
     "\"Wetin I go give to You? (My praise)\" moved out of the Chorus into the Call/Response part, and \"My praise\" no "
     "longer in brackets: it is the sung answer, and Praise Lyrics leaves words in brackets off the big screen.",
     "Arrangement: Call/Response, Chorus, Call/Response (the list starts with the call; the old copy sang it after the chorus)."],
    ["\"Let there be praise\" is all the list gives for the call. Is there more to it?"]))

FIRST.append(song(
    "Emi O Mo (I Don't Know)", "first-4",
    [P("Chorus", ["Emi o mo o, emi o mo\n(I don't know, I don't know)", "Ogangan, ogangan\n(Truly, truly)",
                  "Ibi ti mba ti m'ope mi wa\n(Where would I have kept my praise)"])],
    ["Chorus"],
    ["Yoruba. Each line keeps its English meaning on the same slide. Spelling from the list's lyrics: \"Emi o mo\" "
     "(I don't know) and \"Ogangan\", not the heading's \"Emi Omo\" and \"Ogongo\"."],
    ["Yoruba spelling as in the list's lyrics, no tone marks. Confirm or correct."]))

FIRST.append(update(
    "batch-28.json", "Oluwa Ma Seun O (Lord, I Will Give You Thanks)", "first-5",
    [P("Chorus", ["Oluwa ma seun o (Lord, I will give You thanks)\nOluwa ma seun o", "A o ye o\nOluwa ma seun o"],
       ["Leader's calls in the 6 Dec list (not on the screens): Ah oye oh, Oluwa ma seun o; Aye omi ... ayo!; "
        "Then Igbo chants (words not given)", ""])],
    ["Chorus"],
    ["The words stay as they were; the list matches them. The leader's calls from the list's heading and \"Igbo chants\" "
     "went into the first slide's notes, as the list gives no words for the chants."],
    ["The list's meaning is \"thank you Lord\"; the library's \"Lord, I will give You thanks\" was kept. Fine?",
     "\"Aye omi ... ayo!\" in the list's heading is not on the slides (only in the notes). Should it be?"]))

FIRST.append(update(
    "batch-29.json", "Onwere Ihe Omere Mu (There Is Something He Did for Me)", "first-6",
    None, ["Chorus", "Verse 1"],
    ["The words stay as they were. Arrangement added: Chorus (the list), then the Hausa Verse 1 from the church's older "
     "copy, which the list leaves out."],
    ["The list writes \"M ji asi Ya nara ekele\"; the library has \"Nji asi Ya nara ekele\" (same words, kept)."]))

FIRST.append(update(
    "batch-29.json", "Onye Na Eme Mma (The One Who Does Good)", "first-7",
    None, ["Chorus", "Tag"],
    ["The Chorus is the first three slides as before (Onye na eme mma, Lekwa ikperem na ala, Chineke idi mma).",
     "The praise names after it are now a Tag: the list's \"Igwe! Igwe!\", \"Ebube dike!\" and \"Otimbodombo\" "
     "(new), then the older copy's \"Onye oma\" and \"Onye oma Igwe\". The old single \"Igwe\" slide became \"Igwe! Igwe!\"."],
    ["\"Otimbodombo\" spelled as in the list; no meaning given.",
     "\"Chineke idi mma\" kept as in the library (the list writes \"idinma\" and \"idi nma\")."]))

FIRST.append(song(
    "Ole Igwe (Heaven Is the Better Place)", "first-8",
    [P("Chorus", ["Ole Igwe, Ole Igwe\n(Where is the better place? Heaven)", "Chineke mu o, Igwe\n(My God, Heaven)",
                  "Merem amara\n(Show us grace)", "Igwe\n(Heaven)"]),
     P("Verse 1", ["Okaka Igwe\n(Ancient One, Heaven)", "Merem amara, Igwe\n(Show us grace, Heaven)",
                   "Ole ebe ka mma\n(Where is the better place)", "Eligwe ka mma\n(Heaven is the better place)"])],
    ["Chorus", "Verse 1"],
    ["Igbo. Each line keeps its English meaning on the same slide. Spelling from the list's lyrics (\"Chineke mu o\", "
     "\"Merem amara\", \"Ole ebe ka mma\"), not the heading's (\"Chineke mo\", \"mere m Amara\", \"ka nma\")."],
    ["Igbo spelling as in the list's lyrics, no tone marks. Confirm or correct.",
     "Part names: the first block as Chorus, the second (Okaka Igwe...) as Verse 1. Right?"]))

FIRST.append(update(
    "batch-6.json", "Ekwueme, Ekwueme", "first-9",
    [P("Chorus", ["Ekwueme! Ekwueme!\n(The One who says and does)", "You are the living God oh!\nEze (King), no one like You"],
       ["Sung 2 times", ""])],
    ["Chorus", "Chorus"],
    ["The list's English meaning added on the first slide. \"Ekwueme! Ekwueme!\" is sung twice (in the notes, as "
     "before); \"(Repeat)\" in the list became the arrangement Chorus, Chorus. \"Eze (King)\" keeps its meaning in "
     "brackets, which Praise Lyrics leaves off the big screen."],
    ["The heading says \"Eze no God like you\"; the lyrics and the library say \"no one like You\" (kept)."],
    built=os.path.join("out", "fixed-notes", "Ekwueme, Ekwueme.pro")))

FIRST.append(update(
    "batch-4.json", "Praise the Lord, Praise His Holy Name", "first-10",
    [P("Call/Response", ["Praise the Lord\nPraise the Lord"], ["Call: Praise the Lord; Response: Praise the Lord"]),
     P("Chorus", ["Praise the Lord, ooo\nPraise Him", "Praise His holy name\nPraise the Lord"])],
    ["Call/Response", "Call/Response", "Chorus"],
    ["The call and response is now its own part, sung twice by the arrangement (the list's heading has it twice).",
     "The Chorus as the list writes it: \"Praise the Lord, ooo / Praise Him / Praise His holy name / Praise the Lord\" "
     "(it was \"Praise the Lord, praise Him / Praise His holy name / Praise the Lord\")."],
    built=os.path.join("out", "fixed-notes", "Praise the Lord, Praise His Holy Name.pro")))

# ---- Second service --------------------------------------------------------------------------------------------
SECOND.append(song(
    "Omnipotent God (Seated upon the Throne)", "second-intro",
    [P("Chorus", ["Omnipotent God\nSeated upon the throne", "You reign above all other gods\nTake all the glory and the praise"])],
    ["Chorus"],
    ["The list's intro song. It is not the library's \"Omnipotent God\" (Omniscience God, There is none like You), "
     "which only shares the first line, so it is a song of its own (the other is unchanged).",
     "\"Take all the glory and the praise\" was split over two lines in the list: joined."],
    ["Made from the list only. Is this the same song as the library's \"Omnipotent God\", with other words?"]))

SECOND.append(song(
    "Oh Lord, I Am Very Grateful", "second-1",
    [P("Chorus", ["Oh Lord, I am very very grateful\nFor all You have done for me",
                  "Oh Lord, I am very very grateful\nI am saying thank You, my Lord"])],
    ["Chorus"],
    ["Not the library's \"We Are Grateful, Oh Lord\" or \"I Am Grateful\" (other words). Full stops at line ends taken "
     "out; \"You\" with a capital for the Lord. The first line is on both slides on purpose: the second line changes."],
    ["Made from the list only. Is there a verse as well?"]))

SECOND.append(song(
    "Ovie Mare Jirowhe (O King, We Are Praising You)", "second-3",
    [P("Call/Response", ["Ovie mare jirowhe\nOvie mare jirowhe na\n(O King, we are praising You)"],
       ["Call: Ovie mare jirowhe; Response: Ovie mare jirowhe na"])],
    ["Call/Response"],
    ["Urhobo. Call and response on one slide, call first, with the English meaning under both. Spelling from the "
     "list's lyrics (\"Ovie mare jirowhe\"), not the heading's \"Ovie ma re jiro owhe\"."],
    ["Urhobo spelling as in the list's lyrics. Confirm or correct."]))

SECOND.append(song(
    "If I Dey Count (Uncountable)", "second-4a",
    [P("Chorus", ["If I dey count all the things\nWey God dey do\nFor my life", "Number 1\nNumber 2\nNumber 3",
                  "Number 4\nNumber 5", "E plenty plenty\nUncountable"])],
    ["Chorus"],
    ["Pidgin. Not the library's \"Too Many Reasons (If I Start to Count)\" (other words).",
     "\"We God dey do\" in the list written \"Wey God dey do\" (the Pidgin word for \"that\")."],
    ["\"Wey God dey do\" for the list's \"We God dey do\": right?"],
    added=["Wey"]))

SECOND.append(update(
    "batch-16.json", "Jehovah Eh Eh", "second-4b",
    [P("Call/Response", ["Jehovah reigns\nHe reigns, He reigns"], ["Call: Jehovah reigns; Response: He reigns, He reigns"]),
     P("Chorus", ["You are lifted up\nAbove other gods", "Jehovah, You are lifted up\nAbove other gods"],
       ["Sung 2 times; Call: You are lifted up; Response: Above other gods", ""]),
     P("Chorus 2", ["Jehovah eh eh\nJehovah ah ah", "Jehovah eh eh eh eh\nJehovah ah ah"])],
    ["Call/Response"] * 4 + ["Chorus", "Chorus 2"],
    ["The list's \"Jehovah reign\" is this song: the church's copy of Jehovah Eh Eh already had \"Jehovah reigns, He "
     "reigns\" and \"You are lifted up above other gods\". Renamed \"Jehovah Reigns (Jehovah Eh Eh)\" so the operator "
     "finds it by either name; same presentation id.",
     "\"Jehovah reigns / He reigns, He reigns\" is a Call/Response part, sung four times by the arrangement, as the list has it.",
     "\"You are lifted up / Above other gods\" is the Chorus, as the list calls it: the answers are no longer in brackets, "
     "since they are sung and Praise Lyrics leaves bracketed words off the big screen. The old single \"Jehovah\" slide "
     "is now the start of \"Jehovah, You are lifted up\".",
     "The old chorus \"Jehovah eh eh / Jehovah ah ah\" is kept as Chorus 2, at the end of the arrangement."],
    ["\"Jehovah reigns\" as in the library (the list writes \"Jehovah reign\" and \"Jehovah reigh\")."],
    new_title="Jehovah Reigns (Jehovah Eh Eh)"))

SECOND.append(song(
    "Ibuchi Mo (You Are My God)", "second-5",
    [P("Verse 1", ["Ibu Chimo, ibu Chim\n(You are my God oh, You're my God)",
                   "I bu Chi anya mji ahuzo\n(You are God, the eyes that I see through)",
                   "Agbada gbachiri uzo, nwoke obi oma\n(A mighty shield blocking the path of harm, the good-hearted One)",
                   "Olile-anya nke ndi nso\n(The hope of the saints)"]),
     P("Verse 2", ["Ahihia nwuru oku ma ahihia ereghi oku\n(The bush that caught fire, yet the bush was not consumed)",
                   "Ogini ka mgeji tuoro gi ozuoro gi?\n(What shall I compare You to that would be enough for You?)",
                   "Aga m akpo isi ala nyegi Eze mo\n(I will bow down and worship You, my King)",
                   "I bu Chi m\n(You're my God)"])],
    ["Verse 1", "Verse 2"],
    ["Igbo. Each line keeps its English meaning on the same slide. Commas and full stops at line ends taken out.",
     "Two meanings had a bracket or \"/\" inside them, which would break the slide (\"/\" and a second bracket would show "
     "on the big screen): \"(A mighty shield blocking the path (against evil/harm)/the good-hearted one)\" became "
     "\"(A mighty shield blocking the path of harm, the good-hearted One)\" and \"caught fire/burned\" became \"caught fire\".",
     "The last line's meaning: the list says \"(You're my King)\"; \"I bu Chi m\" means \"You're my God\" (as the first "
     "line's meaning has it), so \"(You're my God)\".",
     "Two parts of four lines each, as the list's words fall (the second ends back on \"I bu Chi m\")."],
    ["Igbo spelling as in the list, no tone marks (\"Ibu Chimo, ibu Chim\" and \"I bu Chi m\" both kept as typed). "
     "Confirm or correct.",
     "Last line's meaning changed from \"You're my King\" to \"You're my God\": right?"]))

SECOND.append(update(
    "batch-6.json", "Eze Ndi Eze N'ezo N'okpuru Ya (The King Under Whom All Kings Hide)", "second-6",
    None, None,
    ["\"Eze\" on its own, as the list starts, is a new one-word Intro.",
     "New Verse 3 from the list: \"A na-egbu achara, ma na Gi bụ oke achara na-eto o\" with the list's meaning (put in "
     "brackets: the list had it without).",
     "The other lines and meanings stay as they were (the list's are the same words, some with tone marks). The older "
     "verse \"I loro ihe loro enyi\", which the list leaves out, is now Verse 5, at the end of the arrangement.",
     "Arrangement: Intro, then each verse followed by the Chorus, as before."],
    ["The meaning given for the new verse is \"You are the great iroko tree that cannot be burnt down\" (kept), but "
     "\"achara\" is elephant grass. Should the meaning say that?"]))

SECOND.append(update(
    "batch-35.json", "You Are the Great I AM (So Mighty Are Your Works)", "second-7",
    None, ["Chorus", "Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus"],
    ["The words stay as they were (the list has just this chorus). Arrangement added: the Chorus first, as the list "
     "starts, then each verse followed by the Chorus, the way the church's \"Ebube Dike\" copy of this song sings it."],
    ["The list writes \"turing around doing good\" (as \"Ebube Dike (Glorious Warrior)\" does); this song's copy says "
     "\"going around doing good\" (kept).",
     "The library has this song twice: \"You Are the Great I AM (So Mighty Are Your Works)\" and \"Ebube Dike (Glorious "
     "Warrior)\". The playlist uses the first. Merge them later?"]))

PLAYLISTS = {
    "First Service Praise": [s["title"] for s in FIRST],
    "Second Service Praise": [SECOND[0]["title"], SECOND[1]["title"], "Otega, Oghene Tega (God Is Worthy of Our Praise)"]
    + [s["title"] for s in SECOND[2:]],
}


def batch():
    for s in FIRST + SECOND:
        if s["order"] is None:   # Eze: Intro, then each verse followed by the Chorus
            names = [x["name"] for x in s["parts"]]
            s["order"] = ["Intro"] + [y for v in names if v.startswith("Verse") for y in (v, "Chorus")]
    return FIRST + SECOND


def same_text(song_dict, path):
    """The library file's words equal what the batch file says it was built from."""
    got = [(g["name"], [" ".join(t for _, t in sl["texts"]).replace("\n", " ") for sl in g["slides"]]) for g in read_pro(path)["groups"]]
    want = [(p["name"], [t.replace("\n", " ") for t in p["slides"]]) for p in song_dict["parts"]]
    return got == want


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    b = batch()
    # the updates start from the library's own words: check the batch files still describe those files
    for s in b:
        if s.get("replaces"):
            lib = os.path.join(LIBRARY, s["replaces"])
            assert same_text({"parts": s["library_parts"]}, lib), f"library file differs from {s['source_batch']}: {s['replaces']}"
    json.dump(b, open(os.path.join(HERE, "batch-40.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote batch-40.json:", len(b), "songs,", sum(1 for s in b if s.get("replaces")), "of them updates")
    json.dump(PLAYLISTS, open(os.path.join(HERE, "playlists-2026-12-06.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if "--build" in sys.argv or "--install" in sys.argv:
        os.makedirs(OUT, exist_ok=True)
        for s in b:
            data = make_song(s)
            if s.get("replaces"):
                data = keep_id(data, os.path.join(LIBRARY, s["replaces"]))
            f = os.path.join(OUT, safe_name(s["title"]) + ".pro")
            open(f, "wb").write(data)
            got = [(g["name"], len(g["slides"])) for g in read_pro(f)["groups"]]
            want = [(p["name"], len(p["slides"])) for p in s["parts"]]
            assert got == want, (s["title"], got, want)
            arr = read_pro(f)["arrangements"]
            assert arr and arr[0]["order"] == s["order"], (s["title"], arr)
            if s.get("replaces"):
                assert read_pro(f)["uuid"] == read_pro(os.path.join(LIBRARY, s["replaces"]))["uuid"]
            print("built", os.path.basename(f), got)
    if "--install" in sys.argv:
        new = [s for s in b if not s.get("replaces")]
        clash = [s["title"] for s in new if os.path.exists(os.path.join(LIBRARY, safe_name(s["title"]) + ".pro"))]
        assert not clash, f"not installed: already in the library: {clash}"
        changed = [s["replaces"] for s in b if s.get("replaces")
                   and not filecmp.cmp(os.path.join(LIBRARY, s["replaces"]), os.path.join(HERE, s["built"]), shallow=False)]
        assert not changed, f"not installed: edited in ProPresenter since they were built: {changed}"
        os.makedirs(BACKUP, exist_ok=True)
        for s in b:
            f = safe_name(s["title"]) + ".pro"
            if s.get("replaces"):
                shutil.copy2(os.path.join(LIBRARY, s["replaces"]), os.path.join(BACKUP, s["replaces"]))
                if s["replaces"] != f:   # renamed: take the old name away first, so ProPresenter never sees one id twice
                    os.remove(os.path.join(LIBRARY, s["replaces"]))
                    time.sleep(3)
                    shutil.copy2(os.path.join(OUT, f), os.path.join(LIBRARY, f))
                    print("renamed", s["replaces"], "->", f)
                    continue
            shutil.copy2(os.path.join(OUT, f), os.path.join(LIBRARY, f))
            print("replaced" if s.get("replaces") else "installed", f)
        print("old files kept in", BACKUP)
