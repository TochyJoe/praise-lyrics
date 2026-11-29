"""Add questions for the user to progress.json "waiting_for_user" (27 Nov parallel run).
    python add_wait.py <batch> <key> "<question>" "<file1>|<file2>"   (an existing key: the files are added to it)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safejson  # noqa: E402
import time
b, key, q, files = sys.argv[1], sys.argv[2], sys.argv[3], [f for f in sys.argv[4].split("|") if f]
pp = os.path.join(HERE, "progress.json")
prog = json.load(open(pp, encoding="utf-8"))
w = prog.setdefault("waiting_for_user", {})
names = ", ".join(f'"{f}"' for f in files)
if key in w:
    w[key]["until_then"] += f" Also {names} (batch {b}): in done_files and not_copied."
else:
    w[key] = {"question": q, "asked": time.strftime("%Y-%m-%d %H:%M local") + f", in REVIEW.md batch {b}",
              "until_then": f"{names} in done_files and not_copied; do nothing until the user says yes."}
safejson.dump(prog, pp)
print("waiting_for_user:", len(w), "questions;", key, "ok")
