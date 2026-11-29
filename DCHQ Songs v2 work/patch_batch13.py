"""The hand corrections for batch 13, applied on top of draft.py's automatic draft (python draft.py 13 --size 25).
Merged songs leave the batch (MERGED below); their files join the song they merged into. LEFT_OUT files are not
copied (their files go into done_files and progress.json "not_copied", with a review note).
Run: python patch_batch13.py  -> reads the saved draft batch-13-draft.json and rewrites batch-13.json, so it can be
re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "batch-13-draft.json"), encoding="utf-8"))
assert len(B) == 25 and B[0]["from"][0] == "I never see any God like you,.pro", "batch-13-draft.json is not the expected draft"
assert B[3]["from"] == ["A WORLD WHERE PAIN AND SORROW.pro", "A PLACE WHERE WE'LL BE SAFE.pro"]
assert B[9]["from"] == ["I serve a God who is powerful.pro"] and B[10]["from"] == ["I serve a God who is powerful-LAPTOP-A36PNDUE.pro"]
MERGED = [9]
LEFT = {3: "\"The Prayer\" (\"A place where we'll be safe\"): both copies lost most of their words after the apostrophes and are typed "
           "in 10-line capital stacks, so the words cannot be made whole from the church's copies; not copied, listed in REVIEW.md (batch 13)"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = ["\"A place where we'll be safe\" (The Prayer): both copies (\"A WORLD WHERE PAIN AND SORROW\", \"A PLACE WHERE WE'LL BE SAFE\") "
          "lost most of their words after the apostrophes (lines like \"In times when we don\"). It was not copied, because the words "
          "would have to be guessed. If the church uses it, send me a full copy of the words and I will make it."]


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


# 0-2 ---------------------------------------------------------------------------------------------------------
song(0, "I Never See Any God Like You",
     [P("Chorus", "I never see any God like You\nI never see any God like You", "No o, no o, no o\nI never see any God like You",
        "Nobody\nNobody")], None,
     changes=["Made from the fullest copy; normal capitals."],
     check=["One copy has a response \"(No nobody)\" after the first line. Tell me if it should be on the screens."])
song(1, "I Never See Anyone Like You",
     [P("Chorus", "I never see anyone like You\nI never see anyone like You")], None,
     changes=["The one long line split into two; the full stop taken out."],
     check=["Your copy has only this one line. It may be the same song as \"I Never See Any God Like You\": tell me if they should be one."])
song(2, "I Never See This Kind God Before", changes=["Normal capitals."], check=[])

# 4 -----------------------------------------------------------------------------------------------------------
song(4, "I Remember You Said",
     [P("Verse 1", "I remember You said\nYou'll never leave me", "And in times of trouble\nYou'll be my friend",
        "Sometimes when doubt and fear\nTry to steal my faith", "Well I'll just run to You\nI'll run to You"),
      P("Chorus", "I just set aside the cares of this world\nFall in love with You again",
        "I just throw away the troubles of this world\nFall in love with You"),
      P("Verse 2", "I know You said\nI'm the apple of Your eyes", "And for loving me\nYou gave Your life",
        "Sometimes my heart just wants to break from loving You\nThen I'll just let it break", "Then run to You")], None,
     changes=["Your copy's one part named by the lyrics: Verse 1, Chorus, Verse 2.", "\"′\" typed for an apostrophe put right; \"You\" with a capital for the Lord."],
     check=[])

# 5 -----------------------------------------------------------------------------------------------------------
HERE_ = "You are here, You are here"
song(5, "I See Jesus Sitted on the Throne",
     [P("Verse 1", "I see Jesus sitted on the throne\nI see His angels ascending every where",
        "I see the Spirit fixing alters again ooo\nHallelujah to the Lamb upon the throne"),
      P("Verse 2", "I see Jesus, He's sitted on the throne\nI see His angels ascending every where",
        "I see the Spirit, He's fixing alters again ooo\nHallelujah to the Lamb upon the throne"),
      P("Chorus", "For You are here, yes You are here\nYes You are here, yes You are here", HERE_ + "\n" + HERE_,
        HERE_ + "\nYes You are here, yes You are here", "Yes You are here, yes You are here")], None,
     changes=["Your copy's 15 one-line slides paired into 2-line slides and named Verse 1, Verse 2, Chorus; normal capitals."],
     check=["\"sitted\" (seated), \"alters\" (altars) and \"every where\" are left as typed: tell me if I should spell them the usual way."])

# 6 -----------------------------------------------------------------------------------------------------------
song(6, "Things Are Working for My Sake (I See the Hand of God)",
     [P("Verse 1", "I see the hand of God\nI see His turning it around", "Everything is working together\nFor my good"),
      P("Chorus", "Things are working for my sake\nThings are working for my sake", "Everywhere I go, everything I do\nThings are working for my sake")], None,
     changes=["Titled by the copy's own name (\"Things Are Working For My Sake\"), with the first line in brackets."],
     check=["Verse 1: \"I see His turning it around\" may be \"I see Him turning\". Left as typed: please confirm."])

# 7 -----------------------------------------------------------------------------------------------------------
HOS = "Hosanna, hosanna\nHosanna in the highest"
song(7, "Hosanna (I See the King of Glory)",
     [P("Verse 1", "I see the King of glory\nComing on the clouds with fire", "The whole earth shakes\nThe whole earth shakes, yeah"),
      P("Verse 2", "I see His love and mercy\nWashing over all our sin", "The people sing\nThe people sing"),
      P("Chorus", HOS, HOS),
      P("Verse 3", "I see a generation\nRising up to take their place", "With selfless faith\nWith selfless faith"),
      P("Verse 4", "I see a near revival\nStirring as we pray and seek", "We're on our knees\nWe're on our knees"),
      P("Bridge", "Heal my heart and make it clean\nOpen up my eyes to the things unseen",
        "Show me how to love like You have loved me\nBreak my heart for what breaks Yours",
        "Everything I am for Your kingdom's cause\nAs I walk from earth into eternity"),
      P("Outro", "Hosanna in the highest\nIn the highest", "In the highest\nHosanna, hosanna in the highest", "We will cry")],
     ["Verse 1", "Verse 2", "Chorus", "Verse 3", "Verse 4", "Chorus", "Bridge", "Chorus", "Chorus", "Outro"],
     details={"author": "Brooke Fraser", "publisher": "Hillsong Publishing", "year": 2006, "number": 4785835},
     changes=["Text from a lyrics web page pasted into Verse 4 (\"You might also like\" and other songs' titles) taken out.",
              "Each part written once; the song order sings it as your copy does.",
              "Title, writer, publisher and CCLI number from hymnary.org and PraiseCharts; the first line kept in brackets."],
     check=["The Outro ends with a slide \"We will cry\" on its own. Left as typed: tell me if it belongs."])

# 8 -----------------------------------------------------------------------------------------------------------
song(8, "I See the Lord",
     [P("Verse 1", "I see the Lord, I see the Lord\nExalted high upon the worship", "Of the people of the earth\nI see the Lord, I see the Lord",
        "My eyes have seen the King\nThe Lamb upon the throne", "Who reigns forevermore"),
      P("Verse 2", "The train of His robe\nFills the temple", "A cloud of heavenly worshipers\nSurrounding His throne",
        "We join with them now crying\nHoly, holy is the Lamb", "The Lamb alone"),
      P("Outro", "And ever\nForever and ever, forever and ever", "Forever and ever, forever and ever\nForever and evermore",
        "Forevermore\nMy eyes have seen the King", "The Lamb upon the throne\nWho reigns forevermore")], None,
     details={"author": "Chris Falson", "number": 1406176},
     changes=["Your copy's one part named by the lyrics: Verse 1, Verse 2, Outro; normal capitals (\"the lord\", \"the king\", \"the lamb\").",
              "The last slide, \"God is able\" (the name of another song), taken out.",
              "Writer and CCLI number from PraiseCharts and Integrity Music."],
     check=["Verse 1: \"Exalted high upon the worship\" left as typed: please confirm the word.",
            "The last slide of your copy was \"God is able\". I took it out as the name of the next song: tell me if it belongs."])

# 10 (with 9) ---------------------------------------------------------------------------------------------------
song(10, "I Serve a God Who Is Powerful",
     [P("Chorus", "I serve a God who is powerful eh (hallelujah, eh)\nI serve a God who is mighty (iyoh-yoh-yoh)",
        "This God is a good God (hallelujah, eh)\nYou can call Him a miracle (miracle Papa)"),
      P("Verse 1", "When I think about the things that You've done\nAnd I think about the God that You are",
        "How You shower me with Your love everyday\nMy Papa, I will sing to You the day we shall see (iyoh)",
        "Iyoh yoh yoh (yoh yoh yoh)\nIyoh yoh yoh (yoh yoh yoh)", "Iyoh yoh yoh (ah-ah, yoh yoh yoh)\nYou can call Him a miracle (miracle Papa)")], None,
     merge=[9],
     added=["You've"],
     changes=["Made from the fuller copy (the one with the verse); the backing singers' replies stay in brackets as typed.",
              "\"′\" typed for an apostrophe put right; \"Papa\", \"You\" and \"Him\" with capitals for the Lord."],
     check=["The other copy sings \"Yoyoyo\" and \"You can call Him the miracle / Miracle Baba!\". I used the fuller copy's words: please confirm."])

# 11 ------------------------------------------------------------------------------------------------------------
song(11, "I Sing Praises",
     [P("Chorus", "I sing praises to Your name, O Lord\nPraises to Your name, O Lord", "For Your name is great\nAnd greatly to be praised")],
     ["Chorus", "Chorus"],
     details={"author": "Terry MacAlmon", "year": 1989, "number": 17061},
     changes=["The one-line slides paired; the chorus, typed twice, written once and sung twice in the song order.",
              "Writer, year and CCLI number from Integrity Music and PraiseCharts."], check=[])

# 12 ------------------------------------------------------------------------------------------------------------
song(12, "I Spread My Wings (Dominion)",
     [P("Verse 1", "I spread my wings to the top I'll soar\nI take my place in the realm of the sons",
        "I spread my wings unto higher grounds\nI take my place in the realm of the Spirit",
        "I'm walking in dominion\nI'll run and not be weary", "I wait on the Holy Ghost\nUntil my strength is renewed"),
      P("Chorus", "Eh eh eh\nDominion!", "Oh oh\nDominion!")], None,
     changes=["Named Verse 1 and Chorus; \"Until my my strength\" typed with one \"my\"."],
     check=["Verse 1: your copy has \"Until my my strength is renewed\"; I took out the extra \"my\". Please confirm."])

# 13 ------------------------------------------------------------------------------------------------------------
song(13, "I Stand Amazed in Your Presence", changes=["The chorus, typed twice, written once and sung twice in the song order."],
     check=["No title or writer found online; the title is the first line. If you know the song's name, tell me."])

# 14 ------------------------------------------------------------------------------------------------------------
song(14, "A Heart Like Yours",
     [P("Verse 1", "I try to reach out for You but I fall\nSometimes You seem so close and yet so far",
        "Oh I need another chance\nI need to know Your mercy", "Just give me the strength to change within"),
      P("Verse 2", "I know that I am not all that I can be\nMy weakness seems to get the best of me",
        "But as long as You are here\nI know that I will make it", "Every step along the way\nPlease hear my prayer"),
      P("Chorus", "A heart like Yours, is my desire\nA heart like Yours, is what I am searching for",
        "Full of compassion, nothing wrong within\nPlease hear me Lord, give me a heart like Yours"),
      P("Bridge", "So much grace, so much kindness\nSo much faith, for ever true", "Strong as the wind, soft as the shadows\nIf just once, I could be like You")],
     None,
     changes=["The 4-line first slide split into 2-line slides; \"Verse 2\" typed on a slide taken off.",
              "The part your copy called \"Verse 2\" after the chorus is named Bridge, so the two verses come first."],
     check=["The part after the chorus (\"So much grace, so much kindness\") is named Bridge. Tell me if it is a verse."])

# 15 ------------------------------------------------------------------------------------------------------------
song(15, "I Want More of You",
     [P("Verse 1", "I want more of You\nAnd less of self in me", "I want all of You\nAnd non of flesh in me",
        "As I lay down in Your presence\nYou're the Potter, I'm the clay", "Break me, mold and fill me\nUntil Christ is formed in me"),
      P("Chorus", "Soak me\nSoak me", "Soak me till I'm dripping You\nSo that where ever I go", "I will leave some drops of You"),
      P("Tag", "So that where ever I go\nI will leave some drops of You", "So that where ever I go\nI will make Jesus proud"),
      P("Outro", "Oh oh oh oh oh oh oh\nOh oh oh oh oh oh oh")], None,
     changes=["Named Verse 1, Chorus, Tag and Outro; \"You\" and \"Your\" with capitals for the Lord."],
     check=["Verse 1: \"And non of flesh in me\" (perhaps \"none\"). Left as typed: please confirm."])

# 16 ------------------------------------------------------------------------------------------------------------
GOODL = "I will bless the Lord at all times, He's good"
song(16, "I Will Bless the Lord at All Times (He's Good)",
     [P("Intro", "I will bless the Lord", "I will bless the Lord at all times\nHe's good"),
      P("Verse 1", "He's good, so good, real good\nEach and every day of my life", "I'll bless the Lord for He's good"),
      P("Chorus", GOODL + "\n" + GOODL),
      P("Vamp", "I will bless the Lord at all times\nI will bless the Lord at all times"),
      P("Vamp 2", "I will bless the Lord, I will bless the Lord\nI will bless the Lord, I will bless the Lord"),
      P("Tag", GOODL)],
     ["Intro", "Verse 1", "Chorus", "Chorus", "Verse 1", "Chorus", "Chorus", "Verse 1", "Vamp", "Vamp", "Vamp", "Vamp",
      "Vamp 2", "Vamp 2", "Tag"],
     changes=["Your copy's 19 slides written as parts, each once; the song order sings it as your copy does.",
              "\"I'll will bless the Lord\" in the Vamp typed \"I will bless the Lord\", like the rest of the song."],
     check=["Vamp: your copy types \"I'll will bless the Lord\"; I typed \"I will\". Please confirm."])

# 17 ------------------------------------------------------------------------------------------------------------
song(17, "Bless His Holy Name (Bless the Lord, Oh My Soul)",
     [P("Verse 1", "I will bless the Lord, oh my soul\nAnd all that is within me", "Bless His holy name"),
      P("Chorus", "He has done great things\nHe has done great things", "He has done great things\nBless His holy name"),
      P("Tag", "Hallelujah, hallelujah"),
      P("Bridge", "Lord, You're worthy of the glory and the honor\nHallelu", "Been too good, Lord, Hallelu",
        "Lord, You're worthy, yes You're worthy\nYou're so worthy, Hallelu")], None,
     details={"author": "Andraé Crouch", "number": 17566},
     changes=["Made from the copies' words; the Interlude (\"Hallelujah, hallelujah\") is named Tag.",
              "Title \"Bless His Holy Name\" and writer (Andraé Crouch) from hymnary.org; the first line kept in brackets."],
     check=["Two copies sing \"I will bless the Lord, oh my soul\", one \"Bless the Lord, oh my soul\". I used \"I will bless\": please confirm.",
            "Bridge: \"Been too good, Lord, Hallelu\" may be missing its first word (\"You've\"?). Left as typed: please confirm.",
            "Your copies show no song order (one sings Verse 1 twice and the Chorus twice)."])

# 18 ------------------------------------------------------------------------------------------------------------
CALL = "I will call upon the Lord (I will call upon the Lord)\nFor He is worthy to be praised (for He is worthy to be praised)"
song(18, "I Will Call Upon the Lord",
     [P("Verse 1", CALL, CALL, "So shall I be saved from my enemies"),
      P("Chorus", "The Lord reigneth\nBlessed be the Rock", "And let the Rock of my salvation be exalted"),
      P("Chorus 2", "Hosanna\nBlessed be the Rock", "And let the Rock of my salvation be exalted")], None,
     details={"author": "Michael O'Shields", "number": 11263},
     changes=["Made from the two copies with the echoes (the same words); normal capitals.",
              "Writer and CCLI number from hymnary.org."],
     check=["Your third copy (\"I will call upon the lord\") sings \"Who is worthy to be praised\", \"I will magnify His name\" and \"Blessed be the Lord\". I used the other two copies: tell me if the church sings it that way."])

# 19 ------------------------------------------------------------------------------------------------------------
song(19, "I Will Come and Bow Down",
     [P("Chorus", "I will come and bow down\nAt Your feet Lord Jesus", "In Your presence\nIs fullness of joy",
        "There is nothing, there is no one\nWho compares with You", "I take pleasure in\nWorshiping You Lord"),
      P("Verse 1", "Heaven is Your throne\nAnd the earth is Your footstool", "Jesus I come to bow down\nAt Your feet",
        "O how I love just\nTo worship before You", "In Your presence\nMy joy is complete"),
      P("Outro", "There is no one\nWho compares with You", "I take pleasure in worshiping\nI take pleasure in worshiping",
        "I take pleasure in worshiping\nYou Lord", "There is nothing, there is no one\nWho compares with You",
        "It's my pleasure to love You Lord\nIt's my pleasure to glorify You Lord", "It's my pleasure to worship You Lord")],
     ["Chorus", "Verse 1", "Chorus", "Outro"],
     details={"author": "Martin Nystrom", "year": 1984, "number": 12327},
     changes=["Each part written once; the song order sings it as your copy does. The three empty slides before the Outro taken out.",
              "The Outro's lines paired so each slide is one phrase (\"It's my pleasure to love You Lord\").",
              "Writer, year and CCLI number from hymnary.org."],
     check=["Your copy has three empty slides before the Outro. Were they an instrumental break?"])

# 20-22 ---------------------------------------------------------------------------------------------------------
song(20, "I Will Enter (His Gates With Singing)",
     [P("Chorus", "I will enter\nI will enter", "I will enter His gates with singing, Hallelujah oh")], None,
     changes=["Named \"(His Gates With Singing)\" so it is not mixed up with \"He Has Made Me Glad (I Will Enter His Gates)\"."],
     check=["Your copy has only these two slides. Is the rest of the song missing?"])
song(21, "He Has Made Me Glad (I Will Enter His Gates)",
     [P("Chorus", "I will enter His gates with thanksgiving in my heart\nI will enter His courts with praise",
        "I will say this is the day that the Lord has made\nI will rejoice for He has made me glad",
        "He has made me glad\nI am so glad", "I will rejoice for He has made me glad")], None,
     details={"author": "Leona Von Brethorst", "year": 1976, "number": 1493},
     changes=["Made from the copy with one phrase a line; normal capitals.",
              "Title \"He Has Made Me Glad\", writer, year and CCLI number from hymnary.org and PraiseCharts; the first line kept in brackets."],
     check=[])
song(22, "I Will Exalt You Lord",
     [P("Chorus", "I will exalt You Lord\nFor Thou has lifted me", "Above my enemies\nYour banner over me is love")], None,
     changes=["Normal capitals."], check=["Your copy has only these two slides. Is the rest of the song missing?"])

# 23 ------------------------------------------------------------------------------------------------------------
song(23, "I Will Lift My Voice (I Will Sing Holy)",
     [P("Verse 1", "I will lift my voice and I will sing\nHoly, holy", "To my Lord and Savior, my God and King\nI will sing holy, holy"),
      P("Chorus", "I will praise the Lamb of God\nWho sits upon the throne", "I will worship Him\nAnd give the praise to Him alone",
        "He who was and is\nAnd is to come", "I will sing before His throne\nForever, forever"),
      P("Verse 2", "All the angels sing\nAnd they bow down", "And they sing holy\nHallelujah, holy",
        "We, Your sons and daughters\nWe praise You now", "And we cry holy\nYes we cry holy"),
      P("Vamp", "Holy, I say holy\nHoly, yes holy", "Holy, holy\nHoly, holy", "You're holy, holy\nHoly Lord God, holy")], None,
     changes=["Verse 1 from the copy with one phrase a line; the rest from the fuller copy.",
              "\"Bridge / Vamp\" typed on a slide taken off; the part is named Vamp."],
     check=["Your copy marks the last part \"Bridge / Vamp\". I named it Vamp: tell me if it is the Bridge."])

# 24 ------------------------------------------------------------------------------------------------------------
song(24, "I Will Lift Up His Name",
     [P("Chorus", "I will lift up His name\nHigher!", "I will lift up His name\nHigher!")], None,
     changes=["2 copies with the same words; \"I will lift us His name\" typed \"up\" like the first line."],
     check=["Both copies type the second slide \"I will lift us His name\"; I typed \"up\". Your copies have only these two slides: is the rest of the song missing?"])

# the merged songs and the left-out copies leave this batch
for k in sorted(MERGED + list(LEFT), reverse=True):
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
        if p.get("notes"):
            p["notes"] = (p["notes"] + [""] * len(p["slides"]))[:len(p["slides"])]
            if not any(p["notes"]):
                del p["notes"]
    s["title"] = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s["title"]))
    assert not re.search(r'[?:*"<>|/\\]', s["title"]), s["title"]

titles = [s["title"] for s in B]
assert len(set(t.lower() for t in titles)) == len(titles), "duplicate titles"
json.dump(B, open(os.path.join(HERE, "batch-13.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"left_out": LEFT_OUT, "review": REVIEW}, open(os.path.join(HERE, "batch-13-left-out.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(B), "songs (1 merged into another, 1 not copied)")
