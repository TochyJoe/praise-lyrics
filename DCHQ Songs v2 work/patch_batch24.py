"""The hand corrections for batch 24, applied on top of draft.py's automatic draft (python draft.py 24 --size 16).
MERGED songs leave the batch (their files join the song they merged into). POSTPONED songs leave the batch and their
files are NOT added to done_files, so the next draft picks them up first.
Run: python patch_batch24.py  -> reads the saved draft batch-24-draft.json and rewrites batch-24.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-24-draft.json"), encoding="utf-8"))
assert len(B) == 16 and B[0]["from"] == ["Ndi muozi b’eligwe.pro"], "batch-24-draft.json is not the expected draft"
assert B[11]["from"] == ["O Holy Night 1.pro"] and B[13]["from"] == ["O Lord my God 1.pro", "O Lord my God.pro"]
assert B[15]["from"] == ["O that men would praise The Lo.pro"] and B[10]["from"] == ["O dara, oh Dara (He is Good).pro"]
MERGED = [0, 2, 3, 10]
LEFT = {7: "another copy of \"Now Unto the Lamb Upon the Throne\" (batch 5, made from six copies that already have all its lines), "
           "not copied twice"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"Now unto the Lamb upon the thr\" is another, shorter copy of \"Now Unto the Lamb Upon the Throne\" (made in batch 5). "
          "Its lines are all in the batch-5 song, so it is not copied twice."]
# O Holy Night (two copies, a public-domain carol to check on hymnary.org) and How Great Thou Art are left for the next run.
POSTPONED = [11, 12, 13]
DESERVING = ["You’re deserving x2.pro"]   # the "You're deserving" part of "No one can receive my worship", filed under Y


def P(name, *slides, notes=None):
    p = {"name": name, "slides": list(slides)}
    if notes:
        p["notes"] = notes + [""] * (len(slides) - len(notes))   # one note per slide
    return p


def song(k, title=None, parts=None, order="keep", details=None, changes=None, check=None, added=None, merge=(), extra=()):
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
    s["from"] = s["from"] + [f for f in extra if f not in s["from"]]
    if changes is not None:
        s["changes"] = ([f"{len(s['from'])} copies made into one."] if len(s["from"]) > 1 else []) + changes
    if check is not None:
        s["check"] = check
    if added:
        s["added_words"] = added
    return s


ONLY = "Your copy has only these lines. Is the rest of the song missing?"
NOWRITER = "No writer could be confirmed online, so the title is the first line."

# 1 (+0, 2, 3) ------------------------------------------------------------------------------------------------
song(1, "Ndi Muozi Bi N'igwe (Glory, Honor, Power)",
     [P("Verse 1", "Ndi mo ozi bi n'igwe, ha nasi Halleluyah\n(The angels in heaven sing Hallelujah)", "Ha nasi Halleluyah\n(They sing Hallelujah)",
        "Jehovah emeliwo, omeliwo\n(Jehovah has prevailed, He has prevailed)", "Omeliwo\nJehovah, omeliwo", notes=["", "", "Sung 2 times"]),
      P("Chorus", "Glory, honor, power\nTo the One who reigns forever, amen, amen", "Blessings and praises\nTo the Lamb of God forever, amen")],
     ["Verse 1", "Chorus", "Chorus", "Verse 1"],
     merge=[0, 2, 3],
     changes=["The four copies (\"Ndi muozi b'eligwe\", \"Ndi Muozi bi n'igwe ha na asi\" with \"Glory, honor, power\", and the two "
              "\"Ndimozi binigwe\") are one song: made one, from \"Ndi Muozi bi n'igwe ha na asi\", the copy with the English meanings "
              "on the slides.",
              "The chorus, typed twice, written once and the order saved as the song order (Igbo verse, chorus twice, Igbo verse, as "
              "in the LAPTOP copy).",
              "The LAPTOP copy (36 slides) goes on into a long live part: \"Why won't I shout Your praise\", \"Agunecheobodo\", lines "
              "sung in tongues and declarations (\"Every sickness we cast you out\"). Those are not in the new song (see the review)."],
     check=["Your four copies spell the Igbo differently (\"Ndi muozi b'eligwe\", \"Ndi Muozi bi n'igwe\", \"Ndi mo ozi bi n'igwe\", "
            "\"Ndimozi binigwe\"; \"emeliwo\" / \"meliwo\" / \"emeriwo\") and give different meanings (\"Jehovah has won\", \"has "
            "prevailed\", \"overcame\"). I used the copy with the meanings on the slides. Which spelling is right?",
            "The LAPTOP copy \"Ndimozi binigwe\" has a long live part after the song (\"Why won't I shout Your praise...\", lines sung in "
            "tongues, declarations). I left it out. Tell me if you want it as a Vamp (its words exactly as typed).",
            NOWRITER])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "No Gi De No Che Eze (Sit on the Throne, King)",
     [P("Chorus", "No gi de no che Eze\n(Sit on the throne, King)", "Chukwu nogide n'ofitiri gi\n(God sits on the throne because it suits You)")],
     None,
     changes=["The old part name was the English meaning again (already on the slide): taken out. The LAPTOP copy's third slide is "
              "the two Igbo lines again without meanings: left out."],
     check=[ONLY])

# 5 (+ "You're deserving x2") ---------------------------------------------------------------------------------
song(5, "No One Can Receive My Worship (You're Deserving)",
     [P("Verse 1", "No one can receive my worship\nYou alone", "Only You and You alone\nIn heaven there is no one like You",
        "Here on earth\nYou remain the same"),
      P("Chorus", "You're deserving\nYou're deserving", "Deserving of my praise\nDeserving of my worship"),
      P("Vamp", "Is He worthy? He's worthy\nIs He worthy? He's worthy", "Is Jesus worthy? He's worthy\nIs your God worthy? He's worthy",
        "W.O.R.T.H.Y. He is worthy")],
     None,
     extra=DESERVING,
     changes=["\"You're deserving x2\" (filed under Y) is this song's chorus: made one song with it, so the library has it once.",
              "Named Verse 1, Chorus and Vamp."],
     check=["The part names (Verse 1, Chorus, Vamp) are my reading of your copy, which had one part.", NOWRITER])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "Ebube Dike (God Nor They Fail)",
     [P("Verse 1", "Nothing wen nor go come and go away\nNothing wen nor go reign and fade away",
        "Jesus Your name is still the same till date\nYou nor they fail, You never fade away",
        "I call You Jehovah eh, Elohim Adonai\nBeginning and the end", "My covenant keeping\nGod nor they fail"),
      P("Chorus", "I call You Ebube dike\nJehovah Jireh Ebube dike", "Ahe eh Jehovah Ebube dike\nI call am Ebube dike",
        "Jehovah Jireh Ebube dike\nAhe eh Jehovah Ebube dike"),
      P("Verse 2", "Na You be Alpha and Omega\nYou say et a word and its stands oh",
        "Nobody fit challenge Your office\nNobody go challenge Your authority", notes=["Sung 2 times"]),
      P("Verse 3", "I call You Jehovah eh, Elohim Adonai\nBeginning and the end oh", "My covenant keeping\nGod nor they fail"),
      P("Chorus 2", "I call You Ebube dike\nJehovah Jireh Ebube dike", "Ahe eh Jehovah Ebube dike\nI call You osolobruqvwe",
        "Jehovah Jireh Ebube dike\nAhe eh Jehovah Ebube dike", "I call You omnipotent\nJehovah Jireh Ebube dike",
        "Ahe eh Jehovah Ebube dike\nI call You Ebube dike", "Jehovah Jireh Ebube dike\nAhe eh Jehovah Ebube dike"),
      P("Bridge", "Ebube odogun ebube dike naga\nEbube odogun ebube dike naga", notes=["Sung 2 times"])],
     ["Verse 1", "Chorus", "Verse 2", "Verse 3", "Chorus 2", "Bridge"],
     added=["omnipotent"],
     changes=["The old file name \"Ebube Dike (God Nor They Fail)\" kept as the title; the parts as in your copy (Verse 3 is the end of "
              "Verse 1 again with \"oh\"; the second chorus is longer, so it is Chorus 2).",
              "Verse 2 and the Bridge, typed twice, written once with \"Sung 2 times\" in the notes.",
              "\"ominipotent\" (a typing slip) written \"omnipotent\"; \"You\" and \"Your\" with capitals for the Lord; \"Jehovah Jireh\", "
              "\"Elohim Adonai\", \"Alpha and Omega\" with capitals."],
     check=["\"You say et a word and its stands oh\" kept as typed. Is it \"You say a word and it stands oh\"?",
            "\"I call You osolobruqvwe\" kept as typed. Please confirm the spelling.",
            "No writer could be confirmed online."])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "Now Unto the Lamb Upon the Throne",
     [P("Chorus", "Now unto the Lamb upon the throne\nNow unto the Lamb upon the throne", "We raise a sound\nWe raise a sound",
        "For He is God and God alone\nFor every nation and tribe", "Hallelujah, hallelujah",
        "For He is worthy\nTo receive glory, honour and praise")],
     None,
     changes=["The one-line slides put two to a slide, in your copy's order.",
              "\"for he his worthy\" (a typing slip) written \"For He is worthy\"; full stops at line ends taken out."],
     check=["Your copy's lines may be out of order (\"For every nation and tribe\" comes after \"For He is God and God alone\"). "
            "Kept in your copy's order.", ONLY, NOWRITER])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "O Clap Your Hands, All Ye People",
     [P("Chorus", "O clap your hands all ye people\nShout unto God with a voice of triumph",
        "O clap your hands all ye people\nCome on and help me praise the Lord")],
     None,
     changes=["Commas and full stops at line ends taken out."],
     check=[ONLY, "No writer could be confirmed online (the words are Psalm 47:1), so the title is the first line."])

# 9 (+10) -----------------------------------------------------------------------------------------------------
song(9, "O Dara (God Is Good)",
     [P("Verse 1", "O dara (God is good)\nO dara (God is good)", notes=["Sung 2 times"]),
      P("Chorus", "For the Lord is good\nAnd His mercy endureth forever", "O dara (God is good)"),
      P("Verse 2", "Idi nma (You are good)\nIdi nma (You are good)", notes=["Sung 2 times"]),
      P("Verse 3", "Ka na de ke yau (He is good)\nKa na de ke yau (He is good)", notes=["Sung 2 times"]),
      P("Verse 4", "O yo ma (God is good)\nO yo ma (God is good)", notes=["Sung 2 times"]),
      P("Verse 5", "God is good, God is good\nGod is good, He's so good",
        notes=["From the copy \"O dara, oh Dara (He is Good)\", where it is sung after \"I di nma\""])],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus"],
     merge=[10],
     changes=["\"O dara, oh Dara (He is Good)\" is a second copy of this song (O dara, I di nma, God is good): made one. The song "
              "order is the first copy's (O dara, Idi nma, Ka na de ke yau, O yo ma, each followed by the chorus); the other copy's "
              "\"God is good, God is good\" is Verse 5, for the operator to click when it is sung.",
              "Each language's slide, typed twice, written once with \"Sung 2 times\" in the notes; the chorus written once.",
              "Normal capitals (\"His mercy\")."],
     check=["The two copies differ: one has \"O dara, oh Dara\" and \"I di nma, I di nma\" and a \"God is good\" verse, the other \"O "
            "dara\", \"Idi nma\", \"Ka na de ke yau\" and \"O yo ma\". I used the second, with the \"God is good\" verse added as Verse 5 "
            "(not in the song order). Tell me the order your singers use."])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "O Me Wo Ya",
     [P("Chorus", "O me wo ya", "Jehovah Jere\nO me wo ya", "Alpha Omega\nO me wo ya", "O me re ye n'oge ya")],
     None,
     changes=["\"JERE\" written \"Jere\"."],
     check=["Your copy has no English meanings for these lines. Please give them if they should be on the screens.", ONLY])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "O That Men Would Praise the Lord",
     [P("Chorus", "O that men would praise the Lord", "For His goodness and for His wonderful works\nTo the children of men",
        notes=["", "Sung 2 times"]),
      P("Verse 1", "He has broken the gates of brass\nAnd sawn the bars of iron asunder")],
     None,
     changes=["Lines split across slides put back together; the dots at line ends and the empty slide taken out; \"The Lord\" "
              "written \"the Lord\".", "Named Chorus and Verse 1."],
     check=[ONLY, "No writer could be confirmed online (the words are Psalm 107), so the title is the first line."])

# the merged and postponed songs leave this batch
for k in sorted(MERGED + POSTPONED + list(LEFT), reverse=True):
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
    s = re.sub(r"[,;:]+$", "", s).rstrip()
    s = re.sub(r"(?<![A-Z])\.+$", "", s).rstrip()   # keep the last dot of "W.O.R.T.H.Y." out of reach of the full-stop rule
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
json.dump(B, open(os.path.join(HERE, "batch-24.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-24-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (4 merged into others, 1 second copy of a batch-5 song, 3 postponed: O Holy Night x2, How Great Thou Art)")
