"""Rescue the slide text of a damaged song file that the normal reader can't open (e.g. "Blessed Assurance.pro"):
find every RTF block in the raw bytes and print its text, slide by slide, in file order.

    python salvage_damaged.py "Blessed Assurance.pro"
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proread import rtf_text  # noqa: E402

OLD = r"C:\Users\tochy\OneDrive\Documents\ProPresenter Backups\DCHQ Songs (old, retired 28 Nov 2026)"   # moved out of ProPresenter on 28 Nov 2026

def salvage(name):
    """The rescued slide texts of a damaged file, in order."""
    b = open(os.path.join(OLD, name), "rb").read()
    out = []
    for m in re.finditer(rb"\{\\rtf", b):
        depth, i = 0, m.start()
        while i < len(b):
            c = b[i:i + 1]
            if c == b"\\":
                i += 2
                continue
            if c == b"{":
                depth += 1
            elif c == b"}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        t = rtf_text(b[m.start():i + 1])
        if t.strip():
            out.append(t)
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    b = open(os.path.join(OLD, sys.argv[1]), "rb").read()
    found = 0
    for m in re.finditer(rb"\{\\rtf", b):
        depth, i = 0, m.start()
        while i < len(b):
            c = b[i:i + 1]
            if c == b"\\":
                i += 2
                continue
            if c == b"{":
                depth += 1
            elif c == b"}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        t = rtf_text(b[m.start():i + 1])
        if t.strip():
            found += 1
            print(f"[{found}] " + t.replace("\n", " / "))
    print(f"{found} text blocks rescued")
