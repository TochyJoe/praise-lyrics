"""The hand corrections for batch 2, applied on top of draft.py's automatic draft (python draft.py 2 --size 52).
Run: python patch_batch2.py  -> rewrites batch-2.json. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-2.json"), encoding="utf-8"))
assert len(B) == 52 and B[0]["from"] == ["A gbe okan wa s’ oke,  (We lif.pro"], "batch-2.json is not the expected draft"


def S(k, part=None):
    """The draft's slides of song k (all parts, or one part)."""
    return [t for p in B[k]["parts"] if part in (None, p["name"]) for t in p["slides"]]


def P(name, *slides, notes=None):
    p = {"name": name, "slides": list(slides)}
    if notes:
        p["notes"] = notes
    return p


def song(k, title=None, parts=None, order="keep", details=None, changes=None, check=None, added=None, merge=()):
    s = B[k]
    if title:
        s["title"] = title
    if parts is not None:
        s["parts"] = parts
    if order != "keep":
        s["order"] = order
    if details:
        s["details"] = details
    for m in merge:
        s["from"] = s["from"] + [f for f in B[m]["from"] if f not in s["from"]]
    if changes is not None:
        s["changes"] = ([f"{len(s['from'])} copies made into one."] if len(s["from"]) > 1 else []) + changes
    if check is not None:
        s["check"] = check
    if added:
        s["added_words"] = added
    return s


CUT = "English meaning cut off in your copy: "

song(0, "A Gbe Okan Wa S'oke (We Lift Our Hearts and Voices)",
     [P("Verse 1", *S(0)[0:2]), P("Verse 2", *S(0)[2:4]), P("Verse 3", *S(0)[6:8]), P("Verse 4", *S(0)[8:10]),
      P("Chorus", S(0, "Chorus")[0])],
     ["Verse 1", "Verse 2", "Verse 1", "Verse 3", "Verse 4", "Chorus", "Chorus", "Chorus", "Chorus"],
     changes=["Verse 1 was typed twice: written once, sung again by the song order where your copy had it.",
              "\"We give you all glory\" was typed 4 times: written once, sung 4 times by the song order.",
              "Spacing and commas around the English lines tidied."], check=[])
song(2, parts=[P("Chorus", "A na m enye gi ekele (I give you thanks)\nOmemma eh (Good God)\nI worship you",
                 notes=["Sung 3 times at the start (your copy said: Repeat thrice); \"Omemma eh\" sung 2 times"]),
               P("Verse 1", *S(2, "Verse 1"))], order=["Chorus", "Verse 1", "Chorus"],
     changes=["The chorus was typed twice with \"2x\" and a \"Repeat thrice\" part: written once, the repeats are in the slide notes and the song order."], check=[])
song(3, "Holy Forever (A Thousand Generations)",
     [P("Verse 1", *S(3, "Verse 1")[0:2]),
      P("Pre-Chorus", "Your name is the highest\nYour name is the greatest", "Your name stands above them all",
        "All thrones and dominions\nAll powers and positions", "Your name stands above them all"),
      P("Chorus", "And the angels cry, Holy\nAll creation cries, Holy", *S(3, "Chorus 1")[1:4]),
      P("Verse 2", *S(3, "Verse 2"), "We'll sing the song forever and amen")],
     ["Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "Chorus", "Pre-Chorus", "Pre-Chorus", "Chorus"],
     {"author": "Chris Tomlin, Jason Ingram, Phil Wickham, Brian Johnson, Jenn Johnson", "artist": "Chris Tomlin", "year": 2022, "number": 7201044},
     ["Real title Holy Forever (your copy was named by its first line).",
      "The part your copy marked \"Pre-Chorus (x2)\" is a Pre-Chorus, sung twice by the song order; the chorus typed twice is written once.",
      "\"All creations cries\" corrected to \"All creation cries\"."], [], ["creation"])
song(4, check=["Slide 1 shows only \"Abasi\" while the song's name is \"Abasi enye mi ofon obogho\": should slide 1 have the full line?",
               "\"Kop nangha 'se nangha k\" looks cut off in your copy. Please supply the rest."])
song(5, parts=[P("Chorus", "Abasi ayaya oh\n(My God is good oh)", "Ayayaya oh\nAbasi ayayaoh, ayaya na nando",
                 "My Lord is so good\nHe is so good", "My Lord is so good\nHe is so excellent",
                 notes=["", CUT + "(He...) and (My God is good oh, he...)", "", ""])],
     check=["Two English meanings are cut off in your copy (they are in the slide notes, not on screen). Please supply them."])
song(6, parts=[P("Chorus", "Abasi ayem ayene odudu\n(This God has power)", "Kop nagha esig anam ke idem", "Ayaya oh, Abasi mi ayaya o",
                 notes=["", CUT + "(See what it...)", ""])], merge=[7],
     changes=["\"Abasi ayem ayene odudu\" and \"Abasi Eyemi ayene odudu\" are the same song: made into one."],
     check=["Your two copies spell it differently (\"Abasi ayem\" / \"Abasi Eyemi\"; \"Kop nagha esig anam ke idem\" / \"Kop Na Asi Annam ki idem\"). I used the first. Please confirm.",
            "The English meaning of line 2 is cut off in your copy."])
song(8, "Abba Father (Okemuoo)",
     [P("Chorus", "Abba Father (Okemuoo)\nOke mmou na eti onwe ya", notes=["Line 1 sung 3 times"]),
      P("Verse 1", "Onye ga emerem ihe ina eme\nAbba Father, ibu oke mmuo", "Chinenye nwa, chinenye udo\nChinenye aku na uba",
        "Okwu gi bu eziokwu\nYour word is yea and amen", "Who can challenge Your power ehh\nWho can challenge Your authority",
        "Who can battle with the Lord\nNo nobody eeh", S(8, "Verse 1")[5]),
      P("Verse 2", "Tinye kwamu na egwu a maka ebukwam ji na okpa oo\nThe whole armour of God is written all over me",
        "Jesu teremu mmanu were ike ya nye muoo si mu gbagbuoo ekwensu\nNa olu ya n'ille\nAgama tua tua tua tua tua",
        "Die\nIn the name of Jesus, Amen!", notes=["", "", "\"Die\" sung 6 times"])],
     changes=["Capital letters in the middle of words fixed (IBU, NWA, yeA, oLu); \"amour\" corrected to \"armour\"; \"(okemuoo)3\" and \"Die 6\": the counts are in the slide notes."],
     check=[], added=["armour"])
song(11, "Abba Muo, Abba Father",
     [P("Chorus", "Abba muo, abba muo, Abba Father\nOnye isi agha", "Kpoba Abba Father onye isi agha\n(King of battle, call Him Abba Father, King of battle)")],
     merge=[10], changes=["\"Abam o abam o\" (\"Abba mo abba mo...\") is the same song: its English meaning is kept on slide 2."],
     check=["Your copies spell it \"Abba muo\" and \"Abba mo\". I used \"Abba muo\". Please confirm."])
song(12, parts=[P("Chorus", *S(12), notes=["", "Response", "", "Response", "", "Response"])],
     changes=["The \"Response:\" labels (which showed on screen) moved to the slide notes; each response is its own slide."], check=[])
song(13, parts=[P("Chorus", *S(13))])
song(14, "Abide with Me",
     [P("Verse 1", "Abide with me; fast falls the eventide\nThe darkness deepens; Lord, with me abide", S(14)[1]),
      P("Verse 2", "Swift to its close ebbs out life's little day\nEarth's joys grow dim; its glories pass away", S(14)[3]),
      P("Verse 3", "Not a brief glance I beg, a passing word\nBut as Thou dwell", S(14)[5]),
      P("Verse 4", S(14)[6], S(14)[7]), P("Verse 5", S(14)[8], S(14)[9]),
      P("Verse 6", "I need Thy presence every passing hour\nWhat but Thy grace can foil the tempter's power?", S(14)[11]),
      P("Verse 7", S(14)[12], "Where is death's sting? Where, grave, thy victory?\nI triumph still, if Thou abide with me"),
      P("Verse 8", S(14)[14], "Heaven's morning breaks, and earth's vain shadows flee\nIn life, in death, O Lord, abide with me"),
      P("Outro", S(14)[16])], None,
     {"author": "Henry F. Lyte (words)", "publisher": "Public domain", "year": 1847},
     ["Public-domain hymn: four lines your copy had cut off after an apostrophe (life's, tempter's, death's, Heaven's) restored from hymnary.org.",
      "The 8 verses are named Verse 1 to 8 (they were all one part)."],
     ["Verse 3 line 2 is cut off after \"But as Thou dwell\". This verse is not in hymnary.org's version, so it is left as typed. Please supply the rest or drop the verse."],
     ["life's", "little", "day", "earth's", "joys", "grow", "dim", "its", "glories", "pass", "away", "tempter's", "power",
      "death's", "sting", "where", "grave", "thy", "victory", "heaven's", "morning", "breaks", "and", "vain", "shadows", "flee"])
song(16, parts=[P("Chorus", *S(16), notes=B[16]["parts"][0].get("notes"))])
song(17, parts=[P("Verse 1", "Abum onye ehh\nOnye kambule", "Jesus, iji echere m echiche oma\n(Who are mine Lord that You are mindful of me)",
                  "Just negodu\nAs You dey take care of me Daddy ah", "Just negodu\nAs You dey take dey bless me Papa",
                  "Onye kambule\nIji echerem echiche oma", "I cannot thank You enough oo\nFor all that You have done",
                  notes=["", "", "Negodu = just look (from your other copy)", "", "", ""]),
                P("Vamp", "Dike\nDike na agha!", "Odogwu\nOdogwu na agha!\n(Mighty man in battle)")],
     changes=["Lines that were split across slides joined into whole phrases; empty and stray slides removed."],
     check=["The English line says \"Who are mine Lord\". Did you mean \"Who am I, Lord\"? Left as typed."])
song(18, "Ancient Words",
     [P("Chorus", "Ancient words, ever true\nChanging me and changing you", "We have come with open hearts\nOh let the ancient words impact")],
     changes=["\"Acient\" corrected to \"Ancient\"; the 5-line slide made into 2 slides."],
     check=["Your copy says \"let the ancient words impact\"; the published song (Lynn DeShazo) is usually sung \"impart\". Left as typed."],
     added=["ancient"])
song(19, "Adonai (From the Rising of the Sun)",
     [P("Verse 1", "Adonai\nSing Adonai", "Adonai\nAdonai", "Adonai\nCalling Him Adonai", "Adonai"),
      P("Pre-Chorus", S(19, "Verse 1")[4]), P("Chorus", *S(19, "Chorus")), P("Vamp", "Adonai\nAdonai"),
      P("Outro", "Adonai, Adonai\nAdonai, Adonai")],
     ["Verse 1", "Pre-Chorus", "Vamp", "Chorus", "Chorus", "Pre-Chorus", "Vamp", "Vamp"] + ["Chorus"] * 6 + ["Vamp"] * 6 + ["Outro"],
     changes=["32 slides became 9: each part written once, sung in your copy's order by the song order."], check=[])
song(20, parts=[P("Chorus", "Adonai, Adonai\nWe worship you, Adonai"),
                P("Verse 1", "All power is in your hands\nElshadai, oh Elohim", "There is no other God\nLike you, Adonai"),
                P("Bridge", "You are God all by yourself\nWhat you say, yes you will do", "There is no other God\nLike you, Adonai")],
     order=["Chorus", "Chorus", "Verse 1", "Verse 1", "Chorus", "Chorus", "Bridge", "Bridge", "Chorus", "Chorus"],
     changes=["15 slides became 5; the bridge lines that were split across slides joined into whole phrases."],
     check=["Your all-capitals copy sings verse 1 differently (\"Elshadai and Adonai, there's no one else like You\"). I used the other copy."])
song(21, parts=[P("Verse 1", *S(21, "Verse 1")), P("Chorus", *S(21, "Chorus 1")), P("Verse 2", *S(21, "Verse 2")),
                P("Chorus 2", *S(21, "Chorus 2")), P("Tag", *S(21, "Instrumental"))],
     changes=["Part names kept; the part named \"Instrumental\" has words, so it is now a Tag."])
song(23, parts=[P("Chorus", "Adua ke o, me'na chadua ke o", notes=[CUT + "(It...)"]),
                P("Verse 1", S(23)[1], "Chadua ke o, me", notes=["", CUT + "(It...)"])],
     order=["Chorus", "Verse 1", "Chorus"],
     changes=["Line 1 was cut off after the apostrophe on the slides; the full line is restored from the song's own name in your library."],
     check=["\"Chadua ke o, me...\" and the English meanings are cut off in your copy. Please supply them."])
song(24, "Afope F'Olorun (Now Thank We All Our God)", [P("Verse 1", *S(24))],
     changes=["The English lines are from \"Now Thank We All Our God\", now in the title so it can be found either way."])
song(26, parts=[P("Chorus", "Agam ahu, ihem ga-eme\nKam jawa Chineke mma", "Kam jawa Chineke mma")])
song(27, parts=[P("Chorus", S(27)[0], "Agam esoro ndi muozi n'aja ha gi mma\n(I join the host of angels to sing of your beauty)", S(27)[2],
                  "Ahihia di n'ohia efufe aka n'enye gi ekele\n(The trees in the forest wave in thanksgiving)", S(27)[4],
                  "Ha nasi (They all say)\nImela (Thank you)")],
     changes=["Brackets that were at the wrong end of a line moved back to the English lines; an empty slide removed."], check=[])
song(29, "Agama Ja Gi Nma N'ututu (I Will Praise You in the Morning)", [P("Chorus", *S(29))], merge=[28, 30],
     changes=["Three copies (n'otutu, n'ututu, nututu) made into one, from the most carefully typed copy."],
     check=["Your three copies differ: \"n'ututu\" / \"n'otutu\" / \"nututu\", and the last line (\"Aka m ahutughi onye dika gi\" / \"Agama hutu onye di ka gi\" / \"Akaim ahutu onye dika gi\"). I used the copy with the Igbo marks. Please confirm."])
song(31, parts=[P("Chorus", "Agbunure God\nJehovah overdo", "The All-sufficient God\nAgbunure ooo", "Mighty, mighty is Your name\nAgbunure God",
                  "Forever\nAgbunure God\nAgbunure ooo")])
song(32, "Ah! The Bible Says (No Matter What Comes My Way)",
     [P("Verse 1", "Ah!\nThe Bible says", "Once has He spoken\nTwice have I heard", "Once has He said it\nThat all power belongs to God"),
      P("Chorus", "No matter what comes my way\nI am victorious", "No matter what they say\nI am victorious"),
      P("Verse 2", "Who dey talk wetin God no talk\nI no dey hear wetin devil talk"),
      P("Vamp", *S(32, "Verse 3")),
      P("Verse 3", "Listen\nOnce has He spoken", "Twice have I heard\nOnce has He said it", "That all power belongs to God",
        "Jesu Kristi lo ba aye\nEverybody fara mò", "Jesu Kristi lo ba aye\nNo need to dey shalaye",
        "Eti mi o gbo\nKo gbo gbo ku gbo", "Enu mi o so\nKo so so so ku so"),
      P("Chorus 2", "No matter what comes my way\nI am victorious", "No matter what they say\n'Cause Olorun, Olorun got my back\nI am victorious"),
      P("Outro", *S(32, "Verse 5"))],
     ["Verse 1", "Chorus", "Chorus", "Chorus", "Verse 2", "Verse 2", "Vamp", "Chorus", "Chorus", "Verse 3",
      "Chorus 2", "Chorus 2", "Verse 2", "Verse 2", "Outro"],
     changes=["Named by its first line and its chorus (the old name was just \"Ah!\").",
              "39 slides became 23; lines that were split across slides joined into whole phrases; the order is your copy's."],
     check=["The two \"Soro\" parts differ a little (\"wetin\"/\"watin\", \"Ge ge\"/\"Isi gini\"), so both are kept: Vamp and Outro."])
song(33, "Eh Eh Eh, Ah Ah Ah", [P("Chorus", "Ah ah ah\nEh eh eh", "Ah ah ah\nOh oh oh")],
     changes=["The OneDrive copy's extra slide added."])
song(34, "Eh Eh Eh Eh (Iwo Loba Awon Oba)",
     [P("Tag", "Ah ah ah ah\nAh ah ah ah"), P("Chorus", "Eh eh eh eh\nEh eh eh eh"),
      P("Verse 1", "Iwo loba awon Oba\n(You are the King of kings)", "Eledumare O\n(The Creator of the Earth)"),
      P("Verse 2", "Oluwa Oluwa Etobi l'Oba oh\n(God, God, You are a Big God)", "Olorun\nAte rere kari aye")],
     ["Tag", "Chorus", "Chorus", "Chorus", "Tag", "Chorus", "Verse 1", "Verse 2", "Verse 1"],
     changes=["\"h eh eh eh\" fixed to \"Eh eh eh eh\"; 12 slides became 6, sung in your copy's order by the song order."], check=[])
song(36, "Ahh Eh, This Kind God (Another One No Dey)",
     [P("Chorus", "Ahh, eh, this kind God\nAnother one no dey, oh", "Another one no dey, oh",
        "(Ahh, eh, this kind God, another one no dey, oh) eh!", "Ahh, eh, this kind God, another one no dey, oh",
        "(Ahh, eh, this kind God, another one no dey, oh) eh-eh-eh"),
      P("Vamp", "This kind God, another one no dey, oh", "(This kind God, another one no dey, oh) oh, oh",
        "This kind God, another one no dey, oh", "(This kind God, another one no dey, oh) eh-eh-eh",
        notes=["Sung 3 times", "", "", ""])], None, merge=[35],
     changes=["Seven files of this song made into one (\"Ah eh\", \"Ah Eeeh\", \"Ahh, eh\", \"Ahhh ehhh\"...), from the fullest copy."],
     check=["Your copies spell the start differently (\"Ahh, eh\" / \"Ah eh\" / \"Ah Eeeh\" / \"Ahhh ehhh\", \"oh\" / \"ooo\"). I used the fullest copy's \"Ahh, eh ... oh\"."])
song(37, parts=[P("Chorus", "Aka aka ya\nAka Jehovah na'eme mma"), P("Verse 1", *S(37)[1:3])], order=["Chorus", "Verse 1", "Chorus"])
song(38, parts=[P("Chorus", S(38, "Chorus")[0]), P("Tag", *S(38, "Verse 1"))], order=["Chorus", "Chorus", "Tag"])
song(40, "Okechi Abata Ogbo (The Great God Has Arrived)",
     check=["The song's name (\"Okechi abata ogbo\") and its only slide (\"Akpolie Chukwu ebube...\") are different lines. Is a slide missing?"])
song(41, check=["This may be the same song as \"Akwalera Bari Ya Eh\" (spelled differently). Kept apart; tell me if they should be one."])
song(44, check=["This may be the same song as \"Akwelela Bari Ya Eh\" (spelled differently). Kept apart; tell me if they should be one."])
song(42, parts=[dict(B[42]["parts"][0], name="Verse 1")],
     changes=["The singer names (Aladdin:, Princess Jasmine:, Both:), which showed on screen, moved to the slide notes."])
song(43, parts=[{"name": p["name"], "slides": p["slides"],
                 **({"notes": [("" if (n or "").startswith("Meaning:") else n) for n in p["notes"]]} if p.get("notes") else {})}
                for p in B[43]["parts"]])
song(45, "All Hail the Power of Jesus' Name",
     [P("Verse 1", "All hail the power of Jesus' name!\nLet angels prostrate fall", "Bring forth the royal diadem\nAnd crown Him Lord of all", notes=["", "Sung 2 times"]),
      P("Verse 2", "O seed of Israel's chosen race\nNow ransomed from the fall", "Hail Him who saves you by His grace\nAnd crown Him Lord of all", notes=["", "Sung 2 times"]),
      P("Verse 3", "Let every tongue and every tribe\nResponsive to His call", "To Him all majesty ascribe\nAnd crown Him Lord of all", notes=["", "Sung 2 times"]),
      P("Verse 4", "Oh, that with all the sacred throng\nWe at His feet may fall!", "We'll join the everlasting song\nAnd crown Him Lord of all", notes=["", "Sung 2 times"])],
     None, {"author": "Edward Perronet (words)", "publisher": "Public domain"},
     ["Each verse's last two lines were typed twice: written once, \"Sung 2 times\" in the slide notes.", "4 verses named (they were all one part)."], [])
song(46, "All Heaven Declares",
     [P("Verse 1", "All heaven declares\nThe glory of the risen Lord", "Who can compare\nWith the beauty of the Lord?"),
      P("Chorus", "Forever He will be\nThe Lamb upon the throne", "I gladly bow the knee\nAnd worship Him alone"),
      P("Verse 2", "I will proclaim\nThe glory of the risen Lord", "Who once was slain\nTo reconcile man to God"),
      P("Chorus 2", "Forever You will be\nThe Lamb upon the throne", "I gladly bow the knee\nAnd worship You alone"),
      P("Tag", "And worship You alone")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus 2", "Chorus 2", "Chorus 2", "Chorus 2", "Tag"],
     {"author": "Noel Richards, Tricia Richards", "publisher": "Thankyou Music", "year": 1987, "number": 120556},
     ["Short 2-line slides and the sung order taken from your main copy (Chorus 2 four times)."],
     ["Your copies say both \"bow the knee\" and \"bow my knee\". I used \"the knee\" (your main copy).",
      "Your main copy's first chorus said \"TO worship Him alone\"; your other two copies say \"And\". I used \"And\"."])
song(47, "Million Little Miracles (All My Life)",
     [P("Verse 1", *S(47)[0:3]), P("Pre-Chorus", S(47)[3]), P("Chorus", *S(47)[4:6]), P("Verse 2", S(47)[6]),
      P("Bridge", *S(47)[7:9]), P("Chorus 2", *S(47)[9:12]), P("Outro", *S(47)[12:14])], None,
     {"author": "Chris Brown, Steven Furtick, Brandon Lake", "artist": "Elevation Worship, Maverick City Music"},
     ["Real title Million Little Miracles (your copy was named by its first line); parts named."], [])
song(48, parts=[P("Verse 1", "All other gods\nThey are the works of man", "But You are the Most High God\nThere's none like You"),
                P("Chorus", "Jehovah, You are the Most High!\nYou are the Most High God"),
                P("Bridge", "You are good and Your mercy is forever\nHallelujah!"),
                P("Vamp", "Jehovah eh-eh!\nJehovah aah-aah!", "Jehovah eh-eh!\nYou are the Most High God")],
     order=["Verse 1", "Verse 1"] + ["Chorus"] * 4 + ["Bridge"] * 4 + ["Chorus"] * 4 + ["Bridge"] * 4 + ["Chorus"] * 4 + ["Vamp"],
     changes=["12 slides became 5, sung in your main copy's order; the Vamp (\"Jehovah eh-eh!\") comes from your OneDrive copy and is put at the end."],
     check=["Your two copies end differently; the Vamp is placed last. Move it if it is sung elsewhere."])
song(49, "Worthy of It All (All the Saints and Angels)",
     [P("Verse 1", *S(49, "Verse 1")), P("Chorus", *S(49, "Chorus")[0:3]),
      P("Bridge", "Day and night, night and day\nLet incense arise", notes=["Sung 4 times"]),
      P("Tag", "I exalt Thee\nOh Lord", "We exalt You\nOh Lord")], None,
     {"author": "David Brymer, Ryan Hall", "year": 2012, "number": 6280644},
     ["Real title Worthy of It All; the bridge typed 3 times and a cut-off 4th becomes one slide sung 4 times.",
      "The \"I exalt Thee\" tag from your other copy is kept at the end."], [])
song(50, "All Things Are Possible (Almighty God My Redeemer)",
     [P("Verse 1", *S(50, "Verse 1")), P("Verse 2", *S(50, "Verse 2")), P("Verse 3", *S(50, "Verse 3")), P("Verse 4", *S(50, "Verse 4")),
      P("Chorus", "When I am weak You make me strong\nWhen I'm poor, I know I'm rich", "For in the power of Your name\nAll things are possible, all things are possible")],
     None, {"author": "Darlene Zschech", "artist": "Hillsong Worship", "year": 1997, "number": 2245140},
     ["Real title All Things Are Possible; one-line slides joined into 2-line slides."], [])
song(51, "Amanam (Lord You Have Done Me Well)",
     [P("Chorus", "Amanam", "Amanam\n(Lord You have done me well)", "Sosong!\n(Thank you)",
        "Amanam eyen Abasi\n(You have done me well, Son of God)", "Sosong\n(Thank you)")],
     changes=["The English meaning that was a part name is now under its line."], check=[])

# merged songs leave the batch (their files are in the song they joined)
for k in sorted([7, 10, 28, 30, 35], reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")")
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"[,;.:]+\)", ")", s)
    s = re.sub(r"[,;.]\s*\(", " (", s)
    s = re.sub(r"(\w)\(", r"\1 (", s)
    for w in ("God", "Lord", "Jesus", "Jehovah", "Adonai", "Elohim", "Chineke", "Olorun", "Oluwa"):
        s = re.sub(r"\b" + w.lower() + r"\b", w, s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = re.sub(r"[,;:.]+$", "", s).rstrip()
    i = next((k for k, ch in enumerate(s) if ch.isalpha()), None)
    if i is not None and s[i].islower() and s[:i].strip() in ("", "(", "'", '"'):
        s = s[:i] + s[i].upper() + s[i + 1:]
    return s


for s in B:
    for p in s["parts"]:
        p["slides"] = ["\n".join(tidy(ln) for ln in t.split("\n")) for t in p["slides"]]
        if p.get("notes") and not any(p["notes"]):
            del p["notes"]
    s["title"] = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s["title"]))

json.dump(B, open(os.path.join(HERE, "batch-2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs")
