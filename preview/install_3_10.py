"""Installs Praise Lyrics 3.10.0 from the test copy into the project (the running app's folder), after backing up 3.9.1.
    python -I preview/install_3_10.py           -> says what it would copy (changes nothing)
    python -I preview/install_3_10.py --apply   -> backs up and copies; then restart with "Start Praise Lyrics.bat"
3.10: Call to Worship section (top line on, big lyrics off), each section sets Big lyrics / Top line; 11 worship
transitions (web/engine.js WT); the Resolume deck may be called "Praise & Worship" (or "Praise Lyrics" as before)."""
import os
import shutil
import sys

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEV = os.path.join(os.environ["LOCALAPPDATA"], "PraiseLyrics", "dev-3.10")
BACKUP = os.path.join(PROJECT, "Backups", "backup-3.9.1")
FILES = ["praise_lyrics.py", "resolume.py", "web/engine.js", "web/control.html", "web/transitions.html"]
KEEP = ["praise_lyrics.py", "resolume.py", "music.py", "scenes.py", "settings.json", "learned.json", "web"]


def main():
    apply = "--apply" in sys.argv
    live = open(os.path.join(PROJECT, "praise_lyrics.py"), encoding="utf-8").read()
    print("project version:", live.split('VERSION = "')[1].split('"')[0])
    print("test copy version:", open(os.path.join(DEV, "praise_lyrics.py"), encoding="utf-8").read().split('VERSION = "')[1].split('"')[0])
    for f in FILES:
        print("  copy", f)
    if not apply:
        print("Dry run only (run with --apply).")
        return
    if os.path.exists(BACKUP):
        sys.exit(f"{BACKUP} exists already: nothing changed")
    os.makedirs(BACKUP)
    for k in KEEP:
        src = os.path.join(PROJECT, k)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(BACKUP, k))
        elif os.path.exists(src):
            shutil.copy2(src, os.path.join(BACKUP, k))
    print("backed up 3.9.1 to", BACKUP)
    for f in FILES:
        shutil.copy2(os.path.join(DEV, f), os.path.join(PROJECT, f))
    print("installed 3.10.0; restart Praise Lyrics with Start Praise Lyrics.bat")


if __name__ == "__main__":
    main()
