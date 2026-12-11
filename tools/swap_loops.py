"""Put re-rendered loops of a group folder into Resolume in place of the old ones (10 Dec 2026, Igbo loops).

Resolume keeps every loaded clip's video open, so an old video can't simply be replaced or moved away. Instead:
render the new version under a new name (same title before " - "), then run

    python tools/swap_loops.py Igbo            show what would change, change nothing
    python tools/swap_loops.py Igbo --go       swap the clips that aren't playing
    python tools/swap_loops.py Igbo --go --wait   ... and wait for any that are playing to stop (up to 10 hours)

For each title the newest .mov in the folder is the one wanted. A Praise/Worship clip of that name still on an older
video gets the new one opened into it (name kept, BPM Sync on praise clips). A clip that is playing is never touched.
Once no clip uses them, the older videos (.mov and its "(spare).mp4") move to the folder's "Not used". Nothing is deleted.
"""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import resolume as rs  # noqa: E402

ROOT = os.path.join(os.path.expanduser("~"), "Videos", "Praise Backgrounds")


def wanted(folder):
    """{title: (newest .mov, [older .movs])}"""
    found = {}
    for n in os.listdir(folder):
        if n.lower().endswith(".mov"):
            title = n.split(" - ")[0].strip()
            found.setdefault(title, []).append(os.path.join(folder, n))
    out = {}
    for title, paths in found.items():
        paths.sort(key=os.path.getmtime, reverse=True)
        out[title] = (paths[0], paths[1:])
    return out


def clips(api):
    mine = rs.our_layers(api.get("/composition"))
    return [(layer, c) for layer in (rs.PRAISE, rs.WORSHIP) for c in rs.filled(mine.get(layer) or {})]


def same(a, b):
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def swap_one(api, layer, c, title, path):
    if api.post(f"/composition/clips/by-id/{c['id']}/open", rs.file_url(path)) not in (200, 204):
        return False
    clip = None
    for _ in range(20):                          # its name back at once: the app's director looks for it every 3 s
        clip = api.get(f"/composition/clips/by-id/{c['id']}")
        api.set(clip["name"]["id"], title)
        if same(rs.clip_path(clip), path):
            break
        time.sleep(0.1)
    if layer == rs.PRAISE and isinstance(clip.get("transporttype"), dict):
        api.set(clip["transporttype"]["id"], "BPM Sync")
    return same(rs.clip_path(clip), path)


def move_aside(folder, old):
    dest = os.path.join(folder, "Not used")
    os.makedirs(dest, exist_ok=True)
    base = old[:-4]
    for src in (old, base + " (spare).mp4"):
        if not os.path.exists(src):
            continue
        for _ in range(20):
            try:
                shutil.move(src, os.path.join(dest, os.path.basename(src)))
                print("  moved to Not used:", os.path.basename(src), flush=True)
                break
            except OSError:
                time.sleep(0.5)
        else:
            print("  still in use, left in place:", os.path.basename(src), flush=True)


def run(group, go, wait):
    folder = os.path.join(ROOT, group)
    api = rs.Api(8080)
    want = wanted(folder)
    t0 = time.time()
    told = False
    while True:
        waiting = []
        for layer, c in clips(api):
            title = (rs.v(c.get("name")) or "").strip()
            if title not in want or same(rs.clip_path(c), want[title][0]):
                continue
            new = want[title][0]
            if not go:
                print(f"{title}: would open {os.path.basename(new)}", flush=True)
                continue
            if rs.v(c.get("connected")) == "Connected":
                waiting.append(title)
                continue
            ok = swap_one(api, layer, c, title, new)
            print(f"{title}: {'now' if ok else 'NOT VERIFIED'} {os.path.basename(new)}", flush=True)
        if go:
            time.sleep(1.0)
            for title in {(rs.v(c.get('name')) or '').strip() for _, c in clips(api)}:   # a duplicate made meanwhile
                same_name = [(L, c) for L, c in clips(api) if (rs.v(c.get("name")) or "").strip() == title]
                for L, c in same_name[1:]:
                    if title in want and rs.v(c.get("connected")) != "Connected":
                        api.post(f"/composition/clips/by-id/{c['id']}/clear")
                        print(f"{title}: cleared a duplicate clip", flush=True)
            used = {os.path.normcase(rs.clip_path(c)) for _, c in clips(api)}
            for title, (new, olds) in want.items():
                for old in olds:
                    if os.path.normcase(old) not in used and os.path.exists(old):
                        move_aside(folder, old)
        if not (go and wait and waiting) or time.time() - t0 > 10 * 3600:
            break
        if not told:
            print("playing now, waiting:", ", ".join(waiting), flush=True)
            told = True
        time.sleep(10)
    if waiting:
        print("left for later (playing):", ", ".join(waiting), flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        print(__doc__)
        sys.exit(1)
    run(a[0], "--go" in a, "--wait" in a)
