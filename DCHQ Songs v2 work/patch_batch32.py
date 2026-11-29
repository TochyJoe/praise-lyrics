"""The hand corrections for batch 32, applied on top of the automatic draft (draft_chunks.py -> batch-32-draft.json).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch32.py  -> reads the saved draft batch-32-draft.json and rewrites batch-32.json and
batch-32-left-out.json, so it can be re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

B = json.load(open(os.path.join(HERE, "batch-32-draft.json"), encoding="utf-8"))
assert len(B) == 37 and B[0]["from"] == ["There’s a call comes ringing o.pro"] \
    and B[36]["from"] == ["We are victorious, yes.pro"], "batch-32-draft.json is not the expected draft"
assert B[13]["from"] == ["To God most high.pro"] and B[8]["from"] == ["CHORUS.pro"] and B[35]["from"][0] == "Call We are singing unto to th.pro"
MERGED = [8, 15, 17, 25, 35]
LEFT = {13: "a second copy of the chorus of \"Most High (Hallelujah to God Most High)\" (batch 7: \"Hallelujah, to God Most "
            "High\"); it has no other lines, so it adds nothing; not copied twice"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = []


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
CAPS = "Normal capitals; \"You\" and \"Your\" with a capital for the Lord; commas and full stops at the ends of lines taken out."
STRONG = "Still a strong tower, still a strong tower"

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "Send the Light (There's a Call Comes Ringing)",
     [P("Verse 1", "There's a call comes ringing o'er the restless wave\n\"Send the light! Send the light!\"",
        "There are souls to rescue, there are souls to save\nSend the light! Send the light!"),
      P("Chorus", "Send the light, the blessed Gospel light\nLet it shine from shore to shore!",
        "Send the light, and let its radiant beams\nLight the world forevermore!"),
      P("Verse 2", "We have heard the Macedonian call today\n\"Send the light! Send the light!\"",
        "And a golden off'ring at the cross we lay\nSend the light! Send the light!"),
      P("Verse 3", "Let us pray that grace may everywhere abound\n\"Send the light! Send the light!\"",
        "And a Christlike spirit everywhere be found\nSend the light! Send the light!"),
      P("Verse 4", "Let us not grow weary in the work of love\n\"Send the light! Send the light!\"",
        "Let us gather jewels for a crown above\nSend the light! Send the light!")],
     None,
     details={"author": "Charles H. Gabriel", "year": "1890"},
     changes=["One long group split into Verse 1-4 and the Chorus (the refrain); commas and semicolons at the ends of lines "
              "taken out; curly quotes made straight.",
              "Title: the hymn is \"Send the Light\" (Charles H. Gabriel, 1890, now public domain).",
              "Checked on hymnary.org: all four verses match your copy. The hymnary.org text has a different second half of "
              "the refrain (see the check list); your words kept."],
     check=["Your copy has the refrain once, after Verse 1; hymnals sing it after every verse. Should I save the order "
            "Verse 1, Chorus, Verse 2, Chorus, Verse 3, Chorus, Verse 4, Chorus? (Now the operator jumps back to the Chorus.)",
            "Your refrain ends \"Send the light, and let its radiant beams, light the world forevermore\"; the hymnary.org "
            "text repeats \"Send the light, the blessed Gospel light\" there instead. Kept your words."])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "God Problems (There's Just Some Problems Only God Can Fix)",
     [P("Verse 1", "There's just some problems only God can fix\nAll of these trials wore me down to this",
        "I've seen it happen time and time again\nThere's just some problems only God can fix"),
      P("Verse 2", "There's just some battles flesh and blood can't win\nThere'll be some moments that just don't make sense",
        "Can't see it now, but I'm still convinced\nThere's just problems only God can fix"),
      P("Chorus", "Not by power, not by might\nBy the Spirit of the living", "Spirit of the living God",
        "Not my battle, not my fight\nBy the Spirit of the living", "Spirit of the living God"),
      P("Verse 3", "I've seen a breakthrough that I can't explain\nI found a healing hidden in my pain",
        "I know a dead man that once robbed the grave\nI've seen some breakthroughs and I will again"),
      P("Bridge", "My fortress, my refuge\n" + STRONG, "My helper, defender\n" + STRONG,
        "O-o-oh, someone let the people know\nAnything is possible", "No weapon will prosper\n" + STRONG),
      P("Bridge 2", "My fortress, my refuge\n" + STRONG, "My helper, defender\n" + STRONG,
        "O-o-oh, someone let the devil know\nTell him that he's gotta go", "No weapon will prosper\n" + STRONG),
      P("Outro", "O-o-oh, someone let the devil know\nTell him that he's gotta go", "No weapon will prosper\n" + STRONG)],
     ["Verse 1", "Verse 2", "Chorus", "Verse 3", "Chorus", "Bridge", "Bridge 2", "Chorus", "Bridge", "Bridge 2", "Outro"],
     details={"artist": "Maverick City Music"},
     added=["breakthrough", "dead"],
     changes=["Title: the song is \"God Problems\" (Maverick City Music; MultiTracks and an Air1 article).",
              "The chorus, typed inside Verse 3 and the Bridge, written once and the order saved; the bridge's two halves "
              "(\"let the people know\" and \"let the devil know\") made Bridge and Bridge 2; the last three slides made the "
              "Outro; empty slides taken out; the chorus slides split so no phrase runs across two slides.",
              "\"breakthrough\" and \"dead\" in Verse 3 were typed with a look-alike letter from another alphabet: written "
              "with normal letters (added_words)."],
     check=["Verse 2 ends \"There's just problems only God can fix\" (as typed). Should it be \"There's just some problems\"?"])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "Breathe (Let Everything That Has Breath)",
     [P("Verse 1", "This goes out to the worried\nThis goes out to the stressed",
        "Sorting out a million thoughts running through your head", "To everyone that's waiting\nFor better days ahead",
        "Tired and frustrated and leaving words unsaid\nPlease don't hold your breath"),
      P("Chorus", "Just breathe\n'Cause it's a miracle we can breathe",
        "There's power in the way that we breathe\nRelease your heavy burdens",
        "And let everything that has breath, praise the Lord\nThis is why we have breath, so praise the Lord",
        notes=["Your copy adds echoes when it is sung again: (It's a miracle), (C'mon, release the breath of God)", "",
               "Echo the first time: (Praise, praise, praise)"]),
      P("Verse 2", "Sometimes you're in the desert\nSometimes you feel the pain",
        "Sometimes He calms a storm and sometimes He lets it rain\nPlease don't hold your breath"),
      P("Tag", "Somebody praise the Lord\nPraise the Lord"),
      P("Bridge", "And I can feel my lungs\nTaking air again", "Just breathing, I'm breathing in oxygen",
        "And I can feel my strength\nIt's coming back again", "Breathing, breathing in oxygen",
        notes=["Sung 3 times, with echoes", "", "", "Leader: Say it y'all, say, \"I can feel my lungs, yeah\""]),
      P("Bridge 2", "I can feel my heart\nThere it goes again", "It's beating, I'm breathing in oxygen",
        notes=["Sung 2 times"]),
      P("Verse 3", "When everything is happy, I praise the Lord\nBless the Lord in all times",
        "Praise Him continually\nContinually be in my lungs", "Always, always\nFrom the mountain to the valley"),
      P("Vamp", "I will bless the Lord\nOh, my soul", "And all that is within me", notes=["Sung 3 times"]),
      P("Vamp 2", "I'm gonna praise the Lord\nPraise the Lord", "I'm gonna praise the Lord",
        "If I have breath, I'm gonna praise the Lord\nPraise the Lord", "I'm gonna praise the Lord\nIf I have breath",
        notes=["Echo after each line: (Praise the Lord)"]),
      P("Chorus 2", "So let everything that has breath, praise the Lord\nThis is why we have breath, praise the Lord",
        notes=["Sung 2 times; the second time with (This is why we're breathing, this is why we're living)"]),
      P("Outro", "That means\nI won't use it to complain", "I won't use it to whine all day\nI won't use it to hate",
        "I have a better purpose for my breath", "I'm breathing to worship\nI'm breathing to believe",
        "I'm breathing to tell my testimony", "Oh, that's why I have breath\nThis is why we have breath", "To praise the Lord",
        "Any other use of it\nIs beneath it", "So praise the Lord",
        "Some of the ways that I've used it\nI realized they weren't worth it", "The reason I'm here today is to praise the Lord")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Chorus", "Tag", "Bridge", "Bridge", "Bridge", "Bridge 2", "Bridge 2",
      "Verse 3", "Vamp", "Vamp", "Vamp", "Vamp 2", "Chorus 2", "Chorus 2", "Outro"],
     details={"author": "Chandler Moore, Doe Jones, Jonathan McReynolds, Pat Barrett",
              "artist": "Maverick City Music (with Jonathan McReynolds and DOE)", "year": "2021"},
     changes=["Title: the song is \"Breathe\" by Maverick City Music with Jonathan McReynolds and DOE (2021; Wikipedia); "
              "your file was named \"Let everything that has breath\", so that is in brackets.",
              "One long group (a lyrics page pasted in) split into Verse 1-3, Chorus, Tag, Bridge, Bridge 2, Vamp, Vamp 2, "
              "Chorus 2 and Outro; each part written once and the sung order saved; slides of 3-5 lines made 1-2 lines.",
              "The echoes in brackets (backing singers' repeats such as \"(Taking air again)\", \"(Praise the Lord)\") left off the "
              "slides and described in the notes; when the chorus comes back your copy types \"This is a miracle\" / "
              "\"It's a miracle\" for \"'Cause it's a miracle\": the first chorus is used each time.",
              "\"He let's it rain\" written \"He lets it rain\"; \"ya, ,ya, ay\" (an ad-lib) left off."],
     check=["The Outro (\"That means, I won't use it to complain...\") is spoken in the recording. Keep it on the screens?",
            "The echoes are in the notes, not on the slides. Should any of them show on the screens?"])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "This Is Holy Moment",
     [P("Verse 1", "This is holy moment\nWhen God walks in on us", "Every gaze is on\nThe Lion and the Lamb"),
      P("Instrumental", ""),
      P("Chorus", "When the glory comes\nThere'll be no words to say", "Oh-oh, oh-oh",
        notes=["Echo: (Oh-oh, oh-oh)", "Echo the second time: (When the glory comes)"])],
     ["Verse 1", "Verse 1", "Instrumental", "Verse 1", "Verse 1", "Chorus", "Chorus", "Chorus", "Chorus"],
     changes=["The two copies are one song: made from \"This is Holy Moment\" (it marks the instrumental interlude); each part "
              "written once and that copy's sung order saved (the verse 2 times, the interlude, the verse 2 times, the chorus "
              "4 times); one blank Instrumental slide; the echoes in brackets in the notes.",
              "Normal capitals (\"Holy Moment\", \"Glory\")."],
     check=["\"This is holy moment\" is as typed in both copies. Is the line \"This is a holy moment\"? I did not find this "
            "song online, so there are no details.",
            "Your other copy (\"This is holy moment 1\") sings the verse again after the chorus and then the chorus many "
            "times. The order of \"This is Holy Moment\" is saved. Is that right?"])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "This Is My Story (You Are Worthy of My Worship)",
     [P("Verse 1", "This is my story\nYou are my song", "All day, all night\nI will sing of Your faithfulness",
        notes=["Sung 2 times"]),
      P("Pre-Chorus", "From my spirit\nTo my soul", "Until my voice\nRe-echoes"),
      P("Chorus", "You are worthy of my worship\nWorthy of my praise"),
      P("Vamp", "Halle halle halle lu yah\nHalle halle halle lu yah",
        notes=["In \"May I never lose my chant\": Halle halle lu yah; in two copies one \"Hallelujah\""]),
      P("Bridge", "May I never lose my chant\nYou are worthy of my worship", "Worthy of my praise",
        notes=["Only in \"May I never lose my chant\", where it comes first, before \"From my spirit\""])],
     None,
     changes=["The four copies are one song (same \"From my spirit, to my soul... You are worthy of my worship\" part): the "
              "words from \"This is my story 2\" (the fullest), the \"May I never lose my chant\" lines from that copy.",
              "Each part written once and named; the copies sing them in different orders, so no order is saved (the "
              "operator jumps); normal capitals; \"Your\" with a capital for the Lord."],
     check=["Your copies start differently: three with \"This is my story, You are my song\", one with \"May I never lose my "
            "chant\". Where is \"May I never lose my chant\" sung (now the Bridge)?",
            "I did not find this song online. Do you know its title?"])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "This Is the Day (That the Lord Has Made)",
     [P("Verse 1", "This is the day, this is the day\nThat the Lord has made, that the Lord has made",
        "We will rejoice, we will rejoice\nAnd be glad in it, and be glad in it",
        "This is the day that the Lord has made\nWe will rejoice and be glad in it",
        "This is the day, this is the day\nThat the Lord has made"),
      P("Verse 2", "We are the sons, we are the sons\nOf the living God, of the living God",
        "We will rejoice, we will rejoice\nAnd be glad in Him, and be glad in Him",
        "We are the sons of the living God\nWe will rejoice and be glad in Him",
        "We are the sons, we are the sons\nOf the living God")],
     None,
     details={"author": "Les Garrett", "year": "1967"},
     changes=["The two copies are one song: made from \"This is the day, this is the d\" (both verses); \"THIS IS THE DAY_\" "
              "has Verse 1 only, with \"I will rejoice\", and a title slide.",
              "Split into Verse 1 and Verse 2; the empty slide between them taken out; phrases split across slides put back "
              "together; full stops and commas at the ends of lines taken out.",
              "Title and writer: \"This Is the Day\", Les Garrett, 1967 (hymnary.org)."],
     check=["One copy sings \"I will rejoice\", the other \"We will rejoice\". Used \"We will rejoice\". Is that right?"])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "This Is the Ladder in the Spirit",
     [P("Verse 1", "This is the ladder in the spirit\nMy gateway to the heavens",
        "My connection to the Father\nMy worship brings me face to face"),
      P("Chorus", "I worship the One\nWho sits upon the throne", "Until I am changed\nTo same image as He is"),
      P("Bridge", "Let my worship rise\nLet my worship rise")],
     ["Verse 1", "Chorus", "Verse 1", "Chorus", "Chorus", "Chorus", "Bridge", "Chorus", "Chorus", "Chorus", "Chorus",
      "Chorus", "Chorus"],
     changes=["Each part written once and the sung order saved (the chorus 3 times, then 6 times after \"Let my worship rise\"); "
              "six empty slides taken out; \"Face to face\", typed on a slide of its own the second time, kept on the verse "
              "slide; normal capitals; \"Father\", \"One\" and \"He\" with a capital for the Lord."],
     check=["\"To same image as He is\" is as typed. Should it be \"To the same image\"?",
            "The first time, your copy has \"Until I am changed\" 2 times after \"I worship the One\". Is that right?", ONLY])

# 7 (+8) ------------------------------------------------------------------------------------------------------
song(7, "This Kind God Oh (I Never See Your Type)",
     [P("Chorus", "This kind God oh\nI never see Your type oh", "This kind of God oh\nBlessed be Your holy name"),
      P("Verse 1", "In time of wahala\nWhen I dey halla", "Baba no dey leave me lailai\nE dey gimme strength and power",
        "See, no wonder I dey call am my Messiah", "Jehovah no dey tire\nE no dey sleep",
        "E no dey slumber\nWe say which kind God be this eeh?"),
      P("Pre-Chorus", "This your papa na good God oo\nSing this kind God eeh"),
      P("Verse 2", "In time of trials and temptation\nWhen I dey for state of confusion",
        "I no dey get any tension\nBecause my papa dey gimme the protection",
        "Time don go for celebration\nNaso people gather", "Dem gather from all the nation\nDem dey say which kind God be this oh")],
     ["Chorus", "Chorus", "Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "Pre-Chorus", "Chorus"],
     merge=[8],
     details={"artist": "Henrisoul and Gabriel Eziashi"},
     changes=["The two copies are one song: made from \"CHORUS\" (chorus and two verses); \"This kind God 1\" has the chorus only.",
              "The chorus (marked \"(x2)\" the first time) and the \"This your papa na good God\" lines, typed at the end of "
              "each verse, written once and the order saved; the \"(x2)\" and the stray full stops taken off the slides; "
              "\"See…\" written \"See,\" and the dots at the ends of lines taken out.",
              "Title: \"This Kind God Oh\" by Henrisoul and Gabriel Eziashi (a lyrics page). \"Your\" with a capital for the Lord."],
     check=["\"This kind God 1\" sings the second chorus line \"This kind God\" and \"Your Holy name\"; \"CHORUS\" has \"This "
            "kind of God oh\". Kept \"This kind of God oh\". Is that right?"])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "This Life That I Have",
     [P("Verse 1", "This life that I have\nIs the life of God in me", "This life that I have\nIs the life of Christ",
        "This joy that I have\nIs the joy of the Holy Ghost"),
      P("Chorus", "I'm the image of the loving God\nHe gave me a priceless gift, the Holy Ghost",
        "Through me God is revealed\nI am saved eternally in Christ"),
      P("Bridge", "Zoe\nZoe", "I have zoe\nI have zoe", "The Spirit of God lives inside of me")],
     ["Verse 1", "Chorus", "Chorus", "Bridge"],
     changes=["The chorus, typed 2 times, written once and the order saved; the \"Zoe\" part named Bridge; normal capitals."],
     check=["\"Is the life of Christ\" is as typed. Is something missing (\"the life of Christ in me\")?", ONLY])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Thou Art Worthy",
     [P("Chorus", "Thou art worthy, Thou art worthy\nThou art worthy, O Lord",
        "Thou art worthy to receive glory\nGlory and honor and power",
        "For Thou hast created, hast all things created\nFor Thou hast created all things",
        "And for Thy pleasure they are created\nThou art worthy, O Lord")],
     None,
     details={"author": "Pauline Michael Mills", "year": "1963"},
     changes=["The two copies are the same: made from \"Thou art worthy, Thou art wort 1\" (two lines a slide).",
              "Full stops, commas and semicolons at the ends of lines taken out; the cut-off title made whole.",
              "Title and writer: \"Thou Art Worthy\", Pauline Michael Mills, 1963 (hymnary.org)."],
     check=[])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "As He Is, So Are We (Though Darkness Comes)",
     [P("Verse 1", "Though darkness comes, no fear will overwhelm\nHis love has rescued me",
        "His blood was shed and death was overcome\nHe won the victory", "Jesus won the victory"),
      P("Chorus", "As He is, so are we\nThe resurrection life is in me",
        "As He is, so are we\nThe resurrected Christ lives in me", "The resurrected Christ lives in me",
        notes=["", "", "The last time: sung 2 times"]),
      P("Verse 2", "He bore my grief and carried all my pain\nHis stripe has made me whole",
        "Seated in Christ, my fears they fade away\nHe has the final say", "Jesus has the final say"),
      P("Bridge", "Your name exalted\nFrom earth to heaven", "Your grace and truth declared\nThrough every generation",
        "Your word is spoken\nThe grave is shaken", "The blind shall see again\nThe captives set free")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Bridge", "Chorus"],
     details={"author": "Jen Tan, Karen Lim, Khek Chyan Gan", "artist": "New Creation Worship"},
     changes=["Title and writers: \"As He Is, So Are We\" by New Creation Worship (MultiTracks).",
              "Text pasted from a lyrics website: the website's own lines (\"See upcoming pop shows\", \"Get tickets for your "
              "favorite artists\", \"You might also like\", other songs' names and an artist's name) taken out.",
              "Each part written once and the sung order saved (the bridge 2 times)."],
     check=["\"His stripe has made me whole\" is as typed. Should it be \"His stripes\"?"])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Through the Fire, Through the Storm",
     [P("Chorus", "Through the fire, through the storm\nI will stand in Your word"),
      P("Verse 1", "Jesus my victory, Jesus my song\nYou are my victory, You are my song"),
      P("Tag", "Hallelujah, hallelujah!"),
      P("Bridge", "I have overcome, I am winning everyday\nI have overcome, I am winning everyday")],
     ["Chorus", "Chorus", "Verse 1", "Tag", "Chorus", "Chorus", "Verse 1", "Verse 1", "Bridge"],
     changes=["Each part written once and the sung order saved (the draft's Verse 2 was a copy of Verse 1); \"Your\" and "
              "\"You\" with a capital for the Lord."],
     check=[ONLY])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "To Him Who Sits on the Throne",
     [P("Chorus", "To Him who sits on the throne\nAnd unto the Lamb", "Be blessing and glory\nAnd honor and power", "Forever",
        notes=["Your copy has a part named \"repeat\" (an empty slide) after this slide"])],
     None,
     details={"author": "Debbye Graafsma", "year": "1984"},
     changes=["The empty slide in the part named \"repeat\" taken out (the note says where it was); \"To him who sits / On "
              "the throne\" put on one line; \"Him\" and \"Lamb\" with a capital for the Lord.",
              "Title and writer: \"To Him Who Sits on the Throne\", Debbye Graafsma, 1984 (hymnary.org)."],
     check=["Your copy has a part named \"repeat\" after the first slide. Is \"To Him who sits on the throne, and unto the "
            "Lamb\" sung 2 times?"])

# 16 ----------------------------------------------------------------------------------------------------------
TOBE = "Tobechukwu, He has done it for me"
song(16, "Tobechukwu (Praise God)",
     [P("Chorus", "Tobechukwu, Tobechukwu\n" + TOBE),
      P("Verse 1", "Even before I prayed\nJehovah Nissi answered me", TOBE, TOBE + "\nSee the way He answered me",
        "He has taken away my fears\nAnd given me peace of mind",
        notes=["", "", "Not sung the second time", "The second time: \"peace of mind, o\", then \"" + TOBE + "\" 2 times"]),
      P("Bridge", "See the way He lifted me\nTobechukwu, Tobechukwu", TOBE + "\nCome and join me, worship Him",
        notes=["", "The first time (after Verse 1) only \"" + TOBE + "\""]),
      P("Verse 2", "When I was worried and couldn't sleep\nHe was working behind the scene, o", TOBE,
        "He has taken away the pain\nAnd given me joy and victory", TOBE,
        notes=["The second time your copy has \"While I was worried\""])],
     ["Chorus", "Chorus", "Verse 1", "Chorus", "Bridge", "Verse 2", "Chorus", "Chorus", "Bridge", "Chorus", "Bridge", "Chorus",
      "Verse 1", "Verse 2", "Bridge", "Chorus"],
     details={"artist": "Nathaniel Bassey and Mercy Chinwo"},
     changes=["Title: \"Tobechukwu (Praise God)\" by Nathaniel Bassey and Mercy Chinwo (lyrics pages, Channels TV).",
              "One long group of 33 slides made into Chorus, Verse 1, Bridge and Verse 2, each written once, and the sung "
              "order saved; where the second time differs a little, the note says so; the dots after the last chorus taken out."],
     check=["Your copy has \"When I was worried\" the first time and \"While I was worried\" the second. Used \"When\". "
            "Which is right?"])

# 18 (+15, 17) ------------------------------------------------------------------------------------------------
song(18, "Toya Toya Obu Dike (Praise Him, for He Is Mighty)",
     [P("Chorus", "Toya toya obu dike\n(Praise Him, for He is mighty)", "Toya Onye nwe anyi bu Eze\n(Praise Him, our Lord is King)")],
     None,
     merge=[15, 17],
     changes=["The three copies are one song: made from \"Toya toya obu dike\" (the most careful, with both meanings); the "
              "meaning that was a part name in each copy was already on the slide; normal capitals."],
     check=["Your copies type the first line \"Toya toya obu dike\", \"To ya Toya, Na obu dike\" and \"Toya toya no bu dike\", "
            "and \"Onye nwe anyi\" / \"Onyenwe anyi\" / \"onyeweayi\". Used \"Toya toya obu dike\" and \"Onye nwe anyi\". "
            "Is that right?", ONLY])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, changes=[], check=[ONLY])

# 20 ----------------------------------------------------------------------------------------------------------
song(20, "Under the Canopy of God",
     [P("Chorus", "Under the canopy, under the canopy\nUnder the canopy of God", "My Savior will cover me\nGive me security",
        "Under the canopy of God")],
     None,
     changes=["\"Under the canopy x2\" written out as \"Under the canopy, under the canopy\" (a short repeat inside the line); "
              "\"x2\" taken out of the title; \"Savior\" with a capital."],
     check=["Your copy has \"Under the canopy x2\" on the first slide (and in the file name). I wrote it out as \"Under the "
            "canopy, under the canopy\". Or is the whole song sung 2 times?", ONLY])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "Wordless Book Chorus (My Heart Was Dark with Sin)",
     [P("Chorus", "My heart was dark with sin\nUntil the Savior came in", "His precious blood I know\nHas washed it white as snow",
        "And in His Word I'm told\nI'll walk the streets of gold", "To grow in Christ each day\nI read the Bible and pray",
        notes=["Colour: Black", "Colours: Red, then White", "Colour: Gold", "Colour: Green"])],
     None,
     details={"author": "Frances M. Johnston", "year": "1940"},
     changes=["Your copy has the song twice: once with the colours of the Wordless Book typed in front of the lines (its first "
              "line only in the file name), once without. Made once; the colours in the notes; an empty slide taken out.",
              "Title: the children's \"Wordless Book Chorus\" (Frances M. Johnston, 1940; hymnary.org). Full stops at the ends "
              "of lines taken out."],
     check=["The colours (Black, Red, White, Gold, Green) were typed on the slides in one copy. They are now in the notes. "
            "Should they show on the screens?"])

# 22 ----------------------------------------------------------------------------------------------------------
song(22, "Uwese Baba (Thank You, My Father)",
     [P("Chorus", "Uwese Baba\nUwese Obuhime", "Uwese, Uwese, Uwese Baba\nThank You",
        notes=["Meaning: Thank You, my Father; Thank You, my Creator"])],
     None,
     changes=["The meanings that were part names (\"Thank You, my Father\", \"Thank You, my Creator\") put in the notes; two "
              "empty slides taken out; the two short lines on one slide."],
     check=["Which language is this, and is the spelling right? Kept as typed. Should the meanings be on the screens?", ONLY])

# 23 ----------------------------------------------------------------------------------------------------------
song(23, "Victory Is Mine (In Jesus' Name)",
     [P("Chorus", "Victory\nVictory", "Victory is mine\nIn Jesus' name")],
     ["Chorus", "Chorus"],
     changes=["The two slides, typed 2 times, written once and the order saved; \"Jesus name\" written \"Jesus' name\"."],
     check=[ONLY])

# 24 (+25) ----------------------------------------------------------------------------------------------------
song(24, "Vwe Nenu Vwe Ghogho (Come and Rejoice with Me)",
     [P("Chorus", "Vwe nenu vwe ghogho\n(Come and rejoice with me)", notes=["Other copy's meaning: Come and join me, celebrate"]),
      P("Verse 1", "Imoni me\n(My brethren)", "Wa vwe mo roghene imoni\n(The children of God)",
        "Vwe nenu vwe ghogho vwe biko\n(Please come and rejoice with me)",
        "Vwe nenu vwe kpeh wo 'ghene me\n(Come and join me to thank my God)", "Imoni me\n(My brethren)",
        notes=["Other copy's meaning: My brothers and sisters", "Other copy's meaning: Come, my brothers and sisters in Christ",
               "Other copy's meaning: Please join me and rejoice",
               "Other copy: \"Vwe nenu vwe kpe wo\" (Come and join me praise the Lord)"])],
     ["Chorus", "Chorus", "Verse 1", "Chorus"],
     merge=[25],
     changes=["The two copies are one song: made from the LAPTOP copy (fuller lines, and it shows the sung order); the other "
              "copy's meanings in the notes. \"My brethen\" written \"My brethren\" as on the last slide."],
     check=["Your other copy has \"Vwe Nenu vwe Ghogho imoni (Come and join me rejoice in Christ)\" after the first chorus "
            "instead of the second chorus and \"Imoni me\". Is it the same?",
            "The two copies give different English meanings (they are in the notes). Which should be on the screens?", ONLY])

# 26 ----------------------------------------------------------------------------------------------------------
song(26, "Wa Milele (Everlasting, Forever)",
     [P("Verse 1", "Wa milele, wa milele\n(Everlasting, forever)"),
      P("Chorus", "Mungu wa Baraka ni Yesu\n(God of blessings is Jesus)")],
     ["Verse 1", "Chorus", "Chorus"],
     changes=["The last slide, typed 2 times, written once and the order saved."],
     check=[ONLY])

# 27 ----------------------------------------------------------------------------------------------------------
song(27, "Wa Teke Tamuno Oribime (The God We Serve Is Good)",
     [P("Chorus", "Wa teke Tamuno oribime\nIn ye oribime", "Boma, boma, boma\nBoma, boma sime opiri eh",
        notes=["Meaning: The God we serve is good; Yes, He is good", "Meaning: Praise, praise, praise"])],
     None,
     changes=["The meanings that were part names put in the notes; three empty slides taken out; the short lines two a slide."],
     check=["Which language is this (Kalabari?), and what does \"Boma, boma sime opiri eh\" mean? Should the meanings be on "
            "the screens?", ONLY])

# 28 ----------------------------------------------------------------------------------------------------------
NONE = "There's no one like You\nNone like You"
AGAINST = ("And if our God is for us, then who could ever stop us?\n"
           "And if our God is with us, then what could stand against?")
song(28, "Our God (Water You Turned Into Wine)",
     [P("Verse 1", "Water You turned into wine\nOpened the eyes of the blind", NONE),
      P("Verse 2", "Into the darkness, You shine\nOut of the ashes, we rise", NONE + "!"),
      P("Chorus", "Our God is greater, our God is stronger\nGod, You are higher than any other",
        "Our God is healer, awesome in power\nOur God, our God"),
      P("Bridge", AGAINST),
      P("Tag", "Then what could stand against!"),
      P("Outro", "Then what could stand against!\nWhat could stand against!"),
      P("Vamp", "I am Yours, You are mine\nTake my heart and my mind", "Open the eyes of my heart\nReveal Yourself, Lord",
        "I want You, it's my desire", "Oh oh oh, You are my desire", "Hear the song, from our heart\nWe want more, open our heart",
        "Let us understand\nThe sentiment of Your heart", "Pour out Your Spirit, Lord\nOh oh oh, You are my desire",
        notes=["Only in the capitals copy, after the bridge", "", "", "Sung 4 times"])],
     ["Verse 1", "Verse 2", "Chorus", "Verse 2", "Chorus", "Chorus", "Bridge", "Bridge", "Tag", "Chorus", "Chorus", "Bridge",
      "Bridge", "Outro", "Vamp"],
     details={"author": "Chris Tomlin, Jesse Reeves, Jonas Myrin, Matt Redman", "artist": "Chris Tomlin", "year": "2010"},
     changes=["Title and writers: \"Our God\" by Chris Tomlin (Wikipedia).",
              "The two copies are one song: made from the LAPTOP copy (normal capitals, parts named, the sung order); the "
              "capitals copy has a further part (\"I am Yours, You are mine... You are my desire\"), kept as the Vamp at the end.",
              "Each part written once and the order saved; the copy's \"Verse 2\" first slide (\"There's no one like You\") "
              "kept at the end of Verse 1 where it is sung; the \"(4X)\" and the dots taken off the slides (in the notes); "
              "the question marks of the capitals copy kept in the bridge; \"its\" written \"it's\"."],
     check=["The Vamp (\"I am Yours, You are mine... You are my desire\") is only in your capitals copy. Is it sung after "
            "\"Our God\", or is it a different song?"])

# 29 ----------------------------------------------------------------------------------------------------------
song(29, "Watimagbo, Oluwa Dara Simi O",
     [P("Chorus", "Watimagbo, Watimagbo\nOluwa dara simi o")],
     ["Chorus", "Chorus"],
     changes=["The one slide, typed 2 times, written once and the order saved; the long line split in two."],
     check=[NOMEAN, ONLY,
            "\"You Are Good (Oluwa Darasimi O)\" (batch 10) is a different song. Kept as two songs."])

# 30 ----------------------------------------------------------------------------------------------------------
song(30, "We Are Going Higher", changes=["Title from the sung line \"We are going, we are going higher\"."], check=[ONLY])

# 31 ----------------------------------------------------------------------------------------------------------
song(31, "We Are Grateful, Oh Lord", changes=["\"1.\" taken out of the title."], check=[ONLY])

# 32 ----------------------------------------------------------------------------------------------------------
song(32, "We Are Saying Thank You Jesus",
     changes=["The chorus, typed 4 times, written once and the order saved; the Father and Papa lines named Verse 1."],
     check=[ONLY])

# 33 ----------------------------------------------------------------------------------------------------------
R = "You reigneth yes You reign"
song(33, "We Are Singing Almighty God",
     [P("Verse 1", "We are singing Almighty God\nLet the heavens bow before Your throne",
        "We are adore You Almighty God\nLet the whole world tremble before Your throne",
        "We are singing Almighty God\nLet the angels prostrate before Your throne",
        "We adore You Almighty God\nLet the elders prostrate before Your throne",
        "We are singing Almighty God\nLet whole tremble before Your presence",
        "We are singing Almighty God\nLet the heavens shake before Your throne"),
      P("Chorus", "The Lord reigneth let the earth tremble\nHe reigneth let the earth tremble",
        "My God reigneth let the world tremble\nHe reigneth let the earth tremble",
        "Abba Father reigneth let the world tremble\nHe reigneth let the earth tremble",
        "Ocean Divider reigneth let the earth tremble\nHe reigneth let the earth tremble"),
      P("Bridge", "You reigneth let the earth tremble\nYou reigneth let the earth tremble",
        "You reigneth let the blind to see\nYou reigneth let the lame work",
        "You reigneth let the barren conceive\nYou reigneth let the earth tremble",
        "My God reigneth let the whole world tremble\nHe reigneth let the earth tremble",
        "Abba Father reigneth let the whole world tremble\nHe reigneth let the whole world tremble",
        "Ocean Divider reigneth let the world tremble\nHe reigneth let the earth tremble",
        "Lion of Judah reigneth let the world shake\nHe reigneth let the earth tremble"),
      P("Vamp", "O Lord You reign\nYou reign", "Lord You reign\nYou reign from age to age", "O Lord You reign\nYou reign"),
      P("Vamp 2", "The King of glory reigneth yes He reigns\nHe reigneth yes He reigns",
        "I am that I am reigneth yes He reigns\nHe reigneth yes He reigns",
        "Ocean Divider reigneth yes You reign\n" + R, "Lion of Judah reigneth yes You reign\n" + R,
        "King of glory reigneth yes You reign\n" + R, "I am that I am reigneth yes You reign\n" + R,
        "King of glory reigneth yes You reign\n" + R, R + "\n" + R,
        "Shama You reigneth yes You reign\nKing of glory You reigneth", "Yes You reign")],
     None,
     changes=["One line a slide made two lines a slide; the empty first slides of the Chorus and Bridge taken out; the line "
              "\"...before Your throne We are singing Almighty God\" split in two; the long Bridge split into Bridge, Vamp "
              "(\"O Lord You reign\") and Vamp 2 (\"...reigneth yes You reign\").",
              "\"regneth\" written \"reigneth\" (as the copy types it later) and \"from aga to age\" written \"from age to age\"; "
              "\"You\" and \"Your\" with a capital for the Lord; commas at the ends of lines taken out."],
     check=["\"We are adore You Almighty God\" (slide 2) is as typed; slide 4 has \"We adore You\". Which is right?",
            "\"Let whole tremble before Your presence\" is as typed. Should it be \"Let the whole world tremble\"?",
            "\"You reigneth let the lame work\" is as typed. Should it be \"walk\"?",
            "Your copy shows no repeats, so there is no song order. Tell me the order if there is one."])

# 34 (+35) ----------------------------------------------------------------------------------------------------
song(34, "We Are Singing Unto the Lord",
     [P("Chorus", "We are singing unto the Lord\nSinging Hallelujah", "We are shouting unto the Lord\nShouting Hallelujah",
        "We are dancing unto the Lord\nDancing Hallelujah", "We are clapping unto the Lord\nClapping Hallelujah",
        "We are jumping unto the Lord\nJumping Hallelujah")],
     None,
     merge=[35],
     changes=["The five copies are one song (three have the first line only): made from \"Call We are singing unto to th\" "
              "(all five lines, in its order); \"unto to the Lord\" written \"unto the Lord\"; \"JUMPING\" in normal letters; "
              "an empty slide taken out."],
     check=["\"We are singing unto the Lord\" has the lines in another order (singing, dancing, clapping, jumping, shouting) "
            "and \"Shouting... Jumping Hallelujah\". Used the call copy's order. Is that right?"])

# 36 ----------------------------------------------------------------------------------------------------------
song(36, "We Are Victorious", changes=["\"yes\" taken out of the title; the comma at the end of a line taken out."], check=[ONLY])

# the merged and left-out songs leave this batch
for k in sorted(MERGED + list(LEFT), reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("’", "'").replace("‘", "'")
    s = s.replace("⁠", "").replace("‎", "").replace("\xad", "")
    s = s.replace("“", '"').replace("”", '"').replace("…", "")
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
safejson.dump(B, os.path.join(HERE, "batch-32.json"))
safejson.dump({"left_out": LEFT_OUT, "review": REVIEW}, os.path.join(HERE, "batch-32-left-out.json"))
print(len(B), "songs (5 drafts merged into others, 1 copy of a batch-7 chorus left out)")
