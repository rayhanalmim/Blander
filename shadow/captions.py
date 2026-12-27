"""Makes captions/shadow-king.srt from lines.json: python shadow/captions.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); out = []; f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
def parts(s, m=42):   # short pieces, cut after a sentence or a comma if that is possible
    L = []
    for q in re.findall(r"[^.?!]+[.?!]+(?:\s|$)|[^.?!]+$", s):
        q = q.strip()
        while len(q) > m: h = len(q) / 2 if len(q) <= 2 * m else m * .8; c = min((i for i, x in enumerate(q) if x == " " and 0 < i <= m), key=lambda i: abs(i - h) - 7 * (q[i - 1] in ",.")) ; L.append(q[:c].strip()); q = q[c:].strip()
        if L and len(L[-1]) + len(q) < 26 and L[-1][-1] in ".?!": L[-1] += " " + q
        elif q: L.append(q)
    return L
for l in json.load(open(H + "/lines.json"))["lines"]:
    if l["who"] == "FX": continue
    P = parts(l["text"]); n = sum(map(len, P)); t = l["start"]
    for p in P: e = t + (l["end"] - l["start"]) * len(p) / n; out.append((t, e, p)); t = e
out = [(a, min(max(b, a + .7), out[i + 1][0] if i + 1 < len(out) else 1e9), p) for i, (a, b, p) in enumerate(out)]
open(H + "/../captions/shadow-king.srt", "w", encoding="utf-8").write("".join(f"{i + 1}\n{f(a)} --> {f(b)}\n{p}\n\n" for i, (a, b, p) in enumerate(out))); print(len(out), "captions, shortest %.2f s" % min(b - a for a, b, _ in out), "longest text", max(len(p) for *_, p in out))
