"""The hand corrections for batch 9, applied on top of draft.py's automatic draft (python draft.py 9 --size 19).
Three long drafted items are left for the next batch (POSTPONED below): they are taken out of batch-9.json,
their files are NOT added to done_files, so the next draft picks them up again.
Run: python patch_batch9.py  -> rewrites batch-9.json. Every word still has to pass verify_words.py.
Re-running it needs a fresh draft (python draft.py 9 --size 19), before batch 9 is added to progress.json."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-9.json"), encoding="utf-8"))
assert len(B) == 19 and B[0]["from"] == ["6. he anyi n'eme bu ihe mmuo.pro"], "batch-9.json is not the expected draft"
POSTPONED = [11, 16, 17]
assert B[11]["from"] == ["Here’s my victory dance oh.pro"] and B[16]["from"] == ["Hey.pro"]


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


JL = "Jehovah, I will lift Him higher"
song(0, "He Anyi N'eme Bu Ihe Mmuo (What We Are Doing Is Spiritual)",
     [P("Chorus", "He anyi n'eme bu ihe mmuo\n(What we are doing is spiritual)", "Onye anyi na achuru aja bu oke mmuo")],
     changes=["The number \"6.\" taken out of the title; the English meaning (a part name) is under line 1; the empty slide removed."],
     check=["The first word may be cut off in your copy (\"he anyi...\": \"Ihe anyi\"?). Left as typed: please confirm."])
song(1, parts=[P("Chorus", "He has given me victory\nI will lift Him higher", JL), P("Verse 1", "He has given favour\nI will lift Him higher", JL),
               P("Bridge", "Higher, higher\nHigher higher", JL)],
     order=["Chorus", "Verse 1", "Bridge", "Chorus"],
     changes=["Your two copies are the same song: made from the fuller one, in normal capitals; the song order sings it as that copy does."], check=[])
song(2, parts=[P("Chorus", "He is exalted, the King is exalted on high\nI will praise Him", "He is exalted, for ever exalted\nAnd I will praise His name!"),
               P("Verse 1", "He is the Lord, for ever His truth shall reign\nHeaven and earth rejoice in His holy name"),
               P("Tag", "He is exalted, the King is exalted on high")],
     order=["Chorus", "Verse 1", "Tag"],
     details={"author": "Twila Paris", "artist": "Twila Paris", "publisher": "StraightWay Music, Mountain Spring Music", "year": 1985, "number": 17827},
     changes=["Writer, publisher, year and CCLI number from hymnary.org. Lines joined so each line is one sung phrase."], check=[])
song(3, parts=[P("Chorus", "He is Lord, He is Lord\nHe has risen from the dead and He is Lord", "Every knee shall bow, every tongue confess\nThat Jesus Christ is Lord"),
               P("Chorus 2", "You're my Lord, You're my Lord\nYou have risen from the dead and You're my Lord",
                 "And my knee shall bow and my tongue confess\nThat Jesus Christ is my Lord"),
               P("Chorus 3", "Siya ay Diyos, Siya ay Diyos\nSiya'y nabuhay na muli at Siya ay Diyos", "Lahat ay luluhod, lahat ay magsasabi\nNa si Hesus ay Diyos",
                 notes=["In Tagalog"])],
     changes=["Your two copies are the same: made from the one with 2-line slides."], check=[])
song(4, "He Is the King of Kings",
     [P("Chorus", "He is the King of King\nHe is the Lord of lords", "His name is Jesus Jesus Jesus Jesus\nJesus", "He is the Lord")],
     changes=["Normal capitals (\"JESUS\")."],
     check=["Your copy says \"He is the King of King\" (\"kings\"?). Left as typed on the slide: please confirm."])
song(5, parts=[P("Chorus", "He walked where I walked\nHe walked where I walked", "He stood where I stand\nHe stood where I stand", "He felt what I feel\nHe felt what I feel",
                 "He understands\nHe understands", "He knows my frailty\nHe knows my frailty", "Shared my humanity\nShared my humanity",
                 "Tempted in every way\nTempted in every way", "Yet without sin\nYet without sin", "God with us\nSo close to us", "God with us Emmanuel")],
     check=[])
LY = "Love You so much, Jesus\nLove You so much"
song(6, "Love You So Much (Hear These Praises)",
     [P("Chorus", "Hear this praises from a grateful heart\nEach time I think of You the praises start"), P("Tag", LY),
      P("Chorus 2", "Lord, I love You, my soul sings\nIn Your presence carried on Your wings"),
      P("Verse 1", "How my soul longs for you\nLongs to worship You forever", "In Your power and majesty\nLift my hands, lift my heart",
        "Lift my voice towards the heavens\nFor You are my sun and shield")],
     ["Chorus", "Tag", "Chorus 2", "Tag", "Verse 1", "Chorus", "Tag", "Chorus 2", "Tag"],
     details={"author": "Russell Fragar", "artist": "Hillsong Worship", "publisher": "Hillsong Music Publishing", "year": 1996, "number": 2195276},
     changes=["Real title Love You So Much (Russell Fragar, Hillsong; from WorshipTogether and PraiseCharts), with the first words in brackets.",
              "Each part is written once and the song order sings it as your copy does."],
     check=["Your copy says \"Hear this praises\" (the published song: \"Hear these praises\"). Left as typed on the slide: please confirm."])
song(7, "Heaven and Earth Is Singing",
     [P("Chorus", "Heaven and earth is singing, oh\nThe mighty chorus, Hallelujah", "Nigeria is singing, singing oh\nThe mighty chorus, Hallelujah",
        "Africa is singing oh\nThe mighty chorus, Hallelujah", "Creation is singing, oh\nThe mighty chorus, Hallelujah"),
      P("Verse 1", "Jesu, iwo l'oni ogo o\n(Jesus, the Glory belongs to You)\nHallelujah, Hallelujah", "Awon angeli ti n k'orin\n(The Angels are singing)\nHallelujah!",
        "Awon angeli ti n k'orin, Hosanna\n(The Angels are singing, Hosanna)\nHosanna!")],
     None,
     changes=["\"Heaven and earth is singing\" and \"Jesu, iwo l'oni ogo o\" are the same song (the second is its verse): made into one. Each Yoruba line has its English meaning under it."],
     check=[])
song(8, "Heaven Is Your Throne (Yahweh, We Praise You)",
     [P("Verse 1", "Heaven is your throne\nThe earth is your footstool", "Your power displayed\nNo one compares to you", "We hallow your name\nFearful are you in praise",
        "Yet in all your glory\nYou poured your love on me", "I don't need to worry\nYou carry my burdens", "I'm called by your name\nThis is why I praise You"),
      P("Chorus", "Yahweh Yahweh Yahweh\nWe praise You"),
      P("Bridge", "There's no measure to your goodness\nThere's no measure to your love")],
     ["Verse 1", "Chorus", "Chorus", "Chorus", "Chorus", "Bridge"],
     changes=["Your four copies are the same song: made from the one with 2-line slides; the chorus typed 4 times is written once and sung 4 times by the song order."],
     check=[])
song(9, parts=[P("Chorus", "Heaven speaks of your glory\nHallelujah", "And the earth of your beauty\nHallelujah", "Your love is new every morning\nHallelujah",
                 "And your faithfulness is ever sure\nHallelujah"),
               P("Verse 1", "I say, heavens speak of your glory\nAnd the earth of your beauty", "Your love is new every morning\nAnd your faithfulness is ever sure"),
               P("Bridge", "You are great and mighty God\nSo greatly to be praised", "Beautify in all situation\nYou are the joy of the whole world")],
     changes=["Parts named; one-line slides joined."], check=["\"Beautify in all situation\" is left as typed: please confirm."])
song(10, parts=[
    P("Verse 1", "Here before Your throne\nMost holy, Almighty God", "Loving Father, loving us all\nTo You we pour our loving song"),
    P("Chorus", "Hallowed be Your name\nGreat and mighty God", "Hallowed be Your name\nAll-sufficient God", "Hallowed be Your name\nShepherd of my soul",
      "Hallowed be Your name"),
    P("Vamp", "Hallowed be Your name, God\nHallowed be Your name", "Great and mighty God\nHallowed be Your name", "All-sufficient God\nHallowed be Your name",
      "Shepherd of my soul\nHallowed be Your name", "Hallowed be Your name\nHallowed be Your name", "All-sufficient God, oh\nAll-providing God",
      "The miracle worker\nMy healer, my helper, oh", "Hallowed be Your name\nGreat and mighty God",
      "Hallowed be Your name (Your throne is forever, You reign)\nAll-sufficient God (and forever You are King)", "Hallowed be Your name\nShepherd of my soul",
      "My Jesus, my Jesus\nMy helper", "Wonderful\nMy counselor", "My keeper (hallowed be Your name)\nLifter of my head", "Your name, Your name\nHallowed be Your name",
      "Hallowed be Your name\nOh, my Father, my Jesus", "Hallowed be Your name", notes=["Leader's ad lib; the choir answers \"Hallowed be Your name\""])],
    order=["Verse 1", "Verse 1", "Chorus", "Vamp"],
    changes=["The verse typed twice is written once and sung twice by the song order; the 22 empty slides removed; the long ad lib is the Vamp, with repeated \"Hallowed be Your name\" slides typed once."],
    check=[])
song(12, "He's Alive, Amen", [P("Chorus", "He's Alive Amen\nHe's alive", "Jesus is alive forever\nHe's alive Amen")],
     changes=["The dots taken out of the title."], check=[])
song(13, "O Dara (He's Been Good to Us Tonight)",
     [P("Verse 1", "He's been good to us tonight, has He been good?\nHave you been blessed tonight?", "So does He deserve a \"Thank You\"?", notes=["Leader"]),
      P("Chorus", "O dara, o dara\nO dara, o dara", "For the Lord is good, and His mercy endureth forever\nO dara")],
     changes=["The leader's opening words are Verse 1 (notes: Leader); the chorus line split across two lines is one line; normal capitals (\"O darA\")."],
     check=[])
song(14, "He's Turned My Mourning Into Dancing Again", check=[])
song(15, parts=[P("Verse 1", "He's worthy, God's worthy\nAlmighty Creator", "Alpha, Omega, Beginning and the End\nHoly, holy, Lord God Almighty", "Which was and is\nAnd is to come"),
                P("Chorus", "Hallelujah\nHallelujah"),
                P("Verse 2", "Blessing and glory\nWisdom and power", "God of my rock\nIn Him will I trust",
                  "My strong tower and my refuge\nSavior, Deliverer and Soon Coming King")],
     order=["Verse 1", "Verse 1", "Chorus", "Chorus", "Verse 2", "Chorus", "Chorus"],
     changes=["Your two copies are the same song: made from the fuller one; each part is written once and the song order sings it as that copy does."],
     check=["Your other copy sings \"Who was and is\" and \"Blessings and glory\". I used \"Which was and is\" / \"Blessing and glory\". Please confirm."])
song(18, "Higher (I Lift My Jesus Higher)", [P("Chorus", "Higher\nHigher Everyday", "I lift my Jesus higher\nEveryday")], check=[])

# the postponed items leave this batch (their files stay undone, for the next batch)
for k in sorted(POSTPONED, reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("⁠", "").replace("‎", "")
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
json.dump(B, open(os.path.join(HERE, "batch-9.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs (3 postponed to the next batch)")
