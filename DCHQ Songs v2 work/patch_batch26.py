"""The hand corrections for batch 26, applied on top of draft.py's automatic draft (python draft.py 26 --size 14).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch26.py  -> reads the saved draft batch-26-draft.json and rewrites batch-26.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-26-draft.json"), encoding="utf-8"))
assert len(B) == 14 and B[0]["from"][1] == "Obrigado xikwembu xa Matimba,.pro", "batch-26-draft.json is not the expected draft"
assert B[7]["from"] == ["1014269210.pro"] and B[13]["from"] == ["Ogoziwom o.pro"] and B[10]["from"] == ["Ogadika oluebube..pro"]
MERGED = [2]
LEFT = {7: "an offering slide (the church's bank account details), not a song",
        8: "a copy of \"Oga Di Ka Olu Ebube\" (batch 3) with a chorus the batch-3 song does not have (\"Mgbe nwayi n'amughi nwa "
           "chere...\"); not copied twice; waiting for the user (REVIEW.md, batch 26)",
        10: "a copy of \"Oga Di Ka Olu Ebube\" (batch 3) with English meanings on its slides; not copied twice; waiting for the "
            "user (REVIEW.md, batch 26)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["The file \"1014269210\" is an offering slide with the church's bank account details, not a song, so it is not in "
          "DCHQ Songs v2. It is still in the old library.",
          "\"Ogadi ka Olu Ebube\" and \"Ogadika oluebube.\" are copies of \"Oga Di Ka Olu Ebube\" (made in batch 3 from a fuller copy, "
          "18 slides, no English meanings). \"Ogadika oluebube.\" has English meanings for many of its lines, and \"Ogadi ka Olu Ebube\" "
          "has a chorus the batch-3 song does not have (\"Mgbe nwayi n'amughi nwa chere, Na chi ya aforola ya n'anyanwu\"). I did not "
          "make the song twice and did not replace the batch-3 file. Tell me if I should rebuild the batch-3 song with these "
          "meanings and this chorus (it would replace that file, keeping its place in the library)."]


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

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "Obrigado Xikwembu Xa Matimba (Thank You Almighty God)",
     [P("Chorus", "Obrigado xikwembu xa Matimba, obrigado\nThank you Almighty God, thank you",
        notes=["Sung 4 times. Portuguese and Tsonga"])],
     None,
     changes=["Your copies typed the slide 4 times: written once with \"Sung 4 times\" in the notes; \"(Portuguese and Tsonga)\" moved "
              "off the slide into the notes."],
     check=[ONLY])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Obu Gini Ko Mere Mo (What Has He Done for Me)",
     [P("Chorus", "Obu gini ko mere mo (What has He done for me?)\nIheoma (Good things)", notes=["Sung 2 times"]),
      P("Verse 1", "Obu gini k'omeremo\n(What has He done for me?)", "Nwe keta alaeze ke nna\nDo bere no onu zo", "Iheoma (Good things)")],
     None,
     changes=["The first slide, typed twice, written once with \"Sung 2 times\" in the notes; named Chorus and Verse 1; extra "
              "spaces in the brackets taken out; \"He\" with a capital for the Lord."],
     check=["Your copy spells it \"Obu gini ko mere mo\" and \"Obu gini k'omeremo\". Kept both as typed. Which is right?",
            "\"Nwe keta alaeze ke nna, do bere no onu zo\" has no English meaning. Please give it if it should be on the screens."])

# 3 (+2) ------------------------------------------------------------------------------------------------------
song(3, "Ode Ode, Oba Lade Ewura De (He's Here)",
     [P("Chorus", "Ode ode\nOba lade ewura de", "O de, o de\nOmo Alade Wura de", "He's here, He's here\nThe Prince with the crown of gold is here",
        notes=["Meaning (other copy): He's here, the King is here"])],
     None,
     merge=[2],
     changes=["\"Ode 2x (he's here)\" is a one-slide typing of this song: made one; its meanings in the notes.",
              "A line split across two lines (\"Ode ode oba / lade ewura de\") put back as \"Ode ode / Oba lade ewura de\"."],
     check=["Your copy has no English meaning for \"Omo Alade Wura de\" other than the slide \"The Prince with the crown of gold is "
            "here\". Kept as typed.", ONLY])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "Oderi Jesu Van Vwere (The Name of Jesus Has Sweetness)",
     changes=["Extra spaces in the brackets taken out."],
     check=["Your copy spells \"E dey se\", \"Ede se\" and \"Eh dey seh\". Kept as typed. Which is right?", ONLY])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Odi Ka Onye Ozo",
     changes=[],
     check=["Your copy writes \"Odi ka onye ozo\", \"Odika onye ozo\" and \"Odika onyeozo\", and \"Na ni Jesus\" / \"Nani Jesus\". Kept "
            "as typed. Which spelling is right?",
            "Your copy has no English meanings. Please give them if they should be on the screens.", ONLY])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "Odogwu N'agha Dike N'agha (Mighty Man in Battle)",
     [P("Chorus", "Odogwu n'agha dike n'agha\nEze Jesus", "Odogwu n'agha dike n'agha\nOnye neme n'ma"),
      P("Chorus 2", "Mighty man in battle\nKing Jesus", "Mighty man in battle\nAlways doing good")],
     ["Chorus", "Chorus", "Chorus 2"],
     changes=["\"Mighty man in battle\" is the English of this song: made one song. The Igbo chorus, typed twice, written once and "
              "the order saved (Igbo twice, then English, as in the fullest copy)."],
     check=["Your copies end the second Igbo time with \"Odogwu n'agha dike n'agha\" alone (no \"Eze Jesus\"). The full slide is used "
            "both times.", ONLY])

# 8 (+10) -----------------------------------------------------------------------------------------------------
song(8, "Oga Di Ka Olu Ebube",
     [P("Chorus", "Oga di ka olu ebube\nOga di ka olu ebube", "Mgbe nwayi n'amughi nwa chere\nNa chi ya aforola ya n'anyanwu",
        "Oga di ka olu ebube\nOga di ka olu ebube, chi anyi dindo"),
      P("Verse 1", "Amara m n'oga di ka olu ebube\n(I know it will be greater than a miraculous work)",
        "Mgbe Ezi Chukwu ga enye anyi ihe ruru anyi\n(When the true God will give us what we deserve)",
        "A ma wom na, o ga di ka olu ebube\n(I know that it will be like a wonder, a miracle)",
        "Anyi ekwere wo na oge Chukwu ka nma\n(We believe that God's time is the best)",
        "Anyi gbasia niga niga uche Chukwu g'eme\n(No matter how much we run around, God's will must be done)",
        "Oge Chukwu ruo, akwa mgbochi ekewa\n(When God's time reaches, the veil will be torn)",
        "A ma won na, o ga di ka olu ebube\n(I know it will be like a glorious work)",
        notes=["", "Meaning also: our due, reward"])],
     None,
     merge=[10],
     changes=["\"Ogadika oluebube\" (with English meanings) has the verse of this song: made one song, the chorus from \"Ogadi ka Olu "
              "Ebube\" and the verse from the other copy.",
              "\"(our due/reward)\" and the \"/\" in \"wonder/miracle\" moved to the notes or written with a comma; normal capitals in "
              "the Igbo lines (\"olu ebube\", \"oge Chukwu\", \"uche Chukwu\")."],
     check=["I made \"Ogadi ka Olu Ebube\" (chorus, no meanings) and \"Ogadika oluebube\" (verse, with meanings) one song. Tell me if they "
            "are different songs.",
            "The verse spells it \"A ma wom na\" once and \"a ma won na\" once. Kept as typed. Which is right?"])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "Oga O, Otobi",
     changes=[],
     check=["Your copy has no English meanings. Please give them if they should be on the screens.", ONLY])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Oghene Woma (God Is Good)",
     [P("Chorus", "Oghene woma (God is good)\nOghene woma (God is good)")],
     None,
     changes=["Extra spaces in the brackets taken out."],
     check=["Your copy has only this one slide. Is the rest of the song missing?"])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Ogo Ogo, Hallelujah (We Won't Stop Praising You)",
     [P("Chorus", "Ogo, ogo, hallelujah\nTo the Lamb, to the Lamb",
        notes=["Sung many times: your fullest copy says 18 times at the start, 4 times at the end"]),
      P("Verse 1", "We won't stop praising You\nWe won't stop loving You", "Forever and ever\nForever and ever",
        notes=["Sung 8 times the first time, 6 times the second time"]),
      P("Verse 2", "I won't stop praising You\nI won't stop loving You", "Forever and ever\nForever and ever", notes=["Sung 4 times"])],
     ["Chorus", "Verse 1", "Verse 2", "Verse 1", "Chorus"],
     changes=["The three copies are one song: made one. The repeat counts that were part names (\"Repeat 18 times\"...) are in the notes; "
              "the sung order of the fullest copy saved as the song order.",
              "\"You\" with a capital for the Lord; empty slides taken out."],
     check=["The fullest copy has a \"I won't stop praising You\" part between two \"We won't stop\" parts; the other copies only sing "
            "\"We\". Kept as the fullest copy."])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Ogoziwom O (He Has Blessed Me)",
     [P("Chorus", "Ogoziwom o\n(He has blessed me)")],
     None,
     changes=[],
     check=["Your copy has only this one slide. Is the rest of the song missing?"])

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
json.dump(B, open(os.path.join(HERE, "batch-26.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-26-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (1 merged into another, 1 not a song, 2 copies of a batch-3 song waiting for the user)")
