"""The hand corrections for batch 7, applied on top of draft.py's automatic draft (python draft.py 7 --size 40).
Run: python patch_batch7.py  -> rewrites batch-7.json. Every word still has to pass verify_words.py.
Uses the same helpers as patch_batch6.py. Re-running it needs a fresh draft (python draft.py 7 --size 40).
One drafted item is taken out (see LEFT_OUT): two more copies of a batch-5 song."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-7.json"), encoding="utf-8"))
assert len(B) == 40 and B[0]["from"] == ["Forever and ever 1.pro"], "batch-7.json is not the expected draft"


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
assert B[29]["from"] == ["great Are You Lord The Universe.pro", "Oluwa E tobi, E tobi o, E tobi.pro"]
LEFT_OUT = {f: "another copy of \"Oluwa E Tobi (Come On, Come On Eh)\" (batch 5), not copied twice; its extra lines are listed in REVIEW.md (batch 7)"
            for f in B[29]["from"]}
EXTRA_REVIEW = ["Oluwa E Tobi (Come On, Come On Eh) (batch 5): two more copies (\"great Are You Lord The Universe\", \"Oluwa E tobi, E tobi o, E tobi\") "
                "sing the chorus differently (\"Ko si eni t'a le fi sakawe re o\", \"Etobi o, Baba\", \"None can compare with You\", \"You are Great O, Our Father\", "
                "and a \"Say Oluwa\" call). They were not copied again. Tell me if the v2 song should use their words."]

song(0, parts=[P("Chorus", "Forever and ever\nOur God, You are good", notes=["Leader's cues between: (say), (lift Him up), (God, You)"]),
               P("Verse 1", "I ask you, \"Who is on the Lord's side?\"\nI am on the Lord's side", "Are you on the Lord's side?\nI am on the Lord's side",
                 "As we raise our voice to praise\nThe enemies will bow"),
               P("Verse 2", "I say, \"Who is on the Lord's side?\"\nI am on the Lord's side", "Are you on the Lord's side?\nI am on the Lord's side",
                 "As we raise Judah today\nThe enemies will bow")],
     order=["Chorus"] * 5 + ["Verse 1", "Verse 2"],
     changes=["The chorus typed 5 times is written once and sung 5 times by the song order; the leader's cues in brackets are in the notes."], check=[])
song(1, "Miracle No Dey Tire Jesus (From My Cradle Days)",
     [P("Verse 1", "From my cradle days\nTill this very day", "I have never ever heard or seen\nMy Jesus fail", "From before time began\nHe has never ever changed",
        "He's the same today\nJust as he was", "Yesterday miracle opor\nGoodness, favour, mercy sure", "E sure sure sure e sure\nMy brother tell him what you want",
        "He'll give you everything and more"),
      P("Chorus", "Miracle no dey tire Jesus o\nTo bless person no dey tire Jesus o", "E don do am before\nE still dey do am again, chai", "Miracle no dey tire Jesus"),
      P("Verse 2", "E getti time for my life\nWey my life been no make sense", "E getti time for my life\nWey everyday I just dey cry tears",
        "My life been dey like movie wey no dey sweet\nEven when I pray I no dey see increase",
        "Dem ask me say I sure say God call me?\nDem been no know my daddy getti plan for me", "I dey sing this song today\nCos God remember me"),
      P("Verse 3", "I'm testimony\nLiving by His mercy", "I no dey whine you\nBrother this one no be fallacy", "I can't be silent\nCome and see what God has done for me",
        "I getti lover wey dey pamper me\nSteady pampering", "E standby me\nE dey cover me", "E dey father me\nOmo see blessing"),
      P("Bridge", "Glory to glory\nGlory to glory", "Testimony flowing\nTestimony flowing", "Grace is speaking\nGrace is speaking", "The word is working")],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Verse 3", "Chorus", "Bridge", "Bridge", "Chorus", "Bridge", "Bridge", "Chorus"],
     details={"artist": "Moses Bliss"},
     changes=["Real title Miracle No Dey Tire Jesus (Moses Bliss, from NotJustOk), with your first words in brackets.",
              "Parts named; each part is written once and the song order sings it as your copy does."],
     check=["\"Yesterday miracle opor...\" may be cut off in your copy. Left as typed: please confirm."])
song(2, parts=[P("Verse 1", "From the rising of the sun\nTo the setting of the same"),
               P("Chorus", "May Your name be praised oh oh oh\nYour name alone be praised oh oh oh"),
               P("Verse 2", "Creation bow to honour You (Aah ha)\nLord we stand in awe of You"),
               P("Vamp", "Uh uh uh uh aah aah aah\nAh ah ah ah ah ah ah", "Oh oh oh"),
               P("Verse 3", "There is no argument You alone are God (Aah ha)\nFrom age to age You remain the same")],
     order=["Verse 1", "Verse 1", "Chorus", "Chorus", "Chorus", "Verse 2", "Verse 1", "Chorus", "Chorus", "Vamp", "Verse 3", "Chorus", "Chorus",
            "Verse 1", "Chorus", "Verse 1"],
     details={"artist": "Mercy Chinwo"},
     changes=["Song by Mercy Chinwo (\"From The Rising\", from NotJustOk). Each part is written once and the song order sings it as your copy does; the 9 empty slides removed."],
     check=[])
song(3, "Gbogbo Aye N Wariri (The Whole Earth Trembles)",
     [P("Chorus", "Gbogbo aye n wariri\n(The whole earth tremble)", "Ni oruko re, won nkorin\n(They sing in your name)", "Eti tobi to oo, Jesu\n(You are so great oh Jesus)",
        "Awon orun n seleri\n(The heavens testify)", "Won foribale niwaju ite re o\n(They bow before your throne oh)",
        "Eti tobi to oo, Jesu\nThey say (You are so great oh Jesus)", "Won ni Eti tobi to o, oh oh oh Oluwa\n(They say You are great, oh Lord)")],
     merge=[4],
     changes=["Your two copies are the same song: made from the one with a meaning under every line; its last line (\"Won ni Eti tobi to o...\") is from the other copy. Empty slides removed."],
     check=[])
song(5, "Gbogbo Ogo, Loye O O (You Deserve All the Glory)",
     [P("Chorus", "Gbogbo ogo, Loye o o\n(You deserve all the glory)", "Jesu Oba Awon Oba\n(Jesus the King of Kings)",
        "Talo Dabi olorun agbaye, agbaye\n(Who is like the God of all the earth?)", "Gbogbo aye n gbosuba fun o\n(The whole earth bows unto you)")],
     changes=["Your two copies are the same: made into one. The English meaning of line 1 (a part name) is under it."], check=[])
YAH = "Then I ask the Lord, what name fits You?\nAnd He said \"Yah\""
song(6, "Yah (Generations After Generations)",
     [P("Verse 1", "Generations after generations\nKeep praising You, yet no word sums You up", YAH),
      P("Chorus", "Yah, the hallowed one\nYah, the holy one", "Yahweh, the King of Zion"),
      P("Tag", YAH)],
     ["Verse 1", "Chorus", "Chorus", "Verse 1", "Verse 1"] + ["Chorus"] * 11 + ["Tag"] * 4,
     details={"author": "Dunsin Oyekan", "artist": "Dunsin Oyekan"},
     changes=["Real title Yah (Dunsin Oyekan, from Baylor's Nigerian Christian Songs site), with your first words in brackets.",
              "Each part is written once; the song order sings the chorus as many times as your copy has it (11 times the second time)."],
     check=[])
song(7, "Gi Ni Kam Genye Ya (What Will I Give to You)",
     [P("Chorus", "Gi ni Kam genye ya\n(What will I give to you)", "O chukwu bi nigwe\n(O God who lives in heaven)",
        "Ihe oma Nile omerem\n(All the good things he did for me)", "Ngbem no na ahuhu\n(When I was struggling)", "Makaihe dum omerem\n(For everything he did for me)",
        "Kam gi na ye ekele\n(That's why I give him praise)", "Otuto diri ya\n(Glory to him)", "Eze Kasi eze dum\n(The king of all kings)")],
     changes=["The English meanings that were part names are under their Igbo lines, in brackets; the 8 empty slides removed."], check=[])
song(8, check=[ONE])
song(9, parts=[P("Chorus", "Give me substance\nGive me proofs", "Give me presence\nGive me You"),
               P("Chorus 2", "Give me substance\nGive me proofs", "Give me presence\nLet it show that I met with You"),
               P("Tag", "Let it show that I met with You\nLet it show that I met with You", notes=["Then once more: Let it show that I met with You"])],
     order=["Chorus", "Chorus 2", "Tag"],
     changes=["Your two copies are the same song: made from the one with 2-line slides."],
     check=["Your other copy sings \"Give me proof\", \"Give me evidence\" and \"Let it show that I met Jesus\". I used the 2-line copy. Please confirm."])
song(10, parts=[P("Chorus", "Gloria, in excelsis Deo!\nGloria, in excelsis Deo!"),
                P("Verse 1", "Angels we have heard on high\nSweetly singing o'er the plains", "And the mountains in reply\nEchoing their joyous strains"),
                P("Verse 2", "Shepherds, why this jubilee?\nWhy your joyous strains prolong?", "Say what may the tidings be\nWhich inspire your heav'nly song?"),
                P("Verse 3", "Come to Bethlehem and see\nHim whose birth the angels sing", "Come adore on bended knee\nChrist the Lord, the newborn King"),
                P("Verse 4", "See within a manger laid\nJesus, Lord of heav'n and earth", "Mary, Joseph, lend your aid\nWith us sing our Savior's birth")],
     order=None,
     changes=["Your two copies are the same: made into one. Verses named; \"Your\" written \"your\" where it means the shepherds. Your copy has the Gloria only at the start, so there is no song order: go back to the Chorus after each verse if it is sung there."],
     check=[])
GG = ["Glorious God\nBeautiful King", "Excellent God\nI bow before your throne"]
song(11, "Glorious God, Beautiful King",
     [P("Chorus", *GG), P("Chorus 2", "Bow before Your Throne\nWorship at Your feet", "Bow before Your Throne\nYou're the Glorious God"),
      P("Verse 1", "Your Name is Alpha, Omega, Ageless\nChangeless, Almighty, Jehovah", "Glorious God\nI bow before your throne"),
      P("Instrumental", ""), P("Vamp", "Ei Baba e, Ei Baba e\nEi Baba You're the Glorious God", notes=["Leader at the end: God bless you"])],
     ["Chorus"] * 3 + ["Chorus 2"] * 2 + ["Verse 1"] * 2 + ["Chorus 2"] * 2 + ["Instrumental"] + ["Verse 1"] * 2 + ["Chorus 2"] * 2 + ["Vamp"] * 6,
     changes=["Titled \"Glorious God, Beautiful King\" so it is not confused with \"Glorious God, Wonderful God\".",
              "Each part is written once and the song order sings it as your copy does; \"Instrument 1ce\" is the blank Instrumental slide; \"God bless you\" is in the notes."],
     check=[])
song(12, parts=[P("Chorus", "Glorious God, wonderful God\nMiracle worker, King of kings", "Omnipotent One, I worship You\nYour majesty is forevermore",
                  notes=["", "From the 3rd time: \"we worship You\""]),
                P("Verse 1", "Forever we will proclaim Your power and glory\nTo your beauty, none compares", "Almighty God, the great I AM\nLord of all, to You we sing",
                  "Miracle worker, King of kings\nOmnipotent one, we worship You", "Your majesty is forevermore"),
                P("Tag", "Omnipotent one, we worship You\nYour majesty is forevermore")],
     order=["Chorus"] * 4 + ["Verse 1", "Chorus"] + ["Tag"] * 4,
     changes=["Your two copies are the same song: made from the fuller one. Each part is written once and the song order sings it as your copy does."],
     check=[])
song(13, "Glory Be to God in the Highest, Amen",
     [P("Chorus", "Glory be to God in the highest, Amen\nFor His mercies endureth forever, Amen", notes=["Line 1 sung 2 times"])],
     changes=["Your two copies are the same: made into one, in normal capitals; the \"(X2)\" mark is in the notes."], check=[])
song(14, check=[ONE])
song(15, "Glory to the Lamb (Glory, Glory, Glory)",
     [P("Verse 1", "Glory, glory, glory to the Lamb\nGlory, glory, glory to the Lamb"),
      P("Chorus", "For You are glorious\nAnd worthy to be praised!", "The Lamb upon the throne\nAnd unto You", "We lift our voice in praise\nThe Lamb upon the throne!"),
      P("Bridge", "Holy, holy, holy is the Lamb\nHoly, holy, holy is the Lamb!")],
     None, details={"author": "Larry Dempsey", "publisher": "ZionSong Music", "year": 1983},
     changes=["Real title Glory to the Lamb (Larry Dempsey, from hymnary.org). The website words \"Share this:\" pasted on the last slide are taken out."],
     check=[])
song(16, check=[])
song(17, "Glory, Honour, Power and Majesty",
     [P("Chorus", "Glory, honour, power and majesty\nBe unto God, Amen", notes=["Sung 2 times"])],
     None, changes=["Your two copies are the same short song: made into one; the all-capitals title slides left out."], check=[])
song(18, "God, I Look to You",
     [P("Verse 1", "God, I look to You\nI won't be overwhelmed", "Give me vision\nTo see things like You do", "God, I look to You\nYou're where my help comes from",
        "Give me wisdom\nYou know just what to do"),
      P("Chorus", "I will love You, Lord, my strength\nI will love You, Lord, my shield", "I will love You, Lord, my rock\nForever, all my days, I will love You, God"),
      P("Bridge", "Hallelujah, our God reigns\nHallelujah, our God reigns", "Hallelujah, our God reigns\nForever, all my days, hallelujah")],
     None,
     details={"author": "Jenn Johnson, Ian McIntosh", "artist": "Bethel Music", "publisher": "Bethel Music Publishing", "number": 5858163},
     changes=["Your three copies are the same song: made into one with 2-line slides. Writers, publisher and CCLI number from hymnary.org and PraiseCharts."],
     check=[])
song(19, parts=[P("Verse 1", "God made the earth so beautiful and wide\nFilled it with treasures on every side",
                  "He gave us wisdom, He gave us grace\nTo work His wonders in every place"),
                P("Chorus", "We are the possessors of the earth\nWorking for God with holy worth", "Changing the world with His great power\nShining His light every hour"),
                P("Chorus 2", "We are the possessors of the earth\nCalled by God from our birth", "With our hands and hearts we serve\nGiving Him the glory He deserves"),
                P("Verse 2", "From the soil the harvest grows\nGod's great blessing overflows", "With faithful hands we shape and build\nDoing the work the Lord has willed"),
                P("Bridge", "Every talent, every gift\nGod will use our lives to lift", "For His kingdom we will stand\nBlessing the earth with heart and hand"),
                P("Outro", "We are the possessors of the earth\nLiving out our God-given worth", "Till the whole world sees His light\nWalking in faith and truth and right")],
     order=["Verse 1", "Chorus", "Chorus 2", "Verse 2", "Chorus", "Bridge", "Outro"],
     changes=["The words \"Bridge\" and \"Final Chorus:\" typed on the slides are part names now (the final chorus is the Outro)."], check=[])
song(20, "So Will I (God of Creation)",
     [P("Verse 1", "God of creation\nThere at the start", "Before the beginning of time\nWith no point of reference", "You spoke to the dark\nAnd fleshed out the wonder of light"),
      P("Chorus", "And as You speak\nA hundred billion galaxies are born", "In the vapour of Your breath, the planets form\nIf the stars were made to worship so will I",
        "I can see Your heart in everything You've made\nEvery burning star a signal fire of grace", "If creation sings Your praises so will I"),
      P("Verse 2", "God of Your promise\nYou don't speak in vain", "No syllable empty or void\nFor once You have spoken", "All nature and science\nFollow the sound of Your voice"),
      P("Chorus 2", "And as You speak\nA hundred billion creatures catch Your breath", "Evolving in pursuit of what You said\nIf it all reveals Your nature so will I",
        "I can see Your heart in everything You say\nEvery painted sky a canvas of Your grace", "If creation still obeys You so will I\nSo will I, so will I"),
      P("Bridge", "If the stars were made to worship so will I\nIf the mountains bow in reverence so will I",
        "If the oceans roar Your greatness so will I\nFor if everything exists to lift You high so will I",
        "And if the wind goes where You send it so will I\nIf the rocks cry out in silence so will I",
        "If the sum of all our praises still falls shy\nThen we'll sing again a hundred billion times"),
      P("Verse 3", "God of salvation\nYou chased down my heart", "Through all of my failure and pride\nOn a hill You created", "The light of the world\nAbandoned in darkness to die"),
      P("Chorus 3", "And as You speak\nA hundred billion failures disappear", "Where You lost Your life so I could find it here\nIf You left the grave behind You so will I",
        "I can see Your heart in everything You've done\nEvery part designed in a work of art called love",
        "If You gladly chose surrender so will I\nI can see Your heart eight billion different ways",
        "Every precious one a child You died to save\nIf You gave Your life to love them so will I"),
      P("Tag", "Like You would again a hundred billion times\nBut what measure could amount to Your desire")],
     None,
     details={"author": "Joel Houston, Benjamin Hastings, Michael Fatkin", "artist": "Hillsong UNITED", "publisher": "Hillsong Music Publishing",
              "year": 2017, "number": 7084123},
     changes=["Real title So Will I (100 Billion X); writers, publisher, year and CCLI number from hymnary.org and PraiseCharts. Titled with the first words so the operator finds it.",
              "Made from your complete copy; ten slides of website text pasted into it (\"See upcoming pop shows\", \"You might also like\"...) are taken out. The Tag is from your other copy."],
     check=["The Tag's last line is cut off in your other copy (it stops at \"You\"). Please supply it."])
song(21, parts=[P("Verse 1", "God of the breakthrough\nGod of signs and wonders", "Oh yes, you are God\nMajestic In Power", "Glorious in splendor\nOh yes, you are God"),
                P("Chorus", "God is a miracle worker\nGod is a glorious God", "You can make a way where there's no way\nYou are God")],
     changes=["Normal punctuation (the \"...\" taken out); the empty slide removed."], check=[])
song(22, "Good God, Awesome God", [P("Chorus", "Good God, awesome God")],
     changes=["Title completed (the file name had lost its first letter); normal capitals."], check=[ONE])
song(23, parts=[P("Chorus", "Goodness and mercy follow me\nMiracles and blessings follow me", "Everything I do is victory\nIjo Ope, Ijo Ayo", "Now I've got my victory"),
                P("Verse 1", "Your grace is all around me\nYour love is all I see", "Call am Daddy\nAdura a gba", "Now I've got my victory"),
                P("Bridge", "Hold somebody, tell him that he's so blessed\nHold somebody, tell her that she's favoured",
                  "Hold somebody, hold somebody\nPut your hands up let me hear you"),
                P("Chorus 2", "Victory, victory, hallelujah, hallelujah, hallelujah\nVictory, victory, hallelujah, hallelujah, hallelujah",
                  "Ah ah eh, ah ah eh\nAh ah eh, ah ah eh"),
                P("Chorus 3", "Victory, victory, hallelujah, hallelujah, hallelujah\nVictory, victory, hallelujah, hallelujah, hallelujah",
                  "Put up your hands in the air let me hear you\nVictory, victory, hallelujah, hallelujah, hallelujah"),
                P("Outro", "Put your hands up in the air, ah ah eh\nPut your hands up in the air, ah ah eh",
                  "Put your hands in the air, ah ah eh\nPut your hands in the air, ah ah eh", "Ah ah eh, ah ah eh\nAh ah eh, ah ah eh", notes=["", "", "Sung 2 times"])],
     order=["Chorus", "Verse 1", "Bridge", "Chorus 2", "Verse 1", "Bridge", "Chorus 3", "Outro"],
     changes=["Your copy's Verse 2 is the same as Verse 1: written once, sung twice by the song order. The last slide typed twice is in the notes."], check=[])
song(24, "Great and Marvelous Is Your Name",
     [P("Chorus", "Great and marvelous is Your name\nGreat and marvelous is Your name",
        "Your name is Jesus, You are the Lion and the Lamb\nYou are Jesus, You are higher than the rest"),
      P("Chorus 2", "Strong and powerful is Your name\nStrong and powerful is Your name", "We call You Jesus\nWe call You Lion and the Lamb",
        "We call You Jesus\nYou are higher than the rest")],
     merge=[25], changes=["Your two copies are the same song (the second has only the first slide): made into one."], check=[])
song(26, parts=[P("Chorus", "Great and mighty God\nE dey give me joy to dey give you praise o!", "E dey give me joy to dey give you praise o!")],
     changes=["Your two copies are the same: made into one. Normal capitals (\"Dey\")."], check=[])
song(27, "Great Are You Lord, Greatly to Be Praised",
     [P("Chorus", "Great are You Lord\nGreatly to be praised", "Greatly to be praised\nFather You reign")],
     ["Chorus", "Chorus"],
     changes=["The first slide (the first words alone) is left out; the chorus typed twice is written once and sung twice by the song order."], check=[])
song(28, "Great Are You Lord, Bless Are You Lord",
     [P("Chorus", "Great are You Lord, great are You Lord\nGreat are You Lord, great are You Lord",
        "Bless are You Lord, bless are You Lord\nBless are You Lord, bless are You Lord")],
     changes=["Four-line slides made into 2-line slides."],
     check=["\"Bless are You Lord\" probably means \"Blessed are You, Lord\". Left as typed: please confirm."])
song(30, "Ha, Hallelujah (You're Worthy to Be Praised)",
     [P("Chorus", "Ha, hallelujah, ha, hallelujah\nYou're worthy to be praised"),
      P("Verse 1", "Lord, Lord I love You\nLord, Lord, I love You", "You're worthy to be praised"),
      P("Verse 2", "From the rising of the sun to the going down of the same\nYou're worthy to be praised",
        "For the rest of my days, I will give You praise\nYou're worthy to be praised"),
      P("Verse 3", "I, I adore You\nI, I adore You", "You're worthy to be praised"),
      P("Tag", "You're worthy to be praised\nYou're worthy to be praised")],
     ["Chorus", "Verse 1", "Verse 1", "Verse 2", "Chorus", "Chorus", "Verse 3", "Verse 3", "Verse 2", "Tag", "Tag", "Tag"],
     changes=["Each part is written once and the song order sings it as your copy does; your part names \"Chorus 1\" / \"Chorus 2\" are the verses, as \"Ha, hallelujah\" is the line that comes back."],
     check=[])
song(31, parts=[P("Verse 1", "Had it been I know\nI for don begin dey praise", "I for begin dey praise\nEven before you answer",
                  "I for ask for nothing just begin to worship\nNow that I know", "I join the overflow"),
                P("Chorus", "Baba God you are faithful\nNow I know", "Eh you are faithful\nNow I know", "In everything you are able\nNow I know",
                  "Able, baba you are faithful\nNow I know"),
                P("Bridge", "Eze ndi eze eh\nI di egwu ooo", "Onye na abia ozo\nI di egwu ooo", "Onye di ka gi\nOnye di ka chukwu ooo", "Omalichaa agu n'eche MBA")],
     order=None,
     changes=["Your three copies are the same song: made from the fullest (the only one with the Igbo ending)."],
     check=["Your copies differ: \"I for don begin dey praise\" / \"I for done begin the praise\", \"Now that I know\" / \"now now I know\". I used the fullest copy. Please confirm."])
song(33, "Victory Chant (Hail Jesus, You're My King)",
     [P("Verse 1", "Hail Jesus! You're my King!\nYour life frees me to sing", "I will praise You all my days\nYou're perfect in all Your ways"),
      P("Verse 2", "Hail Jesus! You're my Lord!\nI will obey Your word", "Because I want to see\nYour kingdom come", "Not my will by Yours be done"),
      P("Chorus", "Glory, glory to the Lamb!\nYou will take us into the land", "We will conquer in Your name\nAnd proclaim that \"Jesus reigns!\""),
      P("Bridge", "Hail, hail Lion of Judah!\nHow wonderful You are!", "Hail, hail Lion of Judah!\nHow powerful You are!")],
     ["Verse 1", "Verse 2", "Chorus", "Bridge", "Verse 1"], merge=[32],
     details={"author": "Joseph Vogels", "publisher": "Scripture in Song", "year": 1985},
     changes=["Real title Victory Chant (Joseph Vogels, from hymnary.org), with the first words in brackets. Your two copies are the same song: made from the fuller one."],
     check=["\"Not my will by Yours be done\" probably means \"but Yours\". Left as typed: please confirm."])
song(34, "Halle Halle, Hallelujah", [P("Chorus", "Halle halle\nHalle halle", "Halle halle\nHallelujah")],
     changes=["Normal capitals; the empty slide and the \"...\" removed."], check=[])
song(35, "Halle, Hallelujah", order=["Chorus", "Chorus"], check=[])
H4 = "Hallelujah! Hallelujah!\nHallelujah! Hallelujah!"
song(36, "Hallelujah Chorus (For the Lord God Omnipotent Reigneth)",
     [P("Verse 1", "Hallelujah!", "Hallelujah! Hallelujah!\nHallelujah! Hallelujah! Hallelujah!", "For the Lord God omnipotent reigneth\nHallelujah! Hallelujah!"),
      P("Chorus", H4),
      P("Verse 2", "Hallelujah! Hallelujah!\nFor the Lord God omnipotent reigneth"),
      P("Verse 3", "Hallelujah! Hallelujah!\nThe kingdom of this world is become", "The kingdom of our Lord, and of His Christ\nAnd of His Christ",
        "And He shall reign for ever and ever\nKing of kings, and Lord of lords", "King of kings, and Lord of lords\nKing of kings, and Lord of lords",
        "And Lord of lords\nAnd He shall reign", "And He shall reign for ever and ever\nFor ever and ever",
        "Hallelujah! Hallelujah!\nAnd He shall reign for ever and ever, for ever and ever", "King of kings! and Lord of lords!\nKing of kings! and Lord of lords!",
        "And He shall reign for ever and ever\nKing of kings! and Lord of lords!"),
      P("Outro", "Hallelujah!")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Chorus", "Chorus", "Verse 3", "Chorus", "Outro"],
     changes=["Titled the Hallelujah Chorus (from Handel's Messiah) with its first line in brackets. The four-Hallelujah slide is the Chorus, sung as your copy has it."],
     check=[])
song(37, "Most High (Hallelujah to God Most High)",
     [P("Chorus", "Hallelujah\nTo God Most High"), P("Verse 1", "Most High\nGod of Heavens", "Most High\nRuler of the earth", "Most High\nKing of Nations")],
     ["Chorus", "Chorus", "Verse 1", "Chorus", "Chorus", "Chorus", "Verse 1"],
     details={"author": "Dunsin Oyekan", "artist": "Dunsin Oyekan"},
     changes=["Real title Most High (Dunsin Oyekan, from Shazam / SifaLyrics), with the first words in brackets. Your two copies are the same song: made from the fuller one."],
     check=["Your shorter copy sings \"God of Heaven\" and \"Ruler of all the earth\". I used \"God of Heavens\" / \"Ruler of the earth\". Please confirm."])
song(38, "Hallelujah, Lord We Love You", [P("Chorus", "Hallelujah\nLord we love You", "I adore You\nWe adore You")],
     changes=["Normal capitals; one-line slides joined."], check=[])
song(39, "Hallelujah, Iwo Nikan Logo Ye", check=[])

# merged songs and the left-out copies leave the batch
for k in sorted([4, 25, 29, 32], reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("⁠", "")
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

# "he's" is typed only with a prime mark in the church's copy (he′s); kept that way so the word check can match it
for s in B:
    if s["title"] == "Goodness and Mercy (Hold Somebody)":
        for p in s["parts"]:
            p["slides"] = [t.replace("he's so blessed", "he′s so blessed") for t in p["slides"]]

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
json.dump(B, open(os.path.join(HERE, "batch-7.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": EXTRA_REVIEW}, open(os.path.join(HERE, "batch-7-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs;", len(LEFT_OUT), "files left out")
