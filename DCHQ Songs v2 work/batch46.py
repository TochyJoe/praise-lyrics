"""Batch 46: the two Igbo praise sets the user pasted on Thursday 10 Dec 2026 (service-list-2026-12-10-igbo.txt), for two
new playlists: "First Igbo Songs" (FIRST PRAISE, 25 songs, the last one marked |WORSHIP|) and "Second Igbo Songs" (SECOND
PRAISE, 27 songs), in the order given.

Most of the first set is already in DCHQ Songs v2 and is used as it is. Seven library songs are updated in place (same id)
because the list adds lines, gives English meanings the library song lacks, or shows that a sung line was in brackets
(Praise Lyrics leaves bracketed words off the big screen). One of them is renamed ("Anyi Na Jaginma" -> "Anyi G'aja Gi Mma
(We Will Exalt You)", the list's words). "Agama ja gi nma" is in both sets: one song, in both playlists.
Lines the list writes out more than once ("(x2)", "2x", "3x", "Repeat 4x", a block typed twice) are written once; the
count goes to the operator notes or the song's "Default" arrangement. Native spelling is kept as typed; only capitals,
spacing and clear slips are tidied, each listed in "changes" and asked in "check".

    python batch46.py                  -> writes batch-46.json (then: python verify_list.py batch-46.json)
    python batch46.py --build          -> also builds out/batch-46/*.pro and checks them (library untouched)
    python batch46.py --install-new    -> installs only the NEW songs (never over a file)
    python batch46.py --install-updates -> installs only the updates (only over the exact file read; the user said yes
                                          on 10 Dec 2026, after the new songs were in)
    python batch46.py --install        -> installs all: new ones, and the updates (only over the exact file read)
    python batch46.py --playlists-api  -> ProPresenter OPEN: makes and fills the two new playlists (a few light calls)
    python batch46.py --remove-old     -> ProPresenter CLOSED only: backs up Playlists\\Library, then writes it with just
                                          the two new playlists (the old ones are removed; the backup can put them back)
    python batch46.py --record         -> adds batch 46 to progress.json and REVIEW.md
"""
import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_v2 import make_song, safe_name, LIBRARY   # noqa: E402
from rebuild_fixed import keep_id                    # noqa: E402
from proread import read_pro                         # noqa: E402
from pb import parse, build                          # noqa: E402
import safejson                                      # noqa: E402

LIST = "service-list-2026-12-10-igbo.txt"
OUT = os.path.join(HERE, "out", "batch-46")
BACKUP = os.path.join(OUT, "replaced")
PLAYLIST_FILE = r"C:\Users\tochy\OneDrive\Documents\ProPresenter\Playlists\Library"
PLAYLIST_BACKUP = os.path.join(os.path.dirname(HERE), "Backups", "propresenter-playlists-2026-12-10")
NEW_NOTE = "New song from the Igbo praise sets the user pasted on 10 Dec 2026 (not in DCHQ Songs v2 before)."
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


def update(batch, title, sections, parts, order, changes, check=(), added=(), new_title=None):
    """A song already in the library, rebuilt with the list's lines (same presentation id; renamed if new_title)."""
    s = copy.deepcopy(next(x for x in json.load(open(os.path.join(HERE, batch), encoding="utf-8")) if x["title"] == title))
    lib = os.path.join(LIBRARY, safe_name(title) + ".pro")
    for k in ("replaces", "library_parts", "library_sha256", "source_batch", "added_words", "built", "base"):
        s.pop(k, None)
    if new_title:
        s["title"] = new_title
    s["from"] = [f"v2:{safe_name(title)}.pro"] + [f"list:{x}" for x in sections]
    s["list_file"] = LIST
    s["replaces"] = safe_name(title) + ".pro"
    s["source_batch"] = batch
    s["library_parts"] = copy.deepcopy(s["parts"])
    s["library_sha256"] = sha(lib) if os.path.exists(lib) else None   # install only over this exact file (None: gone)
    s["parts"] = parts
    s["order"] = order
    s["changes"] = [f"10 Dec 2026: updated with the Igbo praise sets ({LIST}, section {', '.join(sections)})."] + list(changes)
    s["check"] = list(check)
    if added:
        s["added_words"] = list(added)
    return s


FIRST, SECOND = [], []

# ---- FIRST PRAISE -> "First Igbo Songs" ---------------------------------------------------------------------------
FIRST.append("Kele Nu Chineke Nihe Na Odinma (Give Thanks to God for He Is Good)")          # 1
FIRST.append("N'ime Chineke Mpim Adiwo Elu (In God I Make My Boast)")                         # 2
FIRST.append("Jehovah Ni Di Ebube (Jehovah, You Are Glorious)")                               # 3
FIRST.append("Obi Na Tom Uto (My Heart Is Glad)")                                             # 4
FIRST.append("Obim Jawa Jehovah Mma (My Soul Praises the Lord)")                              # 5
FIRST.append("Onye Wé Anyi Kwere Ndi Ya Nkwa (God Who Promised His People)")                  # 6
FIRST.append("Amara Nke Nnam Oo (The Grace of My Father)")                                    # 7
FIRST.append("Toya Toya Obu Dike (Praise Him, for He Is Mighty)")                             # 8
FIRST.append("Agama Ja Gi Nma N'ututu (I Will Praise You in the Morning)")                    # 9 (and second set 6)
FIRST.append("Otua Ka Chineke M Ra (This Is How Great My God Is)")                            # 10
FIRST.append("Kelerem Chineke Onye M Dabere (Help Me Thank God Whom I Trust)")                # 11
FIRST.append("Kele Chineke (Give Thanks to God)")                                             # 12
FIRST.append("No Gi De No Che Eze (Sit on the Throne, King)")                                 # 13
FIRST.append("Ekele M Gi Eze (I Thank You My King)")                                          # 14
FIRST.append("Onwere Ihe Omere Mu (There Is Something He Did for Me)")                        # 15
FIRST.append("Kpo Ya Omemma (Call Him the Doer of Good Things)")                              # 16
FIRST.append("Eze Ndi Eze N'ezo N'okpuru Ya (The King Under Whom All Kings Hide)")            # 17

FIRST.append(update(                                                                          # 18
    "batch-16.json", "Je Gwa Ha (Go and Tell Them)", ["f-18"],
    [P("Chorus", ["Je gwa ha ndị n'esi agugo\n(Go tell those who are doubting)\n"
                  "Gwa ha sị, na ihe iriba ma emela\n(Tell them that signs and wonders have happened)"]),
     P("Verse 1", ["Okwere m nkwa n'ọna esi eba ana ekpopu ahịhịa\nBulie nwa ọgbọ nye elu, lẹnu omela ya\n"
                   "(He promised me that He will raise the poor from the incinerator, and He has done it)",
                   "Ụmụ nne m biale, chi ma emewo ya\n(Brethren, come and see, the Lord has done it)\n"
                   "Ndị enyi m biale soro m nwụrụ ọnwụ\n(My friends, come and rejoice with me)",
                   "Jehova ehichawo m anya mmiri\n(The Lord has wiped away my tears)\n"
                   "Ụnụ biale ka anyị si ya chi anyi imeela\n(Come together and let's thank Him)"])],
    ["Chorus", "Verse 1"],
    ["Rebuilt from the list, which has the whole song; the library had only its first four short lines (\"Je gwa ha / "
     "Ndi na esi agu go / Gwa ha si / Ehe iru bama emela\"). The list's spelling throughout.",
     "\"Jew gwa ha\" (a slip) written \"Je gwa ha\", as the song's title. The long promise line split after "
     "\"ahịhịa\". The full stop and commas at line ends taken off.",
     "Meaning slips put right: \"has happened\" -> \"have happened\", \"let's thanks him\" -> \"let's thank Him\"; "
     "commas added in \"Brethren, come and see, the Lord has done it\"."],
    ["The song now has the list's words and spelling (\"ndị n'esi agugo\", \"ihe iriba ma emela\"); the library had "
     "\"Ndi na esi agu go\" and \"Ehe iru bama emela\". Right?",
     "The list shows no repeats, so the order is Chorus, Verse 1. Is the chorus sung again after the verse?"],
    added=["Je", "have", "thank"]))

FIRST.append(update(                                                                          # 19
    "batch-4.json", "Chim Le Ee, Chim Le Ah (My God, My God)", ["f-19"],
    [P("Chorus", ["Chim le ee, Chim le ah\n(My God, my God)"]),
     P("Call/Response", ["Jehovah Jireh\nWe love You so much", "Onye oma le\n(Good God)", "Anyị hụrụ Gi n'anya\n(We love You)"],
       ["Call: Jehovah Jireh; Response: We love You so much", "Sung again (the list says \"repeat\")",
        "From the church's older copy (the list does not have this line)"])],
    ["Chorus", "Call/Response"],
    ["\"We love You so much\" is the sung answer to \"Jehovah Jireh\" (the list: Call / Response), so it is no longer "
     "in brackets: Praise Lyrics leaves bracketed words off the big screen, so the wall did not show it.",
     "Split into Chorus and Call/Response. The words stay as they were (the list's \"Onyeoma le\" is the library's "
     "\"Onye oma le\"); the library's \"Anyị hụrụ Gi n'anya\" line kept at the end."],
    ["The library's last line \"Anyị hụrụ Gi n'anya (We love You)\" is not in the list. Keep it?"]))

FIRST.append("Onye Agoziri Agozi Ka M Bu Lee (I Am Blessed)")                                 # 20
FIRST.append("Idi Ebube (You Are Glorious)")                                                  # 21
FIRST.append("Ndi Muozi Bi N'igwe (Glory, Honor, Power)")                                     # 22
FIRST.append("Omerem Nma (He Has Done Me Well)")                                              # 23
FIRST.append("Obata Obie Okwu (When God Arrives, Prayers Are Answered)")                      # 24 "Eze Abata"

FIRST.append(song(                                                                            # 25 |WORSHIP|
    "Ebube Gi Na Ejere Ndi Gi Ozi", ["f-25"],
    [P("Verse 1", ["Ebube gi na ejere ndi gi ozi\nEbube gi na agbara umu gi ogu",
                   "Ebube gi na emeri ekwensu\nEbube gi na ekwuru umu gi onu ha"],
       ["Worship (the list marks this song |WORSHIP|). The list gives no English meanings.", ""]),
     P("Chorus", ["Ebube gi mara mma, imara mma\nIbu Ebube na onwe gi"]),
     P("Verse 2", ["Ebube gi bata ebe ekere ogwu\nOgwu ahu aruo",
                   "Onye eke eke enwere onwe ya\nOnye kpuru isi ahuwa uzo",
                   "Onye ihe na esiri ike odiri ya nfe"]),
     P("Tag", ["Chukwu ebube bia o"])],
    ["Verse 1", "Chorus", "Verse 2", "Tag"],
    ["Twelve lines on seven slides, two a slide. Part names from the words: the four \"Ebube gi na...\" lines "
     "(Verse 1), \"Ebube gi mara mma\" (Chorus), the \"when Your glory comes\" lines (Verse 2), \"Chukwu ebube bia o\" "
     "(Tag). The list shows no repeats, so the order is the list's.",
     "\"umugi\" written \"umu gi\", as the next line has it. Commas at line ends taken off. The list's \"|WORSHIP|\" "
     "mark is in the first slide's notes.", KEPT],
    ["The list gives no English meanings for this worship song: send them to add them under the lines.",
     "Part names (Verse 1, Chorus, Verse 2, Tag) were chosen from the words. Which part comes back when it is sung?"]))

# ---- SECOND PRAISE -> "Second Igbo Songs" --------------------------------------------------------------------------
SECOND.append("Agam Esoro Ndi Muozi N'enye Gi Ekele")                                         # 1

SECOND.append(update(                                                                         # 2
    "batch-22.json", "Mmadu Niile Na-asi Ebube", ["s-2"],
    [P("Chorus", ["Mmadu niile na-asi ebube\n(Everybody testify)\nEbube Jehovah mara nma\n(You are good, Jehovah, You are good)"],
       ["Sung 2 times (the list writes it twice, each \"(x2)\")"])],
    ["Chorus", "Chorus"],
    ["The list's English meanings added under the two lines; \"mara Nma\" -> \"mara nma\". The library's spelling "
     "kept (the list: \"Madunilee Nasi Ebube / Ebube Jehovah Marama\"). The block the list types twice is the "
     "arrangement's two Choruses, as before."],
    ["The list spells \"Madunilee Nasi Ebube / Ebube Jehovah Marama\"; the song keeps \"Mmadu niile na-asi ebube / "
     "Ebube Jehovah mara nma\". Right?",
     "The library also has \"Madunilee Nasi (Everybody Testify)\" (an older copy with an English verse \"God Immortal, "
     "God Invisible...\"). Is it the same song? If so, one of them can go."]))

SECOND.append(update(                                                                         # 3
    "batch-2.json", "Aka Aka Ya", ["s-3"],
    [P("Chorus", ["Aka aka ya\nAka Jehovah na'eme mma\n(The arm of the Lord, the arm of the Lord does great things)"]),
     P("Verse 1", ["Olu Ebube ya\nNke na eruari na'ebem no\n(The display of His splendor, I see all around me)",
                   "Isi iyi nke ndu\nNke na dighi ata'ta\n(The stream of life that never runs dry)"])],
    ["Chorus", "Verse 1", "Chorus"],
    ["The list's English meanings added under each pair of lines. The words, parts and order stay as they were (the "
     "list also ends on the chorus)."],
    ["The list spells \"aka Jehovah neme nma\", \"nke nerughari nebe'm no\", \"nke nadighi ata ata\"; the song keeps "
     "the library's \"na'eme mma\", \"Nke na eruari na'ebem no\", \"Nke na dighi ata'ta\". Right?"]))

SECOND.append(song(                                                                           # 4
    "Chioma Me Chioma (My Good God)", ["s-4"],
    [P("Call/Response", ["Chioma me Chioma\n(My good God)\nChioma me Chioma",
                         "Chimara obim o Chioma\n(The God that knows my heart)\nChioma me Chioma",
                         "Akaneburu mu aha Chioma\n(The hand that fights for me)\nChioma me Chioma",
                         "Obata Obie Chioma\n(He settles controversies when He comes in)\nChioma me Chioma"],
       ["Leader: the first line; All: Chioma me Chioma"] * 4)],
    ["Call/Response"],
    ["The list's \"( Chioma me Chioma)\" after each line is the sung answer, not a meaning: it is the last line of each "
     "slide, without brackets. The English lines are the meanings, in brackets under the leader's line.", KEPT],
    ["Igbo spelling kept as typed (\"Akaneburu mu aha\", \"Chimara obim o\"). Right?"]))

SECOND.append("Ole Igwe (Heaven Is the Better Place)")                                        # 5
SECOND.append("Agama Ja Gi Nma N'ututu (I Will Praise You in the Morning)")                   # 6 (also first set 9)

SECOND.append(update(                                                                         # 7
    "batch-20.json", "Kuwara Ya Aka Mara Nma (Clap for Jesus)", ["s-7"],
    [P("Chorus", ["Aka marama kan ga kuru\n(I will put my hands together and clap)\nChineke mo\n(For my God)",
                  "Aka marama\n(Put my hands together)\nKuwara ya aka marama\n(Start clapping for Him)",
                  "Aka marama\n(My good hands)"]),
     P("Vamp", ["Aka eh eh eh\nAka eh eh eh", "Aka eh eh eh\nAka ah ah ah"], ["Aka (clap)", ""])],
    ["Chorus", "Vamp"],
    ["The list's five lines and their meanings are the Chorus (the library had only \"Kuwara ya aka mara nma\"). The "
     "library's \"Aka eh eh eh\" lines kept as a Vamp; its first slide (\"Kuwara ya aka mara nma / Aka (Clap)\") is now "
     "the Chorus line \"Kuwara ya aka marama\".",
     "\"Kuwa raya\" (the list) written \"Kuwara ya\", as the library has it. \"marama\" as the list spells it."],
    ["The list spells \"marama\" (the library had \"mara nma\") and \"Kuwa raya\" (the library \"Kuwara ya\"): the "
     "song now says \"Kuwara ya aka marama\". Right?",
     "\"kan ga kuru\" kept as typed. Right?"]))

SECOND.append("Abba Muo, Abba Father")                                                        # 8

SECOND.append(song(                                                                           # 9
    "Omemma Nara Ekele Di Mma (Accept Worthy Thanks)", ["s-9"],
    [P("Chorus", ["Omemma, nara ekele di mma\n(The One who does good, accept worthy thanks)\n"
                  "Omemma, nara ekele\n(The One who does good, accept thanks)",
                  "Omemma, nara ekele di mma\n(The One who does good, accept worthy thanks)\n"
                  "Omemma, biko nara ekele\n(The One who does good, please accept thanks)"])],
    ["Chorus"],
    ["Written in normal capitals (the list is all capitals). Four lines on two slides; the third line is the first "
     "line again, so the second slide starts with it. Commas added after \"Omemma\" and in the meanings.", KEPT]))

SECOND.append("Ibuchi Mo (You Are My God)")                                                   # 10

SECOND.append(song(                                                                           # 11
    "Chukwu Oma (Good God)", ["s-11"],
    [P("Chorus", ["Chukwu oma\n(Good God)\nOnye oma nna\n(Good Father)",
                  "Chukwu oma\nChi obi oma\n(God with a good heart)"],
       ["Sung 2 times. The whole Chorus is sung 4 times (the list says \"Repeat 4x\").", ""]),
     P("Call/Response", ["Chineme mma\n(God that does good)\nChinazam ekpere\n(God that answers my prayer)",
                         "Chidinma\n(Good God)\nChinasa njo\n(God that washes my sins away)",
                         "China enyem ike\n(God that strengthens me)\nChibu udo\n(God is peace)",
                         "Chineke oma\n(Good God)\nChi obi oma\n(God with a good heart)"],
       ["Soloist calls the names (\"that is why we call His name\")", "", "", ""])],
    ["Chorus", "Chorus", "Chorus", "Chorus", "Call/Response"],
    ["The list writes \"Chukwu oma / Onye oma nna\" twice: written once, \"Sung 2 times\" in the notes. \"Repeat 4x\" is "
     "the arrangement's four Choruses. The held \"aaaaaa\" after the last \"Chukwu oma\" is left off the slide.",
     "The soloist's names, two a slide, each with its meaning, are the Call/Response part; \"Soloist call (that is "
     "why we call His name)\" is in its notes. The missing \")\" after \"washes my sins away\" put back.", KEPT],
    ["What does everyone answer after each name the soloist calls? (The list does not say.)"]))

SECOND.append(song(                                                                           # 12
    "Nnam Nara Ekele Chineke (My Father, Receive Our Thanks)", ["s-12"],
    [P("Chorus", ["Nnam, nara ekele Chineke\n(My Father, receive our thanks)\nUmu gi na ye gi ekele\n(Your children are giving You thanks)",
                  "Izuru ka eme\n(For You are worthy)"])],
    ["Chorus"],
    ["Three lines on two slides, each with its meaning; comma after \"Nnam\".", KEPT]))

SECOND.append(song(                                                                           # 13
    "Agu Na-eche Mba Abatago (The Lion That Protects the World Has Come)", ["s-13"],
    [P("Call/Response", ["Agu na-eche mba abatago\n(The Lion that protects the world has come)"],
       ["Call and response: the leader sings the line, everyone sings it back"])],
    ["Call/Response"],
    ["The call and the response are the same line: written once; \"Call:\" and \"Response:\" moved to the notes.", KEPT]))

SECOND.append(song(                                                                           # 14
    "Akoro Omara Omara (Jesus Is Mighty)", ["s-14"],
    [P("Chorus", ["Akọro, akọrọ, akọrọ, akọrọ ọmara ọmara\n(Tell the naughty)\nAkọro ofeke ofebe\n(Tell the unwise)",
                  "Jesus bụ odogwu\n(Jesus is mighty)\nJesus n'eme ihe siri ịke\n(Jesus does wonders)"],
       ["The second time, the singers add \"eyi\" after the lines", ""]),
     P("Vamp", ["Eribe agwuagwu\n(All sufficient)"],
       ["Sung 6 times. Singers add \"eribe, eribe, eribe\", then \"Jesus m oh\""])],
    ["Chorus", "Chorus", "Vamp"],
    ["The chorus the list types twice is written once; the arrangement has it twice. The singers' \"(eyi)\", "
     "\"(eribe, eribe, eribe)\" and \"(Jesus m oh)\" are in the notes (in brackets on a slide they would look like "
     "meanings). \"Eribe agwuagwu\", typed six times, is the Vamp, written once.",
     "The first time the list types \"Akọro, akọrọ, akọ, akọrọ\"; the slide has the second time's \"Akọro, akọrọ, "
     "akọrọ, akọrọ\". \"n′eme\" written with a straight apostrophe.", KEPT],
    ["The library's \"Jesu Christi, Nwa David (Jesus Christ, Son of David)\" has these lines as its chorus, with other "
     "meanings (\"Tell it to the wise and he will become wiser\"...). This is the chant on its own with the list's "
     "meanings. Right to keep both?",
     "Tone marks kept as typed, though they differ between words (\"Akọro\" and \"akọrọ\"). Right?"]))

SECOND.append(update(                                                                         # 15
    "batch-3.json", "Anyi Na Jaginma", ["s-15"],
    [P("Chorus", ["Anyi g'aja gi mma\n(We will exalt You)\nN'ihi na imara mma\n(Because You are beautiful)",
                  "Ihunanya gi na obioma gi juru m anya\n(Your love and kindness overwhelm me)",
                  "Inweghi mgbanwe\n(You never change)\nOdighi onye dika gi\n(There is no one like You)",
                  "Ibu alpha na omega\n(You are the alpha and omega)\nAnyi nille g'aja gi mma\n(We will all give You praise)"])],
    ["Chorus"],
    ["Rebuilt from the list: its words and spelling (the library had \"Anyi na jaginma\", \"Nihi na\", \"jurum anya\", "
     "\"Inwegi\", \"Odigi\", \"n'omega\", \"Anyi nine na jaginma\") and its English meanings (the library had none). "
     "Same four slides.",
     "Renamed from \"Anyi Na Jaginma\" to \"Anyi G'aja Gi Mma (We Will Exalt You)\", the list's words, so the "
     "operator finds it by what is sung. \"g′aja\" written with a straight apostrophe."],
    ["The song now sings \"Anyi g'aja gi mma\" (the list) instead of \"Anyi na jaginma\" (the old copy), and is "
     "renamed to match. Right?"],
    added=["g'aja"], new_title="Anyi G'aja Gi Mma (We Will Exalt You)"))

SECOND.append(song(                                                                           # 16
    "Onye Anyi No Na Obi Ya Siri Ike (Strong and Mighty)", ["s-16"],
    [P("Chorus", ["Onye anyi no na obi ya siri ike\nOnye anyi no na obi ya kara aka\n"
                  "(The One in whose presence we are is strong and mighty)"])],
    ["Chorus"],
    ["Two lines and their one meaning on a slide. \"Ike\" -> \"ike\"; the comma and \"..\" at the line ends taken off.",
     "Meaning put in plain English: \"The one we are in his presence is strong and mighty\" -> \"The One in whose "
     "presence we are is strong and mighty\".", KEPT],
    ["The heading says \"Onye anyi Nunobi ya sirike\", the words \"Onye anyi no na obi ya siri ike\" (used). Right?"],
    added=["whose"]))

SECOND.append(song(                                                                           # 17
    "Nani Jehovah Bu Onye M Nwere (I Have Only Jehovah)", ["s-17"],
    [P("Chorus", ["Nani Jehovah bu onye m nwere\n(I have only Jehovah)",
                  "Eh, aga m abuku ya abu\n(I will lift up a song to Him)\nNani Jehovah bu onye m nwere\n(I have only Jehovah)"],
       ["Sung 2 times", ""])],
    ["Chorus"],
    ["The first line, typed twice (the second time \"by onye m nwere\", a slip), written once; \"Sung 2 times\" is in "
     "the notes.", KEPT]))

SECOND.append(song(                                                                           # 18
    "Jesus Obu Etua Ka Idi (Jesus, Is This How You Are)", ["s-18"],
    [P("Chorus", ["Jesus, obu etua ka idi\n(Jesus, is this how You are)\nOdighi onye di ka gi\n(There's none like You)",
                  "Ihe gi asogbue mu\n(Everything about You gladdens my heart)\nPapa, idi ka mmanu anwu\n(Father, You are sweet like honey)"])],
    ["Chorus"],
    ["Written in normal capitals (the list is all capitals); the commas and full stops at line ends taken off.",
     "Meaning slip put right: \"Everything about gladdens my heart\" -> \"Everything about You gladdens my heart\".", KEPT],
    ["The heading says \"Jesus Obu otua Ka idi\", the words \"JESUS OBU ETUA KA IDI\" (used). Right?"]))

SECOND.append(update(                                                                         # 19
    "batch-28.json", "Okwa Gi Lori Ihe Biara Ilo M (You Make Diviners Mad)", ["s-19"],
    [P("Chorus", ["Iloro ihe, ihe loro ihe biara ilom\n(You swallowed what came to swallow me)\n"
                  "Okwa gi loro ihe, ihe loro ihe biara ilom\n(Yes, You swallowed what came to swallow me)"]),
     P("Tag", ["You make diviners mad!\nFrustrate the plans of the enemy!"],
       ["From the church's older copy (the list does not have it)"])],
    ["Chorus", "Chorus", "Tag"],
    ["The list's two lines with their meanings are the Chorus (the list types them twice: the arrangement has two "
     "Choruses). The library's short line \"Okwa gi lori ihe biara ilo m\" is now the list's full line \"Okwa gi loro "
     "ihe, ihe loro ihe biara ilom\". The library's English lines kept as the Tag."],
    ["The library's \"Okwa gi lori ihe biara ilo m\" became the list's \"Okwa gi loro ihe, ihe loro ihe biara ilom\". "
     "Right?"]))

SECOND.append(song(                                                                           # 20
    "Ebube Ebube (Glory, Glory)", ["s-20"],
    [P("Call/Response", ["Ebube, ebube\n(Glory, glory)\nEbube\n(Glory)",
                         "Onye neme mma\n(He who does good)\nOnye nagwo oria\n(He who heals the sick)"],
       ["Call: Ebube, ebube; Response: Ebube", "Everyone answers \"Ebube\" (the list ends with it)"])],
    ["Call/Response"],
    ["Call and response on the first slide with their meanings; \"Call:\" and \"Response:\" moved to the notes.", KEPT]))

SECOND.append(song(                                                                           # 21
    "Obuli Wom Enu (He Has Lifted Me Higher)", ["s-21"],
    [P("Call/Response", ["Obuli wom enu\n(He has lifted me)\nHigher, higher"],
       ["Call: Obuli wom enu; Response: Higher, higher"])],
    ["Call/Response"],
    ["\"Call:\" and \"Response:\" moved to the notes; the answer \"Higher, higher\" (sung in English) is not in brackets.",
     KEPT]))

SECOND.append(song(                                                                           # 22
    "Ebe Nwere Eze Jesus (Since I Have King Jesus)", ["s-22"],
    [P("Chorus", ["Ebe nwere Eze Jisos\n(Since I have King Jesus)\nNgaga ne bu mu ebu\n(I am boastful and proud)"])],
    ["Chorus"],
    ["Capitals tidied (\"ebe nwere eze Jisos\" -> \"Ebe nwere Eze Jisos\"); the comma at the line end taken off.",
     "Meaning slip put right: \"boastful and proudful\" -> \"boastful and proud\".", KEPT],
    ["The heading says \"Jesus\", the words \"Jisos\" (kept on the slide). Right?"],
    added=["proud"]))

SECOND.append("Onaputawom Na Ala Apiti (He Has Saved Me from the Mud)")                       # 23

SECOND.append(song(                                                                           # 24
    "Enuwa Madu Bi (Let the Whole Earth Praise the Lord)", ["s-24"],
    [P("Chorus", ["Enuwa madu bi\n(Let the whole earth)\nJaya nma\n(Praise the Lord)",
                  "Enu jah Jehovah\n(Let us praise Jehovah)\nJaya nma\n(Praise the Lord)"])],
    ["Chorus"],
    ["The list's four Igbo lines and four English lines matched up in order, each meaning under its line.", KEPT],
    ["Igbo spelling kept as typed (\"Enuwa madu bi\", \"Enu jah Jehovah\"). Right?"]))

SECOND.append("Echetaram Ihe Omerem (I Remembered What He Did for Me)")                       # 25

SECOND.append(song(                                                                           # 26
    "Anya Ma Awugo (My Eyes Have Seen)", ["s-26"],
    [P("Chorus", ["Ayam ahuwo\n(My eyes have seen)\nNti m anuwo\n(My ears have heard)",
                  "Okwu onu mu ga n'eto\nOlu ebube Chukwu\n(The words of my mouth will praise the glorious works of God)"])],
    ["Chorus"],
    ["The list's English lines matched to the Igbo lines; the last two Igbo lines share one meaning. Commas at line "
     "ends taken off.", KEPT],
    ["The heading says \"Anya ma awugo\" (the title), the first line \"Ayam ahuwo\" (the slide). Which spelling is right?"]))

SECOND.append(song(                                                                           # 27
    "Oji Chukwu Ji Ihe (He Who Has God Has Everything)", ["s-27"],
    [P("Chorus", ["Oji Chukwu ji ihe\n(He who has God has everything)"], ["Sung 2 times"])],
    ["Chorus"],
    ["\"(2×)\" written once; \"Sung 2 times\" is in the notes. \"chukwu\" -> \"Chukwu\".", KEPT]))

USED_AS_IS = {   # in the playlists, not rebuilt: the library already has them (questions go to REVIEW.md)
    "Kele Nu Chineke Nihe Na Odinma (Give Thanks to God for He Is Good)": "First set 1: the same call and response.",
    "N'ime Chineke Mpim Adiwo Elu (In God I Make My Boast)": "First set 2: the same two lines.",
    "Jehovah Ni Di Ebube (Jehovah, You Are Glorious)": "First set 3: the same call and response (the list ends on "
        "\"Ebube (glory)\", not a slide).",
    "Obi Na Tom Uto (My Heart Is Glad)": "First set 4: the same two lines.",
    "Obim Jawa Jehovah Mma (My Soul Praises the Lord)": "First set 5 (\"Obim jawa Chukwu Nna\"): the same two lines.",
    "Onye Wé Anyi Kwere Ndi Ya Nkwa (God Who Promised His People)": "First set 6: the same six lines.",
    "Amara Nke Nnam Oo (The Grace of My Father)": "First set 7: the same call and response.",
    "Toya Toya Obu Dike (Praise Him, for He Is Mighty)": "First set 8: the same two lines.",
    "Agama Ja Gi Nma N'ututu (I Will Praise You in the Morning)": "First set 9 and second set 6: the same seven lines. "
        "Edited in ProPresenter today (10 Dec, 16:44): left as it is.",
    "Otua Ka Chineke M Ra (This Is How Great My God Is)": "First set 10: the same two lines.",
    "Kelerem Chineke Onye M Dabere (Help Me Thank God Whom I Trust)": "First set 11 (\"Onye nda bere\"): the same line, "
        "sung twice (call and response).",
    "Kele Chineke (Give Thanks to God)": "First set 12: the same call and response.",
    "No Gi De No Che Eze (Sit on the Throne, King)": "First set 13: the first two lines (the third is the first again).",
    "Ekele M Gi Eze (I Thank You My King)": "First set 14: the library's fuller song (the list's four lines are in it, "
        "spelled \"Ihe na eme bara uba\" and \"Anyi n'achiniri Gi aka enu\").",
    "Onwere Ihe Omere Mu (There Is Something He Did for Me)": "First set 15 (\"Owere ihe omerem\"). Someone edited it in "
        "ProPresenter on 6 Dec (both lines on one slide, no meanings): left as it is.",
    "Kpo Ya Omemma (Call Him the Doer of Good Things)": "First set 16: the same call and response.",
    "Eze Ndi Eze N'ezo N'okpuru Ya (The King Under Whom All Kings Hide)": "First set 17: the same song, with one more "
        "verse (\"A na-egbu achara...\").",
    "Onye Agoziri Agozi Ka M Bu Lee (I Am Blessed)": "First set 20: the same song.",
    "Idi Ebube (You Are Glorious)": "First set 21 (\"Ndi ebube, ndi omimi\"): the same song.",
    "Ndi Muozi Bi N'igwe (Glory, Honor, Power)": "First set 22: the Igbo verse is the list's song; the library song "
        "also has the English chorus \"Glory, honor, power\".",
    "Omerem Nma (He Has Done Me Well)": "First set 23: the same words (the list spells \"Omeremu mma\").",
    "Obata Obie Okwu (When God Arrives, Prayers Are Answered)": "First set 24, \"Eze Abata\": the same song (Chorus "
        "\"Obata obie okwu...\", Verse 1 \"Eze abata...\").",
    "Agam Esoro Ndi Muozi N'enye Gi Ekele": "Second set 1: the same six lines.",
    "Ole Igwe (Heaven Is the Better Place)": "Second set 5: the same words and meanings.",
    "Abba Muo, Abba Father": "Second set 8 (\"Abba me, Abba me / Abba father / Onye isi agha\").",
    "Ibuchi Mo (You Are My God)": "Second set 10: the same song, already on slides with meanings.",
    "Onaputawom Na Ala Apiti (He Has Saved Me from the Mud)": "Second set 23: the library's Chorus and Verse 2 are the "
        "list's lines (the song starts with Verse 1, which the list does not sing).",
    "Echetaram Ihe Omerem (I Remembered What He Did for Me)": "Second set 25: the same two lines.",
}
CONFIRM_AS_IS = {
    "Abba Muo, Abba Father": "The list sings \"Abba me, Abba me\"; this song says \"Abba muo, abba muo\". Is it the "
        "same song? (The library also has \"Abba Lei\": \"Abba lei! Abba lei! / Abba father / Onye isi-agha\".)",
    "Ndi Muozi Bi N'igwe (Glory, Honor, Power)": "The list has only the Igbo verse. Is the English chorus \"Glory, "
        "honor, power\" sung with it in this set? (If not, the operator skips it.)",
    "Onaputawom Na Ala Apiti (He Has Saved Me from the Mud)": "The list starts with the Chorus \"Onaputawom na ala "
        "apiti\"; the song's order starts with Verse 1 (\"Onaputa wom n'ime uwa ojo n'ile\"). Start at the Chorus?",
}


def titles(lst):
    return [s if isinstance(s, str) else s["title"] for s in lst]


PLAYLISTS = {"First Igbo Songs": titles(FIRST), "Second Igbo Songs": titles(SECOND)}


def batch():
    seen, out = set(), []
    for s in FIRST + SECOND:
        if isinstance(s, dict) and s["title"] not in seen:
            seen.add(s["title"])
            out.append(s)
    return out


# ---- Playlists -------------------------------------------------------------------------------------------------------
def pp_running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq ProPresenter.exe"], capture_output=True, text=True).stdout
    return "ProPresenter.exe" in out


def playlists_api():
    """ProPresenter OPEN: make (or fill) the two new playlists through the API (the API cannot delete a playlist)."""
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


def msg_uuid(s):
    return build([[1, 2, s.encode()]])


def playlist_item(title):
    f = safe_name(title) + ".pro"
    path = os.path.join(LIBRARY, f)
    top = parse(open(path, "rb").read())
    pres_uuid = next(v for fn, w, v in top if fn == 2)       # UUID message of the presentation
    arrangement = [v for fn, w, v in top if fn == 10]        # its selected arrangement (ProPresenter puts it here)
    url = build([[1, 2, path.encode()], [3, 0, 2], [4, 2, build([[1, 0, 10], [2, 2, f"Libraries/DCHQ Songs v2/{f}".encode()]])]])
    link = [[1, 2, url]] + ([[2, 2, arrangement[0]]] if arrangement else [])
    return build([[1, 2, pres_uuid], [2, 2, safe_name(title).encode()], [4, 2, build(link)]])


def remove_old():
    """ProPresenter CLOSED: rewrite Playlists\\Library with only the two new playlists (backup first)."""
    assert not pp_running(), "ProPresenter is open: close it first (it keeps playlists in memory and would overwrite the file)"
    for name, ts in PLAYLISTS.items():
        missing = [t for t in ts if not os.path.exists(os.path.join(LIBRARY, safe_name(t) + ".pro"))]
        assert not missing, f"{name}: not in the library yet: {missing}"
    old = open(PLAYLIST_FILE, "rb").read()
    os.makedirs(PLAYLIST_BACKUP, exist_ok=True)
    keep = os.path.join(PLAYLIST_BACKUP, "Library")
    if not os.path.exists(keep):
        shutil.copy2(PLAYLIST_FILE, keep)
    assert open(keep, "rb").read() == old, "backup differs from the current file: look before going on"
    top = parse(old)
    root = next(v for f, w, v in top if f == 3)
    rf = parse(root)
    before = [parse(v) for f, w, v in parse(next(v for f, w, v in rf if f == 12)) if f == 1]
    print("removing playlists:", [next(v for f, w, v in p if f == 2).decode() for p in before if
                                  next(v for f, w, v in p if f == 2).decode() not in PLAYLISTS])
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


# ---- Record -----------------------------------------------------------------------------------------------------------
def record(removed):
    b = json.load(open(os.path.join(HERE, "batch-46.json"), encoding="utf-8"))
    pp = os.path.join(HERE, "progress.json")
    prog = json.load(open(pp, encoding="utf-8"))
    assert "46" not in prog["batches"], "batch 46 is already in progress.json"
    prog["batches"]["46"] = {"songs": [s["title"] for s in b], "installed": True,
                             "source": f"{LIST} (the two Igbo praise sets the user pasted on 10 Dec 2026); no old library files",
                             "used_as_is": USED_AS_IS, "playlists": PLAYLISTS, "playlists_removed": removed}
    safejson.dump(prog, pp)
    new = [s for s in b if not s.get("replaces")]
    upd = [s for s in b if s.get("replaces")]
    L = ["", "## Batch 46 (Igbo praise sets, added 10 Dec 2026)", "",
         f"Made from the two sets the user pasted (saved in {LIST}), not from old copies. Two new playlists in the "
         f"list's order: \"First Igbo Songs\" ({len(PLAYLISTS['First Igbo Songs'])} songs) and \"Second Igbo Songs\" "
         f"({len(PLAYLISTS['Second Igbo Songs'])} songs). \"Agama Ja Gi Nma N'ututu\" is in both.",
         ("Old playlists removed: " + ", ".join(removed) + "." if removed else
          "Old playlists: the user asked to remove every playlist and chose to delete \"Call to Worship\" (4 songs) and "
          "\"Praise\" (24 songs, the Delta set of 9 Dec) by hand in ProPresenter (its API cannot delete a playlist); "
          "the songs stay in the library."), "",
         "New songs: " + "; ".join(s["title"] for s in new) + ".", "",
         "Updated in place (same id; old files in out/batch-46/replaced): " + "; ".join(
             s["title"] + (f" (was \"{s['replaces'][:-4]}\")" if s["replaces"] != safe_name(s["title"]) + ".pro" else "")
             for s in upd) + ".", "",
         "Used as they are: " + "; ".join(USED_AS_IS) + ".", ""]
    for s in b:
        if s["check"]:
            L.append(f"**{s['title']}**")
            L += [f"- Confirm: {c}" for c in s["check"]]
            L.append("")
    for t, note in USED_AS_IS.items():
        if t in CONFIRM_AS_IS:
            L += [f"**{t}** (used as it is)", f"- Note: {note}", f"- Confirm: {CONFIRM_AS_IS[t]}", ""]
    rp = os.path.join(HERE, "REVIEW.md")
    text = open(rp, encoding="utf-8").read().rstrip("\n") + "\n" + "\n".join(L).rstrip("\n") + "\n"
    open(rp, "w", encoding="utf-8").write(text)
    print("recorded batch 46:", len(b), "songs;", sum(len(s["check"]) for s in b) + len(CONFIRM_AS_IS), "things to confirm")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--playlists-api" in sys.argv:
        playlists_api()
        sys.exit(0)
    if "--remove-old" in sys.argv:
        remove_old()
        sys.exit(0)
    if "--record" in sys.argv:
        record([a.split("=", 1)[1] for a in sys.argv if a.startswith("--removed=")])
        sys.exit(0)
    for t in USED_AS_IS:
        assert os.path.exists(os.path.join(LIBRARY, safe_name(t) + ".pro")), t
    assert set(USED_AS_IS) == {t for t in FIRST + SECOND if isinstance(t, str)}, "USED_AS_IS and the lists differ"
    if not any(a in sys.argv for a in ("--build", "--install", "--install-new", "--install-updates")):
        assert not (os.path.isdir(BACKUP) and os.listdir(BACKUP)), \
            "batch 46 is installed (out/batch-46/replaced has the old files): batch-46.json is not written again"
        b = batch()
        json.dump(b, open(os.path.join(HERE, "batch-46.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump({"playlists": PLAYLISTS, "used_as_is": USED_AS_IS},
                  open(os.path.join(HERE, "playlists-2026-12-10.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote batch-46.json:", len(b), "songs (", sum(1 for s in b if s.get("replaces")), "updates);",
              {k: len(v) for k, v in PLAYLISTS.items()})
        sys.exit(0)
    b = json.load(open(os.path.join(HERE, "batch-46.json"), encoding="utf-8"))   # build exactly what was verified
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
    if any(a in sys.argv for a in ("--install", "--install-new", "--install-updates")):
        todo = b if "--install" in sys.argv else [s for s in b if bool(s.get("replaces")) == ("--install-updates" in sys.argv)]
        new = [s for s in todo if not s.get("replaces")]
        clash = [s["title"] for s in new if os.path.exists(os.path.join(LIBRARY, safe_name(s["title"]) + ".pro"))]
        assert not clash, f"not installed: already in the library: {clash}"
        changed = [s["replaces"] for s in todo if s.get("replaces") and sha(os.path.join(LIBRARY, s["replaces"])) != s["library_sha256"]]
        assert not changed, f"not installed: changed in ProPresenter since batch-46.json was written: {changed}"
        renamed_to = [safe_name(s["title"]) + ".pro" for s in todo if s.get("replaces") and s["replaces"] != safe_name(s["title"]) + ".pro"]
        clash = [f for f in renamed_to if os.path.exists(os.path.join(LIBRARY, f))]
        assert not clash, f"not installed: the new name is already in the library: {clash}"
        os.makedirs(BACKUP, exist_ok=True)
        for s in todo:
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
