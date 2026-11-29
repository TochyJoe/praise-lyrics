"""The hand corrections for batch 8, applied on top of draft.py's automatic draft (python draft.py 8 --size 21).
A smaller batch (21) because it was started near the end of a run.
Run: python patch_batch8.py  -> rewrites batch-8.json. Every word still has to pass verify_words.py.
Uses the same helpers as patch_batch7.py. Re-running it needs a fresh draft (python draft.py 8 --size 21)."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-8.json"), encoding="utf-8"))
assert len(B) == 21 and B[0]["from"] == ["Hallelujah 1.pro"], "batch-8.json is not the expected draft"
assert B[15]["from"] == ["Halleluyah, we praise You.pro"] and B[20]["from"] == ["Have you seen the lord fail.pro"]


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


ONE = "Your copy has only this one slide. Is the rest of the song missing?"
HV = "Hallelujah eh! Hallelujah o oh!\nHallelujah eh! It's the sound of victory"
HR = "Hallelujah eh! Hallelujah o oh!\nLet the sound of rejoicing fill this house"

song(0, check=[ONE])
song(1, check=[])
song(2, parts=[P("Chorus", HV, HR), P("Vamp", "Oh oh oh"),
               P("Verse 1", "He has made a way\nWhere there was no way", "Hallelujah eh! It's the sound of breakthrough\nHallelujah eh! Hallelujah o oh!",
                 "Let the sound of rejoicing fill this house"),
               P("Verse 2", "He has done for me\nWhat no man has done", "Hallelujah eh! It's the sound of freedom\nHallelujah eh! Hallelujah o oh!",
                 "Let the sound of rejoicing fill this house"),
               P("Outro", HV, "Hallelujah eh! Hallelujah o oh!\nLet the sound of rejoicing fill this place", "Shout to the Lord, all the earth")],
     order=["Chorus", "Vamp", "Chorus", "Chorus", "Verse 1", "Chorus", "Verse 2", "Outro"],
     changes=["Your three copies are the same song: made from the two that match. Each part is written once and the song order sings it as they do. Normal capitals."],
     check=["Your third copy starts differently (\"Hallelujah Eh! Hallelujah O Oh!\" and \"He has made a way\" before the first chorus). Start with Verse 1 if that is how it is sung."])
song(3, "Hallelujah, Eternal One (Elohim, We Worship You)",
     [P("Chorus", "Hallelujah, Eternal One\nElohim, we worship You", "We worship, we worship You\nElohim, we worship You", notes=["Sung 2 times", "Sung 2 times"])],
     order=None,
     changes=["Your four copies are the same song: made into one with 2-line slides, in normal capitals; the repeats are in the notes."], check=[])
song(4, "Hallelujah for the Lord God Omnipotent Reigneth",
     [P("Chorus", "Hallelujah for the Lord God\nOmnipotent reigneth", "Hallelujah hallelujah praise the Lord")], check=[])
song(5, "Hallelujah for the Lord Our God (The Almighty Reigns)",
     [P("Chorus", "Hallelujah for the Lord our God\nThe Almighty reigns"), P("Verse 1", "Let us rejoice and be glad\nAnd give Him the glory")],
     ["Chorus", "Chorus", "Verse 1", "Chorus"],
     changes=["The line typed three times is written once; the song order sings it as your copy does."], check=[])
song(6, "Hallelujah, For the Lord Almighty Reigns",
     [P("Chorus", "Hallelujah, Hallelujah\nFor the Lord Almighty reigns"),
      P("Verse 1", "I hear the sound of many waters\nThundering now", "The song of hope\nFrom sons and daughters crying out",
        "I hear the sound of many nations\nThundering now", "The song of hope, the celebration\nCrying out"),
      P("Bridge", "Can you hear the sound\nThe sound of the Lion gathering His people", "Can you hear the sound\nThe sound of the nations worshiping together")],
     ["Chorus"] * 4 + ["Verse 1"] + ["Chorus"] * 2 + ["Verse 1"] + ["Chorus"] * 4 + ["Bridge", "Bridge"] + ["Chorus"] * 6,
     changes=["Your file was named \"[Chorus]\": titled by its first lines.",
              "Five slides of website text pasted into it (\"See upcoming pop shows\", \"You might also like\"...) are taken out. Each part is written once and the song order sings it as your copy does."],
     check=[])
song(7, "Agnus Dei (Alleluia, Alleluia)",
     [P("Verse 1", "Hallelujah, hallelujah\nFor the Lord God Almighty reigns", "Hallelujah", notes=["Sung 2 times"]),
      P("Chorus", "Holy, holy\nAre You Lord God, Almighty", "Worthy is the Lamb, worthy is the Lamb\nYou are holy, holy",
        "Are You Lord God, Almighty\nWorthy is the Lamb, worthy is the Lamb"),
      P("Tag", "Amen"),
      P("Verse 2", "Hallelujah, hallelujah\nFor the Lord God Almighty reigns", "Alleluia, alleluia\nFor the Lord God Almighty reigns", "Hallelujah")],
     ["Verse 1", "Chorus", "Tag", "Verse 2", "Chorus", "Chorus"],
     details={"author": "Michael W. Smith", "artist": "Michael W. Smith", "year": 1990, "number": 626713},
     changes=["Real title Agnus Dei (Michael W. Smith, 1990, CCLI number from hymnary.org and PraiseCharts), with your first words in brackets.",
              "Your two copies are the same: made into one in normal capitals; each part is written once and the song order sings it as your copy does."],
     check=[])
song(8, "Hallelujah, You Are Worthy",
     [P("Chorus", "Hallelujah, hallelujah\nHalle hallelujah", "You are worthy, You are worthy\nYou are worthy to be praised")],
     changes=["Normal capitals (it was all in capitals)."], check=[])
song(9, "Hallelujah Is Our Heavenly Language", [P("Chorus", "Hallelujah is our heavenly language")],
     changes=["Normal capitals."], check=[ONE])
song(10, "Hallelujah, Only You Are God",
     [P("Chorus", "Hallelujah, only you are God\nOnly you are God", "We love You Lord\nWe praise You Lord", "We adore You Lord", notes=["Sung 3 times"])],
     changes=["Your two copies are the same: made from the fuller one. \"x3\" (in the file name) is in the notes; normal capitals."], check=[])
song(11, "Hallelujah, Our God Reigns",
     [P("Chorus", "Hallelujah our God reigns, hallelujah\nHallelujah our Jesus reigns, hallelujah o", "He reigns, He reigns\nHallelujah",
        notes=["", "Sung 2 times"])],
     order=None, changes=["The last slide typed twice is written once with \"Sung 2 times\" in the notes."], check=[])
song(12, "Hallelujah, Salvation and Glory",
     [P("Chorus", "Hallelujah, salvation, and glory\nHonor, and power unto the Lord our God", "For the Lord our God is mighty\nThe Lord our God is omnipotent",
        "The Lord our God, he is wonderful", notes=["All"]),
      P("Verse 1", "All praises be to the King of Kings\nAnd the Lord of Lords", "He is wonderful!", notes=["Altos"]),
      P("Verse 2", "Hal-le-lu-jah, Hallelujah, Hallelujah\nHallelujah, Hallelujah, Halle-lu-jah", "He is wonderful", notes=["Add sopranos"]),
      P("Outro", "Hallelujah, salvation, and glory\nHonor, and power, He is wonderful", notes=["Add tenors"])],
     None,
     changes=["The choir labels that were part names (All, Altos, Add Sopranos, Add Tenors) are in the notes; the two title slides and the empty slide are left out."],
     check=[])
song(13, "Hallelujah, We Praise You (The Resurrection and the Life)",
     [P("Intro", "Hallelujah we praise you\nThe resurrection and the lamb"),
      P("Chorus", "Hallelujah, we praise you\nHallelujah, we praise you", "The resurrection and the life\nHallelujah, we praise you", notes=["", "Sung 2 times"])],
     None, merge=[15],
     changes=["\"Hallelujah we praise you\" (2 files) and \"Halleluyah, we praise You\" are the same song: made into one."],
     check=["Your first slide says \"The resurrection and the lamb\" where the rest of the song says \"the life\". Left as typed: please confirm."])
song(14, "Halleluyah! That's What My Song Will Be",
     [P("Chorus", "Halleluyah!\nThat's what my song will be", "That's what my song will be\nThat's what my song will be"),
      P("Chorus 2", "Halleluyah!\nThat's all I have to say", "That's all I have to say\nThat's all I have to say"),
      P("Outro", "Halleluyah!\nHalleluyah!", "Halleluyah!")],
     ["Chorus"] * 6 + ["Chorus 2"] * 10 + ["Outro"],
     changes=["Typed out 6 and 10 times: each part is written once and the song order sings it as your copy does."], check=[])
song(16, "Hands Up, Hearts Open, Wide as the Sky",
     [P("Chorus", "Hands up, hearts open, wide as the sky\nWe lift You high, we lift You high", "Hands up, hearts open, wide as we cry\nGod, we lift Your name high"),
      P("Verse 1", "Let every other name fade away\nLet every other name fade away", "Until there's only You\nLet every other name fade away",
        "Jesus, take Your place\nJesus, take Your place", notes=["The second time: \"Let every other name fade away (Yeah) / Let all the other name fade away\""]),
      P("Bridge", "Our God, we lift You high, we lift You high\nHands up, God, we lift Your name high")],
     ["Chorus", "Chorus", "Verse 1", "Verse 1", "Chorus", "Chorus", "Bridge", "Bridge", "Bridge", "Bridge"],
     changes=["Each part is written once and the song order sings it as your copy does; the small difference the second time is in the notes."], check=[])
song(17, "Hark! The Herald Angels Sing",
     [P("Verse 1", "Hark! the herald angels sing\n\"Glory to the newborn King!", "Peace on earth and mercy mild\nGod and sinners reconciled\"",
        "Joyful, all ye nations rise\nJoin the triumph of the skies", "With angelic hosts proclaim\n\"Christ is born in Bethlehem\""),
      P("Chorus", "Hark! the herald angels sing\n\"Glory to the newborn King!\""),
      P("Verse 2", "Christ by highest Heav'n adored\nChrist the everlasting Lord!", "Late in time behold Him come\nOffspring of a Virgin's womb",
        "Veiled in flesh the Godhead see\nHail the incarnate Deity", "Pleased as man with man to dwell\nJesus, our Emmanuel"),
      P("Verse 3", "Hail the Heav'n-born Prince of Peace!\nHail the Son of Righteousness!", "Light and life to all He brings\nRis'n with healing in His wings",
        "Mild He lays His glory by\nBorn that man no more may die", "Born to raise the sons of earth\nBorn to give them second birth")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus"],
     changes=["The refrain typed after each verse is written once (Chorus) and the song order brings it back."],
     check=["Verse 1: your copy says \"With angelic hosts proclaim\"; the hymn is usually sung \"With th'angelic host proclaim\". Left as typed."])
song(18, "Oke Nla Nla (Have Traveled Around)",
     [P("Verse 1", "Have traveled around\nFar and near", "High and low, looked around\nOn the mountain, in the valley", "Across the ocean, across the seas"),
      P("Verse 2", "A o Riri, A o Gbori\n(Never seen, nor heard before)", "Iru yin ko si, akawe yin s'owon\n(No one like you, no comparison to you)",
        "E ga fio fio fio fio fio\n(You are tall so tall)", "Giga yin oo, ko la fiwe\n(Your greatness is incomparable)"),
      P("Chorus", "Oke nla nla, oke wewe\n(Great mountains, smaller mountains)", "Iji lile, ko le duro niwaju re\n(Powerful storms cannot stand before you)",
        "Olorun, be ti Tobi to o\n(God, you are so great)", "E Tobi, Oluwa\n(You are great Lord)"),
      P("Chorus 2", "All mountains great or small\nStrong and fearful storms can never stand before you oh my God", "How great you are\nHow great you are")],
     None,
     changes=["Your four copies (\"Have traveled around\", \"A o Riri, A o Gbori\", \"OKE NLA NLA\", \"All mountains great or small\") are the same song: made into one, titled by the chorus with your first words in brackets.",
              "Each Yoruba line has its English meaning under it (they were on the same line)."],
     check=[])
song(19, "Have You Seen the Lord Fail",
     [P("Chorus", "Have you seen the Lord fail?\nNo", "You won't fail me\nNo, no", "You don't know how to fail",
        "Have you seen the Lord fail\nNo no no no no no no no no")],
     merge=[20],
     changes=["Your two copies are the same short song: made into one; the last slide is from the second copy."], check=[])

# merged songs leave the batch
for k in sorted([15, 20], reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("⁠", "")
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
json.dump(B, open(os.path.join(HERE, "batch-8.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs")
