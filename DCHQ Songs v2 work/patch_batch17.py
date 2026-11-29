"""The hand corrections for batch 17, applied on top of draft.py's automatic draft (python draft.py 17 --size 14).
MERGED songs leave the batch (their files join the song they merged into). TO_MEDLEYS are chains of several songs: they
leave the batch, their files are NOT added to done_files, and inventory.json marks them "medley", so they are made with
the other medleys at the end (python draft.py N --medleys). LEFT_OUT files are not copied (done_files + "not_copied").
Run: python patch_batch17.py  -> reads the saved draft batch-17-draft.json and rewrites batch-17.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-17-draft.json"), encoding="utf-8"))
assert len(B) == 14 and B[0]["from"] == ["I’ve climbed the mountains.pro"], "batch-17-draft.json is not the expected draft"
assert B[1]["from"] == ["I've got my mind made up and I.pro"] and B[5]["from"] == ["Jesu Afayo _ Ore Oluwa.pro"]
assert B[11]["from"] == ["Jehovah, you are the Most High.pro"]
MERGED = [4]
TO_MEDLEYS = [1, 5]   # "I've got my mind made up" (7 choruses chained), "Jesu Afayo _ Ore Oluwa" (Jesu Afayo, then Ore Oluwa)
LEFT = {11: "another copy of \"Jehova You Are the Most High\" (batch 16), not copied twice; its other line is listed in REVIEW.md (batch 17)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"Jehovah, you are the Most High\" is another copy of \"Jehova You Are the Most High\" (batch 16), so it was not copied twice. "
          "Its second line is \"You are the Most High God\" (the batch-16 copy repeats the first line with \"God\"), and it ends with "
          "\"Jehovah\". Tell me if the v2 song should have these lines.",
          "\"I've got my mind made up\" and \"Jesu Afayo _ Ore Oluwa\" are chains of several songs (medleys). They will be made with the "
          "other medleys at the end."]

# mark the two medleys in inventory.json, so draft.py makes them with the medleys (idempotent)
INV = os.path.join(HERE, "inventory.json")
inv = json.load(open(INV, encoding="utf-8"))
for it in inv:
    if any(f in it["files"] for k in TO_MEDLEYS for f in B[k]["from"]):
        it["kind"] = "medley"
with open(INV + ".tmp", "w", encoding="utf-8") as fh:   # the original format (escaped, indent 0); a temp file first
    json.dump(inv, fh, ensure_ascii=True, indent=0)
json.load(open(INV + ".tmp", encoding="utf-8"))
os.replace(INV + ".tmp", INV)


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
JTK = "Jésù tí mo mọ́, o tó fún mi\n(The Jesus that I know is enough for me)"
song(0, "I've Climbed the Mountains (Oluwatosin)",
     [P("Verse 1", "I've climbed the mountains\nCrossed the seas", "I've found no other love like this\nYou are the treasure that I have",
        "In You, I'm truly satisfied", "Jesus, You're my everything\nYou're the light that shines through me",
        "You are the treasure that I have\nIn You, I'm truly satisfied"),
      P("Chorus", "Oluwatosin, Oluwatosin (God is worthy of praise)\nThe Jesus that I know, is enough for me"),
      P("Bridge", "This Jesus that I've seen, ah\nThis Jesus that I've heard, oh", "This Jesus that I know, eh, oh, eh"),
      P("Verse 2", "You are more than life to me\nYou are everything and more", "You are the treasure inside of me\nIn You, I'm truly satisfied"),
      P("Chorus 2", "Izurukeme, izurukeme (You are more than enough)\nThe Jesus that I have is enough for me",
        "Izurukeme, Chizurumkeme\n(You are more than enough, my God is more than enough)\nThe Jesus that I have is enough for me", notes=["Igbo"]),
      P("Chorus 3", "O tó fún mi, o tó fún mi\n(He's enough for me, He's enough for me)", JTK,
        "O tó mí o, o tó mí o\n(I'm satisfied, I'm satisfied)", notes=["Yoruba", "Sung 2 times", "Then the \"Jésù tí mo mọ́\" slide again"]),
      P("Outro", "You are enough for me\nJesus is enough, Jesus is enough for me")],
     ["Verse 1", "Chorus", "Chorus", "Bridge", "Verse 2", "Chorus 2", "Chorus", "Chorus 3", "Chorus", "Outro"],
     changes=["Your copy's \"Refrain:\" and \"(Refrain)\" marks became the song order (the Oluwatosin chorus after each part); \"(Repeat)\" became a note.",
              "The Igbo and Yoruba choruses are Chorus 2 and Chorus 3, each line with its English meaning; empty half-slides and hidden direction marks taken out.",
              "\"worthy of praised\" put right as \"praise\" (in added_words); trailing dots taken out; the tone marks kept."],
     check=["The part names are my reading of your copy, which had one part. Tell me if the Oluwatosin chorus is sung twice each time (your copy types it twice the first time).",
            "No writer could be confirmed online."],
     added=["praise"])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "Good Good Father (I've Heard a Thousand Stories)",
     [P("Verse 1", "I've heard a thousand stories of what they think You're like\nBut I've heard the tender whisper of love in the dead of night",
        "You tell me that You're pleased\nAnd that I'm never alone"),
      P("Chorus", "You're a good, good Father\nIt's who You are, it's who You are, it's who You are",
        "And I'm loved by You\nIt's who I am, it's who I am, it's who I am"),
      P("Verse 2", "Oh, and I've seen many searching for answers far and wide\nBut I know we're all searching for answers only You provide",
        "(Hallelujah)\n'Cause You know just what we need before we say a word"),
      P("Bridge", "You are perfect in all of Your ways\nYou are perfect in all of Your ways", "You are perfect in all of Your ways to us\nOh, You're perfect, You're perfect",
        notes=["", "\"Oh, You're perfect\" only between the two times"]),
      P("Verse 3", "Oh, it's love so undeniable I can hardly speak\nAnd it's peace so unexplainable I can hardly think",
        "As You call me, oh, deeper still\nAs You call me, oh, deeper still", "As You call me, oh, deeper still\nInto love, love, love",
        notes=["", "", "Your copy sings the \"As You call me deeper still\" lines once more, ending \"Into love, love\""]),
      P("Outro", "So good\nYou've been so good", "You've been so good\nSo good")],
     ["Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Chorus", "Bridge", "Bridge", "Chorus", "Verse 3", "Chorus", "Chorus", "Outro"],
     details={"author": "Pat Barrett, Anthony Brown", "year": "2014", "number": "7036612"},
     changes=["Title: the song is \"Good Good Father\" (writers, year and CCLI number from hymnary.org and PraiseCharts); the church's first line in brackets.",
              "Your copy typed every chorus out (about 10 times): each part written once, and the sung order saved as the song order.",
              "The leader's \"Come on\" and a spare \"It's who I am\" line left out; \"You\" with a capital for the Lord."],
     check=[])

# 3 (+4) ------------------------------------------------------------------------------------------------------
song(3, "Jesu Afayo (Iye Iye)",
     [P("Chorus", "Iye iye iye iye\nIye iye iye iye", "Yesu afayo o (Jesus we praise You)\nYesu afayo o", "Yesu afayo o\nYesu afayo",
        notes=["Sung 2 times"]),
      P("Verse 1", "Wetin I go give to You, my Lord?\nNa praise I go give to You o", "Jesu afayo oooo")], None,
     merge=[4],
     changes=["The chorus from the copy \"Call Iye iye iye iye\" (it has the English meaning); the pidgin verse from the copy \"Jesu Afayo (Iye Iye)\".",
              "Commas at line ends taken out; \"You\" with a capital for the Lord."],
     check=["Your two copies type the chorus two ways: \"Iye, iye, iye! Jesu afayo oooo\" and \"Iye iye iye iye... Yesu afayo o\". I used the second. "
            "Tell me if they are really two different songs.",
            "The part names (Chorus, Verse 1) are my reading of your copies."])

# 6 -----------------------------------------------------------------------------------------------------------
OMEWO = "Omewo ya\nOmere ya n'oge ya"
song(6, "Jehovah Emeworom (God Has Done What Makes Him God)",
     [P("Chorus", "Jehovah emeworom\nIhe ojiri buru Chi\n(God has done what makes Him God)", "Jehovah me\nOmere ya n'oge ya", notes=["Sung 2 times"]),
      P("Verse 1", "Count your blessings\nName them one by one", "You will see\nThere's so much He has done", "You too much o\nYou too much o",
        "See what He has done"),
      P("Verse 2", "He makes a way\nWhere there is no way", OMEWO + "\n(He did it and He did it in His time)", "He opens doors\nThat no man can shut",
        notes=["", "", "Then \"Omewo ya, omere ya n'oge ya\" again"])], None,
     changes=["The English meaning of the first line was a part name in your copy: put under it; the first slide, typed twice, has \"Sung 2 times\" in the notes.",
              "Normal capitals (most words had capitals); the parts named by the lyrics; hidden direction marks and an empty half-slide taken out."],
     check=["The part names (Chorus, Verse 1, Verse 2) are my reading of your copy. Your copy shows no order."])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "Jehovah, I Di Egwu Oh (Jehovah, You Are Amazing)",
     [P("Chorus", "Jehovah, I di egwu oh\n(Jehovah, You are amazing)", "Jehovah, I di egwu oh\nJehovah!",
        notes=["Meaning: amazing, awesome, fearful"])], None,
     changes=["Your copy's part name (the meanings \"amazing, awesome, fearful\") moved to the notes; an empty slide left out."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "Jehovah Ni Di Ebube (Jehovah, You Are Glorious)",
     [P("Chorus", "Jehovah ni di ebube\n(Jehovah, You are glorious)", "Ebube ka Chinekem di\n(My God is glorious)")], None,
     changes=["\"Chinekem\" was typed with a Cyrillic \"е\" (it looks the same but searching misses it): typed normally (in added_words)."],
     check=["Your copy has only these two slides. Is the rest of the song missing?"],
     added=["Chinekem"])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "Jehovah Shamma Is the Ever Present God",
     [P("Chorus", "Jehovah Shamma\nIs the ever present God", "Jehovah Shamma\nYou're the ever present God", "Jehovah Rapha\nIs the Lord that healeth thee")], None,
     changes=["Title from the first lines (your file was named \"VERSE\"); normal capitals (it was typed in capitals); trailing dots taken out."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Jehovah Shammah, Jehovah Nissi",
     [P("Chorus", "Jehovah Shammah\nJehovah Nissi", "Jehovah Elohim\nJehovah Ebenezer",
        "We give You glory, honour, power and majesty\nYou are the Lord, forever more")], None,
     changes=["\"You\" with a capital for the Lord; the full stop taken out."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Jesu Arugbo Ojo O (Iwo Loye)",
     [P("Chorus", "Jesu Arugbo ojo o, iwo loye\nLati gba ogo, iwo loye")], None,
     changes=["The two slides made one, one phrase a line."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

# 13 ----------------------------------------------------------------------------------------------------------
JESUS_HARD = "Jesus n'eme ihe siri ike\n(Jesus does hard and impossible things)"
song(13, "Jesu Christi, Nwa David (Jesus Christ, Son of David)",
     [P("Verse 1", "Jesu Christi (Jesus Christ), Nwa David (Son of David)\nThe Son of God", "Hallowed be Thy name",
        "I call You Eribe (Inexhaustible God)\nThe river that never runs dry, hallowed be Thy name"),
      P("Chorus", "In the presence of Christ there is fullness of joy\nAt His right hand there are pleasures evermore",
        "In the presence of God there is fullness of joy\nAt His right hand there are pleasures evermore"),
      P("Bridge", "Akọro, akọro, akọro, akọro\nAkọro ọmara ọmara\n(Tell it to the wise and he will become wiser)",
        "Akọro ofeke ofebe\n(Tell it to the foolish and he will ignore)"),
      P("Vamp", "Jesus bụ Odogwu\n(Jesus is mighty)", JESUS_HARD, "Onye n'eme ihe siri ike?\n(Who does hard and impossible things?)",
        "Eribe agwuagwu\n(The inexhaustible God)", notes=["", "", "Then the \"Jesus n'eme ihe siri ike\" slide again"])], None,
     changes=["Each Igbo line and its English meaning on one slide, so no line is too long for the screens; \"You\" and \"Thy\" with capitals for the Lord.",
              "The parts named by the lyrics; your copy shows no order."],
     check=["The part names (Verse 1, Chorus, Bridge, Vamp) are my reading of your copy, which had one part."])

# the merged, medley and left-out songs leave this batch
for k in sorted(MERGED + TO_MEDLEYS + list(LEFT), reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("⁠", "").replace("‎", "")
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"\)\)+", ")", s)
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
json.dump(B, open(os.path.join(HERE, "batch-17.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-17-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (1 merged, 2 moved to the medleys, 1 not copied: a second copy)")
