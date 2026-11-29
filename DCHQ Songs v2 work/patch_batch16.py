"""The hand corrections for batch 16, applied on top of draft.py's automatic draft (python draft.py 16 --size 20).
MERGED songs leave the batch (their files join the song they merged into). POSTPONED songs leave the batch and their
files are NOT added to done_files, so the next draft picks them up first. LEFT_OUT files are not copied (their files go
into done_files and progress.json "not_copied", with a review note).
Run: python patch_batch16.py  -> reads the saved draft batch-16-draft.json and rewrites batch-16.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-16-draft.json"), encoding="utf-8"))
assert len(B) == 20 and B[0]["from"] == ["Isi ala mu o( the bowing of my.pro"], "batch-16-draft.json is not the expected draft"
assert B[10]["from"] == ["I've got too many reasons to g.pro"] and B[15]["from"] == ["Jesu Afayo _ Ore Oluwa.pro"]
MERGED = [4]
# long or tangled songs, left for the next run (their files stay out of done_files):
#  5 "I've climbed the mountains" (long, four languages), 8 "I've got my mind made up" (a chain of several choruses: maybe a medley),
#  11 "I've heard a thousand stories" (Good Good Father, a long copy with many repeats),
#  13-15 the three "Jesu Afayo" / "Iye iye" files (maybe one song typed three ways; one also has "Ore Oluwa": decide together)
POSTPONED = [5, 8, 11, 13, 14, 15]
LEFT = {10: "the full copy of \"Too Many Reasons\" (Mercy Chinwo); v2 already has \"Too Many Reasons (If I Start to Count)\" (batch 15), "
            "made from a shorter copy; waiting for the user to say whether to replace it with this fuller copy (REVIEW.md, batch 16)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"I've got too many reasons to give You praise\" is a much fuller copy of Mercy Chinwo's \"Too Many Reasons\" (verse, "
          "\"What's your reason?\", \"Woh yoh yoh\" parts). v2 already has the song as \"Too Many Reasons (If I Start to Count)\" "
          "(batch 15), made from a short copy. I did not make it twice and did not replace the batch-15 file. Tell me if I should "
          "rebuild \"Too Many Reasons (If I Start to Count)\" from this fuller copy (it would replace the batch-15 file, keeping its place in the library)."]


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
song(0, "Isi Ala Mu O (The Bowing of My Head)",
     [P("Chorus", "Isi ala mu o\n(The bowing of my head)", "Soso gi nwe ya\n(Belongs to You)", "Ikpere ala mu o\n(The bowing of my knee)",
        "Nani gi nwe ya\n(Belongs to You alone)")], None,
     changes=["Each Igbo line and its English meaning on one slide (they were joined on one line); \"You\" with a capital for the Lord."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Worthy (It Was My Cross You Bore)",
     details={"author": "Chris Brown, Mack Brock, Steven Furtick", "artist": "Elevation Worship"},
     changes=["Title: the song is \"Worthy\" by Elevation Worship (writers from PraiseCharts and MultiTracks); the church's first line in brackets.",
              "Your copy's parts kept; the order of your copy saved as the song order."],
     check=[])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "It's Amazing How You Love Me",
     [P("Verse 1", "It's amazing how You love me\nIt's amazing how You do the things You do for me", "Testimony o ti por por\nMany blessings oti surplus",
        "It's amazing how You love me Lord\nIt's amazing how You do the things You do for me", "Testimonies o ti por por\nMany blessings oti yapa gan"),
      P("Chorus", "Give me chance o\nI want to praise my God"),
      P("Vamp", "Clear the road o\nI want to praise my God o"),
      P("Bridge", "My testimonies mi o le dupe tan\nGive me chance o, I want to praise my God")],
     ["Verse 1", "Chorus", "Chorus", "Vamp", "Vamp", "Bridge", "Vamp", "Vamp"],
     changes=["Made from the longest copy; the sung order (\"Give me chance o\" twice, \"Clear the road o\" twice, \"My testimonies\", \"Clear the road o\" twice) saved as the song order.",
              "A shout \"Ha-le\" at the end of the two shorter copies left out; \"You\" with a capital for the Lord."],
     check=["The part names (Verse 1, Chorus, Vamp, Bridge) are my reading of your copies, which had one part.",
            "\"Ha-le\" (end of two copies) is not on the screens: tell me if it should be."])

# 3 (+4) ------------------------------------------------------------------------------------------------------
song(3, "Look and Live (I've a Message from the Lord)",
     [P("Verse 1", "I've a message from the Lord, hallelujah!\nThe message unto you I'll give",
        "'Tis recorded in His Word, hallelujah!\nIt is only that you \"look and live\""),
      P("Chorus", "\"Look and live,\" my brother, live\nLook to Jesus now and live",
        "'Tis recorded in His Word, hallelujah!\nIt is only that you \"look and live\"")], None,
     details={"author": "William A. Ogden", "year": "1887"},
     merge=[4],
     changes=["Title: the hymn is \"Look and Live\" by William A. Ogden (hymnary.org); the first line in brackets.",
              "Verse 1 and the refrain (Chorus) from the copy that has them in full; every word checked against hymnary.org. \"Refrain:\" taken off the slide."],
     check=["Your other copy mixes two lines of the hymn's second verse (\"It's a message, oh my friend, for you\", \"Jesus said it and I know it's true\") "
            "into verse 1. Your copies do not have the rest of verse 2, so I left those lines out: tell me if your team sings verse 2."])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "I've Come in the Volume of the Book",
     [P("Chorus", "I've come in the volume of the book\nIt was written about me to do Your will oh God", "I will do Your will\nDo Your will, do Your will oh God"),
      P("Vamp", "No matter whatever may come my way\nI'll follow", "I'll follow, I'll follow\nI'll follow")],
     ["Chorus", "Chorus", "Chorus", "Vamp", "Vamp"],
     changes=["Your copy typed the chorus 3 times and the \"I'll follow\" part twice: each written once, with the sung order saved as the song order.",
              "\"to do you will\" typed for \"to do Your will\": put right; \"Your\" with a capital for the Lord."],
     check=["The second time, your copy has \"I'll follow\" 5 times after \"No matter whatever may come my way\". Tell me if the screens need more \"I'll follow\" lines."])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "I've Got a Feeling Everything's Gonna Be Alright",
     [P("Chorus", "I've got a feeling everything's gonna be alright\n(Everything, everything's gonna be alright)", "Be alright\nIt's alright",
        notes=["The line in brackets: Response", "Only in one of your copies"])], None,
     changes=["The response (in brackets) put on its own line; the first slide, typed again, written once; \"its\" given its apostrophe."],
     check=["Your copies have only these lines. Is the rest of the song missing?"])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "I've Got Too Many Reasons to Thank the Lord",
     [P("Chorus", "I've got too many reasons\nTo thank the Lord in this year", "I've got so many reasons\nTo thank the Lord in this year",
        notes=["", "Sung 2 times"])], None,
     changes=["The second slide, typed twice, written once with \"Sung 2 times\" in the notes."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "I've Never Seen Any God Like You",
     [P("Chorus", "I've never seen any God like You\nI've never seen any Chineke like You"),
      P("Verse 1", "Ohubedi mo onye hurugi cha cha\nAhubedim Chineke dikwaka gi", "Onye n'eme ihe asusemeleme\nOkwagi n'gewa asisagalaga",
        "Ebube dike, ebube dike\nEbube dike oje na mmo", "Agwu na ta mmadu gbara oso",
        "You are the iroko tree that grows on a stony ground\nWho can challenge Your power", "Ebube, who can challenge Your glory")], None,
     changes=["Your copy's one line per slide made two lines per slide; \"Ive\" given its apostrophe; \"stonny\" put right as \"stony\" (in added_words).",
              "A line typed \"Ihe *****\" left out: its words are missing."],
     check=["A line of your copy is typed \"Ihe *****\" (before \"Agwu na ta mmadu gbara oso\"): please supply the missing words.",
            "The part names (Chorus, Verse 1) are my reading of your copy, which had one part. Your copy shows no order."],
     added=["stony"])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "Je Gwa Ha (Go and Tell Them)",
     [P("Chorus", "Je gwa ha\n(Go and tell them)", "Ndi na esi agu go\n(Those who doubt)", "Gwa ha si\n(Tell them that)",
        "Ehe iru bama emela\n(Something significant has happened)")], None,
     changes=["Your copy's part names were the English meanings, which are already on the slides: one part, Chorus."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "Jehova You Are the Most High",
     [P("Chorus", "Jehova You are the most high\nJehova You are the most high God")], None,
     changes=["\"GOd\" put right; \"You\" with a capital for the Lord. The church's spelling \"Jehova\" kept."],
     check=["Your copy has only these two lines. Is the rest of the song missing?"])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "Jehovah Anam Mkpo Kiet Ano Mi (The Lord Has Done Great Things for Me)",
     [P("Chorus", "Jehovah anam mkpo kiet ano mi oo\n(The Lord has done great things for me)", "Udia ndia de ato ke eye\n(My daily bread comes from Him)",
        "Afong nsinede ato ke eye\n(The clothes I wear He provides them)", "Eye ama wana ekong ibot mi akong akan me asua\n(And He has lifted me above my enemies)",
        "Nkong kong kong kong\nNkong kong Abasi Ibom (Great great God, great great God)")], None,
     changes=["The English meaning of the first line was a part name in your copy: put under it like the others; one part, Chorus.",
              "\"Him\"/\"He\" with capitals for the Lord; hidden direction marks taken out."],
     check=[])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "Jehovah Eh Eh",
     [P("Chorus", "Jehovah eh eh\nJehovah ah ah", "Jehovah eh eh eh eh\nJehovah ah ah"),
      P("Verse 1", "Jehovah reigns\nHe reigns", "You are lifted up above other gods\nYou're lifted up above other gods", "Jehovah",
        notes=["Sung 2 times"])], None,
     changes=["\"Jehovah reigns, He reigns\", typed twice, written once with \"Sung 2 times\" in the notes; the trailing dots taken out; \"other gods\" in small letters.",
              "The last slide \"Jehovah\" is only in one copy."],
     check=["The part names (Chorus, Verse 1) are my reading of your copies, which had one part. One copy has only the first two slides."])

# the merged, postponed and left-out songs leave this batch
for k in sorted(MERGED + POSTPONED + list(LEFT), reverse=True):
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
json.dump(B, open(os.path.join(HERE, "batch-16.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-16-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (1 merged, 6 postponed to the next run, 1 waiting for the user)")
