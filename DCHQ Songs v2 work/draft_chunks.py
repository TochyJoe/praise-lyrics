"""Draft ALL the songs not yet done at once, split into consecutive batches, so several batches can be corrected by hand
side by side (27 Nov 13:40: the user asked to finish fast). Same drafting as draft.py (it imports it), but each batch
gets batch-N-draft.json (the saved draft, read by patch_batchN.py), batch-N.json (a copy) and batch-N-sources.txt.
Chunk cuts never separate two neighbours that start with the same two words (they may be copies of one song).

    python draft_chunks.py 29 8      -> batches 29..36
Never re-run it after any of those batches is in progress.json (it would draft different songs under the same numbers).
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draft  # noqa: E402
import safejson  # noqa: E402
from proread import read_pro  # noqa: E402


def first_word(it):
    w = draft.plain(it["key"]).split()
    return " ".join(w[:2])


def main():
    start, n_chunks = int(sys.argv[1]), int(sys.argv[2])
    items = json.load(open(os.path.join(HERE, "inventory.json"), encoding="utf-8"))
    prog = json.load(open(os.path.join(HERE, "progress.json"), encoding="utf-8"))
    for n in range(start, start + n_chunks):
        assert str(n) not in prog["batches"], f"batch {n} is already in progress.json"
        assert not os.path.exists(os.path.join(HERE, f"batch-{n}-draft.json")), f"batch-{n}-draft.json exists already"
    done = set(prog["done_files"])
    pick = [it for it in items if it["kind"] == "song" and not set(it["files"]) & done]
    size = -(-len(pick) // n_chunks)
    chunks, cur = [], []
    for it in pick:
        if len(cur) >= size and len(chunks) < n_chunks - 1 and first_word(it) != first_word(cur[-1]):
            chunks.append(cur)
            cur = []
        cur.append(it)
    chunks.append(cur)
    for k, chunk in enumerate(chunks):
        n = start + k
        log_all = collections.Counter()
        songs = [draft.draft_item(it, log_all) for it in chunk]
        safejson.dump(songs, os.path.join(HERE, f"batch-{n}-draft.json"))
        safejson.dump(songs, os.path.join(HERE, f"batch-{n}.json"))
        with open(os.path.join(HERE, f"batch-{n}-sources.txt"), "w", encoding="utf-8", errors="replace") as out:
            for it in chunk:
                rel = it.get("related")
                out.write(f"\n##### {len(it['files'])} file(s)" + (f"   related: {rel}" if rel else "") + "\n")
                for f in it["files"]:
                    p = read_pro(os.path.join(draft.OLD, f))
                    out.write(f"=== {f} | name: {p['name']}\n")
                    for g in p["groups"]:
                        out.write(f"  [{g['name']}]\n")
                        for s in g["slides"]:
                            t = max((x for _, x in s["texts"]), key=len, default="")
                            out.write("    " + (t.replace("\n", " / ") if t.strip() else "(empty)") + "\n")
        print(f"batch {n}: {len(songs)} drafts ({chunk[0]['key'][:24]} .. {chunk[-1]['key'][:24]}); first file {songs[0]['from'][0]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
