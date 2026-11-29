"""Takes the old library "DCHQ Songs" out of ProPresenter and keeps it as a backup (the user's choice, 28 Nov 2026:
"remove the old dchq songs from propresenter or save it as a backup somewhere ... leaving only the new dchq songs v2";
the non-song slides in it stay in the backup only).

    python retire_old_library.py           -> checks everything and says what it would do (changes nothing)
    python retire_old_library.py --apply   -> does it; ProPresenter must be CLOSED (it rewrites its list when it quits)

What --apply does:
1. Copies ProPresenter's library list files (Libraries\\Library and LibraryData) to the project's
   Backups\\propresenter-library-list-2026-11-28.
2. Writes both files again without the "DCHQ Songs" entry (the "DCHQ Songs v2" entry is kept byte for byte).
3. Moves the folder Libraries\\DCHQ Songs to Documents\\ProPresenter Backups\\DCHQ Songs (old, retired 28 Nov 2026).
4. Points the work scripts (OLD = ...) at the new place, so rebuilds and checks still read the church's old copies.
To undo: close ProPresenter, move the folder back, and copy the two backed-up list files back into Libraries.
"""
import os
import re
import shutil
import subprocess
import sys

LIBS = r"C:\Users\tochy\OneDrive\Documents\ProPresenter\Libraries"
OLD_DIR = os.path.join(LIBS, "DCHQ Songs")
NEW_DIR = r"C:\Users\tochy\OneDrive\Documents\ProPresenter Backups\DCHQ Songs (old, retired 28 Nov 2026)"
HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(os.path.dirname(HERE), "Backups", "propresenter-library-list-2026-11-28")
SCRIPTS = ["build_v2.py", "draft.py", "finish_all.py", "inventory.py", "salvage_damaged.py", "verify_words.py"]
LIST_FILES = ["Library", "LibraryData"]


def varint(b, i):
    x = s = 0
    while True:
        c = b[i]; i += 1
        x |= (c & 0x7F) << s; s += 7
        if c < 0x80:
            return x, i


def enc(n):
    out = bytearray()
    while True:
        c = n & 0x7F; n >>= 7
        out.append(c | (0x80 if n else 0))
        if not n:
            return bytes(out)


def entries(b):
    """The library list: field 2 holds one field-1 message per library. Returns the raw messages."""
    assert b[0] == 0x12, "unexpected start"
    n, i = varint(b, 1)
    assert i + n == len(b), "unexpected length"
    out = []
    while i < len(b):
        assert b[i] == 0x0A, "unexpected field"
        m, j = varint(b, i + 1)
        out.append(b[j:j + m]); i = j + m
    return out


def build(msgs):
    body = b"".join(b"\x0a" + enc(len(m)) + m for m in msgs)
    return b"\x12" + enc(len(body)) + body


def path_of(m):
    t = m.decode("utf-8", "replace")
    p = re.search(r"C:\\[^\x00-\x1f]*", t)
    return p.group(0) if p else ""


def main():
    apply = "--apply" in sys.argv
    running = "ProPresenter.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq ProPresenter.exe", "/NH"],
                                                   capture_output=True, text=True).stdout
    plans = {}
    for f in LIST_FILES:
        b = open(os.path.join(LIBS, f), "rb").read()
        msgs = entries(b)
        assert build(msgs) == b, f"{f}: could not read it exactly; nothing changed"
        keep = [m for m in msgs if not path_of(m).endswith("\\DCHQ Songs")]
        gone = [path_of(m) for m in msgs if path_of(m).endswith("\\DCHQ Songs")]
        print(f"{f}: {len(msgs)} libraries {[path_of(m).split(chr(92))[-1] for m in msgs]}; removing {len(gone)}, keeping "
              f"{[path_of(m).split(chr(92))[-1] for m in keep]}")
        assert any(path_of(m).endswith("\\DCHQ Songs v2") for m in keep), "DCHQ Songs v2 is not in the list; nothing changed"
        plans[f] = build(keep) if gone else None
    print("old folder:", OLD_DIR, "exists" if os.path.isdir(OLD_DIR) else "NOT FOUND")
    print("backup place:", NEW_DIR, "(already there!)" if os.path.exists(NEW_DIR) else "(free)")
    print("ProPresenter is", "RUNNING" if running else "closed")
    if not apply:
        print("Dry run only. Close ProPresenter, then run with --apply.")
        return
    if running:
        sys.exit("ProPresenter is running: close it first (it rewrites its library list when it quits). Nothing changed.")
    assert os.path.isdir(OLD_DIR) and not os.path.exists(NEW_DIR)
    os.makedirs(BACKUP, exist_ok=True)
    for f in LIST_FILES:
        shutil.copy2(os.path.join(LIBS, f), os.path.join(BACKUP, f))
    print("1. list files backed up to", BACKUP)
    for f, data in plans.items():
        if data is None:
            continue
        tmp = os.path.join(LIBS, f + ".tmp")
        open(tmp, "wb").write(data)
        assert entries(open(tmp, "rb").read()) == entries(data)
        os.replace(tmp, os.path.join(LIBS, f))
    print("2. ProPresenter's list now holds only DCHQ Songs v2")
    os.makedirs(os.path.dirname(NEW_DIR), exist_ok=True)
    shutil.move(OLD_DIR, NEW_DIR)
    print("3. old library moved to", NEW_DIR, "-", len(os.listdir(NEW_DIR)), "files")
    for s in SCRIPTS:
        p = os.path.join(HERE, s)
        t = open(p, encoding="utf-8").read()
        new = t.replace('OLD = r"' + OLD_DIR + '"', 'OLD = r"' + NEW_DIR + '"   # moved out of ProPresenter on 28 Nov 2026')
        if new != t:
            open(p, "w", encoding="utf-8").write(new)
    print("4. work scripts now read the old copies from the backup place")
    print("Done. Open ProPresenter: only DCHQ Songs v2 should be in the library list.")


if __name__ == "__main__":
    main()
