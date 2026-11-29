"""The hand corrections for batch 20, applied on top of draft.py's automatic draft (python draft.py 20 --size 21).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch20.py  -> reads the saved draft batch-20-draft.json and rewrites batch-20.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-20-draft.json"), encoding="utf-8"))
assert len(B) == 21 and B[0]["from"] == ["Jesus omeka nnaya.pro"], "batch-20-draft.json is not the expected draft"
assert B[20]["from"] == ["Let Your living water flow ove 1.pro"] and B[12]["from"] == ["Koinonia!.pro"]
assert B[10]["from"] == ["Kiri dodo Oghene.pro"]
MERGED = [7, 14, 17, 20]
LEFT = {10: "a fuller copy of \"Do Oghene Do (Thank You Lord)\" (batch 5), not copied twice; waiting for the user to say "
            "whether to rebuild the batch-5 song from it (REVIEW.md, batch 20)",
        12: "\"Koinonia\": a spoken reading (33 slides of prose, no sung lines), not a song; it stays in the old library "
            "(REVIEW.md, batch 20)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"Kiri dodo Oghene\" is a fuller copy of \"Do Oghene Do (Thank You Lord)\" (made in batch 5 from \"1. Doh ogbene "
          "do.........pro\", which has 3 slides). This copy has more lines (\"Kiri dodo Oghene\", \"Kiri doh doh...\") and English "
          "meanings in its part names, but spells it \"Doh\". I did not make it twice and did not replace the batch-5 file. Tell me "
          "if I should rebuild the batch-5 song with these extra lines (it would replace that file, keeping its place in the library).",
          "\"Koinonia!\" is a spoken reading (prose about fellowship with God, 33 slides), not a song, so it is not in DCHQ Songs v2. "
          "It is still in the old library. Tell me if you want it copied anyway (for example as a reading, with its slides as they are)."]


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
song(0, "Omekannaya (Jesus Omeka Nnaya)",
     [P("Chorus", "Jesus omeka nnaya\nI worship You today", "Jesus omeka nnaya e\nI bow before Your throne"),
      P("Tag", "Nara nara nara oh\nNara ekelem jiri bia\nOnye di nso", notes=["Sung 2 times"]),
      P("Verse 1", "Onye di nso\nI lift my hands to You", "Onye di nso\nCause only You deserve it", "Onye di nso\nIhi nemerem ebuka",
        "Chionye di nso\nTo You I give my all"),
      P("Bridge", "Men may not understand\nHow far You've brought me\nThey may not understand"),
      P("Verse 2", "Onye di nso\nThe doer of all good things", "Onye di nso\nInhe ikwuru ga eme", "Onye di nso\nThe only precious Lamb of God",
        "Onye di nso\nObata obiye", "I can't imagine what I would be without You\nGo without You, can't live without You",
        "I can't imagine what I will be without You\nWhere I would go without You", "Can't live without You"),
      P("Chorus 2", "Jesus, omeka nnaya\nOmeka nnaya, obato obiye", "Jesus, omeka nnaya\nInhe ikwuru ga eme"),
      P("Vamp", "Oh Jesus\nOmeka nnaya e\nObata obiye", "Omeka nnaya e\nObata obiye",
        "Omeka nnaya e (men may have written you off)\nOmeka nnaya e (Omeka nnaya will change your story)",
        "Inhe ikwuru ga eme\nJehovah Ekwueme, oh", "Omeka nnaya e", "Destiny Changer\nWisdom of the wise",
        notes=["Then \"Men may not understand\" (Bridge) once, then on"]),
      P("Outro", "I don't know how You do it but I like it\nYou're consistent in all Your ways", "You are closer than a friend\nI worship You",
        "(The only true God!)\nI don't know how You do it but I like it", "Jesus")],
     ["Chorus", "Chorus", "Tag", "Verse 1", "Bridge", "Bridge", "Chorus", "Chorus", "Tag", "Verse 2", "Chorus 2", "Bridge", "Bridge",
      "Vamp", "Outro"],
     details={"artist": "Mercy Chinwo"},
     changes=["Your copy typed the whole song out (48 slides, the chorus 4 times, \"Men may not understand\" 5 times): each part written "
              "once, and the sung order saved as the song order.",
              "Lines that ran across two slides (\"Nara nara nara oh ... Onye di nso\", \"Men may not understand ...\") put together on one slide.",
              "Trailing dots taken out; the old part name \"The only true God!\" is a line of the song, so it stays on the slide, not in the notes.",
              "Title: the song is \"Omekannaya\" (Mercy Chinwo, from a lyrics page on cancioneros.com); your first line kept in brackets."],
     check=["The part names (Chorus, Tag, Verse 1, Bridge, Verse 2, Chorus 2, Vamp, Outro) are my reading of your copy, which had one part.",
            "Your copy spells it \"obato obiye\" once (in \"Jesus, omeka nnaya, omeka nnaya, obato obiye\") and \"Obata obiye\" everywhere else. "
            "I kept both as typed. Which is right?",
            "The two \"I can't imagine...\" slides differ (\"would be\" / \"will be\"), and the first reads \"Go without You, can't live without "
            "You\". Kept as typed: is a word missing there?",
            "\"(men may have written you off)\" and \"(Omeka nnaya will change your story)\" are in brackets on a slide. Are they sung, or the "
            "leader's words that should go in the notes (off the screens)?"])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Kabiyesi Oo, Hosanna Oo (King, Hosanna)",
     [P("Chorus", "Kabiyesi oo, Hosanna oo\n(King, Hosanna)", "Eyin Jesu Kristi, oba ayikun")], None,
     changes=["A missing \")\" added after \"(King, Hosanna\"; a space put after each comma."],
     check=["Your copy has only these two lines, and no English meaning for the second. Is the rest of the song missing?"])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "Kadosh (We Worship You)",
     [P("Verse 1", "Kadosh Kadosh Kadosh\nKadosh we worship You"), P("Chorus", "Halleluyah Halleluyah\nKadosh we worship You"),
      P("Verse 2", "Yahweh Yahweh Yahweh\nYahweh we worship You"), P("Chorus 2", "Halleluyah Halleluyah\nYahweh we worship You"),
      P("Bridge", "That's what we came here for\nThat's what we came here for", "That's what I came here for\nThat's what I came here for")],
     ["Verse 1", "Verse 1", "Chorus", "Chorus", "Verse 2", "Verse 2", "Chorus 2", "Chorus 2", "Bridge", "Chorus 2", "Chorus 2"],
     changes=["Each slide your copy typed twice written once, and the sung order saved as the song order; \"Chorus 1\" named \"Chorus\"."],
     check=[])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "Ke a Leboga Morena",
     [P("Verse 1", "Ke a leboga Morena\nKe a leboga Morena"),
      P("Chorus", "For all the so so of things You do for me o\nFor all the so so of things You do for me o"),
      P("Verse 2", "I wanna thank You, Lord my God\nI wanna thank You, Lord my God")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus"],
     changes=["The \"For all the so so of things\" slide, typed twice, written once and the sung order saved as the song order.",
              "\"You\" with a capital for the Lord; the comma at the end of the first line taken out."],
     check=["The part names (Verse 1, Chorus, Verse 2) are my reading of your copy, which had one part. Your copy has only these lines."])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "Kele Chineke (Give Thanks to God)",
     [P("Chorus", "Kele Chineke\n(Give thanks to God)", "Omeriwo\n(For He has won)")], None,
     changes=["The old part name \"Give thanks to God\" is the meaning already on the first slide, so it is not repeated in the notes."],
     check=["Your copy has only these two lines. Is the rest of the song missing?"])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Kele Nu Chineke Nihe Na Odinma (Give Thanks to God for He Is Good)",
     [P("Chorus", "Kele nu Chineke nihe na odinma\n(Give thanks to God for He is good)",
        "Nihe na ru e mgbe ebighebi ka ebere Ya di\n(His mercies endure forever)")], None,
     changes=["The old part name is the meaning already on the first slide, so it is not repeated in the notes; normal capitals."],
     check=["Your copy has only these two lines. Is the rest of the song missing?"])

# 6 (+7) ------------------------------------------------------------------------------------------------------
song(6, "Kelerem Chimo (Thank My God)",
     [P("Chorus", "Kelerem Chimo\n(Thank my God)", "Nwannem, kelerem Chimo\n(My brother, thank my God)",
        "Na Chim emela\n(For my God has done me well)")], None,
     merge=[7],
     changes=["The one-line copy \"Kelerem chimo na chi me mela\" is the same song: its files joined this one; normal capitals."],
     check=["The short copy writes \"na chi me mela\" where the fuller one writes \"Na Chim emela\". I used \"Na Chim emela\"."])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "Kelerem Chineke Onye M Dabere (Help Me Thank God Whom I Trust)",
     [P("Chorus", "Kelerem Chineke onye m dabere\n(Help me thank God whom I trust)")], ["Chorus", "Chorus"],
     changes=["The slide your copy typed twice written once; the song order sings it twice; normal capitals."],
     check=["Your copy has only this line. Is the rest of the song missing?"])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "King of Kings and Lord of Lords",
     [P("Chorus", "King of Kings and Lord of Lords\nLover of my soul Jehovah", "One and only God I am\nJesus Christ the Holy Lamb"),
      P("Verse 1", "Thy truth reaches the clouds\nYour mercy never runs out", "We give You honor\nBe Thou exalted",
        "Above the heavens and above the earth\nI give all glory unto Your name"),
      P("Verse 2", "Hills melt in Your presence\nAnd Your foes tremble at Your awesome power", "I will rejoice now and forever\n'Cause You are mine",
        "So gracious and so divine"),
      P("Vamp", "He's a wonder, He's a wonder\nHe's a wonder, He's a wonder", "He's a wonder, He's a wonder\nHe's a mighty God")],
     ["Chorus", "Chorus", "Verse 1", "Chorus", "Verse 2", "Vamp"],
     changes=["Your copy's empty \"REPEAT\" and \"Chorus\" parts became the song order (the first part twice, and again after Verse 1).",
              "\"Tremble at Your / awesome power\" ran across two slides: put together; \"Thou\", \"Your\" and \"He's\" with capitals for the Lord.",
              "Title: \"Lords\" completed (the file name was cut off)."],
     check=["The part names (Chorus, Verse 1, Verse 2, Vamp) are my reading of your copy.",
            "\"One and only God I am\" kept as typed. Is that the line?"])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Ko So Ba Bi Re",
     [P("Chorus", "Ko so ba bi re\nKosi kosi", "Laiye yi ati lorun\nKo so ba bi re"),
      P("Verse 1", "Your love is so great\nYou're merciful and gracious", "You redeemed my soul\nFrom every destruction",
        "I will sing Your praise\nI will dance and lift You up", "You've been so good to me\nNo one like You", "No one like You\nKosi kosi")],
     None,
     changes=["The Yoruba lines (the hook) and the English lines made two parts; \"You\" and \"Your\" with capitals for the Lord."],
     check=["The part names (Chorus, Verse 1) are my reading of your copy, which had one part. Your copy has only these lines."])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Kpo Ya Omemma (Call Him the Doer of Good Things)",
     [P("Chorus", "Kpo Ya Omemma\n(Call Him the Doer of good things)", "Omemma\n(The Doer of good things)")], None,
     changes=["The old part name is the meaning already on the first slide, so it is not repeated in the notes."],
     check=["Your copy has only these two lines. Is the rest of the song missing?"])

# 15 (+14) ----------------------------------------------------------------------------------------------------
song(15, "Kpukpru S'abasi (What God Did in My Life Is Marvelous)",
     [P("Chorus", "Kpukpru S'abasi, anamde ku'wem mi\n(What God did in my life is …)", "Emenyene nyo\n(Marvelous)")],
     ["Chorus", "Chorus"],
     merge=[14],
     changes=["Made from the copy with the English meanings; the other copy (no meanings) is the same song.",
              "Your copy typed the two lines twice: written once, and the song order sings them twice; \"}\" put right as \")\"; normal capitals."],
     check=["The copy without meanings ends with \"Emenyene Nyo\" sung twice. Tell me if the last line should be repeated."])

# 16 (+17) ----------------------------------------------------------------------------------------------------
song(16, "Kuwara Ya Aka Mara Nma (Clap for Jesus)",
     [P("Chorus", "Kuwara ya aka mara nma\nAka (Clap)", "Aka eh eh eh\nAka eh eh eh", "Aka eh eh eh\nAka ah ah ah",
        notes=["Meaning: Clap those beautiful hands for Him (the other copy: Clap for Jesus)", "All"])], None,
     merge=[17],
     changes=["The two copies made one, from the fuller copy (it has the \"Aka eh eh eh\" response); the meanings in the old part names "
              "and \"All:\" moved to the notes; normal capitals."],
     check=["Your copies spell it \"Akaa\" / \"Aka\" and \"Mara nma\" / \"maranma\". I used \"Aka\" and \"mara nma\".",
            "The shorter copy ends with \"Akaa eeeh\" instead of the \"Aka eh eh eh\" response. I used the response."])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "Let Your Kingdom Come",
     [P("Verse 1", "Let Your Kingdom come\nLet Your will be done\nAs we worship You today",
        "Let our lives be changed\nLet Your glory reign\nAs we worship You today"),
      P("Chorus", "Oh oh oh\nBlessing and honour to Jesus, the Lion", "Oh oh oh\nGlory and power, forever Amen")],
     ["Verse 1", "Verse 1", "Chorus", "Chorus"],
     changes=["Your copy typed each part twice: each written once, and the sung order saved as the song order.",
              "The lone \"Oh\" / \"Oh oh oh\" slides at the end of each part left out (they are sung into the next part); normal capitals; "
              "commas and dots at line ends taken out."],
     check=["Is \"Blessing and honour to Jesus, the Lion\" the whole line (for example \"the Lion of Judah\")? Kept as typed.",
            "Your copy has only these lines. Is a verse missing?"])

# 19 (+20) ----------------------------------------------------------------------------------------------------
song(19, "Let Your Living Water Flow",
     [P("Chorus", "Let Your living water flow over my soul\nLet Your Holy Spirit come and take control",
        "Of every situation that has troubled my mind\nAll my cares and burdens on to You I roll"),
      P("Tag", "Father, Father, Father"),
      P("Verse 1", "Give your life to Jesus, let Him fill your soul\nLet Him take you in His arms and make you whole",
        "As you give your life to Him, He'll set you free\nYou will live and reign with Him eternally", "Jesus, Jesus, Jesus"),
      P("Verse 2", "Come now Holy Spirit and take control\nHold me in Your loving arms and make me whole",
        "Wipe away all doubt and fear and take my pride\nDraw me to Your love and keep me by Your side", "Spirit, Spirit, Spirit"),
      P("Outro", "Father, Jesus, Spirit")],
     ["Chorus", "Tag", "Verse 1", "Verse 2", "Chorus", "Outro"],
     details={"author": "John Watson", "year": "1986"},
     merge=[20],
     changes=["Made from the fuller copy; the \"Let Your living water\" part, sung again at the end, written once and the song order saved.",
              "\"Your\" and \"You\" with capitals for the Lord; full stops and commas at line ends taken out.",
              "Title, writer and year from hymnary.org (\"Let Your Living Water Flow\", John Watson, 1986)."],
     check=["Your copies have \"on to you I roll\" and \"onto you I roll\". I used \"on to You I roll\".",
            "The shorter copy ends differently (\"Sing to the Father\", \"Holy Spirit\" between the \"Father...\" and \"Spirit...\" lines). "
            "Those look like the leader's words; they are not on the slides. Tell me if they should be."])

# the merged and left-out songs leave this batch
for k in sorted(MERGED + list(LEFT), reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("’", "'").replace("⁠", "").replace("‎", "")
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
json.dump(B, open(os.path.join(HERE, "batch-20.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-20-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (4 merged into others, 1 waiting for the user, 1 not a song)")
