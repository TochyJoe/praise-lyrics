"""The hand corrections for batch 27, applied on top of draft.py's automatic draft (python draft.py 27 --size 22).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch27.py  -> reads the saved draft batch-27-draft.json and rewrites batch-27.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-27-draft.json"), encoding="utf-8"))
assert len(B) == 22 and B[0]["from"] == ["Ogoziwom o x4.pro"] and B[21]["from"] == ["OH THE GLORY OF YOUR PRESENCE.pro"], \
    "batch-27-draft.json is not the expected draft"
assert B[3]["from"] == ["Oh Chim lee.pro"] and B[7]["from"][0] == "Halle lu yah.pro" and B[9]["from"] == ["Oh Lord I dey Hail, I troway s.pro"]
MERGED = [7, 9]
LEFT = {0: "another copy of \"Ogoziwom O (He Has Blessed Me)\" (batch 26), the same line; that song also has its English meaning",
        3: "a short copy of \"Chim Le Ee, Chim Le Ah (My God, My God)\" (batch 4), which already has these lines and their meanings"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"Ogoziwom o x4\" is the same one line as \"Ogoziwom O (He Has Blessed Me)\" (batch 26), which also has the English "
          "meaning, so it was not copied twice.",
          "\"Oh Chim lee\" (\"Oh Chim lee, Chim lee (My God), Jehovah Jireh\") is a short copy of \"Chim Le Ee, Chim Le Ah (My God, "
          "My God)\" (batch 4), which already has these lines with their meanings, so it was not copied twice. Your copy starts "
          "with \"Oh Chim lee\"; the batch-4 song starts with \"Chim le ee\"."]


def P(name, *slides, notes=None):
    p = {"name": name, "slides": list(slides)}
    if notes:
        p["notes"] = notes + [""] * (len(slides) - len(notes))   # one note per slide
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


ONLY = "Your copy has only these lines. Is the rest of the song missing?"

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Oh Adullam",
     [P("Chorus", "Oh Adullam")],
     None,
     changes=["The dash in front of the line taken out; the part named Chorus (a one-line song)."],
     check=["Your copy has only the words \"Oh Adullam\". Is the rest of the song missing?"])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "Oh Be Lifted (Above All Other Gods)",
     [P("Chorus", "Oh be lifted\nAbove all other gods", "We lay our crowns\nAnd worship You",
        "Oh be lifted\nThere is no other God", "We lay our crowns\nAnd worship You",
        "Oh glorious God\nWe praise Your name", "We lay our crowns\nAnd worship You",
        "Oh powerful God\nWe praise Your name")],
     None,
     changes=["The six copies are one song: made one, in the order of the fullest copy (\"Oh be lifted above all other G\").",
              "The title slide \"OH BE LIFTED\" taken out; the long first slide split into two lines like the other copies; "
              "\"You\" and \"Your\" with a capital for the Lord."],
     check=["Three copies sing \"Above all other gods\", the fullest copy \"above all other God\", one \"Above all over gods\". "
            "Used \"Above all other gods\". Is that right?",
            "Two copies sing \"All glorious God\", the others \"Oh glorious God\". Used \"Oh glorious God\".",
            "Only the fullest copy has the \"There is no other God\" and \"Oh powerful God\" lines. Kept them."])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "The Heavens Declare Your Power and Royalty (Lord You Reign)",
     [P("Verse 1", "Oh God of Abraham, Isaac, David and my family",
        "Ruler of the universe\nWe have come to give You all the praise today",
        "And we declare that from generation to generation\nThou art God forevermore"),
      P("Chorus", "The heavens declare Your power and royalty\nLord You reign",
        "King of all ages, You are the Ancient of Days\nLord You reign",
        "Your throne is established in justice and righteousness\nLord You reign",
        "Great are You Lord, and greatly to be praised\nLord You reign"),
      P("Bridge", "We cry holy, holy is our God\nLet Your glory, glory fill this place"),
      P("Vamp", "Arugbo Ojo\n(The Ancient of Days)", "Iwo l'aseda, l'awon eda, l'ameda o!\n(Creator of all, possessing all knowledge)",
        "Arugbo Ojo\n(The Ancient of Days)", "Iwo l'oni iyin, kaabo, kaabo, ma rora\n(All praises are Yours, we welcome You, welcome)",
        "Arugbo Ojo\n(The Ancient of Days)",
        notes=["Sung 2 times. Yoruba", "", "Sung 2 times"])],
     None,
     changes=["One long group split into Verse 1 (the opening prayer), Chorus (\"Lord You reign\"), Bridge and Vamp (the Yoruba "
              "lines), as the words go.",
              "\"(x2)\" taken off the slides into the notes; \"You\" and \"Your\" with a capital for the Lord; the comma before "
              "\"In justice\" taken out."],
     check=["I could not find this song published under these words, so it is titled by your file's name, with \"Lord You Reign\". "
            "Who sings it, and is the title right?",
            "The part names (Verse 1 for the opening prayer, Bridge for \"We cry holy\") are my reading of the words. Please confirm."])

# 5 (+7) ------------------------------------------------------------------------------------------------------
song(5, "Oh Jesus, You're the Lily of the Valley",
     [P("Chorus", "Oh Jesus, You're the lily of the valley\nSweet Jesus, You're the bright and morning star",
        "Oh Jesus, You're the mighty man in battle\nI call You Jesus, the master of all the world"),
      P("Bridge", "Hallelujah", "I call You Jesus\nThe master of the world", notes=["Sung 3 times"]),
      P("Vamp", "Mighty God\nYou have done marvellous things", "You have done glorious things\nYou have done wonderful things")],
     None,
     merge=[7],
     changes=["\"Halle lu yah\" and \"Oh Jesus You are the Lilly of\" are this song: made one. The \"Mighty God, You have done marvellous "
              "things\" part is from \"Oh Jesus You're the Lily of the Valley\" only.",
              "\"Lilly\" spelled \"lily\" as in the other copy; \"Halle lu yah\", typed on three slides, written once as \"Hallelujah\" "
              "with \"Sung 3 times\" in the notes; the capitals typed for shouting (\"HALLELUJAH\", \"I CALL\") made normal."],
     check=["Two copies sing \"the Master of all the world\" the first time and one \"the master of the world\". Used \"of all the "
            "world\" the first time and \"of the world\" after the hallelujahs, as the two copies do."])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "Oh Jesus (Your Name Is Wonderful)",
     [P("Chorus", "Oh Jesus\nOh Jesus", "Your name is wonderful\nOh Jesus", "Your name is powerful\nOh Jesus",
        "Your name is glorious\nOh Jesus")],
     None,
     changes=["\"WONDERFUL\" in normal letters; \"(Your Name Is Wonderful)\" added to the title so it is not mixed up with the other "
              "\"Oh Jesus\" songs."],
     check=[ONLY])

# 8 (+9) ------------------------------------------------------------------------------------------------------
song(8, "Oh Lord, I Dey Hail (I Throway Salute)",
     [P("Chorus", "Oh Lord, I dey hail, I throway salute o\nFor everything You do, oh Lord, I throway salute o",
        "For the life that I live, oh Lord, I throway salute\nAh ah, I salute You o"),
      P("Verse 1", "The life that I live, the air that I breathe\nThe peace that I have, the joy that You give", "I throway salute"),
      P("Vamp", "Oh Lord, I dey\nI throway salute oh", "Ah ah, I salute oh!\nEh eh, I salute oh!", notes=["Call and response"])],
     None,
     merge=[9],
     changes=["The two copies are one song: made one. The Chorus and Verse from \"Oh Lord I dey Hail, I troway s\", the call and "
              "response from \"Oh Lord I day hail,I trowey sa\" (its part name \"Call and response\" is in the notes).",
              "The title slide \"OH LORD, I DEY HAIL\" and the long \"oooooo\" taken out; one spelling, \"throway\", used everywhere."],
     check=["Your copies spell it \"troway\", \"throway\", \"trowey\" and \"throwey\". Used \"throway\" everywhere. Which spelling "
            "do you want?"])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Magnificent and Holy (Oh Lord, Magnificent and Holy Is Your Name)",
     [P("Verse 1", "Oh Lord, magnificent and holy is Your name\nHow excellent and worthy to be praised",
        "Hallelujah, hallelujah to You Lord\nMagnificent and holy is Your name"),
      P("Chorus", "Hallelujah, hallelujah\nHallelujah to Your name", "Hallelujah, hallelujah\nHallelujah to the Lamb that was slain"),
      P("Tag", "Magnificent and holy is Your name\nMagnificent and holy is Your name",
        "Hallelujah, hallelujah to You Lord\nMagnificent and holy is Your name",
        "Magnificent and holy is Your name\nMagnificent and holy is Your name", "Magnificent and holy is Your name")],
     ["Verse 1", "Verse 1", "Chorus", "Tag"],
     changes=["The first part, typed twice, written once and the order saved (it twice, then the Chorus, then the Tag); the "
              "part your copy called Chorus split into Chorus (the hallelujahs) and Tag (the ending).",
              "\"Halle-lujah\" written \"hallelujah\"; normal capitals."],
     check=["A sheet-music listing names a published song \"Magnificent and Holy\" with these first words, credited to Israel "
            "Houghton. I could not confirm the writer, so no details are filled in. Is the title right?"])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "How Excellent Is Your Name (Oh Lord, My God)",
     [P("Chorus", "Oh Lord, my God\nHow excellent is Your name", "In all the earth\nHow excellent is Your name",
        "Oh Lord, my God\nHow excellent is Your name"),
      P("Bridge", "How excellent, how excellent\nHow excellent is Your name", notes=["Sung 2 times"]),
      P("Vamp", "How powerful is Your name\nOh Lord", "How powerful is Your name\nHow glorious is Your name",
        "How wonderful is Your name\nOh Lord", "How beautiful is Your name\nOh Lord")],
     None,
     changes=["Named Chorus, Bridge and Vamp by the words; the \"How excellent\" slide, typed twice (once in two slides), "
              "written once with \"Sung 2 times\" in the notes; an empty slide taken out.",
              "The capitals typed for shouting (\"POWERFUL\", \"yoUR NAME\") made normal; \"God\" and \"Your\" with a capital."],
     check=["Your copy has \"How powerful is Your name\" twice (once with \"Oh Lord\") and \"How glorious\" without \"Oh Lord\". "
            "Kept as typed."])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Oh Lord, We Praise Your Name",
     [P("Chorus", "Oh Lord, we praise Your name\nWe praise Your name", notes=["Sung 2 times"])],
     None,
     changes=["The slide, typed twice, written once with \"Sung 2 times\" in the notes."],
     check=["Your copy has only this one slide. Is the rest of the song missing?"])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Oh Lord, What a Wonderful God You Are",
     [P("Chorus", "Oh Lord, what a wonderful God You are")],
     None,
     changes=["An empty slide taken out."],
     check=["Your copy has only this one line. Is the rest of the song missing?"])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "My Lover (Oh Na Na)",
     [P("Intro", "Oh na na ahh ehh\nEhh eh eh eh eh o", "Oh na na ahh ehh\nEhh eh eh eh eh"),
      P("Chorus", "You be my Lover eh eh eh eh eh"),
      P("Verse 1", "I say You never fail eh eh eh eh oh oh oh\n(You never fail eh eh eh eh)",
        "Day by day by day by day\nYou're still the same eh eh oh oh oh",
        "(You're still the same eh eh)\nAnd Your glory knows no end eh eh oh oh oh", "(Forever and ever more)"),
      P("Bridge", "Na your own oh\nJesus na your own oh oh", "(Na your own oh\nJesus na your own oh)"),
      P("Vamp", "Take all the glory na your own oh\nJesus na your own oh", "(Na your own oh\nJesus na your own oh)"),
      P("Tag", "Take all the glory na your own oh\nJesus na you get am oh oh", "(Na your own oh\nJesus na your own oh)")],
     ["Intro", "Intro", "Chorus", "Verse 1", "Chorus", "Verse 1", "Chorus", "Bridge", "Vamp", "Vamp", "Tag"],
     details={"artist": "Mercy Chinwo"},
     changes=["Each part written once and the order of your copy saved as the song order (the intro twice, the verse twice, "
              "\"Take all the glory\" twice). The part names \"My Lover eh eh eh eh eh\" made standard names.",
              "Title: the song is \"My Lover\" by Mercy Chinwo (from a lyrics page); \"(Oh Na Na)\" added because your copy "
              "starts with it."],
     check=["The lines in brackets (\"(You never fail...)\", \"(Na your own oh...)\") are the answers sung back, as in your copy. "
            "They stay on the screens. Is that how you want them?"])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "Oh Na, Oh Na (I Have Come to Give You Worship)",
     [P("Intro", "Oh na, oh na\nAh ah"),
      P("Verse 1", "I have come to give You worship", "I have come to give You thanks\nI have come to give You praises",
        "I have come to lift my hands o, Papa\nYeah, iye, oh-oh"),
      P("Verse 2", "Only You deserve my worship\nOnly You deserve my praise", "Your name I will exalt o\nYour banner will I raise o, Papa",
        "Oh, yeah, oh-oh"),
      P("Chorus", "Said I'm thanking You for life, Lord\nThanking You for peace of mind",
        "Thanking You for mercies\nLord You've been so good to me, oh-oh",
        "Said I'm thanking You for life, Lord\nThanking You for peace of mind",
        "Thanking You for mercies\nLord You've been too good to me, oh-uh"),
      P("Vamp", "Jesus o, Jesus o\nJesus o, Jesus o", "My Jesus o, Jesus o\nJesus o", "We will praise Your name, oh-oh-oh\nForever and ever",
        notes=["", "", "The last time, your copy ends \"Forever and ever, eh-eh-eh\""])],
     ["Intro", "Verse 1", "Verse 2", "Chorus", "Vamp", "Vamp"],
     merge=[],
     changes=["The two copies are one song: made from the fuller copy (\"Oh na, oh na (excel on the bea\"); the intro line \"Ah ah\" "
              "from the shorter copy (its long dots taken out); an empty slide taken out.",
              "Named Intro, Verse 1, Verse 2, Chorus and Vamp by the words; the Vamp, typed twice, written once and the order saved."],
     check=["I could not find this song published, so it is titled by its first lines. Who sings it?",
            "The Vamp's last line the second time is \"Forever and ever, eh-eh-eh\" in your copy; it is in the notes, not on a "
            "slide of its own."])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "Incredible God (Extraordinary Strategist)",
     [P("Intro", "Oh oh, oh oh oh oh\nEh"),
      P("Verse 1", "Anytime I call, You answer\nAny door I knock, You open", "You're an Incredible God\nIncredible God",
        notes=["Your copy marks a time of speaking in tongues before this part"]),
      P("Chorus", "You're an Incredible God\nIncredible God, Incredible God"),
      P("Bridge", "Extraordinary strategist\nImpossibility specialist",
        "You're seated in heaven\nYou made the earth Your footstool, Incredible God"),
      P("Tag", "Ooo, ooo, ooo, ooo\nIncredible God")],
     ["Intro", "Verse 1", "Chorus", "Verse 1", "Bridge", "Bridge", "Chorus", "Chorus", "Chorus", "Tag", "Tag", "Tag", "Tag",
      "Chorus", "Chorus", "Chorus", "Chorus", "Bridge", "Bridge"],
     details={"artist": "Mercy Chinwo", "year": "2020"},
     changes=["Each part written once and your copy's order saved as the song order; the part names (\"Speaking in Tongues\", "
              "\"Extraordinary strategist...\") made standard names, and the speaking in tongues put in the notes; empty slides "
              "taken out.",
              "The long lines split into two; full stops and commas at the ends of lines taken out.",
              "Title: the song is \"Incredible God\" by Mercy Chinwo (2020, from a lyrics page); \"(Extraordinary Strategist)\" "
              "added because that is the line your file is named by."],
     check=["Your copy's second time through the verse has \"Incredible God\" alone, and the last \"You're seated in heaven\" "
            "slides end without \"Incredible God\". The same slides are used each time.",
            "Your copy has an empty part named \"Oh oh oh Jesus\" near the end (probably sung freely). It has no slide here. "
            "Should it have one?"])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "Oh Lord, We Magnify Your Name",
     [P("Chorus", "Oh Lord, we magnify Your name\nOh Lord, we magnify Your name",
        "For the things that You have done\nAnd the battles You have won",
        "Only You are worthy of the praise\nWe magnify Your name", "We magnify Your name\nGlorify Your name, oh Lord",
        notes=["One copy sings this 3 times"])],
     None,
     changes=["The five copies are one song: made one, with the last slide (\"Glorify Your name\") from \"Oh Oh Lord\" and \"Oh Lord "
              "We magnify your Name\".",
              "\"You\" and \"Your\" with a capital for the Lord; \"GLORIFY\" in normal letters; the long slide of \"Lord we magnify "
              "your name\" split into lines."],
     check=["Three copies sing \"worthy of the praise\", one \"of my praise\" and one \"of our praise\". Used \"the praise\".",
            "One copy starts \"Oh oh Lord, we magnify Your name\". Used \"Oh Lord\" as the others do."])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "Oh Oh Oh, Oghene Doh (Thank You Lord)",
     [P("Chorus", "Oh oh oh\nOh oh oh", "Doh doh doh\nOghene doh", "Oghene doh", "Thank You Lord\nWe thank Lord", "We thank You",
        notes=["Sung 2 times"])],
     None,
     changes=["The first slide, typed twice, written once with \"Sung 2 times\" in the notes; \"You\" with a capital for the Lord."],
     check=["\"We thank Lord\" is as typed. Should it be \"We thank You Lord\"?",
            "This may be the same song as \"Do Oghene Do (Thank You Lord)\" (batch 5). Kept apart because the words differ.",
            ONLY])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "Oh Oh Oh, Blessing and Honour (To Jesus Our Lord)",
     [P("Chorus", "Oh oh oh, blessing and honour\nTo Jesus our Lord")],
     None,
     changes=["Typed in capitals: normal capitals."],
     check=["Your copy has only this one slide. Is the rest of the song missing?"])

# 20 ----------------------------------------------------------------------------------------------------------
song(20, "Oh Oh Oh Oh, We Worship You",
     [P("Chorus", "Oh oh oh oh\nWe worship You")],
     None,
     changes=["\"You\" with a capital for the Lord."],
     check=["Your copy has only this one slide. Is the rest of the song missing?"])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "Oh, the Glory of Your Presence",
     [P("Chorus", "Oh, the glory of Your presence\nWe Your temple give You reverence", "So arise to Your rest\nAnd be blessed by our praise",
        "As we glory in Your embrace\nAs Your presence now fills this place"),
      P("Verse 1", "Jesus all-glorious\nCreate in us a temple", "Called as living stones\nWhere You're enthroned",
        "As You rose from death in pow'r\nSo rise within our worship", "Rise upon our praise\nAnd let the hand that saw You raised",
        "Clothe us in Your glory\nDraw us by Your grace"),
      P("Outro", "Come and rise from Your rest\nAnd be blessed by our praise",
        "As we glory in Your embrace\nAs Your presence now fills this place")],
     None,
     details={"author": "Steve Fry", "publisher": "Birdwing Music", "year": "1983"},
     changes=["Empty slides taken out; the part \"Ending\" named Outro; normal capitals (\"OH\", \"Your rest\").",
              "Title and details: \"Oh, the Glory of Your Presence\" by Steve Fry, 1983, Birdwing Music (hymnary.org, praisecharts)."],
     check=[])

# the merged and left-out songs leave this batch
for k in sorted(MERGED + list(LEFT), reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("’", "'").replace("‘", "'").replace("⁠", "").replace("‎", "")
    s = s.replace("\xad", "")
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"\)\)+", ")", s)
    s = re.sub(r"[,;:.]+\)", ")", s)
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
        if p.get("notes"):
            p["notes"] = (p["notes"] + [""] * len(p["slides"]))[:len(p["slides"])]
            if not any(p["notes"]):
                del p["notes"]
        else:
            p.pop("notes", None)
    s["title"] = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s["title"]))
    assert not re.search(r'[?:*"<>|/\\]', s["title"]), s["title"]

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
json.dump(B, open(os.path.join(HERE, "batch-27.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-27-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (2 merged into others, 2 copies of earlier songs not copied)")
