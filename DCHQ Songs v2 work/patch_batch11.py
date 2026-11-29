"""The hand corrections for batch 11, applied on top of draft.py's automatic draft (python draft.py 11 --size 25).
Merged songs leave the batch (MERGED below); their files join the song they merged into. Copies of songs already
built in earlier batches leave it too (LEFT_OUT; their files go into done_files and progress.json "not_copied").
Run: python patch_batch11.py  -> reads the saved draft batch-11-draft.json and rewrites batch-11.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-11-draft.json"), encoding="utf-8"))
assert len(B) == 25 and B[0]["from"] == ["Hosanna to the Lamb of God.pro"], "batch-11-draft.json is not the expected draft"
assert B[7]["from"] == ["Be Still And Know That I Am God-LAPTOP-A36PNDUE.pro"] and B[9]["from"] == ["I call him ebubedike( I call h.pro"]
assert B[18]["from"] == ["I come before you today.pro"] and B[22]["from"] == ["I exalt Thee, I exalt Thee.pro"]
MERGED = [9, 18]
LEFT = {7: "another copy of \"Be Still and Know That I Am God\" (batch 4), not copied twice; its other slide is listed in REVIEW.md (batch 11)",
        22: "the chorus of \"I Exalt Thee\" (batch 6), not copied twice; its \"We exalt Thee\" lines are listed in REVIEW.md (batch 11)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = [
    "Be Still and Know That I Am God (batch 4): a second copy (\"Be Still And Know That I Am God-LAPTOP-A36PNDUE\") has one "
    "different slide, \"I am the Lord who saves and heals / In You, Lord God, I put my trust\". It was not copied again. "
    "Tell me if the v2 song should have it.",
    "I Exalt Thee (batch 6): another copy (\"I exalt Thee, I exalt Thee\") has only the chorus, then the chorus again with "
    "\"We exalt Thee\". It was not copied again. Tell me if the v2 song should have the \"We exalt Thee\" chorus.",
]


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
song(0, "Hosanna to the Lamb of God",
     [P("Chorus", "Hosanna to the Lamb of God\nWe worship Adonai", "Adonai, mighty God\nWe worship Adonai",
        "Adonai, El Shaddai\nWe worship Adonai")], None,
     changes=["The six one-line slides paired into three 2-line slides."], check=[])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "How Could I Describe",
     [P("Verse 1", "How could I describe\nA God that's indescribable", "How could I explain\nA love that's unexplainable",
        "I'm at a loss for words"),
      P("Chorus", "Oh, oh, oh\nMy heart sings", "Oh, oh, oh"),
      P("Verse 2", "How can I describe\nA God that's indescribable", "How can I explain\nA love that's unexplainable",
        "I'm at a loss for words"),
      P("Outro", "I love You\nMy heart sings")],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Outro"],
     changes=["Verse 2 (one line a slide) paired into 2-line slides like Verse 1; \"I LOVE YOU\" in normal capitals.",
              "Each part written once; the song order sings it as your copy does."],
     check=["Verse 1 sings \"How could I\", Verse 2 \"How can I\". Kept as typed: please confirm.",
            "At the very end your copy sings \"Oh oh oh / My heart sings\" twice before \"I love You\"; the song order has the chorus once there. Tell me if it should change."])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "How Great Is Our God (He Parted the Waters)",
     [P("Chorus", "How great is our God\nHow great is His name", "He's the greatest of all\nForever the same",
        "He parted the waters\nOf the mighty Red Sea", "He said I will lead you\nPut your trust in Me")], None,
     changes=["Named \"(He Parted the Waters)\" so it is not mixed up with Chris Tomlin's \"How Great Is Our God\" (also in this batch).",
              "Normal capitals; the full stop at the end taken out."], check=[])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "How Great Is Our God (Sing With Me)",
     [P("Chorus", "How great is our God, sing with me\nHow great is our God, and all will see", "How great, how great is our God"),
      P("Bridge", "Name above all names\nWorthy of our praise", "My heart will sing\nHow great is our God")], None,
     details={"author": "Chris Tomlin, Jesse Reeves, Ed Cash", "artist": "Chris Tomlin", "year": 2004, "number": 4348399},
     changes=["Your copies have the chorus and the bridge; named Chorus and Bridge.",
              "Writers, year and CCLI number from hymnary.org and PraiseCharts."],
     check=["Your copies have only the chorus and the bridge, no verses. Tell me if the church sings the verses too."])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "Living Hope (How Great the Chasm)",
     [P("Verse 1", "How great the chasm that lay between us\nHow high the mountain I could not climb",
        "In desperation, I turned to heaven\nAnd spoke Your name into the night",
        "Then through the darkness, Your lovingkindness\nTore through the shadows of my soul",
        "The work is finished, the end is written\nJesus Christ, my living hope"),
      P("Verse 2", "Who could imagine so great a mercy?\nWhat heart could fathom such boundless grace?",
        "The God of ages stepped down from glory\nTo wear my sin and bear my shame",
        "The cross has spoken, I am forgiven\nThe King of kings calls me His own",
        "Beautiful Savior, I'm Yours forever\nJesus Christ, my living hope"),
      P("Chorus", "Hallelujah, praise the One who set me free\nHallelujah, death has lost its grip on me",
        "You have broken every chain\nThere's salvation in Your name", "Jesus Christ, my living hope"),
      P("Bridge", "Then came the morning that sealed the promise\nYour buried body began to breathe",
        "Out of the silence, the roaring lion\nDeclared the grave has no claim on me"),
      P("Tag", "Jesus, Yours is the victory\nYours is the victory, Jesus"),
      P("Outro", "Jesus Christ, my living hope\nJesus Christ, my living hope", "Jesus Christ, You're my living hope\nJesus, my living hope",
        "You're my living hope")],
     ["Verse 1", "Verse 2", "Chorus", "Chorus", "Bridge", "Bridge", "Tag", "Chorus", "Chorus", "Outro"],
     details={"author": "Phil Wickham, Brian Johnson", "artist": "Phil Wickham", "number": 7106807},
     added=["finished"],
     changes=["The words and slides from the copy with part names; the song order and the ending from the other copy's repeats.",
              "\"finished\" was typed with a joined \"fi\" letter; typed normally so it can be searched.",
              "Writers and CCLI number from hymnary.org and PraiseCharts."],
     check=["Verse 1: one copy sings \"And I spoke Your name\", the other \"And spoke Your name\". I used \"And spoke\": please confirm."])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "I Am Grateful", [P("Chorus", "I am grateful\nI'm really, really grateful", "Thank You Lord")], None,
     changes=["Normal capitals."], check=[])

# 6 -----------------------------------------------------------------------------------------------------------
OB1 = "Obata Obie (He whose presence ends every pain)\nThat is who I am"
OB2 = "Obata Obie (He whose presence ends every pain)\nI am who He says I am"
ANY = "Anytime I enter, I turn your lives around"
song(6, "I Am the Lord That Healeth Thee (Obata Obie)",
     [P("Verse 1", "I am the Lord that healeth thee\nWondrous works they come from Me",
        "I am the Lord, I never sleep\nMy eyes are of fire, so demons flee"),
      P("Pre-Chorus", "I am God who made the universe\nOne breath of Mine & I formed the stars", "Ooohh, I made the land & seas",
        "I am God who sees the end from start\nMy words most surely come to pass", "Ooohh, I made you just like Me"),
      P("Chorus", OB1, ANY),
      P("Chorus 2", OB2, ANY),
      P("Verse 2", "I am the Lord, the source of life\nSo not a thing around Me dies",
        "I am the Lord, I know your fears\nJust trust in Me and cast your cares"),
      P("Bridge", "I am defender\nI am provider", "I am protector\nI am creator"),
      P("Bridge 2", "I am your Healer\nI am your lover", "I am your Father\nI am who I am"),
      P("Verse 3", "I am the Lord, I'm in your midst\nSo stretch your hands and receive your gift",
        "I am the Potter, you are the clay\nAnd I'm bringing you into a brand new day"),
      P("Tag", "That is who I am")],
     ["Verse 1", "Pre-Chorus", "Chorus", "Chorus 2", "Verse 2", "Pre-Chorus", "Chorus", "Bridge", "Bridge", "Bridge 2",
      "Chorus", "Chorus 2", "Verse 3", "Tag"],
     changes=["Your copy's 36 slides written as parts, each once; the song order sings it as your copy does.",
              "The verse numbers typed on slides (\"2\", \"3.\") and the empty slide taken out; \"OBATA OBIE\" in normal capitals.",
              "\"One breath of my mine\" typed \"One breath of Mine\" (the extra \"my\" taken out)."],
     check=["Pre-Chorus: your copy has \"One breath of my mine\"; I took out the extra \"my\". Please confirm.",
            "Chorus 2: your copy has \"i am who he say i am\" once and \"I AM WHO HE SAYS I am\" once. I used \"says\": please confirm."])

# 8 -----------------------------------------------------------------------------------------------------------
IB = "I bụ Chukwu, Ị bụghị mmadụ"
song(8, "I Bụ Chukwu, Ị Bụghị Mmadụ (You Are God, You're Not Man)",
     [P("Chorus", IB + "\n(You are God, You're not man)", IB + "\n" + IB, "Na You be God\nAlmighty God",
        "You no be man oh\nYou no be man oh"),
      P("Verse 1", "Nara ekele (take glory)\nNara otuto (receive worship)",
        "Ome mma (You who do good)\nNanị Gị ka m ga efe (You alone will I serve)",
        "A ga m aja Gị mma\n(I will praise You)",
        "Si na ebighebi, ebighebi ruo na ebighebi\n(From everlasting, everlasting to everlasting)")], None,
     added=["You're"],
     changes=["The English meanings kept with their Igbo lines; \"l\" typed for \"I\" and \"′\" typed for an apostrophe put right.",
              "The empty slides taken out; normal capitals in the English meanings."],
     check=["Two copies begin \"I bụ Chukwu\", one \"Ibụ Chukwu\". I used \"I bụ\": please confirm the spelling.",
            "One copy sings the first line four times (two slides), the others once. I kept both slides: tell me if the second should go."])

# 10 (with 9) ---------------------------------------------------------------------------------------------------
song(10, "Ebube Dike (Jehovah Jireh)",
     [P("Chorus", "I call You Ebube Dike\nJehovah Jireh, Ebube Dike", "I call You Ebube Dike\nJehovah Jireh, Ebube Dike",
        "Great and mighty God\nThat is who You are", "Ebube Dike\nJehovah Jireh, Ebube Dike")], None,
     merge=[9],
     changes=["Made from the fuller copy (\"Ebube Dike (Jehovah Jireh)\"). It is a different song from batch 5's \"Ebube Dike (Glorious Warrior)\"."],
     check=["The other copy (\"I call him ebubedike\") sings \"I call Him\" and has an \"Ah eh eh, Jehovah Ebubedike\" line. I used the fuller copy's words: tell me if the church sings it the other way."])

# 11 ------------------------------------------------------------------------------------------------------------
song(11, "I Call You Jehovah, You Answer by Fire",
     [P("Chorus", "I call You Jehovah, You answer by fire ehhh\nI call You my Father, You answer my prayer ehh")], None,
     changes=["Normal capitals; the title without the \"ehhh\"."],
     check=["Your copy has only this one slide. Is the rest of the song missing?"])

# 12 ------------------------------------------------------------------------------------------------------------
song(12, "I Call You My Father", changes=["Normal capitals."], check=[])

# 13 ------------------------------------------------------------------------------------------------------------
song(13, "I Can See Him from Afar",
     [P("Verse 1", "I can see Him from afar\nWith fire in His eyes", "He's standing by your door\nHe's waiting for you"),
      P("Chorus", "I see Him standing by the door\nWith fire in His eyes and healing in His wings",
        "To heal someone who believes\nSo open up your heart", "He's waiting for you"),
      P("Verse 2", "Life is more than just a dream\nHow far can you see", "What you say is who you are\nWhen you believe you will receive"),
      P("Bridge", "Oh, oh, oh", "Should I go or should I stay oh\nThere is a fire in my eyes and healing in my wings oh oh yeah",
        "Whatever you want is here today oh oh oh\nJust open up your heart to let me in",
        "And I hear God speaking through my mind\nHe's seeing through my eyes"),
      P("Outro", "With fire in His eyes\nTo heal someone who believes", "So open up your heart\nHe's waiting for you")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Outro"],
     changes=["Your copy's one long part written as Verse 1, Chorus, Verse 2, Bridge and Outro; the chorus, typed twice, is written once and sung twice in the song order.",
              "\"Him\" and \"His\" with capitals where the song means the Lord; the lines paired again so no phrase is split."],
     check=["Your copy has no part names: the names are my reading of the words. Please check them."])

# 14 ------------------------------------------------------------------------------------------------------------
song(14, "I Carry Favour for Head", [P("Chorus", "I carry favour for head")], None,
     changes=["The comma at the end taken out."], check=["Your copy has only this one line. Is the rest of the song missing?"])

# 15 ------------------------------------------------------------------------------------------------------------
song(15, "Nobody Greater (I Climbed Up to the Highest Mountain)",
     [P("Verse 1", "I climbed up to the highest mountain\nI looked all around, couldn't find nobody",
        "Went down into the deepest valley\nLooked all around down there, couldn't find nobody"),
      P("Pre-Chorus", "I went across the deep blue sea\nCouldn't find one to compare",
        "To Your grace, Your love, Your mercy\nNobody greater, nobody greater than You"),
      P("Chorus", "Searched all over, couldn't find nobody\nI looked high and low, still couldn't find nobody",
        "Nobody greater, nobody greater, no\nNobody greater than You"),
      P("Verse 2", "Nobody can heal like You can\nOh most Holy One, You are the Great I Am",
        "Awesome in all Your ways and mighty is Your hand\nYou are He who carried out redemption's plan",
        "You are He who carried out redemption's plan"),
      P("Vamp", "Nobody greater, nobody greater\nNobody greater than You", notes=["Repeat ad lib and fade"])],
     ["Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "Chorus", "Chorus", "Vamp"],
     details={"artist": "VaShawn Mitchell"},
     changes=["The slides and part names from the copy with a Pre-Chorus and Vamp (\"[Verse] 1\"); the song order from the other copies (\"Chorus: x2\").",
              "Text from a lyrics web page that was pasted into one copy (concert adverts, other songs' titles) taken out.",
              "\"...\" between phrases typed as commas; \"(2x)\" and \"[Repeat Ad-lib and Fade]\" are in the song order and the notes.",
              "Title \"Nobody Greater\" and the artist from Shazam and MultiTracks; the writer is disputed online, so it is left empty."],
     check=["Verse 2 is called \"Bridge\" in one copy and \"Verse 2\" in two. I used Verse 2: tell me if it should be Bridge.",
            "The chorus ends \"nobody greater, no\" in two copies and without \"no\" in one. I used \"no\"."])

# 16 ------------------------------------------------------------------------------------------------------------
song(16, "I Come Before My Lord and King",
     [P("Verse 1", "I come before my Lord and King\nThe One who gave His life for me",
        "I'll raise the banner of His name\nUntil the nations call on Him"),
      P("Chorus", "The Champion of the hosts above\nAnd captain of my destiny", "In You alone I make my boast\nYou reign alone as Lord of all"),
      P("Verse 2", "We sing as one with heaven's choir\nThe praises of our Saviour King",
        "Emmanuel, our God with us\nRedeemed us all from hell and sin"),
      P("Tag", "You reign alone as Lord of all\nYou reign alone as Lord of all", "You reign alone as Lord of all"),
      P("Vamp", "Amen, amen, amen, hallelujah\nAmen, amen, amen, hallelujah")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Chorus", "Chorus", "Chorus", "Tag", "Vamp", "Vamp", "Vamp"],
     changes=["Your copy's 19 slides written as parts, each once; the song order sings it as your copy does (the chorus four times after Verse 2, the Amen three times).",
              "Normal capitals (\"heaven's Choir\", \"The Praises\", \"Lord of All\")."],
     check=[])

# 17 (with 18) --------------------------------------------------------------------------------------------------
TY = "Thank You Lord\nThank You Lord"
song(17, "Thank You Lord (I Come Before You Today)",
     [P("Verse 1", "I come before You today\nAnd there's just one thing that I want to say", TY,
        "For all You've given to me\nFor all the blessings that I cannot see", TY),
      P("Pre-Chorus", "With a grateful heart\nWith a song of praise", "With an outstretch arm\nI will bless Your name"),
      P("Chorus", "Thank You Lord\nI just wanna thank You Lord"),
      P("Tag", "Thank You Lord"),
      P("Verse 2", "For all You've done in my life\nYou took my darkness and gave me Your light", TY,
        "You took my sin and my shame\nYou took my sickness and healed all my pain", TY)],
     ["Verse 1", "Pre-Chorus", "Chorus", "Chorus", "Tag", "Verse 2", "Pre-Chorus", "Chorus", "Chorus", "Tag"],
     details={"author": "Don Moen, Paul Baloche", "publisher": "Integrity Music"},
     merge=[18],
     changes=["Made from the fullest copy; the short copy (\"I come before You today\", words cut off) and the copies with a title slide have nothing more.",
              "Each part written once; the song order sings it as your copy does.",
              "Title \"Thank You Lord\" and writers from Shazam and Digital Songs and Hymns; publisher from Musicnotes."],
     check=["Pre-Chorus: all copies have \"With an outstretch arm\" (perhaps \"outstretched\"). Left as typed: please confirm."])

# 19 ------------------------------------------------------------------------------------------------------------
song(19, "Pour My Love on You (I Don't Know How to Say)",
     [P("Verse 1", "I don't know how to say exactly how I feel\nAnd I can't begin to tell You what Your love has meant",
        "I'm lost for words\nIs there a way to show the passion in my heart",
        "Can I express how truly great I think You are\nYou're my dearest friend",
        "Lord, this is my desire\nTo pour my love on You"),
      P("Chorus", "Like oil upon Your feet\nLike wine for You to drink", "Like water from my heart\nI pour my love on You",
        "If praise like perfume\nI lavish mine on You", "Till every drop is gone\nI pour my love on You")], None,
     changes=["Normal capitals (\"LiKE\", \"IF\"); \"You\" and \"Your\" with capitals for the Lord.",
              "Title \"Pour My Love on You\" as lyrics sites list it; no writer found online."],
     check=["Chorus: \"If praise like perfume / I lavish mine on You\" may be missing a word or two. Left as typed: please confirm."])

# 20 ------------------------------------------------------------------------------------------------------------
song(20, "Thank You (I Dreamed I Went to Heaven)",
     [P("Verse 1", "I dreamed I went to heaven\nYou were there with me", "We walked upon the streets of gold\nBeside the crystal sea",
        "We heard these angels singing\nThen someone called your name", "You turned and saw this young man\nAnd he was smiling as he came",
        "He said \"Friend you may not know me now\"\nAnd then he said \"But wait -", "\"You used to teach my Sunday school\nWhen I was only eight",
        "And every week you would say a prayer\nBefore the class would start", "And one day when you said that prayer\nI asked Jesus in my heart\""),
      P("Chorus", "Thank you for giving to the Lord\nI am a life that was changed", "Thank you for giving to the Lord\nI am so glad you gave"),
      P("Verse 2", "Then another man stood before you\nHe said \"Remember the time", "A missionary came to your church\nHis pictures made you cry",
        "You didn't have much money\nBut you gave it anyway", "Jesus took that gift you gave\nAnd that's why I'm here today\""),
      P("Verse 3", "One by one they came\nFar as your eyes could see", "Each life somehow touched\nBy your generosity",
        "Little things that you had done\nSacrifices you made", "They were unnoticed on this earth\nIn heaven now proclaimed"),
      P("Verse 4", "And I know up in heaven\nYou're not supposed to cry", "But I am almost sure\nThere were tears in your eyes",
        "As Jesus took your hand\nAnd you stood before the Lord", "He said \"My child, look around you\nGreat is your reward\"")], None,
     details={"author": "Ray Boltz", "artist": "Ray Boltz", "year": 1988},
     changes=["Your copy's long part named by the lyrics: Verse 1, Chorus, Verse 2, Verse 3, Verse 4. The two empty slides between Verse 2 and Verse 3 taken out.",
              "Title \"Thank You\" and writer (Ray Boltz, 1988) from Wikipedia and Songfacts."],
     check=["Your copy has the chorus once (after Verse 1) and no song order, so the operator jumps back to the Chorus after each verse. Were the two empty slides an instrumental break?"])

# 21 ------------------------------------------------------------------------------------------------------------
song(21, "For Your Name Is Holy (I Enter the Holy of Holies)",
     [P("Verse 1", "I enter the Holy of Holies\nI enter through the blood of the Lamb", "I enter to worship You only\nI enter to honor I Am"),
      P("Pre-Chorus", "Lord, I worship You, I worship You\nLord, I worship You, I worship You"),
      P("Chorus", "For Your name is holy, holy Lord\nFor Your name is holy, holy Lord"),
      P("Bridge", "Let the weight of Your glory cover us\nLet the life of Your river flow",
        "Let the truth of Your kingdom reign in us\nLet the weight of Your glory", "Let the weight of Your glory fall")],
     ["Verse 1", "Pre-Chorus", "Chorus", "Verse 1", "Pre-Chorus", "Chorus", "Chorus", "Bridge", "Chorus"],
     details={"artist": "Paul Wilbur"},
     changes=["Your copy's 13 slides written as parts, each once; the song order sings it as your copy does.",
              "Title \"For Your Name Is Holy\" as Shazam lists Paul Wilbur's recording, with the first line in brackets. The writer is credited differently online, so it is left empty."],
     check=[])

# 23 ------------------------------------------------------------------------------------------------------------
song(23, "My God Is a Good God",
     [P("Chorus", "My God is a good God\nYes He is"),
      P("Verse 1", "He lifts me up\nHe turns me around", "He place my feet\nUpon the solid rock",
        "I feel like shouting\nI feel like dancing", "I feel like clapping")],
     ["Chorus", "Chorus", "Chorus", "Verse 1"],
     changes=["Made from the fullest copy (\"8. I feel like shouting, clapp\"); its first slide (the file's name) taken out; \"Opon\" typed \"Upon\" as in another copy."],
     check=["Two copies sing \"He place my feet\", two \"He sets me feet\". I used \"He place my feet\": please confirm (perhaps \"He places my feet\").",
            "One copy also sings \"I feel like jumping\". Tell me if it belongs in the song."])

# 24 ------------------------------------------------------------------------------------------------------------
song(24, "I Go Worship My God O",
     [P("Chorus", "I go worship my God o\nI go shout hallelujah", "Me I go worship my God o\nMy God do well for me!")], None,
     changes=["One copy types \"oo\", the other \"o\"; \"o\" kept."], check=[])

# the merged songs and the left-out copies leave this batch
for k in sorted(MERGED + list(LEFT), reverse=True):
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
    assert not re.search(r'[?:*"<>|/\\]', s["title"]), s["title"]

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
json.dump(B, open(os.path.join(HERE, "batch-11.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-11-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (2 merged into others, 2 already built in batches 4 and 6)")
