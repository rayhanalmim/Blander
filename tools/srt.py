"""Captions for YouTube from the spoken words.   python3 tools/srt.py > captions/deleted-day.srt"""
import json, re, pathlib
L = json.loads(re.search(r'LINES\s*=\s*(\[.*\])\s*;', (pathlib.Path(__file__).parent.parent / 'film/words.js').read_text(), re.S).group(1))
f = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
C = []
def cut(ws, end):   # long lines are halved near the middle, best after a comma or full stop
    t = ' '.join(x for x, _ in ws)
    if len(t) <= 42 and not (len(t) > 22 and re.search(r'[.?!]["\u201d]? \S', t)): C.append([ws[0][1], end, t]); return
    def cost(i): l = len(' '.join(x for x, _ in ws[:i])); return abs(l - len(t) / 2) - (30 if re.search(r'[.?!]["\u201d]?$', ws[i - 1][0]) else 9 if ws[i - 1][0][-1] == ',' else 0)
    i = min(range(1, len(ws)), key=cost); cut(ws[:i], None); cut(ws[i:], end)
for a, b, ws in L: cut(ws, b)
for i, c in enumerate(C):
    nx = C[i + 1][0] if i + 1 < len(C) else c[0] + 4; c[1] = min(nx - .02, (c[1] or nx) + .35)
    print(i + 1, f(c[0]) + ' --> ' + f(c[1]), c[2], '', sep='\n')
