"""Writes shots.json (start, end, place of every shot) from the part files and checks that there is no gap. Run it after the shots change: python shadow/shots.py"""
import re, json, os, glob
H = os.path.dirname(os.path.abspath(__file__)); L = []
for f in sorted(glob.glob(H + "/part*.js")):
    for m in re.finditer(r"^\s*sh\(([\d.]+), ([\d.]+),(.*)$", open(f, encoding="utf-8").read(), re.M): p = re.search(r'sp\("(\w+)"', m[3]); q = re.search(r"=> \{ .*?s = (N|D|DAY|M)\(t|[ ,]s = (N|D|DAY|M)\(t", m[3]); L.append([float(m[1]), float(m[2]), p[1] if p else "desert"])
L.sort(); bad = [(a, b) for a, b in zip(L, L[1:]) if abs(a[1] - b[0]) > .001]; assert not bad, bad
L[-1][1] = 498.1; json.dump(L, open(H + "/shots.json", "w")); print(len(L), "shots, no gap;", len({p for *_, p in L}), "places")
