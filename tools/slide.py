"""Does a foot slide while it stands? python3 tools/slide.py LIST.json [LIST.json ...] (lists: node tools/feet.js SCENE LIST.json 1 0/4 slide)"""
import json, sys, collections
B = collections.defaultdict(list)
for f in sys.argv[1:]:
    for q in json.load(open(f)):
        if not q.get("bad") and len(q["feet"]) == 2: B[q["shot"], q["a"]].append(q)
n = 0
for (sh, a), L in sorted(B.items()):
    L.sort(key=lambda q: q["t"]); go = sl = k = 0; worst = 0
    for p, q in zip(L, L[1:]):
        d = [((u[0] - v[0]) ** 2 + (u[2] - v[2]) ** 2) ** .5 for u, v in zip(p["feet"], q["feet"])]; m = min(d); go += max(d)
        if any(u[3] for u in q["feet"]): continue
        for u, v, e in zip(p["feet"], q["feet"], d):   # a foot that lies flat on the ground in both pictures must not move
            if u[4] < .002 and v[4] < .002: k += 1; sl += e; worst = max(worst, e)
    if go > .06:
        n += 1; r = sl / go; print(f"{'BAD ' if worst > .006 else 'good'} shot {sh} at {a}: way of the feet {go:.2f}, slides {sl * 100:.1f} cm in all, worst picture {worst * 100:.1f} cm")
print("shots with moving feet:", n)
