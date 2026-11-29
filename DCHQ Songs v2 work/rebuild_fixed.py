"""Rebuild the songs that an old build_v2.py bug left short of slides (27 Nov 09:10 run found it).

The bug: when a part had a "notes" list shorter than its slides (for example one note for a 5-slide chorus), the
builder paired slides with notes with zip() and silently dropped the slides that had no note. build_v2.py now pads
the notes, and stops if a slide would be lost.

    python rebuild_fixed.py            -> finds every installed v2 song with fewer slides than its batch JSON,
                                          rebuilds it into out/fixed-notes/ (the library is NOT touched)
    python rebuild_fixed.py --install  -> ONLY when the user has said yes: copies each broken library file to
                                          out/fixed-notes/replaced/ first, then puts the rebuilt file in its place.
                                          The rebuilt file keeps the old file's presentation id, so playlists that
                                          already hold the song still find it.
"""
import filecmp
import glob
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_v2 import LIBRARY, build, make_song, parse, safe_name  # noqa: E402
from proread import read_pro  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = os.path.join(HERE, "out", "fixed-notes")
BACKUP = os.path.join(OUT, "replaced")


def installed_batches():
    """Only the finished, corrected batch-N.json files listed in progress.json (never -draft or -left-out files:
    a draft is the uncorrected automatic draft, and comparing the library with it flags good songs)."""
    progress = json.load(open(os.path.join(HERE, "progress.json"), encoding="utf-8"))
    for n in sorted(progress["batches"], key=int):
        path = os.path.join(HERE, f"batch-{n}.json")
        if os.path.exists(path):
            yield n, path


def untouched_since_install(lib, n):
    """True when the library file is byte for byte what build_v2.py installed (out/batch-N/<file>).
    A file someone edited in ProPresenter afterwards is never replaced: that would undo their edit."""
    built = os.path.join(HERE, "out", f"batch-{n}", os.path.basename(lib))
    return os.path.exists(built) and filecmp.cmp(lib, built, shallow=False)


def broken_songs():
    """Songs the notes bug left SHORT of slides. A library file with more slides than its batch was edited by hand."""
    for n, path in installed_batches():
        for song in json.load(open(path, encoding="utf-8")):
            lib = os.path.join(LIBRARY, safe_name(song["title"]) + ".pro")
            if not os.path.exists(lib):
                continue
            want = sum(len(p["slides"]) for p in song["parts"])
            got = sum(len(g["slides"]) for g in read_pro(lib)["groups"])
            if got < want:
                yield n, os.path.basename(path), song, lib, want, got
            elif got > want:
                print(f"{os.path.basename(path)}: {song['title']}: library file has {got} slides, more than the "
                      f"batch's {want}; probably edited in ProPresenter, left alone")


def keep_id(new_bytes, old_path):
    """The rebuilt file with the old file's presentation id (top-level field 2)."""
    old_id = next(v for f, w, v in parse(open(old_path, "rb").read()) if f == 2)
    return build([[f, w, old_id if f == 2 else v] for f, w, v in parse(new_bytes)])


if __name__ == "__main__":
    install = "--install" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    n = replaced = 0
    for num, batch, song, lib, want, got in broken_songs():
        data = keep_id(make_song(song), lib)
        f = os.path.basename(lib)
        open(os.path.join(OUT, f), "wb").write(data)
        check = sum(len(g["slides"]) for g in read_pro(os.path.join(OUT, f))["groups"])
        assert check == want, f"{f}: rebuilt file has {check} slides, expected {want}"
        n += 1
        print(f"{batch}: {song['title']}: library file has {got} of {want} slides; rebuilt with {check}")
        if install and not untouched_since_install(lib, num):
            print("   NOT replaced: the library file changed since it was installed (edited in ProPresenter?). "
                  "Ask the user.")
            continue
        if install:
            os.makedirs(BACKUP, exist_ok=True)
            if not os.path.exists(os.path.join(BACKUP, f)):
                shutil.copy2(lib, os.path.join(BACKUP, f))
            shutil.copy2(os.path.join(OUT, f), lib)
            replaced += 1
            print("   replaced in the library (old file kept in out/fixed-notes/replaced)")
    print(f"{n} songs rebuilt into out/fixed-notes" +
          (f"; {replaced} replaced in the library" if install else " (library not touched)"))
