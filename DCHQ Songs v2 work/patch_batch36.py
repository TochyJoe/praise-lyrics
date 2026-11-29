"""The hand corrections for batch 36 (the last batch of songs), applied on top of the saved draft batch-36-draft.json.
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied.
Run: python patch_batch36.py  -> reads batch-36-draft.json and rewrites batch-36.json and batch-36-left-out.json, so it can
be re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

B = json.load(open(os.path.join(HERE, "batch-36-draft.json"), encoding="utf-8"))
assert len(B) == 17 and B[0]["from"] == ["You created the language for t 1.pro", "You created the language for t.pro"] \
    and B[16]["from"][0] == "You’ve done so much for me, I.pro", "batch-36-draft.json is not the expected draft"
assert B[5]["from"] == ["1. You have done me well (x3).pro"] and B[10]["from"] == ["Here is the cleaned-up version.pro"]
assert B[15]["from"] == ["[Verse 1 Travis Greene].pro"]
MERGED = [16]
LEFT = {}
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
NOMEAN = "Your copy has no English meanings for the Yoruba lines. Please give them if they should be on the screens."
NOTFOUND = "I did not find this song online, so it has no details and the words are as typed."

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "You Created the Language for the Deaf",
     [P("Verse 1", "You created the language for the deaf\nYet You talk to them and they hear You", "You are amazing",
        "You created the pathway for the blind\nYet You lead them and they honor You", "You are amazing",
        "Only You who swallows up\nWhat swallows an elephant", "You are a mystery\nSo this is my conclusion"),
      P("Chorus", "Nobody can bear the name You bear\nNobody can wear the crown You wear", "Nobody can enter the place You enter",
        notes=["Sung 4 times (typed 4 times in your copies)"]),
      P("Verse 2", "Nobody can turn water to wine\nWho can cause red seas to pass",
        "Who will enter the place You enter\nNobody can turn water to wine",
        "Can feed five thousand with a loaf of bread and two fishes"),
      P("Bridge", "You are not elected\nThere is no impeachment", "You are not elected\nYou are my God",
        "You are not elected\nThere can never be an impeachment for Your sake", "You are not elected\nYou are my God"),
      P("Vamp", "The One that drives on the wheel of the wind\nYou are my God",
        notes=["As typed: \"The One that drives on the wheel of the wind\" 2 times, then \"You are my God\"; all of it 2 times"])],
     None,
     changes=["The two copies are one song: made from \"You created the language for t 1\" (2-line slides); the other copy has the "
              "same words.",
              "The chorus, typed 4 times, written once with \"Sung 4 times\" in the notes; the slides split again so each one ends "
              "where a phrase ends; the one long group named Verse 1, Chorus, Verse 2, Bridge and Vamp by the words; an empty slide "
              "taken out.",
              "Title: the full first line (the file name was cut off)."],
     check=["Your copy is one long group. I named the parts Verse 1, Chorus, Verse 2, Bridge and Vamp by the words. Is that how "
            "it is sung?", NOTFOUND])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "You Deserve the Glory",
     [P("Verse 1", "You deserve the glory and the honor\nAnd we lift our hands in worship", "As we praise Your holy name",
        notes=["Sung 2 times (typed 2 times in your copy)"]),
      P("Chorus", "For You are great\nYou do miracles so great", "There is no one else like You\nThere is no one else like You",
        notes=["Sung 2 times (typed 2 times in your copy)"])],
     None,
     details={"author": "Terry MacAlmon"},
     changes=["Verse 1 and the chorus, each typed twice, written once with \"Sung 2 times\" in the notes; the commas at line ends "
              "taken out.",
              "Title: \"You Deserve the Glory\" by Terry MacAlmon (a sheet-music site)."],
     check=[ONLY])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "You Do Not Lie, You Do Not Fail",
     [P("Chorus", "You do not lie, You do not fail\nWhat is hard for You to do?", "It doesn't exist, eh\nIt can never ever exist, oh"),
      P("Verse 1", "According to Your knowledge\nAnd Your will for me", "What You say You have done\nI just need to align, oh",
        "Because You are not a man\nThat changes Your mind, oh"),
      P("Verse 2", "Those that know You will trust in You\nNot in horses and chariots",
        "By the arm of flesh, no man can prevail", "No man, no man, no man, no man\nMy confidence is You"),
      P("Tag", "What is hard, what is hard for You?\nIt can never exist, oh")],
     None,
     changes=["The one group named Chorus, Verse 1, Verse 2 and Tag by the words; \"Those that know You\" and \"Not in horses\" put "
              "on one slide so the phrase is not split; the commas at line ends taken out."],
     check=["Your copy is one group with no order. I named the parts Chorus, Verse 1, Verse 2 and Tag. Is the chorus sung again "
            "after each verse?", NOTFOUND])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "My Life Is in Your Hands (You Don't Have to Worry)",
     [P("Verse 1", "You don't have to worry\nAnd don't you be afraid", "Joy comes in the morning\nTroubles they don't last always",
        "For there's a friend in Jesus\nWho will wipe your tears away", "And if your heart is broken\nJust lift your hands and say"),
      P("Chorus", "Oh, I know that I can make it\nI know that I can stand", "No matter what may come my way\nMy life is in Your hands",
        "With Jesus I can take it\nWith Him I know I can stand", "No matter what may come my way\nMy life is in Your hands"),
      P("Verse 2", "So when your tests and trials\nThey seem to get you down", "And all your friends and loved ones\nAre nowhere to be found",
        "Remember there's a friend in Jesus\nWho will wipe your tears away", "And if your heart is broken\nJust lift your hands and say")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus"],
     details={"author": "Kirk Franklin", "artist": "Kirk Franklin"},
     changes=["The chorus, typed twice, written once and the order saved.",
              "The chorus slides split again so each ends where a phrase ends (\"Oh\" put at the start of the first line); \"Your "
              "hands\" with a capital for the Lord; \"if you heart\" in Verse 2 written \"if your heart\" as in Verse 1.",
              "Title: the song is \"My Life Is in Your Hands\" by Kirk Franklin (a worship-song site); the first line kept in brackets."],
     check=[])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "You Gave to Me Great Victories",
     [P("Verse 1", "You gave to me great victories\nAnointed me with unfailing love",
        "Your help oh God has made me great\nYou're the One who saved me from my foes",
        "Set a table before them\nYou gave me strength to win the race"),
      P("Chorus", "For this I praise Your Name\nFor all that You have done", "For this I praise Your Name, Your Name\nWith all my heart",
        "You are so good, Lord"),
      P("Vamp", "My Rock\nMy Strength", "My Rock\nI praise You again and again", "You are my Rock\nYou are my Strength"),
      P("Tag", "For this I praise Your Name\nFor all that You have done for me", "For all that You have done")],
     None,
     changes=["The two copies are one song: Verse 1 and the chorus are the same in both; the Vamp (\"My Rock, my Strength\") from "
              "\"You gave to me great victories 1\", the Tag (\"For all that You have done for me\") from the other copy.",
              "\"YOU ARE MY ROCK / YOU ARE MY STRENGHT\" (capitals, \"strenght\") written \"You are my Rock / You are my Strength\"; "
              "the parts named Verse 1, Chorus, Vamp and Tag by the words."],
     check=["The two copies end differently: one with \"My Rock, my Strength\" (Vamp), the other with \"For all that You have "
            "done for me\" (Tag). I kept both. Which ending do you sing?", NOTFOUND])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "You Have Done Me Well, Jesus",
     [P("Chorus", "You have done me well\nJesus", notes=["Your file is named \"(x3)\": sung 3 times"])],
     None,
     changes=["\"1.\" and \"(x3)\" taken out of the title (sung 3 times, in the notes); the full stop taken out.",
              "Kept as its own song: inventory linked it to \"Amanam (Lord You Have Done Me Well)\" (batch 2), but that song is "
              "in Efik (\"Amanam\", \"Sosong\") with \"You have done me well\" only as its English meaning; this file has none of "
              "its words."],
     check=["Is this English line sung on its own, or straight after \"Amanam (Lord You Have Done Me Well)\" (batch 2)? Kept as "
            "its own short song.", ONLY])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "My Worship (You Lord, You Are Worthy)",
     [P("Verse 1", "You Lord, You are worthy\nAnd no one can worship You for me",
        "For all the things You've done for me\nAnd no one can worship You for me"),
      P("Chorus", "Here's my worship\nAll of my worship", "Receive my worship\nAll of my worship"),
      P("Bridge", "And I will not be silent\nI will always worship You", "As long as I am breathing\nI will always worship You"),
      P("Outro", "You Lord, You are worthy")],
     ["Verse 1", "Chorus", "Verse 1", "Chorus", "Bridge", "Bridge", "Bridge", "Chorus", "Outro"],
     details={"artist": "Phil Thompson"},
     changes=["The two copies are one song (same words): each part written once and the sung order saved (the bridge 3 times); "
              "the empty slides taken out; the one group named Verse 1, Chorus, Bridge and Outro.",
              "Title: the song is \"My Worship\" by Phil Thompson (lyrics pages); the church's first line kept in brackets."],
     check=["Phil Thompson's song is \"My Worship\". Your copy's words are kept as typed. Are the empty slides between parts "
            "meant as instrumental breaks? I took them out."])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "You Make Me Wonder, O Baba",
     [P("Chorus", "You make me wonder, O Baba\nI wonder"),
      P("Verse 1", "O M'aiye ye mi o\nO tun gbe mi 'oke", "Why won't I praise You\nTiti aiye ma gbe o ga")],
     ["Chorus", "Chorus", "Verse 1"],
     changes=["The chorus, typed twice, written once and the order saved; curly apostrophes made straight; \"You\" with a "
              "capital for the Lord."],
     check=["\"O tun gbe mi 'oke\" is as typed. Is a letter missing before the apostrophe (\"s'oke\")?", NOMEAN, ONLY])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "No Longer Slaves (You Unravel Me with a Melody)",
     [P("Verse 1", "You unravel me, with a melody\nYou surround me with a song",
        "Of deliverance, from my enemies\nTill all my fears are gone"),
      P("Chorus", "I'm no longer a slave to fear\nI am a child of God"),
      P("Verse 2", "From my mother's womb\nYou have chosen me", "Love has called my name\nI've been born again, into a family",
        "Your blood flows through my veins"),
      P("Verse 3", "I am surrounded\nBy the arms of the Father", "I am surrounded\nBy songs of deliverance",
        "We've been liberated\nFrom our bondage", "We're the sons and the daughters\nLet us sing our freedom"),
      P("Bridge", "You split the sea\nSo I could walk right through it", "My fears were drowned in perfect love\nYou rescued me",
        "And I will stand and sing\nI am the child of God", "You split the sea\nSo I could walk right through it",
        "You drowned my fears in perfect love\nYou rescued me", "And I will stand and sing\nI am the child of God (Yes I am)"),
      P("Tag", "I am a child of God\nI am a child of God (Yes I am)", "I am a child of God (Full of faith, yes)\nI am a child of God",
        "I am a child of God")],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Chorus", "Chorus", "Chorus", "Verse 3", "Bridge", "Tag", "Chorus",
      "Chorus"],
     details={"author": "Brian Johnson, Joel Case, Jonathan David Helser", "artist": "Bethel Music", "year": "2014"},
     changes=["The chorus, typed 8 times, written once and the sung order saved; the singer names that were part names "
              "(\"Jonathan David\", \"Melissa Helser\") left out; the part after the chorus named Verse 3, the \"You split the sea\" "
              "part Bridge (both times through, as their words differ) and the \"I am a child of God\" lines Tag.",
              "\"mothers\" written \"mother's\"; \"Father\" with a capital; \"Child\" in normal letters.",
              "Title and writers: \"No Longer Slaves\" (Bethel Music, 2014; Brian Johnson, Joel Case, Jonathan David Helser), "
              "the first line kept in brackets."],
     check=[])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "What a Beautiful Name (You Were the Word at the Beginning)",
     [P("Verse 1", "You were the Word at the beginning\nOne with God the Lord Most High",
        "Your hidden glory in creation\nNow revealed in You our Christ"),
      P("Chorus", "What a beautiful Name it is\nWhat a beautiful Name it is", "The Name of Jesus Christ my King\nWhat a beautiful Name it is",
        "Nothing compares to this\nWhat a beautiful Name it is", "The Name of Jesus"),
      P("Verse 2", "You didn't want heaven without us\nSo Jesus You brought heaven down",
        "My sin was great Your love was greater\nWhat could separate us now"),
      P("Chorus 2", "What a wonderful Name it is\nWhat a wonderful Name it is",
        "The Name of Jesus Christ my King\nWhat a wonderful Name it is", "Nothing compares to this\nWhat a wonderful Name it is",
        "The Name of Jesus\nWhat a wonderful Name it is", "The Name of Jesus"),
      P("Bridge", "Death could not hold You\nThe veil tore before You", "You silence the boast of sin and grave",
        "The heavens are roaring\nThe praise of Your glory", "For You are raised to life again",
        "You have no rival\nYou have no equal", "Now and forever God You reign",
        "Yours is the kingdom\nYours is the glory", "Yours is the Name above all names"),
      P("Chorus 3", "What a powerful Name it is\nWhat a powerful Name it is",
        "The Name of Jesus Christ my King\nWhat a powerful Name it is", "Nothing can stand against\nWhat a powerful Name it is",
        "The Name of Jesus")],
     None,
     details={"author": "Ben Fielding, Brooke Ligertwood", "artist": "Hillsong Worship", "year": "2016"},
     changes=["\"Chorus 1\" named Chorus; the bridge slides split again so each ends where a phrase ends.",
              "Title and writers: \"What a Beautiful Name\" (Hillsong Worship, 2016; Ben Fielding, Brooke Ligertwood), the first "
              "line kept in brackets."],
     check=["Your copy has each part once and no order. Hillsong sings Verse 1, Chorus, Verse 2, Chorus 2, Bridge, Chorus 3, "
            "the order the parts are in."])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Covenant Keeping God (You'll Never Leave Me)",
     [P("Verse 1", "You'll never leave me\nYou said that You won't forsake me", "You walk beside me\nAnd that is all that matters"),
      P("Chorus", "You are the covenant keeping God\nYou are the covenant keeping God",
        "Yahweh the covenant keeping God\nYahweh the covenant keeping God"),
      P("Verse 2", "The sun won't smite me\nAnd the moon Lord will not hurt me", "The flood won't sweep me\nMy Lord You are my anchor"),
      P("Bridge", "You will keep Your word\nYou will keep Your covenant", "You will keep Your promises\nYahweh, eh"),
      P("Outro", "Ehhhhhhh, Yahweh\nWe will give You praise", "Everyone say\nYou will! Oh", "Yahweh\nYou are Yahweh",
        "Oh You will\nYahweh covenant keeping God", "You are Yahweh\nThe covenant keeping God",
        notes=["Ad-lib (your copy marks it \"Ad-lib Outro\")"])],
     None,
     details={"artist": "Victoria Orenze"},
     changes=["The file name \"Here is the cleaned-up version\" is not a title (text pasted from a chat answer): the song is "
              "\"Covenant Keeping God\" by Victoria Orenze (lyrics and chord pages); the first line kept in brackets, as "
              "batch 5 already has a different song called \"Covenant Keeping God\".",
              "The \"Bridge\" and \"Ad-lib Outro\" labels typed into a slide taken off it, and those lines made the Bridge and "
              "the Outro; an empty slide taken out; \"Yaweh\" written \"Yahweh\"; \"You\" and \"Your\" with a capital for "
              "the Lord."],
     check=["Your copy shows no order. Is the chorus sung after each verse?",
            "Your copy has the Bridge and the ad-lib Outro in Verse 2's group. I split them where the labels were. Is that right?"])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Strong Tower (Your Name Is a Strong Tower)",
     [P("Chorus", "Your Name is a Strong Tower, Jesus\nTo You belong all Power, Jesus",
        "Whenever I call Your Name\nYou always come and make a way"),
      P("Verse 1", "When we pray in the Name of Jesus\nEvery knee must bow", "When we call on the Name of Jesus\nYou will come and make a way"),
      P("Chorus 2", "Your Name is a Waymaker, Jesus\nTo You belong all Power, Jesus", "Whenever I call Your Name\nYou make a way"),
      P("Verse 2", "Jesus, in the midnight hour\nIn the raging storm", "Through the troubled water\nI know who to call",
        "Whenever I call Your Name\nYou make a way"),
      P("Verse 3", "Jesus, You're my Shield and buckler\nThat is who You are", "You're my Horn of Power\nYou're the Great I AM",
        "Whenever I call Your Name\nYou make a way"),
      P("Chorus 3", "Your Name is a Bulldozer and Game Changer\nTo You belong all power", "Whenever I call Your Name\nYou make a way"),
      P("Outro", "Your Name is a Strong Tower, Jesus")],
     None,
     details={"author": "Nathaniel Bassey", "artist": "Nathaniel Bassey"},
     changes=["The one group named by the words: Chorus (Strong Tower), Verse 1, Chorus 2 (Waymaker), Verse 2, Verse 3, Chorus 3 "
              "(Bulldozer) and Outro; straight apostrophes.",
              "Title: \"Strong Tower\" by Nathaniel Bassey (feat. Glenn Gwazai; lyrics pages), the first line kept in brackets."],
     check=["Your copy is one group in this order, with no repeats. I named the parts by the words. Is that how it is sung?"])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Exalted (Your Name Is Exalted)",
     [P("Chorus", "Your name is exalted\nIn the heavens", "Exalted in the earth\nHallelujah"),
      P("Chorus 2", "Your name is exalted\nIn the heavens", "Exalted in this place\nHallelujah"),
      P("Verse 1", "Oh Lord\nYour kingdom reigns forever", "Your kingdom has no end\nHallelujah"),
      P("Verse 2", "Your name\nIs the Alpha and Omega", "Beginning and the end\nHallelujah")],
     ["Chorus", "Chorus", "Chorus 2", "Chorus", "Verse 1", "Verse 1", "Verse 2", "Verse 2", "Chorus 2", "Chorus 2", "Chorus 2",
      "Chorus 2", "Verse 1", "Verse 2"],
     details={"artist": "Nathaniel Bassey"},
     changes=["The two copies are one song: each part written once and the sung order of the fuller LAPTOP copy saved (the "
              "other copy has the same words in 4-line slides); \"in the earth\" and \"in this place\" made Chorus and Chorus 2.",
              "\"Alpha and Omega\" with capitals.",
              "Title: \"Exalted\" by Nathaniel Bassey (a lyrics page), the first line kept in brackets."],
     check=["The two copies sing the parts in different orders (the plain copy: Chorus, Verse 1, Verse 2, Chorus 2, Verse 1, "
            "Verse 2). I saved the LAPTOP copy's longer order. Which do you sing?"])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Your Name Is the Miracle",
     [P("Chorus", "Your name is the miracle\nYour name is the comforter", "Your name is the mighty God\nJesus")],
     ["Chorus", "Chorus"],
     changes=["The chorus, typed twice, written once and the order saved."],
     check=[ONLY])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "Your Splendour Is Forevermore",
     [P("Chorus", "Your splendour is forevermore\nYour kingdom is for evermore", "Your beauty is forevermore, Yahweh")],
     None,
     changes=["Normal capitals (one line was typed in capitals); the comma and full stop at line ends taken out."],
     check=["Your copy has \"forevermore\" and \"for evermore\". Kept as typed.", ONLY])

# 15 (+16) ----------------------------------------------------------------------------------------------------
song(15, "Nara (You've Done So Much for Me)",
     [P("Verse 1", "You've done so much for me\nI can not tell it all", "Narekele mo (Receive my thanks)",
        "If I had ten thousand tongues\nIt still won't be enough", "Narekele mo",
        notes=["", "Other meanings in your copies: Receive my praise; Take my thanksgiving"]),
      P("Verse 2", "Chukwu na gwom'oria le\n(The God that heals me)", "When You heal, You heal completely\nNarekele mo",
        "Chukwu mar'obimo\n(The God that knows my heart)", "Isi ikendu le (The river of life)\nNarekele mo",
        notes=["Other meaning in your copies: God that heals my sickness", "",
               "", "Other meanings in your copies: The head of my life; Living water"]),
      P("Pre-Chorus", "What shall I render to Jehovah?\nFor He has done so very much for me", notes=["Sung 2 times"]),
      P("Chorus", "Nara, nara eh\nNarekele", "Narekele mo\nNara, nara eh", "Narekele\nNarekele mo",
        "Narekele n'jiriba, narekele n'jiriba (Nara, nara eh)\nNarekele n'jiriba (Narekele)",
        "Narekele n'jiriba (Narekele mo)\nNara, nara eh", "Narekele\nNarekele mo",
        "Narekele n'jiriba, receive our praise (Nara, nara eh)\nReceive our praise (Narekele)",
        notes=["Meaning: Nara, nara eh = Take, take; Narekele = Take thanksgiving; Narekele mo = Take my thanksgiving"]),
      P("Vamp", "Narekele mo\nNara, nara eh", "Narekele\nNarekele mo", "Nara, nara\nNara, nara eh", "Narekele\nNarekele mo"),
      P("Tag", "Narekele\nNara, nara eh", "Narekele\nNarekele mo", "You alone deserve the glory, Jesus\n(Nara, nara eh)",
        "You alone deserve the praise\nNarekele", "Narekele mo")],
     ["Verse 1", "Verse 2", "Pre-Chorus", "Chorus", "Pre-Chorus", "Vamp", "Tag", "Pre-Chorus"],
     details={"author": "Tim Godfrey", "artist": "Tim Godfrey, Travis Greene"},
     merge=[16],
     changes=["The four copies are one song (\"Nara\" by Tim Godfrey and Travis Greene; lyrics pages, and a Nigerian songs site for "
              "the writer): the words and order from \"[Verse 1 Travis Greene]\" (the fullest, pasted from a lyrics page); the "
              "English meanings on the slides from \"You've done so much for me, I\" (as your copies show them), the other "
              "copies' meanings and the lyrics page's translation in the notes.",
              "The singer labels and \"[Pre-Chorus]\", \"[Outro]\" and \"Translation\" taken off the slides; the empty slides taken "
              "out; the pre-chorus, typed twice each time, written once with \"Sung 2 times\" in the notes; the slides split again "
              "so each ends where a phrase ends; the Travis Greene chorus named Vamp and the Tim Godfrey chorus Tag."],
     check=["Your three church copies spell it \"Narakele Mo\" / \"Nara ekele mo\" and sing a shorter chorus (\"Nara nara e, "
            "Narakele, Narakele mo\"); I used the recording's words and spelling. Is that right?",
            "Two copies begin \"He's done so much for me\", and one starts with \"If I had ten thousand songs\"; I used \"You've "
            "done so much for me\", \"tongues\" and \"It still won't be enough\" (your copies: \"It won't still be enough\") "
            "as in the recording.",
            "Your copies give three meanings for \"Isi ikendu le\" (the river of life / the head of my life / living water). "
            "I put \"The river of life\" on the slide. Which is right?"])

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
safejson.dump(B, os.path.join(HERE, "batch-36.json"))
safejson.dump({"left_out": LEFT_OUT, "review": REVIEW}, os.path.join(HERE, "batch-36-left-out.json"))
print(len(B), "songs (1 merged into another, none left out)")
