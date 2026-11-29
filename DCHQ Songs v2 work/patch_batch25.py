"""The hand corrections for batch 25, applied on top of draft.py's automatic draft (python draft.py 25 --size 11).
MERGED songs leave the batch (their files join the song they merged into).
Run: python patch_batch25.py  -> reads the saved draft batch-25-draft.json and rewrites batch-25.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-25-draft.json"), encoding="utf-8"))
assert len(B) == 11 and B[0]["from"] == ["O Holy Night 1.pro"], "batch-25-draft.json is not the expected draft"
assert B[2]["from"] == ["O Lord my God 1.pro", "O Lord my God.pro"] and B[10]["from"] == ["Obim jawa Jehovah mma.pro"]
assert B[7]["from"] == ["obata obie okwu m.pro"] and B[8]["from"] == ["Obata obie okwu m 1.pro"]
MERGED = [0, 3, 7, 8]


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

# 1 (+0) ------------------------------------------------------------------------------------------------------
song(1, "O Holy Night",
     [P("Verse 1", "O holy night, the stars are brightly shining\nIt is the night of the dear Savior's birth",
        "Long lay the world in sin and error pining\nTill He appeared and the soul felt its worth",
        "A thrill of hope, the weary world rejoices\nFor yonder breaks a new and glorious morn!"),
      P("Chorus", "Fall on your knees!\nO hear the angel voices!", "O night divine!\nO night when Christ was born!",
        "O night divine!\nO night, O night divine!"),
      P("Verse 2", "Led by the light of faith serenely beaming\nWith glowing hearts by His cradle we stand",
        "So led by light of a star sweetly gleaming\nThere came the wise men from Orient land",
        "The King of kings lay thus in lowly manger\nIn all our trials born to be our friend",
        "He knows our need, to our weakness is no stranger"),
      P("Chorus 2", "Behold your King, before Him lowly bend!\nBehold your King, before Him lowly bend!"),
      P("Verse 3", "Truly He taught us to love one another\nHis law is love and His gospel is peace",
        "Chains shall He break, for the slave is our brother\nAnd in His name all oppression shall cease",
        "Sweet hymns of joy in grateful chorus raise we\nLet all within us praise His holy name"),
      P("Chorus 3", "Christ is the Lord! O praise His name forever!\nHis pow'r and glory evermore proclaim!",
        "His pow'r and glory evermore proclaim!")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus 2", "Verse 3", "Chorus 3"],
     details={"author": "Placide Cappeau (English words: John Sullivan Dwight)", "year": "1847"},
     merge=[0],
     changes=["Made from \"O holy night, the stars are br\", which has all three verses; words checked on hymnary.org and they match "
              "(\"the dear Savior's birth\", \"its worth\", \"A thrill of hope\", \"yonder breaks\", \"There came the wise men\").",
              "The other copy (\"O Holy Night 1\", verse 1 only, sung twice) has typing slips (\"brinks\", \"it's worth\") and \"Verse 1\" "
              "typed onto its slides: not used.",
              "Each verse's ending is its own part (Chorus, Chorus 2, Chorus 3), as the carol is sung; the stray \"3\" and semicolons at "
              "line ends taken out.",
              "Writer and translator from hymnary.org (Placide Cappeau, 1847; English by John Sullivan Dwight)."],
     check=["The copy \"O Holy Night 1\" sings verse 1 and its chorus twice. The song order here goes through the three verses once: "
            "the operator can go back to Verse 1 if it is sung again."])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "How Great Thou Art (O Lord My God)",
     [P("Verse 1", "O Lord my God, when I in awesome wonder\nConsider all the works Thy hands have made",
        "I see the stars, I hear the rolling thunder\nThy pow'r throughout the universe displayed!"),
      P("Chorus", "Then sings my soul, my Savior God, to Thee\nHow great Thou art, how great Thou art!", notes=["Sung 2 times"]),
      P("Verse 2", "When thru the woods and forest glades I wander\nAnd hear the birds sing sweetly in the trees",
        "When I look down from lofty mountain grandeur\nAnd hear the brook and feel the gentle breeze"),
      P("Verse 3", "And when I think that God, His Son not sparing\nSent Him to die, I scarce can take it in",
        "That on the cross, my burden gladly bearing\nHe bled and died to take away my sin!"),
      P("Verse 4", "When Christ shall come with shout of acclamation\nAnd take me home, what joy shall fill my heart!",
        "Then I shall bow in humble adoration\nAnd there proclaim, my God, how great Thou art!")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus"],
     details={"author": "Stuart K. Hine", "year": "1949", "number": "14181"},
     changes=["Your copies split every line in two (\"O Lord my God / When I in awesome wonder\"): each sung line put back on one "
              "line, two to a slide; the chorus, typed twice each time, written once with \"Sung 2 times\" in the notes, and the "
              "sung order saved as the song order.",
              "The dash after \"I scarce can take it in\" and commas and semicolons at line ends taken out.",
              "Title, writer and CCLI number from hymnary.org (\"How Great Thou Art\", Stuart K. Hine, 1949, CCLI 14181); the church's "
              "first line in brackets."],
     check=[])

# 4 (+3) ------------------------------------------------------------------------------------------------------
song(4, "Oba Ni O (Egbega O)",
     [P("Chorus", "Oba ni o, Oba ni o, Oba ni o\nOba ni", "Egbega o, Egbega o, Egbega o\nEgbega")],
     None,
     merge=[3],
     changes=["\"OBA NI O (3X)\" is a shorter typing of this song (\"(3X)\" for the three times): made one, with the words written out."],
     check=["Your copies have no English meanings. Please give them if they should be on the screens.", ONLY])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Oba T'o J'oba Lo",
     changes=[],
     check=["Your copy has no English meaning for \"Oba t'o J'oba lo\" and \"Olori Aiye J'oba lo\". Please give it if it should be on "
            "the screens.", ONLY])

# 6 (+7, 8) ---------------------------------------------------------------------------------------------------
song(6, "Obata Obie Okwu (When God Arrives, Prayers Are Answered)",
     [P("Chorus", "Obata obie okwu\n(When God arrives, prayers are answered)", "Obata obuo agha\n(When God arrives, He fights my battles)",
        "Obatara be nwanyi aga, anu akwa nwa\n(When He visits a barren woman, a baby's cry is heard)",
        "Obata ihe adi mma\n(When He arrives, things become good)", "Okechi na-eme mma\n(The Great God who does wonders)",
        "Akpolie Chukwu ebube, ihe ebube eme\n(When you call the God of miracles, miracles happen)"),
      P("Verse 1", "Eze abata\n(The King has come)", "Obatara na ndum, ihe ebube eme\n(He entered my life and wonders happened)",
        "Okechi abata ogbo\n(The Great God has arrived)", "Akpolie Chukwu ebube, ihe ebube eme\n(Call on Him and miracles happen)")],
     None,
     merge=[7, 8],
     changes=["The three \"Obata obie okwu\" copies are one song: made one, from the copy with the most lines and the English meanings "
              "on the slides.",
              "The old part names were the English meanings again (already on the slides): taken out. Named Chorus and Verse 1."],
     check=["Your copies differ: two sing \"Obata obie okwu m\" (with \"m\"), \"adi nma\" / \"na eme nma\" for \"adi mma\" / \"na-eme mma\", "
            "and one gives other meanings (\"When he arrives, my worries stop\", \"my battles end\"). I used the copy with the most lines. "
            "Which words do your singers use?",
            "One copy sings \"Eh eh Eze abata eh\" (twice) where this one has \"Eze abata\". Kept \"Eze abata\".",
            "The part names (Chorus, Verse 1) are my reading of your copy."])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "Obi Na Tom Uto (My Heart Is Glad)",
     [P("Chorus", "Obi na tom uto\n(My heart is glad)", "Jesus biara na mbala ezi bem taa\n(Jesus visited my home today)")],
     None,
     changes=["The old part name was the English meaning again (already on the slide): taken out."],
     check=[ONLY])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Obim Jawa Jehovah Mma (My Soul Praises the Lord)",
     [P("Chorus", "Obim jawa Jehovah mma\n(My soul praises the Lord)", "Obu nkwa m kwere Ya\n(It is the promise I made to Him)")],
     None,
     changes=["The old part name was the English meaning again (already on the slide): taken out."],
     check=[ONLY])

# the merged songs leave this batch
for k in sorted(MERGED, reverse=True):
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
json.dump(B, open(os.path.join(HERE, "batch-25.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs (4 merged into others)")
