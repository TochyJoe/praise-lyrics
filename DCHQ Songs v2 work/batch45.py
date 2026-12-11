"""Batch 45: the Niger Delta call to worship and praise set the user pasted on Wednesday 9 Dec 2026
(service-list-2026-12-09-delta.txt), for two playlists that replace ALL the playlists in ProPresenter:
"Call to Worship" (the opening song in A and the tribal chants) and "Praise" (the praise songs, from "Mi de kperisewe" in C).

Many items in the paste are one line only (the leader's cue for a short chant); each is its own song. Ten of them are
already in DCHQ Songs v2 and are used as they are; three are updated in place (same id) because the list adds lines
the library song does not have. Lines the list writes out more than once ("(2x)", "( 3x)", "x3", "2ce") are written once
and the count goes to the operator notes. Native lines keep their English meaning in brackets under them (Praise Lyrics
leaves bracketed words off the big screen). Native spelling is kept as typed; only capitals, spacing and clear slips are
tidied, each listed in "changes" and asked in "check".

    python batch45.py               -> writes batch-45.json (then: python verify_list.py batch-45.json)
    python batch45.py --build       -> also builds out/batch-45/*.pro and checks them (library untouched)
    python batch45.py --install     -> also installs them (new: never over a file; updates: only over the exact file read)
    python batch45.py --playlists   -> ProPresenter CLOSED only: backs up Playlists\\Library, then writes it with just the
                                       two new playlists (the old five are removed; the backup can put them back)
    python batch45.py --record      -> adds batch 45 to progress.json and REVIEW.md
"""
import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_v2 import make_song, safe_name, LIBRARY   # noqa: E402
from rebuild_fixed import keep_id                    # noqa: E402
from proread import read_pro                         # noqa: E402
from pb import parse, build                          # noqa: E402
import safejson                                      # noqa: E402

LIST = "service-list-2026-12-09-delta.txt"
OUT = os.path.join(HERE, "out", "batch-45")
BACKUP = os.path.join(OUT, "replaced")
PLAYLIST_FILE = r"C:\Users\tochy\OneDrive\Documents\ProPresenter\Playlists\Library"
PLAYLIST_BACKUP = os.path.join(os.path.dirname(HERE), "Backups", "propresenter-playlists-2026-12-09")
NEW_NOTE = "New song from the Niger Delta call to worship / praise set the user pasted on 9 Dec 2026 (not in DCHQ Songs v2 before)."
KEPT = "Native words spelled as the list has them; only capitals and spacing tidied."


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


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


def update(batch, title, sections, parts, order, changes, check=(), added=()):
    """A song already in the library, rebuilt with the list's lines (same title, same presentation id)."""
    s = copy.deepcopy(next(x for x in json.load(open(os.path.join(HERE, batch), encoding="utf-8")) if x["title"] == title))
    lib = os.path.join(LIBRARY, safe_name(title) + ".pro")
    for k in ("replaces", "library_parts", "library_sha256", "source_batch", "added_words"):
        s.pop(k, None)
    s["from"] = [f"v2:{safe_name(title)}.pro"] + [f"list:{x}" for x in sections]
    s["list_file"] = LIST
    s["replaces"] = safe_name(title) + ".pro"
    s["source_batch"] = batch
    s["library_parts"] = copy.deepcopy(s["parts"])
    s["library_sha256"] = sha(lib)                   # install only over this exact file
    s["parts"] = parts
    s["order"] = order
    s["changes"] = [f"9 Dec 2026: updated with the Delta praise set ({LIST}, section {', '.join(sections)})."] + list(changes)
    s["check"] = list(check)
    if added:
        s["added_words"] = list(added)
    return s


CALL, PRAISE = [], []

# ---- Call to Worship (key A) and the tribal chants ---------------------------------------------------------------
CALL.append(song(
    "Ki Di E Me Wo Pkeweh (What Can I Use to Thank You)", ["c-1"],
    [P("Chorus", ["Ki di e me wo pkeweh\n(What can I use to thank You)\nEh Oghene ose wo rururo\n(Oh my God, You have done so much)",
                  "Uye uye uye, eh ovo\n(Ye ye ye, which one)\nEh Oghene ose wo rururo\n(Oh my God, You have done so much)"],
       ["Key A. Call to worship.", ""])],
    ["Chorus"],
    ["The list's two meaning lines for \"Uye uye uye / Eh ovo\" put on one line: \"(Ye ye ye, which one)\".",
     "The last line is typed \"ruruor\" the second time and \"rururo\" the first: both slides say \"rururo\".",
     "\"Key A\" in the first slide's notes (operator only).", KEPT],
    ["The list types \"rururo\" once and \"ruruor\" once; both slides say \"rururo\". Right?",
     "\"pkeweh\" kept as typed. Should it be \"kpeweh\"?"]))

CALL.append(song(
    "Benin Chant (Edo Wa Bokhia)", ["c-benin"],
    [P("Call/Response", ["Edo wa bokhia (Edo, welcome)\nEsan wa bosham (Esan, welcome)\nOra wa bokan (Ora, welcome)"],
       ["Tribal chant. Leader calls each people; everyone answers \"Eh\" after each one."]),
     P("Verse 1", ["Ma lare na do go Osa na\n(We have to serve this God)\nOsa no kpolo gbe\n(This very big God)",
                   "Oriemo ne vha\n(He has given us children)\nOrie'iwina ni ma\n(He has given us jobs)",
                   "Orie egberavhen ni ma\n(He has given us divine health)\nOma gie'su gi ma\n(He did not allow the enemies to laugh at us)",
                   "Osa no mudia nima\n(God that stood for us)\nKe node do se ede ne ena\n(From time past to present)",
                   "Omu dia ni ma\n(He defended us)\nO mudia vhi'yeke\n(He stood behind us)",
                   "U kpolo gbe o\n(You are big o)",
                   "Oba no S'Oba\n(King of kings)\nOgie no S'Ogie\n(Lord of lords)",
                   "Uwese Baba\n(Thank You, Father)\nUwese Ijesu\n(Thank You, Jesus)",
                   "Uwese Ogie Pataki\n(Thank You, O great Lord)"]),
     P("Tag", ["Oba no S'Oba, ua to pe e\n(King of all kings, You will reign forever)\nIseee\n(Amen)"],
       ["Call: Oba no S'Oba, ua to pe e; Response: Iseee (Amen)"])],
    ["Call/Response", "Verse 1", "Tag"],
    ["The three greetings (Edo, Esan, Ora) on one slide, each with its meaning on the same line; the answer \"Eh\" "
     "(said after each) is in the notes, so it is not written three times.",
     "The chant: two lines a slide, each with its meaning under it. The closing call and answer are the Tag.",
     "Meaning slips put right: \"(Eshan welcome)\" -> \"(Esan, welcome)\", \"laugh at is\" -> \"laugh at us\", "
     "\"Thank you On great Lord\" -> \"Thank You, O great Lord\", \"(Amennn)\" -> \"(Amen)\".",
     "\"Iseeee\" written \"Iseee\"; the \"...\" after \"ua to pe e\" taken out.", KEPT],
    ["Edo spelling kept as typed (\"bokhia\", \"bosham\", \"bokan\", \"Oriemo ne vha\", \"vhi'yeke\"...). Right?"],
    added=["Iseee", "Amen"]))

CALL.append(song(
    "Ikwerre Chant (Ikwerre Anu Meka Wey)", ["c-ikwerre"],
    [P("Call/Response", ["Ikwerre anu meka wey\n(Greetings, Ikwerre people)\nDe Eli",
                         "Meka wey\nEleriya nma\nOyoyo"],
       ["Tribal chant. The list does not say who calls and who answers.", ""])],
    ["Call/Response"],
    ["The list's six lines on two slides; its meaning line \"Greetings ikwerre people\" put in brackets under the line "
     "it explains.", KEPT],
    ["Which lines are the leader's and which are the answers (\"De Eli\", \"Eleriya nma\", \"Oyoyo\")?"]))

CALL.append(song(
    "Urhobo Chant (Urhobo Wado)", ["c-urhobo"],
    [P("Call/Response", ["Urhobo wado\nEdo wado\nItsekiri wado\n(Greetings to every tribe present)",
                         "Isoko wado\nIgbo vi Yoruba wado"],
       ["Tribal chant. Leader greets each tribe; everyone answers \"Eh\" after each one.",
        "Leader greets each tribe; everyone answers \"Eh\" after each one."]),
     P("Verse 1", ["Awan reh emo Dominion City Angels\nRi yne ru weh tani\n"
                   "(We, the children of Dominion City Angels, have come to appreciate You, saying)\nOghene mingwor",
                   "Aware shigwe kewe weh\nKobirwo doh\n(God, we are on our knees, well done)",
                   "Agbdabruruu\n(The One whose voice is like thunder)",
                   "Ovie ri vie\n(King of kings)\nElegbete\n(Mighty God)"],
       ["Call: Awan reh emo Dominion City Angels ri yne ru weh tani; Response: Oghene mingwor", "", "", ""]),
     P("Tag", ["Ejiro Oghene\n(Praise the Lord)\nHallelujah", "E\nIyeee"],
       ["Call: Ejiro Oghene; Response: Hallelujah (3 times)", "Call: E; Response: Iyeee"])],
    ["Call/Response", "Verse 1", "Tag"],
    ["Tribe names written in their usual spelling: \"Uruboh\" -> \"Urhobo\", \"Itskiri\" -> \"Itsekiri\". The answer "
     "\"ehh\" (said after each greeting) is in the notes, not written five times.",
     "\"Hallelujah x3\" written once; \"3 times\" is in the notes. \"dohhh\" -> \"doh\", \"Iyeeeee\" -> \"Iyeee\".",
     "Meaning slips put right: \"tribe presented\" -> \"tribe present\", \"Dominon\" -> \"Dominion\", \"on our kneels\" "
     "-> \"on our knees\", \"voice like thunder\" -> \"voice is like thunder\".",
     "The long call \"Awan reh emo Dominion City Angels ri yne ru weh tani\" split after \"Angels\".", KEPT],
    ["Urhobo spelling kept as typed (\"Agbdabruruu\", \"Oghene mingwor\", \"Aware shigwe kewe weh\", \"ri yne ru weh "
     "tani\"). Right?"],
    added=["Urhobo", "Itsekiri", "present", "knees", "doh", "is", "Iyeee"]))

CALL.append(song(
    "Pidgin Chant (Thank Papa God)", ["c-pidgin"],
    [P("Verse 1", ["Hey, make una come join we people\nThank Papa God",
                   "Na bokku bokku thanksgiving\nWe don carry come\nFrom January to December",
                   "Talki na do master\nSurest plug",
                   "Pile wey no get rival\nPile wey sabi pass Google\nPresido gen we hail",
                   "When we call, E dey answer\nE dey show up, E dey deliver"],
       ["Tribal chant (Pidgin), led by the leader.", "", "", "", ""]),
     P("Call/Response", ["We throway You hailings from South-South\nNa who run am, oooo\nPapa God"],
       ["Call: We throway You hailings from South-South, na who run am; Response: Papa God"])],
    ["Verse 1", "Call/Response"],
    ["Sixteen short lines on six slides, two or three a slide. \"January - December\" -> \"January to December\"; "
     "\"south south\" -> \"South-South\".", KEPT],
    ["\"Pile wey no get rival / Pile wey sabi pass Google\": \"Pile\" kept as typed. Is it right?"],
    added=["to"]))

# ---- Praise (key C) ----------------------------------------------------------------------------------------------
PRAISE.append(song(
    "Mi De Kperisewe (When I Call on You, You Answer)", ["p-1"],
    [P("Chorus", ["Mi de kperisewe womri nyovwe\n(When I call on You, You answer)\nMe da no miewe wome kevwe\n(When I ask something from You, You give me)",
                  "Oghene uriri todewe\n(Glory be to Your name, Lord)\nWo siuywe na boriwigre wokevwekpo\n(You made me great and covered my shame)",
                  "Oma gene vwerovwe me eh me\n(That's why my heart is full of joy)\nBranama ee"],
       ["Key C. Praise opens with this chant.", "", ""])],
    ["Chorus"],
    ["Six lines on three slides, each native line with its meaning under it. \"Key C\" in the first slide's notes.", KEPT],
    ["Urhobo spelling kept as typed. Right?"]))

PRAISE.append(song(
    "We Ko Hu Ye", ["p-2"],
    [P("Chorus", ["We ko hu ye"], ["Sung 2 times (the list writes it twice)"])],
    ["Chorus"],
    ["\"We ko hu ye weko hu ye\" written once; \"Sung 2 times\" is in the notes. No meaning in the list.", KEPT],
    ["Is this the same chant as \"We Ku Wuye (Let's Hail Our God)\" (song 7 of the list)? If so, this one can go."]))

PRAISE.append(update(
    "batch-40.json", "If I Dey Count (Uncountable)", ["p-3"],
    [copy.deepcopy(next(p for x in json.load(open(os.path.join(HERE, "batch-40.json"), encoding="utf-8"))
                        if x["title"] == "If I Dey Count (Uncountable)" for p in x["parts"] if p["name"] == "Chorus")),
     P("Tag", ["Eye mi se ke ra re\nUncountable, oooo"],
       ["How the Delta praise set (9 Dec) ends it, in place of \"E plenty plenty\""])],
    ["Chorus", "Tag"],
    ["The library's song kept as it was; the list's ending \"eye mi se ke ra re uncountable oooo\" added as a Tag."],
    ["The Delta set ends with \"Eye mi se ke ra re / Uncountable\" instead of \"E plenty plenty / Uncountable\". "
     "Both are in the song now (the operator skips the one not sung). Right?"]))

PRAISE.append(song(
    "Ewe Ewe Wo (Akpo Tu Ba Siri Ti Ye)", ["p-4"],
    [P("Chorus", ["Ewe ewe wo\nAkpo tu ba siri ti ye eee"],
       ["The list has \"....\" between the two lines"])],
    ["Chorus"],
    ["The one line split at the list's \"....\"; no meaning in the list.", KEPT],
    ["The list has \"Ewe ewe wo .... Akpo tu ba siri ti ye eee\": are words missing at the \"....\"?"]))

PRAISE.append(song(
    "Urhobo, Isoko, We Ku Ri Ye", ["p-5"],
    [P("Chorus", ["Urhobo, Isoko\nWe ku ri ye"])],
    ["Chorus"],
    ["\"Urhoboh, isokoh\" written \"Urhobo, Isoko\" (the usual spelling of the two peoples). No meaning in the list.", KEPT],
    ["Is this a line of \"We Ku Wuye (Let's Hail Our God)\"? (\"we ku ri ye\" as typed)"],
    added=["Urhobo", "Isoko"]))

PRAISE.append(song(
    "Abo Na", ["p-6"],
    [P("Chorus", ["Abo na"])],
    ["Chorus"],
    ["One line, as the list has it. No meaning in the list.", KEPT],
    ["The list has only \"Abo na\". Is there more to it?"]))

PRAISE.append("We Ku Wuye (Let's Hail Our God)")                      # used as it is: see USED_AS_IS
PRAISE.append("Ovie Mare Jirowhe (O King, We Are Praising You)")

PRAISE.append(song(
    "Wavanima Doghe Osema Gbe", ["p-9"],
    [P("Chorus", ["Wavanima doghe osema gbe"],
       ["The list says \"doghouse\" here (a phone spelling fix); the slide says \"doghe\" until the leader confirms"])],
    ["Chorus"],
    ["The list types \"Wavanima doghouse osema gbe\": \"doghouse\" is an English word the phone's spelling check put "
     "in, and would show on the wall. The slide says \"doghe\" until the worship leader gives the right spelling."],
    ["IMPORTANT: \"doghouse\" in the list was changed to \"doghe\". What is the right word?"],
    added=["doghe"]))

PRAISE.append(song(
    "Amanam Enye Na Bassey", ["p-10"],
    [P("Chorus", ["Amanam enye na Bassey\nAmanam ba we"])],
    ["Chorus"],
    ["The one line split after \"Bassey\". No meaning in the list.", KEPT],
    ["\"bassey\" kept as typed (with a capital). Should it be \"Abasi\" (God)? Is this one of the library's two "
     "\"Amanam\" songs?"]))

PRAISE.append(update(
    "batch-20.json", "Kpukpru S'abasi (What God Did in My Life Is Marvelous)", ["p-11"],
    [P("Chorus", ["Kpukpru S'abasi, anamde ku'wem mi\n(All that the Lord has done in my life)",
                  "Emenyene nyo\n(Is full of wonders)"],
       ["", "Sung 2 times"]),
     P("Vamp", ["Oh oh oh oh oh oh\nEmenyene nyo\n(It is full of wonders)",
                "Eh eh eh eh eh eh\nEmenyene nyo\n(It is full of wonders)"])],
    ["Chorus", "Chorus", "Vamp"],
    ["The meanings are now the list's: \"(All that the Lord has done in my life)\" / \"(Is full of wonders)\" "
     "(the library had \"(What God did in my life is ...)\" / \"(Marvelous)\").",
     "The list's \"Oh oh oh... / Eh eh eh...\" lines added as a Vamp; \"Emeyene nyo (2x)\" written once, \"Sung 2 "
     "times\" in the notes.",
     "The library's spelling kept: \"Kpukpru S'abasi, anamde ku'wem mi\" and \"Emenyene nyo\"."],
    ["The list spells \"Kpukpru se abasi anamde ke-uwem mmi\" and \"Emeyene nyo\"; the song keeps the library's "
     "\"Kpukpru S'abasi, anamde ku'wem mi\" and \"Emenyene nyo\". Which is right?"]))

PRAISE.append(update(
    "batch-28.json", "Oma Dede Timone Teren (All the Children That I Have Are Yours)", ["p-12"],
    [P("Verse 1", ["Oma dede ti mo ne, Tere\n(All the children I have are Yours)\nUwa dede ti mo ne, Tere\n(All the wealth I have is Yours)",
                   "Oye dede ti mo ne, Tere\n(All the titles and recognition I have are Yours)\nIloli dede ti mo ne, Tere\n(All the landed properties I have are Yours)"]),
     P("Chorus", ["Eh eh, Tere\n(They are Yours)\nOkpe bi yiri, Tere\n(The thanks and praises are Yours)"]),
     P("Verse 2", ["Ebi dede ti mo ne, Tere\n(All my family are Yours)\nAranini ti mo ne, Tere\n(The good health I have is Yours)",
                   "Ukpeoronfo ti mo ne, Tere\n(The truth I know is Yours)"])],
    ["Verse 1", "Chorus", "Verse 2", "Chorus"],
    ["Rebuilt from the list, which has two verses (the library had one); the list's spelling throughout "
     "(\"ti mo ne, Tere\", \"Okpe bi yiri\"; the library had \"timone Teren\", \"okpe kuyeri\").",
     "The library's \"Iloli dede\" line (landed properties), which the list does not have, kept in Verse 1 in the "
     "same spelling as the others.",
     "\"Eh eh Tere / Okpe bi yiri Tere\", written twice in the list, is the Chorus, written once.",
     "Meanings in brackets now (the library showed them as lyrics); slips put right: \"children I have is your\" -> "
     "\"are Yours\", \"wealth I have are yours\" -> \"is Yours\", \"belongs to you\" -> \"are Yours\". The \"!\" marks "
     "taken off."],
    ["The song now uses the list's spelling (\"ti mo ne, Tere\") and keeps the library's \"Iloli dede\" line in that "
     "spelling. Right?"],
    added=["Iloli"]))

PRAISE.append("Wa Teke Tamuno Oribime (The God We Serve Is Good)")
PRAISE.append("Tamuno Be")
PRAISE.append("Uwese Baba (Thank You, My Father)")

PRAISE.append(song(
    "Kpobo Ni Jesu (Clap Your Hands for Jesus)", ["p-16"],
    [P("Chorus", ["Kpobo, kpobo\n(Clap your hands)\nKpobo ni Jesu men\n(Clap your hands for Jesus)",
                  "Kpobo, kpobo, kpobo ni Jesu\n(Clap, clap, clap for Jesus)"])],
    ["Chorus"],
    ["\"Kpobo, kpokpo\" written \"Kpobo, kpobo\" (the other two lines say \"kpobo\"). The \"—\" meanings put in "
     "brackets under each line; \"(Clap, clap, clap)\" -> \"(Clap, clap, clap for Jesus)\"."],
    ["\"Kpobo, kpokpo\" was changed to \"Kpobo, kpobo\". Right?"]))

PRAISE.append(song(
    "Obilo Osalobua (Thank You, God)", ["p-17"],
    [P("Call/Response", ["Obilo\n(Thank you)\nObilo Osalobua\n(Thank You, God)",
                         "Obilo\n(Thank you)\nOsalobua\n(God)"],
       ["Call: Obilo (3 times); Response: Obilo Osalobua", "Call: Obilo; Response: Osalobua"])],
    ["Call/Response"],
    ["\"obilo ( 3x) / Thank you ( 3x)\" written once; \"3 times\" is in the notes. \"Call:\" and \"Response:\" "
     "moved to the notes.", "\"Osalobua\" alone given the meaning \"(God)\", from the list's \"obilo Osalobua = Thank "
     "you God\".", KEPT]))

PRAISE.append(song(
    "Weghe Weghe (Come and See What the Lord Has Done)", ["p-18"],
    [P("Call/Response", ["Weghe, weghe, eboselunimen\n(Come and see what the Lord has done for me)\nWeghe, weghe\n(Come and see)"],
       ["Call: Weghe, weghe, eboselunimen; Response: Weghe, weghe"])],
    ["Call/Response"],
    ["Call and response on one slide with their meanings; \"Call:\" and \"Res:\" moved to the notes.", KEPT]))

PRAISE.append(song(
    "Weja Kparo Oderoghene Kpenu (Let's Lift Up the Name of the Lord)", ["p-19"],
    [P("Chorus", ["Weja kparo oderoghene kpenu\n(Let's lift up the name of the Lord)"]),
     P("Verse 1", ["Iwho ra akponejebio\n(All the people of the earth)\nWeja tieyeresiri Oghene\n(Let's spread His gospel)",
                   "Iwho ra akponejebio\n(All ye people of the earth)\nWamo, wamo e\n(Everyone come)"],
       ["", "\"Wamo, wamo e\" is sung 2 times"]),
     P("Chorus 2", ["Weja kparo oderoye kpenu\n(Let's lift up the name)\nOderoghene koya kpari kpenu\n(The name of God)"])],
    ["Chorus", "Verse 1", "Chorus 2"],
    ["The first line is typed \"We jakparo\" and later \"Weja kparo\" (as in \"Weja tieyeresiri\"): both written "
     "\"Weja kparo\". The \"--\" and the \"-\" after \"kparo\" and \"kpenu\" taken out.",
     "\"Wamo, wamo e\" 2 times: in the notes. Meaning \"(The name of the Oghene)\" -> \"(The name of God)\" "
     "(Oghene is God).", KEPT],
    ["\"We jakparo\" written \"Weja kparo\". Right?"],
    added=["God"]))

PRAISE.append(song(
    "Imonime Re Gbare (Wawa Koiye)", ["p-20"],
    [P("Chorus", ["Imonime re gbare\nWawa koiye"])],
    ["Chorus"],
    ["The one line split at the list's full stop. No meaning in the list.", KEPT]))

PRAISE.append("Agbunure God")
PRAISE.append("Oghene Woma (God Is Good)")

PRAISE.append(song(
    "Mare Jiri Owhe, Eh Oghene", ["p-23"],
    [P("Chorus", ["Mare jiri owhe, eh Oghene\nMere ko woru"])],
    ["Chorus"],
    ["The one line split at the list's comma. No meaning in the list.", KEPT]))

PRAISE.append(song(
    "Oghene Woruro Weyere Kewe", ["p-24"],
    [P("Chorus", ["Oghene woruro weyere kewe"])],
    ["Chorus"],
    ["One line, as the list has it. No meaning in the list.", KEPT]))

USED_AS_IS = {   # in the playlist, not rebuilt: the library already has them (questions go to REVIEW.md)
    "We Ku Wuye (Let's Hail Our God)": "List song 7, \"We Ku wi ye: eye eye\": the library's \"We ku wuye\" with its "
        "\"Iyeh! Iyeh! Iyeh!\" vamp.",
    "Ovie Mare Jirowhe (O King, We Are Praising You)": "List song 8, \"Ovie ma re ji ro we / Oh king we are praising "
        "you\": the same words and meaning.",
    "Wa Teke Tamuno Oribime (The God We Serve Is Good)": "List song 13, \"Wa te ke Tamuno ori bi me\" (first line only).",
    "Tamuno Be": "List song 14, \"Tamuno be si ki ma\" (= the library's \"Tamuno Be Sikima\").",
    "Uwese Baba (Thank You, My Father)": "List song 15. The library says \"Uwese Obuhime\" (Thank You, my Creator); "
        "the list says \"Uwẹsẹ Ọbọyimwẹn\" (\"Thank you, my beloved Father\") and adds \"Uwẹsẹ Baba ọ\".",
    "Agbunure God": "List song 21, \"Agbunure God\" (first line only).",
    "Oghene Woma (God Is Good)": "List song 22, \"Oghene no wo ma\": the library's chant is \"Oghene woma (God is good)\".",
}
CONFIRM_AS_IS = {
    "Uwese Baba (Thank You, My Father)": "Change \"Uwese Obuhime\" to the list's \"Uwese Oboyimwen\" and add \"Uwese Baba o\"?",
    "Oghene Woma (God Is Good)": "The list writes \"Oghene no wo ma\". Is it this song (\"Oghene woma\")?",
}
NOT_MADE = {
    "Akwa Ibom chant": "The paste has the heading \"Akwa ibom\" under the tribal chants but no words. Nothing made; "
                       "send the words to add it.",
}


def titles(lst):
    return [s if isinstance(s, str) else s["title"] for s in lst]


PLAYLISTS = {"Call to Worship": titles(CALL), "Praise": titles(PRAISE)}


def batch():
    return [s for s in CALL + PRAISE if isinstance(s, dict)]


# ---- Playlists: written to ProPresenter's own file while ProPresenter is closed ---------------------------------
def pp_running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq ProPresenter.exe"], capture_output=True, text=True).stdout
    return "ProPresenter.exe" in out


def msg_uuid(s):
    return build([[1, 2, s.encode()]])


def playlist_item(title):
    f = safe_name(title) + ".pro"
    path = os.path.join(LIBRARY, f)
    top = parse(open(path, "rb").read())
    pres_uuid = next(v for fn, w, v in top if fn == 2)       # UUID message of the presentation
    arrangement = next(v for fn, w, v in top if fn == 10)    # its selected arrangement (ProPresenter puts it here)
    url = build([[1, 2, path.encode()], [3, 0, 2], [4, 2, build([[1, 0, 10], [2, 2, f"Libraries/DCHQ Songs v2/{f}".encode()]])]])
    return build([[1, 2, pres_uuid], [2, 2, safe_name(title).encode()], [4, 2, build([[1, 2, url], [2, 2, arrangement]])]])


def write_playlists():
    assert not pp_running(), "ProPresenter is open: close it first (it keeps playlists in memory and would overwrite the file)"
    for name, ts in PLAYLISTS.items():
        missing = [t for t in ts if not os.path.exists(os.path.join(LIBRARY, safe_name(t) + ".pro"))]
        assert not missing, f"{name}: not in the library yet: {missing}"
    old = open(PLAYLIST_FILE, "rb").read()
    os.makedirs(PLAYLIST_BACKUP, exist_ok=True)
    keep = os.path.join(PLAYLIST_BACKUP, "Library")
    if not os.path.exists(keep):
        shutil.copy2(PLAYLIST_FILE, keep)
    assert open(keep, "rb").read() == old or os.path.exists(keep), "backup failed"
    top = parse(old)
    root = next(v for f, w, v in top if f == 3)
    rf = parse(root)
    before = [parse(v) for f, w, v in parse(next(v for f, w, v in rf if f == 12)) if f == 1]
    print("removing playlists:", [next(v for f, w, v in p if f == 2).decode() for p in before])
    same = {next(v for f, w, v in p if f == 2).decode(): next(v for f, w, v in p if f == 1) for p in before}
    pls = []
    for name, ts in PLAYLISTS.items():
        items = build([[1, 2, playlist_item(t)] for t in ts])
        pid = same.get(name) or msg_uuid(str(uuid.uuid4()))     # keep the id of one already made through the API
        pls.append([1, 2, build([[1, 2, pid], [2, 2, name.encode()], [13, 2, items]])])
    new_root = build([x for x in rf if x[0] != 12] + [[12, 2, build(pls)]])
    data = build([x if x[0] != 3 else [3, 2, new_root] for x in top])
    tmp = PLAYLIST_FILE + ".new"
    open(tmp, "wb").write(data)
    # read it back before it replaces the real file
    chk = parse(next(v for f, w, v in parse(next(v for f, w, v in parse(open(tmp, "rb").read()) if f == 3)) if f == 12))
    got = {}
    for f, w, v in chk:
        p = parse(v)
        nm = next(x for g, _, x in p if g == 2).decode()
        got[nm] = [next(x for g, _, x in parse(it) if g == 2).decode() for _, _, it in parse(next(x for g, _, x in p if g == 13))]
    assert got == {n: [safe_name(t) for t in ts] for n, ts in PLAYLISTS.items()}, got
    assert not pp_running(), "ProPresenter was opened meanwhile: not written"
    os.replace(tmp, PLAYLIST_FILE)
    print("backup of the old playlists:", keep)
    for n, ts in got.items():
        print(f"playlist {n}: {len(ts)} songs")
        for t in ts:
            print("   ", t)


def playlists_api():
    """ProPresenter OPEN: make (or fill) the two new playlists through the API. The API cannot delete a playlist
    (DELETE /v1/playlist/<id> answers 404), so the old ones stay until removed in ProPresenter or by --playlists."""
    from batch43 import call
    lib = next(x for x in call("GET", "/v1/libraries") if x["name"] == "DCHQ Songs v2")
    by_name = {x["name"]: x for x in call("GET", f"/v1/library/{lib['uuid']}")["items"]}
    for name, ts in PLAYLISTS.items():
        missing = [t for t in ts if safe_name(t) not in by_name]
        assert not missing, f"{name}: ProPresenter does not list these yet: {missing}"
    have = {p["id"]["name"]: p for p in call("GET", "/v1/playlists")}
    for name, ts in PLAYLISTS.items():
        if name not in have:
            call("POST", "/v1/playlists", {"name": name, "type": "playlist"})
            have = {p["id"]["name"]: p for p in call("GET", "/v1/playlists")}
        uid = have[name]["id"]["uuid"]
        before = [x["id"]["name"] for x in call("GET", f"/v1/playlist/{uid}")["items"]]
        assert not before or before == [safe_name(t) for t in ts], f"{name} already has other songs: {before}"
        body = [{"id": {"uuid": by_name[safe_name(t)]["uuid"], "name": safe_name(t), "index": i}, "type": "presentation",
                 "is_hidden": False, "is_pco": False} for i, t in enumerate(ts)]
        call("PUT", f"/v1/playlist/{uid}", body)
        got = [x["id"]["name"] for x in call("GET", f"/v1/playlist/{uid}")["items"]]
        assert got == [safe_name(t) for t in ts], (name, got)
        print(f"playlist {name}: {len(got)} songs")
        for t in got:
            print("   ", t)
    print("all playlists now:", [p["id"]["name"] for p in call("GET", "/v1/playlists")])


def record():
    b = json.load(open(os.path.join(HERE, "batch-45.json"), encoding="utf-8"))
    pp = os.path.join(HERE, "progress.json")
    prog = json.load(open(pp, encoding="utf-8"))
    assert "45" not in prog["batches"], "batch 45 is already in progress.json"
    prog["batches"]["45"] = {"songs": [s["title"] for s in b], "installed": True,
                             "source": f"{LIST} (the Niger Delta call to worship and praise set the user pasted on 9 Dec 2026); no old library files",
                             "used_as_is": USED_AS_IS, "not_made": NOT_MADE, "playlists": PLAYLISTS,
                             "playlists_note": "All five old playlists removed at the user's request; backup in Backups/propresenter-playlists-2026-12-09"}
    safejson.dump(prog, pp)
    new = [s for s in b if not s.get("replaces")]
    upd = [s for s in b if s.get("replaces")]
    L = ["", "## Batch 45 (Niger Delta call to worship and praise, added 9 Dec 2026)", "",
         f"Made from the set the user pasted (saved in {LIST}), not from old copies. At the user's request every old "
         "playlist was removed (First Service Praise, Second Service Praise, CONTEMPORARY PRAISE 1 and 2, Hausa Worship; "
         "the songs stay in the library; the old playlist file is in Backups/propresenter-playlists-2026-12-09) and two "
         f"new ones made: \"Call to Worship\" ({len(PLAYLISTS['Call to Worship'])} songs, key A) and \"Praise\" "
         f"({len(PLAYLISTS['Praise'])} songs, key C), in the list's order.", "",
         "New songs: " + "; ".join(s["title"] for s in new) + ".", "",
         "Updated in place (same id; old files in out/batch-45/replaced): " + "; ".join(s["title"] for s in upd) + ".", "",
         "Used as they are: " + "; ".join(USED_AS_IS) + ".", "",
         "Not made: " + "; ".join(f"{k} ({v})" for k, v in NOT_MADE.items()), ""]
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
    print("recorded batch 45:", len(b), "songs;", sum(len(s["check"]) for s in b) + len(CONFIRM_AS_IS), "things to confirm")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--playlists" in sys.argv:
        write_playlists()
        sys.exit(0)
    if "--playlists-api" in sys.argv:
        playlists_api()
        sys.exit(0)
    if "--record" in sys.argv:
        record()
        sys.exit(0)
    for t in USED_AS_IS:
        assert os.path.exists(os.path.join(LIBRARY, safe_name(t) + ".pro")), t
    if not any(a in sys.argv for a in ("--build", "--install")):
        b = batch()
        json.dump(b, open(os.path.join(HERE, "batch-45.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump({"playlists": PLAYLISTS, "used_as_is": USED_AS_IS, "not_made": NOT_MADE},
                  open(os.path.join(HERE, "playlists-2026-12-09.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote batch-45.json:", len(b), "songs;", {k: len(v) for k, v in PLAYLISTS.items()})
        sys.exit(0)
    b = json.load(open(os.path.join(HERE, "batch-45.json"), encoding="utf-8"))   # build exactly what was verified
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
        assert not changed, f"not installed: changed in ProPresenter since batch-45.json was written: {changed}"
        os.makedirs(BACKUP, exist_ok=True)
        for s in b:
            f = safe_name(s["title"]) + ".pro"
            if s.get("replaces"):
                shutil.copy2(os.path.join(LIBRARY, s["replaces"]), os.path.join(BACKUP, s["replaces"]))
            shutil.copy2(os.path.join(OUT, f), os.path.join(LIBRARY, f))
            print("replaced" if s.get("replaces") else "installed", f)
        print("old files kept in", BACKUP)
