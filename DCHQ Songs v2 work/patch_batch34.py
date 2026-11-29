"""The hand corrections for batch 34, applied on top of draft_chunks.py's automatic draft (batch-34-draft.json).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch34.py  -> reads the saved draft batch-34-draft.json and rewrites batch-34.json and
batch-34-left-out.json, so it can be re-run safely. Every word still has to pass verify_words.py.
Note: "Whenever I call You.pro" (Oshimiri Atata) was moved to batch 29 before this patch; the draft does not hold it."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

B = json.load(open(os.path.join(HERE, "batch-34-draft.json"), encoding="utf-8"))
assert len(B) == 34 and B[0]["from"] == ["When You enter here, every spi.pro"] and \
    B[33]["from"] == ["Yeshua Hamashiach (Jesus the a.pro"], "batch-34-draft.json is not the expected draft"
assert B[8]["from"] == ["187.pro"] and B[10]["from"] == ["Who is greater than Jehovah Lor.pro"]
assert B[24]["from"] == ["Worthy worthy is the lamb.pro"] and B[26]["from"] == ["Yahweh Rapha Elohim.pro"]
assert B[32]["from"] == ["Yekele kele.pro"] and "Whenever I call You.pro" not in [f for s in B for f in s["from"]]
assert B[30]["from"] == ["We lift you high.pro"]
MERGED = [10, 24, 26, 32]
LEFT = {8: "one slide, \"Who is a Mentor?\": a teaching or sermon title, not a song",
        30: "another copy of \"We Lift You High\" (batch 33), the same line; not copied twice"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"187.pro\" has one slide, \"Who is a Mentor?\". It looks like a teaching or sermon title, not a song, so it "
          "was not copied.",
          "\"We lift you high.pro\" is another copy of \"We Lift You High\" (batch 33): the same line (\"Yaweh Yaweh, we lift "
          "You high\"), with the two halves the other way round. Not copied twice."]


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
NOMEAN = "Your copy has no English meanings. Please give them if they should be on the screens."
HOI = "The Holy One of Israel"

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "When You Enter Here (Father of Spirits)",
     [P("Chorus", "When You enter here, every spirit bow\nYou're the Father of spirits", HOI),
      P("Chorus 2", "Anywhere He went, every spirit bow\nTo the Father of spirits", HOI),
      P("Chorus 3", "Anywhere You are, every spirit bow\nTo the Father of spirits", HOI),
      P("Chorus 4", "Now that You are here, sickness disappear\nHe is the Father of spirits", HOI),
      P("Verse 1", "You are the Spirit of Age to come within me\nYou are the Spirit of Life within me",
        "You're the Father of spirits\nThe Holy One of Israel"),
      P("Verse 2", "You are the Spirit of Life within me\nYou are the Power of the Age to come within me",
        "You're the Father of spirits\nThe Holy One of Israel"),
      P("Verse 3", "You are the Power of the Age to come within me\nYou are the Spirit of Life within me",
        "You're the Father of spirits\nThe Holy One of Israel"),
      P("Vamp", "La la la la la la\nYa ya ya ya ya\nTo the Father of spirits", HOI,
        notes=["\"Ya ya ya ya ya\" sung 2 times", "Your copy says \"Repeat\" here"]),
      P("Verse 4", "You are the Spirit of Age to come within me\nYou are the Power of Life within me",
        "You're the Father of spirits\nThe Holy One of Israel"),
      P("Bridge", "You are the Spirit of Life within me\nYou're the Father of spirits", HOI,
        notes=["\"You are the Spirit of Life within me\" sung 2 times"]),
      P("Chorus 5", "Now You live me, every spirit bow\nTo the Father of spirits", HOI,
        notes=["", "Your copy says \"Repeat\" here"]),
      P("Bridge 2", "He is\nYou are the Spirit of Age to come within me\nYou're the Father of spirits", HOI,
        notes=["\"He is / You are the Spirit of Age to come within me\" sung 2 times"]),
      P("Bridge 3", "He is\nYou are the Spirit of Life within me\nYou're the Father of spirits", HOI,
        notes=["\"He is / You are the Spirit of Life within me\" sung 2 times"]),
      P("Chorus 6", "Now that You are here, every spirit bow\nYou're the Father of spirits", HOI)],
     ["Chorus", "Chorus 2", "Chorus 3", "Chorus 2", "Chorus 4", "Verse 1", "Verse 2", "Verse 3", "Vamp", "Verse 4", "Bridge",
      "Chorus 5", "Verse 1", "Vamp", "Bridge 2", "Bridge 3", "Chorus 6", "Chorus 3", "Vamp"],
     changes=["One long group of 38 slides split into parts: each \"every spirit bow\" line is a Chorus (1 to 6), each "
              "\"You are the Spirit ... within me\" pair a Verse or Bridge, the \"La la la\" slides the Vamp. Slides typed again "
              "written once and the sung order of your copy saved.",
              "\"x2\" and \"(Repeat)\" taken off the slides and put in the notes."],
     check=["\"Now You live me, every spirit bow\" is as typed. Should it be \"Now You live in me\"?",
            "Your copy has \"Spirit of Age to come\", \"Power of the Age to come\" and \"Power of Life\". Kept as typed. "
            "Is that right?",
            "I did not find this song online, so it has no details. Do you know who sings it?"])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Winner Man (Jesus Is a Winner Man)",
     [P("Chorus", "When you see me dance, I dance\nBecause I am a winner man",
        "Winner man, winner man, winner man\nJesus is a winner man",
        notes=["", "The second time your copy ends on \"Winner man, winner man, winner man\""])],
     ["Chorus", "Chorus"],
     changes=["The two slides typed again at the end written once and the order saved (Chorus 2 times)."],
     check=["\"Winner Man (I Will Praise You Lord)\" (batch 14) also sings \"When you see me dance, I dance\", but its other "
            "lines are different, so this is kept as its own song. Is it the same song?", ONLY])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "Whenever I Call, You Are There (Oghene Do)",
     [P("Verse 1", "Whenever I call, You are there\nWhenever I pray, Lord, You hear me",
        "I'm not alone, this I know\nWhat can I bring to You, Lord", "But this song of praise"),
      P("Chorus", "Oghene do do do do\nOghene do eyeee"),
      P("Verse 2", "For the things You've done for me\nKiri do do do, kiri do", "For the life You gave, yeah\nYou brought me close to You",
        "Kiri do do do, kiri do\nAnd You called me Your own", "What more can I say")],
     ["Verse 1", "Chorus", "Chorus", "Verse 2"],
     added=["I'm"],
     changes=["Named Verse 1, Chorus and Verse 2; the chorus slide, typed twice, written once and the order saved.",
              "\"You\" and \"Your\" with a capital for the Lord; commas inside the lines.",
              "\"I′m\" was typed with a \"′\" for the apostrophe: written \"I'm\" (added_words)."],
     check=["\"Do Oghene Do (Thank You Lord)\" (batch 5) has the same \"Oghene do\" and \"Kiri do\" words. This one has its "
            "own English verses, so it is kept as its own song. Is that right?",
            "Your copy has no chorus after Verse 2. Is the chorus sung again at the end?", NOMEAN])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "While Shepherds Watched Their Flocks",
     [P("Verse 1", "While shepherds watched their flocks by night\nAll seated on the ground",
        "The angel of the Lord came down\nAnd glory shone around"),
      P("Verse 2", "Be not afraid, the angel said\nFor fear had seized their mind",
        "Glad tidings of great joy I bring\nTo you and all mankind"),
      P("Verse 3", "To you, in David's town this day\nIs born of David's line",
        "A Savior, who is Christ the Lord\nAnd this shall be the sign"),
      P("Verse 4", "The heavenly Babe you there shall find\nTo human view displayed",
        "In simple clothing, tightly wrapped\nAnd in a manger laid"),
      P("Verse 5", "Thus spoke the seraph, and at once\nAppeared a shining throng",
        "Of angels praising God, who thus\nAddressed their joyful song"),
      P("Verse 6", "All glory be to God on high\nAnd on the earth be peace",
        "Good will hence forth from heaven to men\nBegin and never cease")],
     None,
     details={"author": "Nahum Tate", "year": "1700"},
     changes=["One long group split into its six verses (two slides each), the phrases put back together on the slides.",
              "\"town town\" (typed twice) written \"town\"; \"You\" written \"you\" where the angel speaks to the shepherds; "
              "the quotation marks and the colons at the ends of lines taken out.",
              "Checked on hymnary.org: Nahum Tate, 1700, public domain. Your copy is a modern wording that hymnary.org's text "
              "does not have (see the check list), so the words are as typed."],
     check=["Your copy is a modern wording (\"Be not afraid, the angel said\", \"In simple clothing, tightly wrapped\", "
            "\"Thus spoke the seraph, and at once\"). Hymnary.org's text has \"Fear not, said he\" and other words in verses 4 to "
            "6. Kept your words. Is that the version you sing?",
            "\"Good will hence forth from heaven to men\" is as typed. Should it be \"henceforth\" (one word)?"])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "Who You Say I Am (Who Am I That the Highest King)",
     [P("Verse 1", "Who am I that the highest King\nWould welcome me", "I was lost but He brought me in\nOh His love for me",
        "Oh His love for me"),
      P("Chorus", "Who the Son sets free\nOh is free indeed", "I'm a child of God\nYes I am"),
      P("Verse 2", "Free at last\nHe has ransomed me\nHis grace runs deep",
        "While I was a slave to sin\nJesus died for me\nYes He died for me"),
      P("Chorus 2", "In my Father's house\nThere's a place for me", "I'm a child of God\nYes I am"),
      P("Bridge", "I am chosen\nNot forsaken\nI am who You say I am",
        "You are for me\nNot against me\nI am who You say I am")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Chorus 2", "Bridge"],
     details={"author": "Reuben Morgan, Ben Fielding", "artist": "Hillsong Worship", "year": "2017"},
     changes=["Title: \"Who You Say I Am\" by Hillsong Worship (Reuben Morgan, Ben Fielding), with the first words so the "
              "operator finds it either way.",
              "Your copies have one line a slide: put two or three lines a slide, a phrase never split. Chorus 2 repeated the "
              "Chorus slides: written once (Chorus 2 has only the \"In my Father's house\" half) and the order saved from "
              "\"Who am I that the highest King 1\"."],
     check=["Your two copies put Verse 2 in different places. I used the order of \"Who am I that the highest King 1\" "
            "(Verse 1, Chorus, Verse 2, Chorus, Chorus 2, Bridge), as the song is usually sung. Is that right?"])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Victory Belongs to Jesus (Who Can Stand Against the Lord)",
     [P("Verse 1", "Who can stand against the Lord\nNo one can, no one will",
        "Who can stand against the King\nNo one can, no one will"),
      P("Chorus", "Oh, oh, oh\nVictory belongs to Jesus\nVictory belongs to Him",
        notes=["After the Bridge your copies sing it without \"Oh, oh, oh\" (the LAPTOP copy has it again the last time)"]),
      P("Bridge", "We put our trust in You\nWe put our hope in You", "You will deliver, You're a provider\nI find my victory in You",
        "Forever victorious, forever we win\nI find my victory in You")],
     ["Verse 1", "Chorus", "Bridge", "Chorus", "Chorus"],
     details={"artist": "Todd Dulaney", "year": "2016"},
     changes=["Title: \"Victory Belongs to Jesus\" by Todd Dulaney (album A Worshipper's Heart, 2016), with the first words.",
              "The two copies are one song: made from the LAPTOP copy, with \"Oh, oh, oh\" from the other copy. The chorus, typed "
              "again at the end, written once and the order saved; named Verse 1, Chorus and Bridge.",
              "The dots and full stops taken out; \"OH! OH!! OH!!\" written \"Oh, oh, oh\"; \"You\" and \"King\" with a capital "
              "for the Lord."],
     check=[])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "Who Has the Final Say (Jehovah Turns My Life Around)",
     [P("Chorus", "Who has the final say\nJehovah has the final say",
        notes=["Leader: Who has the final say; All: Jehovah has the final say (as in the capitals copy)"]),
      P("Verse 1", "Jehovah turns my life around\nJehovah turns my life around",
        "He makes a way where there is no way\nJehovah has the final say"),
      P("Bridge", "Jehovah, You are the Most High\nYou are the Most High God",
        "Jehovah mighty, Jehovah Nissi\nJehovah Adonai, Jehovah Elohim")],
     ["Chorus", "Chorus", "Verse 1", "Chorus", "Chorus", "Bridge"],
     changes=["The three copies are one song (\"Jehovah turns my life around\" is its verse): made from the LAPTOP copy, "
              "with the slides typed again written once and its order saved; named Chorus, Verse 1 and Bridge.",
              "\"Jehova\" written \"Jehovah\" as in the rest of the song; \"You\" with a capital for the Lord; the capitals "
              "copy in normal capitals.",
              "The capitals copy's last slide is another song (\"Yekele kele\", typed \"iye kele kele, ah aha ah, san bo wa "
              "boyo\"): not put in this song."],
     check=["The LAPTOP copy ends with \"Jehovah, You are the Most High, You are the Most High God\" (the song \"Jehova You Are "
            "the Most High\", batch 16) and a line of names of God. I checked: this is a different song from that one, and "
            "kept those two slides here as the Bridge. Should they be left out?",
            "The capitals copy ends with a \"Yekele kele\" slide. That song is made on its own in this batch (\"Yekele Kele "
            "(Aah Zambe Wa Moyo)\"), so it is not in this song. Is that right?"])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "Glory to the Lord (Who Holds the Heavens in His Hands)",
     [P("Verse 1", "Who holds the heavens in His hands\nWho made the stars by the word of His power",
        "Who put the spirit in man\nAnd causes all the earth to cry out glory"),
      P("Chorus", "Glory to the Lord\nWorship Him", "The God of our salvation\nGlory to the Lord", "Honor Him, He reigns\nHe rules the nations",
        "He is righteous and worthy\nTo be worshiped and adored", "Lift your voices and give\nGlory to the Lord"),
      P("Verse 2", "Who holds the righteous by the hand\nWho is the way in this marvelous hour",
        "Who stirs the heart of man\nAnd causes all His saints to cry out glory")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus"],
     details={"artist": "Don Moen"},
     changes=["Title: \"Glory to the Lord\" (Don Moen, Integrity's Hosanna! Music), with the first words.",
              "One long group split into Verse 1, Chorus and Verse 2; the chorus, typed again after Verse 2, written once and "
              "the order saved; \"His\" and \"Him\" with a capital for the Lord."],
     check=["\"Who is the way in this marvelous hour\" (Verse 2) is as typed. Is that right?"])

# 9 (+10) -----------------------------------------------------------------------------------------------------
song(9, "Who Is Greater Than Jehovah God Divine",
     [P("Chorus", "Who is greater than Jehovah God Divine?\nThere is no one greater than Jehovah God Divine",
        "Excellent Jehovah\nMarvelous Jehovah", "There is no one greater than\nJehovah God Divine!")],
     None,
     merge=[10],
     changes=["The three copies are one song: made from the two \"Who is greater than Jehovah Go\" copies (the same words); "
              "the title, cut off in the file names, written in full."],
     check=["\"Who is greater than Jehovah Lor\" sings \"Jehovah Lord divine\" (and \"marvellous\"); the other two copies "
            "\"Jehovah God Divine\". Used \"God Divine\". Which is right?", ONLY])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Who Is Like Unto Thee",
     [P("Chorus", "Who is like unto Thee, oh Lord\nWho is like unto Thee, oh Lord", "Amongst the gods, who is like Thee\nGlorious in holiness",
        "Fearful in praises\nDoing wonders, hallelujah")],
     None,
     changes=["The three copies are one song: made from \"Who Is Like Unto Thee\" (the fullest); \"Thee\" with a capital for "
              "the Lord; normal capitals."],
     check=["Your other copies sing \"Among the gods, who is like unto Thee\" and \"Among the gods, who is like You\". Used "
            "\"Amongst the gods, who is like Thee\". Which is right?"])

# 12 ----------------------------------------------------------------------------------------------------------
LION = "You are the Lion and Lamb\nThe Word of the Father\nForever You remain the same"
song(12, "Who Is Like Unto You (Lion and Lamb)",
     [P("Chorus", "Who is like unto You?\nWho is like unto You?", LION,
        notes=["", "Sung 2 times (3 times after the trumpet)"]),
      P("Verse 1", "Heaven bows before You\nAngels bow before Your throne", "O o o o o, oh\nAll the saints adore You",
        "Casting off the golden crown\nWe cry"),
      P("Verse 2", "Only You are holy\nWorthy is the Lamb of God\nThat was slain",
        "By Your blood we are redeemed\nAnd every tribe will praise our King\nAnd they'll sing"),
      P("Instrumental", "", notes=["Trumpet (your copy: \"Nathaniel Bassey (Trumpet)\")"]),
      P("Bridge", "Who is like unto You?\nHeaven and the earth adore You\nAngels bow before You", LION,
        notes=["", "Sung 3 times"]),
      P("Outro", "Ha-le-lu-ha-le-lu-yah")],
     ["Chorus", "Verse 1", "Chorus", "Verse 2", "Chorus", "Instrumental", "Chorus", "Bridge", "Outro"],
     changes=["The two copies are the same: made one. Empty slides taken out; one line a slide made two or three lines a "
              "slide, a phrase never split.",
              "The Lion and Lamb lines, typed 2 or 3 times, written once with the count in the notes, and the sung order saved.",
              "\"Nathaniel Bassey (Trumpet)\" made a blank Instrumental slide (the words would show on the screens).",
              "\"You\", \"Your\", \"Word\", \"Father\", \"Lamb\" and \"King\" with a capital for the Lord; \"o…oh\" written \"o, oh\"."],
     check=["Is this Nathaniel Bassey's song? I did not find it online by this name, so it has no details.",
            "\"Casting off the golden crown\" is as typed. Is that right?"])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Your Presence Is Heaven (Who Is Like You, Lord, in All the Earth)",
     [P("Verse 1", "Who is like You, Lord, in all the earth?\nMatchless love and beauty, endless worth",
        "Nothing in this world can satisfy\nJesus, You're the cup that won't run dry"),
      P("Chorus", "Your presence is heaven to me\nYour presence is heaven to me"),
      P("Verse 2", "Treasure of my heart and of my soul\nIn my weakness, You are merciful",
        "Redeemer of my past and present wrongs\nHolder of my future days to come"),
      P("Chorus 2", "God, Your presence is heaven to me\nThere's nothing like Your presence",
        "(Nothing like Your presence)\nYour presence is heaven to me"),
      P("Bridge", "Oh, Jesus, oh, Jesus\nYour presence is heaven to me"),
      P("Verse 3", "All my days on earth I will await\nThe moment that I see You face to face",
        "Nothing in this world will satisfy\nJesus, You're the cup that won't run dry", "Jesus, You're the cup that won't run dry!",
        notes=["", "Sung 2 times"]),
      P("Chorus 3", "Your presence is heaven to me\nThere's nothing like Your presence",
        "(Nothing like Your presence)\nThere ain't like Your presence", "Your presence is heaven to me\nTo me, to me, to me",
        "Ooh! To me, to me, to me\nSo we're singing"),
      P("Instrumental", "", notes=["Interlude (as marked in your copy)"])],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Chorus 2", "Bridge", "Bridge", "Verse 3", "Chorus", "Chorus 3", "Bridge", "Bridge",
      "Bridge", "Bridge", "Instrumental", "Bridge", "Bridge", "Chorus"],
     details={"author": "Israel Houghton, Micah Massey", "artist": "Israel & New Breed"},
     changes=["Title: \"Your Presence Is Heaven\" (Israel Houghton, Micah Massey; Israel & New Breed), with the first words.",
              "The two copies are one song: made from the LAPTOP copy (\"[Verse 1]\"), which is the best typed. Slides typed again "
              "written once and its sung order saved; the \"Oh, Jesus\" slide named Bridge; four empty slides and the typed "
              "\"[Verse 3]\" taken out; \"[Interlude]\" made a blank Instrumental slide."],
     check=["\"There ain't like Your presence\" is as typed. Should it be \"There ain't nothing like Your presence\"?",
            "Verse 3 has \"Nothing in this world will satisfy\", Verse 1 \"can satisfy\" (the other copy has \"can\" both times). "
            "Kept as typed. Is that right?"])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "Who Is Like You, Oh Lord",
     [P("Chorus", "Who is like You, oh Lord\nWho is like You"),
      P("Verse 1", "The weight of who You are\nNo words can carry"),
      P("Chorus 2", "You are worthy, oh God\nYou are worthy"),
      P("Verse 2", "The depths of who You are\nNo eyes have seen it")],
     ["Chorus", "Chorus", "Verse 1", "Chorus", "Chorus 2", "Chorus 2", "Verse 2", "Chorus 2", "Verse 1", "Chorus", "Verse 2",
      "Chorus 2", "Verse 1", "Chorus", "Verse 2", "Chorus 2", "Verse 1", "Chorus"],
     details={"artist": "Dunsin Oyekan"},
     changes=["Title: \"Who Is Like You\" by Dunsin Oyekan (a lyrics page), with your first words.",
              "Four slides typed 18 times: each written once (Chorus, Verse 1, Chorus 2, Verse 2) and the sung order saved."],
     check=[ONLY])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "Who Is There Like You, O God",
     [P("Verse 1", "Who is there like You, O God?\nYou who created us in Your likeness",
        "Who is there like You, O God?\nIt's an honour, Lord, to stand and worship You"),
      P("Chorus", "We lift our hands to the great I AM\nWho was and is and is to come",
        "We lift our hands to the great I AM\nWho can compare with You"),
      P("Verse 2", "Who is there like You, O God?\nYou who created us for Your pleasure",
        "Who is there like You, O God?\nYou've appointed us to be Your very own")],
     None,
     changes=["The two copies are the same: made one. The \"We lift our hands\" slides named the Chorus."],
     check=["Your copies end after Verse 2. Is the chorus sung again after it?", ONLY])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "Redeemer (Who Taught the Sun)",
     [P("Verse 1", "Who taught the sun\nWhere to stand in the morning", "And who taught the ocean\nYou can only come this far",
        "And who showed the moon\nWhere to hide till evening", "Whose words alone can\nCatch a falling stars"),
      P("Chorus", "Well, I know my Redeemer lives\nI know my Redeemer lives", "All of creation testifies\nThis life within me cries",
        "I know my Redeemer lives\nYeah"),
      P("Verse 2", "The very same God\nThat spins things in orbit", "Runs to the weary\nThe worn and the weak",
        "And the same gentle hands\nThat hold me when I'm broken",
        "They conquer death to bring me victory\nNow I know my Redeemer lives"),
      P("Chorus 2", "I know my Redeemer lives\nLet all creation testify", "Let this life within me cry\nI know my Redeemer"),
      P("Bridge", "He lives to take away my shame\nAnd He lives forever, I'll proclaim",
        "That the payment for my sin\nWas the precious life He gave",
        "But now He's alive and there's an empty grave\nAnd I know my Redeemer, He lives"),
      P("Vamp", "I know my Redeemer lives (I know my Redeemer lives)\nI know (I know my Redeemer lives)",
        "I know that, I know that, I know that, I know that, I know\nI know my Redeemer lives"),
      P("Outro", "He lives, I know, I know, I know\nHe lives, He lives, He lives", "(I spoke with Him this morning)\nHe lives, He lives, He lives",
        "(The tomb is empty)\nHe lives, He lives, He lives", "(I'm gotta tell everybody)",
        notes=["Your copy named this part \"Because he lives I can face tomorrow\""])],
     ["Verse 1", "Chorus", "Verse 2", "Chorus 2", "Bridge", "Chorus 2", "Vamp", "Outro"],
     details={"author": "Nicole C. Mullen", "artist": "Nicole C. Mullen", "year": "2000"},
     changes=["Title: \"Redeemer\" by Nicole C. Mullen (2000), with the first words.",
              "One long group split into Verse 1, Chorus, Verse 2, Chorus 2, Bridge, Vamp and Outro; the phrases put back together "
              "on the slides; Chorus 2, typed again after the Bridge, written once and the order saved.",
              "The part name \"Because he lives I can face tomorrow\" put in the notes; the \"?\" after \"Who taught the sun\" "
              "taken out (the question goes on in the next line); \"Redeemer\", \"He\" and \"Him\" with a capital for the Lord."],
     check=["\"Catch a falling stars\" is as typed. Should it be \"a falling star\"?",
            "\"(I'm gotta tell everybody)\" is as typed. Should it be \"I'm gonna\"?"])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "Whose Report Will You Believe",
     [P("Chorus", "Whose report will you believe\n(We shall believe the report of the Lord)",
        notes=["Sung 4 times. Leader: Whose report will you believe; All: We shall believe the report of the Lord"]),
      P("Verse 1", "His report says I am healed\nHis report says I am filled", "His report says I am free\nHis report says victory")],
     None,
     changes=["The chorus, typed 4 times, written once with \"Sung 4 times\" in the notes; \"Verse\" named Verse 1."],
     check=[ONLY])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "With Lifted Hands (We Worship You)",
     [P("Verse 1", "With lifted hands\nI worship You", "With all I have\nI worship You", "I bow before You\nI honor You",
        "With all my being\nI worship You"),
      P("Chorus", "With lifted hands\nWe worship You", "With all we have\nWe worship You", "Here on our knees\nWe worship You",
        "We bow before You\nWe honor You"),
      P("Tag", "I worship You\nWe worship You", "For who You are, we worship You")],
     None,
     changes=["The two copies are one song: the \"I\" lines made Verse 1, the \"we\" lines the Chorus (in the order of \"with "
              "lifted hands\"), the short lines the Tag. The empty slide and the slides typed again taken out; normal capitals; "
              "\"You\" with a capital for the Lord; \"honour\" written \"honor\" as in the LAPTOP copy."],
     check=["Your two copies sing these lines in different orders (the LAPTOP copy mixes the \"I\" and \"we\" lines). I made "
            "the \"I\" lines Verse 1, the \"we\" lines the Chorus and the short lines a Tag. Is that how you sing it?"])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "With Open Hands We Say (Halloweth Be Your Name)",
     [P("Chorus", "With open hands we say\nHalloweth be Your name", "Whatever comes our way\nHalloweth be Your name",
        "The One who is to come\n(We lift our voices and say)\nHalloweth be Your name",
        "The beginning and the end\n(We lift our voices and say)\nHalloweth be Your name"),
      P("Bridge", "Jesus, Jesus\nYou've never failed me", "You are just the same\nYesterday, today", "Master, Saviour\nLord, You reign",
        "Halloweth be Your name")],
     None,
     changes=["One group split into the Chorus and the Bridge (\"Jesus, Jesus\"); normal capitals; \"You\" with a capital "
              "for the Lord."],
     check=["\"Halloweth be Your name\" is as typed (the Lord's Prayer has \"Hallowed\"). Is that right?", ONLY])

# 20 ----------------------------------------------------------------------------------------------------------
song(20, "Wo Mi Na (Watch Me)",
     [P("Chorus", "Wo mi na\n(Watch me)", "Bi mo se n'fegbe yin Baba\n(As I dance to praise my Father)",
        "Wo mi o o\n(Watch me o)", "Bi mo se n'fegbe yin Jesu\n(As I dance to praise Jesus)",
        "Oruko Jesu l'enu mi\n(The name of Jesus on my lips)", "O dun j'oyin lo\n(Is much sweeter than honey)")],
     None,
     changes=["The two copies are one song: made from \"Wo mi na( Watch me)\", which has all the lines and meanings; each "
              "Yoruba line with its meaning on one slide; extra spaces in the brackets taken out.",
              "No line is cut off: the meaning \"Is much sweeter than honey\" was on the next slide."],
     check=["The Yoruba words are as typed (\"n'fegbe\", \"j'oyin\"). Is the spelling right?", ONLY])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "Wonderful, Marvelous Are the Works of the Lord",
     [P("Chorus", "Wonderful, marvelous, are the works of the Lord\nGreat is Your name")],
     None,
     changes=["Title written in full (the file name \"onderful, marvelous, are the w\" lost its first letter); the comma and "
              "semicolon at the ends of the lines taken out; \"Your\" with a capital for the Lord."],
     check=[ONLY])

# 22 ----------------------------------------------------------------------------------------------------------
song(22, "Wonderful, Merciful Savior",
     [P("Verse 1", "Wonderful, merciful Savior\nPrecious Redeemer and Friend", "Who would've thought that a Lamb could\nRescue the souls of men",
        "Oh, You rescue the souls of men"),
      P("Verse 2", "Counselor, Comforter, Keeper\nSpirit we long to embrace", "You offer hope when our hearts have\nHopelessly lost our way",
        "Oh, we've hopelessly lost the way"),
      P("Chorus", "You are the One that we praise\nYou are the One we adore", "You give the healing and grace\nOur hearts always hunger for",
        "Oh, our hearts always hunger for"),
      P("Verse 3", "Almighty, infinite Father\nFaithfully loving Your own", "Here in our weakness You find us\nFalling before Your throne",
        "Oh, we're falling before Your throne")],
     None,
     details={"author": "Dawn Rodgers, Eric Wyse", "year": "1989"},
     changes=["Song details: Dawn Rodgers and Eric Wyse, 1989 (hymnary.org, sheet-music sites).",
              "One long group split into Verse 1, Verse 2, Chorus and Verse 3."],
     check=["Your copy has no chorus after Verse 3. Is the chorus sung again at the end?"])

# 23 (+24) ----------------------------------------------------------------------------------------------------
song(23, "Worthy, Worthy Is the Lamb",
     [P("Verse 1", "Worthy, worthy is the Lamb\nWorthy, worthy is the Lamb", "Worthy, worthy is the Lamb\nThat was slain"),
      P("Chorus", "Praise Him, hallelujah\nPraise Him, hallelujah", "Praise Him, hallelujah\nPraise the Lord"),
      P("Verse 2", "Holy, holy is the Lamb\nHoly, holy is the Lamb", "Holy, holy is the Lamb\nThat was slain"),
      P("Chorus 2", "Glory, hallelujah\nGlory, hallelujah", "Glory, hallelujah\nPraise the Lord"),
      P("Tag", "Glory, hallelujah\nTo the Lamb!")],
     None,
     merge=[24],
     changes=["The two copies are one song: the four parts from the capitals copy (\"WORTHY WORTHY IS THE LAMB\"), each "
              "\"(3X)\" line written out three times as the LAPTOP copy does; \"Glory, hallelujah to the Lamb!\" from the LAPTOP "
              "copy made the Tag.",
              "Normal capitals; \"Him\" with a capital for the Lord; the commas, semicolon and full stop at the ends of lines "
              "taken out."],
     check=["Your two copies differ: the LAPTOP copy sings \"Praise Him, hallelujah, praise the Lord; Glory, hallelujah; "
            "Glory, hallelujah to the Lamb!\" and has no \"Holy, holy\" verse. I followed the capitals copy and made the "
            "LAPTOP's last line a Tag. Is that how you sing it?"])

# 25 ----------------------------------------------------------------------------------------------------------
song(25, "Yahweh Eh Eh Yahweh (Kumama Yahweh)",
     [P("Chorus", "Yahweh eh eh Yahweh\nKumama Yahweh"),
      P("Vamp", "Yahweh eh\nYahweh eh", notes=["Your copy named this part \"Praise Yahweh\""])],
     None,
     changes=["The empty slide taken out; the part name \"Praise Yahweh\" put in the notes; named Chorus and Vamp."],
     check=["Which language is \"Kumama\"? Is \"Praise Yahweh\" its meaning, and should it be on the screens?", ONLY])

# 27 (+26) ----------------------------------------------------------------------------------------------------
song(27, "Yahweh, Rapha, Elohim, Shaddai (Your Glory Is Tangible)",
     [P("Chorus", "Yahweh, Rapha, Elohim, Shaddai\nJireh, Adonai, manifest Yourself"),
      P("Verse 1", "Your glory is tangible in this place\nLord, You're doing something great",
        "Awaken supernatural faith\nYour glory is tangible in this place",
        "And Lord, You're doing something great\nAwaken supernatural faith"),
      P("Tag", "Yahweh, Rapha, Elohim\nManifest Yourself")],
     ["Chorus", "Verse 1", "Chorus", "Chorus", "Verse 1", "Tag"],
     merge=[26],
     changes=["The three copies are one song: the order from \"Yahweh, Rapha, Elohim, Shaddai 1\" (the fullest), the Tag from "
              "\"Yahweh Rapha Elohim\" and \"Your Glory is tangible in this\" (which end on \"Manifest Yourself\").",
              "Slides typed again written once and the order saved; \"Shadaai\" written \"Shaddai\" as in the other copies; normal "
              "capitals (\"YOURSELF\", \"Glory\")."],
     check=["\"Yahweh, Rapha, Elohim, Shaddai 1\" sings \"Jireh, Adonai will manifest Yourself\" the first time and \"will "
            "manifest Himself\" in the chorus; your other two copies sing \"Jireh, Adonai, manifest Yourself\". Used the other "
            "two. Which is right?",
            "I did not find this song online, so it has no details. Do you know who sings it?"])

# 28 ----------------------------------------------------------------------------------------------------------
song(28, "Yaweh Eh, Worthy of My Praise",
     [P("Chorus", "Yaweh eh, worthy of my praise\nYaweh, eh eh eh, worthy of my praise")],
     None,
     changes=["\"Call\" taken out of the title (the file is a call the leader sings); normal capitals; the full stop taken "
              "out."],
     check=["This is a call, kept so the operator can find it. Which song does it go with?",
            "\"Yaweh\" is as typed (often spelled \"Yahweh\"). Kept your spelling."])

# 29 ----------------------------------------------------------------------------------------------------------
song(29, "Yaweh Yaweh (Where Would I Be)",
     [P("Verse 1", "Yaweh, Yaweh\nWhere would I be if not for You", "That's why I sing", "Yaweh, Yaweh\nWe worship You",
        "Jesus, Jesus\nWe worship You", "Yaweh, Yaweh\nI worship You", "I worship You\nI worship You"),
      P("Chorus", "Yaweh, Yaweh\nWhere would I be if not for You", "That's why I sing", "Yaweh, Yaweh\nI worship You",
        "I worship You\nI worship You"),
      P("Bridge", "There is nothing\nThere is no one like You, awimayeun", "There is nothing\nThere is no one like You"),
      P("Bridge 2", "My everlasting song, ooh\nYou never let me go", "You never let me down"),
      P("Vamp", "Egadunu cho va yan\nEgo ma le loyen", "Ego ma le loyen oo\nEgo ma le loyen", "Egadundu yan oo\nEgo ma le loyen",
        "Ego ma le loyen")],
     ["Verse 1", "Chorus", "Chorus", "Bridge", "Bridge", "Bridge 2", "Chorus", "Chorus", "Vamp"],
     changes=["One long group split into Verse 1, Chorus, Bridge, Bridge 2 and Vamp; the phrases put back together on the "
              "slides; the chorus and bridge, typed several times, written once and the sung order saved.",
              "\"i\" written \"I\"; \"You\" with a capital for the Lord; \"That′s\" (typed with a \"′\") written \"That's\"."],
     check=["\"awimayeun\", \"Egadunu\" / \"Egadundu\" and \"Ego ma le loyen\" are as typed. Which language is it, and is the "
            "spelling right? Please give the meaning if it should be on the screens.",
            "\"Yaweh\" is as typed (often spelled \"Yahweh\"). Kept your spelling."])

# 30 is left out (another copy of batch 33's "We Lift You High") ---------------------------------------------

# 31 (+32) ----------------------------------------------------------------------------------------------------
song(31, "Yekele Kele (Aah Zambe Wa Moyo)",
     [P("Chorus", "Yekele kele\nShout and celebrate", "Aah Zambe wa moyo\nThe God of love",
        notes=["Your other copy (\"Yekele kele\"): the leader sings \"Yekele kele\", then \"Yekele kele, Aah Zambe wa moyo\" "
               "3 times"])],
     None,
     merge=[32],
     changes=["The two copies are one song: made from \"Yekele kele 1\" (it has the English lines); how the other copy sings "
              "it put in the notes."],
     check=["Which language is this? Are \"Shout and celebrate\" and \"The God of love\" sung, or are they the meanings (then "
            "they should be in brackets)?",
            "The capitals copy of \"Who Has the Final Say\" (this batch) ends with this song, typed \"iye kele kele, ah aha ah, "
            "san bo wa boyo\".", ONLY])

# 33 ----------------------------------------------------------------------------------------------------------
song(33, "Yeshua Hamashiach (Jesus the Anointed One)",
     [P("Chorus", "Yeshua Hamashiach\n(Jesus the anointed one)", "Lion of Judah\nAgunechemba", "Give Him a shout of praise!")],
     None,
     changes=["The empty slide taken out."],
     check=["\"Agunechemba\" is as typed. Is the spelling right, and should its meaning be on the screens?", ONLY])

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
safejson.dump(B, os.path.join(HERE, "batch-34.json"))
safejson.dump({"left_out": LEFT_OUT, "review": REVIEW}, os.path.join(HERE, "batch-34-left-out.json"))
print(len(B), "songs (4 merged into others, 1 not a song and 1 copy of a batch-33 song left out)")
