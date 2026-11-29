"""Summarise a scenes.json: time in each scene, the scene changes, hits and moments."""
import collections, json, sys
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open(sys.argv[1], encoding="utf-8"))
tl, ev, dur = d["timeline"], d["events"], d["duration"]
def mmss(t): return f"{int(t // 60)}:{int(t % 60):02d}"
segs = []
for r in tl:
    if not segs or segs[-1][1] != r[2]:
        segs.append([r[0], r[2]])
time_in = collections.Counter()
for (a, s), (b, _) in zip(segs, segs[1:] + [[dur, None]]):
    time_in[s] += b - a
print(f"{d['file']}  {dur/60:.1f} min, {len(segs)} scene changes")
print("  time in scenes:", ", ".join(f"{s} {v/dur*100:.0f}%" for s, v in time_in.most_common()))
c = collections.Counter(k for _, k, _ in ev)
print("  hits and moments:", dict(c))
print(f"  per second: kick {c['kick']/dur:.2f}, snare {c['snare']/dur:.2f}, hat {c['hat']/dur:.2f}")
short = [s for s in segs if True]
print("  scenes:", " | ".join(f"{mmss(a)} {s}" for a, s in segs[:60]))
for k in ("drop", "thunder", "tempo up", "tempo down", "crash", "fill"):
    ts = [mmss(t) for t, kk, _ in ev if kk == k]
    if ts: print(f"  {k}: {len(ts)} at " + ", ".join(ts[:25]))
