"""The hand corrections for batch 29, applied on top of the automatic draft (draft_chunks.py) saved in batch-29-draft.json.
MERGED songs leave the batch (their files join the song they merged into). LEFT_OUT files are not copied (done_files +
progress.json "not_copied", with a review note).
Run: python patch_batch29.py  -> reads batch-29-draft.json and rewrites batch-29.json and batch-29-left-out.json, so it can
be re-run safely. Every word still has to pass verify_words.py."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

B = json.load(open(os.path.join(HERE, "batch-29-draft.json"), encoding="utf-8"))
assert len(B) == 36 and B[0]["from"][0] == "Only You can do what no man ca.pro" and B[35]["from"] == ["Whenever I call You.pro"], \
    "batch-29-draft.json is not the expected draft"
assert B[6]["from"] == ["Onye gemerem ihe neme (who can.pro"] and B[12]["from"] == ["Onye Nwe anyi ezitewo (Our God.pro"]
assert B[15]["from"] == ["Ooh, ooh, ooh-ooh, ah-ah-ah.pro"] and B[22]["from"][0] == "Osuba Re ma re o eh (This is Y.pro"
assert B[20]["from"] == ["Oshimiri Atata.pro"] and B[27]["from"] == ["Our Father who art in heaven.pro"]

MERGED = [1, 3, 4, 8, 9, 17, 27, 31, 35]
LEFT = {6: "a copy of \"Abba Father (Okemuoo)\" (batch 2) with English meanings; not copied twice; waiting for the user "
           "(REVIEW.md, batch 29, \"abba-father-meanings\")",
        12: "the full song \"Ekwueme\"; batch 6's \"Ekwueme, Ekwueme\" is its chorus; not copied twice; waiting for the user "
            "(REVIEW.md, batch 29, \"ekwueme-full\")",
        15: "a fuller copy of \"From the Rising of the Sun\" (batch 7); not copied twice; waiting for the user (REVIEW.md, "
            "batch 29, \"from-the-rising-full\")",
        22: "a copy of \"Osuba Re Mare O\" (batch 5) with English meanings; not copied twice; joins the question asked in "
            "batch 28 (\"osuba-meanings\")"}
LEFT_OUT = {f: why for k, why in LEFT.items() for f in B[k]["from"]}
REVIEW = [
    "abba-father-meanings: \"Onye gemerem ihe neme (who can\" is the same song as \"Abba Father (Okemuoo)\" (batch 2, from "
    "\"abba father OKEMUOO.pro\"), with English meanings for most of the Igbo lines (\"who can do the things you do\", \"you "
    "are the great spirit\", \"God that gives children, God that gives peace\"...) that the batch-2 song does not have. I did "
    "not make it twice and did not change the batch-2 file. Tell me if I should add these meanings to \"Abba Father "
    "(Okemuoo)\" (it would replace that file, keeping its place in the library).",
    "ekwueme-full: \"Onye Nwe anyi ezitewo (Our God\" is the full song \"Ekwueme\" (the verse, the chorus, the long Igbo "
    "praise section with English meanings, and the outro). \"Ekwueme, Ekwueme\" (batch 6, from \"Ekwueme, Ekwueme (x2).pro\") "
    "has only its chorus. I did not make it twice and did not change the batch-6 file. Tell me if I should rebuild "
    "\"Ekwueme, Ekwueme\" from this full copy (it would replace that file, keeping its place in the library).",
    "from-the-rising-full: \"Ooh, ooh, ooh-ooh, ah-ah-ah\" is a fuller copy of \"From the Rising of the Sun\" (batch 7, from "
    "\"FROM THE RISING OF THE SUN-LAPTOP-A36PNDUE.pro\"): it adds the lines \"Jesus, Your name is greater than all names / "
    "Your name is higher than all names\" and the backing-vocal echoes, but not the batch-7 song's \"There is no argument\" "
    "verse. I did not make it twice and did not change the batch-7 file. Tell me if I should add these lines to \"From the "
    "Rising of the Sun\" (it would replace that file, keeping its place in the library).",
    "osuba-meanings: \"Osuba Re ma re o eh (This is Y\" (14 slides) and \"Olorun t'O l'agbara oh (The Al\" (2 slides) are two "
    "more copies of \"Osuba Re Mare O\" (batch 5), with English meanings (\"This is Your worship, Lord, it's for You\", \"To "
    "God who owns my life\", \"The King who judges silently\", \"The King, my protector\", \"I give You worship\", \"I bow "
    "before You\", \"The Almighty God\"). They join the question asked in batch 28 (\"osuba-meanings\"): if you say yes, "
    "their meanings go into the batch-5 song too."]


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
NOORDER = "Your copy shows no order (no repeated slides). Tell me the order it is sung in."

# 0 (+1) ------------------------------------------------------------------------------------------------------
song(0, "Only You Can Do What No Man Can Do",
     [P("Chorus", "Only You can do\nWhat no man can do", "Only You can say\nWhat no man can say",
        "Only You can change\nAny situation at all"),
      P("Vamp", "Only You are able, Daddy\nOnly You are capable (Jehovah mee)", "Only You can do (Jehovah mee)\nWhat no man can do",
        "Jehovah\nOnly You, only You", "(It's only You hun)", notes=["", "", "", "Sung 3 times"]),
      P("Verse 1", "Just like You walked the streets of Galilee\nYou are doing the same today",
        "And like You healed the sick\nAnd You raised the dead", "You are doing the same today\nJesus",
        "Like You said, Lazarus\nCome forth, come forth", "You are doing the same today", notes=["", "", "", "", "Sung 4 times"])],
     None,
     merge=[1],
     changes=["The five copies are one song (\"Only You can say what no man c\" has the same lines as \"Only You can do what no "
              "man ca\"): made one. The Chorus in short lines from \"Only You can do 1\"; the Vamp and Verse 1 from \"Only You "
              "can do what no man ca\" (the fullest); \"3x\" and \"(4x)\" taken off the slides and put in the notes.",
              "The part name \"It's only You hun\" was already on a slide; the dots (\"Only You... Only You\", \"Like You said "
              ".....Lazarus\") taken out; \"You\" with a capital for the Lord."],
     check=["\"Only You can say what no man c\" has \"Only You are able, Daddy so so You are capable Jehovah\"; the fuller copy "
            "has \"Only You are able, Daddy, Only You are capable (Jehovah mee)\". Used the fuller copy. Is that right?",
            "Your copies show no order. The parts are as the fullest copy has them (Chorus, Vamp, Verse 1). Tell me the "
            "order it is sung in."])

# 2 (+3, 4, 31) -----------------------------------------------------------------------------------------------
song(2, "Onwere Ihe Omere Mu (There Is Something He Did for Me)",
     [P("Chorus", "Onwere ihe omere mu\n(There is something He did for me)", "Nji asi Ya nara ekele\n(That's why I'm saying thank You, Lord)",
        notes=["Meaning (\"Owere ihe omerem\"): He did something great for me",
               "Meaning (\"Owere ihe omerem\"): That is why I give Him thanks"]),
      P("Verse 1", "Domin ka kawo\nMu a wannan ranan yau", "Mun gode Yesu\nMun gode Yesu", "Mun gode\nYesu Sarki",
        notes=["Hausa lines, from \"Onwere ihe omere mu 1\""])],
     None,
     merge=[3, 4, 31],
     changes=["The five copies (\"Onwere ihe omere mu\", \"1\", \"2\", \"nji asi ya\" and \"Owere ihe omerem\") are one song: made "
              "one. The Igbo chorus and its English meanings from \"Onwere ihe omere mu\" (the meaning that was a part name put "
              "on the slide); the Hausa lines (\"Mun gode Yesu\") from \"Onwere ihe omere mu 1\"; the meanings of \"Owere ihe "
              "omerem\" in the notes.",
              "An empty slide and the repeated first line taken out; \"Ya\" and \"You\" with capitals for the Lord."],
     check=["Three copies have \"Nji asi ya nara ekele\", two have \"M ji asi Ya nara ekele\". Used \"Nji asi Ya\". Which is right?",
            "The Hausa lines (Verse 1) have no English meanings in your copies. Please give them if they should be on the screens.",
            "Is the Hausa part sung after the Igbo chorus, as here? Tell me the order."])

# 5 -----------------------------------------------------------------------------------------------------------
song(5, "Onye Agoziri Agozi Ka M Bu Lee (I Am Blessed)",
     [P("Chorus", "Onye agoziri agozi ka m bu lee\n(I am blessed, I am blessed)", "Kam gbem tukwasiri Ya obi\n(Since I trusted Him)"),
      P("Verse 1", "Mkpam agwula\n(My needs are settled)", "Ibu arum agwula\n(My burdens are lifted)",
        "Mkpam niile agwula\n(All my troubles are settled)", "Kam gbem tukwasiri Ya obi\n(Since I trusted Him)")],
     None,
     changes=["The English meanings that were part names were already on the slides; named Chorus and Verse 1."],
     check=[NOORDER])

# 7 (+8, 9) ---------------------------------------------------------------------------------------------------
song(7, "Onye Na Eme Mma (The One Who Does Good)",
     [P("Chorus", "Onye na eme mma\n(The One who does good)", "Lekwa ikperem na ala\n(See me bowing low before You)",
        "Chineke idi mma\n(God, You are good)", "Onye oma\n(Good One)", "Ebube dike\n(Glorious Mighty One)",
        "Onye oma Igwe\n(Good King)", "Igwe",
        notes=["", "Meaning (other copies): See my knees on the ground; I kneel before You"])],
     None,
     merge=[8, 9],
     changes=["The three copies are one song: made from \"Onye na eme mma 2\" (the fullest, with meanings); the meaning that "
              "was a part name (\"The One who does good\") put on the first slide; the other copies' meanings in the notes; "
              "\"EBUBE DIKE\" and \"IGWE\" in normal capitals."],
     check=["\"Onye na eme mma 1\" has \"Chineke idi nma\" and \"Onye na eme mma, lekwa ikperem\" has \"Chineke idinma\". Used "
            "\"idi mma\" (\"Onye na eme mma 2\"). Is that right?",
            "\"Onye N'eme Mma (Imela)\" (also in this batch) starts with the same words. Kept as two songs. Is it part of this "
            "song?"])

# 10 ----------------------------------------------------------------------------------------------------------
song(10, "Onye Ndi Muo Ozi Na Mmadu Nekele",
     [P("Chorus", "Onye ndi Muo Ozi na mmadu nekele", "Onye ndi Muo Ozi na mmadu\nN'akpo isi ala nye", "O tie nso\nNso ka Jehovah di")],
     None,
     added=["Jehovah"],
     changes=["Two empty slides taken out; a phrase split across two slides put back together; \"Jehaovah\" written \"Jehovah\" "
              "(a typing slip; added_words); the dots in \"o tie...nso\" taken out."],
     check=["Your copy has \"o tie...nso\" (with dots). Are words missing there?", NOMEAN, ONLY])

# 11 ----------------------------------------------------------------------------------------------------------
song(11, "Onye N'eme Mma (Imela)",
     [P("Chorus", "Onye n'eme mma\nImela, imela", "Imela ohhhh\nImela ohhhh", "Imela oh oh oh\nEze Ebube imela ohhhh")],
     None,
     changes=["\"Imela\" added to the title in brackets, so it is not taken for \"Onye Na Eme Mma (The One Who Does Good)\"."],
     check=["Is this part of \"Onye Na Eme Mma (The One Who Does Good)\" (same first words), or its own song? Kept as its own song.",
            NOMEAN, ONLY])

# 13 ----------------------------------------------------------------------------------------------------------
song(13, "Onye Oma (That's the God We Serve)",
     [P("Chorus", "Onye oma, that's the God we serve\nOnye ukwu, onye ukwu, that's the God You are"),
      P("Verse 1", "You are good, You are kind\nYou are merciful to me")],
     ["Chorus", "Verse 1", "Chorus"],
     changes=["The first slide, typed again at the end, written once and the order saved; named Chorus and Verse 1."],
     check=[NOMEAN, ONLY])

# 14 ----------------------------------------------------------------------------------------------------------
song(14, "Onye Wé Anyi Kwere Ndi Ya Nkwa (God Who Promised His People)",
     [P("Chorus", "Onye wé anyi kwere ndi Ya nkwa\n(God who promised His people)", "A nam abia ozo\n(I am coming again)",
        "Obu udo nke Nna m ka mu na ewetara unu\n(It is the peace of my Father that I bring to you)",
        "Obu ihunanya n'okwukwe ka mu jiri bia\n(I come with love and faith)",
        "Hallelujah unu kwe werem ugboro abuo\n(Sing Hallelujah twice)", "Hallelujah, Hallelujah")],
     None,
     changes=["The English meanings that were part names put on their slides (\"It is the peace of my Father that I bring to "
              "you\", \"Sing Hallelujah twice\"); \"(Hallelujah, Hallelujah)\" under the same words taken out."],
     check=["\"Onye wé anyi\" is as typed. Is it right, or should it be another word (for example \"Onye Nwe anyi\", Our Lord)?"])

# 16 (+17) ----------------------------------------------------------------------------------------------------
song(16, "Ope Loye O, Baba Olore (Thanks Belong to You)",
     [P("Chorus", "Ope loye o\n(Thanks belong to You)", "Baba Olore\n(Father, the Doer of good)",
        "Iyin ogo loye o Olorun mi\n(Praise and glory belong to You, my God)",
        "Hossana ye o, ose o Baba\n(Hosanna be to You, thank You Father)",
        notes=["", "", "", "The second time: \"Hossana ye o, ese e Baba, Hossana ye o\""]),
      P("Verse 1", "Hossana\n(Hosanna)", "To nko l'orun?\n(Who else is in heaven?)",
        "Hossana ye o, ese o Baba\n(Hosanna be to You, thank You Father)", "Ese Baba fun anu to po\n(Thank You Father for abundant mercy)",
        "I thank You for all You have done today\nFor the blessings that rest on me", "Hossana ye o\n(Hosanna be to You)",
        "On lo ye o\n(You alone deserve it)", "Hossana ye o, ese o Baba\n(Hosanna be to You, thank You Father)",
        notes=["Meaning: a shout of praise", "Meaning: who compares to You in heaven?", "", "", "", "", "",
               "Leader, at the end of \"Ope Loye O 1\": Let's begin to thank Him for what He has done; just soak in His praises"])],
     ["Chorus", "Chorus", "Verse 1"],
     merge=[17],
     changes=["The three copies are one song: the Yoruba words as typed in \"Ope loye o 2\" (the most careful), the English "
              "meanings from \"Ope Loye O — Thanks belong to\" put under each line in brackets (the \"—\" taken out).",
              "The chorus, typed twice, written once and the order saved; \"Hossansa\" written \"Hossana\"; the leader's words at "
              "the end of \"Ope Loye O 1\" put in the notes.",
              "An old Yoruba chorus, writer unknown (Baylor University's Nigerian Christian songs site): no details."],
     check=["The copies have \"ose o Baba\", \"ese o Baba\" and \"ese e Baba\". Kept as typed in \"Ope loye o 2\". Which is right?"])

# 18 ----------------------------------------------------------------------------------------------------------
song(18, "For Your Love, for Your Sacrifice (Father in a Million)",
     [P("Verse 1", "For your love, for your sacrifice\nAnd the tears in prayers"),
      P("Chorus", "For the love that you have shown us\nWe say, we love you", "We say, we thank you"),
      P("Verse 2", "We will follow in the paths you've laid\nWe will follow in the life you've shown us"),
      P("Verse 3", "Our lives have been changed\nAs you show us how to follow Christ", "Our lives have been changed\nWe love you, we thank you"),
      P("Bridge", "You are a father in a million"),
      P("Verse 4", "And one day\nWe know that you'll stand",
        "Before the owner of crowns\nAnd as shining stars we'll be on your crown forever", "We will shine forever")],
     ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Bridge", "Verse 4"],
     changes=["The first letter was cut off in your copy (\"or your love\", in the file name too): written \"For your love\".",
              "The lines \"For the love that you have shown us, we say, we love you, we say, we thank you\", typed twice, made the "
              "Chorus and the order saved; the other lines named Verse 1-4 and Bridge; \"Million\" in normal letters."],
     check=["This is a song for your pastor (\"You are a father in a million\"), so \"you\" has no capital. Is that right?",
            "\"For your love\": the \"F\" was missing in your copy. Is that right?"])

# 19 ----------------------------------------------------------------------------------------------------------
song(19, "Ose Mudia Me (God Is Standing by My Side)",
     [P("Chorus", "Ose mudia me (God is standing by my side)\nOye zele nufe yemumeh (That is why I'm not afraid)",
        "Jesu no gie mudia (Jesus has gone ahead of me)\nNu me fo", "O ha mudia no ria (That's why I dance)\nO jere",
        "Oyi de oyi de (This is God by my side)\nOnosa mudia meh", "Oh oyi de")],
     None,
     changes=["A space put before each bracket; the dots at the end taken out; the meanings start with a capital."],
     check=["\"Nu me fo\", \"O jere\" and \"Onosa mudia meh\" have no English meanings. Please give them if they should be on the "
            "screens.", "Which language is this? Kept as typed.", ONLY])

# 20 (+35) ----------------------------------------------------------------------------------------------------
song(20, "Oshimiri Atata (The River That Never Runs Dry)",
     [P("Verse 1", "Whenever I call You\nYou're always there", "As my source\nOshimiri Atata (The River That Never Runs Dry)",
        "Whenever I'm in need\nYou will supply", "My every need\nOshimiri Atata"),
      P("Verse 2", "Whenever I'm broken\nYou're there to heal me", "As my healer\nOshimiri Atata"),
      P("Pre-Chorus", "Ooh ooh!\nOshimiri Atata", "My everlasting God\nOoh ooh!", "Oshimiri Atata"),
      P("Chorus", "Oshimiri Atata\n(The River That Never Runs Dry)", "Oshimiri Atata")],
     None,
     details={"artist": "Preye Odede"},
     merge=[35],
     changes=["The two copies are one song: \"Oshimiri Atata\" (one slide, the chorus line) and \"Whenever I call You\" (the "
              "whole song, moved here from batch 34): made from \"Whenever I call You\".",
              "Two empty slides taken out; the meaning that was a part name was already on the slides; the parts named Verse 1, "
              "Verse 2, Pre-Chorus and Chorus; \"Nevеr\" was typed with a Cyrillic \"е\": written \"Never\".",
              "Title and artist: \"Oshimiri Atata (The River That Never Runs Dry)\" by Preye Odede (a music-library page and a "
              "review)."],
     check=["Your copy shows no order. Is the chorus sung after each verse?",
            "Verse 2 is shorter than Verse 1 in your copy. Is a line missing?"])

# 21 ----------------------------------------------------------------------------------------------------------
song(21, "Osu Ba Re Re O (You Are Worthy, Oh Lord)",
     [P("Chorus", "Osu ba re re o\n(You are worthy, oh Lord)"),
      P("Verse 1", "Oba ta o ri ta ri se owo re\n(Invisible God, my miracle worker)")],
     ["Chorus", "Verse 1", "Chorus"],
     changes=["Typed in capitals: normal capitals; the title slide \"OSU BA RE RE O\" taken out; the meaning that was a part name "
              "was already on the slides; each line written once and the order saved."],
     check=["Kept as its own song, apart from \"Osuba Re Mare O\" (batch 5). Is that right?", ONLY])

# 23 ----------------------------------------------------------------------------------------------------------
song(23, "Otega, Oghene Tega (God Is Worthy of Our Praise)",
     [P("Chorus", "Otega, Oghene tega\n(God is worthy of our praise)"),
      P("Verse 1", "Oghene miyeruwe, Oghene tega\n(Thank You, God; God is worthy of our praise)",
        "Wejiro Oghene, Oghene tega\n(We praise God, God is worthy)")],
     ["Chorus", "Chorus", "Verse 1"],
     changes=["The first slide, typed twice, written once and the order saved; extra spaces taken out."],
     check=[ONLY])

# 24 ----------------------------------------------------------------------------------------------------------
song(24, "Otua Ka Chineke M Ra (This Is How Great My God Is)",
     [P("Chorus", "Otua ka Chineke m ra\n(This is how great my God is)", "Agidigba o\n(Very mighty)")],
     None,
     changes=["The two copies (one a LAPTOP copy) are the same; the meaning that was a part name was already on the slide."],
     check=[ONLY])

# 25 (+27) ----------------------------------------------------------------------------------------------------
song(25, "Our Father Who Art in Heaven (Hallowed Be Thy Name)",
     [P("Chorus", "Our Father, our Father\nWho art in heaven, Amen", "Hallowed be Thy name\nHallowed be Thy name"),
      P("Verse 1", "Our Father in heaven, we glorify Your name\nWe bow down before Thee",
        notes=["Sung 3 times (in \"_ Our Father in heaven we glor\")"])],
     None,
     merge=[27],
     changes=["The four copies are one song (\"Our Father who art in heaven\" has the same lines): made one. Lines typed as one "
              "long line, in capitals or with \"*\" put right; each part written once; \"Thy\", \"Thee\" and \"Your\" with capitals "
              "for the Lord."],
     check=["One copy ends the verse \"we bow down before thee\", another \"before you\". Used \"before Thee\". Which is right?",
            "\"Our Father who art in heaven\" has \"Hallowed be your name\", the others \"thy name\". Used \"Thy name\".",
            "Your copies show no clear order. Is it Chorus, Verse 1, Chorus?"])

# 26 ----------------------------------------------------------------------------------------------------------
song(26, "Bigger (Our Father Wey Dey for Heaven)",
     [P("Chorus", "Our Father wey dey for heaven\nNobody fit collect the chair", "Wey You sit down (eh-eh)\nOur Papa",
        notes=["Spoken after the first time in your copy (left off the screens): Okay; Brother Nwachukwu (eh le le), abeg oh, "
               "don't be sleeping on a bicycle; Let's go!"]),
      P("Verse 1", "We gbadun Your pattern\nAnd we throway salama", "'Cause na You hold us down",
        "These other gods\nWey them dey carry for pocket", "I cannot relate\n'Cause my Father is not their mate oh",
        "These other gods wey them dey keep for apartment\nAll of them are worthless", "And I just dey laugh")],
     ["Chorus", "Chorus", "Verse 1"],
     details={"artist": "Prinx Emmanuel"},
     changes=["The chorus, typed twice, written once and the order saved; the spoken words of the recording (\"Okay\", the words "
              "to Brother Nwachukwu, \"Let's go!\") taken off the screens and put in the notes.",
              "Title: the song is \"Bigger (Odogwu)\" by Prinx Emmanuel (a lyrics page); the church's first words kept in brackets."],
     check=["I took the spoken words (\"Okay\", \"Brother Nwachukwu...\", \"Let's go!\") off the screens. Should they be on the slides?",
            "Your copy ends at \"And I just dey laugh\". Is the rest of the song missing?"])

# 28 ----------------------------------------------------------------------------------------------------------
song(28, "Awesome God (Our God Is an Awesome God)",
     [P("Chorus", "Our God is an awesome God\nHe reigns from heaven above", "With wisdom, power, and love\nOur God is an awesome God")],
     None,
     details={"author": "Rich Mullins", "year": "1988"},
     changes=["The two copies are the same.", "Title and writer: \"Awesome God\" by Rich Mullins (1988), from Wikipedia."],
     check=["Your copies have only the chorus. Are the verses missing?"])

# 29 ----------------------------------------------------------------------------------------------------------
song(29, "Our God Is Indescribable",
     [P("Verse 1", "Our God is indescribable", "His name is hallowed in the firmament\nHe's the Passover Lamb through space and time",
        notes=["", "Sung 2 times"]),
      P("Chorus", "So from the pages of my heart\nLet my worship begin but never end, oh oh oh",
        "So from the pages of my heart\nLet my worship begin but never end to the God of all flesh"),
      P("Tag", "For He's my God and His name is Yahweh\nHis name is Yahweh, Yahweh", notes=["Sung 2 times"]),
      P("Verse 2", "Your majesty revealed to all\nYour love is so so overwhelming", "To Your government, there is no end",
        notes=["", "Sung 2 times"])],
     ["Verse 1", "Chorus", "Tag", "Verse 2", "Chorus"],
     details={"artist": "Owie Abutu"},
     changes=["The file name was cut off (\"erse 1\", for \"Verse 1\"): titled by the first line.",
              "The chorus, typed again after Verse 2, written once and the order saved; \"(2x)\" taken off the slides (in the notes); "
              "the dots in \"never end...oh oh oh\" made a comma; \"Your\" with a capital for the Lord.",
              "Artist: Owie Abutu (\"Our God Is Indescribable\", from a news page)."],
     check=["Your copy sings the Yahweh line (Tag) only after the first chorus. Is that right?"])

# 30 ----------------------------------------------------------------------------------------------------------
song(30, "Our Heart (Our Heart, Our Desire)",
     [P("Chorus", "Our heart, our desire\nIs to see the nations worship", "Our cry, our prayer\nIs to sing Your praise to the ends of the earth",
        "That with one mighty voice\nEvery tribe and tongue rejoices", "Our heart, our desire\nIs to see the nations worship You"),
      P("Verse 1", "Heavenly Father\nYour mercy showers", "Down upon all people\nEvery race upon this earth",
        "May Your Spirit pierce the darkness\nBreak the chains of death upon us", "Let us rise in honest worship\nTo declare Your matchless worth"),
      P("Verse 2", "There is no power\nThat for one hour", "Can withstand the greatness\nOf Your Word on tongues of faith",
        "So we're bold in intercession\nClaiming all of Your possessions", "Praying now that every heart will bow\nBefore You, Lord, in praise")],
     None,
     details={"author": "John Chisum, George Searcy", "publisher": "Integrity Music", "number": "1160618"},
     changes=["The two copies are one song: made from \"Our heart our desire\" (it has both verses); the echoes in brackets "
              "(\"(our cry)\", \"(our heart)\") and the singer's cue \"Sing it, Leah\" of the other copy left off the screens.",
              "Slides put together by phrase; commas as in the other copy; \"Ev'ry\" written \"Every\".",
              "Title and writers: \"Our Heart\" by John Chisum and George Searcy (Integrity Music, CCLI 1160618), from "
              "sheet-music listings."],
     check=["The copies differ in Verse 1: \"Down upon all people ... upon this earth\" and \"down upon Your people ... upon the "
            "earth\"; \"May Your Spirit pierce\" and \"pierces\"; \"Every tribe and tongue rejoices\" and \"Every tribe and every "
            "tongue rejoice\". Used the first copy. Which is right?",
            "Your copies show no order. Is the chorus sung after each verse?"])

# 32 ----------------------------------------------------------------------------------------------------------
song(32, "Iyekele Kele (Oya Kele, Kele Jehovah)",
     [P("Chorus", "Oya kele, kele, kele, kele mo\nKele, kele, kele, kele mo", "Kele Jehovah, Onye oma\nOya kele, kele, kele, kele mo")],
     None,
     changes=["The title of your file kept, with the first words (\"Oya kele\") in the brackets so the operator finds it either way."],
     check=[NOMEAN, ONLY])

# 33 ----------------------------------------------------------------------------------------------------------
song(33, "Oya Thank Am O",
     [P("Chorus", "Oya thank am o")],
     None,
     changes=["Normal capitals."],
     check=["Your copy has only this one line. Which song is it sung with, or is the rest missing?"])

# 34 ----------------------------------------------------------------------------------------------------------
song(34, "Oyorovwe Kiri Omor Robor (He Is Holding Me Like a Child in His Hand)",
     [P("Chorus", "Oyorovwe kiri omor robor\n(He is holding me like a child in His hand)", "Eh Oghene me, Olori me iye")],
     None,
     changes=["An empty slide taken out; the meaning that was a part name put on the slide."],
     check=["\"Eh Oghene me, Olori me iye\" has no English meaning. Please give it if it should be on the screens.",
            "Which language is this? Kept as typed.", ONLY])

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
safejson.dump(B, os.path.join(HERE, "batch-29.json"))
safejson.dump({"left_out": LEFT_OUT, "review": REVIEW}, os.path.join(HERE, "batch-29-left-out.json"))
print(len(B), "songs (9 drafts merged into others, 4 drafts (5 files) left out: copies of songs from batches 2, 5, 6, 7)")
