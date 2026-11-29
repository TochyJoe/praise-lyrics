"""Write JSON safely. One old file name ("Okwa gi lori ihe biara ilo m.<half an emoji>.pro") holds a lone surrogate, which
cannot be written as UTF-8. Here every lone surrogate is written as a JSON \\u escape (json.load gives the same name back),
and the file is written to a temp file, read back, and only then put in place, so a failed write never breaks it."""
import json
import os
import re

LONE = re.compile("[\ud800-\udfff]")


def dump(obj, path, indent=1):
    text = LONE.sub(lambda m: "\\u%04x" % ord(m.group()), json.dumps(obj, ensure_ascii=False, indent=indent))
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    assert json.load(open(tmp, encoding="utf-8")) == obj, f"{path}: the JSON did not read back the same"
    os.replace(tmp, path)
