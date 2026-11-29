"""The hand corrections for batch 15, applied on top of draft.py's automatic draft (python draft.py 15 --size 20).
LEFT_OUT files are not copied (their files go into done_files and progress.json "not_copied", with a review note).
Run: python patch_batch15.py  -> reads the saved draft batch-15-draft.json and rewrites batch-15.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-15-draft.json"), encoding="utf-8"))
assert len(B) == 20 and B[0]["from"] == ["I’ll be Here.pro"], "batch-15-draft.json is not the expected draft"
assert B[2]["from"][0] == "4. I'll praise in the valley.pro" and B[19]["from"] == ["You have done what no man can.pro"]
LEFT = {2: "another copy of \"Praise (As Long As I'm Breathing)\" (batch 3), not copied twice; it has the bridge and second verse, "
           "which the v2 song does not have (listed in REVIEW.md, batch 15)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"I'll praise in the valley\" (4 copies) is Elevation Worship's \"Praise\", which is already in v2 as \"Praise (As Long As I'm "
          "Breathing)\" (batch 3), so it was not copied twice. These copies have the bridge (\"I'll praise in the valley...\") and the "
          "second verse (\"I'll praise when I feel it...\"), which the v2 song does not have. The v2 song was changed in ProPresenter on "
          "27 Nov, so I left it alone: tell me if I should add the bridge and second verse to it, or add them in ProPresenter."]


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


# 0 -----------------------------------------------------------------------------------------------------------
song(0, "I'll Be Here",
     [P("Chorus", "I'll be here, worshiping\nAll of the days of my life", "I'll be here, lifting hands\nEven when it isn't easy",
        "I'll be here, bowing down\nAll of the days of my life", notes=["", "Sung 5 times in your copy"])], None,
     changes=["Your copy typed the \"lifting hands\" lines 5 times, split across slides: written once, with \"Sung 5 times\" in the notes.",
              "\"I'll be here\" and the word after it on one line; normal capitals."],
     check=["Your copy has only these lines. Is the rest of the song (verses) missing?"])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "I'll Just Say Yes",
     [P("Verse 1", "I'll just say yes\nYou lead the way", "I'm not afraid of what it means for me to say\nThat this life You gave is not my own",
        "I'm trusting You to hear my yes and lead me on", notes=["Solo"]),
      P("Chorus", "Yes Lord, yes Lord, my life is Yours\nYes Lord, yes Lord, my life is Yours"),
      P("Verse 2", "I'll just say yes (yes Lord)\nYou lead the way (yes Lord)", "I'm not afraid of what it means for me to say\n(That this life You gave) this life You gave",
        "(Is not my own) is not my own\nI'm trusting You to hear my yes and lead me on", notes=["Choir; the words in brackets are the echo"]),
      P("Bridge", "And there is peace when I say yes\nI might not see it now but You save the best", "For all who trust You and obey\nThere is an answer, no more delay"),
      P("Tag", "I'll just say yes, yes Lord\nYes Lord, yes Lord, my life is Yours", "Yes Lord, yes Lord, my life is Yours")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Tag"],
     details={"artist": "Brian Courtney Wilson"},
     changes=["Your copy's parts kept (Verse: Solo became Verse 1 with \"Solo\" in the notes; Verse: Choir became Verse 2); the order of your copy saved as the song order.",
              "Two empty slides in the bridge left out (no instrumental was marked); the bridge's single lines put two to a slide."],
     check=["Your copy had two empty slides after the bridge. If the band plays a break there, tell me and I will add an Instrumental slide."])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "I'll Sing Your Praise (Kosobabire)",
     [P("Pre-Chorus", "I'll sing Your praise\nYour praise", "I'll dance and lift You high\nHigh, high",
        notes=["Second line: Response", "Second line: Response"]),
      P("Chorus", "Kosobabire\nKosi, kosi", "Komasobabire\nKosi, kosi", "Laye yi ati lorun, Jesu mi\nKosobabire",
        "Kosoba, Kosobabire\nKosi, kosi", notes=["", "", "", "Then \"Komasobabire, kosi kosi\" again"]),
      P("Verse 1", "Your love is so great\nYou are merciful and gracious", "You redeem my soul\nFrom every destruction"),
      P("Bridge", "You mean so much to me, Jesus\nNo one like You", "No one like You\nNo one like You")],
     ["Pre-Chorus", "Chorus", "Verse 1", "Pre-Chorus", "Bridge"],
     changes=["The \"(Response)\" labels moved to the notes; the second \"Komasobabire\" slide written once, with a note.",
              "The parts named by the lyrics and the order of your copy saved as the song order; \"You\" with a capital for the Lord."],
     check=["The first time your copy has \"I'll dance and lift You high\", the second time \"I will dance...\". I used \"I'll\".",
            "The part names (Pre-Chorus, Chorus, Verse 1, Bridge) are my reading of your copy: tell me if they are wrong."])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "I'm Amazed (Obinigwe)",
     [P("Verse 1", "I'm amazed by what You do\nI'm amazed", "You came through for me\nEven in my darkest moment", "Baba, You lit up my world"),
      P("Verse 2", "I'm amazed by how You care\nI'm amazed", "You're so full of love\nYou've been good", "From distant past\nAnd yet, You're still doing good"),
      P("Chorus", "Obinigwe, Obinigwe\nObinigwe", "Obinigwe (The one who lives in the heavens)\nYou have done me well"),
      P("Bridge", "Two, four, seven, every day You come\nYou come through for me", "I had no essence, had no meaning\nLord, You showed up for me",
        "What did I do to deserve this kind of love\nWhat did I do to sit at Your right hand?", "What did I do to deserve this kind of love o")], None,
     changes=["Made from the longer copy (normal capitals; it had capitals on most words); the meaning of \"Obinigwe\" and \"You have done me well\" from the other copy.",
              "The parts named by the lyrics; your copies show no order."],
     check=["The part names (Verse 1, Verse 2, Chorus, Bridge) are my reading of your copies, which had one part each.",
            "\"Two, four, seven\" (24/7) is typed as words in both copies; tell me if the screens should show \"24/7\"."])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "I'm the One That You Love",
     [P("Verse 1", "I'm the one that You love\nI'm the one that You've saved", "Jesus I am here to say\nThank You",
        "For everything You have done\nFor the battles You have won", "Oh Lord I am here to say\nThank You"),
      P("Chorus", "Thank You Jesus\nThank You Jesus", "For how You love me Lord\nI am here to say", "Thank You\nI am here to say\nThank You"),
      P("Verse 2", "I'm the one that You love\nI'm the one that You've saved", "Jesus I am here to say\nThank You",
        "For not letting me to fall\nFor leading me by the hand", "I am here to say\nThank You"),
      P("Chorus 2", "Thank You Jesus\nThank You Jesus", "For all You've done Lord\nI am here to say", "Thank You\nI am here to say\nThank You")], None,
     changes=["Your copy's one part named by the lyrics: Verse 1, Chorus, Verse 2, Chorus 2 (the second chorus has one different line).",
              "\"I and here to say\" typed for \"I am here to say\": put right; \"You\" with a capital for the Lord."],
     check=["\"For not letting me to fall\": kept as typed. Tell me if it should be \"For not letting me fall\"."])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "I'm Too Oiled to Fail",
     [P("Chorus", "I'm too oiled to fail\nI'm too oiled to fall", "I'm too oiled to be small\nI'm too oiled to be bound",
        "I'm too oiled to fear\nI'm too oiled to faint", "I'm too oiled to be caged\nI'm too oiled to be stopped",
        "He anoints me with oil\nMy cup runs over", "He anoints you with oil\nYour cup runs over"),
      P("Verse 1", "The Spirit of the Lord is upon me\nHe has anointed me, to preach the good news",
        "The Spirit of the Lord is upon me\nHe has anointed me, to set the captives free",
        "The Spirit of the Lord is upon me\nHe has anointed me, to mend the broken hearts",
        "The Spirit of the Lord is upon me\nHe has anointed me, to give beauty for ashes"),
      P("Bridge", "He anoints me with oil\nMy cup runs over", "All over you\nThe oil is flowing", "The oil is flowing (the oil is flowing)",
        "You anoint me with oil\nMy cup runs over")], None,
     changes=["The two \"Refrain\" parts named by the lyrics (Verse 1 and Bridge); their empty first slides left out.",
              "A stray \"?\" after \"(The oil is flowing)\" taken out; \"asheS\" put right."],
     check=["The part names (Chorus, Verse 1, Bridge) are my reading of your copy, which called two parts \"Refrain\". Your copy shows no order."])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "Trading My Sorrows",
     [P("Chorus", "I'm trading my sorrows\nI'm trading my shame", "I'm laying them down for the joy of the Lord",
        "I'm trading my sickness\nI'm trading my pain", "I'm laying them down for the joy of the Lord",
        "Yes Lord, yes Lord, yes yes Lord\nYes Lord, yes Lord, yes yes Lord", "Yes Lord, yes Lord, yes yes Lord, Amen"),
      P("Verse 1", "I am pressed but not crushed\nPersecuted not abandoned", "Struck down but not destroyed\nI am blessed beyond the curse",
        "For His promise will endure\nThat His joy's gonna be my strength", "Though the sorrow may last for the night\nHis joy comes with the morning")],
     ["Chorus", "Verse 1", "Chorus", "Verse 1"],
     details={"author": "Darrell Evans", "artist": "Darrell Evans", "publisher": "Integrity's Hosanna! Music", "year": "1998", "number": "2574653"},
     changes=["Your copy typed the chorus and verse twice (the second verse as one 8-line slide): each written once, sung twice by the song order.",
              "The title slide and an empty slide left out; the verse's lines regrouped so no phrase is split between slides.",
              "Writer, publisher, year and CCLI number from PraiseCharts."],
     check=["Your copy has \"That His joy's gonna be my strength\"; the published words are usually \"And His joy's...\". I kept your copy's word."])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "Imela Chineke Mu O (Thank You My God)",
     [P("Chorus", "Imela Chineke mu o\n(Thank you my God)", "Imela Onye nwem o\n(Thank you my Owner)",
        "Imela Chineke, Onye na eme nma\n(Thank you Lord, our good God)", "Nna imela ooo\n(Father thank you)")], None,
     changes=["The English meaning \"(Thank you my God)\" was a part name in your copy: put under the first line like the others; a missing \")\" added."],
     check=["Your copy has only these four slides. Is the rest of the song missing?"])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "Imela Ooo, Chineke Imela",
     [P("Chorus", "Imela ooo\nChineke imela")], None,
     changes=["Normal capitals."],
     check=["Your file is named \"Imela Imela Imela Okaka Imela C...\", but the slide has only \"Imela ooo, Chineke imela\". Is the rest of the song missing?",
            "It may be the same song as \"Imela Ooo (Thank You Lord)\": tell me if they should be one."])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Imela Ooo (Thank You Lord)",
     [P("Chorus", "Imela ooo (thank You Lord)\nImela ooo", "Imela ooo\nImela oo")], None,
     changes=["The space before the bracket put right."], check=[])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Immortal, Invisible, God Only Wise",
     [P("Verse 1", "Immortal, invisible, God only wise\nIn light inaccessible hid from our eyes",
        "Most blessed, most glorious, the Ancient of Days\nAlmighty, victorious, Thy great name we praise"),
      P("Verse 2", "Unresting, unhasting, and silent as light\nNor wanting, nor wasting, Thou rulest in might",
        "Thy justice like mountains high soaring above\nThy clouds, which are fountains of goodness and love"),
      P("Verse 3", "To all life Thou givest, to both great and small\nIn all life Thou livest, the true life of all",
        "We blossom and flourish as leaves on the tree\nAnd wither and perish, but naught changeth Thee"),
      P("Verse 4", "Great Father of glory, pure Father of light\nThine angels adore Thee, all veiling their sight",
        "All laud we would render, O help us to see\n'Tis only the splendor of light hideth Thee")],
     ["Verse 1", "Verse 2", "Verse 3", "Verse 4", "Verse 1"],
     details={"author": "Walter Chalmers Smith"},
     changes=["The 4 verses each written once; your copy sings Verse 1 again at the end, saved as the song order.",
              "The last line of Verse 4 was lost after its apostrophe (only the \"'\" was left on a slide, and \"All laud we would render...\" "
              "was a part name): restored from hymnary.org (\"'Tis only the splendor of light hideth Thee\"; the new words are in added_words).",
              "Words checked against hymnary.org (\"naught\" as there and in the second copy); commas and semicolons at line ends taken out."],
     check=["hymnary.org's text has \"All praise we would render\"; your copy has \"All laud we would render\" (Smith's older wording). I kept \"laud\"."],
     added=["Tis", "splendor", "hideth"])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Odigi Onye (In All the Earth)",
     [P("Verse 1", "In all the earth, no one like You\nYou are good, You are great", "In all the earth, no one like You\nYou are good, You're the great and mighty God"),
      P("Verse 2", "Ancient of Days, we give You praise\nYou are good, You are great", "Ancient of Days, we give You praise\nYou are good, You're the great and mighty God"),
      P("Chorus", "Odigi onye gi na ya na chi eze\n(There is no one with whom You are ruling with, oh King)",
        "Onwe gi onye gi na ya na chi n'eligwe\n(There is no one with whom You are ruling with in heaven)",
        "You're the King of kings\nAnd the Lord of lords", "Eze agu n'echemba\n(Oh King, the tiger that protects a nation)",
        notes=["", "Your copy sings these two slides twice"])],
     ["Verse 1", "Verse 1", "Verse 2", "Verse 2", "Chorus"],
     changes=["Your copy's \"Sing 2x\" parts became the song order (each verse twice); its empty slides left out.",
              "Short lines joined into whole phrases; each Igbo line and its English meaning on one slide; \"You\" with a capital for the Lord."],
     check=["Title: your file was \"ODIGI ONYE – Lyrics\"; I used \"Odigi Onye (In All the Earth)\". Tell me the song's real title if you know it."])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "In Christ Alone",
     [P("Verse 1", "In Christ alone my hope is found\nHe is my light, my strength, my song", "This Cornerstone, this solid ground\nFirm through the fiercest drought and storm",
        "What heights of love, what depths of peace\nWhen fears are stilled, when strivings cease!", "My Comforter, my All in All\nHere in the love of Christ I stand"),
      P("Verse 2", "In Christ alone, who took on flesh\nFullness of God in helpless babe", "This gift of love and righteousness\nScorned by the ones He came to save",
        "Till on that cross as Jesus died\nThe wrath of God was satisfied", "For every sin on Him was laid\nHere in the death of Christ I live"),
      P("Verse 3", "There in the ground His body lay\nLight of the world by darkness slain", "Then bursting forth in glorious day\nUp from the grave He rose again!",
        "And as He stands in victory\nSin's curse has lost its grip on me", "For I am His and He is mine\nBought with the precious blood of Christ"),
      P("Verse 4", "No guilt in life, no fear in death\nThis is the power of Christ in me", "From life's first cry to final breath\nJesus commands my destiny",
        "No power of hell, no scheme of man\nCan ever pluck me from His hand", "Till He returns or calls me home\nHere in the power of Christ I'll stand")], None,
     details={"author": "Keith Getty, Stuart Townend", "publisher": "Thankyou Music", "year": "2001", "number": "3350395"},
     changes=["The two copies are the same: the 16 slides made 4 verses.", "Dashes and punctuation at line ends taken out; \"In Christ alone! – who\" made \"In Christ alone, who\".",
              "Writers, publisher, year and CCLI number from hymnary.org."],
     check=[])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "In Humble Adoration",
     [P("Verse 1", "In humble adoration we bow before Your throne\nAs we come before Your presence we honour You alone",
        "So we lift up our voices as trumpets heralding You\nYou are the King of glory so this is what we do"),
      P("Chorus", "We worship You today\nFather how we love You today", "And we worship You\nJust because of who You are"),
      P("Vamp", "We worship You today\nWe honour You today", "We love You today\nWe seek Your face today", "We need You today\nHosanna today")],
     ["Verse 1", "Chorus", "Verse 1", "Vamp"],
     changes=["Your copy's 4-to-6-line slides made 2-line slides; the verse, typed twice, written once and sung twice by the song order.",
              "The \"o-o-o-o-o-o-o-o-o-h\" line left out (a sung \"ooh\", not words); \"You\" with a capital for the Lord."],
     check=["The part names (Verse 1, Chorus, Vamp) are my reading of your copy, which had one part."])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "In Moments Like These",
     [P("Verse 1", "In moments like these, I sing out a song\nI sing out a love song to Jesus", "In moments like these, I lift up my hands\nI lift up my hands to the Lord"),
      P("Chorus", "Singing, \"I love You, Lord\"\nSinging, \"I love You, Lord\"", "Singing, \"I love You, Lord\"\nI love You")], None,
     details={"author": "David Graham", "publisher": "C.A. Music", "year": "1980", "number": "10082"},
     changes=["Your copy's first part named Verse 1. Writer, publisher, year and CCLI number from hymnary.org."], check=[])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "In Your Presence (That's Where I Belong)",
     [P("Chorus", "In Your presence, that's where I belong\nIn Your presence, O Lord my God",
        "Seeking Your face, touching Your grace\nIn the cleft of the Rock, in Your presence O God",
        "In Your presence, that's where I am strong\nIn Your presence, that's where I belong"),
      P("Verse 1", "I want to go where the rivers cannot overflow me\nWhere my feet are on the rock",
        "I want to hide where the blazing fire cannot burn me\nIn Your presence O God"),
      P("Verse 2", "I want to hide where the flood of evil cannot reach me\nWhere I'm covered by the blood",
        "I want to be where the schemes of darkness cannot touch me\nIn Your presence O God"),
      P("Bridge", "You are my firm foundation\nI trust in You all day long", "I am Your child and Your servant\nAnd You are my strength and my song",
        "You're my song", notes=["", "", "Then the Chorus's \"Seeking Your face\" slide, then the Tag"]),
      P("Tag", "In Your presence")], None,
     changes=["Lines from a lyrics website's \"You might also like\" list (other artists' song names) taken out: they were typed into the song.",
              "The short half-lines joined into whole phrases, two to a slide; the parts named by the lyrics."],
     check=["The part names (Chorus, Verse 1, Verse 2, Bridge, Tag) are my reading of your copy, which had one part. Your copy shows no order.",
            "No writer could be confirmed online."])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "In Your Presence I Am Content",
     [P("Chorus", "In Your presence I am content\nIn Your presence I am content",
        "In Your presence there is light\nExpressions of Your life\nRevelations of Your power and might",
        "In Your presence I can bring\nMy love song offering\nI'm in the presence of my King",
        notes=["", "", "At the end your copy sings this slide, the slide before, then this slide again"])],
     ["Chorus", "Chorus"],
     changes=["Your copy typed the song twice and its ending again: written once, sung twice by the song order, with a note for the ending.",
              "The lines regrouped so each slide ends at the end of a phrase."],
     check=["Writers could not be confirmed online (some sites name Chris Bowater, others other writers)."])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "Incredible Can't Describe",
     [P("Verse 1", "Incredible can't describe just how awesome You are\nAnd awesome's not enough to show how incredible You are"),
      P("Chorus", "Ah ah, ah, ah, ah, ah, ah\nThat's how great You are"),
      P("Bridge", "You lift me high, You stretch me wide\nI am greater because of You", "You lift me high, You stretch me wide\nI am bigger because You")],
     ["Verse 1", "Verse 1", "Chorus", "Bridge", "Chorus", "Bridge"],
     changes=["The sung order from the longest copy (the first lines twice, then chorus and \"You lift me high\" twice) saved as the song order.",
              "\"You\" with a capital for the Lord; normal capitals."],
     check=["\"I am bigger because You\": two copies type it this way. Should it be \"because of You\"?"])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "Is There Anything You Cannot Do (Alewileshe)",
     [P("Verse 1", "Is there anything You cannot do\nIs there anything too hard for You", "There's no mountain You cannot move\nAlewileshe",
        "Lord is there any sick You cannot heal\nIs there any burden You cannot lift", "There's no battle You cannot win\nOh God, You are Alewileshe"),
      P("Chorus", "My Father, my Maker\nYou never fail me", "My Cover, strong tower\nYou never fail me",
        "You have done what no man can do\nAlewileshe, Aleshelewi")], None,
     changes=["Title from the first line (your file was named \"You have done what no man can\"); the one part named by the lyrics.", "\"′\" typed for an apostrophe put right."],
     check=["The part names (Verse 1, Chorus) are my reading of your copy, which had one part. Your copy shows no order.",
            "Please confirm the spellings \"Alewileshe\" and \"Aleshelewi\"."])

# the left-out copies leave this batch
for k in sorted(LEFT, reverse=True):
    del B[k]


def tidy(line):
    s = line.replace("{", "(").replace("}", ")").replace("′", "'").replace("⁠", "").replace("‎", "")
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"\)\)+", ")", s)
    s = re.sub(r"[,;.:]+\)", ")", s)
    s = re.sub(r"[,;.]\s*\(", " (", s)
    s = re.sub(r"(\w)\(", r"\1 (", s)
    for w in ("God", "Lord", "Jesus", "Jehovah", "Adonai", "Elohim", "Chineke", "Olorun", "Oluwa"):
        s = re.sub(r"\b" + w.lower() + r"\b", w, s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = re.sub(r"[,;:.–-]+$", "", s).rstrip()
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
json.dump(B, open(os.path.join(HERE, "batch-15.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-15-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (1 not copied: a second copy of an earlier song)")
