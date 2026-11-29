"""The hand corrections for batch 21, applied on top of draft.py's automatic draft (python draft.py 21 --size 24).
MERGED songs leave the batch (their files join the song they merged into).
Run: python patch_batch21.py  -> reads the saved draft batch-21-draft.json and rewrites batch-21.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-21-draft.json"), encoding="utf-8"))
assert len(B) == 24 and B[0]["from"] == ["Lift up Jesus, He is King of K.pro"], "batch-21-draft.json is not the expected draft"
assert B[3]["from"] == ["Here I Am To Worship 1.pro", "Light of the world.pro"] and B[7]["from"] == ["Lord, I just wanna thank You.pro"]
assert B[23]["from"] == ["_ May our home be with dancing.pro"]
MERGED = [3]
# "Oil on my head" (two copies, far away A to Z) is the vamp of "Lord, I just wanna thank You": one song (Eben's "Oil on My Head")
OIL = ["Oil on my head (oil on my head 1.pro", "Oil on my head (oil on my head.pro"]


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
    s["from"] = s["from"] + [f for f in extra if f not in s["from"]]
    if changes is not None:
        s["changes"] = ([f"{len(s['from'])} copies made into one."] if len(s["from"]) > 1 else []) + changes
    if check is not None:
        s["check"] = check
    if added:
        s["added_words"] = added
    return s


ONLY = "Your copy has only these lines. Is the rest of the song missing?"

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "Lift Up Jesus, He Is King of Kings",
     [P("Chorus", "Lift up Jesus, He is King of kings\nLift up Jesus, He is Lord of lords",
        "Lift up Jesus, He is King of kings\nKing of kings and Lord of lords")],
     None,
     changes=["Normal capitals (\"King of kings\", \"Lord of lords\")."],
     check=["Your copy has only these two slides. Is the rest of the song missing?"])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Lift Your Hands There (Glory to God in the Highest)",
     [P("Intro", "Lift your hands there\nGlory to God in the highest"),
      P("Chorus", "Glory to God in the highest\nGlory to God in the highest"),
      P("Chorus 2", "Hallelujah, hallelujah\nGlory to God in the highest", "Glory to God in the highest\nHallelujah, hallelujah"),
      P("Vamp", "Hallelujah, hallelujah\nGlory to God in the highest", "Hallelujah",
        "You are the light in the darkness\nYou are the light in the darkness",
        "Hallelujah, speak hallelujah\nYou are the light in the darkness",
        "You are the light in the darkness\nHallelujah, sing hallelujah", "You are the light in the darkness\nHallelujah",
        "He's the fourth man in the fire\nYou're the fourth man in the fire", "You are the fourth man in the fire\nHallelujah, hallelujah",
        "You are the Lion of Judah\nYou are the Lion of Judah", "Hallelujah, sing hallelujah\nYou are the Lion of Judah", "Hallelujah",
        "You will never, ever fail me\nYou will never, ever fail me", "Hallelujah, hallelujah\nYou will never, ever fail me",
        "Your mercy is forever\nYour mercy is forever", "Hallelujah\nYour mercy is forever")],
     ["Intro", "Chorus", "Chorus", "Chorus 2", "Chorus", "Vamp"],
     added=["the", "speak"],
     changes=["Your copy had one part: named Intro, Chorus, Chorus 2 and Vamp, and the sung order saved as the song order.",
              "Two words were typed with look-alike letters from another alphabet (\"the\", \"speak\"): typed normally.",
              "\"in the Highest\" written \"in the highest\"."],
     check=["The part names (Intro, Chorus, Chorus 2, Vamp) are my reading of your copy, which had one part.",
            "One slide sings \"Hallelujah, speak hallelujah\" where the others have \"sing hallelujah\". Kept as typed: is it \"sing\"?",
            "No writer could be confirmed online, so the title is the first line (with its hook)."])

# 2 (+3) ------------------------------------------------------------------------------------------------------
song(2, "Here I Am to Worship (Light of the World)",
     [P("Verse 1", "Light of the world\nYou stepped down into darkness", "Opened my eyes, let me see\nBeauty that made this heart adore You",
        "Hope of a life spent with You"),
      P("Chorus", "So here I am to worship\nHere I am to bow down",
        "Here I am to say that You're my God\nYou're altogether lovely, altogether worthy", "Altogether wonderful to me!"),
      P("Verse 2", "King of all days\nOh so highly exalted", "Glorious in Heaven above\nHumbly You came to the earth You created",
        "All for love's sake became poor"),
      P("Bridge", "I'll never know how much it cost\nTo see my sin upon that cross")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Bridge", "Chorus"],
     details={"author": "Tim Hughes", "publisher": "Thankyou Music", "year": "2000", "number": "3266032"},
     merge=[3],
     changes=["Made from \"HERE I AM TO WORSHIP 2\", the most careful copy; the order it is sung in saved as the song order.",
              "Title and writer from hymnary.org and SongSelect (\"Here I Am to Worship\", Tim Hughes, CCLI 3266032); the church's first line "
              "\"Light of the world\" in brackets so either is found.",
              "\"So, here I am\" written \"So here I am\" (as in the other copy); the \"!\" after \"You're my God\" and \"that cross\" taken out "
              "(only one copy has them)."],
     check=["The copy \"Here I Am To Worship 1\" has different words in places (\"Open my eyes\", \"Beauty that makes this heart adore Thee\", "
            "\"To seal my sins upon the cross\"). I used the other copies' words (\"Opened\", \"made ... adore You\", \"To see my sin upon that cross\").",
            "The copy \"Light of the world\" (LAPTOP) sings the Bridge 4 times and the Chorus twice at the end. I used the order of "
            "\"HERE I AM TO WORSHIP 2\" (Bridge twice, Chorus once)."])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "Lion of Judah, the Mighty Healer",
     [P("Chorus", "Lion of Judah\nThe mighty Healer", "He's here in our praise\nThe Rose of Sharon", "Mighty in battle\nHe's here in our praise",
        "Halle, halle, halle, hallelujah\nThe Lord is in this place")],
     None,
     changes=["The last two one-line slides put together on one slide."],
     check=[ONLY, "No writer could be confirmed online, so the title is the first line."])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Lion of Judah Is Here in Our Midst",
     [P("Chorus", "Lion of Judah is here in our midst\nHallelujah")],
     None,
     changes=["The trailing dots taken out."],
     check=["Your copy has only this one slide. Is the rest of the song missing, or is it part of \"Lion of Judah, the Mighty Healer\"?"])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "Lord, How Are They Increased That Trouble Me",
     [P("Verse 1", "Lord, how are they increased that trouble me\nMany are they that rise up against me",
        "Many there be which say of my soul\nThere is no help for him in God"),
      P("Chorus", "But Thou, O Lord, art a shield for me\nMy glory, You lift my head",
        "But Thou, O Lord, art a shield for me\nMy glory, the lifter up of my head"),
      P("Verse 2", "I cried to the Lord with my voice\nAnd He heard me out of His holy hill",
        "I'd laid me down and I slept\nI awaked, for the Lord sustained me"),
      P("Bridge", "I will not be afraid of ten thousands of people\nThat set themselves against me roundabout",
        "God is not giving you the spirit of fear\n(I will not) but power (be afraid of) love",
        "And a sound (ten) mind (thousands of people)\n(That set themselves against me roundabout)"),
      P("Tag", "Oh, oh-oh-oh, oh-oh-oh-oh, oh\nMy glory, yeah",
        "(My glory, You lift my head)\nCan I get a witness that knows that He is your shield",
        "But Thou, O Lord, art a shield for me\nMy glory, the lifter up of my head"),
      P("Vamp", "Thank You for lifting\n(Thank You for lifting) thank You for lifting, my head",
        "(Thank You for lifting my head) when I cried\n(Thank You for lifting) when I prayed",
        "(Thank You for lifting) didn't understand\n(Thank You for lifting), You lifted, (my head)")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Tag", "Vamp"],
     changes=["Your copy had one part: named Verse 1, Chorus, Verse 2, Bridge, Tag and Vamp; the chorus, sung twice, written once and the "
              "sung order saved as the song order.",
              "The old part name \"That set themselves against me roundabout\" is the line after \"I will not be afraid of ten thousands of "
              "people\" (Psalm 3:6), so it is on that slide, not in the notes.",
              "\"But Thou o Lord\" written \"But Thou, O Lord,\"; \"His Holy Hill\" written \"His holy hill\"; \"MY HEAD\" written \"my head\"; "
              "a missing \"(\" put back before \"Thank You for lifting) didn't understand\"."],
     check=["The part names (Verse 1, Chorus, Verse 2, Bridge, Tag, Vamp) are my reading of your copy, which had one part.",
            "The first chorus has \"You're my glory, the lifter up of my head\" once; the other two times it is \"My glory, the lifter up of "
            "my head\". I used \"My glory...\" for the chorus.",
            "The words in brackets are the singers' answers to the leader's lines (\"God is not giving you the spirit of fear\", \"Thank You for "
            "lifting\"). They stay on the slides as in your copy: tell me if the leader's lines should go in the notes instead.",
            "No writer could be confirmed online (the words are Psalm 3), so the title is the first line."])

# 7 (+ the two "Oil on my head" copies) -----------------------------------------------------------------------
song(7, "Oil on My Head (Lord, I Just Wanna Thank You)",
     [P("Verse 1", "Lord, I just wanna thank You\nOoh eeh", "How could I ever repay You\nJesus, You've taken the pains away from me",
        "And You have given me victory, eh", "Everywhere I go, blessings follow\nFollow, follow, follow",
        "Everything I do, favour follow am o", "Kings are coming to my rising\nI'm going higher by the grace of God"),
      P("Chorus", "Oil on my head\nOil on my head", "Increase in my hands\nIncrease in my hands", "Speed on my feet\nSpeed on my feet",
        "Everywhere I go\nEverywhere I go", notes=["Sung 2 times", "Sung 2 times", "Sung 2 times", "Sung 2 times"])],
     None,
     details={"artist": "Eben"},
     extra=OIL,
     changes=["\"Oil on my head\" (two copies, filed under O) is the chorus of this song: made one song with them, so the library has it once "
              "and the title finds it either way.",
              "Each chorus slide, typed twice in your copy, written once with \"Sung 2 times\" in the notes.",
              "\"Everywhere I go, blessings follow / Follow, follow, follow\" put on one slide (it was split across two).",
              "Title and artist from lyrics pages (\"Oil on My Head\", Eben)."],
     check=["The two \"Oil on my head\" copies write the response in brackets (\"Oil on my head (oil on my head)\"). I used the two plain lines "
            "of \"Lord, I just wanna thank You\". Tell me if you want the response lines on the screens."])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "Lord, I Lift Your Name on High",
     details={"author": "Rick Founds", "year": "1989", "number": "117947"},
     changes=["Made from the copy with the Chorus part name; full stops and semicolons at line ends taken out.",
              "Writer, year and CCLI number from hymnary.org (Rick Founds, 1989, CCLI 117947)."],
     check=[])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "Lord, I Will Worship You",
     [P("Verse 1", "Lord I will worship You and give praise unto Your name\nI'll offer up a sacrifice of praise",
        "Humbly kneel before Your throne\nI worship, I adore", "Lamb of God, be glorified"),
      P("Chorus", "You're so holy\nThe Lamb who was once slain", "All creations magnifies Your name\nHumbly kneel before Your throne",
        "I worship, I adore\nLamb of God, be glorified"),
      P("Bridge", "I will worship You in spirit\nI will worship You in truth", "Lamb of God, I worship You\nBe exalted in this place",
        "As we stand in awe and worship\nLamb of God, be glorified")],
     None,
     changes=["Your copy had one part: named Verse 1, Chorus and Bridge.",
              "\"You\" and \"Your\" with capitals for the Lord; extra spaces taken out."],
     check=["The part names (Verse 1, Chorus, Bridge) are my reading of your copy, which had one part.",
            "\"All creations magnifies Your name\" kept as typed. Should it be \"All creation magnifies Your name\"?",
            "No writer could be confirmed online, so the title is the first line."])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "God Is Good, He Has Done Me Well",
     [P("Chorus", "God is good\nHe has done me well", "Oh my soul\nRise up and praise the Lord")],
     ["Chorus", "Chorus"],
     changes=["Both copies sing it twice: written once, and the order saved as the song order."],
     check=["One copy's first slide begins \"Lord is good\". I used \"God is good\" (both copies have it).", ONLY])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Lord Jehovah, We Give You Praise",
     [P("Verse 1", "Lord Jehovah, we give You praise\nYou are wonderful in all Your ways",
        "Jehovah Rapha, You are my healer\nJehovah Jireh, my provider", "You are God in all circumstance\nYou are God in every respect",
        "You are God deserving of praise", "We love You God\nWe love You"),
      P("Verse 2", "Nara ekele (Receive my thanks)\nNara otuto (Receive my worship)",
        "Onye dika Gi (Who is like You)\nChi ka dibia (God greater than all healers)", "Eze ndi eze (King of kings)"),
      P("Chorus", "Mma mma (Praise Him)\nMma mma (Praise Him)", "Mma mma e (Praise Him)\nMma mma (Praise Him)",
        "Nara otuto nwoke oma (Receive my worship great God)\nNara ekele nwoke oma (Receive my praise great God)",
        notes=["Sung 2 times"]),
      P("Bridge", "Yeah yeah\nYou are my glory, the lifter of my head", "You are my God, You're my strong tower",
        "The righteous run into You\nLord they are safe", "I honor You\nI worship You"),
      P("Vamp", "Mma mma imela (You've been so good)\nMma mma imela (You've been so good)", notes=["Sung 2 times"]),
      P("Tag", "Hey hey hey"),
      P("Verse 3", "Be exalted O God\nBe exalted O God", "Be ye magnified\nWe love You Jesus", "We love You God\nIn every circumstance",
        "You remain faithful\nYou are good", "Lord You are kind"),
      P("Outro", "Yeah yeah yeah yeah yeah yeah yeah")],
     ["Verse 1", "Verse 2", "Chorus", "Bridge", "Vamp", "Tag", "Verse 3", "Vamp", "Outro"],
     changes=["Your copy had one part: named Verse 1, Verse 2, Chorus, Bridge, Vamp, Tag, Verse 3 and Outro, and the sung order saved as the "
              "song order (the \"Mma mma imela\" vamp comes twice).",
              "Slides that ended in the middle of a phrase (\"We love you God / We love you\", \"The righteous run into you / Lord they are "
              "safe\") put back together; each Igbo line keeps its English meaning on the same slide.",
              "\"You\" and \"Your\" with capitals for the Lord; \"Jehovah Rapha\", \"Jehovah Jireh\", \"O God\" with capitals."],
     check=["The part names (Verse 1, Verse 2, Chorus, Bridge, Vamp, Tag, Verse 3, Outro) are my reading of your copy, which had one part.",
            "The \"Mma mma imela\" line is sung 4 times the first time and 3 times the second time in your copy. The Vamp slide (2 lines, "
            "sung 2 times) is used both times.",
            "No writer could be confirmed online, so the title is the first line."])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Lord, You Are Good, Lord, You Are Kind",
     [P("Chorus", "Lord, You are good\nLord, You are kind", "Everyday\nI'm here to worship Your name", "Oh oh oh\nI'm here to worship Your name")],
     None,
     changes=["The one-line slides put together; \"You\" and \"Your\" with capitals for the Lord."],
     check=[ONLY])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "More Precious Than Silver (Lord, You Are More Precious)",
     [P("Chorus", "Lord, You are more precious than silver\nLord, You are more costly than gold",
        "Lord, You are more beautiful than diamonds\nThere is nothing I desire compares with You"),
      P("Verse 1", "And who can weigh the value of knowing You?\nWho can judge the worth of who You are?",
        "Who can count the blessings of loving You?\nWho can say just how great You are?"),
      P("Tag", "There is nothing I desire compares with You\nNothing I desire")],
     None,
     details={"author": "Lynn DeShazo", "publisher": "Integrity's Hosanna! Music", "year": "1982", "number": "11335"},
     changes=["Your copy had one part: named Chorus, Verse 1 and Tag.",
              "\"there nothing I desire compares with You\" (a word missing) written \"There is nothing I desire...\", as on your copy's "
              "later slide.",
              "Title, writer and CCLI number from hymnary.org (\"More Precious Than Silver\", Lynn DeShazo, 1982, CCLI 11335); the church's "
              "first words in brackets so either is found."],
     check=["Your copy sings \"There is nothing I desire compares with You\". Published copies have \"And nothing I desire compares with "
            "You\". Kept as your copy: tell me if it should change."])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "Lord, You're Worthy (Hallelu)",
     check=[ONLY, "No writer could be confirmed online, so the title is the first line."],
     changes=[])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "Luwe Luwe Luwe (Praise Him)",
     [P("Chorus", "Luwe luwe luwe\n(Praise Him)")],
     None,
     changes=["The number in front of the old file name (\"12.\") taken out; extra spaces in the brackets taken out."],
     check=["Your copy has only this one slide. Is the rest of the song missing?"])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "Ma Joba Lo Oluwa",
     changes=["The comma at the end of the first line taken out."],
     check=[ONLY, "Your copy has no English meanings for these lines. Please give them if they should be on the screens."])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "Madunilee Nasi (Everybody Testify)",
     [P("Chorus", "Madunilee Nasi (Everybody testify)", "Ebu bee Jehovah Marama\n(You are good Jehovah, You are good)", notes=["", "Sung 2 times"]),
      P("Verse 1", "God Immortal, God Invisible\nThe beginning, You are the very end",
        "Jehovah Jireh, my provider\nJehovah Rapha, You're my healer")],
     None,
     added=["are"],
     changes=["Your copy had one part: named Chorus and Verse 1.",
              "\"(You a\" / \"re good Jehovah...\" was one word broken over two lines: written \"(You are good Jehovah, You are good)\"; "
              "\"(x2)\" moved to the notes.",
              "The dashes in \"Jehovah Jireh – My provider\" written as commas."],
     check=["The part names (Chorus, Verse 1) are my reading of your copy. Your copy has only these lines."])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "Magnify the Lord with Me",
     [P("Chorus", "Magnify the Lord with me\nLet us exalt His name together", "Come on, magnify the Lord with me\nLet us exalt His name together",
        "King of all kings, Lord of all lords"),
      P("Bridge", "Magnify Him, magnify Him, magnify Him\nMagnify Him, magnify Him, magnify Christ the Lord",
        "Hallelujah, hallelujah, hallelujah"),
      P("Vamp", "We bow before the throne of grace\nBefore the throne of grace", "Before the throne of grace\nWe bow before the throne of grace",
        "Before the throne of grace\nBefore the throne of grace"),
      P("Vamp 2", "Praise to the Lion and the Lamb\nThe Lion and the Lamb", "The Lion and the Lamb\nPraise to the Lion and the Lamb",
        "The Lion and the Lamb\nThe Lion and the Lamb"),
      P("Vamp 3", "We bring the sacrifice of praise\nThe sacrifice of praise", "The sacrifice of praise\nWe bring the sacrifice of praise",
        "The sacrifice of praise\nThe sacrifice of praise"),
      P("Outro", "Praise to the One who never dies\nThe One who never dies", "We bring the sacrifice of praise\nThe sacrifice of praise",
        "I bring the sacrifice, I bring the sacrifice of praise\nThe sacrifice of praise")],
     None,
     changes=["Your copy had one part: named Chorus, Bridge, Vamp, Vamp 2, Vamp 3 and Outro.",
              "\"Halleluyah, Hallelujah, Halleluyah\" written \"Hallelujah\" all three times; \"His\" and \"the One\" with capitals for the Lord."],
     check=["The part names (Chorus, Bridge, Vamp, Vamp 2, Vamp 3, Outro) are my reading of your copy, which had one part.",
            "No writer could be confirmed online (several songs begin with these words from Psalm 34), so the title is the first line."])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "Majesty (Worship His Majesty)",
     [P("Chorus", "Majesty, worship His majesty\nUnto Jesus be all glory, honor and praise!",
        "Majesty, kingdom authority\nFlow from His throne unto His own\nHis anthem raise!",
        "So exalt, lift up on high the name of Jesus!\nMagnify, come glorify Christ Jesus the King",
        "Majesty, worship His majesty\nJesus who died, now glorified, King of all kings!")],
     ["Chorus", "Chorus"],
     details={"author": "Jack W. Hayford", "year": "1981"},
     changes=["Both copies have the song twice (the second time named \"Verse 2\"): written once, and the order saved as the song order.",
              "\"His anthem raise!\" put on the slide it finishes (it was alone on a slide).",
              "Normal capitals (\"His majesty\", \"kingdom authority\", \"the name of Jesus\"); full stops and semicolons at line ends taken out.",
              "Title, writer and year from hymnary.org (\"Majesty\", Jack W. Hayford, 1981)."],
     check=[])

# 20 ----------------------------------------------------------------------------------------------------------
song(20, "Marvelous God",
     [P("Chorus", "Marvelous God\nThou alone art worthy to be praised\nYou're the melody in my heart today")],
     None,
     changes=["The two slides put on one (the last line finishes the first)."],
     check=[ONLY])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "Mary, Did You Know",
     [P("Verse 1", "Mary, did you know that your baby boy\nWould one day walk on water?",
        "Mary, did you know that your baby boy\nWould save our sons and daughters?",
        "Did you know that your baby boy\nHas come to make you new?", "This Child that you delivered\nWill soon deliver you"),
      P("Verse 2", "Mary, did you know that your baby boy\nWill give sight to a blind man?",
        "Mary, did you know that your baby boy\nWill calm the storm with His hand?",
        "Did you know that your baby boy\nHas walked where angels trod?", "When you kiss your little baby\nYou kiss the face of God"),
      P("Chorus", "Mary, did you know?\nMary, did you know?"),
      P("Bridge", "The blind will see, the deaf will hear\nThe dead will live again",
        "The lame will leap, the dumb will speak\nThe praises of the Lamb"),
      P("Verse 3", "Mary, did you know that your baby boy\nIs Lord of all creation?",
        "Mary, did you know that your baby boy\nWould one day rule the nations?",
        "Did you know that your baby boy\nIs heaven's perfect Lamb?", "That sleeping Child you're holding\nIs the great I Am"),
      P("Outro", "Mary, did you know?\nMary, did you know? Oh")],
     None,
     details={"author": "Mark Lowry, Buddy Greene", "year": "1991", "number": "839225"},
     changes=["Made from \"Mary, Did You Know_\", which has two full lines on each slide; named Verse 1, Verse 2, Chorus, Bridge, Verse 3 "
              "and Outro.",
              "\"His hand\" and \"Child\" with capitals for Jesus; \"the great, I Am\" written \"the great I Am\".",
              "The \"?\" left out of the title (Windows cannot use it in a file name).",
              "Writers and CCLI number from Wikipedia and PraiseCharts (Mark Lowry, Buddy Greene, 1991, CCLI 839225)."],
     check=["Your two copies differ in a few words. I used \"Mary, Did You Know_\": \"sight to a blind man\" (other: \"the blind man\"), "
            "\"calm the storm\" (\"a storm\"), \"When you kiss your little baby, You kiss the face of God\" (\"And when you kiss... You've "
            "kissed\"), \"Is Lord of all creation\" (\"Is the Lord\"), \"Would one day rule\" (\"Will\"), \"Is heaven's perfect Lamb\" "
            "(\"Was\"). Tell me which your singers use."])

# 22 ----------------------------------------------------------------------------------------------------------
song(22, "May I Never Lose My Song",
     [P("Chorus", "May I never lose my song\nMay I never lose my chant", "You are worthy of my worship\nWorthy of my praise"),
      P("Tag", "Hallelujah\nYou are worthy of my worship\nWorthy of my praise")],
     None,
     added=["Hallelujah"],
     changes=["\"HALLLELUJAH\" (a typing slip) written \"Hallelujah\" and put on the slide it leads into.",
              "Named Chorus and Tag."],
     check=[ONLY, "No writer could be confirmed online, so the title is the first line."])

# 23 ----------------------------------------------------------------------------------------------------------
song(23, "Hear Our Praises (May Our Homes Be Filled with Dancing)",
     [P("Chorus", "May our homes be filled with dancing\nMay our streets be filled with joy",
        "May injustice bow to Jesus\nAs the people turn to pray", "From the mountains to the valleys\nHear our praises rise to You",
        "From the heavens to the nations\nHear our singing fill the air")],
     None,
     details={"author": "Reuben Morgan", "publisher": "Hillsong Publishing", "year": "1998"},
     changes=["Your copy's first two slides (\"May our home be with dancing...\", \"From the heavens to the nation, may our praises rise to "
              "you\") are a shorter typing of the chorus that follows: left out.",
              "\"(from the heavens)\" at the end of a line was a cue for the next line: taken out.",
              "Title and writer from hymnary.org (\"Hear Our Praises\", Reuben Morgan, 1998); the church's first words in brackets."],
     check=["Your copy has only the chorus (\"May our homes be filled with dancing...\"). Is the verse missing?",
            "The left-out first slides sing \"may our praises rise to you\" where the chorus has \"Hear our praises rise to You\". I used the "
            "chorus words."])

# the merged songs leave this batch
for k in sorted(MERGED, reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("’", "'").replace("⁠", "").replace("‎", "")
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
json.dump(B, open(os.path.join(HERE, "batch-21.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs (1 merged into another; the two \"Oil on my head\" copies joined song 7)")
