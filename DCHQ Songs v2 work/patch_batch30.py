"""The hand corrections for batch 30, applied on top of the saved draft batch-30-draft.json (35 drafts, "Power and Might"
to "Take Your glory, King of kings").
LEFT_OUT files are not copied (done_files + progress.json "not_copied", with a review note).
Run: python patch_batch30.py  -> reads batch-30-draft.json and rewrites batch-30.json and batch-30-left-out.json, so it can
be re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

B = json.load(open(os.path.join(HERE, "batch-30-draft.json"), encoding="utf-8"))
assert len(B) == 35 and B[0]["from"] == ["Power and Might.pro"] and B[34]["from"] == ["Take Your glory, King of kings.pro"], \
    "batch-30-draft.json is not the expected draft"
assert B[7]["from"] == ["Praise the Lord, praise the Lo 1.pro"]
assert B[23]["from"] == ["Sing Adonai eh.pro", "FROM THE RISING OF THE SUN.pro"]
MERGED = []
LEFT = {
    7: "the refrain of \"To God Be the Glory\" (batch 1), which already has these four lines; not copied twice",
    23: "two more copies of \"Adonai (From the Rising of the Sun)\" (batch 2): the same chorus (\"From the rising of the sun ... "
        "Your name is to be hallowed, Adonai\"), typed with echo words in brackets; nothing else new; not copied twice",
}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"Sing Adonai eh\" and \"FROM THE RISING OF THE SUN\" (not the LAPTOP copy, which is batch 7's song) are copies of "
          "\"Adonai (From the Rising of the Sun)\" (batch 2). They only add echo words in brackets (\"from the risin' of the sun\", "
          "\"eh\"), so they were not copied twice.",
          "\"Praise the Lord, praise the Lo 1\" is the refrain of \"To God Be the Glory\" (batch 1), which already has it; not "
          "copied twice."]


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
YOU = "\"You\", \"Your\" and \"He\" with a capital for the Lord."

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "Power and Might (Belongs to Our God)",
     [P("Chorus", "Power and might\nBelongs to our God", "Forever and ever\nAmen", notes=["", "Sung 2 times"])],
     None,
     changes=["The last slide, typed twice, written once with \"Sung 2 times\" in the notes; normal capitals."],
     check=[ONLY])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Doxology (Praise God, from Whom All Blessings Flow)",
     [P("Chorus", "Praise God, from whom all blessings flow\nPraise Him, all creatures here below",
        "Praise Him above, ye heav'nly host\nPraise Father, Son, and Holy Ghost")],
     None,
     details={"author": "Thomas Ken", "year": "1674"},
     changes=["The one slide of four lines made two slides; the semicolons and full stop at the ends of lines taken out.",
              "Checked on hymnary.org (Thomas Ken, about 1674, public domain): all four lines match, \"heav'nly\" included."],
     check=[])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "Praise Him, Praise Him (Praise the Everlasting King)",
     [P("Chorus", "Praise Him, praise Him\nPraise Him, praise Him", "Praise the everlasting King")],
     None,
     changes=["The \"3.\" taken out of the title; commas at the ends of lines taken out."],
     check=["Your file is named \"3. Praise Him, praise Him\". Is it the end of a verse of \"Praise, My Soul, the King of Heaven\" "
            "(\"Praise Him, praise Him ... Praise the everlasting King\")? If so, which song should it join?", ONLY])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "Praise Him! Praise Him! Jesus, Our Blessed Redeemer",
     [P("Verse 1", "Praise Him! Praise Him! Jesus, our blessed Redeemer!\nSing, O earth, His wonderful love proclaim!",
        "Hail Him! Hail Him! highest archangels in glory\nStrength and honor give to His holy name!",
        "Like a shepherd, Jesus will guard His children\nIn His arms He carries them all day long"),
      P("Chorus", "Praise Him! Praise Him! Tell of His excellent greatness\nPraise Him! Praise Him ever in joyful song!"),
      P("Verse 2", "Praise Him! Praise Him! Jesus, our blessed Redeemer!\nFor our sins He suffered, and bled, and died",
        "He, our Rock, our Hope of eternal salvation\nHail Him! Hail Him! Jesus, the Crucified!",
        "Sound His praises! Jesus, who bore our sorrows!\nLove unbounded, wonderful, deep, and strong"),
      P("Verse 3", "Praise Him! Praise Him! Jesus, our blessed Redeemer!\nHeav'nly portals loud with hosannas ring!",
        "Jesus, Savior, reigneth forever and ever\nCrown Him! Crown Him! Prophet, and Priest, and King!",
        "Christ is coming, over the world victorious\nPow'r and glory unto the Lord belong!")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus"],
     details={"author": "Fanny J. Crosby", "year": "1869"},
     changes=["One long group split into Verse 1-3 and the Chorus (\"Tell of His excellent greatness\"), typed after every verse: "
              "written once and the order saved.",
              "The dashes and the semicolons and full stops at the ends of lines taken out.",
              "Checked on hymnary.org (Timeless Truths 226: Fanny J. Crosby, 1869, public domain): every line matches."],
     check=[])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "Praise Him with the Timbrel and Dance",
     [P("Verse 1", "Praise Him with the timbrel and dance\nPraise Him with the sound of the trumpet",
        "Praise Him with the psaltery and harp\nLet everything that hath breath praise the Lord",
        "Praise Him with timbrel and dance\nPraise Him on the high sounding cymbals",
        "Oh praise Him with string instruments\nLet everything that hath breath praise the Lord"),
      P("Chorus", "Oh magnify the Lord, magnify the Lord with me\nMagnify the Lord, Oh magnify the Lord with me",
        "Magnify the Lord, magnify the Lord with me\nMagnify the Lord", "Let us exalt His name together"),
      P("Verse 2", "Praise Him with the timbrel and dance\nPraise Him with the sound of the trumpet",
        "Praise Him with the psaltery and harp\nLet everything that hath breath praise the Lord",
        "Praise Him\nPraise Him with the timbrel and dance", "Praise Him\nPraise Him with the sound of the trumpet",
        "Oh praise Him\nPraise Him with the psaltery and harp", "Let everything that hath breath praise the Lord"),
      P("Bridge", "Oh be joyful all ye people and clap your hands",
        "Oh be joyful all ye people and clap your hands\nOh be joyful all ye people and clap your hands",
        "Oh be joyful all ye people and clap your hands\nOh, oh, oh, praise Him",
        notes=["Sung 2 times", "Tenors and Altos; then all in counterpoint", ""]),
      P("Vamp", "Praise His name", "Lift Him up\nLift Him up", "Higher and higher",
        notes=["Sopranos", "Sung 2 times", "Sopranos"]),
      P("Outro", "Let everything that hath breath praise Him", "Let everything that hath breath praise the Lord!",
        notes=["Tenors; then Tenors and Altos; then Tenors, Altos and Sopranos (sung 3 times)", ""])],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Vamp", "Outro"],
     changes=["One long group made into Verse 1, Chorus (\"Magnify the Lord\"), Verse 2 (with the \"Praise Him\" calls), Bridge "
              "(\"Oh be joyful\"), Vamp and Outro; the chorus, typed twice, written once and the order saved.",
              "The singer labels typed on the slides (\"Sopranos\", \"(Tenors)\", \"(Tenors & Altos)\", \"(All in counterpoint)\") "
              "and the part name \"Tenors & Altos\" put in the notes; repeated slides written once with \"Sung 2 times\" or "
              "\"sung 3 times\" in the notes.",
              "The 4-line and 3-line slides split into 2-line slides; normal capitals (\"Praise His name\", \"Higher and higher\", "
              "\"the Lord!\")."],
     check=["The \"Oh be joyful\" line is typed six times in your copy; the Bridge has it with notes. Please check the count "
            "with the choir."])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Praise the Lord (Oh Singer Sing)",
     [P("Chorus", "Praise the Lord\nOh singer sing ooo", "Praise the Lord")],
     None,
     changes=["\"(Oh Singer Sing)\" added to the title so it can be told apart from the other \"Praise the Lord\" songs."],
     check=[ONLY])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "Praise the Lord, Praise the Lord (Yi Naye)",
     [P("Chorus", "Praise the Lord, Praise the Lord\nPraise ye, the Lord", notes=["Sung 2 times"]),
      P("Verse 1", "Because He is Good\nAnd His mercies shall endure"),
      P("Verse 2", "Yi Naye, Yii Naye (Praise Him, Praise Him)\nYi Ewurade aye (Praise ye, the Lord)",
        "Efiri se oye (Because He is Good)\nNa n'adoye wo ho daa (And His mercies shall endure)")],
     ["Chorus", "Chorus", "Verse 1", "Verse 2"],
     changes=["The first slide, typed twice, written once and the order saved; the same words in the other language (with their "
              "English meanings) named Verse 2.",
              "\"Yi Naye\" added to the title so it can be told apart from the other \"Praise the Lord\" songs."],
     check=["Your two copies put the two Verse 2 slides in a different order. Used \"Yi Naye\" first (as in "
            "\"Praise the Lord, Praise the Lo\"), the same order as the English. Is that right?",
            "Which language is Verse 2 (Twi?), and is the spelling right? Kept as typed."])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "I Remember All You've Done for Me (Precious Jesus)",
     [P("Verse 1", "Precious Jesus\nI thank You for the blood", "Precious Jesus\nI thank You for Your body broken for me"),
      P("Chorus", "I remember all You've done for me\nYour perfect sacrifice and victory",
        "I remember all You've done for me, oh my Lord\nAnd I worship You today", "I worship You today")],
     ["Verse 1", "Verse 1", "Chorus"],
     changes=["The two copies are the same: made one. The verse, typed twice, written once and the order saved; \"Verse\" named "
              "Verse 1; \"(Precious Jesus)\" added to the title so the operator finds it by its first words."],
     check=[])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "Precious Jesus, Precious Jesus",
     [P("Chorus", "Precious Jesus\nPrecious Jesus", "I lo-ve and a-dore"),
      P("Verse 1", "You are my substance\nYou are my essence", "I pra-ise and a-dore", "Forever You are the same"),
      P("Chorus 2", "Precious Jesus\nPrecious Jesus", "I wor-ship and a-dore"),
      P("Vamp", "I lo-ve and a-dore", "I pra-ise and a-dore", "I wor-ship and a-dore")],
     None,
     changes=["One group named Chorus, Verse 1, Chorus 2 and Vamp; the commas and the dots after \"the same\" taken out."],
     check=["The words are typed with hyphens for the long notes (\"lo-ve\", \"a-dore\", \"pra-ise\", \"wor-ship\"). Kept as typed. "
            "Should they be plain words (\"love\", \"adore\") on the screens?", ONLY])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Pressed Down but Not Shaken",
     [P("Verse 1", "Pressed down but not shaken\nWounded but not destroyed", "Death tried to keep me down\nBut I will never go down",
        "And in the rain and the storm\nI'm still standing"),
      P("Chorus", "No matter what you take from me\nYou can't take away my joy"),
      P("Verse 2", "I'm standing on a solid rock\nI'm standing on a solid rock",
        "I'm a light, and I will shine brighter\nI'm more than a conqueror by the blood", "I'm a city set on a hill\nFor the world to see"),
      P("Verse 3", "I'm standing on a solid rock\nI'm standing on a solid rock", "I don't care what you lost\nI don't care who left you",
        "I'm just here to tell you\nNever lose your joy"),
      P("Outro", "I know who I am")],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Chorus", "Verse 3", "Chorus", "Outro"],
     changes=["The chorus, typed after every verse, written once and the order saved; the last line named Outro."],
     check=[])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Reign Jesus Reign (King of Zion)",
     [P("Chorus", "Reign Jesus reign", "King of Zion, Judah's Lion\nReign Jesus reign")],
     None,
     changes=["Commas at the ends of lines taken out."],
     check=[ONLY])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Rejoice and Be Glad in the Lord, All Ye People",
     [P("Chorus", "Rejoice and be glad in the Lord, all ye people\nShout unto God with a voice of triumph",
        "Sing and declare for His glory is here\nRejoice and be glad in the Lord",
        "Make His praise glorious, lift His name high\nJesus reigns victorious",
        "Come together now, altogether now\nLift up your voice, your voice")],
     None,
     changes=["Semicolons at the ends of lines taken out."],
     check=[ONLY])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "O Come, O Come, Emmanuel",
     [P("Chorus", "Rejoice! Rejoice! Emmanuel\nShall come to thee, O Israel!"),
      P("Verse 1", "O come, O come, Emmanuel\nAnd ransom captive Israel", "That mourns in lonely exile here\nUntil the Son of God appear"),
      P("Verse 2", "O come, thou Wisdom from on high\nAnd order all things far and nigh",
        "To us the path of knowledge show\nAnd cause us in her ways to go"),
      P("Verse 3", "O come, O come, great Lord of might\nWho to Thy tribes on Sinai's height",
        "In ancient times once gave the law\nIn cloud and majesty and awe"),
      P("Verse 4", "O come, thou Root of Jesse's tree\nAn ensign of Thy people be",
        "Before Thee rulers silent fall\nAll peoples on Thy mercy call"),
      P("Verse 5", "O come, thou Key of David, come\nAnd open wide our heavenly home",
        "The captives from their prison free\nAnd conquer death's deep misery"),
      P("Verse 6", "O come, thou Dayspring, come and cheer\nOur spirits by Thy justice here",
        "Disperse the gloomy clouds of night\nAnd death's dark shadows put to flight"),
      P("Verse 7", "O come, Desire of nations, bind\nAll peoples in one heart and mind",
        "From dust Thou brought us forth to life\nDeliver us from earthly strife")],
     None,
     changes=["One group (\"Chorus 1\", with \"Verse 6\" typed on a slide) made into the refrain and Verse 1-7, each verse in two "
              "2-line slides; the \"Verse 6\" label taken off the slide; \"1\" taken out of the title.",
              "Checked on hymnary.org (Glory to God 88, and other hymnals: Latin, translated by John Mason Neale and others): "
              "your copy is a modern version of the words. Several lines differ from the hymnals (see the check list); "
              "your words kept."],
     check=["Your copy has the refrain (\"Rejoice! Rejoice!\") once, at the start; hymnals sing it after every verse. Should the "
            "song order have it after each verse?",
            "Some of your lines (\"And order all things far and nigh\", \"The captives from their prison free\", \"From dust Thou "
            "brought us forth to life\" and others) are not in the hymnals I checked. Kept your words. Is this the version "
            "you sing?"])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "Rock of Ages, Cleft for Me (The Secret Place)",
     [P("Chorus", "Rock of ages, cleft for me\nLet me hide myself in Thee"),
      P("Verse 1", "You are my shield\nYou are my covering", "You are my stability\nMy foundation"),
      P("Chorus 2", "Take me to the place\nThe place You are", "The secret place\nThat's where I wanna be"),
      P("Bridge", "Take my hands, take my hands\nLead me to the rock, that is higher than I"),
      P("Outro", "That's where I wanna be")],
     ["Chorus", "Chorus", "Verse 1", "Verse 1", "Chorus 2", "Chorus 2", "Chorus", "Chorus", "Verse 1", "Verse 1", "Chorus 2",
      "Chorus 2", "Bridge", "Bridge", "Bridge", "Bridge", "Chorus 2", "Chorus 2", "Chorus 2", "Outro"],
     changes=["The two copies are one song: made from \"Rock of ages, cleft for me\" (the fuller one). Each part written once and "
              "the sung order saved; named Chorus, Verse 1, Chorus 2 (\"Take me to the place\"), Bridge and Outro.",
              "\"(The Secret Place)\" added to the title so it is not taken for the hymn \"Rock of Ages\"; \"that′s\" written "
              "\"that's\"; full stops taken out."],
     check=[])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "Ruach Elohim (Spirit of the Lord)",
     [P("Chorus", "Ruach Elohim\nSpirit of the Lord", "Fill this place"),
      P("Verse 1", "Ruach Elohim\nRuach Elohim", "Blast wind and breath of God"),
      P("Tag", "Ruach Elohim\nRuach Elohim", "Ruach Elohim\nFill this place")],
     None,
     changes=["One-line slides put two to a slide; the empty slide taken out; named Chorus, Verse 1 and Tag; \"1\" taken out of "
              "the title; normal capitals (\"Fill this PlacE\" written \"Fill this place\")."],
     check=["\"Blast wind and breath of God\" is as typed. Is it right?", ONLY])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "Seasons Come and Seasons Go (You Remain God)",
     [P("Verse 1", "Seasons come and seasons go\nLord, only You will stay the same",
        "Kings will come and kings will go\nBut Your throne, oh God, is forevermore"),
      P("Chorus", "When it's all said and done, Father, You remain God\nYou never change, You never fail"),
      P("Chorus 2", "You never change, You never fail", "When it's all said and done, Daddy, You remain God\nYou never change, You never fail"),
      P("Instrumental", ""),
      P("Verse 2", "It doesn't matter what I face\nI trust Your word cos You are good",
        "You're not a man, You cannot lie\nYou're constant in all of Your ways")],
     ["Verse 1", "Verse 1", "Chorus", "Chorus 2", "Instrumental", "Verse 1", "Verse 1", "Chorus", "Chorus", "Chorus", "Chorus",
      "Verse 2", "Verse 2", "Chorus", "Chorus", "Chorus", "Chorus"],
     changes=["One-line slides put two to a slide; each part written once and the sung order saved; the \"interlude....\" slide "
              "made a blank Instrumental slide.",
              "\"its\" written \"it's\"; normal capitals; \"You\", \"Your\" and \"Father\" with a capital for the Lord; the dots at the "
              "end taken out."],
     check=["\"cos\" (\"I trust Your word cos You are good\") is as typed. Kept."])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "See His Glory Come Down",
     [P("Chorus", "See His glory\nSee His glory", "See His glory come down\nPraise His name", "Heaven reigns\nSee His glory come down",
        "See His glory come down")],
     None,
     changes=["\"1\" taken out of the title; \"Come Down\" added so it can be told apart from \"See His Glory Now Appear\"."],
     check=[ONLY])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "See His Glory Now Appear (Our God Is Good)",
     [P("Verse 1", "See His glory, see His glory\nSee His glory now appear", "God of light, holiness and truth",
        "Power and might, see His glory\nSee it now appear", notes=["Sung 2 times (\"2x\" in your copy)"]),
      P("Chorus", "Now we declare our God is good\nAnd His mercies endure forever")],
     ["Verse 1", "Chorus", "Chorus"],
     changes=["The file is named \"Verse 2\": the title made from its first line. \"(2x)\" taken off the slide (in the notes); the "
              "chorus, typed twice, written once and the order saved; \"Verse\" named Verse 1; full stops taken out."],
     check=["Your file is named \"Verse 2\". Is this the second verse of another song (maybe \"See His Glory Come Down\")?", ONLY])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "See What the Lord Has Done",
     [P("Chorus", "See what the Lord has done\nSee what the Lord has done",
        "What we waited for has come to pass\nSee what the Lord has done"),
      P("Chorus 2", "See what the Lord has done\nCan you see what the Lord has done?",
        "What we waited for has come to pass\nSee what the Lord has done"),
      P("Bridge", "(On your wedding day you gonna sing that)\nCan you see what the Lord has done?",
        "(When you walk into that property)\nCan you see what the Lord has done?",
        "(When that healing happens)\nWhat we've been waiting for", "He has brought to pass\nSee what the Lord has done")],
     None,
     details={"artist": "Nathaniel Bassey"},
     changes=["Parts named Chorus, Chorus 2 and Bridge (the copy's \"Verse 2\" and \"Verse 3\"); \"1\" taken out of the title; "
              "\"What\" and \"lord\" in normal capitals.",
              "Song: \"See What the Lord Has Done\" by Nathaniel Bassey (Shazam)."],
     check=["The leader's calls in brackets (\"On your wedding day...\") are on the slides as in your copy. Should they be in the "
            "notes instead?"])

# 20 ----------------------------------------------------------------------------------------------------------
song(20, "See What the Lord Has Done in My Life (It's So Marvellous)",
     [P("Chorus", "See what the Lord has done in my life\nIt's so marvellous")],
     None,
     changes=["\"It's\" with a straight apostrophe."],
     check=[ONLY])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "Almighty God in Heaven (Si Ya Mma Mma)",
     [P("Chorus", "Si ya mma mma (Give Him the praise)"),
      P("Verse 1", "Almighty God in heaven I lift my voice to praise You\nFor all that You have done for me I just wanna testify",
        "Many are the afflictions of the righteous\nBut You promised to deliver",
        "Even if he falls down a seven times he shall rise again\nFor the Lord He inhabits the praise that we bring",
        "So let us bring praises to our King")],
     None,
     changes=["Title from the file name (\"Almighty God in heaven I lift\") with the chorus line; the two groups named Chorus and "
              "Verse 1; " + YOU],
     check=["\"Even if he falls down a seven times\" is as typed. Should it be \"seven times\"?",
            "\"Ka Anyi Si Ya Mma Mma\" (batch 19) has a \"Si ya mma mma\" line too. Kept as two songs."])

# 22 ----------------------------------------------------------------------------------------------------------
song(22, "Silent Night, Holy Night",
     [P("Verse 1", "Silent night, holy night\nAll is calm, all is bright", "Round yon virgin mother and child\nHoly infant, so tender and mild",
        "Sleep in heavenly peace"),
      P("Verse 2", "Silent night, holy night\nShepherds quake at the sight",
        "Glories stream from heaven afar\nHeavenly hosts sing Alleluia", "Christ the Savior is born\nChrist the Savior is born"),
      P("Verse 3", "Silent night, holy night\nSon of God, love's pure light",
        "Radiant beams from Thy holy face\nWith the dawn of redeeming grace", "Jesus, Lord, at Thy birth"),
      P("Verse 4", "Silent night, holy night\nWondrous star, lend thy light", "With the angels, let us sing\nAlleluia to our King",
        "Christ the Savior is born")],
     None,
     details={"author": "Joseph Mohr (translated by John Freeman Young)", "year": "1818"},
     added=["yon"],
     changes=["One group split into Verse 1-4; the \"Verse 2\", \"Verse 3\", \"Verse 4\" labels taken off the slides; short phrases "
              "put together (\"Round yon virgin mother and child\"); the quotation marks and full stops taken out.",
              "Checked on hymnary.org (Joseph Mohr, 1818; translated by John Freeman Young; The Hymnal for Worship and Celebration "
              "147): verses 1-3 match, except \"Round your virgin\", put right to \"Round yon virgin\" (added_words). Verse 4 "
              "(\"Wondrous star\") is in some hymnals only: kept as in your copy."],
     check=["Hymnals sing the last line of each verse twice (\"Sleep in heavenly peace, sleep in heavenly peace\"); your copy has "
            "it twice only in Verse 2. Kept your copy."])

# 24 ----------------------------------------------------------------------------------------------------------
song(24, "Sing Hallelujah to the Lord",
     [P("Verse 1", "Sing Hallelujah to the Lord\nSing Hallelujah to the Lord",
        "Sing Hallelujah, sing Hallelujah\nSing Hallelujah to the Lord"),
      P("Verse 2", "Sing Christ is risen from the dead", "Sing Christ is risen from\nSing Christ is risen from the dead")],
     None,
     details={"author": "Linda Stassen-Benjamin", "year": "1974"},
     changes=["The slides named Verse 1 and Verse 2 (\"Christ is risen\"); normal capitals.",
              "Song: \"Sing Hallelujah to the Lord\" by Linda Stassen-Benjamin, 1974 (Wikipedia, hymnary.org)."],
     check=["The last slide has \"Sing Christ is risen from\" (cut off). The published song has \"Jesus is risen from the dead\" "
            "twice, then \"Jesus is risen, Jesus is risen\". What does your church sing there?"])

# 25 ----------------------------------------------------------------------------------------------------------
song(25, "Praise the Lord, Hallelujah (All the Earth)",
     [P("Chorus", "Praise the Lord\nHallelujah", "All the earth praise the Lord\nHallelujah", "All nations sing\nEach tribe and tongue",
        "Hallelujah")],
     None,
     changes=["The two copies are one song: made from \"Praise the LORD, Hallelujah\" (the full lines); the \"Slide 1\" and "
              "\"Slide 2\" labels in the other copy taken out; \"LORD\" in normal capitals; commas at the ends of lines taken out."],
     check=["The last slide was typed \", Hallelujah\". Is it the end of \"Each tribe and tongue, Hallelujah\"?", ONLY])

# 26 ----------------------------------------------------------------------------------------------------------
song(26, "So We Go Dey Thank the Lord for Him Mercy",
     [P("Verse 1", "So we go dey thank the Lord for Him mercy\nThank the Lord for the things wey Him do",
        "Save me up and kept me from falling\nNow my life is turn to brand new", "Eh ehh high\nMake we jolly",
        "Shake body\nThe party don start"),
      P("Chorus", "We go the hail\nHail Your name", "Day by day\nAll the way", "All the way"),
      P("Bridge", "Here's my victory dance oh", "To Jehovah\nHe has never lost a battle", "From age to age oh\nPantocrato",
        "Oh oh oh\nNa You dey fight", "Na me dey win oh", notes=["\"OFFERING\" was typed above this line"])],
     None,
     changes=["The second group split into Chorus and Bridge (\"Here's my victory dance\"); \"OFFERING\", typed on a slide, put "
              "in the notes; " + YOU],
     check=["\"OFFERING\" was typed on the slide before \"Here's my victory dance oh\". Is it part of the words, or a cue "
            "(sung at the offering)?",
            "\"We go the hail\" and \"Pantocrato\" are as typed. Should they be \"We go dey hail\" and \"Pantocrator\"?",
            "Is \"Here's my victory dance\" a second song chained to this one?"])

# 27 ----------------------------------------------------------------------------------------------------------
song(27, "Let the Weight of Your Glory Fall (Spirit of the Sovereign Lord)",
     [P("Verse 1", "Spirit of the Sovereign Lord\nCome and make Your presence known", "Reveal the glory of the Living God"),
      P("Chorus", "Let the weight of Your glory cover us\nLet the life of Your river flow", "Let the truth of Your kingdom reign in us",
        "Let the weight of Your glory\nLet the weight of Your glory fall"),
      P("Bridge", "And we do not seek Your hand\nWe only seek Your face", "We want to know You\nWe want to see You",
        "Reveal Your glory in this place"),
      P("Tag", "Let the weight of Your glory\nLet the weight of Your glory fall")],
     ["Verse 1", "Verse 1", "Chorus", "Verse 1", "Verse 1", "Chorus", "Bridge", "Chorus", "Chorus", "Tag"],
     details={"artist": "Paul Wilbur"},
     changes=["Each part written once and the sung order saved; the empty slide taken out; named Verse 1, Chorus, Bridge and Tag; "
              "slides that ended in the middle of a phrase put back together.",
              "Title: the song is \"Let the Weight of Your Glory Fall\" by Paul Wilbur (Shazam, last.fm; written by Steve Merkel "
              "and Paul Wilbur, the sources differ, so no writer is filled in)."],
     check=[])

# 28 ----------------------------------------------------------------------------------------------------------
song(28, "Standing Before Your Throne (You Are Holy)",
     [P("Verse 1", "Standing before Your throne\nThere are no words to say", "But Holy, Holy, Holy"),
      P("Chorus", "You are Holy\nLord God Almighty", "The earth is full of Your glory")],
     ["Verse 1", "Verse 1", "Chorus", "Chorus", "Verse 1", "Verse 1", "Verse 1", "Verse 1"] + ["Chorus"] * 20,
     changes=["The two copies are one song: made from the LAPTOP copy (the full order: the verse 2 times, the chorus 2 times, the "
              "verse 4 times, then the chorus 20 times). Each part written once and the order saved; the 3-line slides of the "
              "other copy made 2-line slides."],
     check=["The chorus is sung 20 times at the end in your copy (40 clicks). Should the order be shorter?"])

# 29 ----------------------------------------------------------------------------------------------------------
song(29, "Made a Way (Standing Here Not Knowing How)",
     [P("Verse 1", "Standing here not knowing how we'll get through this test\nBut holding onto faith You know best",
        "Nothing can catch You by surprise\nYou've got this figured out and You're watching us now",
        "But when it looks as if we can't win\nYou wrap us in Your arm and step in",
        "And everything we need You supply\nYou got this in control", "And now we know that"),
      P("Chorus", "You made a way\nWhen our backs were against the wall", "And it looked as if it was over\nYou made a way",
        "And we're standing here\nOnly because You made a way"),
      P("Tag", "You made a way"),
      P("Verse 2", "Now we're here\nLooking back on where we come from",
        "Because of You and nothing we've done\nTo deserve the love and mercy You've shown",
        "But Your grace was strong enough to pick us up"),
      P("Chorus 2", "You made a way (You made a way)\nWhen our backs were (When our backs were against the wall)",
        "And it looked as if (And it looked as if it was over)\nLord (You made a way)",
        "And we're standing here (And we're standing here)\nOnly because You (Only because You made a way)"),
      P("Bridge", "You move mountains\nYou cause walls to fall", "With Your power\nYou perform miracles",
        "There is nothing that's impossible\nAnd we're standing here", "Only because You made a way")],
     ["Verse 1", "Chorus", "Tag", "Verse 2", "Chorus", "Chorus 2", "Bridge", "Bridge"],
     details={"author": "Travis Greene", "artist": "Travis Greene", "year": "2015"},
     changes=["Lines from a lyrics web page taken out (\"See upcoming pop shows\", \"Get tickets for your favorite artists\", "
              "\"You might also like\" and three other songs' names: \"Port Antonio / J. Cole\", \"Agnus Dei / Michael W. Smith\", "
              "\"Story of My Life / One Direction\").",
              "Parts named Verse 1, Chorus, Tag, Verse 2, Chorus 2 (with the echoes) and Bridge; the bridge, typed twice, written "
              "once and the order saved. The second chorus (typed \"And you made a way\") is sung from the Chorus. " + YOU,
              "Title: \"Made a Way\" by Travis Greene (2015, album The Hill; MultiTracks, Wikipedia)."],
     check=["\"You wrap us in Your arm\" is as typed; the recording may sing \"arms\". Kept your words."])

# 30 ----------------------------------------------------------------------------------------------------------
song(30, "Surely, Surely, Surely (Goodness and Mercy)",
     [P("Chorus", "Surely, surely, surely\nGoodness and mercy", "Dey follow me go")],
     None,
     changes=["\"(Goodness and Mercy)\" added to the title so the operator finds it by its words."],
     check=[ONLY])

# 31 ----------------------------------------------------------------------------------------------------------
song(31, "More Than Gold (Sweet Jesus)",
     [P("Verse 1", "Sweet Jesus\nYou're the wind beneath my wings", "Sweet Jesus\nYou're my melody and harmony",
        "Sweet Jesus\nYou're the eyes that I see through", "Sweet Jesus\nYes, I'm dancing to Your tune"),
      P("Pre-Chorus", "As the deer pants for water so\nMy soul longs for You", "Forever and ever, yes\nMy heart beats for You"),
      P("Chorus", "Something more than gold\nI've got something more than gold", "If all I've got is Jesus\nI've got something more than gold",
        "I'll tell it to the world\nJesus is more than gold", "More than gold, more than gold\nI've got something more than gold",
        notes=["Sung 2 times", "", "", "The last two slides sung 2 times, then \"I'll tell it to the world\" once more"]),
      P("Verse 2", "It's such an honor that You called me Your own\nYour love is unchangeable",
        "Keeps coming after me\nShepherd of my heart", "I love how You love me, yeah\nTreasure of my soul", "I stand in awe of You"),
      P("Pre-Chorus 2", "As the deer pants for water so\nMy soul longs for You, Jesus", "Forever and ever, yes\nMy heart beats for You"),
      P("Chorus 2", "Something more than gold\nI've got something more than silver", "Something more than life\nI've got something more than riches",
        "If all I've got is Jesus\nI've got something more than gold, ay", "I'll tell it to the world\nJesus is more than gold",
        "More than gold, more than gold\nI've got something more than gold", "More than gold, more than gold\nJesus is more than gold",
        "Ah-ah"),
      P("Bridge", "Something more than gold\nSomething more than silver", "The Spirit of the Lord within me\nIs something more than gold"),
      P("Vamp", "More than gold, more than gold\nI've got something more than gold", "Tell it to the world\nJesus is more than gold"),
      P("Outro", "More than gold, more than gold\nI've got something more than gold", "My brother, my sister\nJesus is more than gold",
        "More than riches\nYou are everything to me", "Oh, God, more than life\nJesus is more than gold",
        "Oh Lord a hand because\nLord be the God in the highest")],
     ["Verse 1", "Pre-Chorus", "Pre-Chorus", "Chorus", "Verse 2", "Pre-Chorus", "Pre-Chorus 2", "Chorus 2", "Bridge", "Bridge",
      "Vamp", "Outro"],
     details={"artist": "Judikay"},
     merge=[],
     changes=["The two copies are one song: made from \"Sweet Jesus 1\" (\"Sweet Jesus 2\" has an empty slide and \"this heart\" / "
              "\"Forever and ever, this\" slips). Each part written once and the sung order saved; repeats inside the chorus in "
              "the notes.",
              "\"For as the dear pants\" (the first time) sung from the Pre-Chorus, \"As the deer pants\"; \"Your tune\" and "
              "\"Spirit\" with capitals.",
              "Title: the song is \"More Than Gold\" by Judikay (a lyrics page; its \"Sweet Jesus\" part is your first verse)."],
     check=["The last slide, \"Oh Lord a hand because / Lord be the God in the highest\", is as typed (it looks misheard from "
            "the recording). What are the right words?"])

# 32 ----------------------------------------------------------------------------------------------------------
song(32, "Ta Lo Dabi Re (Who Can Be Compared to You)",
     [P("Chorus", "Ta lo dabi re? (Who can be compared to You?)\nTa lo dabi re o (Who can be compared to You?)",
        "Ninu gbobo alagara laye (Amongst all the mighty ones on earth)\nTa lo dabi re o, Oluwa (Who can be compared to You, Lord?)",
        notes=["", "Your copy says \"Repeat\" here"])],
     None,
     changes=["\"(Repeat\" taken off the slide (in the notes); the \"?\" left out of the title (Windows file names cannot have it)."],
     check=["\"gbobo alagara\" is as typed. Should it be \"gbogbo alagbara\" (all the mighty ones)?", ONLY])

# 33 ----------------------------------------------------------------------------------------------------------
song(33, "Take Glory Father",
     [P("Chorus", "Take glory Father\nTake glory Son", "Take glory Holy Ghost\nNow and forever more")],
     None,
     changes=["Commas at the ends of lines taken out."],
     check=[ONLY])

# 34 ----------------------------------------------------------------------------------------------------------
song(34, "Take Your Glory, King of Kings",
     [P("Verse 1", "Take Your glory, King of kings\nTake Your glory, Lord of lords"),
      P("Chorus", "Take Your glory, King of kings\nIt belongs to You alone"),
      P("Verse 2", "You are worthy, King of kings\nYou are worthy, Lord of lords"),
      P("Verse 3", "Hallelujah, King of kings\nHallelujah, Lord of lords")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus"],
     changes=["The line \"Take Your glory, King of kings / It belongs to You alone\", typed after every verse, written once as the "
              "Chorus and the order saved."],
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
    names = [p["name"] for p in s["parts"]]
    assert len(set(names)) == len(names), s["title"]
    assert all(o in names for o in (s.get("order") or [])), s["title"]

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
safejson.dump(B, os.path.join(HERE, "batch-30.json"))
safejson.dump({"left_out": LEFT_OUT, "review": REVIEW}, os.path.join(HERE, "batch-30-left-out.json"))
print(len(B), "songs (2 drafts left out: copies of batch-1 and batch-2 songs)")
