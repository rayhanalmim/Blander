"""Sound of film 4 from story.txt: voices, effects, music. python3 pyramid/sound.py FOLDER_WITH_MUSIC OUT.mp3 [OUT_WITHOUT_MUSIC.mp3]   (free; needs numpy + scipy + ffmpeg). Also writes lines.json: when every line and effect begins."""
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
def tune(y, k):   # deeper or higher at the same speed (rubberband inside ffmpeg)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'rubberband=pitch={k}:pitchq=quality', '-f', 'f32le', '-'], input=np.pad(y, (0, 4000)).astype(np.float32).tobytes(), capture_output=True, check=True); z = np.frombuffer(p.stdout, np.float32).astype(float); return ends(np.append(z, np.zeros(len(y)))[:len(y) + 3000])
def clear(y, g): z = np.tanh(1.5 * nm(y + 1.3 * fil(y, [1800, 6500], 'band'), 1)); return z * g * r0 / lv(z)   # more of the high sounds that make words clear, less difference between loud and quiet
def person(w, n, l, y):
    if w == 'M': return hall(clear(tune(y, .70) + .14 * tune(y, .35), 1.1), 1.6, .17, 4200)                 # the boy behind the mask: the same child, much deeper
    if w == 'B': y = tune(y, 1.06); return hall(y, *((1.6, .22) if n in (7, 8) else (2.0, .26) if n == 10 else (.5, .14)))
    if w == 'Y':
        y = tune(y, .94) + .10 * tune(y, .47)
        if n == 5: return hall(clear(fil(y, 4200), 1.05), 1.4, .19, 2600)                                          # behind the door
        if n == 12: return hall(clear(fil(y, 4200), .92), .8, .16, 2600)                                          # inside the small pyramid
        if l.startswith('Wexby? You said'): return hall(clear(fil(y, 4600), 1.), 1.2, .22, 2600)
        return hall(clear(y, 1.12), 1.8, .17, 4000)
    if w == 'W' and n in (7, 8): return hall(y, 1.6, .24)
    if w == 'T': return hall(y, .3, .12)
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
def meow(d=.55, f=560, g=1.):   # a small cat: the mouth opens and closes
    t = T(d); q = t / d; f0 = f * (1 + .42 * np.sin(np.pi * np.clip(q * 1.15, 0, 1)) - .20 * q) * (1 + .012 * np.sin(2 * np.pi * 7 * t)); ph = 2 * np.pi * np.cumsum(f0) / SR; o = 0
    F1 = 500 + 700 * np.sin(np.pi * q); F2 = 2300 - 900 * q
    for h in range(1, 12): fr = h * f0; o = o + np.sin(h * ph) * (1 / h ** .6) * (np.exp(-((fr - F1) / 380) ** 2) + .55 * np.exp(-((fr - F2) / 500) ** 2) + .05)
    return ends(nm(o * np.sin(np.pi * np.clip(q * 1.02, 0, 1)) ** .6, 1), 1500, 4000) * g
def roar(d=2.0):   # the same cat, as big as a mountain
    n = int(d * SR); t = T(d); m = meow(.55, 560); m = np.interp(np.linspace(0, len(m) - 1, n), np.arange(len(m)), m)
    gr = S2(58 + 26 * np.sin(np.pi * t / d)) ; gr = np.tanh(3 * gr * (1 + .8 * np.sin(2 * np.pi * 27 * t + 2 * np.sin(9 * t)))); br = nm(noise(d, 110, 1900), 1) * (.6 + .4 * np.sin(2 * np.pi * 27 * t)); e = np.clip(t / .12, 0, 1) * np.clip((d - t) / .9, 0, 1)
    return hall(nm(np.tanh(1.6 * (1.0 * m + .8 * gr + .7 * br)) * e, .72), 2.6, .5, 2600)
def stone(p=.3, f=1.): return mix((0, nm(noise(.16, 200, 1800) * np.hanning(int(.16 * SR)), p * .35)), (.12, nm(boom(.45, 130 * f, 52 * f), p)), (.12, nm(noise(.10, 600, 4000) * np.exp(-T(.10) * 50), p * .3)))
def fx(k):
    if k == 'quake': t = T(3.2); return nm(noise(3.2, 24, 120) * np.sin(np.pi * t / 3.2) * (1 + .5 * np.sin(t * 40)), .62)
    if k == 'bigdoor': return hall(mix((0, nm(ends(S2(58 + 14 * np.sin(T(1.) * 9)) * nm(noise(1., 60, 600), 1), 6000, 6000), .22)), (.95, nm(boom(2., 130, 30), .85)), (.95, nm(noise(.3, 200, 3000) * np.exp(-T(.3) * 16), .25))), 2.4, .5)
    if k == 'meow': return hall(nm(meow(), .26), .4, .15)
    if k == 'rise': return hall(mix(*[(.115 * i, stone(.16 + .03 * i, 1.25 - .06 * i)) for i in range(12)], (1.42, nm(boom(1.4, 100, 34), .6))), 1.6, .4)
    if k == 'wind': t = T(1.6); return nm(noise(1.6, 250, 1700) * np.sin(np.pi * t / 1.6) ** 1.5 * (1 + .3 * np.sin(t * 8)), .22)
    if k == 'note': return mix((0, nm(noise(.35, 1800, 9000) * np.hanning(int(.35 * SR)) * (1 + .7 * np.sin(T(.35) * 90)), .07)), (.33, nm(noise(.05, 900, 6000) * np.exp(-T(.05) * 90), .10)))
    if k == 'lock': return hall(mix((0, nm(noise(.04, 1500, 7000) * np.exp(-T(.04) * 90), .22)), (.28, nm(bell(310, .35, (1, 1.7, 2.9)), .16)), (.30, nm(boom(.35, 210, 90), .4)), (.62, nm(boom(.5, 120, 60), .5)), (.62, nm(noise(.06, 700, 5000) * np.exp(-T(.06) * 60), .22))), 1.5, .4)
    if k == 'dooropen': return hall(mix((0, nm(boom(.7, 90, 40), .45)), (.05, nm(ends(S2(52 + 22 * np.sin(T(1.6) * 7)) * nm(noise(1.6, 60, 700), 1), 5000, 14000), .30)), (.5, nm(ends(noise(1.8, 250, 5000), 30000, 30000), .16))), 2.4, .6)
    if k == 'ruin': return mix((0, nm(rise(.5, 300, 900) * np.linspace(1, .2, int(.5 * SR)), .06)), (.25, nm(noise(1.2, 400, 6000) * np.exp(-T(1.2) * 3) * (.5 + rng.random(int(1.2 * SR))), .20)), *[(.35 + .6 * rng.random(), nm(bell(rng.uniform(300, 1400), .3, (1, 1.4, 2.3)), .06)) for _ in range(9)], (.8, nm(boom(.6, 120, 55), .28)))
    if k == 'roar': return roar(2.1)
    if k == 'fight': return hall(mix((0, nm(swell(.35, 200, 4000), .22)), (.35, nm(boom(1.2, 150, 34), .8)), (.36, nm(noise(.5, 300, 5000) * np.exp(-T(.5) * 8), .30)), (.75, nm(ends(noise(.7, 2500, 9000), 4000, 20000), .12)), (1.05, nm(boom(1.4, 130, 30), .7)), (1.05, nm(noise(.7, 200, 3000) * np.exp(-T(.7) * 6), .28))), 1.8, .5)
    if k == 'breath': t = T(1.5); return nm(noise(1.5, 500, 3800) * np.clip(t / .08, 0, 1) * np.exp(-t * 2.2), .20)
    if k == 'reveal': return hall(mix((0, nm(boom(2.4, 80, 28), .7)), (0, nm(ends(sum(np.sin(2 * np.pi * f * T(2.4)) * g for f, g in ((98, 1), (147, .8), (196, .8), (294, .5), (392, .4))), 9000, 60000), .16))), 3., .7)
    if k == 'tick': return nm(bell(1900, .05, (1, 1.5)), .12)
    if k == 'push': return hall(mix((0, nm(ends(S2(60 + 20 * np.sin(T(.7) * 8)) * nm(noise(.7, 80, 900), 1), 4000, 5000), .32)), (0, nm(swell(.75, 200, 2500), .14))), 1.2, .3)
    if k == 'boom': return hall(mix((0, nm(boom(2.8, 170, 26), .95)), (0, nm(noise(.8, 150, 4000) * np.exp(-T(.8) * 7), .40)), (.5, nm(ends(noise(1.8, 200, 1500), 8000, 50000), .08))), 3.0, .6)
    if k == 'golden': return hall(mix(*[(1.7 * rng.random() ** .8, nm(bell(f * rng.choice([1, 2]), 1.3), .05)) for f in rng.choice([523, 587, 659, 784, 880, 1047, 1175, 1319], 34)], (0, nm(ends(noise(2.2, 2500, 9000), 30000, 40000), .05))), 2.4, .7, 8000)
    if k == 'kittenroar': return mix((0, nm(meow(.16, 700), .10)), (.38, .75 * roar(2.4)))
    raise KeyError(k)
# ---- everything in its place
N = int(620 * SR); vo, ef, mu = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2)); A = {}; LOG = []; t = .6
def add(y, at, bus, g=1., pan=0): i = int(at * SR); y = y * g; bus[i:i + len(y)] += y if y.ndim == 2 else y[:, None] * [np.sqrt(1 - pan), np.sqrt(1 + pan)]
P = story(); PAN = dict(N=0, W=-.12, M=0, B=.14, Y=0, T=.25)
for n in P:
    A[f'part{n}'] = t
    for l in P[n][1:]:
        if not (s := split(l)): continue
        w, _, x, gap = s; s0 = t
        if w == 'FX': add(fx(x), t, ef)
        else: y = V[w, n, x]; add(person(w, n, x, y), t, vo, 1., PAN[w]); t += len(y) / SR
        A.setdefault(f'{n}FX {x}' if w == 'FX' else f'{n}{w} {x}', s0); LOG.append(dict(part=n, start=round(s0, 2), end=round(t, 2), who=w, text=x)); t += gap
D = t + .8
def a(k): q = [v for q, v in A.items() if q.startswith(k)]; assert k in A or len(q) == 1, (k, len(q)); return A.get(k, q[0])
def end(k): s = a(k); return next(l['end'] for l in LOG if abs(l['start'] - s) < .011)
def music(name, x0, x1, st, db, fi, fo, dull=0):
    x = rd(f'{MUS}/m_{name}.mp3', 2, ('-ss', str(st), '-t', str(x1 - x0))); assert len(x) > (x1 - x0 - .1) * SR, (name, len(x) / SR, x1 - x0); x = x / np.sqrt((x ** 2).mean()) * 10 ** ((db - 30) / 20); x = fil(x, dull) if dull else x
    k = int(fi * SR) or 1; x[:k] *= np.linspace(0, 1, k)[:, None]; k = int(fo * SR) or 1; x[-k:] *= np.linspace(1, 0, k)[:, None]; add(x, x0, mu)
music('IbnAlNoor', 0, a('1N Run'), 0, 2, .3, .05)                                               # stops before the word RUN
music('Tabuk', a('part2') - .2, a('2FX bigdoor') + .9, 0, 5, .5, .05)                             # the door cuts it off
music('MarchoftheSpoons', a('3N Day one') - .3, a('3N And behind'), 10, 4, .3, .05)
music('Zanzibar', a('part4') - .2, a('4N She lies') + .1, 0, 3, .3, .5); music('Zanzibar', a('4N They call') - .2, end('4N And you never') + .5, 60, 3, .5, 1.)
music('TheOtherSideoftheDoor', a('5Y Wexby') + .5, a('5FX lock') + .1, 55, 4, 1.5, .05)          # then silence for the cat
x0 = a('5N The king went'); music('TheChamber', x0, min(a('6FX roar') + .1, x0 + 46), 113.5 - (a('6FX roar') - x0) - .2 if a('6FX roar') - x0 < 112 else 0, 4, 2., .1)
music('CurseoftheScarab', a('6FX roar') + 1.2, a('part7') + 1.2, 80, 5, .3, 1.2)
music('Arcadia', a('part7') + .6, a('7N Then he takes') + .3, 0, 3, 1.2, 1.2)                     # the mask comes off in silence
music('FrozenStar', a('7B Everybody') - .3, a('7N And for the first') + .5, 0, 3, 1.5, 1.5)
music('SecondComingnopercussion', a('7FX reveal') - 6., end('7W I thought') + .7, 23.6, 4, 3., 1.5)
music('PromisestoKeep', a('8W Why did') + .5, a('8N And the clock'), 0, 3, 1.5, 1.2)
music('ImpendingBoom', a('8N And the clock') - .2, end('8B But it has') + .6, 5, 2, 1., .8)
music('Relent', a('9Y Little') - .3, end('9W Wait here') + .3, 0, 2, .8, 1.)                       # time stops: nothing at all under "It waits for you"
music('TheEscalation', a('part10') + .2, a('10FX boom') + .05, 249.5 - (a('10FX boom') - a('part10')), 5, .6, .04)
music('ProcessionoftheKing', a('11FX golden') - 9.5, end('11W I really') + .8, 0, 5, 1., 1.6)
music('DreamyFlashback', a('part12') - .2, a('12FX kittenroar') - .1, 0, 1, .8, .08)
i = 0   # the clock of the last minute, faster at the end
q = a('10FX tick'); e10 = a('10FX boom')
while q < e10 - .15: add(fx('tick'), q, ef, .8 + .5 * (i % 2) * .4, -.3 if i % 2 else .3); i += 1; q += 1. if e10 - q > 11 else .5
def bed(x0, x1, lo, hi, p, w=1.7):   # air of a place
    x = noise(x1 - x0, lo, hi); q = np.arange(len(x)) / SR; x *= .65 + .35 * np.sin(q * w); add(ends(nm(x, p), 30000, 30000), x0, ef)
bed(0, a('1N Run'), 200, 1100, .06, 1.1); bed(a('5N And then, this') - .5, a('5FX dooropen'), 120, 700, .06, .9); bed(a('5FX dooropen'), a('part7'), 150, 2400, .10, 2.1)
bed(a('7N Under the') - .5, a('10FX tick') - .2, 2600, 9000, .035, .6)                               # falling sand
bed(a('11N Nobody') - 1., a('part12'), 250, 1500, .05, .7); bed(a('part12'), D, 180, 900, .045, .5)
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
