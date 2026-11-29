"""After a batch is installed: add it to progress.json and add its section to REVIEW.md.
    python finish_batch.py <work folder> N"""
import json
import os
import sys

HERE, N = sys.argv[1], sys.argv[2]
batch = json.load(open(os.path.join(HERE, f"batch-{N}.json"), encoding="utf-8"))
lo_path = os.path.join(HERE, f"batch-{N}-left-out.json")
lo = json.load(open(lo_path, encoding="utf-8")) if os.path.exists(lo_path) else {"left_out": {}, "review": []}

pp = os.path.join(HERE, "progress.json")
prog = json.load(open(pp, encoding="utf-8"))
assert N not in prog["batches"], f"batch {N} is already in progress.json"
done = prog["done_files"]
for s in batch:
    for f in s["from"]:
        if f not in done:
            done.append(f)
for f, why in lo["left_out"].items():
    if f not in done:
        done.append(f)
    prog.setdefault("not_copied", {})[f] = why
prog["batches"][N] = {"songs": [s["title"] for s in batch], "installed": True}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import safejson  # noqa: E402  (one old file name holds half an emoji: see safejson.py)
safejson.dump(prog, pp)

lines = [f"", f"## Batch {N} ({len(batch)} songs)", ", ".join(s["title"] for s in batch)]
if lo["left_out"] or lo["review"]:
    lines += ["", "Not copied from this batch:"]
    lines += [f"- {r}" for r in lo["review"]]
checks = [(s["title"], c) for s in batch for c in s.get("check", [])]
if checks:
    lines += ["", "Confirm:"] + [f"- {t}: {c}" for t, c in checks]
rp = os.path.join(HERE, "REVIEW.md")
text = open(rp, encoding="utf-8").read().rstrip("\n") + "\n" + "\n".join(lines) + "\n"
open(rp, "w", encoding="utf-8").write(text)
print(f"batch {N}: {len(batch)} songs added; done_files now {len(done)}; {len(checks)} things to confirm")
