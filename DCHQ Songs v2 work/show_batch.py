"""Print a batch's songs in full (for reading), e.g. python show_batch.py batch-2.json 0 13"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
b = json.load(open(sys.argv[1], encoding="utf-8"))
a, z = int(sys.argv[2]), int(sys.argv[3])
for k in range(a, min(z, len(b))):
    s = b[k]
    print(f"\n[{k}] {s['title']}  from {s['from']}")
    for p in s["parts"]:
        notes = p.get("notes") or []
        for j, t in enumerate(p["slides"]):
            n = f"   {{notes: {notes[j]}}}" if j < len(notes) and notes[j] else ""
            print(f"   {p['name']:12s}| " + t.replace("\n", " / ") + n)
    if s["order"]: print("   ORDER:", ", ".join(s["order"]))
    for c in s["check"]: print("   CHECK:", c)
