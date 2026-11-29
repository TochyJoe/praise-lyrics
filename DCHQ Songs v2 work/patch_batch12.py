"""The hand corrections for batch 12, applied on top of draft.py's automatic draft (python draft.py 12 --size 15).
Merged songs leave the batch (MERGED below); their files join the song they merged into.
Run: python patch_batch12.py  -> reads the saved draft batch-12-draft.json and rewrites batch-12.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-12-draft.json"), encoding="utf-8"))
assert len(B) == 15 and B[0]["from"] == ["I got joy, joy, joy.pro"], "batch-12-draft.json is not the expected draft"
assert B[10]["from"] == ["I love the Lord-LAPTOP-A36PNDUE.pro"] and B[14]["from"] == ["I love the Lord.pro", "I love you Lord 1.pro"]
MERGED = [14]
LEFT_OUT, REVIEW = {}, []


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


# 0 -----------------------------------------------------------------------------------------------------------
song(0, "Joy Overflow (I Got Joy, Joy, Joy)",
     [P("Chorus", "I got joy, joy, joy\nJoy, joy, joy, joy", "Joy overflow, in my life!"),
      P("Verse 1", "I come from the kingdom, a beautiful kingdom\nWhere we laugh, and laugh, joy overflow",
        "There is no sorrow, and there's no weeping\nWe dance, and dance, and dance, joy overflow",
        "Joy like a river, peace like a fountain\nMy life is greater, greater, greater, joy overflow",
        "I'm the heritage of God, great things are spoken over me\nMy life is greater, greater, greater, joy overflow"),
      P("Bridge", "Ah! I feel alright\nGot the power and the spirit in my life", "Oh, I feel alright\nGot the power and the spirit in my life",
        "1, 2, I feel alright\nCounting all my blessings, name them one by one by one",
        "1, 2, 3, 4, I feel alright\nCounting all my blessings, name them one by one by one"),
      P("Outro", "Oh, joy overflow, in my life")], None,
     details={"artist": "Joepraize"},
     changes=["Your copy's one part named by the lyrics: Chorus, Verse 1, Bridge, Outro.",
              "Title \"Joy Overflow\" and the artist (Joepraize) from Lyreka; the first line kept in brackets."],
     check=[])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "I Have a Father Who Sits in Heaven",
     [P("Verse 1", "I have a Father who sits in heaven\nA Father who loves me dearly", "A Father who holds my future\nOh oh oh oh",
        "My Father calls me His baby\nHe said I'm the apple of His eyes oh", "He said I am one with Him forever\nOh oh oh oh"),
      P("Chorus", "Father eh eh\nFather eh eh eh eh eh eh", "I hail Your name\nI hail Your name everyday oh", "Everyday oh")],
     ["Verse 1", "Chorus", "Chorus"],
     changes=["The chorus, typed twice with the lines paired differently, written once and sung twice in the song order.",
              "\"Father\" with a capital."], check=[])

# 2-3 ---------------------------------------------------------------------------------------------------------
song(2, "I Have a Reason to Praise the Lord", changes=["Normal capitals."], check=[])
song(3, "I Have a Very Big God", changes=["Normal capitals."], check=[])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "I Have Come to Give You Back",
     [P("Verse 1", "I have come, to give back to You\nYes I have come, to say thank You Lord",
        "I have to come, to give back to You\nYes, I have come to say thank You Lord"),
      P("Chorus", "Take all the praise, take all the praise\nTake all the praise, You deserve",
        "Take all the praise, take all the praise\nYes, I have come to say thank You Lord")], None,
     changes=["Normal capitals; \"You\" with a capital for the Lord."],
     check=["Verse 1: the second slide is typed \"I have to come\" (the first \"I have come\"). Left as typed: please confirm."])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "I Have More Than a Song",
     [P("Verse 1", "I have more than a song\nToday", "I brought myself\nI am the sacrifice", "I have more than a song\nToday",
        "I brought myself\nI am Your worship"),
      P("Chorus", "Receive this living sacrifice\nI am Your worship", "Accept this living sacrifice\nI am Your worship"),
      P("Bridge", "I am Your worship\nI am Your sacrifice"),
      P("Vamp", "Leave me at the altar with my Father\nLeave me at the altar with my Father"),
      P("Tag", "Leave me at the altar with my Father")],
     ["Verse 1", "Verse 1", "Chorus", "Verse 1", "Verse 1"] + ["Chorus"] * 7 + ["Bridge"] * 10 + ["Chorus"] * 2 + ["Vamp"] * 5 +
     ["Tag", "Chorus", "Chorus", "Vamp", "Vamp", "Vamp"],
     changes=["Your copy's 59 slides written as parts, each once; the song order sings it as your copy does.",
              "\"Your\" with a capital for the Lord."], check=[])

# 6 -----------------------------------------------------------------------------------------------------------
NB = "There's nobody to compare"
song(6, "I Have Searched Everywhere (There's Nobody to Compare)",
     [P("Verse 1", "I have searched everywhere\nThere's no one more beautiful", "You are beautiful",
        "I have searched all around\n" + NB, "Ah yah yah, ah yah\nNo one be like You"),
      P("Chorus", "North to south, east to west\n" + NB, "Here and there, everywhere\n" + NB, "Left, right, center\n" + NB),
      P("Vamp", "Nobody\nNo!", notes=["\"Nobody\" is sung 16 times, then \"No!\""]),
      P("Outro", "Ayaya o\nAyaya oh", "Abasi Ibom ayah oh")], None,
     changes=["Made from the fullest copy (the only one with \"Abasi Ibom ayah oh\"); the lines paired so each slide is one phrase.",
              "\"(x16)\" taken off the slide and put in the notes."],
     check=["Your copies sing \"no one more beautiful\" (two), \"no one so beautiful\" and \"nobody so beautiful\". I used \"no one more\": please confirm.",
            "Two copies sing \"Ah yah yah, ah yah\", two \"Ayaya aya\". I used the first. One copy marks \"Nobody\" x8, the others x16."])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "I Have Seen the Lord's Goodness",
     [P("Chorus", "I have seen the Lord's goodness\nHis mercies and compassion", "I have seen the Lord's goodness\nHallelujah, praise the Lord")], None,
     changes=["The two one-line slides made into one 2-line slide; the commas and full stops at the ends taken out."], check=[])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "I Speak Jesus (I Just Wanna Speak the Name of Jesus)",
     [P("Verse 1", "I just wanna speak the name of Jesus\nOver every heart and every mind",
        "'Cause I know there is peace within Your presence\nI speak Jesus"),
      P("Verse 2", "I just wanna speak the name of Jesus\n'Til every dark addiction starts to break",
        "Declaring there is hope and there is freedom\nI speak Jesus"),
      P("Chorus", "Your name is power\nYour name is healing", "Your name is life\nBreak every stronghold", "Shine through the shadows\nBurn like a fire"),
      P("Verse 3", "I just wanna speak the name of Jesus\nOver fear and all anxiety", "To every soul held captive by depression\nI speak Jesus"),
      P("Bridge", "Shout Jesus from the mountains\nJesus in the streets", "Jesus in the darkness, over every enemy\nJesus for my family",
        "I speak the holy name\nJesus")],
     ["Verse 1", "Verse 2", "Chorus", "Verse 3", "Chorus", "Bridge", "Bridge", "Chorus", "Chorus", "Verse 1"],
     details={"author": "Jesse Reeves, Dustin Smith, Carlene Prince, Raina Pratt, Kristen Dutton, Abby Benton", "artist": "Charity Gayle",
              "number": 7136201},
     changes=["The words as two copies type them (\"wanna\"); the song order from the copy that sings the whole song (\"I just want to speak the name\").",
              "The backing echoes typed in one copy (\"(oh)\", \"(Jesus)\") left out, as in the other copies.",
              "Title, writers and CCLI number from PraiseCharts."],
     check=["One copy sings \"Burn like the fire\" once; the others \"Burn like a fire\". I used \"a fire\"."])

# 9 -----------------------------------------------------------------------------------------------------------
GOOD = ["I will worship Him forever\nLove Him forever because", "This God is too good oh"]
song(9, "I Know a God Who's Merciful and Kind",
     [P("Verse 1", "I know a God, who's merciful and kind\nFaithful and gracious", "I'm the apple of His eyes\nThe thought that fills His heart",
        "Every morning, noon and night\nHe loved me when I didn't care", "And was patient till I came\nRunning back into His arms",
        "Look how He turned my life around\nMade me a shining star", "His glory to reveal"),
      P("Chorus", *GOOD),
      P("Verse 2", "Don't look too far to see\nHow good He is, just look at me", "He took me from the miry clay\nSet my foot upon the rock",
        "I'm standing in His righteousness\nHe took away my sin and shame", "Gave me a brand new name\nHis beloved and the redeemed",
        "Look how He turned my life around\nMade me a shining light", "His glory to reveal"),
      P("Bridge", "Jesus You're too good oh\nJesus You're too much oh", "His grace is too much oh\nHis love is so deep oh", "I don't deserve You",
        "But I am grateful\n(Always)", "I don't deserve it\n(No no)", "But You love me anyway\nSo I worship You forever",
        "Love You forever\nThis God is too good oh", "Look what You've done for me\nSee how You set me free",
        "How You washed me in Your precious blood Jesus"),
      P("Outro", "You are too good oooh\nHe's so good Jesus", "You're too good oh\nWonderful", "Glorious Jesus")],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Chorus", "Chorus", "Chorus", "Bridge", "Chorus", "Chorus", "Outro"],
     changes=["Your copy's 41 slides written as parts, each once; the song order sings it as your copy does.",
              "\"He\", \"His\" and \"You\" with capitals for the Lord; \"Every Morning\" in normal capitals.",
              "A part name that was only a line of the song (\"I don't deserve you\") taken out."],
     check=["Verse 1 ends \"a shining star\", Verse 2 \"a shining light\". Kept as typed: please confirm.",
            "No title or writer found online; the title is the first line. If you know the song's name, tell me."])

# 10 (with 14) --------------------------------------------------------------------------------------------------
song(10, "I Love the Lord",
     [P("Chorus", "I love the Lord\nI'm gonna lift up and praise His holy name"),
      P("Verse 1", "There was a time, a time when I was hungry\nThere was a time, a time when I was sick",
        "There was a time, I didn't think that I could take it\nBut you know the Lord He knew, that I would make it!",
        "Everybody has a story, everybody has a tale\nEverybody has a time when they succeed and they fail",
        "Everybody has a purpose, everybody has a plan")],
     ["Chorus", "Chorus", "Verse 1"],
     merge=[14],
     changes=["Made from the fullest copy; the one-line slides of the verse paired into 2-line slides; normal capitals."],
     check=["Two copies sing \"I love You Lord ... praise Your holy name\", one \"I love the Lord ... praise His holy name\". I used \"the Lord\" and \"His\": please confirm.",
            "The verse stops after \"Everybody has a purpose, everybody has a plan\". Is the rest of the song missing?"])

# 11 ------------------------------------------------------------------------------------------------------------
song(11, "I Love You, I Love You, Jehovah",
     [P("Chorus", "I love You\nI love You", "Jehovah\nI praise You", "I praise You\nJehovah")], None,
     changes=["Normal capitals; named with \"Jehovah\" so it is not mixed up with \"I Love You, I Love You (I Love You Lord Today)\"."],
     check=["Your copy has only these three slides. Is the rest of the song missing?"])

# 12 ------------------------------------------------------------------------------------------------------------
song(12, "I Love You, I Love You (I Love You Lord Today)",
     [P("Verse 1", "I love You, I love You\nI love You Lord today", "Because You care for me\nIn such special way"),
      P("Chorus", "That's why I praise You\nI lift You up and I magnify Your name", "That's why my heart is filled with praise"),
      P("Verse 2", "My heart, my mind, my soul belongs to You\nYou paid the price for me, way back on Calvary")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus"],
     changes=["The chorus, typed twice, written once and sung twice in the song order; the empty slide taken out.",
              "\"You\" and \"Your\" with capitals for the Lord; \"That ís\" typed \"That's\"."],
     check=["Verse 1: \"In such special way\" may be missing \"a\". Left as typed: please confirm.",
            "The second chorus is typed \"I lift You up, I magnify Your name\" (without \"and\"). I used the first chorus for both."])

# 13 ------------------------------------------------------------------------------------------------------------
song(13, "Goodness of God (I Love You Lord)",
     [P("Verse 1", "I love You, Lord\nOh, Your mercy never failed me", "And all my days, I've been held in Your hands\nFrom the moment that I wake up",
        "Until I lay my head\nOh, I will sing of the goodness of God"),
      P("Chorus", "All my life You have been faithful\nAll my life You have been so, so good",
        "With every breath that I am able\nOh, I will sing of the goodness of God"),
      P("Verse 2", "I love Your voice\nYou have led me through the fire", "In darkest night You are close like no other\nI've known You as a Father",
        "I've known You as a Friend\nOh, I have lived in the goodness of God")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus"],
     details={"author": "Ed Cash, Jason Ingram, Ben Fielding, Jenn Johnson, Brian Johnson", "artist": "Bethel Music, Jenn Johnson",
              "number": 7117726},
     changes=["Made from the copy with the clearer line breaks (\"I love You, Lord 1\"); the chorus, typed twice, written once and sung twice in the song order.",
              "Title, writers and CCLI number from Bethel Music, hymnary.org and PraiseCharts."],
     check=["Verse 1: one copy sings \"for Your mercies never fail me\", the other \"Oh, Your mercy never failed me\". I used the second: please confirm."])

# the merged songs leave this batch
for k in sorted(MERGED, reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("⁠", "").replace("‎", "")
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
        if p.get("notes"):
            p["notes"] = (p["notes"] + [""] * len(p["slides"]))[:len(p["slides"])]
            if not any(p["notes"]):
                del p["notes"]
    s["title"] = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s["title"]))
    assert not re.search(r'[?:*"<>|/\\]', s["title"]), s["title"]

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
json.dump(B, open(os.path.join(HERE, "batch-12.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs (1 merged into another)")
