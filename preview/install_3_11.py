"""Installs Praise Lyrics 3.11.0 from the test copy into the project (the running app's folder), after backing up 3.10.0.
    python -I preview/install_3_11.py           -> says what it would copy (changes nothing)
    python -I preview/install_3_11.py --apply   -> backs up and copies; then restart with "Start Praise Lyrics.bat"
3.11: the Manual button (the wall fades out over 4 s before Resolume goes to the Manual deck, and fades back in when a
section is picked), and the intro clips (Videos\\Praise Backgrounds\\Intros: DC Angels logo, then Praise hype for Praise,
then the section's background, each on the last frame of the one before), with an on/off switch on the control page."""
import filecmp
import os
import shutil
import sys

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEV = os.path.join(os.environ["LOCALAPPDATA"], "PraiseLyrics", "dev-3.11")
BACKUP = os.path.join(PROJECT, "Backups", "backup-3.10.0")
FILES = ["praise_lyrics.py", "resolume.py", "web/control.html"]
SAME = ["music.py", "scenes.py", "web/engine.js", "web/output.html", "web/strip.js", "web/transitions.html"]
KEEP = ["praise_lyrics.py", "resolume.py", "music.py", "scenes.py", "settings.json", "learned.json", "web"]


def version(path):
    return open(path, encoding="utf-8").read().split('VERSION = "')[1].split('"')[0]


def main():
    apply = "--apply" in sys.argv
    print("project version:", version(os.path.join(PROJECT, "praise_lyrics.py")))
    print("test copy version:", version(os.path.join(DEV, "praise_lyrics.py")))
    differ = [f for f in SAME if not filecmp.cmp(os.path.join(PROJECT, f), os.path.join(DEV, f), shallow=False)]
    if differ:
        sys.exit(f"these should be the same in both but are not, nothing changed: {differ}")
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
    print("backed up 3.10.0 to", BACKUP)
    for f in FILES:
        shutil.copy2(os.path.join(DEV, f), os.path.join(PROJECT, f))
    print("installed", version(os.path.join(PROJECT, "praise_lyrics.py")) + "; restart Praise Lyrics with Start Praise Lyrics.bat")


if __name__ == "__main__":
    main()
