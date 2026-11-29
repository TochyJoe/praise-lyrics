"""Check that every slide in the new files has exactly the shape of the house slide: the same fields in the same
places, with only words, box height, letter ranges and ids different. Prints any difference."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_v2 import parse, one, TEMPLATE  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def looks_msg(v):
    if len(v) == 36 and v.count(b"-") == 4:   # an id is text, even when its letters happen to look like data
        return False
    try:
        p = parse(v)
        return bool(p) and all(0 < f < 2000 for f, _, _ in p)
    except Exception:
        return False


def shape(b, depth=0):
    """The nesting of field numbers; strings and numbers left out."""
    out = []
    for f, w, v in parse(b):
        if w == 2 and depth < 25 and looks_msg(v) and not v[:5] in (b"{\\rtf",):
            try:
                out.append((f, shape(v, depth + 1)))
                continue
            except Exception:
                pass
        out.append((f, w))
    return tuple(out)


def strip_ranges(sh):
    """The letter ranges differ with the number of lines: leave them out of the shape."""
    if isinstance(sh, tuple):
        return tuple(strip_ranges(x) for x in sh if not (isinstance(x, tuple) and len(x) == 2 and x[0] == 13 and isinstance(x[1], tuple) and x[1] and x[1][0][0] == 1 and len(x[1]) == 2 and x[1][1] == (2, 0)))
    return sh


if __name__ != "__main__":
    raise SystemExit
top = parse(open(TEMPLATE, "rb").read())
ref = strip_ranges(shape(one(top, 13)))
bad = 0
FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[1] if len(sys.argv) > 1 else "out")
for f in sorted(x for x in os.listdir(FOLDER) if x.endswith(".pro")):
    t = parse(open(os.path.join(FOLDER, f), "rb").read())
    tops = [x[0] for x in t]
    for c in [v for ff, w, v in t if ff == 13]:
        s = strip_ranges(shape(c))
        if s != ref:
            bad += 1
            if bad < 3:
                print("DIFF in", f)
                print("  ref", ref)
                print("  got", s)
    print(f"{f:32s} top fields {sorted(set(tops))} slides {tops.count(13)} parts {tops.count(12)}")
print("template top fields", sorted(set(x[0] for x in top)))
print("slides with a different shape:", bad)
