"""verify_words.py for songs made from a list the user pasted (service-list-*.txt) instead of old library copies.

A song's "from" may name "list:<section>" (a "## <section> ..." heading in the list file named by "list_file"),
"v2:<file>.pro" (a song already in DCHQ Songs v2 that the batch updates; read from disk) as well as old .pro copies.
Everything else is verify_words.py unchanged.

    python verify_list.py batch-39.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_words  # noqa: E402

_old_source_text = verify_words.source_text
LIST_FILE = None


def list_section(name):
    out, on = [], False
    for ln in open(os.path.join(HERE, LIST_FILE), encoding="utf-8"):
        if ln.startswith("## "):
            on = ln[3:].split()[0] == name
            continue
        if on:
            out.append(ln.rstrip("\n"))
    assert out, f"no section {name} in {LIST_FILE}"
    return "\n".join(out)


def v2_text(name):
    """A song already in DCHQ Songs v2 (an update of it): its current text, read from disk."""
    from proread import read_pro
    p = read_pro(os.path.join(verify_words.NEW, name))
    out = [p["name"]]
    for g in p["groups"]:
        out.append(g["name"])
        for s in g["slides"]:
            out += [t for _, t in s["texts"]] + ([s["notes"]] if s["notes"] else [])
    return "\n".join(out)


def source_text(files):
    lists = [list_section(f[5:]) for f in files if f.startswith("list:")]
    v2 = [v2_text(f[3:]) for f in files if f.startswith("v2:")]
    old = [f for f in files if not f.startswith(("list:", "v2:"))]
    return "\n".join(([_old_source_text(old)] if old else []) + v2 + lists)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    batch = json.load(open(os.path.join(HERE, sys.argv[1]), encoding="utf-8"))
    LIST_FILE = next(s["list_file"] for s in batch if s.get("list_file"))
    verify_words.source_text = source_text
    sys.exit(verify_words.main(sys.argv[1]))
