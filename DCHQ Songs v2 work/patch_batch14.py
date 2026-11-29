"""The hand corrections for batch 14, applied on top of draft.py's automatic draft (python draft.py 14 --size 20).
Run: python patch_batch14.py  -> reads the saved draft batch-14-draft.json and rewrites batch-14.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-14-draft.json"), encoding="utf-8"))
assert len(B) == 20 and B[0]["from"][0] == "I will lift up my voice.pro", "batch-14-draft.json is not the expected draft"
assert B[9]["from"] == ["verse 3.pro", "You Are the Great and Mighty God.pro", "Heaven sings of your glory.pro"]
assert B[19]["from"] == ["Ikóng kóng kóng kóng.... Ikóng.pro"]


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
song(0, "I Will Lift Up My Voice",
     [P("Verse 1", "I will lift up my voice\nI will joyfully sing", "Not for what You have done\nBut for who You are",
        "You are the reason I sing\nMelody in my heart", "You are the song that I sing\nI will praise You Lord"),
      P("Chorus", "He reigns, He reigns\nHe reigns, He reigns", "Forevermore\nForevermore")], None,
     changes=["Made from the first copy, which is typed more carefully and has the whole chorus."],
     check=["Your two copies differ: the second has \"I'll joyfully sing\", \"Not for what You have done for me\", "
            "\"But for whom You are\", and swaps the \"reason\" and \"song\" lines. I kept the first copy. Tell me if your team sings it the other way.",
            "No writer could be confirmed online, so the title is the first line."])

# 1 -----------------------------------------------------------------------------------------------------------
song(1, "I Will Never Be Ungrateful to You Lord",
     [P("Chorus", "I will never be ungrateful to You Lord\nI will never be ungrateful to You Lord",
        notes=["Sung 5 times in your copy"])], None,
     changes=["Your copy typed the one line 5 times: written once, with \"Sung 5 times\" in the notes; full stops taken out."],
     check=["Your copy has only this one line. Is the rest of the song missing?"])

# 2 -----------------------------------------------------------------------------------------------------------
song(2, "I Will Praise Him",
     [P("Chorus", "I will praise Him\nI will praise Him", "I will praise Him\nForevermore")], None,
     changes=["\"Him\" with a capital for the Lord."], check=[])

# 3 -----------------------------------------------------------------------------------------------------------
song(3, "I Will Praise Him for Everlasting",
     [P("Chorus", "I will praise Him for everlasting\nEverlasting to everlasting"),
      P("Chorus 2", "A gam aja gi nma\nSi na-ebighebi, ebighebi ruo na-ebighebi", notes=["Igbo"])],
     ["Chorus", "Chorus", "Chorus 2"],
     changes=["The English slide was typed twice: written once, sung twice by the song order; the Igbo slide is Chorus 2."],
     check=["Your file is named \"I Will Praise Him From Everlasting\", but the slides sing \"for everlasting\". I used the slides' words in the title: tell me which is right."])

# 4 -----------------------------------------------------------------------------------------------------------
DANCE = "When you see me dance, I dance like a Winner Man"
OH = "Oh oh oh Winner Man, oh oh Winner Man"
song(4, "Winner Man (I Will Praise You Lord)",
     [P("Verse 1", "I will praise You Lord\nFor Your grace on my life", "You have blessed me oh Father\nNow I dance like a Winner Man"),
      P("Chorus", f"{DANCE}\n{DANCE}"),
      P("Vamp", f"{OH}\n{OH}"),
      P("Tag", "Come on, come on\nCan I hear you"),
      P("Outro", "Oh oh oh Winner Man")],
     ["Verse 1", "Verse 1", "Verse 1", "Verse 1", "Chorus", "Vamp", "Tag", "Verse 1", "Verse 1",
      "Chorus", "Chorus", "Chorus", "Vamp", "Vamp", "Vamp", "Vamp", "Outro"],
     changes=["Your copy typed the verse 6 times and the chorus lines up to 7 times: each part written once, and the sung order "
              "saved as the song order (the verse 4 times, chorus, \"oh oh oh\" lines, \"Come on\", the verse twice, then the dance line 3 times and the \"oh oh oh\" lines 4 times).",
              "The \"oh oh oh Winner Man\" lines made a Vamp so the long ending clicks through in order; \"Come on, come on\" is the Tag; the last line is the Outro."],
     check=["Your copy calls the verse \"Verse 1\" and \"Verse 2\", but both have the same words, so they are one part. Tell me if Verse 2 has other words.",
            "There is another song in the old library called \"Winner Man\" (\"Jesus is a winner man\"). It has different words, so it will be its own song."])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "I Will Praise You Oh My Saviour",
     [P("Chorus", "I will praise You, oh my Saviour\nI will praise You forever more")], ["Chorus", "Chorus"],
     changes=["The full stop in the middle of the line made a comma; the second, cut-off typing of the slide left out (sung twice by the song order)."],
     check=["Your copies have only these two lines. Is the rest of the song missing?"])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "I Will Sing of the Lord's Great Love",
     [P("Chorus", "I will sing of the Lord's great love forevermore\nWith my mouth I will shout for joy forevermore",
        notes=["One copy sings the first line twice"])], None,
     changes=["The capital-letter copy and the other copy made into one slide; the full stops taken out; \"Lord's\" with its apostrophe; \"forevermore\" as one word, as in the capital-letter copy."],
     check=["One copy sings the first line twice before the second; the other sings each line once. Tell me which is right."])

# 7 -----------------------------------------------------------------------------------------------------------
song(7, "I Will Sing of Your Mercy and Your Love",
     [P("Verse 1", "I will sing of Your mercy and Your love\nOf Your goodness and Your grace\nHallelujah"),
      P("Chorus", "Oh oh oh oh\nOh oh oh, glory to Your name", "I shout it loud\nGlory to Your name")],
     ["Verse 1", "Verse 1", "Chorus", "Chorus"],
     changes=["Your copy typed the first lines twice and the \"glory to Your name\" lines twice: each written once, sung twice by the song order.",
              "\"Your\" with a capital for the Lord."],
     check=["The second time through the chorus, your copy does not have the first \"Oh oh oh oh\" line. Tell me if that matters."])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "I Will Sing Unto the Lord a Joyful Song",
     [P("Chorus", "I will sing unto the Lord a joyful song\nI will praise His name\nFor the Lord is good")], None,
     changes=["The two slides made one; normal capitals."],
     check=["Your copy has only these lines. Is the rest of the song missing?"])

# 9 -----------------------------------------------------------------------------------------------------------
song(9, "You Are the Great and Mighty God",
     [P("Verse 1", "I will speak of Your glory\nI will show forth Your beauty", "If I dance, it should be enough\nAnd if I shout, it should be enough",
        "For You are the great and mighty King\nYou rule in every nation", "Oh, praise this holy God\nYou are worthy to be praised"),
      P("Verse 2", "You are Alpha and Omega\nI worship You today", "In You, I put my trust\nYour name, I will extol",
        "Heaven speaks of Your glory\nAnd the earth of Your beauty", "Your love is new every morning\nAnd Your faithfulness is ever sure"),
      P("Chorus", "For You are the great and mighty God\nSo worthy to be praised", "You're beautiful for all situation\nYou are the joy of the whole world"),
      P("Bridge", "Jesus, Jesus, Jesus\nYou are the joy of the whole world")],
     ["Verse 1", "Verse 2", "Chorus", "Bridge", "Bridge", "Chorus", "Bridge"],
     changes=["Made from the copy \"You Are the Great and Mighty God\", which has the parts named; its \"Verse 3\" and \"Outro\" "
              "(the same \"Jesus, Jesus, Jesus\" lines) became one Bridge, and the sung order saved as the song order.",
              "\"Your beautiful\" typed for \"You're beautiful\": put right (the word \"You're\" is in added_words).",
              "\"For\" at the start of the chorus as in 2 of the 3 copies; \"You\" and \"Your\" with capitals for the Lord."],
     check=["\"You're beautiful for all situation\": all 3 copies type \"Your beautiful\"; I made it \"You're\". Tell me if it should be \"all situations\".",
            "One copy (\"Heaven sings of your glory\") has \"Heaven sings\"; the other two have \"Heaven speaks\". I used \"speaks\".",
            "The longest copy (\"verse 3\") sings the first two slides twice and the \"Heaven speaks\" slides twice (the second time \"I say, heaven speaks...\"), and has no \"Jesus, Jesus, Jesus\" part. Tell me which order your team sings."],
     added=["You're"])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Ia Fo Mu Tieghe Nte Owo Etiede",
     [P("Chorus", "Ia fo mu tieghe nte owo etiede\n(Because You are not like how other people)", "Bo ekom\n(Receive praise, thanks)",
        "Halle halle hallelujah\nHalle halle hallelujah")], None,
     changes=["\"ekoM\" typed with a capital M put right; \"/\" in the English line made a comma; \"You\" with a capital for the Lord."],
     check=["Please confirm the spelling of the first line (\"Ia fo mu tieghe nte owo etiede\") and its English meaning."])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Ibu Chukwu Onyedike",
     [P("Verse 1", "Ibu Chukwu Onyedike\nIbu Chukwu Onye dinma"),
      P("Chorus", "Ibu Alpha na Omega mo\nOnye nbu na Onye Ikpazu", "N'ma lite na Ogbugbu\nYa Ka ji na si n'buchi mo"),
      P("Bridge", "Idiebube\nN'marama")],
     ["Verse 1", "Chorus", "Bridge", "Chorus"],
     changes=["Your copy typed the \"Alpha na Omega\" slides twice: they are the Chorus, written once and sung twice by the song order; "
              "the first slide is Verse 1 and \"Idiebube\" the Bridge."],
     check=["Your copy types the last line two ways: \"n'buchi mo\" and \"ni buchi mo\". I used \"n'buchi mo\".",
            "The part names (Verse 1, Chorus, Bridge) are my reading of your copy, which had one part: tell me if they are wrong."])

# 12 ----------------------------------------------------------------------------------------------------------
song(12, "Ibu O Lileanya (You Are My Strong Tower)",
     [P("Verse 1", "Ibu o lileanya\n(You are my strong tower)", "Papa na ibu ebe m zoro ndi mo\n(Father, You are where I hide from the enemy)",
        "Ebe ndabere mo o\n(My place of refuge)", "Okay gi bu onu na ekwuru mo oo\n(Your word is what You have spoken concerning me)"),
      P("Chorus", "Chineke mu, nke ikwu eziokwu\n(My God, who speaks the truth)", "I burum ihe niile\n(You are everything to me)",
        "Lord, I confess my love for You\nYou are all that I have"),
      P("Verse 2", "Okpara Chineke mo\n(Son of my God)", "Obi gi bu o lileanya\n(Your heart is a strong tower)",
        "Agu nche mba\n(Lion who protects the nation)", "Na gi kam zoro ndu mu\n(In You I hide my life)")],
     ["Verse 1", "Chorus", "Verse 1", "Chorus", "Verse 2", "Chorus"],
     changes=["Made from the copy with the English meanings; each Igbo line and its English meaning on one slide (the meanings were "
              "after a dash on the same line, which made the lines too long for the screens).",
              "The parts named by the lyrics, and the sung order from the other copy (first part twice, then the \"Okpara\" part) saved as the song order.",
              "A stray \"Thank you for watching\" line at the end of the other copy left out."],
     check=["Both copies type \"Okay gi bu onu na ekwuru mo oo\". Its English line says \"Your word...\", so the Igbo may be \"Okwu gi...\". Please confirm the Igbo words.",
            "Please confirm the spelling of \"Ibu o lileanya\" (\"You are my strong tower\"); the copies look as if they were typed from a video."])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Idi Ebube (You Are Glorious)",
     [P("Chorus", "Idi ebube\n(You are glorious)", "Idi omimi\n(You are mysterious)", "Idikwa itu anya\n(You are awesome)",
        "I kariri echiche mmadu\n(You are beyond human comprehension)", "Odighi onye di ka Gi\n(There is no one like You)",
        "Odighi onye yiri Gi\n(No one matches You)")], None,
     changes=["Your copy's part names were the English meanings, which are already on the slides: one part, Chorus."], check=[])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "Idi Nma (You Are Good)",
     [P("Chorus", "Idi nma\n(You are good)", "Idi ukwu\n(You are big)", "Oh Chineke\n(Oh our Creator)")], None,
     changes=["The English meaning \"(You are good)\" was a part name in your copy: put under \"Idi nma\" like the other lines; one part, Chorus."],
     check=["Your copy has only these three slides. Is the rest of the song missing?"])

# 15 ----------------------------------------------------------------------------------------------------------
song(15, "Too Many Reasons (If I Start to Count)",
     [P("Chorus", "If I start to count 1, 2, 3, e no go reach oh\nE too plenty oh", "Too many reasons oh\nToo many reasons oh"),
      P("Verse 1", "Iheoma imerem oh\n(The good things You've done)", "Onu m apughi ikochaya\n(My mouth can't tell it all)",
        "Ekpere izaram oh\n(The prayer You answered)", "Onu m apugi ikocha ya\n(My mouth can't tell it all)"),
      P("Tag", "Too many reasons to give You praise\nOh God, You are good")], None,
     details={"artist": "Mercy Chinwo feat. Chioma Jesus"},
     changes=["Title: the song is \"Too Many Reasons\" by Mercy Chinwo featuring Chioma Jesus (confirmed online); the church's first line in brackets.",
              "\"(x2)\" on the slide taken out and the line written out twice; \"123\" written \"1, 2, 3\" (the numbers are in added_words); the last line split into two."],
     check=["Your copy spells one line two ways: \"Onu m apughi ikochaya\" and \"Onu m apugi ikocha ya\". I kept each as typed: tell me the right spelling.",
            "The part names (Chorus, Verse 1, Tag) are my reading of your copy, which had one part. Your copy shows no order."],
     added=["1", "2", "3"])

# 16 ----------------------------------------------------------------------------------------------------------
song(16, "If to Say My Body",
     [P("Chorus", "If to say my body\nNa mouth full am o", "Nanoiwei\nNanoiwei\nNanoiwei", "Ogonomo kiri mose\nNanowei")], None,
     changes=["Normal capitals (\"NANOIWEI\" was typed in capitals)."],
     check=["Your copy spells it \"Nanoiwei\" and \"Nanowei\". I kept each as typed: tell me the right spelling.",
            "The old library also has \"Nanowei Nanowei\" (\"God our owner\"), which has the \"Ogonomo kiri mose\" line too. Tell me if they are one song."])

# 17 ----------------------------------------------------------------------------------------------------------
song(17, "Ìga Asim Efela Ya (Are You Going to Tell Me Not to Worship Him)",
     [P("Chorus", "Ìga asim efela ya\n(Are you going to tell me not to worship Him)",
        "Obu gi ń emerem ihe ona emerm\n(Are you the one that does the things that He does for me)")], None,
     changes=["The English meanings tidied (spaces) and \"Him\"/\"He\" with capitals for the Lord; the church's tone marks kept."],
     check=["\"ihe ona emerm\": is the last word \"emerem\"? I kept it as typed.", "Your copy has only these two slides. Is the rest of the song missing?"])

# 18 ----------------------------------------------------------------------------------------------------------
REF = "Aah ah ah aah\nIhe I na-emere m di mma"
song(18, "Ihe I Na-emere M Di Mma",
     [P("Chorus", "Ihe I na-emere m di mma\nIhe I na-emere m di mma", REF, notes=["Sung 2 times"]),
      P("Verse 1", "On the old rugged cross\nYou bled and You died for me", "On the old rugged cross\nYou paid a heavy price for me", REF),
      P("Verse 2", "What is man that You're mindful of\nWho am I that You're mindful of", REF, notes=["Sung 2 times"]),
      P("Verse 3", "When I look back over my life\nI see Your hand, I see Your glory", "When I look back over my life\nI see Your goodness all around", REF),
      P("Verse 4", "Oh! I'm bought with the price of the blood", "What You've done for me\nMy mouth can't tell it all", REF)],
     ["Chorus", "Verse 1", "Verse 2", "Verse 3", "Verse 4", "Chorus"],
     changes=["Slides typed twice in a row (the first chorus slide, the Verse 2 slide) written once, with \"Sung 2 times\" in the notes.",
              "Verse 4's lines regrouped so each slide ends at the end of a phrase; normal capitals, \"You\" and \"Your\" with capitals for the Lord."],
     check=[])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "Ikóng Kóng Kóng Kóng, Ikóng Kóng Abasi Ibom",
     [P("Chorus", "Ikóng kóng kóng kóng\nIkóng kóng Abasi Ibom")], None,
     changes=["The one line split into two at the dots; the full stop taken out; the tone marks kept."],
     check=["Your copy has only this one line. Is the rest of the song missing?"])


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
json.dump(B, open(os.path.join(HERE, "batch-14.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(B), "songs")
