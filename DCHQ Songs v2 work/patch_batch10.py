"""The hand corrections for batch 10, applied on top of draft.py's automatic draft (python draft.py 10 --size 25).
Merged songs leave the batch (MERGED below); their files join the song they merged into.
Run: python patch_batch10.py  -> rewrites batch-10.json. Every word still has to pass verify_words.py.
Re-running it needs a fresh draft (python draft.py 10 --size 25), before batch 10 is added to progress.json.
A saved copy of the draft is batch-10-draft.json (copy it back to batch-10.json to re-run after that point)."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-10.json"), encoding="utf-8"))
assert len(B) == 25 and B[0]["from"] == ["Here’s my victory dance oh.pro"] and B[1]["from"] == ["Hey.pro"], "batch-10.json is not the expected draft"
assert B[5]["from"] == ["Higher x8.pro"] and B[20]["from"] == ["Hosanna, Hosanna, Hosanna Oma.pro"] and B[22]["from"] == ["Hosanna in the highest 1.pro"]
MERGED = [5, 20, 22]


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


# 0 -----------------------------------------------------------------------------------------------------------
NEVER = "He has never lost a battle\nFrom age to age"
EH = "Pantocrato\nEh, eh, eh"
WIN = "Na you dey fight\nNa me dey win, oh"
V1C2 = ["Verse 1", "Chorus 2"]
song(0, "Here's My Victory Dance (Pantocrato)",
     [P("Verse 1", "Here's my victory dance oh\nTo Jehovah", "He has never lost a battle\nFrom age to age oh"),
      P("Chorus", "Pantocrato\nOh oh oh", "Na you dey fight\nNa me dey win oh", notes=["Leader: Say; Shout His name"]),
      P("Verse 2", "Here's my victory shout\nTo Jehovah", "'Cos has never lost a battle\nFrom age to age", notes=["", "Leader: Shout His name"]),
      P("Bridge", "We win\nWithout fighting", "We win\n'Cos we've got God on our side", "We win\nWithout trying", "Every time we win\n'Cos we've got God on our side"),
      P("Tag", "Yes we've got on our side"),
      P("Chorus 2", EH, WIN, notes=["Leader: What's His name?"]),
      P("Verse 3", "Have you seen the Lord lie? (No, no, no)\nHeard that He failed? (No, no, no)", NEVER),
      P("Verse 4", "Have you seen the Lord failed? (No, no, no)\nHeard that He lied? (No, no, no)", NEVER),
      P("Verse 5", "Do you have your result? (Yeah, yeah, yeah)\nAnd your receipt? (Yeah, yeah, yeah)", NEVER),
      P("Bridge 2", "Here's my victory clap\nPantocrato", "Eh, eh, eh", WIN),
      P("Verse 6", "Here's my victory shout\nAh, eh"),
      P("Vamp", "Here's my victory\nPantocrato", "Eh, eh, eh", "Na you dey fight\nNa me dey win oh", "He's my victory"),
      P("Outro", EH, "Na you dey fight\nNa me dey", "Win, win, win, win\nWin, win, win", "(I dey win oh) win, win, win\nWin, win, win",
        "Na you dey fight\nNa me dey", "Win, win, win, win\nWin, win, win", "(Let the winners make a joyful noise) win, win, win\nWin, win, win",
        WIN, "Jesus, Jesus, Jesus!", notes=["Leader: Shout that name"])],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 1", "Chorus", "Bridge", "Bridge", "Tag"] + V1C2 * 3 + ["Verse 3", "Chorus 2"] * 3 +
     ["Verse 4", "Chorus 2"] + ["Verse 5", "Chorus 2"] * 3 + ["Bridge 2"] * 4 + V1C2 * 2 + ["Verse 6", "Chorus 2"] * 2 + V1C2 + ["Vamp", "Outro"],
     changes=["The long copy (116 slides, most of them repeats) is written as parts, each once; the song order sings it as your copy does.",
              "The leader's calls that were typed as part names or in brackets (Say, Shout His name, What's His name?, Shout that name) are in the notes.",
              "\"Na you de fight\" typed \"dey\" like the rest of the song; normal capitals (\"Eh, Eh, Eh\", \"the lord\")."],
     check=["Verse 2: \"'Cos has never lost a battle\" may be missing \"He\". Left as typed: please confirm.",
            "Tag: \"Yes we've got on our side\" may be missing \"God\". Left as typed: please confirm.",
            "Verse 4 (sung once) swaps the words: \"Have you seen the Lord failed? / Heard that He lied?\". Left as typed: please confirm.",
            "The first choruses are typed \"Oh oh oh\" and the later ones \"Eh, eh, eh\". Kept both (Chorus, Chorus 2): tell me if they are sung the same."])

# 1 -----------------------------------------------------------------------------------------------------------
B[1]["from"] = B[1]["from"] + ["Kadosh, Kadosh, Kadosh.pro", "Kadosh Kadosh 1.pro"]
song(1, "Kadosh (Is the Lamb of God)",
     [P("Intro", "Hey\nKadosh, Kadosh", "The Holy Lord God Almighty\nHey"),
      P("Chorus", "Kadosh, Kadosh, Kadosh, Kadosh, Kadosh\nKadosh, Kadosh, Kadosh, Kadosh, Kadosh",
        "Is the Lamb of God who sits upon the throne\nHey, He alone is worthy of our praise"),
      P("Vamp", "Sing Kadosh, Kadosh\nKadosh, Kadosh", "(Kadosh, Kadosh, Kadosh) Kadosh, Kadosh\n(Kadosh, Kadosh)",
        "(Kadosh, Kadosh, Kadosh) is the Lamb of God\n(Is the) who sits (Lamb of God who sits upon the throne) whoa",
        "Sing He alone is worthy (He alone is worthy of our praise)\nSing it again, say, sing Kadosh, Kadosh",
        "(Kadosh, Kadosh)\n(Kadosh, Kadosh, Kadosh) Kadosh, Kadosh", "(Kadosh, Kadosh)\n(Kadosh, Kadosh, Kadosh) is the Lamb of God",
        "(Is the) yeah, yeah, (Lamb of God who sits upon the throne) He alone\nIs worthy say (He) hey (alone) hey (is) hey (worthy of our praise)",
        "Ah, ah-ah, ah-ah, ah-ah-ah-ah, say",
        "(Ah, ah-ah, ah-ah, ah, ah, ah, ah, ah-ah, ah-ah) ah, ah-ah, ah-ah\n(Ah, ah-ah, ah-ah, ah, ah, ah, ah, ah-ah) is the Lamb of God",
        "(Is the) yeah, yeah, (Lamb of God who sits upon the throne)\nHoly are You, Lord, said He alone is worthy",
        "(He alone is worthy of) say it again (our praise)",
        notes=["", "", "", "", "", "", "", "Hook", "", "", ""])],
     None,
     details={"author": "Joseph Oscar Mettle", "artist": "Joe Mettle"},
     changes=["Made from the fullest copy (\"Hey\"); the two short \"Kadosh, Kadosh, Kadosh\" copies are the same chorus.",
              "\"Kadosh, Kadosh / Kadosh, Kadosh, Kadosh\" typed on two slides is one 2-line slide; the label \"hook\" is in the notes; the missing last bracket added.",
              "Writer and artist from Shazam (\"Kadosh\", Joe Mettle)."],
     check=["One of your copies sings \"You're the Lamb of God...\" where the others sing \"Is the Lamb of God...\". I used \"Is the\". Please confirm.",
            "The Vamp is typed as on the recording, with the backing singers in brackets. Please check it reads well on the screens."])

# 2 -----------------------------------------------------------------------------------------------------------
IB = "Idara Abasi ayogo ke esit mi\nIma Abasi ayogo ke esit mi"
song(2, "You Are Good (Oluwa Darasimi O)",
     [P("Intro", "Hey hey hey hey\nOluwa darasimi o", "Hey hey hey hey\nBaba ti gbemileke"),
      P("Verse 1", "Love way no dey disappoint\nNever tries to prove a point to me", "One way or another\nYour will for me is sure in my life",
        "Something to discover\nEvery day I walk with You, so would You",
        "Guide me, guide me\nIn the shadow of Your wings, I know You hide me, hide me",
        "Away from the turbulent winds\nOh Rock of Ages, cleft for me, I pray", "Help my will to stay\nI'm empowered by Your grace", "Only to know that"),
      P("Chorus", "Even in my weakness, You are good\n(You are good)", "Even when I'm broken, You are good\n(You are good)",
        "And in sunshine or rain, Lord, You are good\n(You are good)", "So I am not forsaken, You are good\n(You are good)"),
      P("Verse 2", "Every day of my life, I'm reminded of Your goodness\nAnd every word that You speak is a token of Your fullness",
        "Ten thousand tongues are not enough\nFor me to ever say it all", "You overwhelm me with Your love\nAnd I keep going on and on"),
      P("Chorus 2", IB, notes=["In Ibibio"]),
      P("Verse 3", "You give me reasons to be happy\nAnd saturate my heart with love"),
      P("Pre-Chorus", "And after all is said and done\nI am assured that")],
     ["Intro", "Verse 1", "Chorus", "Intro", "Verse 2", "Chorus 2", "Verse 3", "Chorus 2", "Pre-Chorus", "Chorus"],
     details={"artist": "Greatman Takit, Nathaniel Bassey"},
     added=["Help", "grace"],
     changes=["The second copy (\"Olorun t'O l'agbara oh (The Al 1)\") starts with the Osuba Re song and then sings this song; its lines of this song are used here.",
              "Empty lines taken out and the lines paired again; the chorus as your second copy types it (\"... You are good\", then \"(You are good)\").",
              "\"Help\" and \"grace\" were typed with look-alike letters from another alphabet; typed in normal letters so they can be searched.",
              "Artist from notjustok.com and africangospellyrics.com (\"You Are Good\", Greatman Takit ft. Nathaniel Bassey)."],
     check=["Your two copies spell the Ibibio lines differently (\"Idara Abasi ayogo ke esit mi\" / \"Idara abasi ayo nke si mmi\"). I used the first. Please confirm.",
            "Your copy shows this order but ends before the last chorus; the song order ends with the Chorus as your second copy sings it."])

# 3 + 5 ---------------------------------------------------------------------------------------------------------
song(3, "Higher, Lift Jesus Higher", [P("Chorus", "Higher\nLift Jesus higher", notes=["Your copy: \"Higher x8\""])], merge=[5],
     changes=["\"x8\" taken off the slide (it is in the notes); normal capitals."],
     check=["Your copies have only this one slide, marked \"x8\". Is the rest of the song missing?"])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "Higher, Higher I Will Go",
     [P("Verse 1", "Higher, higher I will go\nThe Spirit of the Lord is alive inside of me", "Deeper, deeper I will go\nTo know the love of God is my delight"),
      P("Chorus", "I won't settle for less\nThere is more for me in the Holy Ghost", "I won't settle for less\nNever again"),
      P("Vamp", "Never again\nNever again")],
     None,
     changes=["Made from the copy that pairs each \"Higher\" / \"Deeper\" line with its own line; the full stops at the line ends taken off."],
     check=[])

# 6, 7 ----------------------------------------------------------------------------------------------------------
song(6, "His Name Is Higher Above All Other Names", [P("Chorus", "His name is higher above all other names\nHis name is Jesus, His name is Lord")],
     changes=["Normal capitals; one line split in two."],
     check=["This and \"His Name Is Higher Than Any Other\" may be one song typed two ways. Kept as two: tell me if they should be one."])
song(7, "His Name Is Higher Than Any Other", [P("Chorus", "His name is higher than any other\nHis name is Jesus, His name is Lord")],
     changes=["Made from the copy with clean lines (the other runs the words on over two lines)."], check=[])

# 8 -----------------------------------------------------------------------------------------------------------
# four more copies of "His Name Is Jehovah (Iron Breaker)", already built in batch 4 with the same two slides: not copied twice
LEFT_OUT = {f: "another copy of \"His Name Is Jehovah (Iron Breaker)\" (batch 4), same words, not copied twice" for f in B[8]["from"]}

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "His Name Is Life (His Name Is Master)",
     [P("Chorus", "His name is Master\nSavior, Lion of Judah", "Blessed Prince of Peace\nShepherd, Fortress", "Rock of Salvation\nLamb of God is He",
        "Son of David, King of the Ages\nEternal Life, Holy Lord of Glory", "His name is Life")],
     details={"author": "Carman Licciardello, William J. Gaither", "publisher": "Gaither Music Company, Some-O-Dat Music", "year": 1983},
     changes=["Title, writers, publisher and year from hymnary.org and digitalsongsandhymns.com (\"His Name Is Life\"); commas between the names."],
     check=["Your copy has only the chorus. Are the verses missing?"])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Hold Somebody, Tell Him He's Blessed", check=[])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Holy Are You Lord",
     [P("Chorus", "Holy are You Lord\nAll creation call You God", "Worthy is Your name\nWe worship Your Majesty"),
      P("Chorus 2", "Holy are You Lord\nAll creation call You God", "Worthy, worthy, worthy is Your name\nWe worship Your Majesty"),
      P("Verse 1", "Awesome God, how great thou art\nYou are God, mighty are Your miracles", "We stand in awe of Your holy name\nLord we bow and worship You"),
      P("Bridge", "King of kings, Lord of lords, everlasting King\nSavior, Redeemer, soon coming King", notes=["Sung 6 times"]),
      P("Vamp", "Awesome\n(You are awesome in this place) Awesome", "(I worship, I worship, I worship) Awesome\n(Ehhhh eh eh eh eh) Awesome",
        "(You stop the death, you are awesome) Awesome\n(You cause the dead to rise again, awesome) Awesome", "(Ehhhh ehh ehh ehh ehh) Awesome",
        "(Oh oh oh uh huh) Awesome is Your name",
        notes=["", "", "Leader before it: You open the blind eyes, you are awesome", "", "Leader before it: Awesome my God"])],
     ["Chorus", "Chorus 2", "Verse 1", "Chorus", "Chorus", "Verse 1", "Bridge", "Vamp"],
     changes=["Made from the fuller copy; its 4-line slides are 2-line slides; each part is written once and the song order sings it as that copy does.",
              "The bridge (typed 6 times) is one slide with the note \"Sung 6 times\"."],
     check=["Verse 1 is typed \"Lord we bow down and worship You\" once and \"Lord we bow and worship You\" twice. I used \"bow and worship\". Please confirm.",
            "Two of the leader's lines were typed as part names (\"You open the blind eyes, you are awesome\", \"Awesome my God\"). They are in the notes, not on the screens.",
            "Your other copy ends with \"Awesome, awesome, You are awesome\" instead of the Vamp. I used the fuller copy's ending."])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Holy Ghost, There's a Room Only for You", [P("Chorus", "Holy Ghost, Holy Ghost\nThere's a room only for You")],
     changes=["Normal capitals (the copy was all capitals)."], check=["Your copy has only this one slide. Is the rest of the song missing?"])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Hallowed Be Your Name (Holy Holy, Lord You're Worthy)",
     [P("Verse 1", "Holy holy\nLord, You're worthy", "And I'm honored to sing Your praise", "King of glory, God Almighty\nHallowed be Your name",
        "All creation, every nation\nHas its being by Your Word", "As it is done up in Heaven\nLet it be done here on earth", "Let it be done here on earth"),
      P("Chorus", "Hallowed be Your name\nHallowed be Your name", "Hallowed be Your name\nLord and majesty", "Divine authority\nHallowed be Your name")],
     ["Verse 1", "Chorus", "Chorus"],
     changes=["Title from worshipchords.com (\"Hallowed Be Your Name\"); \"King of glory, God Almighty\" put on one slide so the phrase is not split."],
     check=[])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "Holy Holy, God Almighty",
     [P("Verse 1", "Holy Holy, God Almighty\nIt's a privilege to worship You", "Maker of all universe\nIt's an honour just to stand before You"),
      P("Pre-Chorus", "With a grateful heart, I lift my hands to You\nProclaiming Lord, You reign", "(Lord, You reign!)", notes=["Sung twice"]),
      P("Chorus", "Great are You, Lord\nYou're greatly to be praised", "Greatly to be praised\nFather, You reign"),
      P("Tag", "Great are You, Lord")],
     ["Verse 1", "Verse 1", "Pre-Chorus", "Chorus", "Chorus", "Tag"],
     changes=["The verse and chorus typed twice are written once and sung twice by the song order.",
              "A 3-line slide that was a shorter typing of the chorus, and an empty slide, removed; the last slide (all capitals) is the Tag in normal capitals."],
     check=["\"Great Are You Lord, Greatly to Be Praised\" (batch 7) is this song's chorus on its own. Kept as two songs: tell me if one should go."])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "Holy, Holy, Holy! Lord God Almighty",
     [P("Verse 1", "Holy, holy, holy! Lord God Almighty!\nEarly in the morning our song shall rise to thee",
        "Holy, holy, holy! merciful and mighty!\nGod in three Persons, blessed Trinity!"),
      P("Verse 2", "Holy, holy, holy! all the saints adore thee\nCasting down their golden crowns around the glassy sea",
        "Cherubim and seraphim, falling down before thee\nWho was and is and evermore shall be"),
      P("Verse 3", "Holy, Holy, Holy! though the darkness hide thee\nThough the eye of sinful man thy glory may not see",
        "Only thou art holy; there is none beside thee\nPerfect in pow'r, in love, and purity"),
      P("Verse 4", "Holy, holy, holy! Lord God Almighty!\nAll thy works shall praise thy name, in earth, and sky, and sea",
        "Holy, holy, holy! merciful and mighty!\nGod in three Persons, blessed Trinity")],
     None,
     details={"author": "Reginald Heber", "year": 1826},
     changes=["The number \"1.\" taken out of the title; the 1-line slides of verses 1 and 2 are 2-line slides; the four verses named.",
              "Words checked line by line against hymnary.org (Reginald Heber; 4 verses, all in your copy)."],
     check=["Verse 2 ends \"Who was and is and evermore shall be\"; hymnary.org has \"Which wert, and art, and evermore shalt be\". Left as your copy sings it.",
            "Verse 3 ends \"in love, and purity\"; hymnary.org has \"in love, in purity\". Left as typed."])

# 16 + 20 -------------------------------------------------------------------------------------------------------
song(16, "Hosanna, Oma David O (Son of David)", [P("Chorus", "Hosanna, Hosanna\nHosanna, Oma David o\n(Son of David)")], merge=[20],
     changes=["Made from the longer copy (\"Hosanna, Hosanna, Hosanna Oma David o\"); the English meaning from the other copy is under it."],
     check=["One copy sings \"Hosanna, Oma David o\", the other \"Hosanna, Hosanna, Hosanna Oma David o\". I used the longer. Please confirm.",
            "Your copies have only this one slide. Is the rest of the song missing?"])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "Hosanna Diri Eze Nke Eluigwe (Hosanna to the King of Heaven)",
     [P("Chorus", "Hosanna diri Eze nke eluigwe\n(Hosanna to the King of Heaven)", "Onye na achi eze rue ebighi ebi\n(The King who rules forever)",
        "Ndi muo ozi nile ha na akpo isi na ala\n(All the angels bow down in worship)",
        "Ha na asi nso nso ka Chineke di\n(They say \"Holy, Holy is the Lord God Almighty\")", notes=["", "", "", "Leader (one copy): Glory!"]),
      P("Verse 1", "Onye ndi Muo Ozi na mmadu nekele\n(The One whom angels and humans praise)",
        "Onye ndi Muo Ozi na mmadu n'akpo isi ala nye\n(The One whom angels and humans bow before)",
        "Ha wee tie nso\n(They cry \"Holy\")", "Ha wee tie nso, nso, nso ka Jehovah di\n(Holy, Holy, Holy is the Lord)")],
     None,
     changes=["Made from the copy with the English meanings; the meanings that were typed as part names are under their lines; the first four lines are the Chorus (your short copy is just these)."],
     check=["Chorus line 4: one copy sings \"ka Chineke di\", the other \"ka Jehovah di\". I used \"Chineke\". Please confirm."])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "Hosanna (Lord, We Lift Up Your Name)",
     [P("Verse 1", "Hosanna, Hosanna\nHosanna in the highest", "Lord, we lift up Your name\nWith our hearts full of praise", "Be exalted, O Lord, our God\nHosanna in the highest"),
      P("Verse 2", "Jesus, Jesus, Jesus is the King of kings\nJesus, Jesus, Jesus is the King of kings", "Lord, we lift up Your name\nWith hearts full of praise",
        "Be exalted, O Lord, our God\nJesus is the King of kings"),
      P("Verse 3", "Glory, glory, glory to the King of kings\nGlory, glory, glory to the King of kings", "Lord, we lift up Your name\nWith our hearts full of praise",
        "Be exalted, O Lord, our God\nGlory to the King of kings")],
     None,
     details={"author": "Carl Tuttle", "year": 1985, "number": 21545},
     changes=["The labels \"verse 1 of 3\" (a part name) and \"(verse 2 of 3)\" (on a slide) taken out; the three verses named.",
              "Writer, year and CCLI number from hymnary.org and praisecharts.com (\"Hosanna\", Carl Tuttle)."],
     check=["Verse 2 is typed \"With hearts full of praise\" (verses 1 and 3: \"With our hearts\"). Left as typed: please confirm."])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "Hosanna, Hosanna (We Proclaim That You Are King)",
     [P("Chorus", "Hosanna, Hosanna, Hosanna in the highest\nHosanna, we proclaim that You are King",
        "Hosanna, Hosanna, Hosanna, You're forever\nHosanna, we proclaim that You are King")],
     changes=["Each \"Hosanna, Hosanna\" line is on the slide with its \"we proclaim\" line, so no slide is a copy of another."],
     added=["You're"],
     check=["\"Hosanna, You're forever\" left as typed: please confirm."])

# 21 + 22 -------------------------------------------------------------------------------------------------------
song(21, "Hosanna in the Highest (Let Our King Be Lifted Up)",
     [P("Chorus", "Hosanna in the highest\nLet our King be lifted up, Hosanna"),
      P("Chorus 2", "Hosanna in the highest\nLet our King be lifted up, Hosanna, Hosanna", "Oh, Hosanna in the highest\nLet our King be lifted up, Hosanna",
        "Sing Hosanna in the high, in the highest\nThank You Lord", "Let the King be lifted, lifted, Hosanna", notes=["Leader: Be lifted up"]),
      P("Bridge", "Be lifted higher, higher\nBe lifted higher", "Jesus, You be lifted higher, higher\nBe lifted higher", "Jesus, You be lifted higher\nHigher, higher",
        "Jesus, You be lifted higher\nHigher, be lifted higher", "Jesus, be lifted higher\nHigher, be lifted higher"),
      P("Outro", "King be lifted up, Hosanna", "Hosanna in the highest\nLet our King be lifted up", "Let our King be lifted up\nLet our King be lifted up, Hosanna")],
     ["Chorus", "Chorus", "Chorus 2", "Bridge", "Outro"], merge=[22],
     changes=["Made from the fuller copy; the chorus typed twice is written once and sung twice by the song order; the leader's call \"Be lifted up\" (a part name) is in the notes."],
     check=["Outro: \"King be lifted up, Hosanna\" may be missing its first words (\"Let our King...\"?). Left as typed: please confirm."])

# 23, 24 --------------------------------------------------------------------------------------------------------
song(23, "Hosanna in the Highest, Unto Jesus Son of God", [P("Chorus", "Hosanna in the highest\nUnto Jesus, Son of God")],
     changes=["Normal capitals; the empty slide removed."], check=["Your copy has only this one slide. Is the rest of the song missing?"])
song(24, "Hosanna, Oh Hosanna", [P("Chorus", "Hosanna, oh Hosanna")],
     changes=[], check=["Your copy has only this one line. Is the rest of the song missing?"])

# the merged songs leave this batch (their files are in the song they joined)
for k in sorted(MERGED + [8], reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("⁠", "").replace("‎", "")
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
        if p.get("notes"):
            p["notes"] = (p["notes"] + [""] * len(p["slides"]))[:len(p["slides"])]
            if not any(p["notes"]):
                del p["notes"]
    s["title"] = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s["title"]))

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
json.dump(B, open(os.path.join(HERE, "batch-10.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": []}, open(os.path.join(HERE, "batch-10-left-out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs (3 merged into others, 1 already built in batch 4)")
