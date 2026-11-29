"""The hand corrections for batch 23, applied on top of draft.py's automatic draft (python draft.py 23 --size 22).
POSTPONED songs leave the batch and their files are NOT added to done_files, so the next draft picks them up first.
Run: python patch_batch23.py  -> reads the saved draft batch-23-draft.json and rewrites batch-23.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-23-draft.json"), encoding="utf-8"))
assert len(B) == 22 and B[0]["from"] == ["My Jesus, my Saviour,.pro"], "batch-23-draft.json is not the expected draft"
assert B[15]["from"] == ["Ndi muozi b’eligwe.pro"] and B[17]["from"] == ["Ndimozi binigwe-LAPTOP-A36PNDUE.pro"]
assert B[18]["from"] == ["Ndimozi binigwe.pro"] and B[21]["from"] == ["No be say I dey craze 1.pro"]
# The "Ndimozi binigwe" / "Ndi Muozi bi n'igwe" song (four drafts, 15-18, one copy 36 slides with a long spontaneous part)
# is postponed to the next run: the next draft picks these files up first, to be made one song there.
POSTPONED = [15, 16, 17, 18]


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
NOWRITER = "No writer could be confirmed online, so the title is the first line."

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "Shout to the Lord (My Jesus, My Saviour)",
     [P("Verse 1", "My Jesus, my Saviour\nLord, there is none like You", "All of my days I want to praise\nThe wonders of Your mighty love",
        "My comfort, my shelter\nTower of refuge and strength", "Let every breath, all that I am\nNever cease to worship You"),
      P("Chorus", "Shout to the Lord, all the earth, let us sing\nPower and majesty, praise to the King",
        "Mountains bow down and the seas will roar\nAt the sound of Your name",
        "I sing for joy at the work of Your hands\nFor ever I'll love You, for ever I'll stand",
        "Nothing compares to the promise I have in You")],
     None,
     details={"author": "Darlene Zschech", "year": "1993", "number": "1406918"},
     changes=["Named Verse 1 and Chorus; lines split over two slides (\"all of my days / I want to praise / the wonders...\") put together.",
              "\"You\" and \"Your\" with capitals for the Lord; full stops, colons and semicolons at line ends taken out.",
              "Title, writer and CCLI number from hymnary.org (\"Shout to the Lord\", Darlene Zschech, 1993, CCLI 1406918); the church's "
              "first line in brackets."],
     check=[])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "My Jesus Today, My Jesus Tomorrow",
     [P("Chorus", "My Jesus today\nMy Jesus tomorrow", "My Jesus forever\nYou are a wonderful God")],
     None,
     changes=["Made from the copy that sings \"You are a wonderful God\"."],
     check=["One copy ends \"He is wonderful God\", the other \"You are a wonderful God\". I used \"You are a wonderful God\".", ONLY])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "My Soul, Bless the Lord",
     [P("Chorus", "My soul bless the Lord\nOh my soul bless the Lord", "You've been good, so good\nOh my soul bless the Lord",
        notes=["First line sung 3 times, second line 2 times", "First line sung 3 times, second line 2 times"]),
      P("Bridge", "I will bless the Lord\nOh my soul", "And all that is within me\nMy soul bless the Lord", "Oh my soul bless the Lord!")],
     None,
     changes=["\"x3\" and \"x2\" taken off the slides and put in the notes.", "Named Chorus and Bridge."],
     check=["The part names (Chorus, Bridge) are my reading of your copy.", NOWRITER])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "My Soul Now Magnifies the Lord",
     [P("Chorus", "My soul now magnifies the Lord\nAnd my spirit praise His name", "Even death could not hold Him captive\nEven in the grave, He is Lord")],
     None,
     changes=["Full stops at line ends and the empty slide taken out."],
     check=["\"And my spirit praise His name\" kept as typed. Should it be \"praises\"?", ONLY])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "My Victory Is in Your Blood (Ese)",
     [P("Verse 1", "My victory is in Your blood\nMy confidence is in Your name", "You took the shame so I can shine\nSo much You did without a price"),
      P("Chorus", "Ese ese, ese oo\nEma se", "Ese Olugbala, ese oo\nEma se"),
      P("Verse 2", "This is not just a lovely song\nThis is the story of my days", "I'm a product of Your grace\nI wouldn't be here without Your love",
        "That's why I sing"),
      P("Vamp", "Ese ese, ese oo\nEma se", notes=["Sung as the leader leads (1 to 4 times in your copies)"]),
      P("Verse 3", "I just want to thank You for Your love\nFor the perfect sacrifice", "You made for me on the cross\nI just want to thank You",
        "Lord, I just want to thank You\nFor the blood You shed", "That set me free and made me live\nO Lord I'm grateful",
        "Lord, where would I be without You\nLord, where would we be without You", "O I'm grateful, I'm grateful\nEse o"),
      P("Bridge", "After all is said and done\nI'm who I am because of You", "What can I give for all this love\nWhat can I say, but give You thanks")],
     ["Verse 1", "Chorus", "Verse 2", "Vamp", "Verse 3", "Vamp", "Bridge", "Vamp"],
     changes=["Made from the copy without empty slides (LAPTOP); each part written once, and the sung order saved as the song order. "
              "The other copy sings the \"Ese ese\" vamp more times, as the notes say.",
              "Normal capitals (\"Your blood\", \"Your name\", \"a price\", \"Your grace\", \"the perfect sacrifice\", \"the cross\")."],
     check=["The part names (Verse 1, Chorus, Verse 2, Vamp, Verse 3, Bridge) are my reading of your copies, which had one part.",
            "Your copies have no English meaning for \"Ese ese, ese oo, Ema se\". Please give it if it should be on "
            "the screens.", NOWRITER])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Na Ba Ka Tuwo Ba Ka Chi",
     [P("Chorus", "Na ba ka tuwo ba ka chi\nHar shinkafa ma ba ka so ba", "Hadda koko ma habba sam-sam\nSai godiya kake so!",
        "Sai godiya Yesu\nZan kawo, zan kawo maka lallai")],
     None,
     changes=["Full stops and commas at line ends and the dots after \"Yesu\" taken out."],
     check=["Your copy has no English meanings for these Hausa lines. Please give them if they should be on the screens.", ONLY])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "Na Me Know Wetin God Do for Me",
     [P("Chorus", "Na me know wetin God do for me\nThat's why I dey praise am", "Na me know wetin God do for me\nThat's why I dey praise am o")],
     None,
     changes=["Made from the fuller copy; the last two one-line slides were the second slide again, so they are left out."],
     check=[ONLY, NOWRITER])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "Na So So Wonder",
     [P("Chorus", "Na so so wonder\nJesus dey do"), P("Verse 1", "E butter my bread\nE sugar my tea")],
     ["Chorus", "Chorus", "Verse 1", "Chorus"],
     changes=["The chorus, typed three times, written once and the order saved as the song order; the stray \"?\" after the first "
              "\"Jesus Dey do\" taken out."],
     check=[ONLY])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "Na Wetin I Do Wey Make You Love Me So",
     [P("Verse 1", "Na wetin I do wey make You love me so\n(Wetin I do wey make You love me so)",
        "You died on the cross just because of me\n(You died on the cross because of me)",
        "You shared Your blood just because of me\n(Oh yea, because of me)",
        "You are bigger than what people say\nAnd forever You will be my God"),
      P("Chorus", "You too dey bless me ooh\nNa so You love me ooh, eh")],
     None,
     changes=["An empty line inside a slide taken out; \"You\" and \"Your\" with capitals for the Lord."],
     check=["\"You shared Your blood just because of me\" kept as typed. Should it be \"shed\"?",
            "The lines in brackets are the singers' answers. They stay on the slides as in your copy.", NOWRITER])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "Na Wetin I Go Give Back",
     [P("Verse 1", "Na wetin I go give back to my God?\nI go praise Am well well"),
      P("Chorus", "My God is good o, eh\nE good o, well well"),
      P("Verse 2", "Double double\nYour blessings double double")],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus"],
     changes=["The \"My God is good o\" slide, typed three times, written once and the order saved as the song order; named Verse 1, "
              "Chorus and Verse 2."],
     check=[ONLY, NOWRITER])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Na Who Be the Mighty God",
     [P("Chorus", "Na who be the mighty God\nJesus na Jesus", "Who be the mighty mighty God\nJesus na Jesus",
        notes=["The leader adds \"(say)\" to call the answer", "Sung 3 times"]),
      P("Vamp", "Call am oga (oga)\nCall am oga eh (oga)", "Call am oga (oga)")],
     None,
     changes=["\"(say)\", the leader's call, moved off the slide into the notes; the slide typed three times written once with "
              "\"Sung 3 times\" in the notes.", "Named Chorus and Vamp."],
     check=["Is \"Na You Be the Mighty God\" (a one-line file) part of this song?", NOWRITER])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Na Wonder, Na Wonder",
     [P("Chorus", "Na wonder, na wonder\nNa wonder, na wonder")],
     None,
     changes=["The two one-line slides put on one slide; normal capitals."],
     check=["Your copy has only these words. Is the rest of the song missing?"])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Na You Be the Mighty God",
     changes=[],
     check=["Your copy has only this one line. Is the rest of the song missing, or is it part of \"Na Who Be the Mighty God\"?"])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Nanowei Nanowei (God Our Owner)",
     [P("Chorus", "Nanowei Nanowei\n(God our owner)", "Ogonomo kiri mose\n(The owner of the heaven and the earth)",
        "Nanowei\n(The owner of everything)")],
     None,
     changes=["The old part names were the English meanings again (already on the slides): taken out."],
     check=[ONLY])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "Ndi M'ozi Na Madu Nenye Ekele (I Will Enter His Gates)",
     [P("Chorus", "Ndi m'ozi na madu nenye ekele\nNdi m'ozi na madu nenye ekele",
        "Ndi m'ozi na madu nenye ekele\nWorthy, worthy, worthy is the Lamb"),
      P("Verse 1", "I will enter His gates with thanks\nI will enter His courts with praise",
        "I will say this is the day\nThis is the day that the Lord has made")],
     None,
     changes=["The old part names (Verse 1, Verse 2) named Chorus and Verse 1; the title from the first line, with the second song's "
              "first line in brackets."],
     check=["Your copy joins two songs (\"Ndi m'ozi na madu nenye ekele\" and \"I will enter His gates\"). Kept as one, as in your "
            "copy. Tell me if they should be two songs.",
            "\"I will enter His gates with thanks\" kept as typed (the published song has \"with thanksgiving in my heart\").",
            "Your copy has no English meaning for the Igbo line. Please give it if it should be on the screens."])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "Nearer, My God, to Thee",
     [P("Verse 1", "Nearer, my God, to Thee\nNearer to Thee", "E'en though it be a cross\nThat raiseth me",
        "Still all my song shall be\nNearer, my God, to Thee"),
      P("Chorus", "Nearer, my God, to Thee\nNearer to Thee"),
      P("Verse 2", "Though, like a wanderer\nThe sun gone down", "Darkness comes over me\nMy rest a stone",
        "Yet in my dreams I'd be\nNearer, my God, to Thee"),
      P("Verse 3", "There let me see the sight\nAn open heaven", "All that Thou sendest me\nIn mercy given",
        "Angels to beckon me\nNearer, my God, to Thee"),
      P("Verse 4", "Then, with my waking thoughts\nBright with Thy praise", "Out of my stony griefs\nBethel I'll raise",
        "So by my woes to be\nNearer, my God, to Thee")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus"],
     details={"author": "Sarah Flower Adams", "year": "1840"},
     changes=["Each verse written as three 2-line slides, and the \"Nearer, my God, to Thee, nearer to Thee\" ending as the Chorus; the "
              "song order saved.",
              "The stray \"4\" before \"Then, with my waking thoughts\", the empty slide, and commas, semicolons and full stops at line "
              "ends taken out.",
              "Words checked on hymnary.org (Sarah Flower Adams, 1840): verses 1 and 4 and the rest of verses 2 and 3 match."],
     check=["Three lines in your copy differ from hymnary.org's text. Your words are kept: \"Though, like a wanderer\" (hymnary: \"like "
            "the wanderer\"), \"Darkness comes over me\" (\"Darkness be over me\"), and verse 3 \"There let me see the sight, an open "
            "heaven\" (\"There let the way appear, steps unto heaven\"). Tell me if your hymnbook has the other words."])

# 20 ----------------------------------------------------------------------------------------------------------
song(20, "N'ime Chineke Mpim Adiwo Elu (In God I Make My Boast)",
     [P("Chorus", "N'ime Chineke mpim adiwo elu\n(In God I make my boast)", "Onum asa wa mbara\n(My mouth is filled with praise)")],
     None,
     changes=["The old part name was the English meaning again (already on the slide): taken out."],
     check=[ONLY])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "No Be Say I Dey Craze",
     [P("Chorus", "No be say I dey craze\nNa God I dey praise oo")],
     None,
     changes=["The \"1\" at the end of the old file name taken out."],
     check=["Your copy has only this one slide. Is the rest of the song missing?"])

# the postponed songs leave this batch
for k in sorted(POSTPONED, reverse=True):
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
json.dump(B, open(os.path.join(HERE, "batch-23.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs (4 drafts postponed: the Ndimozi Binigwe song)")
