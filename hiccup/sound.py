"""Sound of film 2 from story.txt: voices, hiccups, jumps, music. python3 hiccup/sound.py FOLDER_WITH_MUSIC OUT.mp3   (free; needs numpy + scipy + ffmpeg)"""
import sys, json, re, subprocess, pathlib, numpy as np
from scipy.signal import butter, sosfilt, resample
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from say import story, lines
R = pathlib.Path(__file__).parent; SR = 44100; rng = np.random.default_rng(3); T = lambda d: np.arange(int(d * SR)) / SR; MUS, OUT = sys.argv[1:3]
def rd(p, ch=1): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, ch).astype(float)
def nm(x, p): return x * p / (np.abs(x).max() + 1e-9)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
def smooth(x, k): c = np.cumsum(np.pad(x, (k // 2 + 1, k - k // 2 - 1), 'edge')); return np.append(c[k:] - c[:-k], 0)[:len(x)] / k
def trim(x): e = np.sqrt(smooth(x ** 2, 441) + 1e-12); k = np.where(e > e.max() * .03)[0]; y = x[max(0, k[0] - 900):k[-1] + 3000].copy(); y[:200] *= np.linspace(0, 1, 200); y[-1200:] *= np.linspace(1, 0, min(1200, len(y))); return y
S = {}
for k in [*'ABCD', *sorted(f.stem for f in R.glob('raw/p*.json')), 'J8', 'W7', 'W8']:   # one recording -> its lines, cut in the quietest place
    x = rd(R / f'raw/{k}.mp3')[:, 0]; d = json.loads((R / f'raw/{k}.json').read_text()); env = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same')); pos = 0; b = []
    for l in d['lines']: b.append((d['s'][pos], d['e'][pos + len(l) - 1])); pos += len(l) + 2
    E = [0] + [(lambda a, c: a + int(np.argmin(env[a:max(c, a + 10)])))(int(SR * (b[i][1] - .05)), int(SR * (b[i + 1][0] + .05))) for i in range(len(b) - 1)] + [len(x)]
    for i, l in enumerate(d['lines']): S[k[:2] + l if l == 'Nothing.' else l] = trim(x[E[i]:E[i + 1]])
S['Wexby! Hold your breath!'] = trim(rd(R / 'raw/June.mp3')[:, 0]); lv = lambda y: np.sqrt((y[np.abs(y) > .01] ** 2).mean()); r0 = np.median([lv(y) for y in S.values()]); S = {k: y * (r0 / lv(y)) ** .7 for k, y in S.items()}
raw = lambda k: trim(rd(R / f'raw/{k}.mp3')[:, 0]); H = [raw(f'hic{i}') for i in range(3)]; JH = [raw(f'jhic{i}') for i in range(3)]
def hic(i, H=H):   # a little different each time, with a small jump of the throat under it
    y = H[i % 3]; y = nm(resample(y, int(len(y) * [.92, 1.0, .86, .97, .9][i % 5])), .62); t = T(.11); g = nm(np.sin(2 * np.pi * (240 * t + 2300 * t * t)) * np.exp(-t / .03), .22); y[:len(g)] += g[:len(y)]; return y
def jump(n):   # the throw: a small pop for one step, a deep boom for a big one
    k = min(n / 30, 1); d = .30 + 1.3 * k; t = T(d); w = bp(rng.standard_normal(len(t)), 250, 5200 - 2600 * k) * np.sin(np.pi * np.minimum(t / d, 1)) ** 2 * np.exp(-t * 2); f = 46 - 10 * max(0, n - 30) / 60; b = np.sin(2 * np.pi * (f * t + 26 * (1 - np.exp(-t * 7)) / 7)) * np.exp(-t / (.10 + .6 * k)); p = np.zeros(len(t)); q = T(.06); p[:len(q)] = np.sin(2 * np.pi * (500 * q + 2600 * q * q)) * np.exp(-q / .02); return nm(w, .10 + .14 * k) + nm(b, .08 + .42 * k) + nm(p, .16 * (1 - k) + .02)
N = int(520 * SR); vo = np.zeros(N); fx = np.zeros((N, 2)); mu = np.zeros((N, 2)); A = {}; LOG = []; t = .05; nh = 0; HT = {}
def add(y, at, bus, g=1., pan=0): i = int(at * SR); y = y * g; bus[i:i + len(y)] += y if bus.ndim == y.ndim else y[:, None] * [np.sqrt(1 - pan), np.sqrt(1 + pan)]
P = story()
for n in P:
    A[f'part{n}'] = t
    for l in P[n][1:]:
        m = re.match(r'(N|J|W|HIC|JHIC|HALF|LAUGH|RUSH|SCREAM)\b(.*)\|\s*(-?[\d.]+)$', l)
        if not m: continue
        k, x, gap = m[1], m[2].strip(), float(m[3]); s0 = t
        if k in 'NJW': y = S.get(f'p{n}{x}', S.get(x)); add(y, t, vo, .8 if k == 'J' else 1); t += len(y) / SR
        elif k in ('HIC', 'JHIC'):
            q = int(x); g = 1.25 if q > 60 else 1.; add(hic(nh, JH if k[0] == 'J' else H), t, fx, g); add(jump(q), t + .13, fx, g, (-1) ** nh * .15); nh += 1; HT.setdefault(k + x, t + .13); HT['last ' + k + x] = t + .13; t += .42
        elif k == 'HALF': y = hic(nh)[:int(.13 * SR)]; y[-1800:] *= np.linspace(1, 0, 1800); add(y, t, fx, .8); nh += 1; t += .15   # it starts, and does not come
        elif k == 'LAUGH': y = raw('laugh'); y = y[:int(5.2 * SR)]; y[-900:] *= np.linspace(1, 0, 900); add(nm(y, .6), t, fx); t += len(y) / SR
        elif k == 'RUSH':   # all the places again, backwards, faster and faster
            d = 3.2; q = T(d); w = bp(rng.standard_normal(len(q)), 200, 6000) * (q / d) ** 1.6 * (.55 + .45 * np.sin(2 * np.pi * np.cumsum(2 + 9 * (q / d) ** 2) / SR)); add(nm(w, .34), t, fx); add(nm(np.sin(2 * np.pi * np.cumsum(40 + 160 * (q / d) ** 2) / SR) * (q / d), .22), t, fx); t += d; u = T(.5); add(nm(sum(np.sin(2 * np.pi * f * u) * np.exp(-u / .06) for f in (90, 190, 410)), .5), t, fx); t += .3
        elif k == 'SCREAM': add(nm(raw('scrJ'), .5), t, fx, 1, -.3); add(nm(raw('scrW'), .5), t + .35, fx, 1, .3); t += max(len(raw('scrJ')), len(raw('scrW')) + .35 * SR) / SR
        A.setdefault(f'{k} {x}'.strip()[:40], s0); LOG.append(dict(part=n, start=round(s0, 2), end=round(t, 2), who=k, text=x)); t += gap
D = t + 1.2
def a(key):   # start of a line: the exact line, or the only one that begins like this
    if key in A: return A[key]
    q = [v for k, v in A.items() if k.startswith(key)]; assert len(q) == 1, (key, len(q)); return q[0]
def music(name, a0, b, st, db, fi, fo, far=None):
    x = rd(f'{MUS}/m_{name}.mp3', 2)[int(st * SR):int((st + b - a0) * SR)]; assert len(x) > (b - a0 - .1) * SR, (name, len(x) / SR, b - a0); x = x / np.sqrt((x ** 2).mean()) * 10 ** ((db - 30) / 20)
    if far:   # every jump puts the cafe farther away: quieter and duller
        y = np.zeros_like(x); e = [a0] + [c for c, _, _ in far] + [b]; q = np.arange(len(x)) / SR + a0
        for i, v in enumerate([x] + [lp(x, f) * g for _, f, g in far]): y += v * smooth(((q >= e[i]) & (q < e[i + 1])).astype(float), 600)[:, None]
        x = y
    k = int(fi * SR) or 1; x[:k] *= np.linspace(0, 1, k)[:, None]; k = int(fo * SR) or 1; x[-k:] *= np.linspace(1, 0, k)[:, None]; add(x, a0, mu)
h = HT.get
music('FloatingCities', 0, h('HIC90'), 20, 5, .15, .03)
music('LocalForecastElevator', a('N True story'), h('HIC14') + .2, 4, 5, .05, .15, [(h('HIC3'), 2600, .75), (h('HIC4'), 1300, .6), (h('HIC5'), 750, .5), (h('HIC8'), 420, .35), (h('HIC11'), 260, .2)])
music('FloatingCities', h('HIC21') + 1.6, h('HIC23'), 60, 3, 1.5, .1)
music('LocalForecastSlower', a('N Fine. Then'), h('HIC66'), 8, 4, .05, .03)          # lift music in space: he thinks this is easy
music('LongNoteTwo', a('N Oh.') - .8, a('N One second'), 30, 5, 2.5, .15)          # then nothing while he waits
music('EtherealRelaxation', h('HIC67') + 1.2, h('last HIC89'), 20, 4, 1.5, .3)
music('LongNoteTwo', a('N So. This is where'), a('N Home, one') - .2, 90, 1, 1.5, 1.)
music('DespairandTriumph', a('N Wait.') + .8, a('HALF') - .5, 30, 4, 1.5, .1)
music('DreamyFlashback', a('N Your little ball'), a('LAUGH') + 3, 12, 2, 2., 1.5)
music('LocalForecastElevator', a('N One step behind'), a('N She is looking'), 20, 2, .2, .6)
music('LocalForecastElevator', a('J You were gone'), h('JHIC1'), 45, 2, .3, .03)
music('FloatingCities', [l['start'] for l in LOG if l['text'].startswith('But a hiccup takes')][-1], D, 20, 4, 1., .8)
def wind(x0, b, p): x = bp(rng.standard_normal(int((b - x0) * SR)), 200, 1100); q = np.arange(len(x)) / SR; x *= .6 + .4 * np.sin(q * 1.7); k = int(.15 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); add(nm(x, p), x0, fx)
wind(h('HIC8'), h('HIC11'), .05); wind(h('HIC11'), h('HIC17'), .10); wind(h('HIC17'), h('HIC21'), .22)   # then space: nothing at all
q = T(h('HIC67') - a('N Then your tie')); add(nm(np.sin(2 * np.pi * np.cumsum(34 + 14 * (q / q[-1])) / SR) * (q / q[-1]) ** 1.3, .11), a('N Then your tie'), fx)   # the pull gets stronger
v = vo; e = np.sqrt(smooth(v ** 2, 6000) + 1e-12); duck = smooth(1 - .45 * np.clip(e / .05, 0, 1), 4000); K = int(D * SR); bed = (mu * duck[:, None])[:K]; M = np.tanh((v[:K, None] + fx[:K] + bed) * 1.05); k = int(.5 * SR); M[-k:] *= np.linspace(1, 0, k)[:, None]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.2:LRA=11', '-ar', '44100', '-b:a', '192k', OUT], input=M.astype(np.float32).tobytes(), check=True)
json.dump(dict(dur=round(D, 2), lines=LOG), open(R / 'lines.json', 'w'), indent=0)
act = smooth(np.abs(v[:K]), 4410) > .01; f = lambda s: f'{int(s // 60)}:{s % 60:04.1f}'
for n in P: s0 = A[f'part{n}']; s1 = A.get(f'part{n + 1}', D); m = act[int(s0 * SR):int(s1 * SR)]; print(f(s0), P[n][0][2:], '| voice over music', round(20 * np.log10(lv(v[int(s0 * SR):int(s1 * SR)]) / (np.sqrt((bed[int(s0 * SR):int(s1 * SR)][m] ** 2).mean()) + 1e-9)), 1), 'dB')
print('length', f(D), '| from the first hiccup to home', round(a('N One step behind') - h('HIC1')), 's')
