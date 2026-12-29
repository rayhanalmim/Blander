"""When does which mouth open, and how round is it? From the times of the letters in our own recordings (raw/*.json).   python tools/lips.py pyramid   -> pyramid/lips.js. Free: nothing is recorded again."""
import sys, json, glob, re, numpy as np
D = sys.argv[1]; FPS = 24; L = json.load(open(D + "/lines.json"))["lines"]; V = {}
OPEN = {**{c: .24 for c in "bcdfghjklmnpqrstvwxyz"}, "a": 1., "e": .62, "i": .48, "o": .82, "u": .50, "y": .40, "m": 0., "b": 0., "p": 0., "f": .08, "v": .08, "w": .30, "s": .20, "h": .45, "r": .32}; ROUND = {"o": .85, "u": 1., "w": 1., "q": .8}
for f in sorted(glob.glob(D + "/raw/*.json")):
    d = json.load(open(f)); pos = 0
    for l in d["lines"]:
        p = d["c"].find(l, pos)
        if p < 0: continue
        pos = p + len(l); V[d["who"], d["part"], l] = [(c, d["s"][p + i], d["e"][p + i]) for i, c in enumerate(l)]
out, miss = [], []
for l in L:
    if l["who"] in ("FX", "N") or l["end"] <= l["start"]: continue
    k = V.get((l["who"], l["part"], l["text"])) or next((v for (w, p, x), v in V.items() if w == l["who"] and x == l["text"]), None)
    if not k: miss.append((l["who"], l["part"], l["text"])); continue
    a, b = k[0][1], k[-1][2]; f = (l["end"] - .06 - l["start"] - .02) / max(.05, b - a); n = int((l["end"] - l["start"]) * FPS) + 2; o, r = np.zeros(n), np.zeros(n); T = np.arange(n) / FPS
    for i, (c, s, e) in enumerate(k):
        c = c.lower(); s, e = (s - a) * f + .02, (e - a) * f + .02
        if c not in OPEN or (c == "e" and (i + 1 == len(k) or not k[i + 1][0].isalpha()) and i and k[i - 1][0].isalpha()): continue   # a silent e at the end of a word
        e = min(e, s + .22); m = (s + e) / 2; w = max(.055, (e - s) * .75); g = np.exp(-((T - m) / w) ** 2); o = np.maximum(o, OPEN[c] * g); r = np.maximum(r, ROUND.get(c, 0) * g)
        if c in "mbp": o *= 1 - np.exp(-((T - m) / .035) ** 2)   # the lips close
    out.append([l["who"], l["start"], "".join(str(int(round(x * 9))) for x in np.clip(o, 0, 1)), "".join(str(int(round(x * 9))) for x in np.clip(r, 0, 1))])
open(D + "/lips.js", "w").write("// Made by tools/lips.py from our own recordings: who speaks, from when, how far the mouth is open and how round it is (0..9), 24 steps a second.\nexport const LIPS24 = " + json.dumps(out, separators=(",", ":")).replace("],[", "],\n[") + ";\n"); print(D, len(out), "lines;", "without letters:", miss)
