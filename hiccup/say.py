"""Voices for film 2. python3 hiccup/say.py   (costs credits; the proxy adds the key, no key is kept here)"""
import json, base64, pathlib, urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).parent; V = dict(N='N2lVS1w4EtoT3dr4eOWO', J='cgSgspJ2msm6clMCkdW9', W='bIHbv24MWmeRgasZH58o')
A = ['Eighty-nine hiccups ago, you were drinking coffee.', 'Now you are past the edge of the universe we can see.', 'And you still have the hiccups.']
B = ['True story.', 'In 1922, an American farmer got the hiccups.', 'They stopped... in 1990.', 'You are not that lucky.']
C = ["June's cafe. Your coffee is still hot.", 'One step forward.', 'Two steps.', 'Four.', 'You are outside now. So is your chair.', 'Eight.', 'Sixteen.', 'Always forward. Always double.']
D = ['You hold your breath.', 'Hiccup twenty-one.', 'There is no air here.', 'And that is not your biggest problem.', "At forty hiccups a minute... in two minutes...", 'you run out of universe.']
JOBS = dict(A=('N', A, .40, .35, .95), B=('N', B, .45, .32, .97), C=('N', C, .38, .40, 1.0), D=('N', D, .40, .36, .95), June=('J', ['Wexby! Hold your breath!'], .30, .5, 1.05))
for i, (x, st) in enumerate([('Hic!', .3), ('Hhic!', .5), ('Hic-up!', .3)]): JOBS[f'hic{i}'] = ('W', [x], st, .6, 1.1)
def ask(k):
    v, L, st, sy, sp = JOBS[k]; T = '\n\n'.join(L); q = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{V[v]}/with-timestamps?output_format=mp3_44100_128', json.dumps(dict(text=T, model_id='eleven_multilingual_v2', seed=21, voice_settings=dict(stability=st, similarity_boost=.8, style=sy, speed=sp))).encode(), {'Content-Type': 'application/json'})
    try: d = json.load(urllib.request.urlopen(q, timeout=110))
    except urllib.error.HTTPError as e: return f'{k}: ERROR {e.code} {e.read()[:200]}'
    a = d['alignment']; (R / f'raw/{k}.mp3').write_bytes(base64.b64decode(d['audio_base64'])); (R / f'raw/{k}.json').write_text(json.dumps(dict(lines=L, s=a['character_start_times_seconds'], e=a['character_end_times_seconds']))); return f"{k}: {len(T)} letters, {a['character_end_times_seconds'][-1]:.1f} s"
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as x: print(*x.map(ask, sys.argv[1:] or JOBS), sep='\n')
