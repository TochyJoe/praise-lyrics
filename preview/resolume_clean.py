"""Makes the clean Resolume composition for the service (the user's choice, 28 Nov 2026: "Keep as Manual deck").
Works on the composition open in Resolume, through Resolume's web control (port 8080). Resolume cannot be told to
save over the web, so afterwards the user saves it once with File > Save As: "DCHQ Service".

    python -I preview/resolume_clean.py           -> says what it would do (changes nothing)
    python -I preview/resolume_clean.py --apply   -> does it

What it does:
1. Removes the decks named "empty" that hold no clips (checked in the saved composition file).
2. Renames the deck "Video Wall Resources" to "Manual" (all its clips stay; everything that is not Praise and Worship).
3. Renames the deck "Praise Lyrics" to "Praise & Worship" (only with Praise Lyrics 3.10 or newer running, which knows
   the new name; 3.9 looks for "Praise Lyrics").
4. Gives the loops in our Praise and Worship layers their own names where a clip carries one of our loop names
   (Gele, Adire, Akwete, Gangan drum) but plays another file, so the app never takes them for our loops.
Your manual layers (1-5: Layer #, Layer #, Right Screen, Left Screen, Top Layer) are not touched.
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

API = "http://127.0.0.1:8080/api/v1"
SAVED = r"C:\Users\tochy\OneDrive\Documents\Resolume Arena\Compositions\Sunday service.avc"
OURS = {"gele": "Gele - green", "adire": "Adire - blue", "akwete": "Akwete - wine", "gangan drum": "Gangan drum - amber"}


def call(method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(API + path, data=data, method=method, headers={"Content-Type": "application/json"} if data else {})
    with urllib.request.urlopen(req, timeout=10) as r:
        raw = r.read()
        return json.loads(raw) if raw.strip() else None


def v(o):
    return o.get("value") if isinstance(o, dict) else o


def saved_clip_counts():
    """Clips per deck in the saved composition file (the web control only shows the selected deck's clips)."""
    out = {}
    for deck in ET.parse(SAVED).getroot().iter("Deck"):
        uid = deck.get("uniqueId")
        if uid:
            out[uid] = sum(1 for c in deck.iter("Clip") for p in c.iter("Param") if p.get("name") == "Name")
    return out


def main():
    apply = "--apply" in sys.argv
    comp = call("GET", "/composition")
    print("composition:", v(comp.get("name")))
    try:
        ver = json.loads(urllib.request.urlopen("http://127.0.0.1:8777/api/version", timeout=5).read())["version"]
    except Exception:  # noqa: BLE001
        ver = "?"
    new_app = tuple(int(x) for x in re.findall(r"\d+", ver)[:2]) >= (3, 10) if ver != "?" else False
    counts = saved_clip_counts()
    todo = []
    for d in comp["decks"]:
        name, did = (v(d.get("name")) or "").strip(), d["id"]
        n = counts.get(str(did))
        if name.lower() == "empty":
            if n == 0 and not v(d.get("selected")):
                todo.append(("remove the empty deck", "DELETE", f"/composition/decks/by-id/{did}", None))
            else:
                print(f"  keeping deck '{name}' ({n} clips in the saved file, selected={v(d.get('selected'))})")
        elif name == "Video Wall Resources":
            todo.append(("rename 'Video Wall Resources' to 'Manual'", "PUT", f"/composition/decks/by-id/{did}", {"name": {"value": "Manual"}}))
        elif name == "Praise Lyrics":
            if new_app:
                todo.append(("rename 'Praise Lyrics' to 'Praise & Worship'", "PUT", f"/composition/decks/by-id/{did}", {"name": {"value": "Praise & Worship"}}))
            else:
                print(f"  not renaming 'Praise Lyrics' yet: the app running is {ver}; 3.10 knows the new name")
    for g in comp.get("layergroups", []) or []:
        if (v(g.get("name")) or "").strip() != "Praise Lyrics":
            continue
        for L in g.get("layers", []):
            if (v(L.get("name")) or "").strip() not in ("Praise", "Worship"):
                continue
            for c in L.get("clips", []):
                nm = (v(c.get("name")) or "").strip()
                fi = ((c.get("video") or {}).get("fileinfo") or {}).get("path") or ""
                stem = os.path.splitext(os.path.basename(fi))[0]
                if nm.lower() in OURS and stem and stem != OURS[nm.lower()]:
                    short = stem if len(stem) <= 48 else stem[:45].rstrip() + "..."
                    todo.append((f"clip '{nm}' in {v(L.get('name'))} plays '{stem}': name it '{short}'", "PUT",
                                 f"/composition/clips/by-id/{c['id']}", {"name": {"value": short}}))
    print("To do:" if todo else "Nothing to do.")
    for what, *_ in todo:
        print("  -", what)
    if not apply:
        print("Dry run only (run with --apply to do it).")
        return
    for what, method, path, body in todo:
        call(method, path, body)
        print("  done:", what)
    print("Now in Resolume: File > Save As... and name it  DCHQ Service")


if __name__ == "__main__":
    main()
