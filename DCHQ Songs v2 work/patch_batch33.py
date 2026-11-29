"""The hand corrections for batch 33, applied on top of draft_chunks.py's automatic draft (batch-33-draft.json).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch33.py  -> reads the saved draft batch-33-draft.json and rewrites batch-33.json and
batch-33-left-out.json, so it can be re-run safely. Every word still has to pass verify_words.py.
Note: "Call Wetin I go give to you.pro" was moved to batch 31 before this patch was written (not in this draft)."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

B = json.load(open(os.path.join(HERE, "batch-33-draft.json"), encoding="utf-8"))
assert len(B) == 39 and B[0]["from"][0] == "We bless you Lord, You are Hol.pro" \
    and B[38]["from"][0] == "When I walked through the door 1.pro", "batch-33-draft.json is not the expected draft"
assert B[4]["from"] == ["WE CALL YOUR NAME.pro"] and B[11]["from"] == ["We hail you.pro"]
assert B[36]["from"][0] == "When I think about the things-LAPTOP-A36PNDUE.pro"
MERGED = [4, 11]
LEFT = {36: "a second copy (two files) of \"Ayeh Yeh Yeh\" (batch 4, the same song: \"When I think about the things that "
            "you've done ... You do this one oh\"); it adds one line (\"When I think about the love that You've shown me\"); not "
            "copied twice; waiting for the user (REVIEW.md, batch 33)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"When I think about the things\" (two copies, one a LAPTOP copy) is the song \"Ayeh Yeh Yeh\" (batch 4: \"When I think "
          "about the things that you've done, my imagination has turned to reality ... You do this one oh\"). It has one line the "
          "batch-4 song does not have: a second verse, \"When I think about the love that You've shown me\" (then \"My imagination "
          "has turned to reality\" again). I did not make it twice and did not change the batch-4 file. Tell me if I should add "
          "that line to \"Ayeh Yeh Yeh\" (it would replace that file, keeping its place in the library)."]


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
NODETAILS = "Who wrote or sings this song? I did not find it online, so it has no details."

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "We Bless You Lord, You Are Holy",
     [P("Chorus", "We bless You Lord, You are holy\nAnd forever You are God", "Ha, hallelujah, hallelujah\nHallelujah, You are God",
        "We praise Your name, You are faithful\nAnd forever You are God", "Give Him praise, You are holy\nAnd forever You are God")],
     None,
     changes=["The three copies are one song: made from \"We bless you Lord, You are Hol\" (the fullest); two lines typed in "
              "capitals in normal capitals; \"You\" and \"Your\" with a capital for the Lord; the full stop taken out."],
     check=["The copy \"We bless you Lord\" sings \"Hallelujah, and forever You are God\" (2 times) where the fullest copy has "
            "\"Ha, hallelujah, hallelujah, hallelujah, You are God\" and two more lines. Used the fullest copy. Is that right?",
            ONLY])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "We Bow Down and Worship, Yahweh",
     [P("Chorus", "We bow down and worship, Yahweh"), P("Vamp", "Yahweh, Yahweh, Yahweh")],
     ["Chorus", "Chorus", "Chorus", "Chorus", "Vamp", "Vamp"],
     changes=["The line typed 4 times and \"Yahweh, Yahweh, Yahweh\" typed 2 times written once each and the order saved; "
              "named Chorus and Vamp."],
     check=[ONLY])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "We Bring to You a Sacrifice of Praise",
     [P("Verse 1", "We bring to You a sacrifice of praise\nWith the fruits of our lips", "Giving thanks unto Your name"),
      P("Chorus", "I worship You\nWith all my heart", "With all my heart\nI worship You", "With all my heart\nWith all my heart"),
      P("Chorus 2", "I give You praise\nWith all my heart", "With all my heart\nI give You praise", "With all my heart\nWith all my heart"),
      P("Chorus 3", "I wave my hands\nWith all my heart", "With all my heart\nI wave my hands", "With all my heart\nWith all my heart"),
      P("Vamp", "We love You\nWe love You", "We love You\nWith all my heart", "With all my heart",
        "I love You\nI love You", "I love You Lord\nWith all my heart", "With all my heart",
        "Hallelujah\nHallelujah", "Hallelujah\nWith all my heart", "With all my heart")],
     ["Verse 1", "Verse 1", "Chorus", "Chorus", "Chorus", "Chorus 2", "Chorus 2", "Chorus 3", "Vamp"],
     changes=["Each part, typed 2 or 3 times, written once and the sung order saved; named Verse 1, Chorus (\"I worship You\"), "
              "Chorus 2 (\"I give You praise\"), Chorus 3 (\"I wave my hands\") and Vamp (\"We love You\", \"I love You\", "
              "\"Hallelujah\"); \"LORD\" and \"Name\" in normal capitals."],
     check=[NODETAILS])

# 3 (+4) ------------------------------------------------------------------------------------------------------
song(3, "We Call Your Name",
     [P("Chorus", "We call Your name\nWe call Your name", "Jesus\nJesus",
        notes=["Call and response (as in \"WE CALL YOUR NAME\")"]),
      P("Verse 1", "Jesus\nWe call Your name", "Saviour\nWe call Your name", "Healer\nWe call Your name", "Yahweh\nWe call Your name",
        "Protector\nWe call Your name", "Way marker\nWe call Your name")],
     None,
     merge=[4],
     changes=["The two copies (\"Something special\" and \"WE CALL YOUR NAME\") are one call-and-response song: made one. The "
              "Chorus from \"WE CALL YOUR NAME\" (its title slide taken out, \"Call and Response\" put in the notes), Verse 1 from "
              "\"Something special\" (its first slide, \"we call your name\", is the chorus line). \"Something special\" is not "
              "the song's name.",
              "Typed in small letters: normal capitals; \"Your\" with a capital for the Lord."],
     check=["I made \"Something special\" and \"WE CALL YOUR NAME\" into one song. Tell me if they are different songs.",
            "\"Way marker\" is as typed. Should it be \"Way maker\"?", ONLY])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "We Come Into Your Presence with Singing",
     [P("Verse 1", "We come into Your presence with singing\nCome into Your presence with praise",
        "Enter Your gates with thankful hearts\nWe are going to celebrate",
        "All of heaven's waiting pow'r is on its way\nSo we shout hallelujah", "Lifting to ya\nA mighty roar of praise"),
      P("Chorus", "You deserve the highest praise\nThat we can give and more", "Lord, we give You our praise\nThat's what we came here for"),
      P("Bridge", "Everything within me\nReaches out to You", "Your power, Your majesty\nGrace and mercy too",
        "There'll be singing and dancing\nHearts and voices raised", "You have set Your people free\nNow the house is filled with praise"),
      P("Outro", "You deserve the highest praise!")],
     ["Verse 1", "Chorus", "Chorus", "Bridge", "Outro"],
     added=["within"],
     changes=["\"(Repeat)\" taken off the chorus and the order saved (the chorus 2 times); \"[Ending]\" named Outro; the long "
              "bridge lines split into phrases.",
              "\"with in\" written \"within\" (added_words); \"heavens\" and \"Thats\" written \"heaven's\" and \"That's\"; \"!!!\" "
              "made \"!\"; the dots and commas at the ends of lines taken out; \"You\" and \"Your\" with a capital for the Lord."],
     check=["\"Lifting to ya\" is as typed. Should it be \"Lifting to You\"?", NODETAILS])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "There Is None Like You (We Exalt You Here Tonight)",
     [P("Intro", "We exalt You here tonight, Lord Jesus"),
      P("Chorus", "There is none like You\nNo one else can touch my heart like You do",
        "I could search for all eternity long\nAnd find there is none like You",
        notes=["", "The second time the singers add \"Oh-oh, oh-oh\" after \"eternity long\" (as in your copy)"]),
      P("Bridge", "Your mercy flows like a river wide\nAnd healing comes from Your hands",
        "Suffering children are safe in Your arms\nThere is none like You")],
     ["Intro", "Chorus", "Chorus", "Bridge"],
     details={"author": "Lenny LeBlanc"},
     changes=["Title: the song is \"There Is None Like You\" by Lenny LeBlanc (his album Above All); the church's first line "
              "kept in brackets.",
              "The chorus, typed 2 times, written once and the order saved; the \"(Oh-oh, oh-oh)\" of the second time put in the "
              "notes."],
     check=["Your copy sings the Bridge (\"Your mercy flows\") once, at the end. Is the chorus sung again after it?"])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "We Give Thanks",
     [P("Chorus", "We give thanks\nWe give praise", "For all You've done for us\nWe give thanks"),
      P("Verse 1", "Kauna ka o ya Yesu", "Babu mai kama da Kai\n(No one like You)", "Mun ba ka girma ka\n(We give You the glory)",
        "Mu na godiya\n(We thank You)", "Muna godiya", "Muna yabo\n(We worship You)",
        notes=["Meaning (a part name in your copy): Your love oh Jesus", "", "", "",
               "Meaning (a part name in your copy): We thank You"])],
     None,
     changes=["Named Chorus (English) and Verse 1 (Hausa); the part names \"Your love oh Jesus\" and \"We thank You\" are "
              "meanings: put in the notes of the lines they follow; the missing \")\" after \"(We worship You\" put back; \"You\" "
              "and \"Kai\" with a capital for the Lord."],
     check=["Is \"Your love oh Jesus\" the meaning of \"Kauna ka o ya Yesu\"? It is in the notes, not on the screens.",
            "Your copy has both \"Mu na godiya\" and \"Muna godiya\". Kept as typed. Is the Hausa spelling right?", ONLY])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "We Give You All, All of the Praises",
     [P("Chorus", "We give You all, all of the praises\nWe give You all, all adoration", "We give You all, all of the worship",
        "For You are Lord\nGod of creation", "We give You glory, glory, glory\nAlmighty God", "For You are Lord\nGod of creation")],
     None,
     changes=["\"You\" with a capital for the Lord; commas put between the repeated \"glory\"."],
     check=[ONLY])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "We Give You All the Glory, We Worship Our Lord",
     [P("Chorus", "We give You all the glory\nWe worship our Lord")],
     None,
     changes=["The one long line split into two phrases; \"You\" with a capital for the Lord."],
     check=[ONLY])

# 10 (+11) ----------------------------------------------------------------------------------------------------
song(10, "We Hail You (Lion of Judah)",
     [P("Chorus", "We hail You\nLion of Judah", "Oh oh oh oh\nLamb of God", "We hail You, we worship You\nWe hail You Most High")],
     None,
     merge=[11],
     changes=["The two copies of \"We hail you\" (one a LAPTOP copy) have different lines: made one song with the lines of "
              "both; \"You\" with a capital for the Lord."],
     check=["The LAPTOP copy has \"We hail You, Lion of Judah ... Lamb of God\", the other copy \"We hail You, we worship You, "
            "we hail You Most High\". I put both in one song. Is that the order they are sung in?", ONLY])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "We Join Heaven to Sing",
     [P("Verse 1", "We join heaven to sing\nA chorus to our King", "The One who was and is\nWho was and is to come",
        "And every eye will see\nThe glory of our King", "Forever we will sing\nThis song of victory"),
      P("Chorus", "Hallelujah, amen\nHallelujah, amen"),
      P("Verse 2", "Every eye will see\nThe glory of our King", "Forever we will sing\nThis song of victory",
        "Oh, sing to Him the song of grace\nI'm meant to be in your heart", "In your heart"),
      P("Vamp", "We give You glory\nWe give You glory")],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Chorus", "Vamp", "Vamp"],
     changes=["The two copies are one song: made from the LAPTOP copy (the fuller one); each part written once and its sung "
              "order saved; \"Hallelujah-amen\" written \"Hallelujah, amen\"; \"We give You glory\" named Vamp."],
     check=["The LAPTOP copy has \"This song of victory\", the other copy \"A song of victory\". Used \"This\". Which is right?",
            "\"I'm meant to be in your heart, in your heart\" is as typed. Is that line right?", NODETAILS])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "We Ku Wuye (Let's Hail Our God)",
     [P("Chorus", "We ku wuye (Let's hail)\nWe ku wuye K'Oghene (Let's hail our God)"),
      P("Vamp", "Iyeh! Iyeh! Iyeh! (Hail! Hail! Hail! Hail!)\nWe ku wuye (Let's hail)")],
     ["Chorus", "Vamp", "Chorus"],
     changes=["The title slide \"We ku wuye\" taken out; the meaning on a slide of its own (\"Let's hail our God\") and the "
              "meaning that was a part name (\"Let's hail\") put next to their lines; the last slide (the first one again) saved "
              "as the order; \"Hail!, Hail!, Hail, Hail\" written \"Hail! Hail! Hail! Hail!\"."],
     check=["Which language is this (Urhobo?), and is the spelling right? Kept as typed.", ONLY])

# 14 ----------------------------------------------------------------------------------------------------------
YES = "Yes, we will praise You for the rest of our days"
song(14, "In the Sanctuary (We Lift Our Hands)",
     [P("Verse 1", "We lift our hands in the sanctuary\nWe lift our hands to give You the glory",
        "We lift our hands to give You the praise\nAnd we will praise You for the rest of our days", YES),
      P("Verse 2", "We clap our hands in the sanctuary\nWe clap our hands to give You the glory",
        "We clap our hands to give You the praise\nAnd we will praise You for the rest of our days", YES),
      P("Verse 3", "We sing our song in the sanctuary\nWe sing our song to give You the glory",
        "We sing our song to give You the praise\nAnd we will praise You for the rest of our days", YES),
      P("Chorus", "Jesus, we give You the praise\nEmmanuel, we lift up Your name",
        "Heavenly Father, coming Messiah\nAnd we will praise You for the rest of our days", YES),
      P("Verse 4", "Hallelujah in the sanctuary\nHallelujah, we give You the glory",
        "Hallelujah, we give You the praise\nAnd we will praise You for the rest of our days", YES)],
     ["Verse 1", "Verse 2", "Verse 3", "Chorus", "Verse 4", "Chorus"],
     details={"author": "Kurt Carr"},
     changes=["Title: the song is \"In the Sanctuary\" by Kurt Carr (hymnary.org, first line \"We lift our hands in the "
              "sanctuary\"); the church's first words kept in brackets.",
              "The two copies are one song: made from \"We lift our hands in the sanct\" (the fuller one); one long group split "
              "into Verse 1-4 and the Chorus (\"Jesus, we give You the praise\") and the order saved (the chorus after Verse 3 "
              "and after Verse 4).",
              "\"Hallelujah we You the praise\" written \"Hallelujah, we give You the praise\" and \"Yes, will praise You\" "
              "written \"Yes, we will praise You\", as in every other verse; the commas, semicolons and full stops at the ends "
              "of lines taken out."],
     check=["Your copy has \"Hallelujah we You the praise\" (no \"give\"). I wrote \"we give You the praise\" as in the other "
            "verses. Is that right?",
            "Your copy ends the last chorus before \"Yes, we will praise You for the rest of our days\". The chorus is kept whole "
            "both times."])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "We Lift You High",
     [P("Chorus", "We lift You high\nYahweh, Yahweh")],
     ["Chorus", "Chorus"],
     changes=["The slide typed 2 times written once and the order saved; an empty slide taken out; \"You\" with a capital for "
              "the Lord."],
     check=[ONLY])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "We Lift Your Name Higher",
     [P("Chorus", "We lift Your name higher\nShout halle, halleluyah")],
     None,
     changes=["An empty slide taken out; the comma at the end of the line taken out."],
     check=[ONLY])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "We Thank You Oh (Baba, We Thank You)",
     [P("Chorus", "We thank You oh\nBaba, we thank You oh", "We praise You oh\nBaba, we praise You oh", "We bless You oh",
        notes=["", "", "Only in the LAPTOP copy"])],
     None,
     changes=["The two copies are one song: made from the LAPTOP copy (it has one more line, \"We bless You oh\"); typed in "
              "capitals: normal capitals; the dots after \"oh\" taken out; \"You\" with a capital for the Lord. \"OOO\" in the "
              "file name is \"oh\" on the slides."],
     check=["The LAPTOP copy ends with \"We bless You oh\" alone. Is there a \"Baba, we bless You oh\" line too?", ONLY])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "We Will Praise You (From Everlasting to Everlasting)",
     [P("Chorus", "We will praise You\nFrom everlasting, everlasting to everlasting")],
     None,
     changes=["The two one-line slides put on one slide; \"You\" with a capital for the Lord."],
     check=[ONLY])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "We Wish You a Merry Christmas",
     [P("Verse 1", "We wish you a merry Christmas\nWe wish you a merry Christmas",
        "We wish you a merry Christmas\nAnd a happy New Year"),
      P("Chorus", "Good tidings we bring\nTo you and your kin", "We wish you a merry Christmas\nAnd a happy New Year"),
      P("Verse 2", "Now bring us some rice and dodo\nNow bring us some rice and dodo",
        "Now bring us some rice and dodo\nNow bring some out here"),
      P("Verse 3", "For we all like rice and dodo\nWe all like rice and dodo", "For we all like rice and dodo\nSo bring some out here"),
      P("Verse 4", "And we won't go till we've got some\nWe won't go till we've got some",
        "And we won't go till we've got some\nSo bring some out here")],
     None,
     changes=["One long group split into Verse 1-4 and the Chorus (\"Good tidings we bring\"); \"1\" taken out of the title.",
              "\"We wish a merry Christmas\" written \"We wish you a merry Christmas\" as in the other lines; \"New year\" written "
              "\"New Year\". The church's own words (\"rice and dodo\") kept."],
     check=["Line 3 had \"We wish a merry Christmas\" (no \"you\"). I wrote \"We wish you a merry Christmas\". Is that right?",
            "Your copy sings the \"Good tidings\" chorus once, after Verse 1. It is often sung after every verse. Should it be?"])

# 20 ----------------------------------------------------------------------------------------------------------
song(20, "We Worship, We Praise You (Lift Up Your Voices Now)",
     [P("Verse 1", "We worship, we praise You\nAdore You, we love You"),
      P("Chorus", "Lift up your voices now\nSing praises unto God", "For all the things that He has done\nAll for it, all to Him",
        "He is the morning sun\nSing praises unto God", "We lift our voices to God")],
     None,
     changes=["The two copies are one song: \"We worship, we praise you\" has both parts, \"Lift up your voices now 1\" the second; "
              "the long lines split into phrases as in \"Lift up your voices now 1\"; named Verse 1 and Chorus; \"You\" with a "
              "capital for the Lord; the full stops taken out."],
     check=["\"All for it, all to Him\" is as typed in both copies. Is that right?",
            "Is \"We worship, we praise You\" part of this song, or a short song sung before it?"])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "Wene Nu Vwe Ghogho (Join Me Rejoice in Thanksgiving)",
     [P("Chorus", "Wene nu vwe ghogho\nWa re emo Oghene imoni", "Wene nu vwe ghogho we biko\nWe ne nu vwe kpevwe Oghene me",
        "Imoni me, we ne nu vwe ghogho\nUdu rakpo kese bru vwe eh", "Kidie me vor Oghene me je eror",
        notes=["Meaning: Join me rejoice in thanksgiving; All you children of God, my brethren",
               "Meaning: Please join me rejoice in thanksgiving, please; Help me give thanks to my God",
               "Meaning: My brethren, join me rejoice in thanksgiving; Nothing scares in this life"])],
     None,
     changes=["The empty slides taken out and the lines put two to a slide; the English meanings (part names in your copy, each "
              "just after its line) put in the notes; \"Vwe\" and \"Kese\" in small letters."],
     check=["I took each part name as the meaning of the line just before it (so \"Wa re emo Oghene imoni\" = \"All you children "
            "of God, my brethren\"). Is that right? \"Kidie me vor Oghene me je eror\" has no meaning in your copy.",
            "Which language is this (Urhobo?), and should the English meanings be on the screens?", ONLY])

# 22 ----------------------------------------------------------------------------------------------------------
song(22, "We've Come to Draw",
     [P("Chorus", "We've come to draw\nDraw, draw", "Draw from You again\nEhe ehe"),
      P("Verse 1", "I've come to draw\nDraw, draw", "Draw from You again\nIye eh iyeh eh", "We've come to draw\nFrom Your well, Jesus",
        "Draw from You again\nIye eh iyeh eh"),
      P("Bridge", "Lord, I've come to draw\nYesterday is gone", "Today I'm in need\nI want to draw from You again",
        "I want to draw from You again")],
     ["Chorus", "Verse 1", "Chorus", "Bridge", "Bridge"],
     changes=["The first two slides, typed again after Verse 1, named Chorus and written once; the \"Lord, I've come to draw\" "
              "part, typed 2 times, named Bridge and written once; the order saved; curly apostrophes made straight."],
     check=["I named \"We've come to draw\" the Chorus and \"Lord, I've come to draw\" the Bridge. Tell me if it is the other "
            "way round.", ONLY])

# 23 ----------------------------------------------------------------------------------------------------------
JB = "You are Jesus, what a beauty to behold"
song(23, "What a Beauty to Behold",
     [P("Verse 1", "What a beauty to behold\nSuch a wonder we adore", JB,
        "You are my High Priest, You are my Messiah\nThe One with eyes of fire", JB,
        "You are altogether lovely\nYou are the Bridegroom of the church", JB),
      P("Chorus", "There is no other God like You\nNo one can save but You", "Lord, in You I live\nMove and have my being", JB),
      P("Verse 2", "You are the message of the Father\nYou are the hope of all the world", JB,
        "You are Alpha and Omega\nThe Lion and the Lamb", "You are Jesus\nWhat a beauty to behold"),
      P("Verse 3", "You are my Source and You are my Sustainer\nMy Lover and my King", "You're Jesus, such a beauty to behold",
        "You are my heart, my one desire\nMy Saviour and my Friend", "You are Jesus, Jesus, Jesus\nWhat a beauty to behold")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus"],
     added=["altogether"],
     changes=["The three copies are one song: made from \"What a Beauty to Behold_\"; its title slide and the lines copied in "
              "from a lyrics website (\"See upcoming pop shows\", \"You might also like\", other songs' and artists' names) taken "
              "out.",
              "The chorus, typed after every verse, written once and the order saved; long lines split into phrases; \"&\" "
              "written \"and\" (\"Alpha & And Omega\" written \"Alpha and Omega\"); \"all together\" written \"altogether\" "
              "(added_words); the spaces before commas taken out."],
     check=[NODETAILS])

# 24 ----------------------------------------------------------------------------------------------------------
song(24, "What a Friend We Have in Jesus",
     [P("Verse 1", "What a friend we have in Jesus\nAll our sins and griefs to bear!", "What a privilege to carry\nEverything to God in prayer!",
        "O what peace we often forfeit\nO what needless pain we bear", "All because we do not carry\nEverything to God in prayer!"),
      P("Verse 2", "Have we trials and temptations?\nIs there trouble anywhere?", "We should never be discouraged\nTake it to the Lord in prayer!",
        "Can we find a friend so faithful\nWho will all our sorrows share?", "Jesus knows our every weakness\nTake it to the Lord in prayer!"),
      P("Verse 3", "Are we weak and heavy laden\nCumbered with a load of care?", "Precious Savior, still our refuge\nTake it to the Lord in prayer!",
        "Do your friends despise, forsake you?\nTake it to the Lord in prayer!", "In His arms He'll take and shield you\nYou will find a solace there")],
     None,
     details={"author": "Joseph M. Scriven", "year": "1855"},
     changes=["One long group split into Verse 1-3; \"1\" taken out of the title; \"His\" and \"He'll\" with a capital for the "
              "Lord; the commas, semicolons, full stop and \"--\" at the ends of lines taken out.",
              "Checked on hymnary.org: Joseph M. Scriven, 1855, public domain. The three verses match the church's copy (its "
              "\"you/your\" wording, as in Worship and Rejoice, 2003)."],
     check=[])

# 25 ----------------------------------------------------------------------------------------------------------
song(25, "What a Mighty God We Serve",
     [P("Chorus", "What a mighty God we serve\nWhat a mighty God we serve", "Heaven and earth adore Him\nAngels bow before Him",
        "What a mighty God we serve")],
     None,
     changes=["The two copies are one song: made from \"What a mighty God we serve\" (\"What a mighty God we serve 1\" has the same "
              "lines with empty slides); \"Him\" with a capital for the Lord."],
     check=[])

# 26 ----------------------------------------------------------------------------------------------------------
song(26, "What Manner of Man Is Jesus",
     [P("Chorus", "What manner of man is Jesus?\nHallelujah"),
      P("Vamp", "Hallelujah, hallelujah, amen\nHallelujah, hallelujah, amen")],
     ["Chorus", "Chorus", "Vamp"],
     changes=["The two copies are one song: the chorus from \"What manner of man is Jesus 1\" (typed 2 times: written once and "
              "the order saved), the Vamp from \"_ What manner of man is jesus-\"; that copy's title slides (the first line with "
              "\"- hallelujah\", the same line in capitals) and \"Halleluyah!\" taken out."],
     check=[ONLY])

# 27 ----------------------------------------------------------------------------------------------------------
song(27, "What the Lord Has Done for Me (I Cannot Tell It All)",
     [P("Chorus", "What the Lord has done for me\nI cannot tell it all"),
      P("Verse 1", "He saved me and washed me with His blood", "So I can shout, hallelujah\nI can shout, hallelujah",
        "I can shout\nPraise the Lord")],
     ["Chorus", "Chorus", "Chorus", "Verse 1"],
     changes=["The two copies are one song: the chorus, typed 3 times, written once and the order saved; \"His\" with a capital "
              "for the Lord; the dots taken out."],
     check=["\"What the Lord has done for me\" has \"washed me with His blood\", the other copy \"washed me in his blood\". Used "
            "\"with\". Which is right?", ONLY])

# 28 ----------------------------------------------------------------------------------------------------------
song(28, "What Would I Do Without Your Love",
     changes=["No changes to the words."],
     check=[ONLY])

# 29 ----------------------------------------------------------------------------------------------------------
song(29, "What You've Done for Me (Onye Oma)",
     [P("Verse 1", "What You've done for me\nI'm gonna tell the whole world", "I'm gonna let no rock\nTake my place",
        "Chukwun n'ememma\nGood God"),
      P("Chorus", "Onye oma\nGood God")],
     ["Verse 1", "Chorus", "Chorus"],
     changes=["The last slide, typed 2 times, written once and the order saved."],
     check=["Is \"Chukwun n'ememma\" spelled right? Kept as typed.", ONLY])

# 30 ----------------------------------------------------------------------------------------------------------
song(30, "I'll Be Somewhere Listening (When He Calls Me I Will Answer)",
     [P("Verse 1", "When He calls me I will answer\nWhen He calls me I will answer",
        "When He calls me I will answer\nI'll be somewhere list'ning for my name"),
      P("Chorus", "I'll be somewhere list'ning\nI'll be somewhere list'ning", "I'll be somewhere list'ning for my name\nOh, I'll be somewhere list'ning",
        "I'll be somewhere list'ning\nI'll be somewhere list'ning for my name"),
      P("Verse 2", "With a glad heart I will answer\nWith a glad heart I will answer",
        "With a glad heart I will answer\nI'll be somewhere list'ning for my name"),
      P("Verse 3", "When He calls you, will you answer?\nWhen He calls you, will you answer?",
        "When He calls you, will you answer?\nSomewhere list'ning, list'ning for your name"),
      P("Chorus 2", "You'll be somewhere list'ning\nYou'll be somewhere list'ning",
        "You'll be somewhere list'ning for your name\nYou'll be somewhere list'ning",
        "You'll be somewhere list'ning\nYou'll be somewhere list'ning for your name")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus 2"],
     changes=["Title: hymnary.org lists this song as \"I'll Be Somewhere, Listening\"; the church's first line kept in brackets. "
              "Hymnals credit it differently (Eduardo J. Lango, 1932, or a traditional American spiritual), so no writer is "
              "filled in and the church's words are kept.",
              "One long group split into Verse 1-3, the Chorus and Chorus 2 (\"You'll be somewhere\"); the verse numbers (\"1\", "
              "\"2\", \"3\") taken off the title and slides; the chorus, typed after Verse 1 and Verse 2, written once and the "
              "order saved; \"somwhere\" written \"somewhere\"; \"He\" with a capital for the Lord; the commas, semicolons and "
              "full stops at the ends of lines taken out; an empty slide taken out."],
     check=[])

# 31 ----------------------------------------------------------------------------------------------------------
song(31, "When He Died, We Died with Him",
     [P("Intro", "When He died, we died with Him\nWhen He was buried, we were buried with Him",
        "And when He rose again, we live and rose with Him\nWave your hands and worship Him"),
      P("Verse 1", "Lamb of God who was slain\nBuried and rose in victory", "Prince of Peace, Morning Star\nA King whose kingdom never ends"),
      P("Chorus", "Thou art worthy, El-Shaddai\nGod Almighty, the strong and breasted One", "Great Jehovah, I am, I am\nYou are the Most High God")],
     ["Intro", "Verse 1", "Chorus", "Verse 1", "Verse 1"],
     changes=["The two copies are one song: made from \"[Intro]\" (its parts and sung order; the file name is not the title); "
              "\"Verse\" named Verse 1; \"Prince of Peace, Morning Star\" with capitals as in the other copy."],
     check=["\"[Intro]\" sings the verse 2 times at the end, after the chorus. Is the chorus sung again after it?",
            "\"We live and rose with Him\" and \"the strong and breasted One\" are as typed in both copies. Are they right?"])

# 32 ----------------------------------------------------------------------------------------------------------
song(32, "When I Look Around (Odogwu Wonder)",
     [P("Verse 1", "When I look around\nThe things You have done for me", "It makes me wonder\nThe things You do",
        "The things You do\nThe things You do for me", "E make me wonder"),
      P("Chorus", "Odogwu wonder\nOdogwu wonder", "The things You do for me\nE make me wonder",
        notes=["Everyone sings (\"Chorus - All\" in your copy)"]),
      P("Verse 2", "You open doors for me\nYou give me victory", "You give me miracles\nYou make me happy",
        "You make me whole\nYou make me sing again", "You make me shout again", notes=["Lead and ad-libs (as in your copy)"]),
      P("Bridge", "Odogwu! (Wonder!)\nYou are the wonder! (Wonder!)", "Odogwu! (Wonder!)\nMighty God! (Wonder!)",
        "You are great! (Wonder!)\nOdogwu! (Wonder!)", notes=["Chant, increasing tempo and intensity (as in your copy)"]),
      P("Outro", "Oh, I testify, I testify\nThe things You do for me, e make me wonder", "I glorify Your name\nI give You praise",
        "Odogwu wonder!", notes=["Ad-libs and musical vamp (as in your copy)"])],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Chorus", "Bridge", "Chorus", "Chorus", "Outro"],
     changes=["The part names in your copy (\"Chorus - All\", \"Verse 2 - Lead/Ad-libs\", \"Bridge/Chant\", \"Outro - Ad-libs "
              "and musical vamp\") made Chorus, Verse 2, Bridge and Outro, with the singer and music directions in the notes "
              "(the draft had them as meanings); \"C increasing tempo and intensity\" (a direction typed on a slide) taken off "
              "the slide and put in the notes.",
              "The chorus, typed 2 times in each chorus part and 2 times at the end of the bridge, written once and the order "
              "saved; \"You\" and \"Your\" with a capital for the Lord."],
     check=["Is this the song's real title? I did not find it online, so it is named by its first line and its hook."])

# 33 ----------------------------------------------------------------------------------------------------------
song(33, "When I Look Into Your Holiness",
     [P("Verse 1", "When I look into Your holiness\nWhen I gaze into Your loveliness (Your loveliness)",
        "When all things that surround become shadows\nIn the light of You (In the light of You)",
        notes=["The last time the singers also echo \"Your holiness\" (as in your copy)",
               "The last time the singers also echo \"Become shadows\" (as in your copy)"]),
      P("Verse 2", "When I've found the joy of reaching Your heart\n(Reaching Your heart)",
        "When my will becomes enthroned in Your love\n(Enthroned in Your love)",
        "When all things that surround become shadows\nIn the light of You (Light of You)"),
      P("Chorus", "I worship You\nI worship You (I worship You)", "Worship You, it's the reason\nThe reason I live is to worship You (Worship You)",
        "I worship You (You are my God)\nI, I worship You (You)", "The reason I live is to worship You (You)"),
      P("Tag", "In the light of You, oh")],
     ["Verse 1", "Verse 2", "Chorus", "Verse 1", "Tag"],
     details={"author": "Wayne Perrin, Cathy Perrin", "year": "1980"},
     changes=["Title and writers: \"When I Look into Your Holiness\" by Wayne and Cathy Perrin, 1980 (hymnary.org); the file name "
              "\"[Verse 1]\" is not the title.",
              "Verse 1, typed again at the end, written once and the order saved; the extra echoes of the last time (\"Your "
              "holiness\", \"Become shadows\") put in the notes; the last line, \"In the light of You, oh\", named Tag; long lines "
              "split into phrases (the echoes of Verse 2 on lines of their own)."],
     check=[])

# 34 ----------------------------------------------------------------------------------------------------------
song(34, "When I Look Over the Years (Ka Anyi Kelee Ya)",
     [P("Verse 1", "When I look over the years\nI cannot help but marvel",
        "I have seen Your hand guiding me through it all\nAnd showing me the way",
        "You have been my help in ages past\nAnd our hope for tomorrow", "You who began this good work\nWill surely take me to the very end",
        "For the Lord is my keeper and He is my shade\nMy glory, Jehovah, You lift my head"),
      P("Chorus", "Ka anyi kelee ya (Come let us praise Him)\nKa anyi kelee nu ya (Come let us praise Him now)",
        "Maka ihe oma (For all the good)\nIhe ahu nke omere (The good things He has done)")],
     None,
     changes=["The long lines split into phrases; named Verse 1 and Chorus (Igbo, with the English meanings that were on the "
              "slides); the missing \")\" after \"(The good things he has done\" put back; \"You\", \"Your\", \"He\" and \"Him\" "
              "with a capital for the Lord."],
     check=["The Igbo chorus (\"Ka anyi kelee ya\") is also the chorus of the song \"Come on Everybody\". Is it sung with this "
            "song, or is it another song sung after it?", ONLY])

# 35 ----------------------------------------------------------------------------------------------------------
song(35, "When I Say Hallelujah, What Do You Say",
     [P("Chorus", "When I say hallelujah eh\nWhat do you say o", "Eh, hallelujah eh\nAmen, amen",
        notes=["Tenor melody (as in your copy)"])],
     None,
     changes=["\"4.\" and \"( tenor melody)\" taken out of the title; the first slide (the title with \"tenor melody\") taken out "
              "and \"tenor melody\" put in the notes; the long line split into two phrases."],
     check=["Is this a call and response (the leader sings \"When I say hallelujah eh, what do you say o\", everyone answers "
            "\"Eh, hallelujah eh, amen, amen\")?", ONLY])

# 37 ----------------------------------------------------------------------------------------------------------
song(37, "When I Think of the Goodness of Jesus",
     [P("Chorus", "When I think of the goodness of Jesus\nAnd what He has done for me",
        "My very soul shall shout out, \"Hallelujah!\"\nPraise God for saving me")],
     None,
     changes=["Four one-line slides put two to a slide; \"He\" with a capital for the Lord; the commas and full stop at the ends "
              "of lines taken out."],
     check=[ONLY])

# 38 ----------------------------------------------------------------------------------------------------------
song(38, "Holy Ground (When I Walked Through the Door)",
     [P("Verse 1", "When I walked through the door\nI sensed His presence", "And I knew this was a place\nWhere love abounds",
        "For this is a temple\nJehovah God abides here", "And we are standing in His presence\nOn holy ground"),
      P("Chorus", "We are standing on holy ground\nAnd I know that there are angels all around",
        "Let us praise Jesus now\nWe are standing in His presence on holy ground"),
      P("Verse 2", "In His presence\nThere is joy beyond measure", "And at His feet\nPeace of mind can still be found",
        "If you have a need\nI know He has the answer", "Just reach out and claim it\nFor you are standing on holy ground")],
     None,
     details={"author": "Geron Davis", "year": "1983"},
     changes=["Title: the song is \"Holy Ground\" by Geron Davis (words 1983, hymnary.org); the church's first line kept in "
              "brackets.",
              "The two copies are one song: made from \"When I walked through the door 1\" (its Verse 1 and chorus); the chorus "
              "slides split so that no phrase runs across two slides; the \"In His presence\" part named Verse 2."],
     check=["Your copies sing the chorus once, between the verses. Is it sung again after Verse 2?"])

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
safejson.dump(B, os.path.join(HERE, "batch-33.json"))
safejson.dump({"left_out": LEFT_OUT, "review": REVIEW}, os.path.join(HERE, "batch-33-left-out.json"))
print(len(B), "songs (2 merged into others, 1 copy of a batch-4 song waiting for the user)")
