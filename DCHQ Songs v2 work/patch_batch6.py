"""The hand corrections for batch 6, applied on top of draft.py's automatic draft (python draft.py 6 --size 40).
Run: python patch_batch6.py  -> rewrites batch-6.json. Every word still has to pass verify_words.py.
Uses the same helpers as patch_batch2.py / patch_batch5.py. Re-running it needs a fresh draft (python draft.py 6 --size 40).
Two drafted items are taken out (see LEFT_OUT): an account-details slide (not a song) and a second copy of a batch-5 song."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-6.json"), encoding="utf-8"))
assert len(B) == 40 and B[0]["from"] == ["Eh yaya eh yaya eh yaya.pro"], "batch-6.json is not the expected draft"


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
assert B[16]["from"] == ["Eseun igba gbogbo( thank you a.pro"] and B[37]["from"] == ["acc.pro"]
LEFT_OUT = {"Eseun igba gbogbo( thank you a.pro": "same song as \"E Seun Igba Gbogbo (Thank You at All Times)\" (batch 5), which already has both its lines",
            "acc.pro": "account details, not a song"}

song(0, parts=[P("Chorus", "Eh yaya eh yaya eh yaya\nEh yaya eh yaya eh yaya eh")], changes=["Normal capitals."], check=[ONE])
song(1, check=[ONE])
song(2, "Ekele M Gi Eze (I Thank You My King)",
     [P("Chorus", "Ekele m gi Eze\n(I thank you my King)", "Ihe na eme bara uba\n(The things you do is so many)", "Ahh, onye Oluebube\n(The miracle working God)",
        "Agu odo eligwe\n(The heavenly lion)", "Anyi n'achiniri Gi aka enu\n(We lift our hands to you)", "You are good\nYou are kind",
        "You are God\nOmere ihe n'ekweghi mmadu omume\n(He did what no man can do)")],
     merge=[3],
     changes=["\"Ekele M Gi Eze\" and \"Ekelem gi Eze\" are the same song: made from the fuller one. Each Igbo line has its English meaning under it; normal capitals (it had a capital on every word)."],
     check=["Your other copy (\"Ekelem gi Eze\") sings some lines differently: \"Ihe na eme buru ibu (Because You do wonderful things)\", \"Anyi na chiliri Gi aka elu\". I used the fuller copy. Please confirm."])
song(5, "Ekwak Ubok Ubok (Let Us Clap)",
     [P("Verse 1", "Ekwak ubok ubok\n(Let us clap clap)", "Ubok ubok, ubok ubok\n(Clap clap, clap clap)", "Ekwak ubok\n(Let us clap)"),
      P("Verse 2", "Enek unek\n(Let us dance)", "Unek unek, unek unek\n(Dance dance, dance dance)", "Enek unek\n(Let us dance)"),
      P("Verse 3", "E si o nkpo nkpo\n(Let us shout)", "Nkpo nkpo, nkpo nkpo\n(Shout shout, shout shout)", "E si o nkpo\n(Let us shout)"),
      P("Chorus", "E si o kpo idara\n(Shout a shout of rejoicing)", "E si o kpo idara enoabasi\n(Shout a shout of rejoicing to the Lord)")],
     None, merge=[4],
     changes=["\"Ekwak Ubok Ubok\" (2 files) and \"Ekwa ubok x3 (clap your hands)\" are the same song: made from the fuller one.",
              "The English meanings that were part names are under their lines, in brackets; each pair of identical slides is one slide."],
     check=["Your other copy spells it differently (\"Ekwa ubok\", \"Ene unek\", \"Esio mkpo mkpo\", \"Esio kpo idara ... Eno Abasi\"). I used \"Ekwak Ubok Ubok\". Please confirm."])
song(6, parts=[P("Chorus", "Ekwueme, Ekwueme\nYou are the living God oh", "Eze no one like you", notes=["Line 1 sung 2 times"])],
     changes=["The \"(x2)\" mark is in the notes (and out of the title)."], check=["Your copy has only these lines. Is the rest of the song missing?"])
song(7, "El Shaddai",
     [P("Chorus", "El Shaddai, El Shaddai\nEl Elyon na Adonai", "Age to age You're still the same\nBy the power of the name",
        "El Shaddai, El Shaddai\nErkamka na Adonai", "We will praise and lift You high, El Shaddai")],
     details={"author": "Michael Card, John Thompson", "year": 1981},
     changes=["Real title El Shaddai; writers and year from Wikipedia and hymnary.org."],
     check=["Your copy has only the chorus; the published song also has verses."])
song(8, "Elohim! The God of the Universe",
     [P("Verse 1", "Elohim! The God of the universe\nNo contest, of who You are"),
      P("Chorus", "Let every knee bow before Elohim\nLet every knee bow before Elohim", "Let every knee bow before Elohim\nGod of the universe"),
      P("Verse 2", "All power, all dominions\nFor He has given him a name that is above all other names", "At the mention of Elohim\nEvery knee shall bow, every tongue confess",
        "We worship you Elohim, we lift you Elohim\nNobody like You Jesus, let everything")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus"],
     changes=["One-line slides joined; a long line split at \"every knee shall bow\"; the \"(Repeat)\" on the last slide is the Chorus again in the song order."],
     check=["\"Nobody like You Jesus, let everything...\" stops there in your copy. Please supply the rest of the line."])
song(9, parts=[P("Chorus", "Elshaddai, Adonai\nWe worship You"),
               P("Verse 1", "All sufficient, almighty God\nSovereign One", "Yahweh of Israel\nElshaddai, Adonai", "We worship You"),
               P("Bridge", "(You are) Elshaddai\n(You are) Adonai", "We worship You")],
     order=["Chorus", "Chorus", "Verse 1", "Chorus", "Bridge", "Verse 1"],
     changes=["Each part is written once and the song order sings it as your copy does."], check=[])
song(10, parts=[P("Chorus", "Emmanuel, Emmanuel\nWhat a beautiful God you are", "Emmanuel, Emmanuel\nWhat a glorious God you are"),
                P("Bridge", "Nani gi bu Eze\nNani gi bu Eze", notes=["Meaning: You alone are King"])],
     order=["Chorus", "Bridge", "Bridge", "Bridge", "Bridge"],
     changes=["Your three copies are the same song: made from the one with part names (\"Emmanuel (What A Wonderful Lord You Are)\")."],
     check=["Your copies differ: \"What a beautiful God\" / \"What a powerful Lord\", and \"Nani gi bu Eze\" / \"Nani gi ibu Eze\". I used the copy with part names. Please confirm."])
song(11, "Emmanuel, Your Name Is God",
     [P("Chorus", "Emmanuel, Your name is God\nEmmanuel", "Your name is God\nEmmanuel"),
      P("Verse 1", "You are the Voice of the Thunder\nYou're living inside of me", "Your eyes is like the lightening\nYou're living inside of me",
        "You are the Fourth men in the fire\nYou're living inside of me", "You are the breathe of life\nYou're living inside of me"),
      P("Verse 2", "The Lion of the tribe of Judah lives in me\nHe's working inside of me"),
      P("Bridge", "God is working from my inside\nTo the outside", "Reaching everywhere\nAll over the world"),
      P("Outro", "Emmanuel\nEmmanuel, Your name is God", "Emmanuel\nYour name is God"),
      P("Tag", "Emmanuel")],
     ["Chorus", "Chorus", "Verse 1", "Chorus", "Chorus", "Verse 2", "Bridge", "Bridge", "Outro", "Outro", "Tag"],
     changes=["Each part is written once and the song order sings it as your copy does. The part name \"He's working inside of me\" is the Bridge."],
     check=["\"the Fourth men in the fire\", \"the breathe of life\" and \"Your eyes is like the lightening\" are left as typed: please confirm (\"man\", \"breath\"?)."])
song(12, "Eni Oluwa Se L'ore Da Ko Na'wo Soke",
     [P("Verse 1", "Eni Oluwa se l'ore da ko na'wo soke\n(Whoever the lord has been good to\nShould signify by a raise hand)",
        "O se mi ooo, O se mi o\n(He's been good to me, He's been good to me)", "Mo dupe l'owo o, Jesu Olugbala\n(I give thanks to Jesus the Savior)",
        "Aleluya mo wa dupe\n(Halleluyah, I've come to give thanks)", "Eniyan lo kole alaja mefa\n(The Wealthy and affluent)", "To jade laiye\n(Left the world)",
        "Mo dupe lowo o Jesu Olugbala\n(I give thanks to Jesus the Savior)"),
      P("Chorus", "Oluwa ma Seun o\nOluwa ma Seun o", "A o ye o\nOluwa ma Seun o")],
     None, merge=[13],
     changes=["Your two copies are the same song: made into one. The English meanings (part names, and some on the wrong line) are under their Yoruba lines; the empty slides removed.",
              "\"To jade laiye (left the world)\" is from your second copy."],
     check=["\"Eniyan lo kole alaja mefa (The Wealthy and affluent)\" / \"To jade laiye (Left the world)\": the meaning may be incomplete. Please confirm."])
song(14, parts=[
    P("Verse 1", "Eni toba doju ko mi\nA ba baba mi nì le", "Eni toba ro'ku kan mi\nA ba baba mi lè jò"),
    P("Chorus", "I get backing oo\nI no dey walk alonely"),
    P("Verse 2", "Eni toba doju ko mi\nA ba baba mi nì le", "Eni toba doju ko mi\nA ba baba mi nì lè jo"),
    P("Bridge", "I walk with God the father\nWalk with God the son", "I walk with God the spirit\nThree of them Join"),
    P("Bridge 2", "I walk with God the Father\nWalk With God the son", "I walk with host of angels\nAll of them Join"),
    P("Verse 3", "Eni toba robì kan mi\nA ba baba mi nì le", "Eni toba di tè moni\nA ba baba mi lè jo"),
    P("Bridge 3", "I walk with God the Father\nWalk With God the son", "I walk with God the spirit\nAll of them Join"),
    P("Vamp", "Eyah Eyah Eyah", notes=["Sung 3 times"])],
    order=["Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Chorus", "Bridge 2", "Chorus", "Verse 3", "Chorus", "Bridge", "Chorus",
           "Bridge 3", "Chorus", "Vamp", "Bridge", "Vamp", "Bridge 3"],
    changes=["One-line slides joined into 2-line slides; each part is written once and the song order sings it as your copy does.",
             "The part name \"I like this one\" (a note, not a lyric) is left out; \"/3x\" is in the notes."],
    check=["The second time through, your copy types \"Walk With the God son\", \"Walk With the son\" and \"Walk With the God the son\". I used \"Walk with God the son\" each time. Please confirm."])
song(15, "Ese Ese O (Thank You)",
     [P("Chorus", "Ese ese o, Ese o\n(Thank you)", "Ese Baba\n(Thank you father)", "Jesu mi o Eshe oo")],
     changes=["Your two copies are the same song: made into one; the English meanings are under their lines."], check=[])
song(17, "Eternally You Are Beautiful",
     [P("Chorus", "Eternally you are beautiful\nEternally you are glorious\nEternally eternally you are Go")],
     changes=["Title completed (the file name had lost its first letter); the one long line split into its three phrases."],
     check=["The last word is cut off in your copy (\"you are Go...\"). Please supply it.", ONE])
song(18, parts=[P("Chorus", "Even when I Fall Your Hand\nYou still dey hold my Hand", "Lover of my Soul\nYou nor dey break my Heart",
                  "I'll sing about Your Mercy\nI'll sing about Your Grace", "Na u dey Burst my Brain\nEvery night and day",
                  "Daddy wey dey Pamper\nDaddy wey Dey Bless", "Forever You're my Father\nNa u dey give me Rest",
                  "When I look around\nI see Your Faithfulness", "I'll bow down on my knees\nCos na u wey be the Best")],
     check=[])
song(19, "Everybody Testify You Are Good",
     [P("Chorus", "Ahh ahh ahh\nEeh eeh eeh", "Everybody testify you are good\nYou are good Jehovah you are good")],
     changes=["The first slide (the title line, missing \"body\") is left out; the title is the full line. Normal capitals."], check=[])
song(20, "A God Like You",
     [P("Chorus", "Everybody wanna be like you\nThey want power and praise like you", "But see there is no god like our God\nThere's no one like you",
        "Who gave their life like you?\nAnd who paid our price like you?", "See there's only one God that's our God\nThere's no one like you"),
      P("Verse 1", "Who can touch like you\nOr heal us like you do", "We stumble and we stray\n'Til you always get us through",
        "Who makes all things new\nAnd comes to our rescue", "Death, hell and the grave\nThey could not conquer you"),
      P("Pre-Chorus", "You became just like me\nTo unlock and set free", "This prisoner that was deeply wounded and redeemed\nThe me I could not see"),
      P("Verse 2", "Some may worship things\nBut what joy do they bring?", "They try and hide the stains\nBut can they set us free?",
        "See where would we be\nWithout Calvary", "A king upon a tree?\nSo the whole world can see"),
      P("Bridge", "Healer, father, savior\nCounselor, friend, provider", "You was, is and forever",
        "That's why I just wanna be where you are\nI'll travel life with you no matter how far"),
      P("Vamp", "Hey, hey, hey\nHey, hey, hey"),
      P("Outro", "There's no one like you\nThere's no one like you", "There's no god like our God")],
     ["Chorus", "Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "Pre-Chorus", "Chorus", "Bridge", "Bridge", "Vamp", "Pre-Chorus", "Chorus", "Outro"],
     details={"author": "Kirk Franklin, William Jeffrey", "artist": "Kirk Franklin", "year": 2011},
     changes=["Writers from Deezer; Kirk Franklin's album Hello Fear (2011).",
              "Slides of 3 and 4 lines made into 2-line slides; parts named; each part is written once and the song order sings it as your copy does.",
              "The last Pre-Chorus starts \"Became just like me\" in your copy (without \"You\"); the Pre-Chorus is used there."],
     check=[])
song(21, "Ewa Wo Bi Mo Se Njo (Come and See How I'm Dancing)",
     [P("Chorus", "Ewa wo bi mo se njo\n(Come and see how I'm dancing)")],
     changes=["The first slide (the same line without its meaning) is left out."], check=[ONE])
song(22, "He's Able (Exceedingly, Abundantly)",
     [P("Verse 1", "Exceedingly, Abundantly\nAbove all, all you could ask or think", "According to, the power\nThat worketh in you, you", notes=["Leader"]),
      P("Chorus", "God is able to do just what He said He would do\nHe's gonna fulfill every promise to you",
        "Don't give up on God, cause He won't give up on you\nHe's able"),
      P("Bridge", "Oh, oh oh oh, oh oh oh\nHe's able", notes=["Leader first, then everyone 3 times"]),
      P("Vamp", "Here we go, He's able", "He's able", "He's able yes he is\nI've tried Him, anybody tried Him",
        "He's able\nWhatever He said, He's gonna do it", "Whatever He promised, He's gonna do it\nHe's able", "I've tried him\nHe's able",
        "Somebody sing it, He's able, yes He is\nHe's able, yes He is, He's able, how many know, He's able",
        "He's not a man, that He'd lie\nWhatever He said He's gonna do it",
        notes=["Leader", "Choir (the vamp)", "Leader", "\"He's able\" sung 2 times", "\"He's able\" sung 4 times", "\"He's able\" sung 3 times"]),
      P("Verse 2", "Don't give up on God\nAnybody ever wanted to give up", "Has anybody ever wanted to throw in the towel\nAnybody know God to be able",
        "Don't give up on God, cause He won't give up on you\nHe's able", "If you know He's able tonight give Him a praise\nIf you know He's able",
        "Everybody say, oh", notes=["Leader; \"Don't give up on God\" sung 2 times"]),
      P("Outro", "Oh, oh oh oh, oh oh oh, He's able\nHe's able")],
     ["Verse 1", "Chorus", "Chorus", "Chorus", "Bridge", "Bridge", "Bridge", "Bridge", "Vamp", "Verse 2", "Outro"],
     details={"author": "Deitrick Haddon", "artist": "Darwin Hobbs"},
     changes=["Your file was named \"[Leader]\": real title He's Able (written by Deitrick Haddon, sung by Darwin Hobbs), with the first words in brackets.",
              "The Leader / Choir labels and the \"x2\", \"x3\", \"x4\" marks that were part names or typed on slides are in the notes; the song order follows your copy's part names (Chorus x2, Bridge x3)."],
     check=[])
song(23, "Eyin Sha Lawi Mayehun (You Alone Speak Without Faltering)",
     [P("Chorus", "Eyin sha lawi mayehun\n(You alone speak without faltering)", "Eyin sha l'alewi lese\n(You alone speak and perform it)",
        "Eyin sha la soro ma'tase\n(You alone speak without falsehood)", "Asoro ma'tase\n(Speak without falsehood)", "Awi mayehun\n(Who speaks without faltering)")],
     changes=["Normal capitals (it was all in capitals); the meanings that were also part names are not repeated."], check=[])
song(25, "Eze Ndi Eze N'ezo N'okpuru Ya (The King Under Whom All Kings Hide)",
     [P("Verse 1", "Eze ndi Eze n'ezo n'okpuru Ya\n(The King under whom all kings hide)"),
      P("Chorus", "Odighi onye gi na Ya n'achi eze\n(There is none who rules with You)"),
      P("Verse 2", "N'elu igwe, n'elu uwa\n(In heaven and on earth)", "Chi ukwu nanị Gi bu Okaka\n(Great God, only You are sovereign)"),
      P("Verse 3", "I loro ihe loro enyi\n(You swallow what swallowed an elephant)", "Nkpuru odum n'onu na turu ugo laa\n(The lion in its mouth wins victoriously)"),
      P("Verse 4", "Ibu Oke Muo\n(You are the Great Spirit)", "Muo ndi a na-atu egwu na-atu egwu Gi\n(All spirits fear and tremble before You)")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus"],
     merge=[24],
     changes=["Your seven copies are the same song: made from the two matching copies that translate every line. The \"Odighi onye...\" line comes back after each pair, as your other five copies sing it."],
     check=["Your copies translate some lines differently (\"The King that all Kings hide under His Coverage\" / \"The King under whom all kings hide\"; \"Spirits that are feared dread and fear you\" / \"All spirits fear and tremble before You\"). I used the two matching copies. Please confirm."])
song(26, parts=[P("Chorus", "Ezi chim le\n(My good God)", "Ogozirimu agozie\n(He has blessed me)")],
     changes=["Your two copies are the same: made into one."], check=[])
song(27, "Faithful Is Our God", [
    P("Chorus", "Faithful, faithful, faithful is our God\nFaithful, faithful, faithful is our God"),
    P("Verse 1", "I'm reaping the harvest God promised me\nTake back what the devil stole from me",
      "And I rejoice today, for I shall recover it all\nYes, I rejoice today, for I shall recover it all", notes=["", "Sung 4 times the first time"]),
    P("Chorus 2", "Holy, holy, holy is our God\nHoly, holy, holy is our God"),
    P("Chorus 3", "Jesus, Jesus, Jesus is our God\nJesus, Jesus, Jesus is our God"),
    P("Vamp", "I'm reaping the harvest God promised me\nTake back what the devil stole from me", "And I rejoice today\nFor I shall recover it all",
      notes=["Sung 12 times", "\"And I rejoice today\" sung 8 times"])],
    order=["Chorus", "Chorus", "Verse 1", "Chorus 2", "Chorus 2", "Verse 1", "Chorus 3", "Chorus 3", "Vamp"],
    details={"artist": "Hezekiah Walker & The Love Fellowship Choir"},
    changes=["Your two copies are the same song: made from the 2-line one. The \"[4x]\", \"[12x]\", \"[8x]\" marks are in the notes. Artist from Shazam and iHeart."],
    check=[])
song(28, "Blessed Be the Lord God Almighty (Father in Heaven, How We Love You)",
     [P("Verse 1", "Father in heaven, how we love you\nWe lift your Name in all the earth",
        "May your kingdom, be established in our praises\nAs your people declare your mighty works"),
      P("Chorus", "Blessed be the Lord God Almighty\nWho was and is, and is, to come", "Blessed be the Lord God Almighty\nWho reigns forever more")],
     ["Verse 1", "Chorus", "Verse 1", "Chorus"],
     details={"author": "Bob Fitts", "publisher": "Scripture in Song (Maranatha! Music)", "year": 1984, "number": 21480},
     changes=["Real title Blessed Be the Lord God Almighty (first words in brackets); writer, publisher, year and CCLI number from hymnary.org.",
              "Typed twice: each part is written once and sung twice by the song order."],
     check=[])
song(29, "Father Lee You Do Well for Me", check=[ONE])
song(30, "Breathe (Father to Child, Spirit to Spirit)",
     [P("Verse 1", "Father to child, Spirit to spirit\nLighted by Your Word", "And with Your breath of life\nThat's how I come alive", "That's how I change my world"),
      P("Chorus", "Just breathe Your Name upon me, breathe!\nJust breathe Your Name upon me, breathe!", "YOD-HAY-WAW-HAY (YHWH)\nIs Your Name, breathe Lord",
        "Just breathe Your Name upon me, breathe!"),
      P("Bridge", "Just breathe your name upon me breathe\nThat's all you need, that's all you need",
        "The breath of the Almighty makes the difference\nThat's how you come alive", "That's how you can change your world\nBreathe Breathe Breathe",
        "Lord breathe your name\nYOD-HAY-WAW-HAY (YHWH), breathe", notes=["Your copy marked this part \"From the Top\""]),
      P("Verse 2", "Just like in the beginning, breathe\nWhere I was before You formed me, breathe",
        "In the place of Koinonia (fellowship), breathe\nYOD-HAY-WAW-HAY (YHWH) is Your Name, breathe Lord", "Just breathe Your Name upon me, Breathe"),
      P("Verse 3", "When You breathe Your breath upon me, breathe!\nEverything dead comes back to life, breathe!",
        "And I move from glory to Glory, breathe!\nYOD-HAY-WAW-HAY (YHWH), is Your Name, breathe Lord", "Just breathe Your Name upon me, breathe!"),
      P("Verse 4", "For there's a spirit in man, breathe!\nAnd the breath of the Almighty, breathe",
        "Gives it understanding, breathe\nYOD-HAY-WAW-HAY (YHWH) is Your Name, breathe Lord", "Just breathe Your Name upon me, breathe!")],
     None, details={"artist": "Dunsin Oyekan"},
     changes=["Real title Breathe (Dunsin Oyekan), with the first words in brackets. Parts named; the empty slides and the empty \"Refrain\" part removed; \"YOD-HAY-WAW-HAY\" kept in capitals as typed."],
     check=[])
song(31, "Father We Praise Your Name",
     [P("Chorus", "Father we praise Your name, we praise Your name\nFather we hail Your name, we hail Your name")],
     changes=["Your two copies are the same short song: made into one (the second had only the second line)."], check=[])
song(32, parts=[
    P("Chorus", "Favour! It surrounds me like a shield\nAnd it will cover me from now", "Until the day I see my King",
      notes=["", "Repeat. Your other copy adds the leader's cues: Lift your voice and shout \"favour\"; Shout it louder, favour!"]),
    P("Verse 1", "Power! It's erupting from within\nIt is moving me from now", "Until the day I see my King", notes=["", "Repeat"]),
    P("Verse 2", "Fire! It is burning in my soul\nIt is driving me from now", "Until the day I see my King", notes=["", "Repeat"]),
    P("Verse 3", "Angels! The are all around me now\nAnd they're following me from now", "Until the day I see my King", notes=["", "Repeat"]),
    P("Verse 4", "Mercy! It has washed me from sin\nAnd it is opening doors for me", "Until the day I see my King", notes=["", "Repeat"])],
    order=["Chorus", "Verse 1", "Verse 2", "Verse 3", "Verse 4", "Chorus"],
    merge=[33],
    changes=["Your two copies are the same song: made from the fuller one. The \"(Repeat)\" typed on the slides is in the notes; the chorus typed twice is written once and the song order brings it back."],
    check=["\"Angels! The are all around me now\" probably means \"They are\". Left as typed: please confirm."])
FN = ["Feliz Navidad\nFeliz Navidad", "Feliz Navidad\nPróspero año y felicidad"]
WISH = ["I wanna wish you a merry Christmas\nI wanna wish you a merry Christmas", "I wanna wish you a merry Christmas\nFrom the bottom of my heart"]
song(34, "Feliz Navidad", [P("Verse 1", *FN), P("Chorus", *WISH)],
     ["Verse 1", "Verse 1", "Chorus", "Chorus", "Verse 1", "Verse 1", "Chorus", "Chorus", "Verse 1", "Verse 1", "Chorus", "Chorus", "Verse 1"],
     details={"author": "José Feliciano", "artist": "José Feliciano", "year": 1970},
     changes=["Your file was named \"[Verso]\": real title Feliz Navidad (José Feliciano, 1970).",
              "Five slides of website text that had been pasted in with the lyrics (\"See upcoming rock shows\", \"You might also like\"...) are taken out.",
              "\"Verso\" / \"Estribillo\" are Verse 1 / Chorus; each is written once and the song order sings it as your copy does. The \"(Ah-ha)\" ad lib is left out."],
     check=[])
song(35, parts=[P("Chorus", "Fill my cup, Lord, I lift it up Lord\nCome and quench this thirsting of my soul",
                  "Bread of Heaven, fILL me till I want no more\nFill my cup, fill it up and make me whole")],
     details={"author": "Richard Blanchard", "publisher": "Word Music", "year": 1959},
     changes=["Writer, publisher and year from hymnary.org. Lines joined so each slide has two whole phrases."],
     check=["\"Bread of Heaven, fILL me till I want no more\": the published chorus sings \"feed me\" there. Left as typed (\"fill\"): please confirm.",
            "Your copy has only the chorus; the hymn also has verses."])
song(36, parts=[
    P("Chorus", "First it was fragrance\nThen it turned to fire", "My worship is my weapon\nThis is how I win my battle"),
    P("Verse 1", "The fragrance of my worship\nRose up to the Father", "Noises, Thunderings, Earthquakes\nWere the response to my worship"),
    P("Verse 2", "The fragrance of my worship\nRose up to the Father", "Noises, Thunderings, Lightnings\nWere the response to my worship"),
    P("Bridge", "This is how I win win win\nThis is how I win", "The smoke of my worship released\nUpon the earth")],
    order=["Chorus", "Verse 1", "Verse 2", "Verse 1", "Verse 2", "Chorus", "Chorus", "Verse 1", "Verse 2", "Verse 1", "Verse 2",
           "Chorus", "Chorus", "Chorus", "Chorus", "Bridge"],
    changes=["Your four copies are the same song: made from the fullest one (with part names). Each part is written once and the song order sings it as that copy does; the empty slides removed."],
    check=[])
song(39, "I Exalt Thee",
     [P("Verse 1", "For Thou, O Lord, art high above all the earth\nThou art exalted far above all gods"),
      P("Chorus", "And I exalt Thee, I exalt Thee\nI exalt Thee, O Lord"),
      P("Instrumental", "")],
     ["Verse 1", "Verse 1", "Chorus", "Chorus", "Verse 1", "Verse 1", "Instrumental", "Chorus", "Chorus"],
     details={"author": "Pete Sanchez Jr.", "publisher": "Gabriel Music", "number": 17803},
     merge=[38],
     changes=["Your four copies are the same song: made from \"I Exault thee\" (title spelling corrected), which has part names and an \"Interlude\" (the blank Instrumental slide).",
              "Writer, publisher and CCLI number from hymnary.org and PraiseCharts (the year differs between sources, so it is left empty)."],
     check=["Your copies differ: \"And I exalt Thee\" / \"I exalt Thee\"; \"O Lord\" / \"Oh Lord\" / \"O God\"; \"far above all gods\" / \"far above all other gods\"; one copy ends \"We exalt Thee\". I used \"I Exault thee\". Please confirm."])

# merged songs and the two left-out items leave the batch
for k in sorted([3, 4, 13, 16, 24, 33, 37, 38], reverse=True):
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
    s["title"] = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s["title"])).replace("⁠", "")

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
json.dump(B, open(os.path.join(HERE, "batch-6.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(LEFT_OUT, open(os.path.join(HERE, "batch-6-left-out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs;", len(LEFT_OUT), "items left out")
