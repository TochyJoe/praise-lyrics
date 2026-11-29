"""The hand corrections for batch 37 (the 13 MEDLEYS), applied on top of draft.py's automatic draft
(python draft.py 37 --medleys --size 13; saved as batch-37-draft.json).
Medley rules (HOW-TO-CONTINUE.md, "After the last batch", step 1): cleaned like songs; title "Medley - First Song,
Second Song, Third Song and more" (":" cannot be in a file name, so " - " is used instead of ":"); standard part names;
"Song: <its title>" in the notes of the first slide of each song in the medley. A medley that is really one song becomes
a normal song; a medley file that is really a (fuller) copy of a song already built is left out with a question.
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied.
Run: python patch_batch37.py  -> reads batch-37-draft.json and rewrites batch-37.json and batch-37-left-out.json, so it can
be re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

B = json.load(open(os.path.join(HERE, "batch-37-draft.json"), encoding="utf-8"))
assert len(B) == 13 and B[0]["from"] == ["Aay aay, aay, aay.pro"] and \
    B[12]["from"] == ["E get one time oh, for my life oh eh.pro"], "batch-37-draft.json is not the expected draft"
assert B[10]["from"][0].startswith("SECOND MEDLEY") and B[11]["from"] == ["We give You all the glory 1.pro"]
assert B[6]["from"] == ["I've got my mind made up and I.pro"] and B[7]["from"] == ["Jesu Afayo _ Ore Oluwa.pro"]

MERGED = [11]
LEFT = {
    0: "a fuller copy of \"Now Unto the Lamb Upon the Throne\" (batch 5): one song, not a medley; it adds a verse "
       "(\"Now unto the Lamb upon the throne ... over the nations of the earth\"); not copied twice; waiting for the user "
       "(REVIEW.md, batch 37: now-unto-the-lamb-full)",
    8: "a much fuller copy of \"E Get One Time Oh, for My Life\" (batch 5): one song, not a medley; not copied twice; "
       "waiting for the user (REVIEW.md, batch 37: e-get-one-time-full)",
    12: "a much fuller copy of \"E Get One Time Oh, for My Life\" (batch 5): one song, not a medley; not copied twice; "
        "waiting for the user (REVIEW.md, batch 37: e-get-one-time-full)",
}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = [
    "[now-unto-the-lamb-full] \"Aay aay, aay, aay.pro\" (in the medleys) is one song: a copy of \"Now Unto the Lamb Upon the "
    "Throne\" (batch 5) with one more verse that the batch-5 song does not have (\"Now unto the Lamb upon the throne, we raise a "
    "sound, over the nations of the earth\"). I did not make it twice and did not change the batch-5 file. Tell me if I should "
    "add this verse to \"Now Unto the Lamb Upon the Throne\" (it would replace that file, keeping its place in the library).",
    "[e-get-one-time-full] \"My God e good oh.pro\" and \"E get one time oh, for my life oh eh.pro\" (in the medleys) are one "
    "song: much fuller copies of \"E Get One Time Oh, for My Life\" (batch 5). They add the \"You come dey celebrate, you come "
    "dey jubilate\" chorus, a second verse (\"When I dey sick o, e heal my body...\"), a bridge, the \"Luwe luwe\" vamp and an "
    "outro, with the sung order. I did not make it twice and did not change the batch-5 file. Tell me if I should rebuild "
    "\"E Get One Time Oh, for My Life\" from these copies (it would replace that file, keeping its place in the library).",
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


MEDLEY = ("Medley: the title is written \"Medley - ...\" because \":\" cannot be in a file name (it would become \"-\"); "
          "the songs' titles are the library's titles (without their bracketed meanings, to keep the name short) or the "
          "song's first words; \"Song: <title>\" is in the notes of the first slide of each song.")
NOMEAN = "Your copy has no English meanings for these lines. Please give them if they should be on the screens."

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Medley - Gbogbo Ogo, Loye O O, Eni Oluwa Se L'ore Da Ko Na'wo Soke, Modupe",
     [P("Chorus", "Gbogbo ogo, Loye o o\n(You deserve all the glory)", "Jesu Oba Awon Oba\n(Jesus the King of Kings)",
        "Talo dabi Olorun agbaye, agbaye\n(Who is like the God of all the earth?)",
        "Gbogbo aye n gbosuba fun o\n(The whole earth bows unto You)",
        notes=["Song: Gbogbo Ogo, Loye O O (You Deserve All the Glory)"]),
      P("Chorus 2", "Eni Oluwa se lore da ko n'owo soke\nOse mi oo, Ose mi o",
        notes=["Song: Eni Oluwa Se L'ore Da Ko Na'wo Soke"]),
      P("Verse 1", "Modupe lowo Jesu Olugbala\nHalleluyah mo wa dupe",
        "Eniyan lo kole alaja mefa o jade laye\nModupe lowo Jesu Olugbala"),
      P("Verse 2", "I am he who the Lord has blessed\nYes, I am the one the Lord has helped", "Ose mi oo, Ose mi o",
        "I can remember how He saved me from evil\nIn place of trouble, He gave me double", "Ose mi oo, Ose mi o",
        "For the indefinable love You showed\nAnd the inexhaustible peace You gave me", "Ose mi oo, Ose mi o",
        "Aanu ni mo ri gba\nIku o wa mi dele, arun o ba mi wole", "Aisan o ba mi s'aye o\nOse mi oo, Ose mi o",
        notes=["Call (leader); before this the leader sings Chorus 2 as the call and all answer", "Response (all)", "Call (leader)",
               "Response (all)", "Call (leader)", "Response (all)", "Call (leader)",
               "Call (leader) on the first line; Response (all) on the second"]),
      P("Bridge", "So, I'm here today simply by grace\nThat constantly saves me from shame",
        "Emi t'oye a ta kafi ra atupa\n(I'm worth being sold to buy a lamp)",
        "Modi imole nla, aye mi di Are, Ara-nla\n(I became a great light, my life became a great wonder)"),
      P("Chorus 3", "For my birthday\nModupe", "For my wedding day\nModupe", "For my pretty wife\nModupe",
        "And my lovely children\nModupe", "For my salvation\nModupe", "My healing and deliverance\nModupe",
        "Mo njola Oluwa\nModupe",
        notes=["Song: Modupe (For My Birthday)", "", "", "", "", "", "Sung 2 times"])],
     ["Chorus", "Chorus 2", "Chorus 2", "Verse 1", "Chorus 2", "Verse 2", "Verse 1", "Bridge", "Chorus 3"],
     changes=[MEDLEY,
              "Three songs: \"Gbogbo Ogo, Loye O O\" (batch 7), \"Eni Oluwa Se L'ore Da Ko Na'wo Soke\" (batch 6) and a "
              "\"Modupe\" thanksgiving song (\"For my birthday, Modupe\"); this copy's words kept (its spellings \"lore\", "
              "\"n'owo\", \"Modupe lowo\").",
              "The chat time stamps and sender name pasted into two slides, and the title slide \"ENI OLUWA SE LORE DA\", taken "
              "off the slides; the first line \"Gbogbo ogo, Loye o o\" kept.",
              "The singer labels (Call:, Response:) moved to the notes; \"/2x\" taken off the last slide (\"Sung 2 times\" in "
              "the notes); the English meanings that were part names put on their slides.",
              "Each part written once and the sung order of the copy saved; normal capitals (\"For my birthday\", \"I am he "
              "who the Lord has blessed\", \"You\" with a capital for the Lord)."],
     check=["I made the lines from \"So, I'm here today simply by grace\" to \"Modi imole nla\" a Bridge between the Eni "
            "Oluwa song and the Modupe song. Do they belong to one of the songs?",
            "What is the real title of the \"For my birthday, Modupe\" song? I called it \"Modupe (For My Birthday)\".",
            "\"Mo njola Oluwa\" is as typed. Is the spelling right?",
            "The Eni Oluwa and Modupe lines have no English meanings here (batch 6's \"Eni Oluwa\" song has some). Please give "
            "them if they should be on the screens."])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "Medley - Chukwu Kere Igwe Na Uwa, Okwa Gi Lori Ihe Biara Ilo M",
     [P("Chorus", "Chukwu kere igwe na uwa\n(God, Creator of heaven and earth)",
        "What You can not do for me does not exist\nAaamen, Hallelujah",
        notes=["Song: Chukwu Kere Igwe Na Uwa (God, Creator of Heaven and Earth)"]),
      P("Chorus 2", "Iloro ihe, ihe loro ihe biara ilom\n(You swallowed what came to swallow me)",
        "Okwa gi loro ihe, ihe loro ihe biara ilom\n(Yes, You swallowed what came to swallow me)",
        notes=["Song: Okwa Gi Lori Ihe Biara Ilo M (You Make Diviners Mad)"]),
      P("Verse 1", "I kwusiri ihe biara ikwusi mo\n(You stopped what came to stop me)",
        "Okwa gi loro ihe, ihe loro ihe biara ilom\n(Yes, You swallowed what came to swallow me)"),
      P("Bridge", "You make diviners mad\nFrustrate the plans of the enemy",
        "Iloro ihe, ihe loro ihe biara ilom\n(You swallowed what came to swallow me)"),
      P("Verse 2", "Onye anyi n'ekwu maka ya bu Eze\n(We speak about the King)",
        "Obara nkiti okwu guru n'onu ya\n(He whose silence is full of words)",
        "Eze ndi eze (King of kings)\nIke na dimkpa (Mighty worrior)",
        "Otu onye anasi unu obiala\n(Onean recognized as many)"),
      P("Verse 3", "You make diviners mad\nYou frustrate the token of the wicked",
        "You're the One that open closed doors\nYou're the One that causes open heavens",
        "Iloro ihe, ihe loro ihe biara ilom\n(You swallowed what came to swallow me)",
        "Iguru ihe biara igbum\n(You killed what came to kill me)",
        "I kwusiri ihe biara ikwusi m\n(You stopped what came to stop me)",
        "Mountain melter\nMountain melter"),
      P("Verse 4", "When the device evil You reveal it to me\nWhat is done in secret You reveal it to me",
        "What is said in secret You reveal it to me\nYou tell me where to start, You tell me what to do"),
      P("Outro", "Iloro ihe, ihe loro ihe biara ilom\n(You swallowed what came to swallow me)", "Iloro ihe\nIloro ihe")],
     ["Chorus", "Chorus", "Chorus", "Chorus 2", "Chorus 2", "Verse 1", "Chorus 2", "Chorus 2", "Chorus 2",
      "Bridge", "Bridge", "Chorus 2", "Chorus 2", "Verse 2", "Verse 3", "Chorus 2", "Bridge", "Bridge", "Bridge",
      "Chorus", "Chorus", "Chorus 2", "Chorus 2", "Verse 4", "Outro"],
     changes=[MEDLEY,
              "Two songs: \"Chukwu Kere Igwe Na Uwa\" (batch 5) and the \"Okwa gi loro ihe\" song (batch 28's \"Okwa Gi Lori Ihe "
              "Biara Ilo M\", which has the \"You make diviners mad\" line too); this copy's words kept (\"loro\").",
              "Phrases split across slides put back together, each part written once; the order follows the copy, shortened "
              "where the copy repeats the same two lines many times (the operator can repeat Chorus 2 as led).",
              "The title slide \"Chukwu kere igwe na uwa\" made the first line of the chorus; \"Aaamen\" and \"Hallelujah\" put "
              "on one line; the meaning \"God, Creator of heaven and earth\" (a part name) is on the slide.",
              "\"N′ekwu\" was typed with a \"′\" for the apostrophe: written \"n'ekwu\" (added_words); normal capitals; "
              "\"You\" with a capital for the Lord."],
     added=["n'ekwu"],
     check=["Batch 5's \"Chukwu Kere Igwe Na Uwa\" already has the \"Iloro ihe\" lines as its Verse 1, and batch 28's \"Okwa Gi "
            "Lori Ihe Biara Ilo M\" is the same \"Okwa gi\" song. Here they are a medley of the two. Is that right?",
            "Is \"Onye anyi n'ekwu maka ya bu Eze\" (Verse 2) a third song? Which one?",
            "Kept as typed; please check: \"Mighty worrior\" (warrior?), \"Onean recognized as many\", \"You frustrate the token "
            "of the wicked\", \"When the device evil You reveal it to me\" (\"When the devil devises evil\"?).",
            "The order is shortened from your copy. Please check it against how the band sings it."])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "Medley - Come On Everybody, Ka Anyi Si Ya Mma Mma",
     [P("Verse 1", "Come on everybody\nCome let's praise the Lord", "For all the things He has done for us",
        notes=["Song: Come On Everybody"]),
      P("Chorus", "Ka anyi kelee ya (Come let us praise Him)\nKa anyi kelee nu ya (Come let us praise Him now)",
        "Maka ihe oma (For all the good)\nIhe ahu nke omere (The good things He has done)"),
      P("Chorus 2", "Ka anyi si ya mma mma (Let us give Him the praise)\nMma mma (Praise Him)",
        "Mma mma imela (Giving Him all the praise)",
        notes=["Song: Ka Anyi Si Ya Mma Mma (Let Us Give Him the Praise)"]),
      P("Verse 2", "Si ya mma mma (Give Him the praise)",
        "Almighty God in heaven I lift my voice to praise You\nFor all that You have done for me I just wanna testify",
        "Many are the afflictions of the righteous\nBut You promised to deliver",
        "Even if he falls down a seven times he shall rise again\nFor the Lord He inhabits the praise that we bring",
        "So let us bring praises to our King")],
     ["Verse 1", "Chorus", "Chorus", "Chorus 2", "Chorus 2", "Verse 2", "Verse 1", "Chorus", "Chorus 2"],
     changes=[MEDLEY,
              "Two songs: \"Come On Everybody\" (batch 5) and \"Ka Anyi Si Ya Mma Mma\" (batch 19); the \"Almighty God in "
              "heaven\" lines are with \"Si ya mma mma\" in another copy too (\"Almighty God in heaven I lift\"), so they are the "
              "second song's Verse 2.",
              "One-line slides made into 2-line slides; each part written once and the sung order of the copy saved (the copy "
              "ends after the first slide of Chorus 2); \"He\", \"Him\", \"You\" and \"King\" with a capital for the Lord."],
     check=["The \"Almighty God in heaven I lift my voice\" lines: are they part of \"Ka Anyi Si Ya Mma Mma\", or a verse of "
            "\"Come On Everybody\" (they lead back into it)?"])

# 4 -----------------------------------------------------------------------------------------------------------
ADLIB1 = ("Ad-libs in your copy (spoken or sung by the leader over Verse 1): Ayy; Haha; Hey; Haha-haha, hey; Call His name, "
          "The Lord of Host; You are; You are the King; Yahweh; As the minstrel begins to play; Open your mouth and blast in tongues; Tell cancer; Tell your "
          "enemies; When you have a Goliath; Lock yourself in your room, and say, The Lord of Host; When you hear the trumpet, "
          "shout!; One more time")
song(4, "Yahweh Sabaoth (This Is How We Fight Our Battles)",
     [P("Intro", "This is how we fight our battles\nThis is how we win our battles", notes=["Ad-lib: Haha-ha"]),
      P("Vamp", "Tidi-didi-didi-di\nTidi-dii-didi-dii, dii-dii-dii",
        "Tidi-dii-didi-di (Tidi-didi-didi-di)\nTidi-dii-didi-dii, dii-dii-dii",
        "Tidi-dii-didi-dii (Tada-dah-dada-dada)\nTidi-dii-didi-dii, dii-dii-dii",
        "Tidi-dii-didi-di (Tidi-didi-didi-di)\nTada-dah, dah-dah, dah-dah-dah (Tadah-dadah)",
        "Tada-dah, dah-dah (Tada-dada-dadah)\nTada-dah, dah-dah, dah-dah-dah", "Tada-dah, dah-dah",
        notes=["", "", "", "", "", "Ad-lib: Listen!"]),
      P("Chorus", "Yahweh Sabaoth, Yahweh Sabaoth\nYahweh Sabaoth, Yahweh Sabaoth",
        notes=["Sung 2 times. Backing in your copy: (Yahweh Sabaoth, ooh); (The Lord of Host, the Mighty One)"]),
      P("Vamp 2", "Tidi-didi-didi-di\nTidi-dii-didi-dii, dii-dii-dii (Tidi-didi)",
        "Tidi-dii-didi-di (Tidi-didi-didi-di)\nTidi-dii-didi-dii, dii-dii-dii (Tidi-didi)",
        "Tidi-dii-didi-di (Hayahah-yaha-yah)\nHayaha-yah-hayah-hayah (Haya-yayah)",
        "Hayaha-yah-yah (Hayahah-hahayah)\nHayaha-yah-hayah-hayah (Yeah-ayy, ayy)", "Hayaha-yah-yah (Yahweh Sabaoth)"),
      P("Verse 1", "The Lord of Host\nThe King of Glory", "Yahweh Sabaoth\nYahweh Sabaoth",
        notes=["Sung 2 times (both slides). " + ADLIB1]),
      P("Instrumental", ""),
      P("Verse 2", "The Lord of Host\nShow forth Your glory", "Yahweh Sabaoth\nYahweh Sabaoth",
        "The Lord of Host\nShine forth Your glory", "Yahweh Sabaoth\nYahweh Sabaoth",
        notes=["Ad-libs in your copy: Show forth; Yahweh", "Ad-libs: If you have conspiracy in your office; Just say, Oh, "
               "Lord of Host", "Ad-libs: Shine forth Your Glory; Yahweh", "Ad-lib: Oh, Lord of Host"]),
      P("Verse 3", "The Lord of Host\nReveal Your glory", "Yahweh Sabaoth\nYahweh Sabaoth",
        "The Lord of Host\nThe King of Glory", "Yahweh Sabaoth\nYahweh Sabaoth",
        notes=["Ad-libs in your copy: Reveal Your Glory; Hey", "Ad-lib: Oh, Lord of Host", "Ad-lib: Oh"])],
     ["Intro", "Vamp", "Chorus", "Vamp 2", "Chorus", "Verse 1", "Chorus", "Verse 1", "Instrumental", "Verse 1", "Verse 1",
      "Instrumental", "Verse 1", "Verse 2", "Verse 3"],
     details={"artist": "Nathaniel Bassey", "year": "2023"},
     changes=["Not a medley: one song (\"Yahweh Sabaoth\" by Nathaniel Bassey, 2023: an EP and a news page) with a long vamp; "
              "made a normal song. Title: \"Yahweh Sabaoth (This Is How We Fight Our Battles)\" so it is found either way.",
              "Two lines pasted from a web page (\"See upcoming pop shows\", \"Get tickets for your favorite artists\"), five "
              "empty slides and the part names typed into slides (\"[Verse 1]\", \"[Instrumental Interlude]\") taken out; one "
              "blank Instrumental slide where the copy marks the instrumental interlude.",
              "Each part written once and the order saved from the copy's part names and repeats; the leader's spoken ad-libs "
              "(in brackets in the copy) moved to the notes; the sung backing echoes of the chants kept on the slides.",
              "\"Refrain\" (twice) named Vamp and Vamp 2; \"glory\" in normal capitals except \"King of Glory\"."],
     check=["Your copy has \"The Lord of Host\" throughout. Should it be \"The Lord of Hosts\"? Kept as typed.",
            "Batch 31 has another copy of this song (\"The King of Glory\" / \"The Lord of Host\"). Kept as separate songs for "
            "now; tell me if one should be left out.",
            "The leader's ad-libs are in the notes, not on the screens. Is that right?"])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Medley - I Wanna Testify, Just Negodu, Odogwu N'agha Dike N'agha",
     [P("Verse 1", "I wanna testify\nMany battles", "Many struggles\nBut God has been there for me",
        "Fighting for me, winning for me\nHe has never lost a fight",
        "The number of my scars\nAre the number of my victories", "That's why my praise\nCan never be the same as yours",
        notes=["Song: I Wanna Testify"]),
      P("Verse 2", "Excuse me\nIf I get undignified", "You don't know\nLike I know what He has done for me"),
      P("Chorus", "I will sing, I will shout\nI will dance", "I will let them know\nI will let them know"),
      P("Tag", "Pam pam pam, pam pam pam\nPam pam pam pam", "I will let them know\nI will let them know"),
      P("Chorus 2", "Abum onye ehh\nOnye kambule",
        "Jesus, iji echere m echiche oma\n(Who are mine Lord that You are mindful of me)",
        "Just negodu\nAs You dey take care of me Daddy ah", "Just negodu\nAs You dey take dey bless me Papa",
        "Onye kambule\nIji echerem echiche oma",
        notes=["Song: Just Negodu", "", "", "", "Meaning (a part name in your copy): Who are mine that You are mindful of me"]),
      P("Verse 3", "I cannot thank You enough oo\nFor all that You have done"),
      P("Chorus 3", "Dike\nDike na agha!", "Odogwu\nOdogwu na agha! (Mighty man in battle)",
        notes=["Song: Odogwu N'agha Dike N'agha (Mighty Man in Battle)"])],
     None,
     changes=[MEDLEY,
              "Three songs: \"I Wanna Testify\" (first words), \"Just Negodu\" (the copy's title slide \"JUST NEGODE\"; the "
              "lines have \"Just negodu\") and the \"Dike na agha, Odogwu na agha\" song (batch 26's \"Odogwu N'agha Dike "
              "N'agha\").",
              "Invisible marks typed before every line, empty lines and slides, and the title slide \"JUST NEGODE\" taken out; "
              "phrases split across slides put back together; commas at line ends taken out; normal capitals (\"I will sing\").",
              "The English meaning that was a part name in the notes."],
     check=["\"JUST NEGODE\" (title slide) and \"Just negodu\" (the lines): which spelling is right? I used \"Just Negodu\".",
            "\"(Who are mine Lord that You are mindful of me)\" is as typed. Should it be \"Who am I, Lord, that You are "
            "mindful of me\"?",
            "Is \"I Wanna Testify\" a song, or the leader's words before the songs? Is \"I cannot thank You enough\" part of "
            "Just Negodu?",
            "Your copy shows no sung order: the parts are in the copy's order."])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "Medley - I've Got My Mind Made Up, Goodbye World, Born Again and more",
     [P("Chorus", "I've got my mind made up and I won't turn back\nBecause I want to see my Jesus someday",
        notes=["Song: I've Got My Mind Made Up (sung between the other songs)"]),
      P("Chorus 2", "Goodbye world\nI stay no longer with you", "Goodbye pleasures of sin\nI stay no longer with you",
        "I've made up my mind to go\nGod's way the rest of my life", notes=["Song: Goodbye World"]),
      P("Chorus 3", "Born, born, born again\nThank God, I'm born again",
        "Born of the water, Spirit and the blood\nThank God, I'm born again",
        notes=["Song: Born Again (Born, Born, Born Again)", "Sung 2 times"]),
      P("Chorus 4", "I am under the rock\nThe rock that's higher than I", "Jehovah hide me\nI am under the rock",
        "Go tell my enemies\nI am under the rock", "Jehovah hide me\nI am under the rock",
        notes=["Song: I Am Under the Rock"]),
      P("Chorus 5", "Jesus' name so sweet\nEmanuel name so sweet", "Every rock, me rock upon Jesus\nJesus' name so sweet",
        notes=["Song: Jesus' Name So Sweet; sung 2 times", "Sung 2 times"]),
      P("Chorus 6", "Oh, I want to see Him, look upon His face\nThere to sing forever of His saving grace",
        "On the streets of glory let me lift my voice\nAll my cares are past, home at last, ever to rejoice",
        notes=["Song: Oh, I Want to See Him (refrain of the hymn by R. H. Cornelius, 1916)"]),
      P("Chorus 7", "Fire, fire, fire\nFire fall on me", "On the day of Pentecost\nThe fire fall on me",
        notes=["Song: Fire Fall on Me", "Sung 2 times"])],
     ["Chorus", "Chorus 2", "Chorus 3", "Chorus", "Chorus", "Chorus 4", "Chorus 5", "Chorus", "Chorus 6", "Chorus",
      "Chorus 7"],
     changes=[MEDLEY,
              "Seven short choruses chained (moved to the medleys in batch 17): \"I've Got My Mind Made Up\" (sung between the "
              "others), \"Goodbye World\", \"Born Again\", \"I Am Under the Rock\", \"Jesus' Name So Sweet\", \"Oh, I Want to "
              "See Him\" and \"Fire Fall on Me\"; their first words are their titles. Seven choruses, so the title ends "
              "\"and more\".",
              "Phrases split across slides put back together; lines typed twice on one slide written once with \"Sung 2 "
              "times\" in the notes; each part written once and the sung order of the copy saved.",
              "\"Oh, I Want to See Him\" is the refrain of R. H. Cornelius's hymn (1916, public domain): checked on "
              "hymnary.org. Three lines match; the last differs (see the check list). Your words kept.",
              "Full stops and commas at line ends taken out; \"Spirit\" with a capital; \"Jesus name\" written \"Jesus' "
              "name\" as in the copy's second line."],
     check=["Hymnals (hymnary.org) sing the last line of \"Oh, I Want to See Him\" as \"Cares all past, home at last, ever to "
            "rejoice\"; your copy has \"All my cares are past, home at last, ever to rejoice\". Kept your words.",
            "\"Every rock, me rock upon Jesus\" and \"Emanuel\" are as typed. Are they right?",
            "Are the song titles right (they are the first words of each chorus)?"])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "Medley - Jesu Afayo, Ore Oluwa",
     [P("Chorus", "Iye iye iye iye, Yesu afayo\nJesus we praise You, Imela we love You",
        notes=["Song: Jesu Afayo (Iye Iye)"]),
      P("Chorus 2", "Ore Oluwa po lori aye mi\nKo se fenu so, ebami gbega", "Ose temi nire Olodumare\nArabata ribiti, aribiti rabata",
        "Oranmo nise ton fayati\nMo gbe oga o", "Mo yin o logo\nMo se twale fun o igwe", "Ko soba bire aseda orun",
        notes=["Song: Ore Oluwa"]),
      P("Vamp", "Everybody dance, everybody sing\nEverybody jump, everybody clap", "Ebami jo, ebami sope o e",
        notes=["", "Sung 2 times"])],
     ["Chorus", "Chorus", "Chorus 2", "Vamp"],
     changes=[MEDLEY,
              "Two songs (moved to the medleys in batch 17): \"Jesu Afayo (Iye Iye)\" (batch 17) and \"Ore Oluwa\" (the file's "
              "name for it).",
              "One long part split into Chorus, Chorus 2 and Vamp; lines that ran across slides put back together; the first "
              "slide, typed twice, written once and the order saved; the last line, typed twice, has \"Sung 2 times\" in the "
              "notes; normal capitals, with commas between the repeated words."],
     check=["Is \"Everybody dance, everybody sing\" the end of \"Ore Oluwa\" or a separate song?",
            "The Yoruba lines are as typed (\"ebami\", \"twale\", \"Ko soba bire aseda orun\"). Is the spelling right?",
            NOMEAN])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "Medley - Only You Can Do, Just Like You Walked the Street of Galilee",
     [P("Chorus", "Only You can do\nWhat no man can do", "Only You can say\nWhat no man can say",
        "Only You can change\nAny situation at all", "Only You are able\nDaddy", "Only You are capable\nJehovah",
        notes=["Song: Only You Can Do (What No Man Can Do)"]),
      P("Tag", "Only You can do\nWhat no man can do", "Jehovah\nJehovah", "Only You\nOnly You", "It's only You\nIt's only You"),
      P("Verse 1", "Just like You walked the street of Galilee\nYou are doing the same today",
        "And like You healed the sick\nAnd You raised the dead", "You are doing the same today\nJesus",
        "Like You said Lazarus\nCome forth, come forth", "You are doing the same today",
        notes=["Song: Just Like You Walked the Street of Galilee (You Are Doing the Same Today)"]),
      P("Chorus 2", "You are doing the same today\nYou are doing the same today", notes=["Sung 2 times"]),
      P("Verse 2", "Oh, God my promoter\nJesus my promoter", "Opening every door now\nFighting all my battle",
        "Healing the broken hearted\nYou are doing the same again"),
      P("Vamp", "Only You can do what no man can do\nOnly You are able", "Only You are able\nOnly You are capable",
        "Capable, capable\nSay You are able", "Only You can do what no man can do\nIs only You",
        "Only You can change any situation at all\nOnly You, only You",
        notes=["Song: Only You Can Do (back to the first song)"]),
      P("Vamp 2", "Unfailing\nUnchanging", "Unfailing\nResurrected Jesus", "Only You can do\nOnly You"),
      P("Bridge", "Jesus, the Son of God\nThe Word of life", "The same today\nSay, He is capable",
        "Jesus, the resurrection\nJesus, and the life", "Jesus, the Son of God\nThe Word of God"),
      P("Outro", "Jesus only You can\nMake the blind to see", "Jesus only You can\nMake the lame to walk again",
        "Jesus only You can\nMake the dead to raise", "Jesus my promoter, Jesus\nJesus")],
     ["Chorus", "Chorus", "Tag", "Verse 1", "Chorus 2", "Chorus 2", "Verse 2", "Vamp", "Vamp 2", "Bridge", "Outro"],
     changes=[MEDLEY,
              "Two songs: \"Only You Can Do\" (its first words) and \"Just Like You Walked the Street of Galilee\" (\"You are "
              "doing the same today\"), then back to the first.",
              "Phrases split across slides put back together; each part written once and the sung order of the copy saved; "
              "the sung sounds and dots at line ends (\"eh\", \"ah\", \"meh\", \"...\") and the \"Eh eh eh eh\" slide taken off; "
              "\"Only you you you you you\" written \"Only You, only You\".",
              "\"You\", \"He\", \"Son\" and \"Word\" with a capital for the Lord."],
     check=["The first time, your copy has \"So so you are capable\"; the second time \"Only you are capable\". I used \"Only "
            "You are capable\". Is that right?",
            "Your copy once has \"What no man can't do\"; I used \"What no man can do\". Is that right?",
            "\"Fighting all my battle\", \"Make the dead to raise\" and \"Is only You\" are as typed. Are they right?",
            "Batch 29 has these two songs too (\"Only You can do what no man ca\" and \"Just like you walked the stree\")."])

# 10 (+11) ----------------------------------------------------------------------------------------------------
song(10, "Medley - We Give You All the Glory, Jesus Christ, Be Unto Your Name and more",
     [P("Chorus", "We give You all the glory\nWe worship You, our Lord", "You are worthy to be praised",
        notes=["Song: We Give You All the Glory (the Christmas Worship Medley by Israel & New Breed)"]),
      P("Verse 1", "For You alone are worthy\nFor You alone are worthy", "For You alone are worthy\nChrist the Lord",
        "We give You all the glory\nWe give You all the glory", notes=["", "", "Sung 3 times"]),
      P("Verse 2", "Jesus Christ\n(Every knee shall bow at Your powerful name)",
        "Jesus Christ\n(Savior of the world, the Lamb who was slain)",
        "Jesus Christ\n(You're the source of my strength, He who calls me friend)",
        "Jesus\n(And I believe in God, the great I Am)", "Jesus Christ the Lord",
        notes=["Song: Jesus Christ"]),
      P("Verse 3", "We are a moment, You are forever\nLord of the angels, God before time",
        "We are a vapor, You are eternal\nLove everlasting, reigning on high",
        notes=["Song: Be Unto Your Name (We Are a Moment)"]),
      P("Chorus 2", "Holy, holy, Lord God Almighty\nWorthy is the Lamb who was slain",
        "Highest praises, honor and glory\nBe unto Your name", "Be unto Your name"),
      P("Tag", "Jesus, Jesus\nJesus, Jesus"),
      P("Verse 4", "Oh Lord, magnificent and holy is Your name\nHow excellent and worthy to be praised",
        "Halleluia, halleluia to You\nLord, magnificent and holy is Your name",
        notes=["Song: Magnificent and Holy (Oh Lord, Magnificent and Holy Is Your Name)"]),
      P("Chorus 3", "Halleluia, halleluia\nHalleluia to Your name", "Halleluia, halleluia\nHalleluia to the Lamb that was slain"),
      P("Tag 2", "Magnificent and holy is Your name\nMagnificent and holy is Your name"),
      P("Chorus 4", "Halleluia\nSalvation and glory", "Honor and power\nHe is wonderful", "Great is He\nWho's the King of kings",
        "And the Lord of lords\nHe is wonderful", "Oh, halleluia\nHalleluia", "Halleluia\nHe is wonderful",
        notes=["Song: He Is Wonderful", "", "", "", "", "Your copy: 3 parts, 3 times"]),
      P("Tag 3", "He is wonderful\nWonderful", "Wonderful\nYou are wonderful"),
      P("Outro", "We give You all the glory\nWe worship You alone", "You are worthy to be praised\nWorthy to be praised",
        notes=["Song: We Give You All the Glory (again)"])],
     ["Chorus", "Chorus", "Verse 1", "Verse 2", "Verse 3", "Chorus 2", "Tag", "Verse 4", "Chorus 3", "Tag 2", "Chorus 4",
      "Tag 3", "Outro"],
     merge=[11],
     details={"artist": "Israel & New Breed", "author": "Jeffrey LaValley, Lynn DeShazo, Gary Sadler, Israel Houghton"},
     changes=[MEDLEY,
              "The two copies (\"SECOND MEDLEY CHRISTMAS MEDLEY BY ISRAEL HOUGHTON & NEW BREED\" and \"We give You all the "
              "glory 1\") are one medley: made one. It is Israel & New Breed's \"Christmas Worship Medley\" (writers as listed "
              "on a lyrics page): \"We Give You All the Glory\", \"Jesus Christ\", \"Be Unto Your Name\" (\"We are a moment\"), "
              "\"Magnificent and Holy\" (batch 27) and \"He Is Wonderful\", then back to the first.",
              "Each part written once and the sung order of the copies saved; \"3-parts 3-times\" taken off the slide (in the "
              "notes); \"wondeful\" written \"wonderful\"; \"i believe\" written \"I believe\"; \"Name\" in normal letters.",
              "\"Halleluia\" kept as typed in both copies (batch 27's \"Magnificent and Holy\" has \"Hallelujah\")."],
     check=["Is \"Halleluia\" right, or should it be \"Hallelujah\" as in \"Magnificent and Holy\" (batch 27)?",
            "Batch 33 has a separate copy of the first song (\"We give you all the glory we w\")."])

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
        p["slides"] = ["\n".join(tidy(ln) for ln in t.split("\n")) if t else t for t in p["slides"]]
        if p.get("notes"):
            p["notes"] = (p["notes"] + [""] * len(p["slides"]))[:len(p["slides"])]
            if not any(p["notes"]):
                del p["notes"]
        else:
            p.pop("notes", None)
    s["title"] = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s["title"]))
    assert not re.search(r'[?:*"<>|/\\]', s["title"]), s["title"]
    if s["title"].startswith("Medley - "):   # every song in a medley starts with a "Song:" note
        assert sum(n.startswith("Song: ") for p in s["parts"] for n in p.get("notes", [])) >= 2, s["title"]

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
safejson.dump(B, os.path.join(HERE, "batch-37.json"))
safejson.dump({"left_out": LEFT_OUT, "review": REVIEW}, os.path.join(HERE, "batch-37-left-out.json"))
print(len(B), "songs (1 merged into another, 3 copies of batch-5 songs waiting for the user)")
