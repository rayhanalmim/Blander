"""Captions for YouTube from the spoken words.   python3 tools/srt.py > captions/deleted-day.srt"""
import json, re, pathlib
L = json.loads(re.search(r'LINES\s*=\s*(\[.*\])\s*;', (pathlib.Path(__file__).parent.parent / 'film/words.js').read_text(), re.S).group(1))
f = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
C = []
for a, b, ws in L:
    cur = []
    for i, (w, t) in enumerate(ws):
        cur.append((w, t)); n = len(' '.join(x for x, _ in cur)); nx = len(ws[i + 1][0]) if i + 1 < len(ws) else 99
        if i + 1 == len(ws) or n + nx > 40 or (re.search(r'[.?!]["”]?$', w) and n > 14): C.append([cur[0][1], None if i + 1 < len(ws) else b, ' '.join(x for x, _ in cur)]); cur = []
for i, c in enumerate(C):
    nx = C[i + 1][0] if i + 1 < len(C) else c[0] + 4; c[1] = min(nx - .02, (c[1] or nx) + .35)
    print(i + 1, f(c[0]) + ' --> ' + f(c[1]), c[2], '', sep='\n')
