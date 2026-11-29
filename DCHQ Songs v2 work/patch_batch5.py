"""The hand corrections for batch 5, applied on top of draft.py's automatic draft (python draft.py 5 --size 40).
Run: python patch_batch5.py  -> rewrites batch-5.json. Every word still has to pass verify_words.py.
Uses the same helpers as patch_batch2.py / patch_batch4.py. Re-running it needs a fresh draft (python draft.py 5 --size 40)."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-5.json"), encoding="utf-8"))
assert len(B) == 40 and B[0]["from"] == ["Chukwu ihe nile ikere dinma (c.pro"], "batch-5.json is not the expected draft"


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


MEAN = "(God, all that you created is good)"
song(0, "Chukwu Ihe Nile Ikere Dinma (God, All That You Created Is Good)",
     [P("Chorus", "Chukwu ihe nile ikere dinma\nIhe nile ikere, dinma", "Chukwu, ihe niile ikere di mma\n" + MEAN,
        "Chukwu ihe niile ikere\nIhe niile ikere, ihe niile ikere di nma"),
      P("Tag", "Odi nma", "Chukwu, ihe niile ikere di nma\n" + MEAN)],
     ["Chorus", "Tag"],
     changes=["Title completed with the English meaning (the file name was cut off at \"(c\").",
              "The all-capitals slide that repeated the first line is left out; one-line slides joined; the empty slide removed."],
     check=["Your copy spells the words several ways (\"nile\" / \"niile\", \"dinma\" / \"di mma\" / \"di nma\", \"ikere\" / \"I kere\"). Left as typed: please confirm the spelling.",
            "Your copy sings \"Chukwu, ihe niile ikere di mma\" once more just before \"Odi nma\". Go back to the Chorus there if it is sung."])
song(1, "Chukwu Kere Igwe Na Uwa (God, Creator of Heaven and Earth)",
     [P("Chorus", "Chukwu kere igwe na uwa\n(God, Creator of heaven and earth)", "What you can not do for me does not exist\nAaamen\nHallelujah",
        notes=["", "Sung 2 times"]),
      P("Verse 1", "Iloro ihe, ihe loro ihe biara ilom\nOkwa gi loro ihe, ihe loro ihe biara ilom",
        "I kwusiri ihe biara ikwusi mo\nOkwa gi loro ihe, ihe loro ihe biara ilom",
        "You make diviners mad\nFrustrate the plans of the enemy\nIloro ihe, ihe loro ihe biara ilom")],
     None, merge=[2],
     changes=["Your three copies are the same song: made from the fullest one. Its first slide had 5 lines; split so the chorus line typed twice is one slide, sung twice."],
     check=[])
song(3, "Chukwu Na No N'elu Igwe (God Who Lives in Heaven)",
     [P("Chorus", "Chukwu na no n'elu igwe\n(God who lives in heaven)", "Nara ekele mjiri bia\n(We have come to give You thanks)",
        "Ndimozi nara ekele\n(The angels give you praise)", "Nara ekele mjiri biaaaaa\n(We have come to give You thanks)")],
     merge=[4],
     changes=["\"Chukwu na no n'elu igwe\" (2 files) and \"Chukwu Nna no na eligwe\" (2 files) are the same song: made into one from the first, which has an English meaning for every line.",
              "The English meaning of line 1 (a part name in your copy) is under it, in brackets."],
     check=["Your other two copies sing it differently: \"Chukwu Nna no na eligwe\" (God in heaven), \"Nara ekele'm jiri bia\" (accept my praises), \"Ndi nmuozi na e ye ekele\". I used \"Chukwu na no n'elu igwe\". Tell me if they should be two songs."])
song(5, "Medley: Come Let Us Adore Him, O Come All Ye Faithful, Joy to the World and More",
     [P("Intro", "Come\nCome let us adore Him", "Kneel down before Him\nWorship and adore Him", notes=["Song: Come Let Us Adore Him"]),
      P("Chorus", "Emmanuel, Emmanuel\nEmmanuel, Emmanuel"),
      P("Tag", "We worship You"),
      P("Verse 1", "O come all ye faithful\nJoyful and triumphant", "O come ye, O come ye\nTo Bethlehem", "Come and behold Him\nBorn the King of angels",
        "O come let us adore Him\nHim Christ the Lord", notes=["Song: O Come All Ye Faithful", "", "", "Line 1 sung 3 times"]),
      P("Verse 2", "Joy to the world\nThe Lord is come", "Let earth receive her King\nLet every heart prepare Him room", "And heaven and nature sing",
        notes=["Song: Joy to the World", "", "Sung 3 times"]),
      P("Verse 3", "Hark! the herald angels sing\n\"Glory to the newborn King", "Peace on earth, and mercy mild\nGod and sinners reconciled!\"",
        "Joyful, all ye nations, rise\nJoin the triumph of the skies", "With th'angelic hosts proclaim\n\"Christ is born in Bethlehem!\"",
        "Hark! the herald angels sing\n\"Glory to the newborn King\"", notes=["Song: Hark! the Herald Angels Sing"]),
      P("Outro", "All hail King Jesus\nAll hail Emmanuel", "He reigns forever\nAnd evermore", notes=["Song: All Hail King Jesus"])],
     ["Intro", "Chorus", "Tag", "Verse 1", "Chorus", "Verse 2", "Chorus", "Tag", "Verse 3", "Outro"],
     changes=["This file (\"Come.....\") is a Christmas medley: titled as a medley, with \"Song: ...\" in the notes where each song starts.",
              "The \"Emmanuel\" chant typed 3 times is written once and the song order brings it back; the \"3x\" marks are in the notes.",
              "\"Let every heart / Prepare him room\" put on one line so the phrase is not split between slides. Normal capitals."],
     check=["Hark! the Herald Angels Sing: your copy says \"With th'angelic hosts proclaim\"; the hymn is usually sung \"host\". Left as typed.",
            "O Come All Ye Faithful: your copy ends \"Him Christ the Lord\" (the hymn sings \"Christ the Lord\" after \"O come let us adore Him\"). Left as typed."])
song(6, "Come and See What the Lord Has Done",
     [P("Verse 1", "Come and see what the Lord has done for me\nHe has taken away my sorrows and now I'm free!"),
      P("Chorus", "Agam e buru hallelujah e buru\n(I will carry hallelujah)", "Agam a para hallelujah para o\n(I will carry my praise)"),
      P("Verse 2", "Because of Jesus everyday na shakara I dey do", "Double double heavenly blessings na him I dey receive\n(From Him I receive)",
        "God Your Grace and mercies always dey follow me",
        notes=["Meaning: Because of Jesus everyday I have a life worth showing off"]),
      P("Bridge", "Aiyee! God has given me victory\nAiyee! He has given me victory", "Hallelujah eh (Halle)", notes=["", "Repeat"]),
      P("Tag", "If Jesus has given you victory\nCome let's dance, let's give Him praises now")],
     None,
     changes=["Your two copies are the same song: made into one. Title completed (\"...has done\"). Parts named; the \"[Repeat]\" typed on a slide is in the notes."],
     check=[])
song(7, parts=[P("Verse 1", "Come bless the Lord, all ye servants of the Lord\nWho stand by night, in the house of the Lord",
                 "Lift up your hands in the holy place\nAnd bless the Lord, and bless the Lord"),
               P("Verse 2", "O taste and see, that the Lord is good\nBlessed is the man, who trusts in Him", notes=["Line 1 sung 3 times"]),
               P("Verse 3", "He lifted me up from the miry clay\nHe set my feet on the Rock to stay",
                 "He put a song in my heart to today\nA song of praise, a song of praise")],
     order=None,
     changes=["The \"(3X)\" mark typed on a slide is in the notes. Parts named."],
     check=["These may be three short songs sung one after another (\"Come bless the Lord\", \"O taste and see\", \"He lifted me up\"). Kept as one, as in your copy.",
            "\"He put a song in my heart to today\" looks mistyped. Left as typed: please confirm."])
song(8, "Come Let's Praise the Lord",
     [P("Verse 1", "Come let's praise the Lord\n(Come let's praise the Lord)", "He is Jehovah\n(Talk about His faithfulness)",
        "He is El-Shaddai\n(Talk about His salvation)", "Spread the news around\n(Talk about of his praise)", "Let us praise the Lord\n(Praise the Lord)",
        notes=["Leader sings line 1; everyone answers with the words in brackets"]),
      P("Chorus", "Forever and ever my God He is the same\nHe'll never change", "From eternity to eternity\nHe'll be my God, ooh, yeah!"),
      P("Vamp", "Praise Him!\nThe Lord of lords, Jehovah"),
      P("Vamp 2", "Praise Him!\nThe King of kings, Jehovah"),
      P("Outro", "Praise Him, praise Him\nPraise Him, praise Him")],
     ["Verse 1", "Chorus", "Vamp", "Vamp 2", "Vamp", "Vamp", "Outro", "Outro"],
     changes=["Your three copies (one is just the chorus, \"Forever and ever my God He is\") are the same song: made from the fullest.",
              "The \"Praise Him! / Jehovah\" lines are joined into 2-line slides and the song order sings them as your copy does."],
     check=["Your copies answer differently: \"Talk about His faithfulness / His salvation / of his praise\" and \"Tell about His faithfulness / Tell the world of His salvation / Tell the world of his praise\". I used the first. Please confirm (\"Talk about of his praise\" looks mistyped)."])
song(9, "Oluwa E Tobi (Come On, Come On Eh)",
     [P("Intro", "Come on, come on eh\nEverybody clap your hands eh eh clap your hands come on now",
        "Everybody say clap your hands everybody\nClap your hands everybody eh, eh, eh, eh come on"),
      P("Verse 1", "Great are you Lord\nThe Universe declares your majesty", "Who can compare we searched all over\nKo seni to dabi re (There no one like you)",
        "Demons tremble at the mention of your name\nMountains crumble at the sound of your voice",
        "Our battles are won by the power of your mighty hand\nWe are strong 'cause we have a very big God"),
      P("Chorus", "Oluwa etobi, etobi o, etobi\nOluwa etobi, etobi o, etobi", "Koseni ta le fi sakawe re o, etobi\nKoseni ta le fi sakawe re o, etobi"),
      P("Chorus 2", "Lord you are great, you are great\nLord you are great, you are great",
        "There is none compared you with, you are great\nThere is none compared you with, you are great"),
      P("Vamp", "Come on, let the horns blow ha ha\nCome on, iyelele, iyelele", "Oluwa etobi ohehe tere sera, sera baba",
        "You are Alagbada ina\nAlagbada ina that's who you are", "Oba iyanu that's who your name\nEledumare, yes Lord",
        "Aterere kari Aye come on now\nOlori aye, Olori aye", "Mo juba re o, mo juba re o")],
     None, details={"artist": "Sammie Okposo"},
     changes=["Real title Oluwa E Tobi (Sammie Okposo, from Baylor's Nigerian Christian Songs site), with your first words in brackets.",
              "Parts named (Intro, Verse 1, Chorus, Chorus 2 for its English, Vamp). Your copy shows no repeats, so there is no song order."],
     check=["\"(There no one like you)\" and \"There is none compared you with\" are left as typed: please confirm."])
song(10, "Come On Everybody",
     [P("Verse 1", "Come on everybody\nCome let's praise the Lord", "For all the things he has done for us"),
      P("Chorus", "Ka anyi kelee ya\n(Come let us praise him)", "Ka anyi kelee nu ya\n(Come let us praise him now)",
        "Maka ihe oma\n(For all the good)", "Ihe ahu nke omere\n(The good things he has done)")],
     ["Verse 1", "Verse 1", "Chorus", "Chorus"],
     changes=["Your two copies are the same song: made from the fuller one. Each Igbo line has its English meaning under it, in brackets.",
              "Each part typed twice is written once and sung twice by the song order."],
     check=[])
song(11, check=["\"Find your place\" (the last slide) may be a leader's cue rather than a sung line. Kept on screen: tell me if it should go to the notes."])
song(12, check=[])
song(13, parts=[P("Chorus", "Crown Him King of kings\nCrown Him Lord of lords", "Wonderful, Counselor\nAlmighty God", "Emmanuel\nGod is with us",
                  "He shall reign\nHe shall reign", "He shall reign\nForevermore"),
                P("Tag", "Lord You reign\nLord You reign", "Lord, You reign forevermore")],
     order=None,
     changes=["Your two copies are the same song: made from the fuller one (it was in capitals), in normal capitals."],
     check=["Your other copy sings \"The Mighty God\" where this one sings \"Almighty God\", and has no \"Lord You reign\" Tag. I used the fuller copy."])
song(14, parts=[P("Verse 1", "Daily as I live\nAs often I breathe", "Let my whole life\nBe expressions of your grace"),
                P("Chorus", "We cry Abba Father\nHallowed be your name", "Hallowed be your name\nHallowed be your name")],
     order=None, changes=["Parts named; the empty slide between them removed."], check=[])
song(15, "Darling Jesus", check=[])
DD = "Ding-dong, dong\nDing-dong, dong"
song(16, "Ding Dong Merrily on High",
     [P("Intro", DD),
      P("Verse 1", "Ding-dong, dong\nDing-dong merrily on high", "In heav'n the bells are ringing\nDing-dong verily the sky", "Is riv'n with angel singing\nDing-dong, dong"),
      P("Chorus", "Gloria, Hosanna in excelsis!\nGloria, Hosanna in excelsis!"),
      P("Verse 2", "E'en so here below, below\nLet steeple bells be swungen", "And \"Io, io, io!\"\nBy priest and people sungen"),
      P("Verse 3", "Pray you, dutifully prime\nYour matin chime, ye ringers", "May you beautifully rime\nYour evetime song, ye singers"),
      P("Outro", "Gloria\nDing-dong, dong", DD, "Ding-dong, dong\nHosanna in excelsis!")],
     ["Intro", "Intro", "Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Outro", "Chorus"],
     details={"author": "George Ratcliffe Woodward (words)", "publisher": "Public domain"},
     changes=["Real title Ding Dong Merrily on High (words by George Ratcliffe Woodward, public domain, from hymnary.org). Parts named; the Gloria chorus is written once and the song order brings it back."],
     check=[])
song(17, "Do Oghene Do (Thank You Lord)",
     [P("Chorus", "Do Oghene Do\n(Thank you Lord)", "Do Oghene Do\nKiri do o", "Iye")],
     changes=["Number \"1.\" and the dots taken out of the title; one-line slides joined."], check=[])
song(18, parts=[P("Chorus", "Do you know the God we serve\nIs a mighty God", "Do you know the God we serve\nIs a great great God"),
                P("Verse 1", "He's the King of kings\nHe's the mighty warrior", "Oh praise His name\nHe's the almighty Father",
                  "This song of praise I bring to You, narekele", "Onyeoma, onyeoma (the good God)\nThat's the God we serve",
                  "Onyeuku, onyeuku (the mighty one)\nThat's the God You are"),
                P("Bridge", "He's a mighty God\nHe's an awesome God", "He's the great deliverer\nWe will praise His name")],
     order=["Chorus", "Verse 1", "Chorus", "Verse 1", "Bridge", "Bridge"],
     changes=["Your three copies are the same song: made into one, with the Igbo meanings from your most careful copy.",
              "\"His the King\" / \"His a mighty God\" written \"He's\", as your careful copy has it. Parts named; the song order is your fullest copy's."],
     check=[])
song(19, "Domin Ka Kawo Mu a Wana Rana Yau (Because You've Brought Us Thus Far)",
     [P("Chorus", "Domin ka kawo mu a wana rana yau\n(Because You've brought us thus far)"),
      P("Chorus 2", "Mun gode Yesu (Thank You Jesus)\nMun gode Yesu (Thank You Jesus)", "Yesu Sarki (Jesus the King)")],
     ["Chorus", "Chorus", "Chorus 2"],
     changes=["Your two copies are the same song: made into one. The first line, typed twice, is written once and sung twice by the song order."],
     check=[])
CR = "Call and response: the leader sings line 1, everyone answers with line 2"
song(20, "Dominion Mandate Is Working",
     [P("Chorus", "Dominion Mandate is working\nDominion City is growing", "Everyone is making progress\nAnd that includes me"),
      P("Verse 1", "We move forward and upwards\nWe move forward and upwards", "We make progress with giant strides\nWe make progress with giant strides",
        "We sow seeds in the kingdom\nWe sow seeds in the kingdom", "With testimonies day by day\nWith testimonies day by day"),
      P("Vamp", "The mandate is working\nThe mandate is working", "Dominion Mandate is sweet\nI don taste am see",
        "Dominion Mandate is working\nThe mandate is working", "E sweet\nE sweet", "Dominion Mandate is sweet\nE sweet", notes=[CR]),
      P("Bridge", "I don taste am see\nI see", "You sef go see\nYou go see", "You go see say e dey sweet\nE dey sweet", "E dey sweet\nE dey sweet",
        "E sweet\nDominion mandate sweet", notes=[CR, "", "", "", "\"E sweet\" sung 9 times"]),
      P("Verse 2", "Let me share you a testimony\nWhen I join Dominion City, they took me through Dominion Academy",
        "Say Dominion City Academy\nDominion City Academy", "Somebody say DCA\nDCA, DCA", "DLI\nDLI", "Encounter\nEncounter", "Maturity\nMaturity",
        "GLI\nGLI", "And Kairos", notes=["Leader", "Line 2 is the response", "Line 2 is the response"]),
      P("Outro", "Every where you go\nThis mandate go work for you",
        "Anywhere you go the mandate go work for you!\nAnywhere you go this mandate will work for you", notes=["", "Line 2 is the response"])],
     ["Chorus", "Chorus", "Verse 1", "Vamp", "Bridge", "Verse 2", "Vamp", "Bridge", "Outro"],
     changes=["The church's Dominion Mandate song. The \"Call:\", \"Response:\", \"Resp:\" and \":\" labels typed on the slides are in the notes; \"E sweet x9\" is in the notes.",
              "Lines typed twice in a row are on one 2-line slide; the call-and-response parts are written once and the song order sings them twice, as your copy does.",
              "\"Dominon city academy\" spelled \"Dominion City Academy\"; the response \"DCA DCA\" is put right after \"Somebody say DCA\" (it was typed after \"DLI\")."],
     check=["The call-and-response parts were typed twice with small differences (the second time has no \"Dominion Mandate is sweet, I don taste am see\"). Please check the Vamp and Bridge against how they are sung."])
song(21, "No Higher Calling (Down at Your Feet, Oh Lord)",
     [P("Chorus", "Down at Your feet, oh Lord\nIs the most high place", "In Your presence, Lord\nI seek Your face, seek Your face"),
      P("Verse 1", "There is no higher calling, no greater honor\nThan to bow and kneel before Your throne",
        "I am amazed at Your glory, embraced by Your mercy\nOh Lord, I live to worship You")],
     ["Chorus", "Chorus", "Verse 1", "Chorus", "Chorus", "Verse 1"],
     details={"author": "Greg Gulley, Lenny LeBlanc"},
     changes=["Real title No Higher Calling (writers from Shazam), with your first words in brackets.",
              "Each part is written once and the song order sings it as your copy does; the small ad libs of the second time (\"Oh, down at\", \"We seek Your face\", \"(Higher calling)\", \"I'm amazed\") are left out."],
     check=[])
song(22, "E Ba Mi Gbe Jesu Yi Ga (Join Me to Exalt Jesus)",
     [P("Chorus", "E ba mi gbe Jesu yi ga\n(Join me to Exalt Jesus)", "Een a en\n(Yes pls do)", "Se bi oun l'Oba nla\n(He is the Great King)",
        "To so 'le aiye ro\n(Who Created the earth)", "Se bi oun L'Oba nla\n(He is the Great King)", "To da gbogbo wa\n(Who created us all)",
        "Een a en\n(Yes He is)")],
     changes=["Your two copies are the same song: made from the one whose words were not cut off after the apostrophes. Each Yoruba line has its English meaning under it."],
     check=[])
song(24, "Ẹ Ṣé Gan Ni (You Do Well)",
     [P("Chorus", "Ẹ ṣé gan ni", "Ẹku' ìtọ'jú mí\n(You take care of me)", "Mo m'ore\n(I'm grateful)", "You do well oh\nYou take care of me", "Mo m'ore",
        notes=["Meaning: You do well oh"])],
     changes=["The English meaning that was a part name is in the notes of the first slide and in the title."], check=[])
song(25, parts=[
    P("Verse 1", "E get one time oh, for my life oh eh\n(E be like say my own life no get meaning at all)",
      "I no get e work oh (work oh)\nI no get money (money eh)", "No food to eat, but when\nI come pray to my God (to my God)",
      "E come answer my prayer\nE come better my life, butter my bread, sugar my tea", "Now I get work o, I don dey get money\nI don dey chop better food"),
    P("Chorus", "I come dey celebrate (hey)\nI come dey jubilate (hey)"),
    P("Vamp", "Wetin I go give you back eh (eh I go praise am well well)\nWetin I go give you back eh (eh I go praise am well well)"),
    P("Vamp 2", "My God e good o (eh I go praise am well well)\nMy God e good o (eh I go praise am well well)")],
    order=["Verse 1", "Chorus", "Chorus", "Chorus", "Vamp", "Vamp", "Vamp 2", "Vamp 2"],
    changes=["Your three copies are the same song: made into one. Each part typed several times is written once; the song order sings it as your copies do."],
    check=["Your copies differ at the end: \"Na wetin I go give you back\" / \"Wetin I go give you back\" (and \"wack\"), and \"(eh e good o well well)\" / \"(eh I go praise am well well)\". I used the two copies that agree. Please confirm.",
           "One copy sings \"Are you ready, everybody\" and \"You come dey celebrate\" instead of \"I come dey celebrate\". I used \"I\" (two copies)."])
song(26, check=[])
song(27, check=[])
song(28, "E Seun Igba Gbogbo (Thank You at All Times)",
     [P("Chorus", "E seun igba gbogbo", "E seun ojo gbogbo\n(Thank you every day)", notes=["Meaning: Thank you at all times"])],
     changes=["The English meaning that was a part name is in the notes of the first slide and in the title."], check=[])
song(30, "Ebami Gbe Baba Ga (Help Me Lift Our Father Up)",
     [P("Chorus", "Ebami gbe baba ga\n(Help me lift our Father up)", "Egbega Ebami gbe Jesu e gbe ga\n(Lift Him up, help lift Jesus, lift Him up)")],
     changes=["The English meaning that was on the same line is under its line, in brackets; the title is complete."], check=[])
song(31, "Ebami Pe Loruke Re (Help Me Call His Name)",
     [P("Chorus", "Ebami pe loruke re\n(Help me call His name)", "Emi ni tin je emi ni\n(I am that I am)", "Oloruko nla\n(The one with a mighty name)",
        "Emi ni ma se beru\n(I am and be not afraid)", "Oloruko nla nla nla nla nla nla nla\n(The one with a mighty mighty mighty mighty name)",
        "Oyigiyigi yigiyigi kabi o osi\n(Ancient of days you're unquestionable)", "Oba to toto to toto to kari aye\n(The king that rules over the earth)",
        "Emi ni, Emi ni, Emi ni, mase beru\n(I am, I am, I am, do not be afraid)")],
     merge=[23],
     changes=["\"Ebami pe loruke re\" and \"E ba mi p'oruko re\" are the same song: made from the fuller one. Each Yoruba line has its English meaning under it, in brackets (they were on the next line, and some slid onto the next slide)."],
     check=["Your two copies spell it differently (\"Ebami pe loruke re\" / \"E ba mi p'oruko re\", \"tin je\" / \"ti n'je\", \"kabi o osi\" / \"k'abio o si\", \"Oba to toto to\" / \"Oba to to to to\"). I used the fuller copy. Please confirm."])
song(32, "Ebami Rababa Fun Oba Ogo (Help Turn Around for the King of Glory)",
     [P("Chorus", "Ebami Rababa fun oba Ogo\n(Help turn around for the King of glory)",
        "Oba terere terere kariaye\n(The King who stretches across the entire universe\nThe King who is everywhere)")],
     merge=[29],
     changes=["\"Ebami Rababa fun oba Ogo\" and \"Eba mi rababa fun Oba Ogo oh\" are the same song: made from the one with the fuller English meanings."],
     check=["Your other copy sings \"Eba mi rababa fun Oba Ogo oh, Oba terere, kari aye\" with the meaning \"(Give God praise, He owns the universe)\". I used the fuller copy. Please confirm."])
song(33, "Ebube Dike (Glorious Warrior)",
     [P("Verse 1", "Ebube dike oh\n(Glorious warrior)", "Oke mmuo ne ti onwe ya\n(The Great Spirit that flaunts Himself)", "You are, the I am that I am"),
      P("Chorus", "You are, the great I am\nSo mighty are your works", "You're always turing around doing good\nYou are, the I am that I am",
        "You are\nYou are, I am that I am"),
      P("Verse 2", "Oke'osisi ana'm etu gi oh\n(The greatest of all trees, I hail You)", "Alanga na'to agbu\n(The needle that unties knots of bondage)"),
      P("Verse 3", "Mmuo n'eri mmuo\n(The Spirit that swallows every other spirit)", "Dike na dimkpa n'agha\n(Mighty Man in battle)",
        "You are, the I am that I am"),
      P("Verse 4", "Oma taa mara echi, ana'm etu gi oh\n(He who knows today and tomorrow, I salute You)",
        "O ma taa mara echi\nO wara uzo n'ikpa\n(He who makes a way in the wilderness)",
        "Echete obi esi'm ike\n(The remembrance of You fills my heart with courage)", "You are, I am that I am"),
      P("Chorus 2", "You are the great I Am\nSo mighty are works", "You're always turing around doing good\nYou are, the I am that I am")],
     ["Verse 1", "Chorus", "Verse 2", "Verse 1", "Chorus", "Verse 2", "Verse 3", "Verse 4", "Chorus 2",
      "Verse 1", "Chorus", "Verse 2", "Verse 3", "Verse 4", "Chorus 2", "Verse 3", "Verse 4", "Chorus 2"],
     details={"artist": "Chinyere Udoma"},
     changes=["Real title Ebube Dike (Glorious Warrior), Chinyere Udoma (from NotJustOk).",
              "Each part is written once and the song order sings it as your copy does (it was typed out in full, 47 slides).",
              "The English meanings that were part names are under their Igbo lines, in brackets, like the rest of the song."],
     check=["\"You're always turing around doing good\" probably means \"turning\". Left as typed: please confirm.",
            "Chorus 2 says \"So mighty are works\" where the Chorus says \"So mighty are your works\". Left as typed: please confirm."])
song(34, "Echetaram Ihe Omerem (I Remembered What He Did for Me)",
     [P("Verse 1", "Echetaram ihe omerem\n(I remembered what he did for me)"), P("Chorus", "Jesus, onye Obi Oma\n(Jesus, the good God)")],
     changes=["The line typed twice is written once and sung twice by the song order."], check=[])
song(35, "My God Is Good (Double Double)",
     [P("Chorus", "Eeeh My God is good oh\nEeeh My God is good oh", "Everything na double double oh\nEverything na double double oh",
        "Promotion double double oh\nYour money double double oh", "Your house double double oh\nYour cars double double oh"),
      P("Verse 1", "In the morning when I wake up\nI will sing my praise unto you my Lord", "I will shout I will dance to you\nYou have been my help forever ever"),
      P("Chorus 2", "Eeeh My God is good oh\nEeeh My God is good", "Eeeh your God is good oh\nEeeh your God is good oh")],
     None,
     changes=["Your three copies are the same song: made from the one with part names (\"My God Is Good (Double Double)\")."],
     check=["Your other two copies start with the verse (\"In the morning when I wake up\") and have no \"Your house / Your cars\" line. Start with the Verse if that is how it is sung."])
song(36, "Eh Eh Eh! (Hallelujah Eh Eh Eh)",
     [P("Chorus", "Eh Eh Eh!\nHallelujah eh eh eh", "Halle Hallelujah Halle", notes=["Line 1 sung 4 times, line 2 sung 2 times"])],
     merge=[39],
     changes=["\"Eh Eh Eh! x4\" and \"Eh Eh Eh! x4 1\" are the same short song: made into one; the \"x4\" / \"x2\" marks are in the notes."],
     check=["Is this the opening of \"Now Unto the Lamb Upon the Throne\" (which starts the same way)? Kept as its own song."])
X, Y = "Eh, eeh, Osuba Re mare O eh", "Osuba Re mare O eh"
song(37, parts=[
    P("Chorus", "Eh, eh, eeh, Osuba Re mare O eh\nOsuba Re mare O eh"),
    P("Chorus 2", "Olorun t'O leh mimi O\nOsuba Re mare O eh"),
    P("Verse 1", "Oba Adaked'ajo, Oba Oludaabobo mi\nMo gbe iba fun O", "Oh, Oh, Ooh, Mo fori gbale\nMo gbe iba fun O", "Oh, Oh, Ooh, Mo fori gbale"),
    P("Chorus 3", X + "\n" + Y, Y + "\n" + X, Y),
    P("Bridge", "Olorun t'O L'agbara O\n" + Y, X + "\nOlorun t'O L'agbara O"),
    P("Bridge 2", "O jikan lu'kan pa\nAwokan, Awokan ye O"),
    P("Bridge 3", "O jikan lu'kan pa\nOpa kan wo'kan le O"),
    P("Bridge 4", "Ojade n'ile Mama tan n'ile O\n" + Y, X + "\nAjinde ati Iye, Emi ni tin je Emi ni"),
    P("Bridge 5", "Giga giga giga giga ninu Olola O\n" + Y, X),
    P("Tag", Y + "\n" + X)],
    order=["Chorus", "Chorus", "Chorus 2", "Chorus", "Verse 1", "Verse 1", "Chorus 3", "Bridge", "Tag", "Bridge 2", "Tag", "Bridge 3", "Tag",
           "Bridge 4", "Tag", "Bridge 5", "Tag", "Tag", "Tag", "Tag"],
    changes=["Each part is written once and the song order sings it as your copy does: the \"Osuba Re mare O eh\" answer that comes after every Bridge line is the Tag.",
             "Your copy's Bridge 1 / 2 / 3 are now Bridge to Bridge 5, so no slide is typed twice."],
    check=[])
song(38, "Now Unto the Lamb Upon the Throne",
     [P("Intro", "Eh, eh, eh, eh\nEh, eh, eh, eh", "Eh, eh, eh, eh\nHallelujah eh, eh, eh", "Hallelujah eh, eh, eh"),
      P("Verse 1", "Now unto the One upon the throne\nWe raise a sound", "We raise a sound\nFor He is God and God alone", "Hallelujah\nHallelujah"),
      P("Verse 2", "Now unto the One upon the throne\nWe raise a sound", "We raise a sound\nFrom every nation, tribe and tongue", "Hallelujah\nHallelujah"),
      P("Chorus", "For He is worthy\nTo receive glory, honour and praise", "Now unto the One upon the throne\nWe raise a sound", "We raise a sound")],
     None,
     changes=["Your six copies are the same song: made from the fullest one (\"Eh, eh, eh, eh\", with part names). Its \"Refrain\" is the Chorus."],
     check=["Your copies differ: two say \"Now unto the One upon the throne\", four say \"the Lamb upon (or unto) the throne\". I used the fullest copy (\"the One\"). Please confirm."])

# merged songs leave the batch (their files are in the song they joined)
for k in sorted([2, 4, 23, 29, 39], reverse=True):
    del B[k]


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
json.dump(B, open(os.path.join(HERE, "batch-5.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs")
