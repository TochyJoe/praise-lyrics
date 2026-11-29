"""The hand corrections for batch 4, applied on top of draft.py's automatic draft (python draft.py 4 --size 40).
Run: python patch_batch4.py  -> rewrites batch-4.json. Every word still has to pass verify_words.py.
Uses the same helpers as patch_batch2.py / patch_batch3.py. Re-running it needs a fresh draft (python draft.py 4 --size 40)."""
import copy
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-4.json"), encoding="utf-8"))
assert len(B) == 40 and B[0]["from"] == ["Ayeh yeh yeh.pro"], "batch-4.json is not the expected draft"


def P(name, *slides, notes=None):
    p = {"name": name, "slides": list(slides)}
    if notes:
        p["notes"] = notes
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


ONE = "Your copy has only this one slide. Is the rest of the song missing?"

song(0, check=[])
song(1, parts=[P("Chorus", "Ayo o o, Ayo o o, Ayo o o\nAbasi ibom akama ukara")],
     changes=["Your two copies are the same song: made into one, with the fuller first line (\"Ayo o o\" three times)."],
     check=["Your copies have only this one slide. Is the rest of the song missing?"])
song(2, parts=[P("Chorus", "Ọba awọn Ọba\nYour Kingdom reigns forever", "Oh, Ọba\nỌba awọn Ọba"),
               P("Outro", "Ọba awọn Ọba\nYour Kingdom reigns forever", "Oh, Ọba")],
     order=["Chorus", "Chorus", "Chorus", "Outro"],
     changes=["The chorus typed 3 times is written once and sung 3 times by the song order; the last time ends on \"Oh, Ọba\" (Outro)."],
     check=[])
song(3, "Ẹ Bá Mi Kí Baba Kú Iṣẹ́ (Help Me Greet the Father)",
     [P("Chorus", "Ẹ bá mi kí Baba Kú iṣẹ́\nBaba, Kú iṣẹ́ o, Baba", "Ẹ bá mi kí Baba Kú iṣẹ́\nBaba Baba Baba, Kú iṣẹ́ o, Baba",
        notes=["Meaning: Help me greet/praise the Father and thank Him for His great work; Father, we thank you for your great works, Father",
               "Meaning: Help me greet/praise the Father and thank Him for His great works"])],
     changes=["Your two copies are the same song: made into one from the copy with the Yoruba marks (the other had one slide and three empty ones).",
              "The English meanings that were part names are in the slide notes; the English meaning is in the title."],
     check=[])
song(4, parts=[P("Chorus", "Baba Baba Baba Baba Baba Loke\nBaba Baba Baba Baba Baba Loke", "Gbogbo oun ti moni\nNi mo fi yin o l'ogo",
                 notes=["", "Sung 2 times"])],
     changes=["The last slide, typed twice, is written once with \"Sung 2 times\" in the notes."], check=[])
song(5, parts=[P("Chorus", "Baba Fayemi dabira o\n(My Father display wonders with my life)",
                 "O fayemi dabira dabira\n(Display wonders, display wonders with my life)",
                 "Sha ma wo mi\nE ran ran ro mi", "Sha ma wo mi\nE ran ran wo mi")],
     changes=["The first slide (the title line alone) is left out: the next slide has the same line with its English meaning.",
              "The English meaning that was on the same line is under its line, in brackets; normal capitals (\"Sha ma\")."],
     check=["The last two slides differ by one word: \"E ran ran ro mi\" and \"E ran ran wo mi\". Left as typed: please confirm."])
song(6, "Baba Yee (My Father)",
     [P("Verse 1", "Baba Yee\n(My Father)", "Je k\n(Let your kingdom come)", "Baba Yee\n(My Father)", "Je K\n(Let you kingdom arrive)"),
      P("Verse 2", "And let your perfect will start with me\nLet your will begin with my life")],
     order=None,
     changes=["Title completed (the file was named \"aba Yee\"; the first slide says \"Baba Yee\").",
              "Four-line slides split into 2-line slides, each Yoruba line with its English meaning.",
              "Verse 2 began with two slides holding only the letters \"K\" and \"L\" (the words after an apostrophe were lost in your copy). They are left out so they don't show on screen."],
     check=["Many words were lost in your copy after an apostrophe: the Yoruba lines \"Je k...\" (twice) and the first two slides of Verse 2 (only \"K\" and \"L\" were left). Please supply the full lines.",
            "\"(Let you kingdom arrive)\" probably means \"your kingdom\". Left as typed: please confirm."])
song(7, check=[ONE])
song(8, "Be Glorified in the Heavens", check=[])
song(9, "Be Lifted High", check=[])
song(10, parts=[P("Chorus", "Be still and know that I am God\nBe still and know that I am God", "I am the Lord\nThat healeth thee")],
     changes=["Normal capitals (it was typed with every word capitalised)."], check=[])
CH = "Be Thou exalted, O God, above the heavens\nLet Thy glory be above all the Earth"
song(11, parts=[P("Chorus", CH),
                P("Verse 1", "O God, my heart is fixed, O God (O God)\nI will sing and give praise"),
                P("Verse 2", "For Thy mercy is great toward the heavens\nAnd Thy truth unto, unto the clouds"),
                P("Verse 3", "I will praise Thee, O Lord, among the people\nSing to Thee among the nations"),
                P("Outro", "Oh, my heart is fixed\nOh, my heart is fixed", "Be Thou exalted, O God, above the heavens\nMy heart is fixed, O God, my heart is fixed",
                  "Ho, ho, ho, hey-ee yeah, hey-ee yeah")],
     order=["Chorus", "Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Outro"],
     changes=["The words \"Verse 2\", \"Verse 3\" and \"Ending\" that were typed on the slides are now part names; the chorus is written once and the song order brings it back.",
              "The echo \"[O God.]\" is in round brackets."],
     check=["Your two copies are the same except the first slide: one says \"Let YOUR glory\", the other \"Let Thy glory\" (as every later chorus does). I used \"Thy\"."])
song(12, parts=[P("Chorus", "Be thou exalted oh Lord\nAbove all heavens", "Be thou exalted oh Lord\nAbove the earth",
                  "Let your glory be above\nAll the earth", notes=["", "", "Sung 2 times"]),
                P("Bridge", "You are exalted oh Lord above the heavens\nAnd your glory is above all the earth", notes=["Sung 2 times"])],
     order=None,
     changes=["Your four copies are the same song: the Chorus is as your three matching copies have it; the Bridge (\"You are exalted\") is from your first copy.",
              "The \"2x\" marks typed on the slides are in the notes (\"Sung 2 times\")."],
     check=["Your first copy also starts with a line \"Be thou exalted oh Lord above the heavens\" before \"above all heavens\"; your other three copies don't have it. Left out: tell me if it is sung."])
song(13, "God Will Work It Out (Before I Knew My Name)",
     [P("Verse 1", "Before I knew my name, before I drew a breath\nHe was making ways for me",
        "Now and everyday, in each and every step\nHe is making ways for me"),
      P("Pre-Chorus", "When my heart is full of doubt\nFeels like faith is running out", "I've come too far to turn around\nI know"),
      P("Chorus", "God will work it out\nGod will work it out", "One thing I know\nOne thing I've found",
        "God will work it out, woah\nOh, yes, He will", "Oh, things are coming together"),
      P("Verse 2", "Pushing past the fear, fighting to believe\nHe is making ways for me",
        "He won't let me down, never ever leave\nHe's still making ways for me"),
      P("Pre-Chorus 2", "When my heart is full of doubt\nIt feels like faith is running out", "I've come too far to turn back 'round\nI know (I know)"),
      P("Chorus 2", "God will work it out\nGod will work it out", "One thing I know\nOne thing I've found",
        "No, I know God will work it out\nOh, God will work it out", "God will work it out\nOne thing I know",
        "One thing I've found\nOh, God will work it out", "Oh\nBe encouraged", "Be encouraged\nBe encouraged, oh"),
      P("Bridge", "Be still my soul\nBe still and know", "Lean in, take hold\nIn God alone"),
      P("Outro", "(Be still) Be still (Oh, my soul) my soul\n(Be still) Be still and know", "Lean in, take hold\nIn God alone")],
     ["Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "Pre-Chorus 2", "Chorus 2", "Bridge", "Bridge", "Bridge", "Outro"],
     details={"artist": "Maverick City Music"},
     changes=["Real title God Will Work It Out (first words in brackets); artist from Multitracks. The writers could not be confirmed, so they are left empty.",
              "Parts named; the Bridge typed 3 times is written once and sung 3 times by the song order. The \"(Ooh)\" ad lib after the second Bridge is left out."],
     check=[])
song(14, check=[])
song(15, "Before the Throne Is Where We Come",
     [P("Verse 1", "Before the throne is where we come\nTo offer praise and seek wisdom", "You have torn the veil that separates\nNo more outside now in Your grace",
        notes=["Leader"]),
      P("Chorus", "So we bow as we enter the throne room\nAnd we cast ourselves down at Your feet",
        "We cry holy, thou art holy, there is none like thee\nIn Your presence is where we must be", notes=["Choir"]),
      P("Verse 2", "Prepare our hearts for service now\nWhen we fall short please show us how", "Guide us with Your truth, ancient of days\nRenew our hearts and cleanse our way",
        notes=["Leader"]),
      P("Tag", "In Your presence is where we must be", notes=["Soloist ad lib throughout"])],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Chorus", "Tag"],
     changes=["Your file was named \"[Lead]\": titled by its first line. The Leader / Choir / Soloist labels that were part names are in the slide notes.",
              "One-line slides joined into 2-line slides; the chorus typed 3 times is written once and sung 3 times by the song order."],
     check=[])
song(16, "Bi Re O, Talo Dabi Re O, Alagbara",
     [P("Chorus", "Bi re o, talo dabi Re o\nAlagbara", "Oba to gbe ogo Kari ogo o\n(The king who places glory upon glory)",
        "L'atinu ogo, lo sinu ogo\n(Moving from glory to glory)", "Oba ti ki i sun\n(The king that does not sleep)",
        "Oba to ki i re\n(The king that does not tire out)", "Talo da bi re oo, Alagbara\n(Who is like you almighty one)")],
     changes=["Three one-line slides joined into one; each Yoruba line has its English meaning under it, in brackets."], check=[])
jj = copy.deepcopy(B[17])
song(17, parts=[P("Chorus", "Bia kanyi kele nu Jehovah\nUnu nde ozoputara\n(Come let's praise Jehovah, those that were saved)",
                  "Bia kanyi kele nu chimoraobi\n(Come let's thank the God that knows my heart)",
                  "Uno ndo jirobara sacha\n(All ye that are washed by the blood)",
                  "Aha Jehovah dimmna nimo unu ndikwere\n(The name of Jehovah is sweet in the mouth of the believers)",
                  "Odimma odimma odimma ahhh\n(It is good, it is good, it is good)",
                  "Eligwe ne tokwa ya\n(The heavens praise Him)", "Eluwa sina Chukwu dimma\n(The earth declares that the Lord is good)",
                  "Anwu nututu, onwa nabali\n(The sun and the moon)",
                  "Kpakpa ndo kigwe\nAnyile sina Chukwu dimma\n(The stars above declares that the Lord is good)",
                  "Unu ndo jiro obara sacha\n(All ye that are washed in the blood)", "Bianu kanyeya kele\n(Come let's give Him thanks)",
                  "Kai yeyo ututo Hallelujah ehhhh\n(Let's give Him praise, Hallelujah)")],
     changes=["The English meanings that were typed on the same line are under their Igbo lines, in brackets; long lines split at the \"...\" breaks.",
              "The offering song \"Jehovah Jireh\" that was added at the end of this file is now its own song."],
     check=["The last English meaning was one long line for three Igbo lines; I split it to match them (washed in the blood / give Him thanks / give Him praise). Please confirm."])
jj.update({"title": "Jehovah Jireh (Glory and Honour, Power and Might)", "order": None,
           "parts": [P("Chorus", "Jehovah Jireh", "Glory and honour\nPower and might", "Be upon oh Lord\nConstantly Lord",
                       "Lead us in victory\nYou're more than worthy of praise", "Jehovah Jireh\nYou are more than worthy",
                       notes=["Sung at the offering (your copy had \"Offering: Jehovar jireh\" here)"])],
           "changes": ["Taken out of \"Bia Kanyi Kele Nu Jehovah\", where it had been added at the end for the offering: it is a different song."],
           "check": ["\"Be upon oh Lord\" may be missing a word (\"Be upon You, oh Lord\"?). Left as typed: please confirm."]})
song(18, check=[ONE])
song(19, parts=[P("Chorus", "Bless his holy name\nBless his holy name", "Bless his holy name", notes=["", "Leader: Come on"]),
                P("Bridge", "Let the words of my mouth\nAnd the meditations of my heart", "Be acceptable in your sight\nOh Lord")],
     order=None,
     changes=["\"Come on\" is a leader's cue: moved to the slide notes. Parts named Chorus and Bridge."],
     check=["\"Let the words of my mouth\" may be a different song joined on in your copy. Kept as the Bridge: tell me if it should be its own song."])
song(20, parts=[P("Chorus", "Bless the Lord\nBless the Lord", "For His mercy endures forever\nBless the Lord", "Bless the Lord\nHe is faithful and He is kind"),
                P("Verse 1", "We thank you Lord\nWe thank you Lord", "For your mercy endures forever\nWe thank you Lord", "We thank you Lord\nYou are faithful and you are kind"),
                P("Verse 2", "We praise you Lord\nWe praise you Lord", "For your mercy endures forever\nWe praise you Lord", "We praise you Lord\nYou are faithful and you are kind"),
                P("Tag", "You are faithful and you are kind")],
     order=["Chorus", "Verse 1", "Verse 2", "Chorus", "Tag"],
     changes=["Made from your fullest copy (\"Bless the Lord 2\"); the chorus typed twice is written once and the song order brings it back.",
              "Normal capitals (mercy, kind, the last line was partly in capitals)."],
     check=["Your copy \"Bless the Lord 1\" sings the chorus twice with \"Ooh, bless the Lord\" and has no thank / praise verses. I used the fullest copy."])
song(21, "10,000 Reasons (Bless the Lord)",
     [P("Chorus", "Bless the Lord O my soul, O my soul\nWorship His holy name", "Sing like never before, O my soul\nI'll worship Your holy name"),
      P("Verse 1", "The sun comes up, it's a new day dawning\nIt's time to sing Your song again",
        "Whatever may pass, and whatever lies before me\nLet me be singing when the evening comes"),
      P("Verse 2", "You're rich in love and You're slow to anger\nYour name is great and Your heart is kind",
        "For all Your goodness, I will keep on singing\nTen thousand reasons for my heart to find"),
      P("Verse 3", "And on that day, when my strength is failing\nThe end draws near and my time has come",
        "Still, my soul will sing Your praise unending\nTen thousand years, and then forevermore!")],
     None,
     details={"author": "Jonas Myrin, Matt Redman", "artist": "Matt Redman",
              "publisher": "Atlas Mountain Songs, sixsteps Music, Thankyou Music, worshiptogether.com songs", "year": 2011, "number": 6016351},
     changes=["Real title 10,000 Reasons (Bless the Lord); writers, publisher, year and CCLI number from WorshipTogether and hymnary.org.",
              "One-line slides joined into 2-line slides; parts named. Your copy shows no repeats, so there is no song order: the operator goes back to the Chorus."],
     check=[])
song(22, "Iba (Blessed Art Thou)",
     [P("Verse 1", "Blessed art Thou\nSon of David", "Blessed art Thou\nRoot of Jesse"),
      P("Verse 2", "You are eminently glorious\nImmaculately beautiful", "I can go on and on\nOn and on",
        "But my words are not enough\nMy vocabularies will fail me", "But permit me to cry out"),
      P("Chorus", "Iba ooh, Iba ooh, Iba\nIba ooh, Iba ooh")],
     ["Verse 1", "Verse 1", "Verse 2", "Chorus"],
     details={"artist": "Nathaniel Bassey", "year": 2023},
     changes=["Your two copies are the same: made into one. Real title Iba (Nathaniel Bassey, with Dunsin Oyekan and Dasola Akinbule).",
              "Verse 1 typed twice is written once and sung twice by the song order; the \"(hmmmmm)\" hum is left out.",
              "Normal capitals (\"IBA\" became \"Iba\")."],
     check=[])
song(23, "Blessed Be the Name of the Lord",
     [P("Verse 1", "Blessed be the name of the Lord\nBlessed be the name of the Lord", "Blessed be the name of the Lord, most high",
        notes=["The second time, the echo: (blessed be the name)"]),
      P("Verse 2", "Glory to the name of the Lord\nGlory to the name of the Lord", "Glory to the name of the Lord, most high")],
     ["Verse 1", "Verse 1", "Verse 2", "Verse 2"],
     details={"author": "Clinton Utterbach", "publisher": "Utterbach Music"},
     changes=["Writer and publisher from hymnary.org. Each part typed twice is written once and sung twice by the song order."],
     check=["The first time, your copy has \"Glory to THE name\" (short) where the second time has \"Glory to the name of the Lord\". I used the full line both times. Please confirm.",
            "The published song also has a chorus (\"The name of the Lord is a strong tower\") that is not in your copy."])
song(24, "Baruch Hashem Adonai (Blessed Be the Name of the Lord)",
     changes=["Titled by its Hebrew line, with the English in brackets, so it is not confused with the other \"Blessed Be the Name of the Lord\"."],
     check=["Your copy has only these two slides. Is the rest of the song missing?"])
song(25, parts=[
    P("Verse 1", "Blessed be Your name\nIn the land that is plentiful", "Where Your streams of abundance flow\nBlessed be Your name",
      "Blessed be Your name\nWhen I'm found in the desert place", "Though I walk through the wilderness\nBlessed be Your name"),
    P("Pre-Chorus", "Every blessing You pour out\nI'll turn back to praise", "When the darkness closes in, Lord\nStill I will say"),
    P("Chorus", "Blessed be the name of the Lord\nBlessed be Your name", "Blessed be the name of the Lord\nBlessed be Your glorious name"),
    P("Verse 2", "Blessed be Your name\nWhen the sun's shining down on me", "When the world's all as it should be\nBlessed be Your name",
      "Blessed be Your name\nOn the road marked with suffering", "Though there's pain in the offering\nBlessed be Your name"),
    P("Bridge", "You came and saved the day\nYou came and saved the day", "My heart will choose to say, Lord\nBlessed be Your name")],
    order=["Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "Pre-Chorus", "Chorus", "Bridge", "Chorus"],
    details={"author": "Matt Redman, Beth Redman", "artist": "Matt Redman", "publisher": "Thankyou Music", "year": 2002, "number": 3798438},
    changes=["Your two copies are the same song: made from the full one (it was all in capitals, 4 lines a slide), in normal capitals and 2-line slides.",
             "Parts named; the pre-chorus and chorus are written once and the song order brings them back.",
             "Writers, publisher, year and CCLI number from hymnary.org."],
    check=["Your copy's bridge says \"You came and saved the day\" (twice). The published song sings \"You give and take away\" there. Left as typed: please confirm."])
song(26, "Ancient of Days (Blessing and Honour)",
     [P("Verse 1", "Blessing and honour, glory and power\nBe unto the Ancient of Days", "From every nation, all of creation\nBow before the Ancient of Days"),
      P("Pre-Chorus", "Every tongue in heaven and earth\nShall declare Your glory", "Every knee shall bow at Your throne\nIn worship"),
      P("Chorus", "You will be exalted, O God\nAnd Your kingdom shall not pass away", "O Ancient of Days"),
      P("Verse 2", "Your kingdom shall reign over all the earth\nSing unto the Ancient of Days",
        "For none shall compare to Your matchless worth\nSing unto the Ancient of Days")],
     None,
     details={"author": "Gary Sadler, Jamie Harvill", "artist": "Ron Kenoly",
              "publisher": "Integrity's Hosanna! Music, Integrity's Praise! Music", "year": 1992},
     changes=["Real title Ancient of Days (first words in brackets); writers, publisher and year from hymnary.org, Ron Kenoly's recording from CBN.",
              "\"Every tongue in heaven and earth\" (your third file) is part of this song: made into one. Parts named."],
     check=[])
song(27, check=[])
song(28, parts=[P("Chorus", "Bo bo bo Tamuno bo\nTamuno bo bo eh bo", "Tamuno bo bo eh bo bo bo")],
     changes=["The number \"6.\" typed at the start of the first slide is taken out (and out of the title)."], check=[])
song(29, parts=[P("Chorus", "Bow down and worship Him\nBow down and worship Him", "Worship Him\nOh, worship Him",
                  notes=["", "The second time, the echo: (Jesus, the King)"]),
                P("Chorus 2", "Jesus, the King of kings\nJesus, the King of kings (Worship)", "Worship Him (We've come to worship)\nOh, worship Him"),
                P("Bridge", "Consuming fire\nSweet perfume", "Your awesome presence\nFills the place", "For, this is holy ground\nSo come, and bow down")],
     order=["Chorus", "Chorus", "Chorus 2", "Bridge"],
     changes=["The chorus typed twice is written once and sung twice by the song order; parts named; normal capitals (\"FILLS THE PLACE\")."],
     check=[])
song(30, parts=[P("Verse 1", "Bread of life sent down from glory\nMany things you were on earth", "A Holy King, a carpenter\nYou are the Living Word"),
                P("Verse 2", "Bread of Heaven sent down from glory\nMany things you were on earth", "A Holy King, a carpenter\nYou are the Living Word",
                  notes=["", "Sung 2 times"]),
                P("Verse 3", "Awesome ruler, gentle Redeemer\nGod with us, the Living Truth", "And what a friend we have in you\nYou are the Living Word"),
                P("Chorus", "Jesus, Jesus! That's what we call you\nManger born, but on a tree", "You died to save humanity\nYou are the Living Word",
                  "Oh oh oh\nYou are the Living Word",
                  notes=["Leader: But when we put it all together this is what we like to call You"]),
                P("Outro", "Jesus, Jesus! That's what we call You\nJesus, Jesus Oh, oh", "You are the Living Word")],
     order=None,
     changes=["Parts named. The leader's words \"But when we put it all together...\" (a part name in your copy) are in the slide notes; the \"(2x)\" mark is in the notes."],
     check=[])
song(31, "Break Forth, Oh Spirit of the Deep",
     [P("Verse 1", "Break forth\nOh spirit of the deep", "Cry out kadosh\nTo the lamb upon the throne", "Sing loud\nOh saints of God most high",
        "Sing loud kadosh\nTo the lamb upon the throne"),
      P("Chorus", "You reign\nYou Ancient Zion's King", "Kadosh kadosh\nYou are mighty on your throne", notes=["", "Sung 2 times"]),
      P("Tag", "You are mighty on your throne\nYou are mighty on your throne"),
      P("Bridge", "Kadosh kadosh\nYou reign, You reign", "Kadosh kadosh\nAdonai, Lord we worship you")],
     ["Verse 1", "Chorus", "Tag", "Tag", "Bridge"],
     changes=["The \"REFRAIN\" and \"(x2)\" typed on the slides are taken out: \"You are mighty on your throne\" (4 times) is the Tag, sung twice by the song order."],
     check=[])
song(32, "His Name Is Jehovah (Iron Breaker)",
     [P("Chorus", "His name is Jehovah\nIron breaker", "His name is Jehovah\nAbba Father",
        notes=["Call: His name is Jehovah; Response: Iron breaker", "Call: His name is Jehovah; Response: Abba Father"])],
     changes=["The \"Call:\" and \"Response:\" labels typed on the slides are in the notes; \"Call\" taken out of the title."],
     check=["Your copy has only these two slides. Are there more responses?"])
song(33, "Praise the Lord, Praise His Holy Name",
     [P("Chorus", "Praise the Lord\nPraise the Lord", "Praise the Lord, praise Him\nPraise His holy name", "Praise the Lord",
        notes=["Call: Praise the Lord; Response: Praise the Lord; Sung 2 times"])],
     changes=["Your two copies are the same short song: made into one. The \"Call:\" / \"Response:\" labels and the \"X2\" part name are in the notes."],
     check=[])
song(34, "Hear the Sound of Heaven",
     [P("Verse 1", "Hear the sound of heaven\nLike the sound of many waters", "It's the sound of worship\nComing from the throne",
        "Cries of adoration\nAs men from every nation", "Lift their voice\nTo make His glory known"),
      P("Chorus", "Holy, holy, holy are You Lord\nHoly, holy, holy are You Lord", "The elders and angels bow\nThe redeemed worship You now",
        "Holy, holy, holy are You Lord")],
     None,
     changes=["Your four copies are the same song: made from the three matching ones."],
     check=["Your oldest copy begins \"Can you hear the sound of heaven\" and says \"coming from His throne\" and \"There are cries of adoration\"; your other three copies say \"Hear the sound of heaven\", \"from the throne\", \"Cries of adoration\". I used the three."])
song(35, parts=[P("Verse 1", "Children of God\nYeah!", notes=["Call: Children of God; Response: Yeah!"]),
                P("Chorus", "Children of God\nWill you shout hallelujah", "Shout Hallelujah to the Lord\nHallelujah Hallelujah Hallelujah")],
     order=["Verse 1", "Verse 1", "Verse 1", "Chorus"],
     changes=["The call typed 3 times is written once and sung 3 times by the song order; one-line slides joined."], check=[])
song(36, "Chim Le Ee, Chim Le Ah (My God, My God)",
     [P("Chorus", "Chim le ee, Chim le ah\n(My God, my God)", "Jehovah Jireh\n(We love You so much)", "Onye oma le\n(Good God)",
        "Anyị hụrụ Gi n'anya\n(We love You)")],
     merge=[37, 38],
     changes=["\"Chim le ee, Chim le ah\" (3 files), \"Chim le eee (my God e)\" and \"Call Chim Lee eh eh!\" are the same song: made into one from the copy with the Igbo marks and English meanings.",
              "The English meanings that were also part names are not repeated in the notes."],
     check=["Your five copies spell it differently (\"Chim le ee\" / \"Chimle ee\" / \"Chim le eee\" / \"Chim Lee eh eh\"; \"Onye oma le\" / \"Onyeoma le\" / \"Onye oma lee\"). I used the copy with the Igbo marks. Please confirm.",
            "\"Call Chim Lee eh eh!\" sings \"Onye oma lee\" 4 times at the end and \"We love you so much\" as a sung line (not a meaning). Tell me if the song should end that way."])
song(39, parts=[
    P("Verse 1", "Chukwu Ebuka\nChukwu Ebuka oh-oh-oh-oh", "Ma'm kowa nmeso oma gi\nChi ga eji, chi ga abo",
      "You've been so good to me\nMa'm kowa ihe oma I n'eme", "Chi ga eji, chi ga abo\nFaithful God",
      "Asi n'aru mu buru so onu\nOzughi inye gi ekele", "My Lord and my friend\nChi di nma", "Chi di nma\nNara ekele"),
    P("Chorus", "Jehovah emeworom ihe ojiri buru Chim o\nJehovah emewo", "Iye! Iyeee!\nJehovah emeworom ihe ojiri buru Chim o",
      "Jehovah emewo mma"),
    P("Verse 2", "I woke up one early morning\nI said a prayer, and I read my Bible", "As I was on my way to work\nI saw a crowd",
      "And they were shouting\nThey were looking at a dead man", "Didn't know what to do\nThen I moved close to the dead man",
      "And raised my hands in prayer\nAs I lift my voice to God", "Halleluyah\nHe's alive today, eh!")],
    order=["Verse 1", "Chorus", "Verse 2", "Chorus", "Chorus"],
    changes=["Your two copies are the same song: made from \"Chukwu Ebuka 2\" (2-line slides). The words \"verse\" and \"chorus\" typed on its slides are now part names; the chorus is written once and the song order brings it back."],
    check=["Your copies spell the chorus differently (\"ihe ojiri buru Chim o\" / \"ihe o Jiri buru Chi O\"; \"Iye! Iyeee!\" / \"iye iye\"). I used \"Chukwu Ebuka 2\". Please confirm."])

# merged songs leave the batch (their files are in the song they joined)
for k in sorted([37, 38], reverse=True):
    del B[k]
B.insert(18, jj)   # the offering song, next to the song it came from


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'")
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
        if p.get("notes") and not any(p["notes"]):
            del p["notes"]
    s["title"] = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s["title"]))

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
json.dump(B, open(os.path.join(HERE, "batch-4.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs")
