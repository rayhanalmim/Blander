"""Sound of film 3 from story.txt: voices, effects, music. python3 shadow/sound.py FOLDER_WITH_MUSIC OUT.mp3 [OUT_WITHOUT_MUSIC.mp3]   (free; needs numpy + scipy + ffmpeg). Also writes lines.json: when every line and effect begins."""
import sys, json, subprocess, pathlib, numpy as np
from scipy.signal import butter, sosfilt, resample, fftconvolve
R = pathlib.Path(__file__).parent; sys.path.insert(0, str(R)); from say import story, split
SR = 44100; rng = np.random.default_rng(3); T = lambda d: np.arange(int(d * SR)) / SR; MUS, OUT = sys.argv[1:3]; S2 = lambda f: np.sin(2 * np.pi * np.cumsum(np.asarray(f, float)) / SR)
def rd(p, ch=1, cut=()): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *cut, '-i', str(p), '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, ch).astype(float)
def nm(x, p): return x * p / (np.abs(x).max() + 1e-9)
def fil(x, f, kind='low', n=2): return sosfilt(butter(n, f, kind, fs=SR, output='sos'), x, axis=0)
def noise(d, lo, hi): return fil(rng.standard_normal(int(d * SR)), [lo, hi], 'band')
def smooth(x, k): c = np.cumsum(np.pad(x, (k // 2 + 1, k - k // 2 - 1), 'edge')); return np.append(c[k:] - c[:-k], 0)[:len(x)] / k
def ends(y, a=200, b=1200): y = y.copy(); a, b = min(a, len(y)), min(b, len(y)); y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b); return y
def trim(x): e = np.sqrt(smooth(x ** 2, 441) + 1e-12); k = np.where(e > e.max() * .03)[0]; return ends(x[max(0, k[0] - 900):k[-1] + 3000])
def hall(y, d, wet, dull=3500):   # a room round a sound
    h = rng.standard_normal(int(d * SR)) * np.exp(-T(d) * 6.9 / d); h = fil(h, dull); h /= np.sqrt((h ** 2).sum()); return np.append(y, np.zeros(len(h) - 1)) + wet * fftconvolve(y, h)
lv = lambda y: np.sqrt((y[np.abs(y) > .008] ** 2).mean())
# ---- voices: one recording -> its lines, cut in the quietest place between two lines
V = {}
for f in sorted(R.glob('raw/*.json')):
    d = json.loads(f.read_text()); x = rd(f.with_suffix('.mp3'))[:, 0]; env = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same')); pos = 0; b = []
    for l in d['lines']: p = d['c'].index(l, pos); pos = p + len(l); b.append((d['s'][p], d['e'][pos - 1]))
    E = [0] + [(lambda a, c: a + int(np.argmin(env[a:max(c, a + 10)])))(int(SR * (b[i][1] - .05)), int(SR * (b[i + 1][0] + .05))) for i in range(len(b) - 1)] + [len(x)]
    for i, l in enumerate(d['lines']): V[d['who'], d['part'], l] = trim(x[E[i]:E[i + 1]])
r0 = np.median([lv(y) for (w, *_), y in V.items() if w == 'N']); V = {k: y * (r0 / lv(y)) ** (.75 if lv(y) > .4 * r0 else .9) for k, y in V.items()}
def octave(y, k):   # the same words lower or higher, same length (short grains)
    n = 2048; h = n // 4; w = np.hanning(n); o = np.zeros(len(y) + 2 * n); q = np.pad(y, n)
    for i in range(0, len(y), h): s = np.interp(np.arange(n) * k, np.arange(int(n * max(k, 1)) + 2), (q[i + n // 2:i + n // 2 + int(n * max(k, 1)) + 2]).copy() if i + n // 2 + int(n * max(k, 1)) + 2 <= len(q) else np.zeros(int(n * max(k, 1)) + 2)); o[i:i + n] += s * w / 2
    return o[n // 2:n // 2 + len(y)]
def person(w, n, l, y):
    if w == 'V' and n == 1: y = nm(np.tanh(fil(y, [350, 3400], 'band') * 7), .42); return hall(y, 1.6, .5)                  # loudspeaker in the hall
    if w == 'V' and n == 4: return nm(np.tanh(fil(y, [260, 4800], 'band') * 4), .40)                                        # screen
    if w == 'G': y = resample(y, int(len(y) / 1.10)); return hall(y, .8, .22)                                              # a child
    if w == 'K' and n < 6:
        if l.startswith('I said'): return hall(y + .45 * octave(y, .5), 1.4, .5)                                             # for a moment we hear who he is
        return hall(y, .35, .20, 6000)
    if w == 'K' and 'NO! Put' in l:   # he gets smaller while he screams
        q = np.linspace(0, 1, len(y)); i = np.cumsum(1 + .75 * q ** 1.6); i = i[i < len(y) - 1]; z = np.interp(i, np.arange(len(y)), y); g = 1 - .55 * np.linspace(0, 1, len(z)); return hall(z * g, 1.6, .5)
    if w == 'K' and n < 9: big = y + .42 * octave(y, .5) + .12 * octave(y, .75); return hall(nm(big, .66), 2.2, .32, 3400)
    if w == 'K': return hall(y * .8, .5, .25)
    if w == 'W' and n == 7 and l.startswith('Lock'): return hall(y, 1.8, .5)
    return y
# ---- effects, all made here
def boom(d=1.2, f0=110, f1=38): t = T(d); return S2(f1 + (f0 - f1) * np.exp(-t * 14)) * np.exp(-t * 3.6 / d) + .25 * nm(noise(d, 60, 500), 1) * np.exp(-t * 10)
def bell(f, d=1.6, parts=(1, 2.01, 2.98, 4.2)): t = T(d); return sum(np.sin(2 * np.pi * f * p * t) * np.exp(-t * (2.5 + 1.6 * i)) / (1 + i) for i, p in enumerate(parts))
def swell(d, lo, hi, k=2.): t = T(d); return noise(d, lo, hi) * (t / d) ** k
def rise(d, a, b): t = T(d); return S2(a * (b / a) ** (t / d)) * (t / d) ** 1.4
def mix(*L):
    o = np.zeros(max(int(a * SR) + len(y) for a, y in L))
    for a, y in L: i = int(a * SR); o[i:i + len(y)] += y
    return o
def pow_(k):   # a power goes into him: rising, a hit, a dark thread that runs down into the floor
    return mix((0, nm(rise(.8, 120, 480 + 160 * k), .16)), (0, nm(swell(.8, 400, 5000), .14)), (.78, nm(boom(1.4 + .3 * k, 120, 42 - 4 * k), .5)), (.8, nm(sum(bell(f, 1.5) for f in (330, 392 + 40 * k, 523)), .13)), (1.0, nm(ends(S2(np.linspace(170, 48, int(.8 * SR))) * (1 + .5 * nm(noise(.8, 100, 900), 1)), 3000, 9000), .10)))
def fx(k):
    if k == 'lampbreak': return mix((0, nm(noise(.06, 1500, 9000) * np.exp(-T(.06) * 40), .5)), *[(.03 + .30 * rng.random() ** 1.6, nm(bell(rng.uniform(2200, 6500), .25), .09)) for _ in range(16)], (.05, nm(S2(np.linspace(120, 60, int(.5 * SR))) * np.exp(-T(.5) * 5), .12)))
    if k == 'boots': return hall(mix(*[(q := 1.7 * rng.random() ** .8, nm(fil(boom(.16, 160, 70) + .5 * nm(noise(.16, 300, 2500), 1) * np.exp(-T(.16) * 40), 2600), .16 * (1.15 - q / 2))) for _ in range(120)]), 1.5, .6)
    if k == 'doors': return hall(mix(*[(.36 * i, mix((0, nm(noise(.22, 500, 3000) * np.hanning(int(.22 * SR)), .06)), (.2, nm(boom(.9, 95, 44), .55 - .07 * i)), (.2, nm(bell(170 + 15 * i, .7, (1, 1.41, 2.3, 3.7)), .10)))) for i in range(4)]), 1.8, .5)
    if k == 'band': return mix((0, nm(bell(880, .5), .10)), (.13, nm(bell(1320, .8), .12)))
    if k == 'lamphum': t = T(1.); return ends(nm((np.sign(np.sin(2 * np.pi * 100 * t)) * .3 + np.sin(2 * np.pi * 200 * t) + .5 * np.sin(2 * np.pi * 300 * t)) * np.sin(np.pi * t) ** 2, .10), 2000, 4000)
    if k == 'dooropen': return hall(mix((0, nm(boom(.5, 90, 50), .30)), (.05, nm(ends(S2(70 + 25 * np.sin(T(.8) * 9)) * nm(noise(.8, 80, 700), 1), 3000, 9000), .15)), (.35, nm(ends(noise(1., 300, 4000), 12000, 25000), .06))), 1.6, .5)
    if k == 'giant': t = T(2.2); return hall(mix((0, nm(S2(46 + 14 * np.sin(t * 2.4)) * np.sin(np.pi * t / 2.2) + .5 * S2(93 + 30 * np.sin(t * 2.4)) * np.sin(np.pi * t / 2.2) ** 2, .5)), (.2, nm(ends(noise(1.6, 120, 900), 20000, 20000), .16)), (1.75, nm(ends(S2(np.linspace(240, 130, int(.5 * SR))), 3000, 9000), .10))), 2.4, .7, 1600)
    if k in ('power1', 'power2'): return hall(pow_(int(k[-1])), 1.4, .35)
    if k == 'memory': return hall(mix((0, nm(swell(.7, 300, 3000, 3), .15)), (.68, nm(sum(bell(f, 1.6) for f in (196, 233, 294)), .16)), (.68, nm(boom(1., 80, 40), .25))), 2.2, .7)
    if k == 'noon1': return hall(mix((0, nm(rise(.35, 300, 1200), .10)), (.3, nm(ends(sum(np.sin(2 * np.pi * f * T(1.3)) for f in (523, 659, 784, 1047, 1568)), 5000, 45000), .20))), 2.0, .7, 7000)
    if k == 'screen': return mix((0, nm(noise(.10, 1500, 8000), .14)), (.10, nm(ends(np.sin(2 * np.pi * 1000 * T(.10))), .05)))
    if k == 'name':   # no word: a breath that goes backwards, and the lamps die one after another
        return hall(mix((0, nm(swell(1.1, 80, 1400, 2.5), .32)), (0, nm(rise(1.1, 32, 75), .34)), (1.08, nm(boom(2.2, 130, 27), .72)), *[(1.3 + .16 * i, nm(boom(.22, 200 - 14 * i, 60) + .5 * bell(900 - 60 * i, .22), .17)) for i in range(8)]), 2.6, .7, 2000)
    if k == 'blast': return hall(mix((0, nm(swell(.18, 100, 3000), .20)), (.18, nm(boom(1.6, 170, 34), .8)), (.18, nm(noise(.7, 200, 5000) * np.exp(-T(.7) * 6), .35)), *[(.35 + .8 * rng.random(), nm(bell(rng.uniform(150, 700), .5, (1, 1.41, 2.3, 3.7)), .07)) for _ in range(9)], (.9, nm(ends(noise(1.3, 200, 900), 20000, 30000), .09))), 1.8, .5)
    if k == 'drain': return hall(mix(*[(.95 * i, nm(ends(S2(np.linspace(520 / (1 + .55 * i), 110 / (1 + .3 * i), int(.8 * SR)))) * np.exp(-T(.8) * 2), .14)) for i in range(4)], (0, nm(ends(noise(3.6, 60, 260), 20000, 40000), .14))), 1.6, .4)
    if k == 'quake': t = T(3.); return nm(noise(3., 24, 110) * np.sin(np.pi * t / 3) * (1 + .5 * np.sin(t * 40)), .55)
    if k == 'storm': return hall(mix((0, nm(ends(noise(2., 150, 1400) * (1 + .5 * np.sin(T(2.) * 11)), 15000, 40000), .28)), (.45, nm(boom(1.8, 150, 30), .6)), (.45, nm(noise(1., 500, 7000) * np.exp(-T(1.) * 7) * (rng.random(SR) > .3), .30)), (.8, nm(S2(np.linspace(1500, 500, int(.7 * SR))) * np.linspace(1, 0, int(.7 * SR)), .06))), 2.2, .5)
    if k == 'noon2': return hall(mix((0, nm(ends(sum(np.sin(2 * np.pi * f * T(3.4)) * g for f, g in ((131, .8), (262, 1), (330, .8), (392, .9), (523, .9), (659, .5), (784, .5), (1047, .35))), 26000, 90000), .34)), (0, nm(boom(2., 70, 33), .40))), 3., .8, 7000)
    if k == 'shrink': t = T(3.6); return hall(mix((0, nm(ends(S2(60 * (26 ** (t / 3.6))) * (1 - .8 * t / 3.6), 6000, 20000), .15)), (0, nm(ends(noise(3.6, 200, 2500) * (1 - t / 3.6), 6000, 20000), .22)), (3.55, nm(ends(S2(np.linspace(900, 1700, int(.07 * SR)))), .10))), 1.2, .4)
    if k == 'splash': return hall(mix((.3, nm(noise(.5, 500, 5000) * np.exp(-T(.5) * 9), .15)), (.3, nm(boom(.5, 220, 80), .13)), (.62, nm(S2(np.linspace(380, 760, int(.09 * SR))) * np.hanning(int(.09 * SR)), .08))), 1.8, .6)
    if k == 'yawn': t = T(1.3); f = 620 + 330 * np.sin(np.pi * np.clip(t / 1.1, 0, 1)) - 180 * t; return ends(nm((S2(f) + .35 * S2(2 * f) + .1 * nm(noise(1.3, 1500, 6000), 1)) * np.sin(np.pi * np.clip(t / 1.25, 0, 1)) ** 1.3, .13), 3000, 9000)
    raise KeyError(k)
# ---- everything in its place
N = int(540 * SR); vo, ef, mu = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2)); A = {}; LOG = []; t = .6; DW = .985
def add(y, at, bus, g=1., pan=0): i = int(at * SR); y = y * g; bus[i:i + len(y)] += y if y.ndim == 2 else y[:, None] * [np.sqrt(1 - pan), np.sqrt(1 + pan)]
P = story(); PAN = dict(N=0, W=-.12, K=.16, V=.12, G=.2)
for n in P:
    A[f'part{n}'] = t
    for l in P[n][1:]:
        if not (s := split(l)): continue
        w, _, x, gap = s; s0 = t
        if w == 'FX': add(fx(x), t, ef)
        else: y = V[w, n, x]; add(person(w, n, x, y), t, vo, 1., 0 if w == 'K' and n > 5 else PAN[w]); t += len(y) / SR * (1 / 1.10 if w == 'G' else 1)
        A.setdefault(f'{w} {x}' if w == 'FX' else f'{n}{w} {x}', s0); LOG.append(dict(part=n, start=round(s0, 2), end=round(t, 2), who=w, text=x)); t += gap
D = t + .6
def a(k): q = [v for q, v in A.items() if q.startswith(k)]; assert k in A or len(q) == 1, (k, len(q)); return A.get(k, q[0])
def end(k): s = a(k); return next(l['end'] for l in LOG if abs(l['start'] - s) < .011)
def music(name, x0, x1, st, db, fi, fo, dull=0):
    x = rd(f'{MUS}/m_{name}.mp3', 2, ('-ss', str(st), '-t', str(x1 - x0))); assert len(x) > (x1 - x0 - .1) * SR, (name, len(x) / SR, x1 - x0); x = x / np.sqrt((x ** 2).mean()) * 10 ** ((db - 30) / 20); x = fil(x, dull) if dull else x
    k = int(fi * SR) or 1; x[:k] *= np.linspace(0, 1, k)[:, None]; k = int(fo * SR) or 1; x[-k:] *= np.linspace(1, 0, k)[:, None]; add(x, x0, mu)
music('StaytheCourse', 0, a('FX doors') + .1, 0, 3, .4, .2)
music('LostFrontier', a('FX doors') + 1., a('1K Psst') + .3, 5, 3, 1.5, 1.)
music('RisingTide', a('1K Psst') + .5, a('FX lamphum') + .02, 0, 2, 1.5, .05)            # stops under the lamp
music('RisingTide', a('2K ...stupid'), A['FX dooropen'] + .3, 40, 3, .05, .6)
music('Magistar', A['FX dooropen'] + .4, a('FX power1') + .9, 88, 4, 1.5, .6)
music('NightVigil', a('FX memory') + .4, end('2N It does not'), 40, 2, .5, 1.)
s = next(l['start'] for l in LOG if l['part'] == 3 and l['text'] == 'dooropen')
music('AncientMysteryWaltzAllegro', s + .3, a('3N They see') + 1.35, 0, 6, .5, .04)            # a dance: ends with "The music stops"
music('OppressiveGloom', a('3N At the top'), end('3K Kings do') + .6, 30, 3, 1.2, 1.)
music('AlmostNew', a('4N The third'), a('4K I said') + .02, 0, 4, .8, .02)
music('AlmostNew', a('FX noon1') + .4, a('FX screen'), 100, 4, 1., .3)
music('SCPx6xHopes', a('4V Wexby. Stop'), end('4K They built') + .8, 60, 3, 1.2, 1.)
music('Crusade', a('5N Behind'), a('FX name') + .05, 10, 3, 1., .05)
music('StaytheCourse', a('5N Power: ten'), a('FX blast'), 80, 2, 1.5, .1)
music('LostFrontier', a('6N Air'), a('6N And on its') + 1., 95, 3, 1., 1.2)
music('FinalBattleoftheDarkWizards', a('6N And on its') + .8, a('FX drain') + .1, 0, 5, 1.5, .3)
music('NightVigil', a('7V Nobody'), a('FX quake') + .2, 62, 3, 1.5, .8)
music('FinalBattleoftheDarkWizards', a('FX quake') + .1, end('7V With the') + .9, 36, 3, .6, 1.)
music('HeartofNowhere', a('8N The sun goes') + .5, a('FX storm') + .1, 0, 3, 2., .3)
music('LostFrontier', a('8K Put it out') - .2, a('8N You throw') + .1, 110, 3, .8, .6)
music('Americana', a('8N You throw') - .1, end('8N And in the middle') + .1, 100, 6, .6, .1)
music('Americana', a('8N The city comes') - 1., a('FX splash') + 1.4, 152, 7, .8, 1.)
music('Evening', a('9N They kneel') - .4, a('FX yawn') + 1.9, 2, 3, 1., 3.)
def bed(x0, x1, lo, hi, p, w=1.7):   # air of a place
    x = noise(x1 - x0, lo, hi); q = np.arange(len(x)) / SR; x *= .65 + .35 * np.sin(q * w); add(ends(nm(x, p), 30000, 30000), x0, ef)
bed(0, a('FX lampbreak'), 90, 400, .025); bed(A['FX dooropen'] + .3, end('2K You were'), 150, 900, .07, .9); bed(a('5N Behind'), a('FX name') + 1.1, 200, 900, .07); bed(a('6N Air') - .7, a('6N You have') if '6N You have' in A else a('FX drain') + 4, 180, 1000, .09, 1.1)
bed(a('8N It goes up. And'), end('8N And in the middle'), 120, 900, .10, 2.3); bed(a('9N For the first'), D, 250, 1500, .05, .7)
K = int(D * SR); v = vo[:K].mean(1); e = np.sqrt(smooth(v ** 2, 6000) + 1e-12); duck = smooth(1 - .50 * np.clip(e / .05, 0, 1), 4000); music_ = mu[:K] * duck[:, None]
JOBS = []; print('mixed', flush=True)
for path, M in ((OUT, vo[:K] + ef[:K] * .9 + music_), *([(sys.argv[3], vo[:K] + ef[:K] * .9)] if len(sys.argv) > 3 else [])):
    M = np.tanh(M * 1.05); M[-int(.4 * SR):] *= np.linspace(1, 0, int(.4 * SR))[:, None]
    q = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.2:LRA=11', '-ar', '44100', '-b:a', '192k', path], stdin=subprocess.PIPE); th = __import__('threading').Thread(target=q.communicate, args=(M.astype(np.float32).tobytes(),)); th.start(); JOBS.append((q, th))
for q, th in JOBS: th.join(); assert q.returncode == 0
json.dump(dict(dur=round(D, 2), lines=LOG), open(R / 'lines.json', 'w'), indent=0)
act = smooth(np.abs(v), 4410) > .01; f = lambda s: f'{int(s // 60)}:{s % 60:04.1f}'
for n in P: s0, s1 = A[f'part{n}'], A.get(f'part{n + 1}', D); c = slice(int(s0 * SR), int(s1 * SR)); m = act[c]; print(f(s0), P[n][0][2:], '| voice over music', round(20 * np.log10(lv(v[c]) / (np.sqrt((music_[c][m] ** 2).mean()) + 1e-9)), 1), 'dB')
print('length', f(D))
