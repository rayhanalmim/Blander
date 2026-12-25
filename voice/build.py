"""Makes the whole voice track from the script.
python3 voice/build.py say [part ...]   asks ElevenLabs (costs credits; the proxy adds the key, no key is kept here)
python3 voice/build.py cut              cuts the lines and sets the pauses -> voice/voice.wav + voice/lines.json (free)"""
import sys, json, re, base64, subprocess, pathlib, hashlib, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).parent; SR = 44100
CAST = dict(NARRATOR='N2lVS1w4EtoT3dr4eOWO', JUNE='cgSgspJ2msm6clMCkdW9', WEXBY='bIHbv24MWmeRgasZH58o')  # Callum, Jessica, Will
# acting for each part: stability (low = more lively), style, speed
MOOD = {1: (.42, .25, .98), 2: (.34, .42, 1.02), 3: (.5, .22, .95), 4: (.36, .38, 1.0), 5: (.55, .15, .9), 6: (.5, .22, .92), 7: (.47, .25, .95), 8: (.45, .35, .97), 9: (.42, .4, .96), 10: (.5, .2, .92), 'JUNE': (.42, .3, .97), 'WEXBY': (.5, .1, .85)}
# extra seconds AFTER a line (start of the line -> pause). Everything else gets the normal pause.
PAUSE = {'Because today is Friday': 1.9, 'Everyone... except you': 2.0, 'You pour a coffee': 1.3, 'Best day of your life': 1.6, 'And it is in your handwriting': 2.6, 'So you do what anyone': 1.3, 'You sleep in the mayor': 1.4, 'Only one thing bothers': 1.6, 'There is no wind': 3.2,
 'It is a rock.': 2.0, 'So if Friday starts': 1.8, 'You could stay here': 2.0, '"See you tomorrow': 2.2, 'Tomorrow is Friday': 2.6, 'First problem': 1.8, 'Year two, they': 1.9, 'Year nine, you touch': 1.7, 'Second problem': 1.8, 'By year eighty': 2.0, 'By year one hundred': 2.8,
 'Nobody tells you': 2.2, 'You read every': 1.5, 'You learn eleven': 1.8, 'And you forget things': 1.8, 'In year three hundred': 1.6, "And you can't": 3.6, 'So you sit next': 1.8, 'One tick, and you': 3.2, 'You let go': 2.4, 'And the next day': 2.4,
 'Inside the rock, there': 2.0, 'On the floor are': 1.6, 'And six coconuts': 1.8, 'This is not your first': 2.2, 'And six times, you started': 4.2, 'Then you see the last': 1.5, '"Turn the note': 3.0, 'Three hundred years': 1.8, 'The government only': 1.5, 'But then you looked': 1.6, 'One second left': 2.4, 'But there is a rule': 1.6, 'And next to it': 2.2, 'Nobody left you': 2.6, 'But the rock is not': 1.6, 'So the rock remembers': 1.5, 'You did not fail': 2.8,
 'And in year one': 1.4, 'You are not lonely': 2.2, 'You leave the stamp': 1.8, 'The bell is eleven': 5.2, "Eight o'clock": 2.2, 'The rock falls': 1.8, 'But your tie can': 2.2, 'For a thousand years, it': 1.6, 'A thousand years of cracks': 10.5, 'And on a Friday': 2.6, 'You are the only one watching': 7.0,
 'Saturday.': 3.2, 'Someone bumps': 2.2, 'You go to the cafe': 2.2, 'JUNE:': 1.6, 'For one thousand years, you': 2.4, 'WEXBY:': 3.0, 'On the table': 1.4, '"Friday: nothing': 2.6, 'And your paycheck': 9.0}
def script():
    P = [p.splitlines() for p in (R.parent / 'script/deleted-day-voice-only.txt').read_text().strip().split('\n\n')]
    out = []
    for n, p in enumerate(P, 1):
        for t in p[1:]:
            m = re.match(r'^(JUNE|WEXBY): (.*)', t); out.append(dict(part=n, who=m[1] if m else 'NARRATOR', text=m[2] if m else t, key=t))
    return out
L = script(); JOBS = {}
for l in L: JOBS.setdefault(str(l['part']) if l['who'] == 'NARRATOR' else l['who'], []).append(l)
def ask(j):
    T = '\n\n'.join(l['text'] for l in JOBS[j]); st, sy, sp = MOOD[int(j) if j.isdigit() else j]; who = JOBS[j][0]['who']
    b = dict(text=T, model_id='eleven_multilingual_v2', seed=int(__import__('os').environ.get('SEED', 11)), voice_settings=dict(stability=st, similarity_boost=.8, style=sy, speed=sp))
    if j.isdigit() and int(j) > 1: b['previous_text'] = JOBS[str(int(j) - 1)][-1]['text']
    q = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{CAST[who]}/with-timestamps?output_format=mp3_44100_128', json.dumps(b).encode(), {'Content-Type': 'application/json'})
    try: d = json.load(urllib.request.urlopen(q, timeout=110))
    except urllib.error.HTTPError as e: return f'{j}: ERROR {e.code} {e.read()[:200]}'
    (R / f'raw/{j}.mp3').write_bytes(base64.b64decode(d['audio_base64'])); a = d['alignment']; (R / f'raw/{j}.json').write_text(json.dumps(dict(text=T, s=a['character_start_times_seconds'], e=a['character_end_times_seconds'], c=''.join(a['characters']))))
    return f"{j}: {len(T)} letters, {a['character_end_times_seconds'][-1]:.1f} s"
def pcm(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
def cut(target=492):
    C = {}
    for j, ls in JOBS.items():
        x = pcm(R / f'raw/{j}.mp3'); d = json.loads((R / f'raw/{j}.json').read_text()); assert d['c'] == '\n\n'.join(l['text'] for l in ls), j
        env = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same')); th = env.max() * .02; pos = 0; b = []
        for l in ls: b.append((d['s'][pos], d['e'][pos + len(l['text']) - 1])); pos += len(l['text']) + 2
        # cut in the quietest place between two lines, then trim the silence
        E = [0] + [int(SR * (b[i][1] - .05)) + int(np.argmin(env[int(SR * (b[i][1] - .05)):int(SR * (b[i + 1][0] + .05))])) for i in range(len(b) - 1)] + [len(x)]
        for i, l in enumerate(ls):
            y = x[E[i]:E[i + 1]]; k = np.where(env[E[i]:E[i + 1]] > th)[0]; y = y[max(0, k[0] - 1800):min(len(y), k[-1] + 5000)].copy(); y[:300] *= np.linspace(0, 1, 300); y[-1500:] *= np.linspace(1, 0, 1500); C[id(l)] = y
    # one loudness for all lines of a speaker (gentle: half of the difference)
    rms = {i: 20 * np.log10(np.sqrt((y[np.abs(y) > .01] ** 2).mean())) for i, y in C.items()}; mid = np.median(list(rms.values()))
    for i in C: C[i] = C[i] * 10 ** (np.clip(mid - rms[i], -6, 6) * .6 / 20)
    used = set(); gaps = []
    for l in L:
        k = [p for p in PAUSE if l['key'].startswith(p)]; k = max(k, key=len) if k else None; used.add(k); gaps.append(PAUSE[k] if k else None)
    miss = set(PAUSE) - used; assert not miss, miss
    say = sum(len(C[id(l)]) for l in L) / SR; fix = sum(g for g in gaps if g); base = .45
    k = (target - 1.2 - say - base * gaps.count(None)) / fix; gaps = [max(base, g * k) if g else base for g in gaps]; print(f'speech {say:.0f} s, pauses x {k:.2f}')
    t = 1.2; out = []; W = np.zeros(int(SR * (target + 60)))
    for l, g in zip(L, gaps):
        y = C[id(l)]; i = int(t * SR); W[i:i + len(y)] += y; out.append(dict(i=len(out), part=l['part'], who=l['who'], text=l['text'], start=round(t, 3), end=round(t + len(y) / SR, 3))); t += len(y) / SR + g
    W = W[:int(t * SR)]; json.dump(dict(dur=round(t, 2), lines=out), open(R / 'lines.json', 'w'), indent=0)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(R / 'voice.wav')], input=W.astype(np.float32).tobytes(), check=True)
    for p in range(1, 11): q = [o for o in out if o['part'] == p]; print(p, f"{int(q[0]['start'] // 60)}:{q[0]['start'] % 60:04.1f}", len(q), 'lines')
    print(f'total {int(t // 60)}:{t % 60:04.1f}')
if __name__ == '__main__':
    if sys.argv[1] == 'say':
        with ThreadPoolExecutor(3) as p: print('\n'.join(p.map(ask, sys.argv[2:] or list(JOBS))))
    cut()
