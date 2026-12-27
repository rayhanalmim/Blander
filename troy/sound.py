"""Sound of film 5 from story.txt: voices, effects, music. python3 troy/sound.py FOLDER_WITH_MUSIC OUT.mp3 [OUT_WITHOUT_MUSIC.mp3]   (free; needs numpy + scipy + ffmpeg). Also writes lines.json: when every line and effect begins."""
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
def trim(x): e = np.sqrt(smooth(x ** 2, 441) + 1e-12); k = np.where(e > e.max() * .03)[0]; return ends(x[max(0, k[0] - 900):k[-1] + 5000])
def hall(y, d, wet, dull=3500):   # a room round a sound
    h = rng.standard_normal(int(d * SR)) * np.exp(-T(d) * 6.9 / d); h = fil(h, dull); h /= np.sqrt((h ** 2).sum()); return np.append(y, np.zeros(len(h) - 1)) + wet * fftconvolve(y, h)
lv = lambda y: np.sqrt((y[np.abs(y) > .008] ** 2).mean())
# ---- voices: one recording -> its lines, cut in the quietest place between two lines
V = {}
for f in sorted(R.glob('raw/*.json')):
    d = json.loads(f.read_text()); x = rd(f.with_suffix('.mp3'))[:, 0]; env = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same')); pos = 0; b = []
    for l in d['lines']: p = d['c'].index(l, pos); pos = p + len(l); b.append((d['s'][p], d['e'][pos - 1]))
    E = [0] + [(lambda a, c: a + int(np.argmin(env[a:max(c, a + 10)])))(int(SR * (b[i][1] - .05)), int(SR * (b[i + 1][0] + .05))) for i in range(len(b) - 1)] + [len(x)]
    for i, l in enumerate(d['lines']):
        y = x[E[i]:E[i + 1]]
        if 'and three snakes' in l:   # she has a whole head of snakes now: the word "three" is cut out (no new recording)
            p = d['c'].index('three snakes'); q = [int(SR * d['s'][k]) - E[i] for k in (p, p + 6)]; q = [k - 500 + int(np.argmin(env[E[i] + k - 500:E[i] + k + 500])) for k in q]; f = np.linspace(0, 1, 400); y = np.concatenate([y[:q[0] - 400], y[q[0] - 400:q[0]] * (1 - f) + y[q[1] - 400:q[1]] * f, y[q[1]:]])
        V[d['who'], d['part'], l] = trim(y)
r0 = np.median([lv(y) for (w, *_), y in V.items() if w == 'N']); V = {k: y * (r0 / lv(y)) ** (.75 if lv(y) > .4 * r0 else .9) for k, y in V.items()}
FAST = dict(N=1.07, W=1.05, C=1.06, A=1.06, M=1.04, K=1.05, L=1.05, R=1.05, G=1.04, S=1.04, D=1., U=1.)
def tempo(y, k):   # a little faster, same height of the voice
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'rubberband=tempo={k}:pitchq=quality', '-f', 'f32le', '-'], input=np.pad(y, (0, 4000)).astype(np.float32).tobytes(), capture_output=True, check=True); return ends(np.frombuffer(p.stdout, np.float32).astype(float)[:int(len(y) / k) + 5500], 200, 2500)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as X: V = dict(X.map(lambda q: (q[0], tempo(q[1], FAST[q[0][0]]) if FAST[q[0][0]] != 1 else q[1]), V.items()))
def octave(y, k):   # the same words lower or higher, same length (short grains)
    n = 2048; h = n // 4; w = np.hanning(n); o = np.zeros(len(y) + 2 * n); q = np.pad(y, n)
    for i in range(0, len(y), h): s = np.interp(np.arange(n) * k, np.arange(int(n * max(k, 1)) + 2), (q[i + n // 2:i + n // 2 + int(n * max(k, 1)) + 2]).copy() if i + n // 2 + int(n * max(k, 1)) + 2 <= len(q) else np.zeros(int(n * max(k, 1)) + 2)); o[i:i + n] += s * w / 2
    return o[n // 2:n // 2 + len(y)]
def tune(y, k):   # deeper or higher at the same speed (rubberband inside ffmpeg)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'rubberband=pitch={k}:pitchq=quality', '-f', 'f32le', '-'], input=np.pad(y, (0, 4000)).astype(np.float32).tobytes(), capture_output=True, check=True); z = np.frombuffer(p.stdout, np.float32).astype(float); return ends(np.append(z, np.zeros(len(y)))[:len(y) + 3000])
def clear(y, g): z = np.tanh(1.5 * nm(y + 1.3 * fil(y, [1800, 6500], 'band'), 1)); return z * g * r0 / lv(z)   # more of the high sounds that make words clear, less difference between loud and quiet
inside = lambda y, g=1.: hall(clear(fil(y, 3000), g), .35, .38, 2200)                                                # through the wood of the horse
def person(w, n, l, y):
    if w in 'LRK':   # three small snakes, each with its own height
        y = tune(y, dict(L=1.10, R=1.0, K=1.22)[w]); return inside(y, 1.05) if n == 1 else hall(clear(y, .98), .5, .10)
    if w == 'M': return hall(clear(y, 1.), .5, .30, 2600) if n == 1 else hall(y, 1.2, .10) if n in (6, 7) else hall(y, .9, .10)
    if w == 'G': return hall(clear(tune(y, 1.16), 1.), .6, .10)
    if w == 'C': return hall(clear(tune(y, 1.04), 1.), .6, .08)
    if w == 'A': return hall(y * 1.25, .35, .22, 2600) if n == 12 else hall(clear(y, 1.02), 1.3, .16)
    if w == 'D': return hall(clear(tune(y, 1.10), .95), 1.4, .20)
    if w == 'S': return hall(clear(fil(y, 320, 'high'), .86), 2.0, .30, 3800)
    if w == 'U': return hall(clear(fil(tune(y, .72) + .35 * tune(y, .36), 4200), 1.15), 2.8, .30, 1800)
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
def stone(p=.3, f=1.): return mix((0, nm(noise(.16, 200, 1800) * np.hanning(int(.16 * SR)), p * .35)), (.12, nm(boom(.45, 130 * f, 52 * f), p)), (.12, nm(noise(.10, 600, 4000) * np.exp(-T(.10) * 50), p * .3)))
def wood(p=.3, f=1.): return mix((0, nm(bell(230 * f, .16, (1, 2.3, 3.9)) * np.exp(-T(.16) * 22), p)), (0, nm(noise(.05, 500, 4200) * np.exp(-T(.05) * 80), p * .5)))
def creak(d, f, p): t = T(d); g = 14 + 10 * np.sin(np.pi * t / d); k = (np.diff(np.floor(np.cumsum(g) / SR), prepend=0) > 0).astype(float); return nm(ends(fil(np.convolve(k, np.exp(-T(.02) * 260) * np.sin(2 * np.pi * f * T(.02)))[:len(t)], [f * .5, f * 3], 'band'), 2000, 5000), p)
def metal(p, f=1., d=.9): return nm(bell(620 * f, d, (1, 1.52, 2.43, 3.17, 4.61)) + .4 * nm(noise(d, 2500, 9000) * np.exp(-T(d) * 30), 1), p)
def choo(big=1.):   # a sneeze: "tsch" and "oo", then the wind of it
    d = .34 * big ** .4; t = T(d); f0 = 210 * np.exp(-t / d * .75) / big ** .55; ph = 2 * np.pi * np.cumsum(f0) / SR; o = 0
    for h in range(1, 22): fr = h * f0; o = o + np.sin(h * ph) / h ** .5 * (np.exp(-((fr - 380) / 170) ** 2) + .6 * np.exp(-((fr - 950) / 260) ** 2) + .05)
    v = ends(o * np.exp(-t / d * 1.2), 900, 5000); w = 1.1 * big ** .5; tw = T(w)
    return mix((0, nm(noise(.13, 2300, 8500) * np.hanning(int(.13 * SR)), .42)), (.09, nm(v, .62)), (.10, nm(noise(w, 180, 5200) * np.exp(-tw * 3.2 / w) * np.clip(tw / .03, 0, 1), .50)), (.10, nm(boom(.9 * big ** .5, 120, 34), .45 * big ** .5)))
def rattle(n, d, p, lo, hi, g): return mix(*[(d * rng.random() ** 1.3, g(p * (.4 + .6 * rng.random()), rng.uniform(lo, hi))) for _ in range(n)])
def water(d, p, k=3.): t = T(d); return nm(noise(d, 350, 6500) * np.exp(-t * k) * np.clip(t / .04, 0, 1), p)
def fx(k):
    if k == 'fingers': return mix((0, nm(swell(.75, 90, 900, 1.5), .30)), (.72, nm(boom(.6, 100, 45), .5)), (.76, creak(.42, 420, .22)))
    if k == 'shake': return mix(*[(.11 * i, wood(.42 if i % 2 else .55, 1.25 if i % 2 else .85)) for i in range(7)], *[(.11 * i + .05, metal(.05, 1.8, .2)) for i in range(7)], (0, creak(.8, 500, .16)))
    if k == 'sneeze': return hall(mix((0, choo(1.6)), (.45, water(1.5, .42)), (.5, rattle(16, .8, .10, .7, 1.8, metal))), .9, .22)
    if k == 'blow': t = T(1.9); return mix((0, nm(noise(1.9, 220, 2600) * np.sin(np.pi * np.clip(t / 1.9, 0, 1)) ** .8, .36)), *[(.35 + 1.35 * (i / 14) ** .8, wood(.10 + .012 * i, .8)) for i in range(15)], (.5, creak(1.1, 330, .12)))
    if k == 'gust': t = T(1.1); return nm(noise(1.1, 300, 2400) * np.sin(np.pi * t / 1.1) ** 1.6, .26)
    if k == 'stone': return hall(mix(*[(.7 * (i / 26) ** 1.4, nm(noise(.018, 1400, 7000) * np.exp(-T(.018) * 260), .07 + .10 * rng.random())) for i in range(27)], (0, nm(ends(noise(.7, 90, 700), 9000, 9000), .09)), (.66, nm(bell(1180, .5, (1, 1.9)), .05)), (.66, nm(boom(.25, 210, 100), .22))), .9, .25)
    if k == 'bigsneeze': return hall(mix((0, choo(2.6)), (.5, rattle(22, 1.1, .11, .5, 1.7, metal)), (.55, rattle(14, 1.2, .14, .7, 1.4, wood)), (1.55, creak(.8, 210, .25))), 1.3, .3)
    if k == 'mirrors': return hall(mix((0, nm(ends(noise(.45, 3000, 10000), 9000, 9000), .10)), *[(.05 + .035 * i, metal(.10, 1.2 + .09 * i, .9)) for i in range(14)], (.1, nm(rise(.9, 500, 2600), .05))), 2., .5, 9000)
    if k == 'crack': return hall(mix((0, stone(.6, .8)), (.08, stone(.4, 1.3)), (.2, creak(1., 170, .30)), (.55, stone(.5, .6)), (.6, nm(ends(noise(.8, 60, 500), 5000, 20000), .28))), 1.6, .35)
    if k == 'catch': return hall(mix((0, nm(swell(.35, 120, 2500), .30)), (.34, nm(boom(2.2, 150, 26), .95)), (.34, nm(noise(.6, 150, 3500) * np.exp(-T(.6) * 7), .32)), *[(.6 + .11 * i, stone(.24 - .012 * i, 1.2 - .03 * i)) for i in range(14)], (.5, nm(ends(noise(1.7, 40, 260), 9000, 40000), .30))), 2.2, .45)
    if k == 'shieldfall': return hall(mix((0, metal(.36, .8, 1.1)), (.23, metal(.18, .86, .8)), (.40, metal(.11, .9, .7)), (.50, metal(.07, .93, .6)), (0, nm(boom(.3, 180, 90), .25))), 1.8, .4)
    if k == 'tie': return hall(mix((0, nm(noise(.12, 500, 3500) * np.hanning(int(.12 * SR)), .10)), (.55, nm(noise(.12, 500, 3500) * np.hanning(int(.12 * SR)), .14)), (.68, nm(noise(.12, 500, 3500) * np.hanning(int(.12 * SR)), .12)), (.95, nm(ends(sum(bell(f, 1.6, (1, 2)) for f in (523.3, 659.3, 784.)), 3000, 20000), .10))), 1.6, .4)
    if k == 'lastsneeze': t = T(1.05); return mix((0, hall(choo(2.2), 1., .25)), (.45, nm(S2(700 + 900 * np.sin(np.pi * t / 1.05 * .9)) * np.sin(np.pi * t / 1.05), .07)), (1.55, wood(.6, .7)), (1.60, nm(boom(.4, 160, 60), .4)), (1.95, wood(.30, 1.6)))
    if k == 'mountains': q = T(4.6); return hall(mix((0, nm(noise(4.6, 24, 150) * np.sin(np.pi * np.clip(q / 4.6, 0, 1)) ** .7 * (1 + .4 * np.sin(q * 31)), .62)), *[(.35 + .55 * i, nm(boom(1.3, 120 - 6 * i, 28), .5)) for i in range(7)], (.3, rattle(40, 3.6, .24, .5, 1.5, stone)), (1.2, nm(ends(noise(2.6, 1500, 6000), 40000, 50000), .05))), 2.8, .4, 3000)
    if k == 'sea': return mix((0, nm(noise(3., 200, 2400) * np.sin(np.pi * T(3.) / 3.) ** 2, .13)))
    if k == 'shipshake': return hall(mix((0, nm(boom(1.4, 80, 26), .8)), *[(.25 + .12 * i, wood(.5 if i % 2 else .62, .75 if i % 2 else .55)) for i in range(7)], (.2, creak(1., 260, .25)), (.3, water(1.2, .22))), 1.2, .28)
    raise KeyError(k)
# ---- everything in its place
N = int(700 * SR); vo, ef, mu = (np.zeros((N, 2), np.float32) for _ in range(3)); A = {}; LOG = []; t = .6
def add(y, at, bus, g=1., pan=0): i = int(at * SR); y = y * g; bus[i:i + len(y)] += y if y.ndim == 2 else y[:, None] * [np.sqrt(1 - pan), np.sqrt(1 + pan)]
P = story(); PAN = dict(N=0, W=-.10, M=.12, L=-.06, R=.24, K=.30, G=.16, C=.28, A=.20, D=.25, S=.35, U=0)
for n in P:
    A[f'part{n}'] = t
    for l in P[n][1:]:
        if not (s := split(l)): continue
        w, _, x, gap = s; s0 = t; gap = gap if w == 'FX' else max(gap * (.88 if gap < .8 else 1) - .12, .04)
        if w == 'FX': add(fx(x), t, ef, dict(catch=.72, shipshake=.68, mountains=.82, sneeze=.85, lastsneeze=.85, crack=.8).get(x, 1.))
        else: y = V[w, n, x]; add(person(w, n, x, y), t, vo, 1., PAN[w]); t += len(y) / SR
        A.setdefault(f'{n}FX {x}' if w == 'FX' else f'{n}{w} {x}', s0); LOG.append(dict(part=n, start=round(s0, 2), end=round(t, 2), who=w, text=x.replace('and three snakes', 'and snakes'))); t += gap
D = t + .8
def a(k): q = [v for q, v in A.items() if q.startswith(k)]; assert k in A or len(q) == 1, (k, len(q)); return A.get(k, q[0])
def end(k): s = a(k); return next(l['end'] for l in LOG if abs(l['start'] - s) < .011)
def music(name, x0, x1, st, db, fi, fo, dull=0):
    x = rd(f'{MUS}/m_{name}.mp3', 2, ('-ss', str(st), '-t', str(x1 - x0))); assert len(x) > (x1 - x0 - .1) * SR, (name, len(x) / SR, x1 - x0); x = x / np.sqrt((x ** 2).mean()) * 10 ** ((db - 30) / 20); x = fil(x, dull) if dull else x
    k = int(fi * SR) or 1; x[:k] *= np.linspace(0, 1, k)[:, None]; k = int(fo * SR) or 1; x[-k:] *= np.linspace(1, 0, k)[:, None]; add(x, x0, mu)
music('TempleoftheManes', 0, a('1FX shake'), 0, 4, .1, .05)                                       # the shake cuts it off
music('TempleoftheManes', a('1N A small') - .2, a('part2') - .15, 57.5, 0, .8, .7)
music('UmbrellaPants', a('part2') + .1, a('2FX sneeze'), 0, 3, .3, .04)
music('UmbrellaPants', a('2N This is Cass') - .2, end('2N See?') + .3, 38, 2, .5, .6)
music('RoyalCoupling', a('2N You sit') - .2, end('2N And around') - 2.3, 16 - (a('2N White') - a('2N You sit')) - .2, 3, .4, 1.)
music('MasteroftheFeast', a('part3') - .3, end('3A She says') + .7, 0, 2, .2, .5)
music('AdventuresinAdventureland', a('part4') - .1, a('4N Job two') - .1, 0, 3, .2, .06)              # "No wind.": nothing at all
music('Morning', a('4N And something') - .3, end('4N At home') + .6, 0, 3, 1., 1.)
music('CalltoAdventure', a('4N Job three') - .2, a('4S Count') - .15, 36, 4, .2, .25)
music('HiddenWonders', a('part5') - .3, end('5N You pull') + .2, 0, 2, .8, .3)
music('TelleroftheTales', a('part6') + .1, a('6FX gust') + .2, 0, 2, 1., .5)
music('HeavyHeart', a('6M You are still') - .2, end('6W A staring') + .1, 0, 3, 1.5, .4)
music('MidnightTale', a('6N And Medusa') - .1, a('part7') - .3, 0, 3, .4, .9)
music('MaryCeleste', a('part7') - .1, a('7N It is a hand') - .3, 0, 3, 1.5, .3)
music('PrivateReflection', a('7N It is a hand') + .9, end('7W This is my') + .4, 0, 3, .5, 1.2)
music('HiddenAgenda', a('7W Tomorrow') - .2, a('8N The children') - .2, 0, 3, .5, .8)
music('Morning', a('8D Good') - 1.2, end('8N And you cannot') + .5, 46, 1, 1., 1.)                    # the music of the good mornings, now sad
music('HiddenAgenda', a('8A General') - .2, a('8N You blink') - .05, 70, 3, .4, .05)
music('UmbrellaPants', a('8N But on') - .2, a('8FX bigsneeze'), 20, 3, .3, .04)
music('FiveArmies', a('part9') - .1, a('9FX crack') + .02, 72, 4, .8, .04)
music('FortheFallen', a('9N One blink') - .2, end('9N The last') + .3, 47.2 - (a('9FX catch') + .34 - a('9N One blink')) - .2, 5, 1., .25)   # its big chord comes when he catches the tower
music('TheParting', a('10FX shieldfall') + .9, a('10A What') - .1, 0, 2, .8, .3)
music('LongRoadAhead', a('10K You looked') - .1, a('11FX tie') - .05, 0, 3, 1., .5)
music('LongRoadAhead', a('11N And then') - .2, end('11N The youngest') + 1.2, 101. - (a('11FX mountains') - a('11N And then')) - .2, 6, .8, 1.6)   # the big part starts when the mountains stand up
music('TheForestandtheTrees', a('part12') - .1, a('12G Hello') + .1, 0, 3, .4, .8)
music('RanzdesVaches', a('12C Goodbye') + .1, a('12FX sea') + .6, 4, 2, .8, 1.2)
def put(y, at, g=1., pan=0): add(y, at, ef, g, pan)
def bed(x0, x1, lo, hi, p, w=1.7):   # air of a place
    x = noise(x1 - x0, lo, hi); q = np.arange(len(x)) / SR; x *= .65 + .35 * np.sin(q * w); add(ends(nm(x, p), 30000, 30000), x0, ef)
def crickets(x0, x1, p=.02): q = np.arange(int((x1 - x0) * SR)) / SR; add(ends(nm(np.sin(2 * np.pi * 4300 * q) * (np.sin(2 * np.pi * 23 * q) > 0) * (np.sin(2 * np.pi * .9 * q) > .1), p) * .8 + nm(np.sin(2 * np.pi * 3700 * q) * (np.sin(2 * np.pi * 19 * q) > 0) * (np.sin(2 * np.pi * .7 * q + 1) > .2), p), 30000, 30000), x0, ef)
def waves(x0, x1, p): x = noise(x1 - x0, 180, 2600); q = np.arange(len(x)) / SR; add(ends(nm(x * (.35 + .65 * np.sin(np.pi * q / 4.6) ** 4), p), 30000, 30000), x0, ef)
bed(0, a('part2'), 200, 1100, .05, 1.1); waves(a('part2') - .3, a('2N You sit'), .09); bed(a('part3'), a('part5'), 250, 1500, .03, .7); waves(a('4N Job three'), a('part5'), .10)
bed(a('part5'), a('part6'), 200, 1000, .04, .9); crickets(a('5N You pull') - .5, a('part8') - .3); bed(a('part8'), a('8FX bigsneeze'), 250, 1500, .035, .7); bed(a('9N Wherever'), a('9FX catch'), 60, 300, .10, 2.); bed(end('9N The last') + .2, a('10K You looked'), 200, 900, .055, .6)
waves(a('11S We never') - 1., a('part12'), .07); waves(a('part12'), D, .08); waves(a('12FX sea'), D, .11)
put(nm(boom(.9, 90, 32), .40), a('4N One step') + .35); put(rattle(12, .5, .10, 1.5, 2.6, metal), a('4N One step') + .6); put(stone(.35, .8), end('4N Job one') - .3)
for i in range(7): put(wood(.16 + .02 * i, .8 + .06 * i), a('5N And one') + 1.0 + .22 * i, 1., -.6 + .2 * i)              # all the windows close
put(wood(.30, .9), a('1N A small') + .1); put(creak(.6, 380, .14), a('1N A small')); put(rattle(26, 1.5, .18, .6, 1.3, metal), a('10N Then another') + 1.2)
put(nm(noise(.6, 1800, 8000) * np.exp(-T(.6) * 5), .10), a('2N You sit') + 1.4); put(rattle(18, .4, .06, 2., 3., wood), a('2N You sit') + 1.4)   # the threads break
for i in range(5): put(nm(bell(1900 + 300 * rng.random(), .08, (1, 1.4)) * 1., .025), a('11N The youngest') - 1.5 + .3 * i * rng.random(), 1., .5)
K = int(D * SR); v = vo[:K].mean(1); e = np.sqrt(smooth(v ** 2, 6000) + 1e-12); duck = smooth(1 - .50 * np.clip(e / .05, 0, 1), 4000); music_ = mu[:K] * duck[:, None]
JOBS = []; print('mixed', flush=True)
for path, M in ((OUT, vo[:K] + ef[:K] * .9 + music_), *([(sys.argv[3], vo[:K] + ef[:K] * .9)] if len(sys.argv) > 3 else [])):
    M = np.tanh(M * 1.05); M[-int(.4 * SR):] *= np.linspace(1, 0, int(.4 * SR))[:, None]
    q = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11,alimiter=limit=.84:level=0:attack=2:release=60', '-ar', '44100', '-b:a', '192k', path], stdin=subprocess.PIPE); th = __import__('threading').Thread(target=q.communicate, args=(M.astype(np.float32).tobytes(),)); th.start(); JOBS.append((q, th))
for q, th in JOBS: th.join(); assert q.returncode == 0
json.dump(dict(dur=round(D, 2), lines=LOG), open(R / 'lines.json', 'w'), indent=0)
act = smooth(np.abs(v), 4410) > .01; f = lambda s: f'{int(s // 60)}:{s % 60:04.1f}'
for n in P: s0, s1 = A[f'part{n}'], A.get(f'part{n + 1}', D); c = slice(int(s0 * SR), int(s1 * SR)); m = act[c]; print(f(s0), P[n][0][2:], '| voice over music', round(20 * np.log10(lv(v[c]) / (np.sqrt((music_[c][m] ** 2).mean()) + 1e-9)), 1), 'dB')
print('length', f(D))
