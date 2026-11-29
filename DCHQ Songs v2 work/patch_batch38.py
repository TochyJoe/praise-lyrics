"""Batch 38: the damaged file "Blessed Assurance.pro" (HOW-TO-CONTINUE.md, "After the last batch", step 2).
The normal reader cannot open it; salvage_damaged.py rescues its 12 slides of text. The song is made straight from that
rescued text (no word typed by hand): 3 verses of 2 slides, and the refrain (two one-line slides) on one slide.
Checked on hymnary.org on 27 Nov 13:45 (hymnary.org/text/blessed_assurance_jesus_is_mine): Fanny Crosby, 1873; tune
ASSURANCE by Phoebe P. Knapp. Everything matches except verse 2's first word ("communion" in the church's copy,
"submission" in hymnary's text): kept as the church sings it, listed for the worship leader.
Run: python patch_batch38.py -> batch-38.json and batch-38-left-out.json (safe to re-run)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402
from salvage_damaged import salvage  # noqa: E402

FILE = "Blessed Assurance.pro"
raw = salvage(FILE)
assert len(raw) == 12, f"expected 12 rescued slides, got {len(raw)}"


def tidy(ln):
    s = ln.replace("’", "'").replace("‘", "'").strip()
    s = re.sub(r"\s{2,}", " ", s)
    s = re.sub(r"[,;:.]+$", "", s).rstrip()
    s = re.sub(r"\bhis\b", "His", s)          # capital for the Lord, as hymnary prints it
    return s[:1].upper() + s[1:]


slides = [[tidy(x) for x in t.split("\n") if x.strip()] for t in raw]
# rescued order: V1 a, V1 b, refrain 1, refrain 2, V2 a, V2 b, refrain 1, refrain 2, V3 a, V3 b, refrain 1, refrain 2
refrain = slides[2] + slides[3]
assert slides[6] + slides[7] == refrain and slides[10] + slides[11] == refrain, "the refrain differs between verses"
song = {
    "title": "Blessed Assurance",
    "from": [FILE],
    "details": {"author": "Fanny Crosby (words), Phoebe P. Knapp (music)", "publisher": "Public domain", "year": "1873"},
    "parts": [
        {"name": "Verse 1", "slides": ["\n".join(slides[0]), "\n".join(slides[1])]},
        {"name": "Chorus", "slides": ["\n".join(refrain)],
         "notes": ["Hymnals print these two lines twice (hymnary.org): sung 2 times"]},
        {"name": "Verse 2", "slides": ["\n".join(slides[4]), "\n".join(slides[5])]},
        {"name": "Verse 3", "slides": ["\n".join(slides[8]), "\n".join(slides[9])]},
    ],
    "order": ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus"],
    "changes": [
        "The old file is damaged (ProPresenter cannot open it): its 12 slides of text were rescued from the file's bytes.",
        "The refrain, typed three times as two one-line slides, written once on one slide and the order saved.",
        "Checked word by word on hymnary.org (Fanny Crosby, 1873): all the same except one word (see check). \"His\" with a "
        "capital for the Lord, as hymnary prints it; commas and full stops at line ends taken out.",
    ],
    "check": [
        "Verse 2 starts \"Perfect communion, perfect delight\" in your copy; hymnary.org's text has \"Perfect submission, perfect "
        "delight\" (verse 3 then starts \"Perfect submission, all is at rest\"). Kept as your copy has it. Which does the church sing?",
        "Hymnals print the refrain's two lines twice; your copy has them once (the note on the Chorus says so).",
    ],
}
for p in song["parts"]:
    for t in p["slides"]:
        assert 1 <= len(t.split("\n")) <= 2, t[:30]
safejson.dump([song], os.path.join(HERE, "batch-38.json"))
safejson.dump({"left_out": {}, "review": []}, os.path.join(HERE, "batch-38-left-out.json"))
print("1 song: Blessed Assurance (from the rescued text of the damaged file)")
