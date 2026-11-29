"""The hand corrections for batch 3, applied on top of draft.py's automatic draft (python draft.py 3 --size 27).
Run: python patch_batch3.py  -> rewrites batch-3.json. Every word still has to pass verify_words.py.
Uses the same helpers as patch_batch2.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-3.json"), encoding="utf-8"))
assert len(B) == 27 and B[0]["from"] == ["9. Amanam, Eyenabasi Amanam ay.pro"], "batch-3.json is not the expected draft"


def S(k, part=None):
    """The draft's slides of song k (all parts, or one part)."""
    return [t for p in B[k]["parts"] if part in (None, p["name"]) for t in p["slides"]]


def P(name, *slides, notes=None):
    p = {"name": name, "slides": list(slides)}
    if notes:
        p["notes"] = notes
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


def J(a, b):
    return a + "\n" + b


song(1, check=["Your copy has only one slide, \"Amara Kanu\". Is the rest of the song missing?"])
song(2, check=["Verse 1 has \"Oge Chikwu ruo\" where every other line says \"Oge Chukwu ruo\". Left as typed: please confirm.",
               "Verse 2's last line says \"a ma won na\" where the other lines say \"a ma wom na\". Left as typed: please confirm."])
song(3, "Amara Nke Nnam Oo (The Grace of My Father)", [P("Chorus", *S(3))],
     changes=["The English meaning that was a part name is already under line 1, so it is not repeated in the notes."], check=[])
song(4, "Amen, You Seated on the Throne", changes=["Title made complete (it was only \"Amen\")."], check=[])
song(7, "Amen Amen, Blessing and Glory", merge=[5],
     changes=["\"Amen Amen 1\" is the same song: made into one, using the copy that ends \"Be unto our God\"."],
     check=["Your other copy (\"Amen Amen 1\") sings \"Belong to the Lord\" where this one sings \"Be unto our God\". I used \"Be unto our God\". Please confirm."])
song(6, "Amen Amen Amen", [P("Chorus", "Amen Amen\nAmen Amen")], ["Chorus"] * 4,
     changes=["Your two short Amen songs (\"Amen Amen Amen (Bolaji)\" and \"Amen Amen\") are the same: one slide, sung 4 times by the song order."],
     check=["\"(Bolaji)\" was left out of the title. Tell me if it should stay (for example, the singer's version)."])
song(10, "Ana Mi Soro (My Yesterday Speaks)",
     [P("Verse 1", *["\n".join([t.split("\n")[0], "(" + t.split("\n")[1].strip("()") + ")"]) for t in S(10, "Verse 1")[0:3]]),
      P("Chorus", "Ijinle ninu ijinle\n(Deepest of mysteries)", "O seun o\n(Thank you)")],
     ["Verse 1"] + ["Chorus"] * 4, merge=[8, 9],
     changes=["\"Ana Mi Soro\", \"Ana Mi Soro (My Yesterday Speaks)\" and \"Ana mi soro oseun o\" are the same song: made into one.",
              "The two thank-you slides typed 4 times are written once as the Chorus, sung 4 times by the song order.",
              "The English meanings are in brackets under their lines."],
     check=["Your copies differ: \"Ola mi ma soro\" / \"Ola mi asoro\", and \"Oseun o\" / \"Eseun o\" / \"O seun o\"; their English meanings differ too. I used your three matching copies. Please confirm."])
song(11, "Bo-Ekom Do Oo (Anam Akpaniko)",
     changes=["Titled by the name your file had (\"Bo-ekom do oo\"), with the first words in brackets so it is found either way."],
     check=[])
s12 = S(12, "Verse 1")
song(12, parts=[P("Verse 1", J(s12[0], s12[1]), J(s12[2], s12[3]), s12[4]), P("Chorus", *S(12, "Chorus"))],
     changes=["One-line slides joined into 2-line slides; the last line, typed twice, is the Chorus sung twice by the song order."], check=[])
song(14, parts=[P("Chorus", "Anu ma lon soro Baba\n(Your mercy speaks for me)", "Agbara mi ma ko o ti o ni")],
     changes=["\"KO\" in normal capitals; the missing closing bracket added."],
     check=["The English line \"(Your mercy speaks for me\" had no closing bracket in your copy, so the rest of it may be cut off. Please supply it if so."])
song(15, parts=[
    P("Verse 1", "Any disease you cannot heal?\nIs there a mountain", "You cannot melt away?\nAny battle too hard for you",
      "Is there a name\nThat is above you name?"),
    P("Chorus", "I call you Yahweh\nYou are the miracle working God", "You are Yahweh\nThere's nothing too hard for you",
      "You are Yahweh\nIhe nmadu apugh'ime", "Ka ineme"),
    P("Chorus 2", "Yahweh miracle working God\nYahweh nothing too hard for you", "(I call you) Yahweh\nIhe nmadu apugh'ime", "Ka ineme"),
    P("Bridge", "Ka ineme, ka ineme, ka ineme\nIhe nmadu apugh'ime", "Ka ineme, ka ineme, ka ineme\nIhe nmadu apugh'ime", "Ka ineme"),
    P("Bridge 2", "What no man can do\nThat's what you do", notes=["The English meaning of the Bridge"]),
    P("Outro", "Ihe nmadu apugh'ime, ka ineme\nWhat no man can do", "That's what you do\nIhe nmadu apugh'ime, ka ineme")],
     order=["Verse 1", "Chorus", "Verse 1", "Verse 1", "Chorus 2", "Chorus 2", "Bridge", "Bridge 2", "Chorus 2", "Bridge", "Outro"],
     changes=["Parts named (Verse 1, Chorus, Chorus 2, Bridge, Bridge 2 for its English meaning, Outro); the \"{ } [x2]\" marks that showed on screen removed: the repeats are in the song order.",
              "Normal capitals (heal, mountain, battle, miracle, man, do)."],
     check=["\"That is above you name?\" probably means \"your name\". Left as typed: please confirm."])
song(16, parts=[P("Chorus", "Anyi na jaginma\nNihi na imara mma", "N'ihunanya gi na obioma gi jurum anya",
                  "Inwegi mgbanwe\nOdigi onye dika gi", "Ibu alpha n'omega\nAnyi nine na jaginma")],
     changes=["\"N'ihunanya gi na / obioma gi\" was split in the middle of the phrase: now one line.",
              "The last word was cut off (\"jaginm\"): completed as \"jaginma\", as in line 1."],
     check=["The last line ended \"jaginm\" in your copy; I completed it as \"jaginma\" like line 1. Please confirm."])
a = S(17)
song(17, parts=[P("Verse 1", *a[0:6]), P("Chorus", *a[6:11]), P("Verse 2", *a[11:14]), P("Bridge", *a[14:17])],
     changes=["The one long part split by the lyrics into Verse 1, Chorus (\"Chinedum mo\"), Verse 2 and Bridge (\"Promotion everywhere\")."],
     check=[])
song(18, parts=[
    P("Verse 1", "As elders bow their knees\nCasting down their golden crowns", "Lord I bow my heart to You\nLike the alabaster box",
      "Where Mary poured her oil on You\nLord I pour my all on You"),
    P("Chorus", "This is my worship, oh God\nIt is coming from my heart", "It is coming from my heart\nReceive my worship, oh God",
      "It is coming from my heart\nIt is coming from my heart", "Oooh ooh ooh"),
    P("Bridge", "Let the words of my mouth\nMeditations of heart", "Let it be pleasing unto You\nLet the words of my mouth",
      "Meditations of heart\nLet it give glory unto You")],
     changes=["Normal capitals; \"Let the words of my mouth\" is the Bridge."],
     check=["\"Meditations of heart\" (twice) is usually sung \"meditations of my heart\". Left as typed: please confirm."])
song(19, "Awesome in This Place (As I Come Into Your Presence)",
     [P("Verse 1", "As I come into Your presence\nPast the gates of praise", "Into Your sanctuary\n'Til we're standing face to face",
        "I look upon Your countenance\nI see the fullness of Your grace", "I can only bow down and say",
        notes=["Echo when sung again: (past the gates of praise)", "", "", ""]),
      P("Chorus", "You are awesome in this place\nMighty God", "You are awesome in this place\nAbba Father",
        "You are worthy of our praise\nTo You our lives we raise", "You are awesome in this place\nMighty God"),
      P("Tag", "Come and sing it with all your heart\nLamb of God")], None,
     {"author": "David Billington", "publisher": "Integrity's Hosanna! Music", "number": 847554},
     ["Real title Awesome in This Place; the verse typed again in \"Verse 3\" is written once (operator goes back to Verse 1).",
      "The 4-line and 5-line slides made into 2-line slides; your OneDrive copy's \"life's will raise\" not used (main copy: \"lives we raise\")."],
     ["\"Come and sing it with all your heart\" and \"Lamb of God\" are kept as a Tag slide, as in your copy. Should the first line be a leader's cue (notes only)?"])
song(20, "Praise (As Long As I'm Breathing)",
     [P("Verse 1", "Let everything that has breath\nPraise the Lord"), P("Pre-Chorus", *S(20, "Chorus")),
      P("Chorus", *S(20, "Verse 1"))],
     ["Verse 1", "Pre-Chorus", "Pre-Chorus", "Chorus"], {"artist": "Elevation Worship", "year": 2023},
     ["Real title Praise (Elevation Worship); your copies were named \"As long as I'm breathing\", \"Praise the Lord (c'mon)\" and \"Let everything that has breath\".",
      "\"Let everything that has breath\" from your OneDrive copy is Verse 1; the song order follows your copies."], [])
d = S(21)
song(21, "As the Deer", [P("Verse 1", d[0], d[1]), P("Chorus", d[2], d[3]), P("Verse 2", d[4], d[5]), P("Verse 3", d[8], d[9])],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus"],
     {"author": "Martin Nystrom", "year": 1984, "number": 1431},
     ["The chorus (\"You alone are my strength, my shield\") typed after every verse is written once, sung after each verse by the song order.",
      "Your \"As the deer pants\" copy uses \"You\" for \"Thee\"; the fuller \"panteth ... Thee\" copy is used.", "Normal capitals (strength, shield)."], [])
song(22, parts=[
    P("Chorus", "At the center of it all\nIt's you that I see", "It's you that I see"),
    P("Verse 1", "There is power in your name\nMiracles happen in your name", "As we lift our voice in praise\nIt's you that I see", "It's you that I see"),
    P("Bridge", "You are bigger\nBigger than the biggest", "You are stronger\nStronger than the strongest",
      "You are higher\nHigher than the highest", "You are greater\nGreater than the greatest"),
    P("Tag", "Jesus\nJesus"),
    P("Outro", "Thank you for your miracles, Lord\nThank you for the testimonies", "We see you, Lord")],
     order=["Chorus", "Chorus", "Verse 1", "Chorus", "Chorus", "Verse 1", "Chorus", "Chorus", "Verse 1", "Verse 1"]
     + ["Bridge"] * 4 + ["Tag"] * 4 + ["Chorus", "Chorus", "Outro"],
     changes=["50 slides became 13 in 5 parts, sung in your copy's order by the song order."], check=[])
song(23, "To Worship You I Live (Away)",
     [P("Verse 1", *S(23)[0:3]), P("Chorus", *S(23)[3:7])], None,
     {"author": "Israel Houghton, Meleasa Houghton", "artist": "Israel & New Breed"},
     ["Real title To Worship You I Live (Away); parts named."],
     ["\"Nothing else matters, my one desire is\" runs on into \"to worship you I live\" on the next slide, as in your copy. Fine to keep?"])
song(24, "Ayaya Oh!", [P("Chorus", "Ayaya oh!\nAyaya oh!", notes=["Your file was named \"Call Ayaya oh!\""])],
     changes=["\"Call\" taken out of the title and put in the slide notes."],
     check=["Your copy has only this one slide. Is the response (or the rest of the song) missing?"])
song(25, "Aye Mi B'ola Fun O (My Life Brings Honor to You)",
     [P("Chorus", "Ayé mi b'ọlá fún O, Jesu\n(My life brings honor to You, Jesus)", "Ayé mi b'ọlá fún O\n(My life brings honor to You)",
        "Títí ayérayé\n(Forever and ever)", "Ayé mi á b'ọlá fún O\n(My life will bring honor to You)")],
     ["Chorus", "Chorus"], merge=[26],
     changes=["Your two copies are the same song: made into one with the English meanings from the second copy (its one slide had everything run together).",
              "Chorus typed twice: written once, sung twice by the song order."], check=[])

# merged songs leave the batch (their files are in the song they joined)
for k in sorted([5, 8, 9, 26], reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")")
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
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
        if p.get("notes") and not any(p["notes"]):
            del p["notes"]
    s["title"] = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s["title"]))

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
json.dump(B, open(os.path.join(HERE, "batch-3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs")
