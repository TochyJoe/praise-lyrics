"""The hand corrections for batch 35, applied on top of the automatic draft (batch-35-draft.json, from draft_chunks.py).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch35.py  -> reads the saved draft batch-35-draft.json and rewrites batch-35.json and
batch-35-left-out.json, so it can be re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

B = json.load(open(os.path.join(HERE, "batch-35-draft.json"), encoding="utf-8"))
assert len(B) == 35 and B[0]["from"] == ["Yesu mungo de halleluyah.pro"] and \
    B[34]["from"][0] == "You carried me through the fir.pro", "batch-35-draft.json is not the expected draft"
assert B[8]["from"] == ["You are good 1.pro"] and B[9]["from"] == ["You are good, you are kind, yo.pro"]
assert B[3]["from"] == ["You are beautiful beyond description.pro"] and B[24]["from"] == ["You are the great I AM So migh.pro"]
assert B[25]["from"] == ["You Are The Lord That Changeth.pro"]
AWA = B[20]["parts"][0]["slides"]
assert len(AWA) == 50 and AWA[24].startswith("Awamaridi\nA waa"), "Awamaridi draft changed"
ESE = B[34]["parts"][1]["slides"][0]          # "Emmanuel, Emmanuel\nI have come to say E?e" (the church's spelling)
assert ESE.startswith("Emmanuel, Emmanuel\nI have come to say E")

MERGED = [24, 25]
LEFT = {8: "a copy of the bridge of \"All Other Gods\" (batch 2: \"You are good and Your mercy is forever, Hallelujah\"); "
           "it adds nothing; not copied twice",
        9: "a much fuller copy of \"Olorun Agbaye O (God of the Universe)\" (batch 28): Nathaniel Bassey's \"Olorun Agbaye "
           "(You Are Mighty)\" with its two verses; not copied twice; waiting for the user (REVIEW.md, batch 35)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"You are good, you are kind, yo.pro\" is Nathaniel Bassey's \"Olorun Agbaye (You Are Mighty)\" (with Chandler "
          "Moore and Oba, 2020): two verses (\"You are good, you are kind...\" and \"By the blood that You shed...\") and the "
          "\"Olorun agbaye o, You are mighty o\" chorus. \"Olorun Agbaye O (God of the Universe)\" (batch 28) has only the "
          "chorus lines, from four short copies. I did not make it twice and did not change the batch-28 file. Tell me if I "
          "should rebuild \"Olorun Agbaye O\" as the full song with these verses (it would replace that file, keeping its "
          "place in the library)."]


def P(name, *slides, notes=None):
    p = {"name": name, "slides": list(slides)}
    if notes:
        p["notes"] = notes + [""] * (len(slides) - len(notes))   # one note per slide
    return p


def song(k, title=None, parts=None, order="keep", details=None, changes=None, check=None, added=None, merge=(), extra=()):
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
    for f in extra:
        if f not in s["from"]:
            s["from"] = s["from"] + [f]
    if changes is not None:
        s["changes"] = ([f"{len(s['from'])} copies made into one."] if len(s["from"]) > 1 else []) + changes
    if check is not None:
        s["check"] = check
    if added:
        s["added_words"] = added
    return s


ONLY = "Your copy has only these lines. Is the rest of the song missing?"
NOMEAN = "Your copy has no English meanings. Please give them if they should be on the screens."

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "Yesu Mungo De Halleluyah (Jesus, We Are Grateful)",
     [P("Chorus", "Yesu mungo de halleluyah\n(Jesus, we are grateful)", "Domin kaunar ka zuwa gare mu\n(For Your love towards u)")],
     None,
     changes=["\"Kaunar\" in normal letters; \"Your\" with a capital for the Lord."],
     check=["This looks like Hausa (\"Mungo de\" may be \"mun gode\"). Kept as typed. Is the spelling right?",
            "The meaning ends \"towards u\" (cut off?). Should it be \"towards us\"?", ONLY])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "You Are Able (Great and Mighty God)",
     [P("Chorus", "You are able\nGreat and mighty God", "You are able, Jesus", "There is nothing\nNothing You cannot do",
        "Nothing You cannot change\nNothing You cannot turn around")],
     None,
     changes=["The lines put together again so each phrase is on one slide (\"There is nothing\" with \"Nothing You cannot do\")."],
     check=[ONLY])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "You Are Alpha and Omega",
     [P("Chorus", "You are Alpha and Omega\nWe worship You, our Lord", "You are worthy to be praised"),
      P("Chorus 2", "We give You all the glory\nWe worship You, our Lord", "You are worthy to be praised")],
     ["Chorus", "Chorus 2", "Chorus", "Chorus", "Chorus 2", "Chorus 2", "Chorus 2", "Chorus 2", "Chorus", "Chorus",
      "Chorus 2", "Chorus 2"],
     changes=["The two halves (\"You are Alpha and Omega\" and \"We give You all the glory\"), typed again and again, written once "
              "each (Chorus and Chorus 2) and the sung order of your copy saved; the first time typed one line a slide: "
              "the same words; commas, semicolons and full stops at the ends of lines taken out."],
     check=[])

# 3: the second half of the capitals copy of "I Stand in Awe" is another song ----------------------------------
song(3, "Thou, O Lord, Art a Shield for Me (When the Terror of the Enemy)",
     [P("Chorus", "For Thou, oh Lord\nArt a shield for me", "You\nAnd the lifter of my head", "Thank You for lifting\nMy head",
        notes=["", "", "Your copy has \"(RESPOND)\" (a singer label) between the two lines"]),
      P("Verse 1", "When the terror of the enemy\nSeems to rise around me", "Still I, I will not be afraid",
        "For there is a guardian\nHe is my shield and my defender", "And He will stand beside\nTill the end")],
     None,
     changes=["Made from the second half of \"You are beautiful beyond description.pro\" (typed in capitals): after the first "
              "verse and chorus of \"I Stand in Awe\" that file goes on with these lines, which are not part of \"I Stand in Awe\" "
              "(that song is made in this batch from all three copies).",
              "Normal capitals; \"(RESPOND)\" (a singer label) moved to the notes; commas and the full stop at "
              "the ends of lines taken out; named Chorus (\"For Thou, O Lord\") and Verse 1 (\"When the terror\")."],
     check=["\"For Thou, O Lord, art a shield for me\" and \"Thank You for lifting my head\" are also in \"Lord, How Are They "
            "Increased That Trouble Me\" (batch 21). Is this part of that song, or a song of its own? Do you know its title?",
            "\"You / And the lifter of my head\" is as typed. Is a word missing (\"my glory and the lifter of my head\")?",
            "\"And He will stand beside till the end\": is \"me\" missing after \"beside\"?", ONLY])

# 4 (+ the first half of 3's file) -----------------------------------------------------------------------------
song(4, "I Stand in Awe (You Are Beautiful Beyond Description)",
     [P("Verse 1", "You are beautiful beyond description\nToo marvelous for words",
        "Too wonderful for comprehension\nLike nothing ever seen or heard",
        "Who can grasp Your infinite wisdom?\nWho can fathom the depth of Your love?",
        "You are beautiful beyond description\nMajesty, enthroned above"),
      P("Chorus", "And I stand, I stand in awe of You\nI stand, I stand in awe of You",
        "Holy God, to whom all praise is due\nI stand in awe of You",
        "And we stand, we stand in awe of You\nWe stand, we stand in awe of You",
        notes=["", "", "In the LAPTOP copy only"]),
      P("Verse 2", "You are beautiful beyond description\nYet God crushed You for my sin",
        "In agony and deep affliction\nCut off that I might enter in",
        "Who can grasp such tender compassion?\nWho can fathom this mercy so free?",
        "You are beautiful beyond description\nLamb of God who died for me")],
     None,
     extra=["You are beautiful beyond description.pro"],
     details={"author": "Mark Altrogge", "year": "1987", "number": "23914"},
     changes=["The three copies are one song: made from the two copies in normal letters (the same words; the LAPTOP copy adds "
              "the \"And we stand\" slide). The capitals copy has Verse 1 and the chorus with a few different words, then lines "
              "of another song: those are made as \"Thou, O Lord, Art a Shield for Me (When the Terror of the Enemy)\" in this "
              "batch.",
              "\"WE\" in normal letters.",
              "Title: \"I Stand in Awe\" by Mark Altrogge, 1987 (hymnary.org; CCLI 23914)."],
     check=["Your capitals copy sings the chorus \"Lord, I stand, I stand in awe of You\" and ends Verse 1 with \"Majesty "
            "enthroned on high\". Kept the words of the other two copies (as published).",
            "Your copies show no order (each part once). Sing the chorus after each verse as usual?"])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "You Are God, You Are Not Just Big (You Are a Great God)",
     [P("Chorus", "You are God\nYou are not just big oh", "You are not just large oh\nYou are a great God",
        "You are big, big, big, big, big, big, big\nLarge, large, large, large, large, large, large",
        "Great, great, great, great, great\nYou are a great God"),
      P("Vamp", "Put your hands in the air\nPut your hands in the air", "There's something in the air\nBlessing in the air",
        "Blessing in the air\nFavour in the air", "Mercy in the air", "Put your hands in the air\nPut your hands up in the air"),
      P("Bridge", "Lift your heads, O ye gates\nAnd be lifted up, everlasting door", "And the King of glory\nAnd the King of glory shall come",
        "Who is the King of glory?\nWho is the King of glory?", "The Lord, strong and mighty\nHealer, Redeemer, Defender, Deliverer",
        "Olowo ina (the one with hand of fire)")],
     None,
     changes=["Title: the first line (the file was named \"Chorus 1\"; no published song found).",
              "The bridge (one long group) split in two: the \"Put your hands in the air\" part named Vamp, the \"Lift your heads, "
              "O ye gates\" part named Bridge; normal capitals (\"great God\", \"King of glory\", \"everlasting\"); extra spaces "
              "and the full stop taken out."],
     check=["Which song is this? The file was named \"Chorus 1\"; the title is its first line.",
            "\"And be lifted up, everlasting door\" is as typed (Psalm 24 has \"everlasting doors\"). Kept your words."])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "You Are God, Elohim (Ancient of Days)",
     [P("Chorus", "You are God, Elohim\nAncient of Days, reign, reign", "There is none like You, Lord\nAncient of Days, reign, reign",
        "Ancient of Days, reign, reign")],
     None,
     changes=["The two copies are one song (\"Accient of Days\", typed in small letters, is the same words): made from "
              "\"You are God, Elohim\"."],
     check=[ONLY])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "You Are God (From the Beginning to the End)",
     [P("Chorus", "You are God from beginning to the end\nThere's no place for argument", "You are God all by Yourself"),
      P("Verse 1", "You've got times and seasons in Your hands\nYou called for light out of darkness",
        "You don't need a man to be the God You are\nBut You have chosen to call me Your own"),
      P("Verse 2", "You've got times and seasons in Your hands\nYou called for light out of darkness",
        "You don't need a man to be the God You are\nBut in Your mercy, You've called us Your own")],
     ["Chorus", "Chorus", "Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Chorus", "Chorus", "Chorus", "Chorus", "Chorus"],
     details={"artist": "Nathaniel Bassey"},
     changes=["The chorus, typed out (twice each time) around the verses, written once and the sung order saved; the two verses "
              "differ in the last line (Verse 1 and Verse 2); \"You\" and \"Your\" with capitals for the Lord.",
              "Title: \"You Are God\" (\"From the Beginning to the End, No Place for Argument\") by Nathaniel Bassey (a lyrics page)."],
     check=[])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "You Are Good (I'm Devoted to Your Praise)",
     [P("Verse 1", "You are good, You are kind\nI have never seen Your kind"),
      P("Chorus", "I'm devoted to Your praise\nAnd forever to Your name"),
      P("Verse 2", "You are love, You are light\nYou make everything alright"),
      P("Verse 3", "You're my King, You're my Lord\nYou're the mighty man of war"),
      P("Verse 4", "You're my joy, You're my hope\nI will never be ashamed")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus"],
     details={"author": "David Nkennor", "artist": "David Nkennor"},
     changes=["The refrain \"I'm devoted to Your praise\", typed after every line pair, written once (Chorus) and the order "
              "saved; \"YouR\" written \"Your\".",
              "Title: \"You Are Good\" by David Nkennor (featuring Emeka Madubata), from Shazam; the words in brackets keep it "
              "apart from \"You Are Good (Oluwa Darasimi O)\" (batch 10), a different song."],
     check=[ONLY])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "You Are Here (In This Place)",
     [P("Chorus", "You are here, You are here\nYou are here, in this place", "And we worship\nAnd adore Your holy name",
        notes=["", "The 9th time your copy has \"And we worship, we worship\""]),
      P("Chorus 2", "You are here, You are here\nThank You for being here", "In this place, and we worship\nAnd adore Your holy name")],
     ["Chorus"] * 9 + ["Chorus 2"] + ["Chorus"] * 3,
     changes=["The two copies are one song: made from the LAPTOP copy (the other has the same words in one slide, with "
              "\"(3x)\").",
              "The chorus, typed out 13 times, written once and the sung order saved: 9 times, then once with \"Thank You for "
              "being here\" (Chorus 2), then 3 more times; the line broken after \"You are here,\" put together again."],
     check=["Chorus 2 (\"Thank You for being here\") is the 10th time through in your copy. Is it sung there every time?"])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "You Are Highly Lifted Up",
     [P("Chorus", "You are highly lifted up\nThere is no one like You", "Halle, halle, halle, hallelujah",
        "Hallelujah, hallelujah, amen\nHallelujah, hallelujah, amen")],
     None,
     changes=["The two copies are one song: made from \"You Are Highly Lifted Up 2\" (its two \"Hallelujah, hallelujah, amen\" "
              "slides put on one slide); \"You\" with a capital for the Lord."],
     check=["\"You are highly lifted up 1\" has \"There's no one like You\" and ends with one \"Hallelujah, amen\". Used the "
            "other copy's words. Which is right?", ONLY])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "You Are Holy (Holy, Wonderful and Kind)",
     [P("Chorus", "You are holy\nYou are holy", "You are holy\nHoly, wonderful and kind")],
     ["Chorus", "Chorus"],
     changes=["The chorus, typed twice, written once and the order saved.",
              "\"You are holy.pro\" (no LAPTOP in the name) is a different song: it is in \"You Are Mighty and Holy (Lifted Up "
              "Above All)\"."],
     check=[ONLY])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "You Are Holy, Holy, You Are Holy (Lamb of God)",
     [P("Chorus", "You are holy, holy, You are holy\nLamb of God sitteth at the right hand of the Father"),
      P("Tag", "You are holy, holy, You are holy"),
      P("Verse 1", "Great is the Lord, great is the Lord\nGreat is the Lord, for He is good", "And His mercy abounds"),
      P("Verse 2", "Worship the Lord, worship the Lord\nWorship the Lord, for He is good", "And His mercy abounds")],
     ["Chorus", "Chorus", "Tag", "Verse 1", "Verse 2"],
     changes=["The chorus, typed twice, written once and the order saved; the \"Great is the Lord\" and \"Worship the Lord\" parts "
              "named Verse 1 and Verse 2; the single \"You are holy, holy, You are holy\" line after the chorus kept as a Tag; "
              "\"You\", \"His\" and \"Father\" with capitals."],
     check=["The single line \"You are holy, holy, You are holy\" comes between the chorus and Verse 1 in your copy (named Tag "
            "here). Is it sung there?", ONLY])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "You Are Jesus (You Are Emmanuel)",
     [P("Chorus", "You are Jesus\nYou are Emmanuel", "You are the Son of God\nYou are the living One", "You are saviors\nThe everlasting Father",
        "You are the One\nWho was and Who is, Who is to come")],
     None,
     changes=["Typed in small letters: normal capitals (\"Jesus\", \"Son of God\", \"Father\", \"One\"); the stray comma put right."],
     check=["\"You are saviors\" is as typed. Should it be \"You are Saviour\"?",
            "\"Who was and, who is who is to come\" was typed so: written \"Who was and Who is, Who is to come\". Is a word missing "
            "(\"and Who is to come\")?", ONLY])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "You Are Mighty and Holy (Lifted Up Above All)",
     [P("Chorus", "You are mighty and holy\nYou are lifted up above all", "You are holy and worthy\nYou are lifted up above all",
        "So we worship You, Almighty God\nYou are lifted high above all", "So we honor You, Almighty God\nYou are lifted high above all",
        notes=["", "Other copy: \"You are mighty, mighty God and holy\"", "Other copy: \"So we worship You, Almighty God, You are lifted "
               "up above all\" (2 times)"])],
     None,
     changes=["The two copies are one song (\"ou are mighty and holy\" had lost its first letter): made from \"You are holy\" (it "
              "has all four lines), with the other copy's capitals; the first long line split in two; \"GOD\" and \"almighty\" in "
              "normal letters; \"You\" with a capital for the Lord."],
     check=["The copies differ: \"ou are mighty and holy\" sings \"You are mighty, mighty God and holy\", then \"So we worship You, "
            "Almighty God\" twice and \"lifted up above all\"; \"You are holy\" has \"holy and worthy\", \"So we honor You\" and "
            "\"lifted high\". Used \"You are holy\" (the other copy's lines are in the notes). Which is right?", ONLY])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "You Are My Daddy",
     [P("Verse 1", "You are my daddy, my daddy, my daddy\nYour baby is singing"),
      P("Chorus", "I will be singing and dancing and chanting\nFor the rest of eternity"),
      P("Verse 2", "My Jesus, my Jesus\nYour beloved is singing"),
      P("Verse 3", "My daddy, my daddy\nYour baby is singing"),
      P("Bridge", "Only You, only You\nTill we meet only You", "Only You\nOnly You I love"),
      P("Verse 4", "My darling, my darling\nYour honey is singing"),
      P("Outro", "La la la la la la, la la la la la la\nLa la la la la la, la la la la la")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Bridge", "Verse 4", "Chorus", "Outro"],
     changes=["The line \"I will be singing and dancing and chanting for the rest of eternity\", typed after each part, written once "
              "(Chorus, split in two lines) and the order saved; each \"my daddy / my Jesus / my darling\" pair is a verse, \"Only "
              "You\" the Bridge and the \"la la\" line (split in two) the Outro."],
     check=[])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "You Are My All in All (You Are My Strength When I Am Weak)",
     [P("Verse 1", "You are my strength when I am weak\nYou are the treasure that I seek", "You are my all in all",
        "I'm seeking You like a precious jewel\nLord, to give up I'd be a fool", "You are my all in all"),
      P("Chorus", "Jesus, Lamb of God\nWorthy is Your name", "Jesus, Lamb of God\nHoly is Your name",
        notes=["", "The last time your copy has \"Holy is Your name, lets go\" (the leader's call)"]),
      P("Verse 2", "Taking my cross my sin my shame\nRaising again I praise Your name", "You are my all in all",
        "When I fall down You pick me up\nWhen I run dry You fill my cup", "You are my all in all"),
      P("Verse 3", "You are my strength when I am weak\nYou are the treasure that I seek", "You are my all in all",
        "When I fall down You pick me up\nWhen I run dry You fill my cup", "You are my all in all")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Chorus", "Verse 3", "Chorus"],
     details={"author": "Dennis Jernigan"},
     changes=["One long group split into Verse 1-3 and the Chorus (\"Jesus, Lamb of God\"), each written once and the sung order "
              "saved; the lines put together again so each phrase is on one slide; \"WORTHY\" in normal letters; \"lets go\" (the "
              "leader's call) moved to the notes.",
              "Title: \"You Are My All in All\" by Dennis Jernigan (hymnary.org)."],
     check=["After Verse 2 your copy sings \"Holy is Your name\" four times (no \"Worthy\"); the Chorus here has \"Worthy\" then "
            "\"Holy\". Is that right?",
            "\"Raising again I praise Your name\" is as typed. Should it be \"Rising again\"?",
            "Verse 3 (your copy's last verse) has the first lines of Verse 1 and the last lines of Verse 2. Is that how you sing it?"])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "You Are God Alone (Not a God)",
     [P("Verse 1", "You are not a god created by human hands\nYou are not a god dependent on any mortal man",
        "You are not a god in need of anything we can give\nBy Your plan, that's just the way it is"),
      P("Chorus", "You are God alone from before time began\nYou were on Your throne, You are God alone!",
        "And right now in the good times and bad\nYou are on Your throne, You are God alone"),
      P("Verse 2", "You're the only God Whose power none can contend\nYou're the only God Whose name and praise will never end",
        "You're the only God Who's worthy of everything we can give\nYou are God and that's just the way it is"),
      P("Bridge", "Unchangeable, unshakable, unstoppable\nThat's what You are!")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Chorus"],
     details={"author": "Billy Foote, Cindy Foote", "artist": "Phillips, Craig & Dean", "year": "2004", "number": "4243463"},
     changes=["Chorus 1, 2 and 3 (the same words) written once as the Chorus and the order saved; the bridge line split in two; "
              "full stops and commas at the ends of lines taken out; curly apostrophes made straight. The file was named "
              "\"VERSE 1\".",
              "Title: \"You Are God Alone (Not a God)\" by Billy and Cindy Foote, 2004, recorded by Phillips, Craig & Dean "
              "(sheet-music sites; CCLI 4243463)."],
     check=[])

# 20 ----------------------------------------------------------------------------------------------------------
song(20, "Awamaridi (You Are the Beginning and Ending)",
     [P("Verse 1", "You are the beginning and ending\nAlpha and Omega",
        "You seated in the circle of the earth\nYou are the God who made the universe",
        "Out of void and emptiness\nYou spoke the word and it fell into place", "You're deeper than my mind can grasp\nAnd what my eyes can see",
        "Eternity won't be enough to tell of You", "As long as I've got breath in me\nAnd through the great beyond",
        "I'll declare the greatness of Your name"),
      P("Chorus", "Awamaridi ooh", "You are a mystery\nReveal to me Your own", "So I've come to worship You\nI've come to worship You"),
      P("Verse 2", "The heavens of the heavens cannot contain Your majesty\nAnd yet You made my heart Your dwelling place",
        "I find it hard to understand\nThe reason for this kind of love", "For mortal man who sometimes doesn't care",
        "You took the journey to the cross\nAnd never looking back", "You died the sinners' death so I can live again",
        "If this is not the greatest love\nI wonder what it is", "It can only take a God who is like You! (Jesus)"),
      P("Vamp", "Awamaridi, are You", "So I've come to worship You (Awamaridi)\nI've come to worship You (Awamaridi)",
        "'Cause I live to worship You (Awamaridi)\nI live to worship You (Awamaridi) ooh",
        "Awamaridi, ooh\nAwamaridi, You're a mystery, reveal to me Your own"),
      P("Bridge", *AWA[24:], notes=["Your copy named this part \"Speaking in tongues\""])],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Vamp", "Bridge"],
     changes=["One long group split into Verse 1, the Chorus (\"Awamaridi\"), Verse 2, the Vamp and the Yoruba part (Bridge; "
              "your copy named it \"Speaking in tongues\": in the notes); the chorus, typed again after Verse 2, comes from the "
              "order.",
              "\"Awanaridi\" written \"Awamaridi\" as in the rest of the song; the stray comma at the start of a line taken out; "
              "\"You\" and \"Your\" with capitals for the Lord; the empty slide taken out."],
     check=["Is this \"Awamaridi\" by Nathaniel Bassey (with Tomi Favored and Tope Alabi, 2023)? I did not find its words online "
            "to confirm, so no details are filled in.",
            "\"You seated in the circle of the earth\" is as typed. Is a word missing (\"You're seated\")?",
            "The second time, your copy goes from \"Reveal to me Your own\" straight to the Vamp (\"Awamaridi, are You\"): skip the "
            "chorus's last slide there.",
            "The Yoruba part (Bridge) is kept as typed, with no English meaning. Please give one if it should be on the screens."])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "You Are the God (You Are Yahweh)",
     [P("Verse 1", "You are the God\nWho was, Who is and is to come", "Jesus, Jesus\nAnd in You I trust",
        "My life is Your hands\nJesus, You are the miracle working God"),
      P("Chorus", "You are Yahweh, eh eh eh\nYou are Yahweh"),
      P("Vamp", "You are Yahweh\nAlpha and Omega")],
     ["Verse 1", "Chorus", "Chorus", "Vamp", "Vamp"],
     changes=["The chorus and the \"Alpha and Omega\" line, each typed twice, written once and the order saved; named Verse 1, "
              "Chorus and Vamp; normal capitals (\"Your hands\", \"miracle working God\")."],
     check=["\"My life is Your hands\" is as typed. Is \"in\" missing (\"My life is in Your hands\")?", ONLY])

# 22 (+25) ----------------------------------------------------------------------------------------------------
song(22, "You Are the God That Changeth Not",
     [P("Chorus", "You are the God that changeth not\nYou are the God that changeth not")],
     None,
     merge=[25],
     changes=["The two one-line copies are one song: made from \"You are the God that changeth\" (\"You Are The Lord That "
              "Changeth\" has \"Lord\" for \"God\")."],
     check=["Your two copies differ: \"You are the God that changeth not\" and \"You are the Lord that changeth not\". Used "
            "\"God\". Which is right, or are both sung?", ONLY])

# 23 (+24) ----------------------------------------------------------------------------------------------------
song(23, "You Are the Great I AM (So Mighty Are Your Works)",
     [P("Chorus", "You are the great I AM\nSo mighty are Your works", "You're always going around doing good\nYou are the I AM that I AM"),
      P("Verse 1", "Ebube dike o (Glorious warrior)\nOke mmunwu n'eti onwe ya (The masquerade that flaunt itself)",
        "You are the I AM that I AM"),
      P("Verse 2", "E to dike na nke omere eme\n(When you thank God for what He has done)", "Ya eme kwa kwa ya ozo\n(He does more)",
        "Aha, the hand of God is doing wonders for me\nAlways, always going around doing good", "You are the I AM that I AM"),
      P("Verse 3", "Oke osisi ana m' etu igi o\n(The tree of life, I give You praise)",
        "Alanga na ato agbu (God, the bondage breaker)\nMmuo n'eri mmuo (The Spirit over all spirits)",
        "Dike na dimkpa na'agha (Mighty Man in Battle)\nYou are the I AM that I AM",
        notes=["", "", "Your copy says \"Repeat\" here"]),
      P("Verse 4", "O ma ta mara echi ana m'etu gi o\n(The one that knows today and tomorrow, I give You praise)",
        "O ma ta mara echi (The one who knows today and tomorrow)\nO wara uzo nikpa (Waymaker in the darkness)",
        "Echeta obi esie m' ike\n(My confidence is renewed when I remember God)", "You are I AM that I AM")],
     None,
     merge=[24],
     changes=["The two copies are one song: made from \"So mighty are works\" (the fuller copy, with the Igbo lines and their "
              "meanings); \"You are the great I AM So migh\" has the chorus only.",
              "One long group split into the Chorus and Verse 1-4 (each ends with \"You are the I AM that I AM\"); \"l give you "
              "praise\" (a small L) written \"I give You praise\"; normal capitals; the empty slide taken out; \"(Repeat)\" moved "
              "to the notes."],
     check=["\"So mighty are works\" has \"So mighty are your works\", the other copy \"So mighty are Your words\". Used \"works\". "
            "Which is right?",
            "Verse 4 ends \"You are I AM that I AM\" (no \"the\"), as typed. Is that right?",
            "\"(Repeat)\" after \"Dike na dimkpa na'agha\": is that slide sung twice, or the whole verse?"])

# 26 ----------------------------------------------------------------------------------------------------------
song(26, "You Are the Master (Master of the Universe)",
     [P("Chorus", "You are the Master\nMaster of the Universe"),
      P("Verse 1", "Conqueror and King, Lord!\nMaster of the Universe", "You are the Emperor always"),
      P("Verse 2", "You are the Heir\nOver principalities", "You are the Heir\nOver powers", "You are the Heir\nOver rulers")],
     ["Chorus", "Verse 1", "Verse 2", "Chorus"],
     changes=["The two copies are one song: made from \"You are the Master\" (\"You are the Master 1\" has no \"Conqueror\" and "
              "\"Emperor\" lines); the first slide, typed again at the end, written once and the order saved; normal capitals "
              "(\"principalities\", \"powers\", \"rulers\")."],
     check=["\"You are the Heir over principalities\" is as typed in both copies. Is \"Heir\" right?", ONLY])

# 27 ----------------------------------------------------------------------------------------------------------
song(27, "You Are the Mighty God (The Great I Am)",
     [P("Chorus", "You are the mighty God\nThe great I Am", "Hallelujah\nHallelujah")],
     None,
     changes=["\"1\" taken out of the title; \"I Am\" with capitals."],
     check=[ONLY])

# 28 ----------------------------------------------------------------------------------------------------------
song(28, "You Are the Reason (Why I Lift My Hands)",
     [P("Chorus", "You are the reason why I lift my hands\nYou are the reason why I sing",
        "You are the reason why I'm alive today\nI am here to give You praise",
        "You are the reason, You are the reason\nYou are the reason, You are the reason",
        "You are the reason why I lift my hands\nI am here to give You praise", "You are the reason")],
     None,
     changes=["Named Chorus (a one-part song); \"1\" taken out of the title; \"You\" with a capital for the Lord; the curly "
              "apostrophe made straight."],
     check=[ONLY])

# 29 ----------------------------------------------------------------------------------------------------------
song(29, "You Are the Same (Yesterday, Today, Forever)",
     [P("Verse 1", "You are the same, yesterday, today, forever\nNobody is like You",
        "You never change, yesterday, today, forever\nNobody loves me like You",
        notes=["", "The second time: \"You never change, Lord, yesterday, today, forever\""]),
      P("Chorus", "Say, I worship You, ooh, ooh\nI worship You", "I worship You\nYou are the living God",
        "Hey, hey, hey, You are the living God",
        notes=["Your copy names this part \"Chorus: Sinach\"", "", "Leader first: \"Somebody wave your hands to Jesus!\""])],
     ["Verse 1", "Verse 1", "Chorus"],
     changes=["The three copies are one song: made from \"You are the same, yesterday, t\" (the fullest).",
              "The first part, typed twice, written once and the order saved (the second time adds \"Lord\": in the notes); "
              "\"(Somebody wave your hands to Jesus!)\", the leader's call, moved to the notes."],
     check=["Your copy names the last part \"Chorus: Sinach\". Is this Sinach's \"You Are the Same\"? I did not find the words "
            "online to confirm, so no details are filled in."])

# 30 ----------------------------------------------------------------------------------------------------------
song(30, "You Are the Treasure That I Seek (Ibu Onye Dinma)",
     [P("Verse 1", "You are the treasure that I seek\nLord, You mean everything to me", "That's why I love You, Lord\nAll that I have You gave to me",
        "All that I am is found in You\nThat's why I praise Your name"),
      P("Chorus", "Ibu onye dinma eh\nOnye dinma eh", "Nara ekele!")],
     None,
     changes=["Named Verse 1 and Chorus (the Igbo lines); \"You\" and \"Your\" with capitals for the Lord; the dots and the comma "
              "at the ends of lines taken out."],
     check=["The Igbo lines have no English meaning. Please give it if it should be on the screens.", ONLY])

# 31 ----------------------------------------------------------------------------------------------------------
song(31, "You Are Worthy to Be Glorified",
     [P("Chorus", "You are worthy to be glorified\nYou are worthy, Jehovah", "You are worthy to be glorified\nYou are worthy, Lord",
        notes=["", "Leader: \"Give Him praise!\""])],
     None,
     changes=["The two copies are one song: made from \"You are worthy to be glorified 2\" (the other has it all in one slide).",
              "Both copies were pasted from a social media post: \". Give HIM praise!\", \"All reactions:\" and \"35\" taken off the "
              "slides (\"Give Him praise!\" is in the notes); \"JEHOVAH\" in normal letters; the commas at the ends of lines "
              "taken out."],
     check=[ONLY])

# 32 ----------------------------------------------------------------------------------------------------------
song(32, "You Are Worthy to Be Praised (My Redeemer)",
     [P("Chorus", "You are worthy to be praised\nYou are worthy to be praised", "My Redeemer, You are worthy to be praised")],
     None,
     changes=["The two copies are one song (both file names had lost the first letter \"Y\"): made from \"ou are worthy to be "
              "praised\"."],
     check=["The LAPTOP copy sings \"You are worthy to be praised, my Redeemer, You are worthy to be praised\" and then the "
            "\"My Redeemer\" line again; the other copy \"You are worthy to be praised\" twice first. Used the other copy. "
            "Which is right?", ONLY])

# 33 ----------------------------------------------------------------------------------------------------------
song(33, "Oceans (Where Feet May Fail)",
     [P("Verse 1", "You call me out upon the waters\nThe great unknown where feet may fail",
        "And there I find You in the mystery\nIn oceans deep my faith will stand"),
      P("Chorus", "I will call upon Your name\nAnd keep my eyes above the waves", "When oceans rise\nMy soul will rest in Your embrace",
        "For I am Yours and You are mine"),
      P("Verse 2", "Your grace abounds in deepest waters\nYour sovereign hand will be my guide",
        "Where feet may fail and fear surrounds me\nYou've never failed and You won't start now"),
      P("Bridge", "Spirit lead me where my trust is without borders\nLet me walk upon the waters",
        "Wherever You would call me\nTake me deeper than my feet could ever wander",
        "And my faith will be made stronger\nIn the presence of my Saviour"),
      P("Chorus 2", "I will call upon Your name\nKeep my eyes above the waves", "My soul will rest in Your embrace\nI am Yours and You are mine")],
     None,
     details={"author": "Matt Crocker, Joel Houston, Salomon Ligthelm", "artist": "Hillsong United", "year": "2013",
              "number": "6428767"},
     changes=["The four-line slides split into two-line slides; \"Last Chorus\" (typed on a slide) taken off: that part is "
              "Chorus 2; \"Name\" in normal letters; curly apostrophes made straight. The file was named \"VERSE 1\".",
              "Title: \"Oceans (Where Feet May Fail)\" by Hillsong United (Matt Crocker, Joel Houston, Salomon Ligthelm), 2013 "
              "(Wikipedia, Hillsong; CCLI 6428767)."],
     check=["Your copy shows no order (each part once). Sing the chorus after Verse 2 and before the Bridge as usual?"])

# 34 ----------------------------------------------------------------------------------------------------------
song(34, "You Carried Me Through the Fire (Emmanuel)",
     [P("Verse 1", "You carried me through the fire\nYou held my hand in the storm", "When I was weak and weary\nYour love kept me strong"),
      P("Chorus", ESE),
      P("Verse 2", "From the rising of the morning\nTo the setting of the sun", "All my days I will be singing\nOf the wonders You have done"),
      P("Verse 3", "You turned my pain into dancing\nYou filled my heart with peace",
        "Every breath within me shouting\nYour mercy will never cease"),
      P("Bridge", "Hallelujah to the Saviour\nGlory, honour to the King", "Every nation, every people\nLift your voice and sing"),
      P("Outro", "Emmanuel, forever near\nEmmanuel, Your love is here", "Thank You, Lord, for all You've done\nMy song of praise goes on and on")],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Chorus", "Verse 3", "Chorus", "Chorus", "Bridge", "Chorus", "Chorus",
      "Outro"],
     changes=["The three copies are one song: made from \"You carried me through the fir\" (\"Emmanuel, Emmanuel\" and \"You "
              "carried me through the fir 1\" have the same words).",
              "The chorus, typed twice after each part, written once and the order saved; \"VERSE 2\" and \"CHORUS – Refrain\" "
              "(typed on slides) taken off; Verse 2 put back together (it was split between two groups); curly apostrophes "
              "made straight."],
     check=["\"Eșé\" is spelled as in your copies. Is the spelling right?",
            "I did not find this song online, so no details are filled in. Do you know who wrote it?"])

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
    s = re.sub(r"(?<!\ba )\bgod\b", "God", s)          # "a god" (in "You Are God Alone (Not a God)") stays small
    for w in ("Lord", "Jesus", "Jehovah", "Adonai", "Elohim", "Chineke", "Olorun", "Oluwa"):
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
safejson.dump(B, os.path.join(HERE, "batch-35.json"))
safejson.dump({"left_out": LEFT_OUT, "review": REVIEW}, os.path.join(HERE, "batch-35-left-out.json"))
print(len(B), "songs (2 merged into others, 2 copies of songs already built left out: 1 waiting for the user)")
