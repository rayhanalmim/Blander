"""Voices for film 2, from story.txt. python3 hiccup/say.py = count the new lines (free), python3 hiccup/say.py record = record them (costs credits; the proxy adds the key, no key is kept here)"""
import json, base64, pathlib, urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).parent; V = dict(N='N2lVS1w4EtoT3dr4eOWO', J='cgSgspJ2msm6clMCkdW9', W='bIHbv24MWmeRgasZH58o')
MOOD = {2: (.42, .34, .95), 3: (.38, .40, .98), 4: (.38, .42, .93), 5: (.52, .20, .90), 6: (.44, .32, .92), 7: (.44, .32, .92), 8: (.40, .38, .95)}
def story():
    P = {}; n = 0
    for l in (R / 'story.txt').read_text().splitlines():
        if l.startswith('# '): n = int(l[2:].split('|')[0]); P[n] = [l]
        elif l: P[n].append(l)
    return P
def lines(n, who='N'): return [l[2:].split('|')[0].strip() for l in story()[n] if l.startswith(who + ' ')]
def post(url, b): return urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/' + url, json.dumps(b).encode(), {'Content-Type': 'application/json'}), timeout=110)
def ask(j):
    k, v, L, st, sy, sp = j; T = '\n\n'.join(L)
    try: d = json.load(post(f'{V[v]}/with-timestamps?output_format=mp3_44100_128', dict(text=T, model_id='eleven_multilingual_v2', seed=21, voice_settings=dict(stability=st, similarity_boost=.8, style=sy, speed=sp))))
    except urllib.error.HTTPError as e: return f'{k}: ERROR {e.code} {e.read()[:200]}'
    a = d['alignment']; (R / f'raw/{k}.mp3').write_bytes(base64.b64decode(d['audio_base64'])); (R / f'raw/{k}.json').write_text(json.dumps(dict(lines=L, s=a['character_start_times_seconds'], e=a['character_end_times_seconds']))); return f"{k}: {len(T)} letters, {a['character_end_times_seconds'][-1]:.1f} s"
def fx(j):   # laugh and screams: the newer voice model understands [notes]
    k, v, t = j
    try: d = post(f'{V[v]}?output_format=mp3_44100_128', dict(text=t, model_id='eleven_v3', seed=21, voice_settings=dict(stability=.0))).read()
    except urllib.error.HTTPError as e: return f'{k}: ERROR {e.code} {e.read()[:200]}'
    (R / f'raw/{k}.mp3').write_bytes(d); return f'{k}: {len(d) / 16000:.1f} s'
def have():   # narrator lines that are recorded already, in any part
    return {l for f in [*R.glob('raw/p*.json'), *R.glob('raw/[ABCD].json')] for l in json.loads(f.read_text())['lines']}
if __name__ == '__main__':   # only NEW lines are recorded, never a line twice. Without the word "record" it only counts (free).
    J = []
    for n in MOOD:
        L = [l for l in lines(n) if l not in have()]
        if L: J.append((f"p{n}_{len(list(R.glob(f'raw/p{n}*.json')))}", 'N', L, *MOOD[n])); print(n, len(L), 'new of', len(lines(n)), '|', sum(map(len, L)) + 2 * len(L) - 2, 'letters'); print('    ' + '\n    '.join(L))
    old = {l for f in R.glob('raw/[JW]?.json') for l in json.loads(f.read_text())['lines']}
    for w in 'JW':
        for n in range(2, 9): assert all(l in old for l in lines(n, w)), ('new line for', w, n)
    print('all:', sum(sum(map(len, j[2])) + 2 * len(j[2]) - 2 for j in J), 'letters')
    if sys.argv[1:] == ['record']:
        with ThreadPoolExecutor(3) as x: print(*x.map(ask, J), sep='\n')
