"""The hand corrections for batch 28, applied on top of draft.py's automatic draft (python draft.py 28 --size 25).
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch28.py  -> reads the saved draft batch-28-draft.json and rewrites batch-28.json, so it can be
re-run safely. Every word still has to pass verify_words.py.
Note: one file of "Okwa Gi Lori" has half an emoji in its name, so the JSON is written with safejson.py."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

B = json.load(open(os.path.join(HERE, "batch-28-draft.json"), encoding="utf-8"))
assert len(B) == 25 and B[0]["from"] == ["okaka okaka.pro"] and B[24]["from"] == ["One Thing we ask of You.pro"], \
    "batch-28-draft.json is not the expected draft"
assert B[10]["from"][0] == "Olorun to lagbara 1.pro" and B[23]["from"][0] == "Onaputawom na ala apiti,.pro"
MERGED = [4, 6, 7, 8, 23]
LEFT = {10: "a copy of \"Osuba Re Mare O\" (batch 5) with English meanings (\"Olorun to lagbara\" is its bridge line); not "
            "copied twice; waiting for the user (REVIEW.md, batch 28)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"Olorun to lagbara\" (two copies) is the bridge of \"Osuba Re Mare O\" (batch 5: \"Olorun t'O L'agbara O, Osuba Re "
          "mare O eh\"), with English meanings (\"God who is powerful\", \"This worship is Yours\") that the batch-5 song does not "
          "have. I did not make it twice and did not change the batch-5 file. Tell me if I should add these meanings to "
          "\"Osuba Re Mare O\" (it would replace that file, keeping its place in the library)."]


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
NOMEAN = "Your copy has no English meanings. Please give them if they should be on the screens."

# 0 -----------------------------------------------------------------------------------------------------------
song(0, "Okaka Okaka (Eze Idi Ebube)",
     [P("Chorus", "Okaka okaka\nEze idi ebube", "Aha gi juru elu igwe\nJuru uwa"),
      P("Verse 1", "Odighi onye gi na ya\nNa azo eze", "Odighi onye gi na ya\nNa achi elu igwe")],
     ["Chorus", "Verse 1", "Chorus"],
     changes=["The first two slides, typed again at the end, written once and the order saved; named Chorus and Verse 1."],
     check=[NOMEAN, ONLY])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "Okwa Gi Lori Ihe Biara Ilo M (You Make Diviners Mad)",
     [P("Chorus", "Okwa gi lori ihe biara ilo m", "You make diviners mad!\nFrustrate the plans of the enemy!")],
     None,
     changes=["The three copies are one song: made one. The music sign typed into one slide and the full stop taken out; "
              "\"diviner's\" written \"diviners\"; \"!!\" made \"!\"."],
     check=["Is \"You make diviners mad, frustrate the plans of the enemy\" the meaning of the Igbo line, or the next line of "
            "the song?", ONLY])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "Ole La Ooo (Praise the Lord)",
     [P("Chorus", "Ole la ooo\nPraise the Lord", "Ole la ooo\nOle la Bari", "Praise Him oo\nPraise the Lord", "Oh\nOle la Bari")],
     None,
     changes=["\"Him\" with a capital for the Lord."],
     check=["Which language is \"Ole la Bari\", and should its meaning be on the screens?", ONLY])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "Oloore (Kabiyesi)",
     [P("Chorus", "Oloore\nKabiyesi", "We raise our voice to say\nOloore", notes=["Your file is named \"Oloore 2X\": sung 2 times"]),
      P("Verse 1", "We know what say\nBut it still wouldn't be enough", "Oloore",
        "We know what to do\nBut it still wouldn't be enough", "Oloore")],
     None,
     changes=["\"2X\" taken out of the title (it is in the notes); the dots after the first \"Oloore\" taken out; named Chorus and "
              "Verse 1."],
     check=["\"We know what say\" is as typed. Should it be \"We know what to say\"?", ONLY])

# 5 (+4, 6, 7) ------------------------------------------------------------------------------------------------
song(5, "Olorun Agbaye O (God of the Universe)",
     [P("Chorus", "Olorun Agbaye o (God of the Universe)\nYou are mighty o",
        notes=["Sung 2 times, and again after Verse 1 (as in \"Olorun Agbaye o [God of the Un\")"]),
      P("Verse 1", "Se bi iwo l'ofi oju orun (se aso bora)",
        "Se bi eyin le f'oju orun (se aso bora)\n(You are the One who is wrapped with clouds)"),
      P("Verse 2", "Olorun Agbaye o\nYou are mighty, mighty, mighty o, You are mighty",
        "Imaranma, idi ebube, idi omimi\nIdi ukwu, idi ngozi, You are mighty o"),
      P("Vamp", "Olorun Agbaye oo\nYou are mighty oo", "Olorun Agbaye\nYou are mighty", "You are mighty\n(Mighty)")],
     None,
     merge=[4, 6, 7],
     changes=["Four short copies of the \"Olorun Agbaye o, You are mighty\" chorus made into one song: the Chorus and Verse 1 from "
              "\"Olorun Agbaye o [God of the Un\", Verse 2 from \"Oloru abaye o,\", the Vamp from \"Olorun Agbaye oo\" (two copies); "
              "\"Olorun Agbaye o. You are mighty\" is the chorus line.",
              "\"Oloru abaye o\" written \"Olorun Agbaye o\" as in the other copies; the meaning that was a part name in the notes "
              "or on the slide; square brackets made round."],
     check=["I made four short copies into one song. Tell me if they are different songs, or what order they are sung in.",
            "\"Oloru abaye o\" (in \"Oloru abaye o,\") is written \"Olorun Agbaye o\". Is that right?",
            "\"Mighty, Mighty God\" (batch 22) has an \"Olorun Agbaye o\" bridge too. Kept as two songs."])

# 9 (+8) ------------------------------------------------------------------------------------------------------
song(9, "Olorun T'o Da Awon Oke Igbani (The God Who Created the Ancient Hills)",
     [P("Chorus", "Olorun t'o da awon Oke Igbani\nEyin ni mo fi ope mi fun",
        notes=["Meaning: The God who created the ancient hills; You are the one that I give my praise"]),
      P("Verse 1", "T'ani n'wo tun gbe ga o\nBi ko se Baba l'oke", "Tani n'wo tun fi gbogbo ope mi fun",
        notes=["Meaning: Who else shall I exalt, if not my heavenly Father", "Meaning: Who else shall I give all my praise"]),
      P("Chorus 2", "My God who created the ancient hills\nI give all my praises to You"),
      P("Verse 2", "Who else will I exalt if not You, O God\nWho else will I give my praises to")],
     ["Chorus", "Chorus", "Verse 1", "Chorus", "Chorus 2", "Chorus 2", "Verse 2", "Chorus 2"],
     merge=[8],
     changes=["The three copies are one song: made from \"Olorun t'o da awon Oke Igbani 1\" (Yoruba and English); the English "
              "meanings of the Yoruba lines from the capitals copy (whose lines are cut off after each apostrophe) put in the notes.",
              "Each part written once and the sung order of the fullest copy saved; \"ga 0\" written \"ga o\" as in the LAPTOP "
              "copy; normal capitals; \"You\" with a capital for the Lord; the dots at the end taken out."],
     check=["Two copies have \"Eyin ni mo fo Ope me fun\", the capitals copy \"Eyin ni mo fi ope mi fun\". Used \"fi ope mi\". "
            "Is that right?"])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Oluwa, Emi Na N'dupe Lowo Re (My Lord, I'm Praising You Too)",
     [P("Chorus", "Oluwa\n(My Lord)", "Emi na n'dupe lowo re\n(I'm praising You too)")],
     None,
     changes=["The title slide \"OLUWA\" taken out; typed in capitals: normal capitals; the meaning that was a part name was "
              "already on the slide."],
     check=[ONLY])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Oluwa Ma Seun O (Lord, I Will Give You Thanks)",
     [P("Chorus", "Oluwa ma seun o (Lord, I will give You thanks)\nOluwa ma seun o", "A o ye o\nOluwa ma seun o")],
     None,
     changes=["Two empty slides taken out; extra spaces in the brackets taken out; normal capitals."],
     check=["\"A o ye o\" has no English meaning. Please give it if it should be on the screens.", ONLY])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Oluwa Orun Oun Aye (Onibu Ore)",
     [P("Verse 1", "Oluwa orun oun aye\nWo niyin atope ye fun", "Bawo la ba ti fe o to\nOnibu ore"),
      P("Chorus", "Onibu ore\nOnibu ore", "Bawo laba ti fe o to\nOnibu ore"),
      P("Verse 2", "Orun ti nran atefefe\nGbogbo eweko nso fe re", "Wo lo nmu irugbin dara\nOnibu ore"),
      P("Verse 3", "Fun ara lile wa gbogbo\nFun gbogbo ibukun aye", "Awa yin o, a si dupe\nOnibu ore"),
      P("Verse 4", "O ko du wa li omo re\nO fi fun aye ese wa", "O si f'ebun gbogbo pelu\nOnibu ore"),
      P("Verse 5", "O fun wa l'emi Mimo re\nEmi iye atagbara", "O rojo ekun ibukun re\nLe wa lori"),
      P("Verse 6", "Fun idariji ese wa\nAti fun ireti orun", "Ki lohun ta fin fun o\nOnibu ore")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus", "Verse 5", "Chorus", "Verse 6", "Chorus"],
     changes=["The chorus (\"Onibu ore\"), typed after every verse, written once and the order saved; the verses named Verse 1 "
              "to Verse 6; normal capitals."],
     check=["Verse 1 has \"Bawo la ba ti fe o to\" and the chorus \"Bawo laba ti fe o to\". Kept as typed. Which is right?",
            "This looks like a Yoruba hymn (\"Onibu ore\" may be \"O Lord of heaven and earth and sea ... who givest all\"). I did "
            "not find the Yoruba words online, so they are as typed, with no details. Do you know which hymn it is?"])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "Oma Dede Timone Teren (All the Children That I Have Are Yours)",
     changes=["\"Thanksgiving\" in normal letters."],
     check=["Which language is this, and is the spelling right? Kept as typed.", ONLY])
for p in B[14]["parts"]:
    p["slides"] = [t.replace("heartfelt Thanksgiving", "heartfelt thanksgiving") for t in p["slides"]]

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "Omame (People of God)",
     [P("Chorus", "Omame, omame, omame, omame\n(People of God)",
        "Uri ya ke ye, oyo yiri kokroko\n(Give praise to God for He is a mighty King)",
        notes=["", "Meaning (other copy): People of God, give praise to God, for He's great"])],
     None,
     changes=["The two copies are one song: made from \"Omame Omame Omame Omame (Peopl\" (its one long slide split into two); "
              "the other copy's meaning in the notes."],
     check=["Which language is this? Kept as typed.", ONLY])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "Omemma (Always)",
     [P("Chorus", "Omemma\nAlways on time", "You can do no wrong\nOmemma", "Leave the 99\nAlways for the one")],
     None,
     details={"artist": "Chandler Moore"},
     changes=["Title: \"Omemma\" by Chandler Moore (from a lyrics page)."],
     check=[ONLY])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "Omerem Nma (He Has Done Me Well)",
     [P("Chorus", "Omerem nma\n(He has done me well)", "Jesus omeworom nma\n(Jesus has done me well)")],
     None,
     changes=["The meaning that was a part name (\"He has done me well\") was already on the slide."],
     check=[ONLY])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "Omnipotent God",
     [P("Chorus", "Omnipotent God\nOmniscience God", "Among other gods\nThere is none like You", "All other gods\nThey are the works of men",
        "You are the only God\nThere is none like You")],
     None,
     changes=["\"You\" with a capital for the Lord."],
     check=["\"Omniscience God\" is as typed. Should it be \"Omniscient God\"?", ONLY])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "Omo Baba (Child of the Father)",
     [P("Verse 1", "Omo baba (Child of the Father)\nL'emi se (is who I am)", "Nipa igbagbo (by faith)\nNinu Jesu (in Jesus)",
        "Sebi Baba mi (since it is my Father)\nL'oni le o (that owns the world)"),
      P("Chorus", "Kima rin fanda (I will walk boldly)\nKima yan fanda (I will boast boldly)", notes=["Sung 8 times"])],
     None,
     changes=["The chorus, typed 8 times, written once with \"Sung 8 times\" in the notes; normal capitals."],
     check=[ONLY])

# 20 ----------------------------------------------------------------------------------------------------------
song(20, "The Old Rugged Cross (On a Hill Far Away)",
     [P("Verse 1", "On a hill far away stood an old rugged cross\nThe emblem of suffering and shame",
        "And I love that old cross where the dearest and best\nFor a world of lost sinners was slain"),
      P("Chorus", "So I'll cherish the old rugged cross\nTill my trophies at last I lay down",
        "I will cling to the old rugged cross\nAnd exchange it some day for a crown"),
      P("Verse 2", "O that old rugged cross, so despised by the world\nHas a wondrous attraction for me",
        "For the dear Lamb of God left His glory above\nTo bear it to dark Calvary"),
      P("Verse 3", "In that old rugged cross, stained with blood so divine\nA wondrous beauty I see",
        "For 'twas on that old cross Jesus suffered and died\nTo pardon and sanctify me"),
      P("Verse 4", "To that old rugged cross I will ever be true\nIts shame and reproach gladly bear",
        "Then He'll call me some day to my home far away\nWhere His glory forever I'll share")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4"],
     details={"author": "George Bennard", "year": "1913"},
     changes=["One long group split into Verse 1-4 and the Chorus; the verse numbers (\"3\", \"4\") and \"[Refrain]\" taken off "
              "the slides, and the order saved from the refrain marks (chorus after verses 1, 2 and 3).",
              "\"His\" and \"He'll\" with a capital for the Lord; commas and semicolons at the ends of lines taken out.",
              "Checked on hymnary.org (Worship and Service Hymnal, 63): George Bennard, 1913, now public domain. All four verses and "
              "the chorus match, except two words (see the check list)."],
     check=["Hymnals sing \"Oh, that old rugged cross\" (Verse 2) and \"To the old rugged cross\" (Verse 4); your copy has \"O that\" "
            "and \"To that\". Kept your words.",
            "Your copy marks no chorus after Verse 4; hymnals sing it after every verse. Should the chorus come after Verse 4 too?"])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "On My Marks, Get Set (Let Us Go)",
     [P("Chorus", "On my marks, get set\nLet us go!")],
     None,
     changes=["\"Call\" taken out of the title (the file is a call the leader shouts)."],
     check=["This is a call (a cheer), not a song. It is kept so the operator can find it. Which song does it go with?"])

# 22 (+23) ----------------------------------------------------------------------------------------------------
song(22, "Onaputawom Na Ala Apiti (He Has Saved Me from the Mud)",
     [P("Verse 1", "Onaputa wom n'ime uwa ojo n'ile\nOmewo ka okwu ya mia mkpuru n'imem",
        "Otinyewokwa abu uto na onum ta\nAbu otito Hallelujah"),
      P("Chorus", "Onaputawom na ala apiti\n(He has saved me from the mud)", "Omewo kam guzo n'elu oke nkume\n(He made me stand on great rock)",
        "Otiye wo abu uto na onum ta\n(He has deposited sweet hymns in my mouth)", "Abu otito Hallelujah\n(Hymns of praise, hallelujah)"),
      P("Verse 2", "Ona edum wayo gafe ndagwuruwgwu, ona enyem onu\n(He gently leads me across bad situations\nHe gives me joy)",
        "Ona akasim obi\n(He consoles me)", "Nga abukwuru ya abu otito n'abali\nOkwesiri otito Hallelujah"),
      P("Verse 3", "Omatawokwa ndi huru ya anya\nOmatawo ndi ji okwukwe n'efe ya",
        "Omatawo ndi nwere ezi ncheghari\nOkwere ha nkwa udo Hallelujah"),
      P("Verse 4", "Ima mma Ckukwu onu apu iko ya\nOhunanya okariri anyi na nghota",
        "Udo nke onyere anyi uwa apughu inye ya\nOkwesiri otito Hallelujah")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus", "Verse 4", "Chorus", "Chorus"],
     merge=[23],
     changes=["The three copies are one song: the words from \"ONAPUTAWOM, N'ALA APITI\" (the fullest), the English meanings of "
              "the chorus and Verse 2 from the two \"Onaputawom na ala apiti,\" copies.",
              "The chorus, typed after every verse, written once and the order saved; the title slide \"ONAPUTAWOM, N'ALA APITI\" "
              "taken out; phrases split across slides put back together; \"Halleluja\" and \"Allelujah\" written \"Hallelujah\".",
              "The meaning \"He has saved me from the mud\" (a part name in one copy) put on the chorus slide, as in the other copy.",
              "\"n′ile\" and \"n′abali\" were typed with a \"′\" for the apostrophe: written \"n'ile\" and \"n'abali\" (added_words)."],
     added=["n'ile", "n'abali"],
     check=["\"Ima mma Ckukwu\" is as typed. Should it be \"Chukwu\"?",
            "Verses 1, 3 and 4 have no English meanings in your copies. Please give them if they should be on the screens."])

# 24 ----------------------------------------------------------------------------------------------------------
song(24, "Arise (One Thing We Ask of You)",
     [P("Verse 1", "One thing we ask of You\nOne thing that we desire", "That as we worship You\nLord, come and change our lives",
        "Arise, arise, arise, arise"),
      P("Chorus", "Arise, take Your place\nBe enthroned on our praise", "Arise, King of kings\nHoly God, as we sing",
        "Arise, arise, arise, arise")],
     None,
     details={"artist": "Don Moen"},
     changes=["Normal capitals (\"Thing\", \"Arise, Arise\").",
              "Title: the song is \"Arise\" by Don Moen (a sheet-music site and a chord sheet)."],
     check=[ONLY])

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
safejson.dump(B, os.path.join(HERE, "batch-28.json"))
safejson.dump({"left_out": LEFT_OUT, "review": REVIEW}, os.path.join(HERE, "batch-28-left-out.json"))
print(len(B), "songs (5 merged into others, 1 copy of a batch-5 song waiting for the user)")
