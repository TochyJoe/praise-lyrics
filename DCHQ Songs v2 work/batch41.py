"""Batch 41: "Give Thanks", one song the user pasted on Sunday 6 Dec 2026 (song-list-2026-12-06-give-thanks.txt).

A new song (not in DCHQ Songs v2 before), with a "Default" arrangement in the order the paste sings it.

    python batch41.py              -> writes batch-41.json (then: python verify_list.py batch-41.json)
    python batch41.py --build      -> also builds out/batch-41/*.pro and checks them (library untouched)
    python batch41.py --install    -> also installs it (never over a file)
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_v2 import make_song, safe_name, LIBRARY   # noqa: E402
from proread import read_pro                         # noqa: E402

LIST = "song-list-2026-12-06-give-thanks.txt"
OUT = os.path.join(HERE, "out", "batch-41")


def P(name, slides, notes=None):
    p = {"name": name, "slides": slides}
    if notes:
        p["notes"] = notes
    return p


SONGS = [{
    "title": "Give Thanks (With a Grateful Heart)",
    "from": ["list:give-thanks"],
    "list_file": LIST,
    "details": {},
    "parts": [
        P("Verse 1", ["Give thanks with a grateful heart\nGive thanks to the Holy One",
                      "Give thanks because He's given\nJesus Christ, His Son"]),
        P("Chorus", ["And now let the weak say, 'I am strong'\nLet the poor say, 'I am rich'",
                     "Because of what the Lord\nHas done for us"]),
        P("Tag", ["Give thanks"]),
    ],
    "order": ["Verse 1", "Verse 1", "Chorus", "Chorus", "Tag"],
    "changes": [
        "New song the user pasted on 6 Dec 2026 (not in DCHQ Songs v2 before). \"(With a Grateful Heart)\" added to the "
        "title so the operator finds it by its first line too.",
        "Each part is written once; the arrangement sings the verse twice and the chorus twice, then \"Give thanks\" as "
        "a Tag, as the paste has it. Two lines per slide: the long third line is split after \"He's given\".",
        "Part names as the song is usually published: \"Give thanks with a grateful heart\" is the Verse, \"And now let "
        "the weak say\" the Chorus.",
        "The \" .\" at the end of the first copies taken out. The quote \"I am rich\" is closed after \"rich\" (the paste "
        "closed it after \"done for us\"), so no slide shows a quote mark that opens on another slide.",
    ],
    "check": [
        "Verse = \"Give thanks...\", Chorus = \"And now let the weak say...\". Should it be the other way round?",
        "No writer or CCLI number added (the paste gives none). Add them?",
    ],
}]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    json.dump(SONGS, open(os.path.join(HERE, "batch-41.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote batch-41.json:", len(SONGS), "song")
    if "--build" in sys.argv or "--install" in sys.argv:
        os.makedirs(OUT, exist_ok=True)
        for s in SONGS:
            f = os.path.join(OUT, safe_name(s["title"]) + ".pro")
            open(f, "wb").write(make_song(s))
            got = [(g["name"], len(g["slides"])) for g in read_pro(f)["groups"]]
            want = [(p["name"], len(p["slides"])) for p in s["parts"]]
            assert got == want, (s["title"], got, want)
            arr = read_pro(f)["arrangements"]
            assert arr and arr[0]["order"] == s["order"], (s["title"], arr)
            print("built", os.path.basename(f), got)
    if "--install" in sys.argv:
        clash = [s["title"] for s in SONGS if os.path.exists(os.path.join(LIBRARY, safe_name(s["title"]) + ".pro"))]
        assert not clash, f"not installed: already in the library: {clash}"
        for s in SONGS:
            f = safe_name(s["title"]) + ".pro"
            shutil.copy2(os.path.join(OUT, f), os.path.join(LIBRARY, f))
            print("installed", f)
