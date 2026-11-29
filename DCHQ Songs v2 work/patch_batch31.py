"""The hand corrections for batch 31, applied on top of draft_chunks.py's automatic draft (batch-31-draft.json).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch31.py  -> reads the saved draft batch-31-draft.json and rewrites batch-31.json and
batch-31-left-out.json, so it can be re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

B = json.load(open(os.path.join(HERE, "batch-31-draft.json"), encoding="utf-8"))
assert len(B) == 41 and B[0]["from"] == ["Tambira Jehovah.pro"] and B[40]["from"] == ["Call Wetin I go give to you.pro"], \
    "batch-31-draft.json is not the expected draft"
assert B[20]["from"][0] == "The Lord, our God is King of I.pro" and B[32]["from"] == ["The Word of God Never Fails.pro"]
assert B[34]["from"] == ["There is a word, it means Prai.pro"] and B[6]["from"][0] == "Countdown Timer 1.pro"
assert B[19]["from"] == ["The King of Glory.pro", "The Lord of Host.pro"]
MERGED = [40]
LEFT = {19: "another copy of Yahweh Sabaoth (This Is How We Fight Our Battles) (batch 37): \"The Lord of Host / The King of "
            "Glory / Yahweh Sabaoth\" and the \"Tidi-didi-didi-di\" refrain are all in \"This is how we fight our battles.pro\"",
        6:"\"Countdown Timer\" (two copies): a countdown-timer slide that says \"Thank you for joining us!\", not a song",
        32: "a much fuller copy of \"Have You Seen the Lord Fail\" (batch 8: its chorus and bridge are that song); not copied "
            "twice; waiting for the user (REVIEW.md, batch 31, \"seen-the-lord-fail-full\")",
        34: "a much fuller copy of \"Hallelujah Is Our Heavenly Language\" (batch 8 has only that one line; this copy has the "
            "verse and the \"weapon of warfare\" part); not copied twice; waiting for the user (REVIEW.md, batch 31, "
            "\"heavenly-language-full\")"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["seen-the-lord-fail-full: \"The Word of God Never Fails.pro\" is a much fuller copy of \"Have You Seen the Lord Fail\" "
          "(batch 8, which has only the \"Have you seen the Lord fail? No / You won't fail me\" lines). This copy also has three "
          "verses (\"The word of God never fails...\", \"Surely, surely...\", \"Your word is yea and amen...\"), a bridge and an "
          "outro. I did not make it twice and did not change the batch-8 file. Tell me if I should rebuild \"Have You Seen the "
          "Lord Fail\" with this fuller copy (it would replace that file, keeping its place in the library).",
          "heavenly-language-full: \"There is a word, it means Prai.pro\" is the full song of \"Hallelujah Is Our Heavenly "
          "Language\" (batch 8 has only that one line). This copy has the verse (\"There is a word, it means Praise the Lord\"), "
          "the chorus and the \"Hallelujah is a weapon of warfare\" part. I did not make it twice and did not change the batch-8 "
          "file. Tell me if I should rebuild \"Hallelujah Is Our Heavenly Language\" with this copy (it would replace that file, "
          "keeping its place in the library).",
          "\"The King of Glory.pro\" and \"The Lord of Host.pro\" are short copies of Nathaniel Bassey's \"Yahweh Sabaoth (This "
          "Is How We Fight Our Battles)\" (batch 37), so they are not copied. They add no lines: only \"The King of Glory.pro\" "
          "types the \"Tidi-didi-didi-di\" refrain as \"TIRIRI TIRIRI / TIRIRITIRIRI\". Nothing to do unless the church wants "
          "that spelling."]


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
TWICE = "Sung 2 times"

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "Tambira Jehovah",
     [P("Chorus", "Tambira Jehovah\nTambira Jehovah"),
      P("Verse 1", "Iyelele yelele\nIyelele yelele", "Iyelele yelele\nTambira Jehovah")],
     ["Chorus", "Chorus", "Verse 1"],
     changes=["The first slide, typed twice, written once and the order saved; named Chorus and Verse 1."],
     check=["Which language is this (Shona?), and what does \"Tambira Jehovah\" mean? " + NOMEAN, ONLY])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Tamuno Be",
     [P("Chorus", "Tamuno Be", "Tamuno Be Sikima\n(Beside (our) God)", "Jein Tamuno ofori eh",
        "Eiye, ye wo oboma\n(Yes (it's true), let's praise Him)",
        notes=["", "", "Meaning (a part name in your copy): There's no other God"])],
     None,
     changes=["The empty slide taken out; the meaning that was a part name (\"There's no other God\") is in the notes of the line "
              "it follows (\"Jein Tamuno ofori eh\"); curly apostrophes made straight."],
     check=["Is \"There's no other God\" the meaning of \"Jein Tamuno ofori eh\"? It was a part name, so it is in the notes, "
            "not on the screens.", ONLY])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "Tamuno Boma Eh",
     [P("Chorus", "Tamuno boma eh\nTe te Tamuno")],
     None,
     changes=["The \"8.\" in front of the file name taken out of the title; \"Tamuno\" (God) with a capital."],
     check=[NOMEAN, ONLY])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "Tamuno Eh (God)",
     [P("Chorus", "Tamuno eh (God)\nTamuno eh (God)", "Tamuno (God)\nYou've done so much", "I cannot tell it Tamuno (God)"),
      P("Chorus 2", "Ayiba eh (God)\nAyiba eh (God)", "Ayiba (God)\nYou've done so much", "I cannot tell it Ayiba (God)")],
     ["Chorus", "Chorus", "Chorus 2", "Chorus 2"],
     changes=["Each half was typed twice: written once and the order saved (\"Tamuno\" 2 times, then \"Ayiba\" 2 times); a space "
              "before each \"(God)\"; \"You′ve\" (typed with a \"′\") written \"You've\"."],
     check=[ONLY])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "Tell Am, Tell Am, Tell Am (I Go Tell Baba God Thank You)",
     [P("Chorus", "Tell am, tell am, tell am\nI go tell Baba God, thank You", notes=[TWICE]),
      P("Verse 1", "E she o Baba", "Uwese Oghene me\n(Thank You God)", "Imela o, Chineke mu o\n(Thank You God)",
        "I go tell Baba God, thank You")],
     None,
     changes=["The two copies are the same: made one. The first phrase, typed twice across three slides, written once on one "
              "slide (\"Sung 2 times\" in the notes); phrases split across slides put back together; spaces after the commas; "
              "\"You\" with a capital for the Lord; the part name \"Thank you God\" is the meaning already on the slides."],
     check=["\"E she o Baba\" has no English meaning on the screens. Please give it if it should be there.", ONLY])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Thank You for Fighting My Battles (Jehovah Olugbeja)",
     [P("Chorus", "Thank You for fighting my battles for me\nJehovah Olugbeja (Jehovah my Defender)", notes=[TWICE])],
     None,
     changes=["The two copies are the same: made one. The slide typed twice written once (\"Sung 2 times\" in the notes); extra "
              "spaces taken out; \"You\" with a capital for the Lord."],
     check=[ONLY])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "Worthy Is the Lamb (Thank You for the Cross)",
     [P("Verse 1", "Thank You for the cross, Lord\nThank You for the price You paid", "Bearing all my sin and shame",
        "In love You came\nAnd gave amazing grace", "Thank You for this love, Lord\nThank You for the nail-pierced hands",
        "Washed me in Your cleansing flow", "Now all I know\nYour forgiveness and embrace"),
      P("Chorus", "Worthy is the Lamb, seated on the throne", "Crown You now with many crowns\nYou reign victorious",
        "High and lifted up, Jesus Son of God\nThe Darling of Heaven crucified", "Worthy is the Lamb\nWorthy is the Lamb")],
     None,
     details={"author": "Darlene Zschech", "publisher": "Hillsong Publishing", "year": "2000", "artist": "Hillsong Worship"},
     changes=["The two copies are the same: made one. One line a slide made into slides of one sung phrase; the semicolons, "
              "commas and full stops at the ends of lines taken out; named Verse 1 and Chorus.",
              "Title: the song is \"Worthy Is the Lamb\" by Darlene Zschech (hymnary.org: (c) 2000 Darlene Zschech/Hillsong "
              "Publishing); the church's first words in brackets."],
     check=[])

# 8 -----------------------------------------------------------------------------------------------------------
CANNOT = "(I cannot do without giving You thanks)"
song(8, "Thank You Jesus (Emi Ko Le Sai S'ope)",
     [P("Intro", "Thank You Jesus\nC'mon let your worship rise", "Lift your hands where you are\nAnd just say thank You Jesus",
        "We are thank You Lord", "Not just for the things that You do\nBut necessarily for who You are",
        "You are the melodious monarch of the universe\nThe heavens and earth adore You"),
      P("Chorus", "Eh Olorun\nOluwa (Oluwa)", "Emi ko\nEmi ko le sai s'ope\n" + CANNOT, "Not just for what You do\nBut for who You are",
        notes=["Your copy also has \"Eh Olorun Oluwa\", \"Say Olorun, Oluwa (Oluwa)\" and \"Eh Olorun, Jesu o (Oluwa)\" here"]),
      P("Tag", "Emi kole\nEmi ko le sai s'ope\n" + CANNOT,
        notes=["Meaning (a part name in your copy): Emi kole = I can't. The first time, only \"Emi ko le sai s'ope\""]),
      P("Bridge 1", "If you know what you are saying\nC'mon lift it up", "Lift it up\nLift your hands and mean it"),
      P("Bridge 2", "Jesu oro godo gan\nAla fun fun gbo",
        notes=["Meaning (a part name in your copy): The God clothed in clean white garment"]),
      P("Bridge 3", "The things You do are great but I see You", notes=[TWICE]),
      P("Verse 1", "Emi kole sai s'ope\nKabiyesi oro godo gan", "Emi kole sai s'ope o\nKabiyesi Ala funfun gboo",
        "Emi kole sai s'ope o\nOro mo nise faya tii\nYe"),
      P("Vamp", "Emi kole sai s'ope\n" + CANNOT, notes=["Sung 4 or 5 times"]),
      P("Verse 2", "Wo bi ti o ti lo mu mi jade\nIranlowo mi", "Wo bi o se so egan mi d'ogo o\nIranlowo mi",
        "Wo bi o se gbekun loju mi\nTo f'erin ropo", "Iwo ni\nOba awon Oba Olori aye", "Olokun ajobo\nMogaji awon alagbara",
        "Eni mimo o", "To'mo iye awon irawo\n(That knows the number of the stars)", "Oko mi\nBaba mi oko mi",
        notes=["Meaning: See where You brought me out from; My help", "Meaning: See how You turned my shame to glory; My help",
               "Meaning: See how You wiped my tears; And replaced with a smile",
               "Meaning: It's all You; King of kings, ruler of the earth",
               "Meaning: The river that we worship; The head over all powerful people", "Meaning: The holy one", "",
               "Meaning: My groom; My Father, my groom"]),
      P("Verse 3", "When men gave up on me\nI saw Your hand", "I saw Your hand oo"),
      P("Verse 4", "When men shot their doors on me\nI saw You opening gates", "You were opening gates"),
      P("Outro", "Not just for what You do\nBut for who You are", "Emi kole sai s'ope")],
     ["Intro", "Chorus", "Tag", "Chorus", "Tag", "Chorus", "Bridge 1", "Tag", "Chorus", "Bridge 2", "Tag", "Chorus", "Bridge 3",
      "Tag", "Verse 1", "Vamp", "Verse 2", "Outro", "Vamp", "Verse 3", "Vamp", "Verse 4", "Vamp", "Outro", "Outro", "Outro",
      "Outro", "Outro"],
     changes=["Your copy (one line a slide, 150 slides, the same lines typed many times) made into parts written once, with "
              "the order it is sung in saved as the song order: Intro (the leader's opening), Chorus, Tag, Bridges 1-3, "
              "Verses 1-4, Vamp and Outro.",
              "The English meanings that were part names are in the notes (off the screens); \"(I cannot do without giving you "
              "thanks))\" with one bracket; \"(That knows the number of the stars\" was missing its closing bracket (nothing was "
              "cut off) and stays on the slide with its Yoruba line.",
              "The short variants \"Say Olorun\" and \"Jesu o (Oluwa)\" are in the Chorus notes; \"You\" with a capital for the "
              "Lord; normal capitals (\"S'ope\", \"Egan\", \"Loju\")."],
     check=["Your copy types the hook \"Emi ko le sai s'ope\" in the Chorus and \"Emi kole sai s'ope\" later. Kept as typed in "
            "each place. Which spelling is right?",
            "\"We are thank You Lord\" is as typed. Should it be \"We say thank You Lord\"?",
            "\"When men shot their doors on me\" is as typed. Should it be \"shut\"?",
            "The Intro and Bridge 1 look like the leader's words. Should they be on the screens, or only in the notes?",
            "Verse 1 (\"Kabiyesi oro godo gan...\", \"Oro mo nise faya tii\") has no English meanings. Please give them if they "
            "should be on the screens."])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "Thank You Jesus, the Owner of My Soul",
     [P("Verse 1", "Thank You Jesus\nThe owner of my soul"),
      P("Chorus", "Alpha and Omega\nYou are worthy to be praised"),
      P("Verse 2", "In all generation\nThere is no one like You"),
      P("Tag", "You are worthy to be praised oh Lord")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Tag"],
     changes=["Two empty slides taken out; the \"Alpha and Omega\" slide, typed twice, written once and the order saved; "
              "\"You\" with a capital for the Lord."],
     check=["\"In all generation\" is as typed. Should it be \"In all generations\"?", ONLY])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Thank You Lord (For Your Goodness and Your Mercy)",
     [P("Chorus", "Thank You Lord\nThank You Lord", "For Your goodness\nAnd Your mercy\nAnd protection"),
      P("Verse 1", "Awan DC angels lo tunde\nAwan DC angels lo tunde oo"),
      P("Verse 2", "For Your goodness\nAnd Your mercy", "And protection\nAnd provision", "Joy\nPeace", "Grace\nLove")],
     None,
     changes=["\"And protection\" (alone on a slide) put with the line before it; \"You\" and \"Your\" with a capital for the "
              "Lord; named Chorus, Verse 1 and Verse 2."],
     check=["\"Awan DC angels lo tunde\" is as typed. Should it be \"Awon\"? It has no English meaning on the screens.", ONLY])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "That Wonderful Name, Jesus",
     [P("Chorus", "That wonderful Name, Jesus!\nThat wonderful Name, Jesus!", "That wonderful Name, Jesus!\nThere is no other name I know"),
      P("Verse 1", "The Great Redeemer, Jesus!\nHis blood washed me clean, Jesus!", "And now I am saved, Jesus!\nThere is no other name I know"),
      P("Verse 2", "The Great Physician, Jesus!\nHis stripes health me, Jesus!", "And now I am whole, Jesus!\nThere is no other name I know"),
      P("Verse 3", "The Great Lord of host, Jesus!\nHis truth set me free, Jesus!", "I am free indeed, Jesus!\nThere is no other name I know"),
      P("Verse 4", "The Great Provider, Jesus!\nHe supplies my needs, Jesus!", "And now I am full, Jesus!\nThere is no other name I know"),
      P("Verse 5", "My Great Companion, Jesus!\nAlways by my side, Jesus!", "I have a sure Friend, Jesus!\nThere is no other name I know"),
      P("Verse 6", "The Soon Coming King, Jesus!\nComing back for me, Jesus!", "I will reign with Him, Jesus!\nThere is no other Name I know"),
      P("Verse 7", "Let us praise His Name, Jesus!\nName above all names, Jesus!", "Let us shout His Name, Jesus!\nI will sing, I will shout, Jesus!")],
     None,
     changes=["The empty slides between the verses taken out; the verse number \"5.\" taken off a slide; the full stops at the "
              "ends of lines taken out; \"JESUS!\" in normal capitals; named Chorus and Verse 1 to Verse 7."],
     check=["\"His stripes health me\" is as typed. Should it be \"His stripes healed me\"?",
            "Your copy shows no order. Is the chorus sung after each verse?"])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "The Air I Breathe You Gave (Oghene Me Do)",
     [P("Verse 1", "The air I breathe You gave\nThe sunlight and the rain", "Vegetation great and small\nNecessities of life",
        "You gave them all for free\nOghene me do"),
      P("Verse 2", "See the mountains and the hills\nThe oceans and the caves", "All creation great and small\nThe wonders of Your hands",
        "You gave them all to man\nOghene me do"),
      P("Chorus", "So I ask, who am I\nThat You are so mindful of me", "Who am I\nThat You gave Your life for me", "Oghene me do",
        notes=["\"Who am I\" is sung 2 times (your copies)"]),
      P("Verse 3", "Once a wretched soul I was\nA disaster bound to happen",
        "Lawful captive of the mighty\nHeavy laden with the yoke of sin and shame", "What a tragedy I was\nBut You did something amazing",
        "You left Your throne and glory\nYou paid the price so dearly", "To make me pure and holy\nThis is too good to be real",
        "But You did it anyway\nOghene me do"),
      P("Outro", "Do do do do\nOghene me do")],
     ["Verse 1", "Verse 2", "Chorus", "Verse 3", "Chorus", "Outro"],
     changes=["The two copies (\"1\" and \"2\") are the same song: made one, with the 2-line slides of copy 2 and the \"Who am I\" "
              "lines put in order from copy 1; \"(2x)\" taken off the slide (in the notes); the chorus, typed twice, written once "
              "and the order saved; \"You\" and \"Your\" with a capital for the Lord."],
     check=["Copy 2 has \"So I ask Who am Who am I\". Written \"So I ask, who am I\" with \"Who am I\" sung 2 times. Is that right?",
            "\"Oghene me do\" has no English meaning on the screens. Please give it if it should be there."])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "The Angels Are Singing (Hosanna in the Highest)",
     [P("Chorus", "The angels are singing\nHosanna in the highest", "Hosanna in the highest\nThe angels are singing"),
      P("Verse 1", "We are singing\nWe are jumping", "We're rejoicing\nWe are waving")],
     None,
     changes=["An empty slide and the commas at the ends of lines taken out; normal capitals; named Chorus and Verse 1."],
     check=[ONLY])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "The Angels Bow Down at the Thought of You",
     [P("Verse 1", "The angels bow down at the thought of You\nThe darkness gives way to the light for You",
        "The price that You paid gives us life brand new\nHosanna forever we worship You"),
      P("Chorus", "For You are the joy that my soul longs for", "The Lamb that was slain for my sins\nAnd the One I adore",
        "King of kings, ruler of everything\nHosanna forever and ever"),
      P("Vamp", "We praise You\nWe love You", "We need You\nGotta have You", "You're worthy")],
     None,
     changes=["One line a slide made into slides of one sung phrase; named Verse 1, Chorus and Vamp (my guess from the words); "
              "a curly apostrophe made straight."],
     check=["The part names are my guess. Is \"For You are the joy...\" the chorus?"])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "The First Noel",
     [P("Verse 1", "The first Noel the angel did say\nWas to certain poor shepherds in fields as they lay",
        "In fields where they lay keeping their sheep\nOn a cold winter's night that was so deep"),
      P("Chorus", "Noel, Noel, Noel, Noel\nBorn is the King of Israel!"),
      P("Verse 2", "They looked up and saw a star\nShining in the east beyond them far",
        "And to the earth it gave great light\nAnd so it continued both day and night"),
      P("Verse 3", "And by the light of that same star\nThree wise men came from country far",
        "To seek for a King was their intent\nAnd to follow the star wherever it went"),
      P("Verse 4", "This star drew nigh to the northwest\nO'er Bethlehem it took its rest",
        "And there it did both stop and stay\nRight over the place where Jesus lay"),
      P("Verse 5", "Then did they know assuredly\nWithin that house the King did lie",
        "One entered in then for to see\nAnd found the Babe in poverty"),
      P("Verse 6", "Then entered in those wise men three\nFull reverently upon their knee",
        "And offered there in His presence\nTheir gold, and myrrh, and frankincense"),
      P("Verse 7", "Then let us all with one accord\nSing praises to our heavenly Lord",
        "That hath made heaven and earth of naught\nAnd with His blood our life hath bought")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus", "Verse 5", "Chorus", "Verse 6", "Chorus",
      "Verse 7", "Chorus"],
     details={"author": "Traditional English carol"},
     changes=["The two copies are one carol: made from \"The First Noel the Angels Did Say 1\" (all seven verses), each line put "
              "back together (it was split in half across the slide), and the refrain, typed after every verse, written once "
              "with the order saved.",
              "Checked on hymnary.org (\"The first Nowell the angel did say\", English carol, 17th century, public domain). Three "
              "places put right from your other copy \"The first Nowell the angel did\", which matches hymnary.org: \"the "
              "angel did say\" (not \"angels\"), \"In fields where they lay keeping their sheep\" (one copy had \"In fields where "
              "they / Laying their sheep\"), \"O'er Bethlehem\" (not \"Over\"), and the last line \"And with His blood our life "
              "hath bought\".",
              "\"Noel\" kept as in your main copy and the title (hymnary.org spells it \"Nowell\"); \"east\" in small letters."],
     check=["Verse 5 (\"Then did they know assuredly...\") is in your main copy but not in hymnary.org's text (it is an old verse "
            "some carol books have). Kept. Is it sung?",
            "The last line: your main copy has \"And with His blood mankind hath bought\", your other copy and hymnary.org \"our "
            "life hath bought\". Used \"our life hath bought\". Which does the church sing?"])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "The Hand of the Lord Still Writes",
     [P("Verse 1", "The hand of the LORD still writes\nHe'll write again", "(And) I'll be here to read it out\nThe writing on the wall",
        "The Spirit of the LORD still hovers\nUpon the waters", "(And) I am here declaring now\nLet there be light"),
      P("Chorus", "There are kings\nThere are kingdoms", "There are mountains and there are thrones\nBut only Yeshua will reign forever",
        "To His kingdom there'll be no end", "For Him are all things\nAnd by Him were all things made", "Oh oh oh")],
     None,
     changes=["One line a slide made into slides of one sung phrase; the dots at the ends of lines taken out; curly apostrophes "
              "made straight; named Verse 1 and Chorus (my guess from the words)."],
     check=["The part names are my guess. Is \"There are kings...\" the chorus?", ONLY])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "The King Who Reigns Forever (Only You Are God)",
     [P("Chorus", "The King who reigns forever\nOnly You are God", "El Shaddai, Elohim\nYou are God",
        "Iwo loba awon Oba\nEledumare O", "Oluwa Oluwa\nEtobi l'Oba oh")],
     None,
     changes=["\"King\" with a capital for the Lord."],
     check=["The Yoruba lines have no English meanings. Please give them if they should be on the screens.", ONLY])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "The Blessing",
     [P("Verse 1", "The Lord bless you and keep you\nMake His face shine upon you",
        "And be gracious to you\nThe Lord turn His face toward you", "And give you peace"),
      P("Chorus", "Amen, amen, amen\nAmen, amen, amen"),
      P("Bridge", "May His favor be upon you\nAnd a thousand generations",
        "And your family and your children\nAnd their children, and their children",
        "May His presence go before you\nAnd behind you, and beside you",
        "All around you, and within you\nHe is with you, He is with you",
        "In the morning, in the evening\nIn your coming, and your going",
        "In your weeping, and rejoicing\nHe is for you, He is for you"),
      P("Tag", "He is for you, He is for you\nHe is for you, He is for you", notes=["Sung as often as the leader wants"])],
     ["Verse 1", "Chorus", "Bridge", "Tag", "Chorus"],
     details={"author": "Chris Brown, Cody Carnes, Kari Jobe, Steven Furtick",
              "artist": "Kari Jobe, Cody Carnes, Elevation Worship", "year": "2020"},
     changes=["Your copy's \"Bridge 1\", \"Bridge 2\" and \"Bridge 3\" are one bridge: made one part; the \"He is for you\" lines "
              "after it (marked \"Refrain\") made the Tag, and the word \"Refrain\" taken off the slide; the second chorus, typed "
              "again at the end, written once with the order saved.",
              "Details: \"The Blessing\" by Kari Jobe, Cody Carnes and Elevation Worship (2020), written by Chris Brown, Cody "
              "Carnes, Kari Jobe and Steven Furtick (Wikipedia)."],
     check=[])

# 19 ----------------------------------------------------------------------------------------------------------
# "The King of Glory.pro" + "The Lord of Host.pro": left out (LEFT above), a short copy of batch 37's
# "Yahweh Sabaoth (This Is How We Fight Our Battles)" (read from "This is how we fight our battles.pro" on disk).

# 20 (+40) ----------------------------------------------------------------------------------------------------
song(20, "The Lord Our God Is King of Israel (Wetin I Go Give to You)",
     [P("Verse 1", "The Lord, our God is King of Israel\nThe Lord our God is mighty",
        "He's full of grace and mercy\nHe's given us His Son, Emmanuel", "Atonement for all of our sins\nA gift to set us all free"),
      P("Chorus", "Oh, let the Lord be praised\nLet the Lord be praised",
        "With all of my heart I will lift up my voice\nAnd to You I will sing"),
      P("Vamp", "Wetin I go give to You? (My praise)\nWetin I go give to You? Eh-eh-eh (my praise)",
        "Wetin I go give to You? (My praise)\nYaweh, wetin I go give to You? (My praise)")],
     None,
     merge=[40],
     changes=["\"The Lord, our God is King of I\" and \"Wetin I go give to You_ (My pr\" are one song (the same chorus and the "
              "\"Wetin I go give to You\" vamp): made one, with the verse from the first copy and the \"Yaweh\" line from the "
              "second.",
              "\"Call Wetin I go give to you\" (moved here from batch 33: one slide, the leader's call \"Wetin I go give to you / "
              "My praise\") is this song's vamp line: its file joins this song and adds nothing new.",
              "Each part written once; \"Mighty\" and \"son\" in normal capitals (\"Son\" for Jesus)."],
     check=["\"Yaweh\" is as typed. Should it be \"Yahweh\"?",
            "Your two copies sing the parts in different orders (one ends with the \"Wetin\" vamp; the other starts with it and "
            "sings the chorus twice), so no order is saved. Which order is sung?",
            "The \"Wetin I go give to You? (My praise)\" call is also in \"Joy Overflows in My Heart\" (batch 19) and close to "
            "\"Jesu Afayo (Iye Iye)\" (batch 17). The one-slide call file is kept with this song. Is that the song it goes with?"])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "The Lord Reigneth, Let the Earth Tremble",
     [P("Chorus", "The Lord reigneth\nLet the earth tremble"),
      P("Verse 1", "He reigneth\nLet the earth tremble", "He reigns\nHe reigns", "He reigns\nHe reigneth, let the earth tremble"),
      P("Tag", "Hallelujah is our heavenly language",
        notes=["Both your copies end with this line: the first line of \"Hallelujah Is Our Heavenly Language\""])],
     ["Chorus", "Chorus", "Verse 1", "Tag"],
     changes=["The two copies are the same song: made one. The first line, typed twice, written once and the order saved; "
              "\"He reigneth let the tremble\" (one copy) has \"earth\" from the other copy; \"HALLELUJAH IS OUR HEAVENLY "
              "LANGUAGE\" in normal capitals, kept as a Tag."],
     check=["Both copies end with \"Hallelujah is our heavenly language\", the line of \"Hallelujah Is Our Heavenly Language\" "
            "(batch 8). I kept it as a Tag (with a note). Is it sung here, or should it be taken off?",
            "\"The Lord Reigneth (Blessed Be the Name of the Lord)\" in this batch is a different song. Kept as two songs.", ONLY])

# 22 ----------------------------------------------------------------------------------------------------------
song(22, "The Lord Reigneth (Blessed Be the Name of the Lord)",
     [P("Chorus", "The Lord reigneth\nThe Lord reigneth", "Blessed be the name of the Lord\nFor the Lord our God omnipotent",
        "He reigneth in majesty")],
     None,
     changes=["One long slide split by phrase; \"(x2)\" written out (\"The Lord reigneth\" two times); \"MajESTY\" and \"lord\" in "
              "normal capitals."],
     check=[ONLY])

# 23 ----------------------------------------------------------------------------------------------------------
song(23, "The Most Excellent King Is Jesus",
     [P("Chorus", "The most excellent King is Jesus\nShout Hallelujah, Amen"),
      P("Tag", "Amen, Hallelujah, Amen")],
     ["Chorus", "Chorus", "Tag"],
     changes=["The first slide, typed twice, written once and the order saved; \"AMEN HALLELUJAH AMEN\" in normal capitals, "
              "named Tag."],
     check=[ONLY])

# 24 ----------------------------------------------------------------------------------------------------------
song(24, "The Name of Jesus, Higher Than Other Names",
     [P("Intro", "The name of Jesus, higher than other names\nKing of all kings"),
      P("Chorus", "The name of Jesus higher than other names\nKing of all kings, no other name like His",
        "The name of Jesus higher than other names\nAlpha and Omega, no other name like His"),
      P("Verse 1", "Every other god, they are deader than dead\nJesus died and rose again", "We lift Him higher",
        "In Your name every knee shall bow\nIn Your name all men are saved", "We call upon the name\nCall His name", "Jesus")],
     ["Intro", "Chorus", "Chorus", "Verse 1"],
     changes=["The chorus, typed twice, written once and the order saved; the dots and comma at the ends of lines taken out; "
              "\"King of all Kings\" in normal capitals; the last part made into slides of one sung phrase."],
     check=[ONLY])

# 25 ----------------------------------------------------------------------------------------------------------
song(25, "The Name, the Name of Jesus (It Is Not an Ordinary Name)",
     [P("Chorus", "The name, the name of Jesus\nIs greater and higher than all names",
        "It is not an ordinary name\nIt's a name that's full of power and grace",
        "At the name, all sickness will bow\nDemons tremble at the sound of the name",
        "It is not an ordinary name\nIt's a name that's full of power and grace"),
      P("Verse 1", "The name of Jesus, the name of Jesus\nThat name can set you free of all sins",
        "The mighty name of Jesus, the omnipotent name\nThere's no other name so glorious and great"),
      P("Verse 2", "The name of Jesus, the name of Jesus\nThat name can give you love, joy and peace",
        "The precious name of Jesus, the victorious name\nThere's no other name so glorious and great"),
      P("Bridge", "There is more to the name of Jesus than we all know\nThe name of Jesus brings joy and comfort",
        "The name of Jesus is a strong tower\nThe righteous runs into it and is saved"),
      P("Tag", "The name, the name of Jesus")],
     ["Chorus", "Verse 1", "Chorus", "Verse 2", "Bridge", "Chorus", "Tag"],
     changes=["The chorus, typed three times, written once and the order saved; named Chorus, Verse 1, Verse 2, Bridge and Tag.",
              "The first time, your copy has \"It's the name that's full of power and grace\"; every other time \"It's a name\": "
              "used \"a name\"."],
     check=[])

# 26 ----------------------------------------------------------------------------------------------------------
song(26, "The Son of God Is Lifted High",
     [P("Verse 1", "The Son of God is lifted high\n(The Son of God is lifted high)",
        "Oh, wonderful and glorious\nJesus the Son of God is lifted high",
        "Oh, wonderful and glorious\nJesus the Son of God is lifted (His name is Jesus Christ)"),
      P("Verse 2", "The Son of God is magnified\n(The Son of God is magnified)",
        "Oh, wonderful and glorious\nJesus the Son of God is glorified"),
      P("Chorus", "We lift Your name high\nJesus, You be lifted higher", "Higher\nWe lift Your name higher",
        "The Son of God is glorified\nShout hallelujah")],
     None,
     changes=["The two copies are one song: Verse 1 and 2 from \"The son of God is lifted high\", the \"We lift Your name high\" "
              "part (named Chorus in that copy) from \"The son of God is lifted high 1\"; the first slide \"The son of God is "
              "lifted high\" (typed again on the next slide) taken out; \"Son\", \"You\" and \"Your\" with a capital; "
              "\"GLORIFIED\" in normal capitals."],
     check=["Your two copies end differently (\"we lift your name higher, shout hallelujah\" / \"We lift your name high, Jesus you "
            "be lifted higher...\"). I put both in the Chorus. Is that how it is sung?"])

# 27 ----------------------------------------------------------------------------------------------------------
song(27, "The Steadfast Love of the Lord",
     [P("Chorus", "The steadfast love of the Lord never ceases\nHis mercies never come to an end",
        "They are new every morning\nNew every morning", "Great is Thy faithfulness, O Lord\nGreat is Thy faithfulness")],
     None,
     details={"author": "Edith McNeill", "year": "1974"},
     changes=["One line a slide made into slides of 2 lines.",
              "Details: \"The Steadfast Love of the Lord\" by Edith McNeill, (c) 1974 Celebration (hymnary.org)."],
     check=[])

# 28 ----------------------------------------------------------------------------------------------------------
song(28, "The Thing Jesus Dey Do",
     [P("Verse 1", "The thing Jesus dey do\nDey sweet me for body", "Like sugar, like honey\nMake me dey wonder eee"),
      P("Chorus", "Hallelujah! Hosanna, Halle Halle Hallelujah eee\nHallelujah! Hosanna amen")],
     None,
     changes=["The two copies are the same song: made from \"the thing JESUS dey DO\" (the LAPTOP copy lost the \"me\" in "
              "\"Dey sweet me for body\"); its long slide split by phrase; \"Hallelujaheee...\" written \"Hallelujah eee\"; "
              "named Verse 1 and Chorus."],
     check=["The LAPTOP copy sings the end \"Hallelujah! Hosanna eee! Halle Halle hallelujah, Hallelujah Hosanna eeee\"; the "
            "other copy \"Hallelujah! Hosanna, Halle Halle Hallelujah eee, Hallelujah! Hosanna amen\". Used the second. Which is "
            "sung?", ONLY])

# 29 ----------------------------------------------------------------------------------------------------------
song(29, "The Throne of Mercy Is Where We've Come to Bow Down",
     [P("Chorus", "The throne of mercy is where we've come to bow down", notes=["Sung 3 times"]),
      P("Verse 1", "So we worship Yeshua\nSo we worship the great I Am", "Yes we worship Yahweh\nYes we worship the great I Am")],
     None,
     changes=["The first line, typed three times, written once (\"Sung 3 times\" in the notes); \"I Am\" with a capital for the "
              "Lord; named Chorus and Verse 1."],
     check=[ONLY])

# 30 ----------------------------------------------------------------------------------------------------------
song(30, "The Victory Is Ours (As We Sing Unto Jesus)",
     [P("Verse 1", "The victory is ours as we sing unto Jesus\nHe rejoices when we give worthy praise",
        "With a shout and a dance, because the devil is defeated\nOur God is worthy to be praised"),
      P("Verse 2", "Now Jesus bled and died for our iniquities\nHe gave His grace and His mercy, paid the price for me",
        "Oh how I love Him, how I love Him, yes I do\nOur God is worthy to be praised"),
      P("Chorus", "Come on and shout Hallelujah\nIt's the highest praise", "Dance, the devil is defeated\nHe's under my feet",
        "Lift those hands to the heavens\nI have been set free", "Clap for my Jesus in victory",
        notes=["Vamps in one copy: Shout; Dance; Lift those hands; Clap"]),
      P("Vamp", "Clap your hands if you love Jesus\nClap your hands if you really love Jesus"),
      P("Vamp 2", "Yes I love Him, I really, really love Him\nYes I love Him, I really, really love Him",
        "Yes I love Him, I really, really love Him\nWhoa", "Clap, clap"),
      P("Bridge", "I am going to shout Hallelujah\nTo the King of kings", "I am going to shout Hallelujah\nTo the Prince of Peace",
        "I am going to shout Hallelujah\nTo the Lord of lords", "Shout Hallelujah\nBe of one accord", "Shout Hallelujah"),
      P("Outro", "Glory, glory, glory, glory\nGlory, glory, glory, glory", "Sing Hallelujah, Hallelujah\nHallelujah, Hallelujah",
        "Hallelujah, Hallelujah\nHallelujah, Hallelujah")],
     ["Verse 1", "Verse 1", "Verse 2", "Chorus", "Chorus", "Chorus", "Vamp", "Vamp", "Vamp 2", "Bridge", "Outro"],
     changes=["The two copies are one song: made from \"The victory is ours as we sing\" (the fuller copy, with its sung order: "
              "the parts typed again written once and the order saved); \"Lift those hands\" and the vamp words (in the notes) "
              "from \"The victory is ours as we sing unto Jesus,\"; \"The victory is our\" (typed the second time) is Verse 1.",
              "Dashes between phrases made commas; \"Halleluja\" written \"Hallelujah\"; the full stops at the ends of lines "
              "taken out."],
     check=["This may be \"Victory\" by Tye Tribbett & G.A. (2006). I could not confirm the words online, so no details are filled "
            "in. Is it?",
            "Your copies have \"Lift your hand\", \"Lift hand\" and \"Lift those hands to the heavens\". Used \"Lift those hands\". "
            "Which is sung?",
            "The second copy ends \"Yes, I love Him, I really, really love You, Lord\" and \"buiyahkah\" (four times). Left out; "
            "the fuller copy's ending used. Should they be on the screens?"])

# 31 ----------------------------------------------------------------------------------------------------------
song(31, "The Word of God in My Mouth (E Dey Work)",
     changes=["Nothing to change: the four slides are as typed."],
     check=[ONLY])

# 33 ----------------------------------------------------------------------------------------------------------
song(33, "We Are the World (There Comes a Time)",
     [P("Verse 1", "There comes a time when we heed a certain call\nWhen the world must come together as one",
        "There are people dying\nOh, when it's time to lend a hand to life", "The greatest gift of all"),
      P("Verse 2", "We can't go on pretending day by day\nThat someone somewhere will soon make a change",
        "We're all a part of God's great big family\nAnd the truth, you know", "Love is all we need"),
      P("Chorus", "We are the world\nWe are the children", "We are the ones who make a brighter day\nSo, let's start giving",
        "There's a choice we're making\nWe're saving our own lives", "It's true we'll make a better day\nJust you and me",
        notes=["At the end: sung again with ad-libs until the end (your copy)"]),
      P("Verse 3", "Well, send them your heart so they'll know that someone cares\nAnd their lives will be stronger and free",
        "As God has shown us by turning stone to bread\nAnd so we all must lend a helping hand"),
      P("Bridge", "When you're down and out\nAnd there seems no hope at all", "But if you just believe\nThere's no way we can fall",
        "Well, well, well\nLet's realize, oh, that a change can only come", "When we stand together as one")],
     ["Verse 1", "Verse 2", "Chorus", "Verse 3", "Chorus", "Bridge", "Chorus"],
     details={"author": "Michael Jackson, Lionel Richie", "artist": "USA for Africa", "year": "1985"},
     changes=["Title: the song is \"We Are the World\" (USA for Africa, 1985), written by Michael Jackson and Lionel Richie "
              "(Wikipedia); the church's first words in brackets.",
              "The empty slides taken out; the chorus, typed three times, written once and the order saved; \"Repeat with "
              "ad-libs until the end\" (a part name) in the notes; the second chorus's \"Oh, there's a choice\" sung as the "
              "chorus."],
     check=["This is a charity song (\"We Are the World\"), not a worship song. Kept so the operator can find it."])

# 35 ----------------------------------------------------------------------------------------------------------
song(35, "There Is No Name So Sweet",
     [P("Verse 1", "There is no name so sweet\nLike Jesus' name", "The Son of God\nWho died on the cross"),
      P("Chorus", "Hallelujah\nHallelujah"),
      P("Tag", "Hallelujah")],
     ["Verse 1", "Chorus", "Chorus", "Tag"],
     changes=["The \"Hallelujah\" slide, typed twice, written once and the order saved; \"Jesus name\" written \"Jesus' name\"; "
              "\"Son\" with a capital."],
     check=[ONLY])

# 36 ----------------------------------------------------------------------------------------------------------
song(36, "There Is None Holy as the Lord",
     [P("Chorus", "There is none holy as the Lord\nThere is none beside Him",
        "Neither is there any rock like our God\nThere is none holy as the Lord")],
     None,
     changes=["\"Holy\" in normal letters; the \"1\" taken out of the title."],
     check=[ONLY])

# 37 ----------------------------------------------------------------------------------------------------------
song(37, "There Is Power (In the Name of Jesus Christ)",
     [P("Chorus", "There is power\nThere is power in the name of Jesus Christ",
        "Demons tremble at the mention of Your name\nAt the mention of Your name", "Every knee must bow"),
      P("Verse 1", "Some trust in chariots, some trust in horses\nBut I put my trust in the name of Jesus",
        "'Cause every time we call on You\nYou always answer", "You no dey fail"),
      P("Verse 2", "To them that believe\nHe has given the power", "The power to trample upon serpents and scorpions",
        "They will run and not be weary\nThey will soar up in the sky")],
     None,
     changes=["\"THERE IS POWER\" in normal capitals; the slides made into one sung phrase each (phrases split across slides "
              "put back together); named Chorus, Verse 1 and Verse 2 (my guess from the words)."],
     check=["The part names are my guess. Your copy shows no order: is the chorus sung after each verse?"])

# 38 ----------------------------------------------------------------------------------------------------------
song(38, "There Is Prophecy Over Me",
     [P("Verse 1", "There is prophecy over me\nI cannot give up now"),
      P("Chorus", "I cannot fail my Lord\nI must fulfill His cause"),
      P("Verse 2", "There is prophecy over me\nI cannot fail this one"),
      P("Verse 3", "There's a Spirit inside me\nHe's the Holy Ghost")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus"],
     changes=["One line a slide made into slides of 2 lines; \"I cannot fail my Lord, I must fulfill his cause\", typed three "
              "times, written once as the chorus and the order saved; \"His\", \"Spirit\" and \"Holy Ghost\" with capitals."],
     check=[ONLY])

# 39 ----------------------------------------------------------------------------------------------------------
song(39, "There Is Something That Makes Me Come Into Your Presence",
     [P("Chorus", "There is something that makes me come into Your presence\nMy Helper"),
      P("Verse 1", "My Helper\nOh, my Helper")],
     ["Chorus", "Verse 1", "Verse 1", "Chorus"],
     changes=["The empty slide under the part name \"X2\" taken out (the \"My Helper\" slide is typed twice and sung twice by "
              "the song order); the comma and full stop at the ends of lines taken out; \"Your\" and \"Helper\" with capitals."],
     check=[ONLY])

# the merged and left-out songs leave this batch
for k in sorted(MERGED + list(LEFT), reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("’", "'").replace("‘", "'").replace("⁠", "").replace("‎", "")
    s = s.replace("\xad", "").replace("…", "")
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"\)\)+$", ")", s)
    s = re.sub(r"[,;:.]+\)", ")", s)
    s = re.sub(r"[,;.]\s*\(", " (", s)
    s = re.sub(r"(\w)\(", r"\1 (", s)
    for w in ("God", "Lord", "Jesus", "Jehovah", "Adonai", "Elohim", "Chineke", "Olorun", "Oluwa"):
        s = re.sub(r"(?<!other )\b" + w.lower() + r"\b", w, s)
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
            p["notes"] = [n.replace("’", "'") for n in (p["notes"] + [""] * len(p["slides"]))[:len(p["slides"])]]
            if not any(p["notes"]):
                del p["notes"]
        else:
            p.pop("notes", None)
    s["title"] = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s["title"]))
    assert not re.search(r'[?:*"<>|/\\]', s["title"]), s["title"]

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
safejson.dump(B, os.path.join(HERE, "batch-31.json"))
safejson.dump({"left_out": LEFT_OUT, "review": REVIEW}, os.path.join(HERE, "batch-31-left-out.json"))
print(len(B), "songs (1 merged into another, 4 left out: a countdown slide, 2 fuller copies of batch-8 songs, "
      "1 copy of batch 37's Yahweh Sabaoth)")
