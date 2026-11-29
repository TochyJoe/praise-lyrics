"""The hand corrections for batch 19, applied on top of draft.py's automatic draft (python draft.py 19 --size 12).
POSTPONED songs leave the batch and their files are NOT added to done_files, so the next draft picks them up first.
Run: python patch_batch19.py  -> reads the saved draft batch-19-draft.json and rewrites batch-19.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-19-draft.json"), encoding="utf-8"))
assert len(B) == 12 and B[0]["from"] == ["Jesus omeka nnaya.pro"], "batch-19-draft.json is not the expected draft"
assert B[11]["from"] == ["Kabi-o osi o.pro", "Kabio Osi O.pro"]
POSTPONED = [0]   # "Jesus omeka nnaya": a long copy (48 slides, many repeats), left for the next run


def P(name, *slides, notes=None):
    p = {"name": name, "slides": list(slides)}
    if notes:
        p["notes"] = notes + [""] * (len(slides) - len(notes))   # one note per slide
    return p


def song(k, title=None, parts=None, order="keep", details=None, changes=None, check=None, added=None):
    s = B[k]
    if title:
        s["title"] = title
    if parts is not None:
        s["parts"] = parts
    if order != "keep":
        s["order"] = order
    if details:
        s["details"] = details
    if changes is not None:
        s["changes"] = ([f"{len(s['from'])} copies made into one."] if len(s["from"]) > 1 else []) + changes
    if check is not None:
        s["check"] = check
    if added:
        s["added_words"] = added
    return s


song(1, "Jesus Shall Reign Forevermore",
     [P("Chorus", "Jesus shall reign forevermore\nHe shall reign forevermore")], None,
     changes=["The two copies made one slide; \"forevermore\" as one word, as in both copies once."],
     check=["Your copies have only these two lines. Is the rest of the song missing?"])

song(2, "Jesus, the Owner of My Life",
     [P("Chorus", "Jesus, the owner of my life\nWith You all things are made possible", "Oh, Jesus anya na ele uwa",
        "If You do nothing else for me\nYou have done enough, oh", "Ome mma, ome mma\nOmere mu mma", "Jesus, omeworo mu mma, eh",
        "Jesus, You are good\nYou have done it all")], None,
     changes=["The lines regrouped so each slide ends at the end of a phrase."],
     check=["Your copy has only these lines and no English meanings for the Igbo. Is the rest of the song missing?"])

song(3, "Jesus the Son of God",
     [P("Chorus", "Jesus the Son of God\nI believe in You, I believe in You"),
      P("Verse 1", "In my darkest time\nYou became my light", "With Your healing arms\nYou redeemed my sight"),
      P("Tag", "You redeemed my sight\nYou redeemed my sight"),
      P("Bridge", "I believe You Jesus\nI believe yes Lord, I believe yes Lord", "I believe You are the Son of God",
        "I believe You Saviour\nI believe yes Lord, I believe yes Lord", notes=["", "", "Then \"I believe You are the Son of God\" again"])],
     ["Chorus", "Chorus", "Verse 1", "Verse 1", "Chorus", "Chorus", "Verse 1", "Verse 1", "Tag", "Bridge", "Chorus"],
     changes=["Your copy typed every part out (the chorus 5 times, the verse 4 times): each part written once, and the sung order saved as the song order.",
              "\"Son\" and \"Your\" with capitals for the Lord; trailing dots taken out."],
     check=["The part names (Chorus, Verse 1, Tag, Bridge) are my reading of your copy, which had one part."])

song(4, "Jesus, You Are a Wonder",
     [P("Chorus", "Jesus, You are a wonder\nJesus, You are a wonder", "Jesus, You are a wonder\nYou're a wonder to my soul",
        "Glory hallelujah\nGlory hallelujah", "Glory hallelujah\nYou're a wonder to my soul")], None,
     changes=["\"You\" with a capital for the Lord; the full stop taken out."], check=[])

song(5, "Jesus, You Are So Good",
     [P("Chorus", "Jesus, You are so good\nJesus, You are so good", "What no man can do, You have done for me\nWhat no man can do, You have done for me",
        notes=["", "Sung 2 times"])], None,
     changes=["\"(x2)\" taken off the slide and the line written out twice; the line typed 4 times put on one slide sung twice; full stops taken out.",
              "Title without \"(x2)\"."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

song(6, "Jesus You Are Worthy",
     [P("Chorus", "Jesus You are worthy\nSaviour Thou art worthy", "(Thou alone art worthy to be praised)"),
      P("Verse 1", "Chukwu o, iyufuluni o\n(Savior, You are worthy)", "Iyufuluni o nya inayejegele\n(You alone are worthy of praise)",
        "Iyufulunio nya ina jamma\n(You alone are worthy of honor)", "Kene nu Jesu o (Give Jesus thanks)\nKene numeya ya o (Give Him thanks)"),
      P("Bridge", "Lift up Jesus (higher, higher)\nLift Him up, He alone is worthy", "Lift Jesus higher, lift Him up\nKeep praising Him, don't stop",
        "He alone is worthy, keep praising Jesus\nBless the Lord O my soul", "All that is within me, praise His holy name\nKene numeya ya o (Give Him thanks)")],
     ["Chorus", "Verse 1", "Chorus", "Verse 1", "Bridge"],
     changes=["Your copy's empty \"Repeat\" part became the song order (the first two parts twice); a stray \"(\" and trailing dots taken out.",
              "Title from the first line (the file name had lost its \"J\"); \"Him\" and \"His\" with capitals for the Lord."],
     check=["The part names (Chorus, Verse 1, Bridge) are my reading of your copy. Tell me if \"Repeat\" meant something else."])

song(7, "Joy Overflows in My Heart",
     [P("Chorus", "Joy overflows in my heart\nSing a new song to the Lord", "I will praise Your name\nI will worship You",
        "Glory, hallelujah\nSing a new song to the Lord", "Wetin I go give to You?\n(My praise)")], None,
     changes=["Each long line split in two at the comma; \"You\" with a capital for the Lord; the full stop taken out."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

song(8, "Judah, Judah, Judah, Eh",
     [P("Chorus", "Judah, Judah, Judah, eh\nJudah, Judah, Judah, eh\nJudah, Judah, Judah, eh", notes=["Your copy: (Repeat)"]),
      P("Verse 1", "I won't have to fight\nI won't lift a sword", "The battle formation\nIs the mystery of praise",
        "I go with my Judah\nI will never look back", "The battle is the Lord's\nThe victory is mine"),
      P("Bridge", "I will stand still and know\nThe salvation of the Lord", "I go with my Judah\nI will never look back",
        "The battle is the Lord's\nThe victory is mine", notes=["", "", "Your copy: (Repeat)"]),
      P("Outro", "The battle is the Lord's, the victory is mine")],
     ["Chorus", "Verse 1", "Chorus", "Verse 1", "Bridge", "Chorus", "Outro"],
     changes=["Your copy's \"From the Top\" part became the song order (Chorus and Verse 1 again before the Bridge); \"(Repeat)\" moved to the notes.",
              "The last line lost the \"'s\" of \"Lord's\" after its apostrophe: put back from the same copy's other lines; a lone \"Oh\" slide left out."],
     check=["The part names (Chorus, Verse 1, Bridge, Outro) are my reading of your copy."])

song(9, "Ka Anyi Si Ya Mma Mma (Let Us Give Him the Praise)",
     [P("Chorus", "Ka anyi si ya mma mma (Let us give Him the praise)\nMma mma (Praise Him)", "Mma mma (Praise Him)\nMma mma (Praise Him)",
        "Mma mma imela (Giving Him all the praise)\nKa anyi si ya mma mma (Let us give Him the praise)", "Mma mma\nImela",
        "Si ya mma mma (Give Him the praise)\nMma mma (Praise Him)", notes=["", "Sung 2 times"])], None,
     changes=["The two copies made one; the \"Mma mma (Praise Him)\" slides typed many times written once with a note; normal capitals (\"IMELA\").",
              "\"Him\" with a capital for the Lord."],
     check=["One copy spells it \"Siya mma mma\", the other \"Si ya mma mma\". I used \"Si ya\"."])

song(10, "Ka Ha Mara N'etiti Mba Nile (Let Them Know in Every Nation)",
     [P("Chorus", "Ka ha mara n'etiti mba nile\n(Let them know in every nation)", "Jehova bu Eze\n(Jehovah is King)", "Jehova bu Eze oha",
        notes=["Sung 2 times", "Sung 2 times"])], None,
     changes=["The two copies made one; normal capitals; a missing \")\" added."],
     check=["One copy sings the first line the second time as \"Ka ha mara na etiti mba nile\", and only one copy has \"Jehova bu Eze oha\"."])

song(11, "Kabio Osi O",
     [P("Chorus", "Kabio osi o\nYou are the God of heaven and the earth", "Kabio osi o\nKabio osi, Kabio osi o")], None,
     changes=["The two copies made one; one line per slide made two; \"GOd\" put right; normal capitals."],
     check=["The copies spell it \"Kabi-o osi o\" and \"Kabio osi o\". I used \"Kabio\". Your copies have only these lines."])

for k in sorted(POSTPONED, reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("’", "'").replace("⁠", "").replace("‎", "")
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
json.dump(B, open(os.path.join(HERE, "batch-19.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs (1 postponed to the next run)")
