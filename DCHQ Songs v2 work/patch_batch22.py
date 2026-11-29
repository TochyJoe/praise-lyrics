"""The hand corrections for batch 22, applied on top of draft.py's automatic draft (python draft.py 22 --size 24).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch22.py  -> reads the saved draft batch-22-draft.json and rewrites batch-22.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-22-draft.json"), encoding="utf-8"))
assert len(B) == 24 and B[0]["from"] == ["Me I don’t know where to start.pro"], "batch-22-draft.json is not the expected draft"
assert B[11]["from"] == ["7 Mountain of society - Copy.pro", "7 Mountain of society.pro"] and B[14]["from"] == ["[Verse] 2.pro"]
assert B[23]["from"][0] == "My hope is built on nothing less.pro" and B[16]["from"] == ["My faith has found a rest\xading.pro"]
MERGED = [4, 14, 16]
LEFT = {11: "\"7 Mountains of Society\": a list of seven words (Education, Media, Family...) for a teaching, not a song; it stays in "
            "the old library (REVIEW.md, batch 22)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"7 Mountain of society\" (two copies) is a list for a teaching (\"7 Mountains of society: Education, Media, Family, "
          "Religion, Entertainment, Government, Business\"), not a song, so it is not in DCHQ Songs v2. It is still in the old library."]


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
NOWRITER = "No writer could be confirmed online, so the title is the first line."

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "Me I Don't Know Where to Start (Na Why You Love Me So)",
     [P("Verse 1", "Me I don't know where to start\nMe I no fit solve the maths", "E dey blow my mind dey go o\nBecause since then",
        "When my life no make-y sense\nAnyhow You still remain my friend", "Until now na why You love me so"),
      P("Chorus", "Your love dey sing for my head like choir\nDa da da da", "The thing he dey catch-ey my heart like fire\nDa da da da",
        "Your love dey make my mind e dey wonder\nDa da da da", "Na why You love me so"),
      P("Verse 2", "Indeed indeed", "E dey hard me to believe believe\nSay my life fit be like this like this",
        "And it's all because of You o wooo o\nCos when I need I need", "If I ask You You dey give dey give\nIf I vex You You forgive ehn ehn ehn",
        "Na why You love me so"),
      P("Tag", "Na why You love me\nNa why You love me so", "Na why You love me so o"),
      P("Chorus 2", "Your love dey sing for my head like choir\nDa da da da", "The thing he dey catch-ey my heart like fire\nDa da da da",
        "Your love is taking me higher\nDa da da da", "Na why You love me so o"),
      P("Outro", "Da da da da da da da da da da\nNi ni ni ni ni ni ni ni ni ni da da da da", "Na why You love me so")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Chorus", "Tag", "Chorus 2", "Outro"],
     changes=["Your copy typed the whole song out (26 slides, the chorus 3 times): each part written once, and the sung order saved as "
              "the song order. The last chorus (\"Your love is taking me higher\") is Chorus 2.",
              "The \"…\" marks at the start of lines taken out; \"You\" with a capital for the Lord."],
     check=["The part names (Verse 1, Chorus, Verse 2, Tag, Chorus 2, Outro) are my reading of your copy, which had one part.",
            NOWRITER])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Messiah (Oloruko Nla)",
     [P("Chorus", "Messiah"),
      P("Verse 1", "Oloruko Nla\nThe One who bears a great name", "Ologo Didan\nShining glory", "Kiniun Nla\nThe great Lion",
        "Aje Bi Ina\nHe answers by fire", "Alagbara Nla\nThe Mightiest, the great Mighty One", "Olugbala\nThe Saviour",
        "Oluwosan\nThe Healer", "Olugbeja\nThe Defender", "Olugbanila\nThe true and only Saviour", "Olupese\nThe Provider",
        "Pari Pari Ola\nPerfect wealth", "Oba Awon Oba\nKing of kings", "Asaju Ogun\nLeader of war, Commander", "Akehin Ogun\nThe Rear Guard",
        "Oba Mimo\nHoly King", "To Je Mimo\nHe feast on holiness", "To Mu Mimo\nDrinks holiness", "To wo Mimo\nClothed in holiness",
        "To Jokosibi Mimo\nWho sits enthroned in holiness", "Mimo Mimo\nHoly, holy")],
     None,
     added=["Shining"],
     changes=["Named Chorus (\"Messiah\") and Verse 1 (the Yoruba names, each with its English meaning on the same slide).",
              "\"Shinning\" (a typing slip) written \"Shining\"; the \"/\" in \"The Mightiest/ The Great Mighty One\" and \"Leader of war/ "
              "Commander\" written as commas; normal capitals in the English lines."],
     check=["The part names (Chorus, Verse 1) are my reading of your copy, which had one part.",
            "\"He feast on Holiness\" (To Je Mimo) kept as typed. Should it be \"He feasts on holiness\"?"])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "Mi De Seko Yowe",
     [P("Chorus", "Mi de seko yowe\nYowe", "Oghene me\nYowe, yowe, yowe", "Sulu bru we\nYowe, yowe, yowe",
        notes=["Old part name (a meaning): Who is He?", "Old part name (a meaning): Jesus"])],
     None,
     changes=["The one-line slides put together; the old part names \"Who is He?\" and \"Jesus\" (English meanings) moved to the notes."],
     check=["Your copy had the meanings \"Who is He?\" and \"Jesus\" as part names. Which lines do they translate? Please give the "
            "meanings of the other lines if they should be on the screens.", ONLY])

# 3 (+4) ------------------------------------------------------------------------------------------------------
song(3, "Mighty, Mighty God",
     [P("Chorus", "Mighty, mighty God\nWe serve a mighty, mighty God", notes=["Leader, then the response sings it again"]),
      P("Verse 1", "You are mighty\nMighty", "Mighty God\nMighty", "Mighty, mighty, mighty\nMighty", notes=["Sung 3 times"]),
      P("Bridge", "You're mighty\nOlorun Agbaye o", "God of the Universe\nYou are mighty o", "Olorun Agbaye o\nGod of the Universe",
        "You are mighty o")],
     None,
     merge=[4],
     changes=["The three \"Mighty Mighty God\" copies and \"Mighty, mighty God\" (which has the Olorun Agbaye part) are one song: made one.",
              "\"(x3)\" and \"Response:\" moved to the notes; named Chorus, Verse 1 and Bridge.",
              "Your copies sing the \"You are mighty / Mighty\" lines a different number of times, so no song order is saved: the operator "
              "clicks through and goes back as the leader sings."],
     check=["I made the four \"Mighty Mighty God\" copies one song (the Bridge \"Olorun Agbaye o, God of the Universe\" is from \"Mighty, "
            "mighty God\"). Tell me if they are different songs.", NOWRITER])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Miracle No Dey Tire Jesus Oh",
     [P("Chorus", "Miracle no dey tire Jesus oh\nTo bless person no dey tire Jesus oh",
        "He don do am before, He still dey do am again, chai\nMiracle no dey tire Jesus")],
     ["Chorus", "Chorus"],
     changes=["Your copy has the chorus twice (with \"oh\" and \"o\"): written once, and the order saved as the song order."],
     check=[ONLY, NOWRITER])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "Miracle Worker (Your Name Is Yahweh)",
     [P("Verse 1", "Miracle worker\nMiracle worker", "Come and do a miracle\nA miracle today", notes=["", "Sung 2 times"]),
      P("Chorus", "Your name is Yahweh\nYour name is Yahweh", "You're the miracle working God\nYour name is Yahweh"),
      P("Verse 2", "Powerful healer\nYou are the powerful healer", "Come and heal so powerful\nSo powerful today",
        "You will heal so powerful\nSo powerful today"),
      P("Instrumental", ""),
      P("Verse 3", "Destiny Changer\nYou are a Destiny Changer", "Come and change a destiny\nA destiny today", notes=["", "Sung 2 times"])],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Instrumental", "Chorus", "Verse 3", "Chorus", "Instrumental", "Verse 1", "Chorus"],
     changes=["Your copy typed the whole song out (24 slides): each part written once, and the sung order saved as the song order.",
              "\"Instrument\" written as one blank Instrumental slide (it clears the words)."],
     check=["The part names (Verse 1, Chorus, Verse 2, Verse 3) are my reading of your copy.", NOWRITER])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "Mmadu Niile Na-asi Ebube",
     changes=["Your copy has the slide twice: written once, and the order saved as the song order."],
     check=["Your copy has only this one slide, with no English meaning. Is the rest of the song missing?"])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "Mmiri N'ebu Ogwe (Great Waters Carrying Fearful Storms)",
     [P("Chorus", "Mmiri n'ebu ogwe (Great waters carrying fearful storms)\nI worship You, I worship You",
        "I join the hosts of heaven\nTo adore and worship Your holy name", notes=["Sung 2 times", "Sung 2 times"]),
      P("Verse 1", "The precious Lamb of God\nThe living Word of God, we worship You",
        "We join the hosts of heaven\nTo adore and worship Your holy name", notes=["", "Sung 2 times"]),
      P("Tag", "Oke mmiri n'ebu ogwe (Great waters carrying fearful storms)\nI worship You, I worship You", notes=["Sung 2 times"])],
     None,
     changes=["\"(Repeat)\" taken off the slides and put in the notes as \"Sung 2 times\".",
              "Named Chorus, Verse 1 and Tag; \"You\" and \"Your\" with capitals for the Lord; normal capitals (\"the hosts of heaven\", "
              "\"Your holy name\")."],
     check=["The part names (Chorus, Verse 1, Tag) are my reading of your copy. The first line is \"Mmiri n'ebu ogwe\" and the last is "
            "\"Oke mmiri n'ebu ogwe\": kept as typed. Is \"Oke\" sung both times?"])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "Mo Wo Biti Mo Ti Bere (I Looked at Where I Started From)",
     [P("Chorus", "Mo wo biti mo ti bere\nI looked at where I started from", "Mo wo biti mo de\nI looked at where I am now",
        "Gbogbo ogo lo ye o ooo Baba\nAll glory belongs to You oooo Father", "Lo ye o o, Baba\nBelongs to You Father")],
     None,
     changes=["The comma at the end of the first line taken out; \"You\" with a capital for the Lord."],
     check=[ONLY])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Eze Ebube (More Than My Mouth Can Testify)",
     [P("Verse 1", "More than my mouth can testify\nMore than my mind can comprehend",
        "See I've seen the wonders of Your grace\nI'm so sure that this is not the end"),
      P("Chorus", "Eze ebube, see how far You've brought me\nEze ebube, I'm so glad You found me worthy",
        "I can see, I can tell\nAnd I know it's Your grace", "All my days\nI will sing Your praise"),
      P("Verse 2", "My heart is full of gratitude\nTo You and no one else but You",
        "I'm here only by Your grace\nThank You Jesus for not giving up on me")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 2"],
     details={"author": "David Ejila, Neon Adejo", "artist": "Neon Adejo"},
     changes=["Made from the fullest copy (LAPTOP); the parts written once and the order it is sung in saved as the song order.",
              "\"You\" and \"Your\" with capitals for the Lord.",
              "Title, writers and artist from Shazam and lyrics pages (\"Eze Ebube\", Neon Adejo); the church's first line in brackets."],
     check=["Two copies have an empty slide in the first chorus where the third copy has \"I can see, I can tell\". I used the chorus "
            "with those words both times.",
            "The last \"Verse 2\" in one copy begins \"Lord, I'm here only by Your grace\". I used \"I'm here only by Your grace\" both times."])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Munna Godiya Ka Allah Ah (We Are Grateful to You, Oh Lord)",
     [P("Chorus", "Munna godiya ka Allah ah\n(We are grateful to You oh Lord)", "Muna godiya ga Yesu mu\n(We are grateful to You our Lord)")],
     None,
     changes=["Made from the copy whose second line has its meaning in the slide (the other had it as a part name)."],
     check=["Your copies spell the first line \"Munna godiya ga allah ah\" and \"Munna godiya ka Allah ah\", and the second \"Muna\". "
            "I used \"Munna ... ka Allah\" and \"Muna ... ga Yesu\" as typed. Which spelling is right?", ONLY])

# 13 (+14) ----------------------------------------------------------------------------------------------------
song(13, "Yeshua (My Beloved Is the Most Beautiful)",
     [P("Verse 1", "My beloved is the most beautiful\nAmong thousands and thousands", notes=["Sung 4 times"]),
      P("Chorus", "Yeshua\nAh-ah-ah", "Ah-ah-ah\nYeshua", "Ah-ah-ah\nAh-ah-ah"),
      P("Bridge", "Yours is the kingdom\nYours is the power", "Yours is the glory forever, amen"),
      P("Vamp", "Pour your love on Jesus\nPour your all upon His feet", "Pour your all, pour your all, pour your all\nPour your love on God",
        "We behold You tonight Jesus")],
     ["Verse 1", "Chorus", "Bridge", "Bridge", "Vamp"],
     merge=[14],
     changes=["\"[Verse] 2\" is a second copy of this song: made one, with the words of the fuller copy.",
              "The verse, typed 4 times, written once with \"Sung 4 times\" in the notes; the Bridge, sung twice, in the song order.",
              "Title from lyrics and chord pages (\"Yeshua\", Song of Songs 5:10); the church's first line in brackets."],
     check=["The copy \"[Verse] 2\" sings \"Yeshu hu oo oo ah, ha aa aa aa\" and \"For Yours is the kingdom ... Is the glory forever and "
            "ever\". I used the other copy's words (\"Yeshua, Ah-ah-ah\", \"Yours is the glory forever, amen\").",
            "The second time, your copy begins the Bridge \"Oh, Yours is the kingdom\". The one Bridge part is used both times.",
            "The writer could not be confirmed for certain online, so none is filled in."])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "My Cry Always",
     [P("Chorus", "My cry always\nYou are my cry always", "Everything I'll ever be, I'll ever have\nComes from You",
        "That's why I pour my love on You\nThat's why I pour my love on You", notes=["", "Sung 2 times"]),
      P("Vamp", "Jesus, I pour my love on You\nI pour my love on You",
        notes=["Call and response: Leader \"Jesus, I pour my love on You\"; all \"I pour my love on You\"; sung 3 times"]),
      P("Bridge", "Your love is my consuming passion\nYou are my cry always", "I wanna know You, just like You know me\nI wanna pour my love on You",
        "'Cause everything I'll ever be, I'll ever have\nComes from You", "That's why I pour my love on You\nI pour my love on You",
        "Till every flesh, is crucify in You")],
     None,
     changes=["Your copy had one line on each slide: put two to a slide; the \"Call:\" and \"Resp:\" labels and the part name "
              "\"CALL AND RESPONSE\" moved to the notes; empty slides taken out.",
              "\"You\" with a capital for the Lord."],
     check=["\"Till every flesh, is crucify in You\" kept as typed. Should it be \"Till every flesh is crucified in You\"?", NOWRITER])

# 17 (+16) ----------------------------------------------------------------------------------------------------
song(17, "My Faith Has Found a Resting Place",
     [P("Verse 1", "My faith has found a resting place\nNot in device nor creed", "I trust the ever-living One\nHis wounds for me shall plead"),
      P("Chorus", "I need no other argument\nI need no other plea", "It is enough that Jesus died\nAnd that He died for me"),
      P("Verse 2", "Enough for me that Jesus saves\nThis ends my fear and doubt", "A sinful soul I come to Him\nHe'll never cast me out"),
      P("Verse 3", "My heart is leaning on the Word\nThe written Word of God", "Salvation by my Savior's name\nSalvation through His blood"),
      P("Verse 4", "My great Physician heals the sick\nThe lost He came to save", "For me His precious blood He shed\nFor me His life He gave")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus"],
     details={"author": "Eliza E. Hewitt (as Lidie H. Edmunds)", "year": "1890"},
     merge=[16],
     changes=["Named Verse 1-4 and Chorus (the refrain); the song order from the copy that marks \"Refrain\" after each verse.",
              "Words checked on hymnary.org: \"nor creed\", \"ever-living One\", \"The written Word of God\" and \"great Physician\", as in two "
              "of your copies (the third has \"or creed\" and \"The living Word\").",
              "The hidden hyphens in one copy's words (\"rest-ing\") taken out; commas and full stops at line ends taken out.",
              "Writer and year from hymnary.org (E. E. Hewitt, under the name Lidie H. Edmunds, 1890)."],
     check=[])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "Awesome (My God Is Awesome)",
     [P("Chorus", "My God is awesome, He can move mountains\nKeep me in the valley, hide me from the rain",
        "My God is awesome, heals me when I'm broken\nStrength where I've been weakened, forever He will reign"),
      P("Vamp", "My God is awesome, awesome, awesome, awesome\nMy God is awesome, awesome, awesome, awesome"),
      P("Tag", "He's holy, awesome\nHe's great, awesome", "He's mighty, awesome\nDeliverer, awesome", "He's holy, awesome\nProvider, awesome",
        "Protector, awesome", notes=["Leader sings the name; all answer \"Awesome\""])],
     ["Chorus", "Chorus", "Vamp", "Tag"],
     details={"author": "Charles Jenkins", "artist": "Pastor Charles Jenkins & Fellowship Chicago", "year": "2012"},
     changes=["The chorus, typed twice, written once and the order saved as the song order.",
              "The leader's names and the \"Awesome\" answer (\"He's Holy... Awesome...\") written two to a slide, without the dots.",
              "Title, writer and year from Shazam and lyrics pages (\"Awesome\", Charles Jenkins, 2012)."],
     check=["The \"He's holy, awesome\" slides are my layout of your copy's one-line slides (two names to a slide). Tell me if you want "
            "one name a slide again."])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "My God Is Not Their Mate (Odogwu)",
     [P("Chorus", "My God is not their mate\nYou can call Him the 'talk and do'", "Whatever He says He will do\nIt is already done"),
      P("Verse 1", "Ihem ji Akpokwa gi Odogwu (Why I call You mighty)\nIna emekwa mma Odogwu (Because You do good, Mighty One)",
        "Odogwu n'elu (Mighty in heaven)\nOdogwu n'ala (Mighty on earth)",
        "Odogwu (Mighty) everywhere I go\nOgada gidi gidi (Great and mighty God)"),
      P("Bridge", "Ana ama aka? (Can anyone challenge God?)\nOlo (Never)", "Who can challenge Jehovah?\nOlo (Never)"),
      P("Tag", "Jehovah, Nara ekele (Jehovah, take the praise)\nDe-eje (Thanks, Sir)", "Oya, Nara ekele (Take the praise)\nDe-eje (Thanks, Sir)")],
     None,
     changes=["Your copy had one part: named Chorus, Verse 1, Bridge and Tag."],
     check=["The part names (Chorus, Verse 1, Bridge, Tag) are my reading of your copy, which had one part.", NOWRITER])

# 20 ----------------------------------------------------------------------------------------------------------
song(20, "You Deserve It (My Hallelujah Belongs to You)",
     [P("Verse 1", "My hallelujah\nBelongs to You"),
      P("Chorus", "You deserve it\nYou deserve it"),
      P("Verse 2", "All of the glory\nBelongs to You"),
      P("Bridge", "Hallelujah, hallelujah\nHallelujah, hallelujah"),
      P("Vamp", "All the glory, all the honor\nAnd all the praise, all the praise", "You deserve it"),
      P("Vamp 2", "God we give You the glory, hallelujah\nGod we give You the praise, hallelujah",
        "All the glory, all the glory\nAnd all the honor, all the honor", "And all, all the praise\nYou deserve it", "You deserve it")],
     ["Verse 1", "Chorus", "Chorus", "Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Chorus", "Chorus", "Chorus", "Bridge", "Bridge",
      "Vamp", "Chorus", "Bridge", "Vamp 2", "Verse 1"],
     details={"author": "J.J. Hairston, David Bloom, Cortez Vaughn, Demond Reed", "artist": "JJ Hairston & Youthful Praise"},
     changes=["Your copy typed the whole song out (29 slides): each part written once, and the sung order saved as the song order.",
              "Empty slides taken out, and two one-line lead-in slides (\"My hallelujah\", \"You deserve it\" before \"All of the glory\") "
              "left out: the song order goes straight to the next part.",
              "Title and writers from MultiTracks and the Journal of Gospel Music (\"You Deserve It\", JJ Hairston & Youthful Praise)."],
     check=["The part names (Verse 1, Chorus, Verse 2, Bridge, Vamp, Vamp 2) are my reading of your copy, which had one part."])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "My Hands, My Feet",
     [P("Chorus", "My hands\nMy feet", "My whole body\nAll that I am", "Will sing hallelujah to You"),
      P("Vamp", "I will, I will give Him the dance\nJoin me, join me, give Him the dance, helele",
        "Let us give Him the dance\nFor everything that He's done for me")],
     None,
     changes=["Named Chorus and Vamp; the \"…\" before \"I will I will give him the dance\" taken out; \"Him\", \"He's\" and \"You\" "
              "with capitals for the Lord."],
     check=["Is \"I will give Him the dance\" part of this song, or another song your copy runs on into (it starts with \"…\")?", ONLY])

# 22 ----------------------------------------------------------------------------------------------------------
song(22, "My Heart, My Mind (It All Belongs to You)",
     [P("Chorus", "My heart, my mind\nMy soul belongs to You", "My love, my life\nIt all belongs to You", "Belongs to You"),
      P("Verse 1", "The songs we sing\nThey all belongs to You", "The air we breathe\nIt all belongs to You", "Belongs to You"),
      P("Bridge", "Yes, I surrender it all\nYes, I turn it all over", "Yes, it all belongs to You")],
     ["Chorus", "Chorus", "Verse 1", "Bridge", "Bridge"],
     changes=["The chorus and the \"Yes, I surrender it all\" part, typed twice, written once and the order saved as the song order.",
              "Lines split across slides (\"They all / Belongs to You\", \"It all / Belongs to You\") put back together.",
              "Normal capitals (\"My heart, my mind\")."],
     check=["\"The songs we sing, they all belongs to You\" kept as typed. Should it be \"they all belong to You\"?", NOWRITER])

# 23 ----------------------------------------------------------------------------------------------------------
song(23, "My Hope Is Built on Nothing Less (The Solid Rock)",
     [P("Verse 1", "My hope is built on nothing less\nThan Jesus' blood and righteousness",
        "I dare not trust the sweetest frame\nBut wholly lean on Jesus' name"),
      P("Chorus", "On Christ, the solid Rock, I stand\nAll other ground is sinking sand\nAll other ground is sinking sand"),
      P("Verse 2", "When darkness veils His lovely face\nI rest on His unchanging grace",
        "In every high and stormy gale\nMy anchor holds within the veil"),
      P("Verse 3", "His oath, His covenant, His blood\nSupport me in the whelming flood",
        "When all around my soul gives way\nHe then is all my hope and stay"),
      P("Verse 4", "When He shall come with trumpet sound\nO may I then in Him be found",
        "Dressed in His righteousness alone\nFaultless to stand before the throne")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus"],
     details={"author": "Edward Mote", "year": "1834"},
     changes=["Words checked on hymnary.org. The first copy had cut-off and changed words, put right from your LAPTOP copy, which "
              "has the hymn's words: \"nothing less\" (not \"else\"), \"Jesus' blood\", \"lean on Jesus' name\" (the word \"name\" was "
              "lost after the apostrophe), \"darkness veils\" (not \"hides\"), \"O may I\", \"Dressed in His righteousness alone\" (not "
              "\"In Him, my righteousness, alone\").",
              "\"His\" and \"Him\" with capitals for the Lord; commas and full stops at line ends taken out.",
              "Writer and year from hymnary.org (Edward Mote, 1834; tune SOLID ROCK by William B. Bradbury)."],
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
json.dump(B, open(os.path.join(HERE, "batch-22.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-22-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (3 merged into others, 1 not a song)")
