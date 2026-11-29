"""The hand corrections for batch 18, applied on top of draft.py's automatic draft (python draft.py 18 --size 15).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch18.py  -> reads the saved draft batch-18-draft.json and rewrites batch-18.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-18-draft.json"), encoding="utf-8"))
assert len(B) == 15 and B[0]["from"] == ["Jesu christi nwa David, the so.pro"], "batch-18-draft.json is not the expected draft"
assert B[14]["from"] == ["Jesus Lover of my soul.pro"] and B[10]["from"] == ["Jesus iyeh x3.pro"]
MERGED = [2, 4, 6, 9, 10]
LEFT = {0: "a fuller copy of \"Jesu Christi, Nwa David (Jesus Christ, Son of David)\" (batch 17), not copied twice; waiting for the "
           "user to say whether to rebuild the batch-17 song from it (REVIEW.md, batch 18)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"Jesu christi nwa David, the son of God\" is a fuller copy of \"Jesu Christi, Nwa David (Jesus Christ, Son of David)\" (made in "
          "batch 17 from a shorter copy that has the English meanings). This copy has more lines (\"Agbabaram n'ime Jesus...\", \"I dey shine "
          "in the morning...\", the \"Ayo oh oh\" response) but no meanings. I did not make it twice and did not replace the batch-17 file. "
          "Tell me if I should rebuild the batch-17 song with these extra lines (it would replace that file, keeping its place in the library)."]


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


# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Jesu, Iwo L'oni Ogo O",
     [P("Chorus", "Jesu, iwo l'oni ogo o\nHallelujah, hallelujah", "Awon angeli ti n k'orin (hallelujah)\nAwon angeli ti n k'orin (hosanna)",
        notes=["Sung 2 times", "Sung 2 times"])], None,
     changes=["Each copy had one of the two slides typed twice: each written once, with \"Sung 2 times\" in the notes; a missing \")\" added."],
     check=["Your copies have only these two slides. Is the rest of the song missing?"])

# 3 (+2, 4) ---------------------------------------------------------------------------------------------------
song(3, "Jesu Oh, Jesu (Oloruko Aperire)",
     [P("Chorus", "Jesu oh, Jesu\nJesu oh, Jesu", "Oloruko aperire, Jesu oh\n(The One whose name opens the way, Jesus oh)")], None,
     merge=[2, 4],
     changes=["Six copies of the one song (typed \"Jesu o\", \"Jesu oh\", \"Jesu ooo\") made into one; the spelling \"Jesu oh\" as in three of them.",
              "Empty slides and part names that repeat the meaning left out."],
     check=["Two copies give the meaning of \"Oloruko aperire\" as \"The One whose name opens the way\", one as \"The One whose name brings goodness\". I used the first.",
            "Your copies have only these lines. Is the rest of the song missing?"])

# 5 (+6) ------------------------------------------------------------------------------------------------------
song(5, "Jesu Yi O (This Jesus)",
     [P("Chorus", "Jesu yi o\n(This Jesus)", "Iwo lo logo mimo", "Iwo lo logo didan\n(You are the shining glory)", "Iwo lo logo julo\n(You are the most glorious)",
        notes=["", "", "Sung 2 times"])], None,
     merge=[6],
     changes=["The two copies made one; the meaning \"(This Jesus)\" was a part name: put under the first line; each Yoruba line with its meaning on one slide."],
     check=["\"Iwo lo logo mimo\" is only in one copy, with no English meaning. Please give its meaning if it should be on the screens."])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "Jesus I Love You",
     [P("Chorus", "Jesus I love You\nJesus I love You", "Jesus, You're holy, You're beautiful\nNo one dare comes close",
        "No God can have Your throne\nI say You are holy, You are beautiful")], None,
     changes=["One line per slide made two lines per slide; \"You\" with a capital for the Lord."],
     check=["\"No one dare comes close\": kept as typed. Tell me if it should be \"No one dares come close\"."])

# 8 (+9, 10) --------------------------------------------------------------------------------------------------
song(8, "Jesus Iye",
     [P("Verse 1", "Jesus Iye\nYou have done it again", "Jesus Iye\nIn Your special way", "What was impossible\nYou made possible\nJesus Iye"),
      P("Chorus", "Jesus Iye, Jesus Iye, Jesus Iye\nYou have done it for me", "What no man can do\nJesus Iye", notes=["Sung 2 times"])], None,
     merge=[9, 10],
     changes=["Three copies (\"Jesus Iye\", \"Jesus Iye 1\", \"Jesus iyeh x3\") made into one: the first gives Verse 1, the second the Chorus (typed twice).",
              "\"Jesus iyeh... Jesus iyeh!\" (the third copy) is the same words with the dots taken off."],
     check=["I made the three \"Jesus Iye\" copies one song (Verse 1 from one copy, Chorus from another). Tell me if they are different songs.",
            "The spelling \"Iye\" (two copies) used; one copy has \"Iyeh\"."])

# 11 ----------------------------------------------------------------------------------------------------------
JJ = "Jesus, Jesus, I love calling Your name\nJesus, Jesus, everyday Your name is the same"
song(11, "Jesus, Jesus, I Love Calling Your Name",
     [P("Chorus", JJ),
      P("Verse 1", "When the troubles surround me\nAnd I didn't have to despair", "Lord, You told me that You'd be right there\nSeems like all my problems, they have just begun",
        "But I'm not gonna worry about it no more\nYou've already won"),
      P("Verse 2", "I remember the time when I felt so all alone\nWhen I needed You, Jesus, all I had to do was call",
        "I called You in the morning\nI called You late at night", "But when I went on my knees and called You, Lord\nYou made everything alright")],
     ["Chorus", "Verse 1", "Chorus", "Verse 2", "Chorus"],
     changes=["Your copy's one part named by the lyrics; the chorus, typed 3 times, written once and the sung order saved as the song order.",
              "A long line split in two at the comma."],
     check=["No writer could be confirmed online, so the title is the first line."])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Jesus, Jesus, It Is with Much Pleasure",
     [P("Chorus", "Jesus, Jesus, it is with much pleasure\nThat I praise Your name")], ["Chorus", "Chorus"],
     changes=["The slide, typed twice, written once and sung twice by the song order; \"Your\" with a capital for the Lord."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Jesus, Keep Me Near the Cross",
     [P("Verse 1", "Jesus, keep me near the cross\nThere a precious fountain", "Free to all, a healing stream\nFlows from Calv'ry's mountain"),
      P("Chorus", "In the cross, in the cross\nBe my glory ever", "Till my raptured soul shall find\nRest beyond the river"),
      P("Verse 2", "Near the cross, a trembling soul\nLove and mercy found me", "There the bright and morning star\nSheds its beams around me"),
      P("Verse 3", "Near the cross! O Lamb of God\nBring its scenes before me", "Help me walk from day to day\nWith its shadows o'er me"),
      P("Verse 4", "Near the cross I'll watch and wait\nHoping, trusting ever", "Till I reach the golden strand\nJust beyond the river")], None,
     details={"author": "Fanny Crosby", "year": "1869"},
     changes=["Checked word by word against hymnary.org; \"Refrain:\" taken off the slide (the refrain is the Chorus); dashes and punctuation at line ends taken out.",
              "Your copy types the refrain once and shows no order, so the operator jumps back to the Chorus after each verse."],
     check=["Hymnals differ on three words; your copy's words are kept: \"raptured soul\" (some hymnals: \"ransomed\"), \"Sheds its beams\" "
            "(hymnary.org: \"Shed His beams\"), \"With its shadows\" (hymnary.org: \"shadow\"). Tell me if your hymnbook has the others."])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "Jesus, Lover of My Soul",
     [P("Verse 1", "Jesus, lover of my soul\nJesus, I will never let You go", "You've taken me from the miry clay\nSet my feet upon the rock, and now I know"),
      P("Chorus", "I love You, I need You\nThough my world may fall, I'll never let You go", "My Saviour, my closest friend\nI will worship You until the very end"),
      P("Bridge", "Worship You my Lord\nTill the very end")], None,
     details={"author": "John Ezzy, Daniel Grul, Stephen McPherson", "artist": "Hillsong Worship", "year": "1992", "number": "1198817"},
     changes=["One line per slide made two phrases per slide; \"mirey\" put right as \"miry\" (in added_words).",
              "Writers, year and CCLI number from hymnary.org and PraiseCharts."],
     check=[],
     added=["miry"])

# the merged and left-out songs leave this batch
for k in sorted(MERGED + list(LEFT), reverse=True):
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
json.dump(B, open(os.path.join(HERE, "batch-18.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-18-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (5 merged into others, 1 waiting for the user)")
