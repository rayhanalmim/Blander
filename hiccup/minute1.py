"""First minute of film 2, sound only. python3 hiccup/minute1.py FOLDER_WITH_MUSIC OUT.mp3"""
import sys, json, subprocess, pathlib, numpy as np
from scipy.signal import butter, sosfilt, resample
R = pathlib.Path(__file__).parent; SR = 44100; rng = np.random.default_rng(3); T = lambda d: np.arange(int(d * SR)) / SR; MUS, OUT = sys.argv[1:3]
def rd(p, ch=1): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(float)
def nm(x, p): return x * p / (np.abs(x).max() + 1e-9)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
def trim(x): e = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same')); k = np.where(e > e.max() * .03)[0]; y = x[max(0, k[0] - 900):k[-1] + 3000].copy(); y[:200] *= np.linspace(0, 1, 200); y[-1200:] *= np.linspace(1, 0, min(1200, len(y))); return y
S = {}
for k in 'ABCD':   # one recording -> its lines, cut in the quietest place
    x = rd(R / f'raw/{k}.mp3')[:, 0]; d = json.loads((R / f'raw/{k}.json').read_text()); env = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same')); pos = 0; b = []
    for l in d['lines']: b.append((d['s'][pos], d['e'][pos + len(l) - 1])); pos += len(l) + 2
    E = [0] + [(lambda a, c: a + int(np.argmin(env[a:max(c, a + 10)])))(int(SR * (b[i][1] - .05)), int(SR * (b[i + 1][0] + .05))) for i in range(len(b) - 1)] + [len(x)]
    for i, l in enumerate(d['lines']): S[l] = trim(x[E[i]:E[i + 1]])
S['June'] = trim(rd(R / 'raw/June.mp3')[:, 0]); r0 = np.median([np.sqrt((y[np.abs(y) > .01] ** 2).mean()) for y in S.values()])
S = {k: y * (r0 / np.sqrt((y[np.abs(y) > .01] ** 2).mean())) ** .7 for k, y in S.items()}; H = [trim(rd(R / f'raw/hic{i}.mp3')[:, 0]) for i in (0, 1, 2)]
def hic(i, big=0):   # Wexby's hic, a little different each time, with a small jump of the throat under it
    y = H[i % 3]; y = resample(y, int(len(y) * [.92, 1.0, .86, .97, .9][i % 5])); y = nm(y, .62); t = T(.11); g = nm(np.sin(2 * np.pi * (240 * t + 2300 * t * t)) * np.exp(-t / .03), .22); y[:len(g)] += g[:len(y)]; return y
def jump(n):   # the throw: a small pop for one metre, a deep boom for a big one
    k = min(n / 30, 1); d = .30 + 1.3 * k; t = T(d); w = bp(rng.standard_normal(len(t)), 250, 5200 - 2600 * k) * np.sin(np.pi * np.minimum(t / d, 1)) ** 2 * np.exp(-t * 2); b = np.sin(2 * np.pi * (46 * t + 26 * (1 - np.exp(-t * 7)) / 7)) * np.exp(-t / (.10 + .6 * k)); p = np.zeros(len(t)); q = T(.06); p[:len(q)] = np.sin(2 * np.pi * (500 * q + 2600 * q * q)) * np.exp(-q / .02); return nm(w, .10 + .14 * k) + nm(b, .08 + .42 * k) + nm(p, .16 * (1 - k) + .02)
N = int(90 * SR); vo = np.zeros(N); fx = np.zeros((N, 2)); mu = np.zeros((N, 2)); LOG = []; t = .35; HI = []
def add(y, at, bus=None, pan=0, g=1.):
    i = int(at * SR); y = y * g
    if bus is None: vo[i:i + len(y)] += y
    else: bus[i:i + len(y)] += y[:, None] * [np.sqrt(.5 * (1 - pan)) * 1.41, np.sqrt(.5 * (1 + pan)) * 1.41] if y.ndim == 1 else y
def say(k, gap=.32):
    global t; add(S[k], t); LOG.append((round(t, 2), k)); t += len(S[k]) / SR + gap
def hc(n, gap=.25, g=1.):
    global t; i = len(HI); add(hic(i), t, fx, 0, g); add(jump(n), t + .13, fx, (-1) ** i * .15); HI.append((t + .13, n)); LOG.append((round(t, 2), f'HIC (number {n})')); t += .42 + gap
t = .05; hc(89, .35, 1.25); say('Eighty-nine hiccups ago, you were drinking coffee.', .4); say('Now you are past the edge of the universe we can see.', .5); say('And you still have the hiccups.', .35); hc(90, .55, 1.25); cut0 = HI[1][0]
t0 = t; say('True story.', .3); say('In 1922, an American farmer got the hiccups.', .35); say('They stopped... in 1990.', .8); say('You are not that lucky.', .55)
t1 = t; say("June's cafe. Your coffee is still hot.", .4); hc(1, .25); say('One step forward.', .3); hc(2, .12); say('Two steps.', .22); hc(3, .10); say('Four.', .3); say('You are outside now. So is your chair.', .35); hc(4, .08); say('Eight.', .15); hc(5, .08); say('Sixteen.', .25); say('Always forward. Always double.', .4)
add(S['June'], t, None, 0, .75); LOG.append((round(t, 2), 'JUNE: Wexby! Hold your breath!')); t += len(S['June']) / SR + .25; say('You hold your breath.', .45)
for n, g in ((6, .28), (8, .16), (11, .06), (14, -.02), (17, -.06)): hc(n, g)
hc(21, 1.7); space = HI[-1][0]; say('Hiccup twenty-one.', .5); say('There is no air here.', .9); say('And that is not your biggest problem.', .5); say("At forty hiccups a minute... in two minutes...", .4); say('you run out of universe.', .7); hc(22, .9, 1.2); D = t + .6
def music(name, a, b, st, db, fi, fo, cuts=None):
    x = rd(f'{MUS}/{name}', 2)[int(st * SR):int((st + b - a) * SR)]; x = x / np.sqrt((x ** 2).mean()) * 10 ** ((db - 30) / 20)
    if cuts:   # every jump puts the cafe farther away: quieter and duller
        y = np.zeros_like(x); e = [a] + [c for c, _, _ in cuts] + [b]; ver = [x] + [lp(x, f) * g for _, f, g in cuts]
        for i, v in enumerate(ver): m = ((np.arange(len(x)) / SR + a >= e[i]) & (np.arange(len(x)) / SR + a < e[i + 1])).astype(float); m = np.convolve(m, np.ones(600) / 600, 'same'); y += v * m[:, None]
        x = y
    k = int(fi * SR) or 1; x[:k] *= np.linspace(0, 1, k)[:, None]; k = int(fo * SR) or 1; x[-k:] *= np.linspace(1, 0, k)[:, None]; add(x, a, mu)
music('m_FloatingCities.mp3', 0, cut0, 20, 5, .15, .03)
J = {n: tt for tt, n in HI[2:]}; music('m_LocalForecastElevator.mp3', t0 + .0, J[14] + .2, 4, 5, .05, .15, [(J[3], 2600, .75), (J[4], 1300, .6), (J[5], 750, .5), (J[8], 420, .35), (J[11], 260, .2)])
def wind(a, b, p): x = bp(rng.standard_normal(int((b - a) * SR)), 200, 1100); q = np.arange(len(x)) / SR; x *= .6 + .4 * np.sin(q * 1.7); k = int(.15 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); add(nm(x, p), a, fx)
wind(J[8], J[11], .05); wind(J[11], J[17], .10); wind(J[17], space, .22)   # then space: nothing at all
music('m_FloatingCities.mp3', space + 1.6, D, 60, 3, 1.5, .5)
v = vo; e = np.sqrt(np.convolve(v ** 2, np.ones(6000) / 6000, 'same')); duck = 1 - .45 * np.clip(e / .05, 0, 1); duck = np.convolve(duck, np.ones(4000) / 4000, 'same'); M = v[:, None] * 1.0 + fx + mu * duck[:, None]; M = M[:int(D * SR)]; M = np.tanh(M * 1.05); k = int(.3 * SR); M[-k:] *= np.linspace(1, 0, k)[:, None]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.2:LRA=11', '-ar', '44100', '-b:a', '256k', OUT], input=M.astype(np.float32).tobytes(), check=True)
for a, b in LOG: print(f'{a:6.2f}  {b}')
print(f'length {D:.1f} s'); w = np.sqrt((v[np.abs(v) > .01] ** 2).mean()); act = np.convolve(np.abs(v), np.ones(4410) / 4410, 'same')[:len(M)] > .01; print('voice over music', round(20 * np.log10(w / np.sqrt(((mu * duck[:, None])[:len(M)][act] ** 2).mean() + 1e-12)), 1), 'dB'); print('hics', [round(len(h) / SR, 2) for h in H])
