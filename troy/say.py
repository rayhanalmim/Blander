"""Voices for film 5, from story.txt. python3 troy/say.py = only count (free). python3 troy/say.py record [parts, e.g. 1 2] = record the lines that are missing (costs credits; the proxy adds the key, no key is kept here).
Every recording is one person in one part, so that the acting stays in one piece. A line is never recorded twice."""
import json, base64, pathlib, re, urllib.request, urllib.error, sys
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).parent
WHO = dict(N=('N2lVS1w4EtoT3dr4eOWO', .5, .96), W=('bIHbv24MWmeRgasZH58o', .45, .96), M=('dmWfLQZJq7wNPv9WmtiM', .45, .96), L=('mrQhZWGbb2k9qWJb5qeA', .45, 1.), R=('loY1uopAz31XyhAEhNSa', .45, 1.), K=('nuNMqNdrDex14QQRI9Jq', .4, 1.), G=('SOYHLrjzK2X1ezoPC6cr', .45, 1.), C=('RXtWW6etvimS8QJ5nhVk', .55, .96), A=('V1ThYH2bR7pWHIpXpKPj', .45, .98), D=('XjGYkUkzth8BPs29fmcV', .45, 1.), S=('zYcjlYFOd3taleS0gkk3', .45, 1.), U=('gRPwZFYxBbXTrxXJzU6u', .5, .92))
# Callum, Will, Emma (wry hero), Timmy (anxious nerd), Valf (sarcastic), Jayjay (youthful character), Harry (fierce warrior), Fiona (chill), Charlie (pompous, theatrical), Teddy Twinkle, Edward (loud), Father Ambrose (deep)
def story():
    P = {}; n = 0
    for l in (R / 'story.txt').read_text().splitlines():
        if l.startswith('# '): n = int(l[2:].split('|')[0]); P[n] = [l]
        elif l: P[n].append(l)
    return P
def split(l):   # 'K [friendly] Hello. | .3' -> who, note, words, gap
    m = re.match(r'([A-Z]|FX) (\[[^\]]*\] )?(.*?) \| (-?[\d.]+)$', l); return m and (m[1], (m[2] or '').strip(), m[3], float(m[4]))
def have(): return {(d['who'], d['part'], l) for f in R.glob('raw/*.json') for d in [json.loads(f.read_text())] for l in d['lines']}
def jobs(parts):
    H = have(); J = []
    for n, L in story().items():
        if parts and n not in parts: continue
        for w in WHO:
            q = [s for l in L if (s := split(l)) and s[0] == w and (w, n, s[2]) not in H]
            if q: J.append((n, w, q))
    return J
text = lambda q: '\n\n'.join((a + ' ' if a else '') + x for _, a, x, _ in q)
def ask(j, model='eleven_v4'):
    n, w, q = j; v, st, sp = WHO[w]; T = text(q); b = dict(text=T, model_id=model, seed=21, voice_settings=dict(stability=st, similarity_boost=.8, speed=sp))
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_128', json.dumps(b).encode(), {'Content-Type': 'application/json'}), timeout=170))
    except urllib.error.HTTPError as e: return f'{n}{w}: ERROR {e.code} {e.read()[:300]}'
    k = f"{n}{w}{len(list(R.glob(f'raw/{n}{w}*.json')))}"; (R / f'raw/{k}.mp3').write_bytes(base64.b64decode(d['audio_base64'])); a = d['alignment']
    (R / f'raw/{k}.json').write_text(json.dumps(dict(who=w, part=n, model=model, lines=[x for _, _, x, _ in q], c=''.join(a['characters']), s=a['character_start_times_seconds'], e=a['character_end_times_seconds']))); return f"{k}: {len(T)} letters, {a['character_end_times_seconds'][-1]:.1f} s"
if __name__ == '__main__':
    A = sys.argv[1:]; J = jobs([int(x) for x in A if x.isdigit()]); print({w: sum(len(text(q)) for _, v, q in J if v == w) for w in WHO}, 'all', sum(len(text(q)) for *_, q in J), 'letters in', len(J), 'recordings')
    if A[:1] == ['record']:
        with ThreadPoolExecutor(2) as x: print(*x.map(ask, J), sep='\n')
