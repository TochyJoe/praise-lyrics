"""Jehovah Shammah, Jehovah Nissi: the praise list of 29 Nov 2026 (service-list-2026-11-29.txt) sings
"You are my Ebenezer / You are my Adonai" where the church's old copy has "Jehovah Elohim / Jehovah Ebenezer".
Both are kept: the list's words as "Chorus" (first, so the operator clicks straight through on Sunday) and the old
copy's words as "Chorus 2". The library file keeps its id; the old file is backed up first.

    python update_jehovah_shammah.py            -> builds out/batch-39-updates/, checks words (library untouched)
    python update_jehovah_shammah.py --install  -> also replaces the library file (only if unchanged since batch 17)
"""
import copy, filecmp, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_v2 import make_song, LIBRARY            # noqa: E402
from rebuild_fixed import keep_id                  # noqa: E402
from proread import read_pro                       # noqa: E402

TITLE = "Jehovah Shammah, Jehovah Nissi"
OUT = os.path.join(HERE, "out", "batch-39-updates")
BACKUP = os.path.join(OUT, "replaced")
old_song = next(s for s in json.load(open(os.path.join(HERE, "batch-17.json"), encoding="utf-8")) if s["title"] == TITLE)
song = copy.deepcopy(old_song)
song["from"] = old_song["from"] + ["list:jehovah-shammah"]
song["list_file"] = "service-list-2026-11-29.txt"
song["replaces"] = True
song["parts"] = [
    {"name": "Chorus", "slides": ["Jehovah Shammah\nJehovah Nissi",
                                  "You are my Ebenezer\nYou are my Adonai",
                                  "We give You glory, honour, power and majesty\nYou are the Lord, forever more"],
     "notes": ["As the praise list of 29 Nov 2026 sings it", "", ""]},
    {"name": "Chorus 2", "slides": old_song["parts"][0]["slides"],
     "notes": ["The church's older copy: \"Jehovah Elohim, Jehovah Ebenezer\" in the second slide", "", ""]},
]
song["changes"] = old_song["changes"] + [
    "28 Nov 2026: the praise list's words added as Chorus (\"You are my Ebenezer / You are my Adonai\"); "
    "the older copy's words kept as Chorus 2."]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    json.dump([song], open(os.path.join(OUT, "jehovah-shammah.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    lib = os.path.join(LIBRARY, TITLE + ".pro")
    data = keep_id(make_song(song), lib)
    out_file = os.path.join(OUT, TITLE + ".pro")
    open(out_file, "wb").write(data)
    got = [(g["name"], len(g["slides"])) for g in read_pro(out_file)["groups"]]
    assert got == [("Chorus", 3), ("Chorus 2", 3)], got
    assert read_pro(out_file)["uuid"] == read_pro(lib)["uuid"]
    print("built", out_file, got)
    if "--install" in sys.argv:
        built17 = os.path.join(HERE, "out", "batch-17", TITLE + ".pro")
        if not filecmp.cmp(lib, built17, shallow=False):
            sys.exit("NOT replaced: the library file changed since batch 17 (edited in ProPresenter?)")
        os.makedirs(BACKUP, exist_ok=True)
        shutil.copy2(lib, os.path.join(BACKUP, TITLE + ".pro"))
        shutil.copy2(out_file, lib)
        print("replaced in the library; old file kept in", BACKUP)
