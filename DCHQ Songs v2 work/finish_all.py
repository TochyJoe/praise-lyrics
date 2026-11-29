"""After the last batch (HOW-TO-CONTINUE.md, "After the last batch", steps 3-5): add "Not copied" and "Totals" to REVIEW.md,
then set "all_done": true in progress.json. Stops (changes nothing) if any song or medley is still not done.
    python finish_all.py          -> checks and prints what it would write
    python finish_all.py --write  -> writes REVIEW.md and progress.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402

OLD = r"C:\Users\tochy\OneDrive\Documents\ProPresenter Backups\DCHQ Songs (old, retired 28 Nov 2026)"   # moved out of ProPresenter on 28 Nov 2026
NEW = r"C:\Users\tochy\OneDrive\Documents\ProPresenter\Libraries\DCHQ Songs v2"
inv = json.load(open(os.path.join(HERE, "inventory.json"), encoding="utf-8"))
pp = os.path.join(HERE, "progress.json")
prog = json.load(open(pp, encoding="utf-8"))
done = set(prog["done_files"])
left = [it for it in inv if it["kind"] in ("song", "medley", "broken") and not set(it["files"]) & done]
if left:
    sys.exit(f"not finished: {len(left)} groups still to do, first {left[0]['files'][0]!r}")

why = {"empty": "an empty file (no words on its slides)",
       "not a song": "not a song"}
special = {"ACCOUNT DETAILS.pro": "the church's account details, not a song",
           "ACOUNT DETAILS.pro": "the church's account details, not a song",
           "__xml version=_1.0_ encoding=_.pro": "a broken import (the file holds raw XML text, not a song)"}
lines = ["", "## Not copied", "These old files are not in DCHQ Songs v2, each for the reason given. The old library is unchanged, so they "
         "are all still there."]
n_not = 0
for it in inv:
    if it["kind"] in why:
        for f in it["files"]:
            lines.append(f"- {f[:-4]}: {special.get(f, why[it['kind']])}")
            n_not += 1
for f, w in prog.get("not_copied", {}).items():
    lines.append(f"- {f[:-4]}: {w}")
    n_not += 1

used = set()
n_checks = 0
for b in prog["batches"]:
    batch = json.load(open(os.path.join(HERE, f"batch-{b}.json"), encoding="utf-8"))
    for s in batch:
        used |= set(s["from"])
        n_checks += len(s.get("check", []))
songs = sum(len(v["songs"]) for v in prog["batches"].values())
lib = len([f for f in os.listdir(NEW) if f.endswith(".pro")])
old = len([f for f in os.listdir(OLD) if f.endswith(".pro")])
wait = len(prog.get("waiting_for_user", {}))
lines += ["", "## Totals",
          f"- Songs in DCHQ Songs v2: {lib} files ({songs} songs made in {len(prog['batches'])} batches).",
          f"- Old files used: {len(used)} of the {old} in DCHQ Songs (the others are copies already covered, or listed under "
          f"\"Not copied\": {n_not}).",
          f"- Things for the worship leader to confirm: {n_checks} (under \"Confirm\" in each batch), and {wait} questions "
          f"waiting for a yes or no (fuller copies, extra meanings), listed in the batches that found them."]
print("\n".join(lines))
if "--write" in sys.argv:
    rp = os.path.join(HERE, "REVIEW.md")
    text = open(rp, encoding="utf-8").read().rstrip("\n") + "\n" + "\n".join(lines) + "\n"
    open(rp, "w", encoding="utf-8", errors="replace").write(text)
    prog["all_done"] = True
    safejson.dump(prog, pp)
    print("REVIEW.md and progress.json written; all_done = true")
