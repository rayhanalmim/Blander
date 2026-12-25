"""Voice + music + story sounds -> sound/deleted-day.mp3.   python3 sound/mix.py FOLDER_WITH_MUSIC
The music files are not in the repo: names and links are in sound/MUSIC-CREDITS.md. All story sounds are made here in code."""
import sys, json, subprocess, pathlib, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
R = pathlib.Path(__file__).parent; SR = 44100; V = json.loads((R.parent / 'voice/lines.json').read_text()); D = V['dur'] + 1.0; N = int(D * SR); L = V['lines']
def at(key, side='start', d=0):
    q = [l for l in L if l['text'].startswith(key)]; assert len(q) == 1, (key, len(q)); return q[0][side] + d
def rd(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(float)
# from, to, recording, start inside the recording, loudness change, fade in, fade out
CUES = [
 (0, at('Because today', 'end', .35), 'Rynos Theme', 25, 1, .05, .06),
 (at('This part is real', 'start', -.1), at('Then you find a note', 'start', -.25), 'Enchanted Valley', 20, 0, .4, .25),
 (at('So you do what', 'start', -.3), at('Only one thing', 'start', -.3), 'Chee Zee Beach', 0, 0, .05, .08),
 (at('It is a rock.', 'start', -1.7), at('Suddenly', 'start', -.6), 'Metaphysik', 40, 0, .5, .9),
 (at('But on the cafe', 'start', -1.0), at('Tomorrow is Friday', 'end', .9), 'Reawakening', 33, 0, .8, .9),
 (at('First problem', 'start', -.4), at('By year eighty', 'end', .15), "Sergio's Magic Dustbin", 49.8, 0, .05, .06),
 (at('Nobody tells', 'start', -.9), at("And you can't", 'start', -.25), 'Bittersweet', 5, 0, 1.2, .7),
 (at('Inside the rock', 'start', -1.3), at('And six times, you', 'end', 1.2), 'Colorless Aura', 0, 0, .6, 1.2),
 (at('It is a form', 'start', -.3), at('One second left', 'start', 2.1), 'Vanishing', 118, -1, .6, .05),
 (at('But there is a rule', 'start', -.8), at('You did not fail', 'end', .9), 'Peaceful Desolation', 'end', 0, .8, .1),
 (at('This time, you do', 'start', -.2), at('The bell is', 'end', .2), 'Undaunted', 98, 0, .1, .25),
 (at("Eight o'clock", 'start', -.1), at('The rock falls', 'end', .25), 'Rynos Theme', 120, 1, .05, .06),
 (at('A thousand years of cracks', 'end', 3.1), at('Saturday.', 'start', -.5), 'Tempting Secrets', 0, 2, .01, 2.6),
 (at('You go to the cafe', 'start', -.6), at('"Friday: nothing', 'start', -.5), 'Reawakening', 80, 0, 1.0, .5),
 (at('And your paycheck', 'start', -.7), at('And your paycheck', 'end', 2.6), 'Reawakening', 128, 0, .7, .5),
 (at('And your paycheck', 'end', 3.5), D - 1.2, 'Sneaky Adventure', 0, 1, .02, .03)]
rng = np.random.default_rng(5); T = lambda d: np.arange(int(d * SR)) / SR
def modes(fr, dec, amp, d): t = T(d); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / k) for f, k, a in zip(fr, dec, amp))
def noise(d, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.standard_normal(int(d * SR)))
nm = lambda x, p: x / np.abs(x).max() * p
def tink(p=.3): return nm(modes([2310, 3970, 6120, 8800], [.16, .1, .06, .03], [1, .6, .4, .2], .8), p)
def tok(p=.4): return nm(modes([190, 410, 730], [.09, .05, .03], [1, .6, .3], .5), p)
def tick(p=.3): x = noise(.12, 1800, 7000) * np.exp(-T(.12) / .008); return nm(np.pad(x, (0, 2000)) + np.pad(modes([950], [.02], [.8], .12), (0, 2000)), p)
def bong(p=.5, d=7): return nm(modes([110, 220, 262, 331, 440, 587, 880], [2.6, 2.2, 1.6, 1.3, 1, .6, .35], [.7, 1, .6, .5, .4, .25, .15], d), p)
def stamp(p=.6): return nm(np.pad(modes([70, 140], [.09, .05], [1, .5], .5), (0, 0)) + .35 * noise(.5, 200, 2500) * np.exp(-T(.5) / .03), p)
def boom(p=.6, d=4): t = T(d); return nm(np.sin(2 * np.pi * (38 * t + 30 * (1 - np.exp(-t * 5)) / 5)) * np.exp(-t / 1.1) + .5 * noise(d, 40, 400) * np.exp(-t / .9), p)
def wind(d, p): x = noise(d, 180, 900); g = .6 + .4 * np.sin(2 * np.pi * T(d) / 5.3 + 1) ; x = x * g; k = int(.5 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return nm(x, p)
hit = at('A thousand years of cracks', 'end', 1.9); bell = at("Eight o'clock", 'start', -1.6); fr = at('Because today', 'end', -.0)
six = at('And six times, you', 'start', -.35) - .3
FX = [(at('Because today', 'end', .5), tick(.4)), (at('So if Friday', 'end', .35), tick(.3)), (at('Second problem', 'end', .3), tink()), (at('One crack', 'start', -.02), tink(.12)), (at('And the next day', 'end', .45), tok()), (at('One second left', 'start', 2.15), stamp()),
 (at('You did not fail', 'end', .95), tink(.25)), (bell, bong(.5)), (at("Eight o'clock", 'start', -.12), tick(.4)), (hit, tink(.35)), (hit + 1.15, boom(.55)), (0, wind(at('Because today', 'end', .3), .05)), (at("Eight o'clock", 'start', .1), wind(hit - at("Eight o'clock", 'start', .1) - .1, .06)), (at('And your paycheck', 'end', 3.2), tick(.12))]
def rip(p=.3): x = noise(.42, 900, 9000) * (.4 + .6 * np.abs(np.sin(T(.42) * 95))) * np.interp(T(.42), [0, .05, .3, .42], [0, 1, .8, 0]); return nm(x, p)
def whoosh(p=.12, d=.35): x = noise(d, 300, 2600) * np.sin(np.pi * T(d) / d) ** 2; return nm(x, p)
# ---- the opening: big, deep and wide. A third value is the place: -1 left, 0 middle, 1 right, or (from, to)
def mixup(*a): y = np.zeros(max(int(t * SR) + len(x) for t, x in a)); [y.__setitem__(slice(int(t * SR), int(t * SR) + len(x)), y[int(t * SR):int(t * SR) + len(x)] + x) for t, x in a]; return y
def clang(p=.4, k=1): return nm(mixup((0, modes([412 * k, 934 * k, 1580 * k, 2470 * k, 3920 * k, 5630 * k], [.30, .42, .30, .20, .10, .05], [.5, 1, .8, .55, .35, .2], 1.6)), (0, 1.5 * modes([62, 118], [.13, .07], [1, .6], .7)), (0, .8 * noise(.09, 1500, 9000) * np.exp(-T(.09) / .012)), *[(.10 + rng.random() * .5, .22 * rng.random() * modes([900 + 2600 * rng.random()], [.015], [1], .08)) for _ in range(16)]), p)
def growl(d, p, lo, hi): x = noise(d, lo, hi); t = T(d); x = x * (.62 + .38 * np.sin(2 * np.pi * t * .7 + rng.random() * 6) * np.sin(2 * np.pi * t * .23)); k = int(.4 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return nm(x, p)
def riser(d, p):
    n = int(d * SR); x = rng.standard_normal(n + 4096); y = np.zeros(n + 4096); w = 2048; hn = np.hanning(w); f = np.fft.rfftfreq(w, 1 / SR)
    for i in range(0, n, w // 2): u = i / n; c = 180 * 14 ** u; y[i:i + w] += np.fft.irfft(np.fft.rfft(x[i:i + w] * hn) * np.exp(-(np.log2((f + 1) / c) / .55) ** 2)) * u ** 1.6
    return nm(y[:n], p)
def crackle(d, n, p): y = np.zeros(int(d * SR)); [y.__setitem__(slice(i, i + len(c)), y[i:i + len(c)] + c) for i, c in ((int(rng.random() * (d - .1) * SR), rng.random() ** 2 * noise(.03, 1200, 9000) * np.exp(-T(.03) / .004)) for _ in range(n))]; return nm(y, p)
FX += [(0, boom(.50, 3)), (.05, riser(2.05, .20), (-.5, .5)), (2.10, boom(.42, 3)), (0, growl(9.9, .16, 28, 95), -.7), (0, growl(9.9, .16, 28, 95), .7), (0, growl(6.5, .045, 110, 420), -1), (0, growl(6.5, .045, 110, 420), 1), (0, crackle(9.9, 170, .10), -.9), (0, crackle(9.9, 170, .10), .9)]
FX += [(t, whoosh(.13, .30), pan) for t, pan in ((.42, (-1, .2)), (.78, (1, -.2)), (1.12, (-1, .3)), (1.44, (1, -.3)), (1.72, (-1, 1)))] + [(3.0, whoosh(.09, .8), (-.8, .8)), (4.60, whoosh(.10, .3), (-.6, .3))]
FX += [(h - .24, whoosh(.17, .32), (-.8, .5)) for h in (6.88, 7.56, 8.10, 15.22)] + [(6.88, clang(.42, 1), .25), (7.56, clang(.46, 1.06), .3), (8.10, clang(.52, .94), .2)] + [(h, clang(p, 1.02), pan) for h, p, pan in ((8.62, .20, .1), (9.02, .15, .0), (9.42, .11, -.1), (9.82, .07, 0))]
FX += [(9.86, whoosh(.10, .4), (.8, -.6)), (13.12, rip(.34), (.1, -.9)), (13.20, boom(.30, 2)), (at('Because today', 'end', .5), tok(.30))]
def place(y, pan):
    a, b = pan if isinstance(pan, tuple) else (pan, pan); q = np.linspace(a, b, len(y)) * .8; o = np.stack([y * np.cos((q + 1) * np.pi / 4), y * np.sin((q + 1) * np.pi / 4)], 1) * 2 ** .5; k = int(abs(a + b) / 2 * .8 * .0006 * SR)   # the far ear hears it a moment later
    if k: j = 0 if a + b > 0 else 1; o[k:, j] = o[:-k, j].copy(); o[:k, j] = 0
    return o
def main(src):
    fx = np.zeros((N, 2))
    for t, y, *pan in FX: i = max(0, int(t * SR)); y = place(y, pan[0] if pan else 0)[:N - i]; fx[i:i + len(y)] += y
    vo = rd(R.parent / 'voice/voice.wav', 1)[:, 0]; vo = np.pad(vo, (0, N))[:N]; vo = sosfilt(butter(2, 75, 'high', fs=SR, output='sos'), vo); vo *= 10 ** (-20 / 20) / np.sqrt((vo[np.abs(vo) > .01] ** 2).mean())
    mu = np.zeros((N, 2)); C = {}; last = 0; log = []
    for a, b, name, s, g, fi, fo in CUES:
        assert a >= last - .01 and b > a + 1, (name, a, b, last); last = b
        f = name.replace(' ', '_').replace("'", '') + '.mp3'; x = C.setdefault(f, rd(f'{src}/{f}')); n = int((b - a) * SR)
        if s == 'end': e = np.where(np.abs(x).max(1) > .02)[0][-1]; s = (e - n) / SR + .4
        y = x[int(s * SR):int(s * SR) + n].copy(); assert len(y) > n - SR * .5, (name, 'too short')
        y *= 10 ** ((-23 + g) / 20) / np.sqrt((y ** 2).mean() + 1e-12)
        h = 4410; e = np.sqrt(np.convolve((y ** 2).mean(1)[::h], np.ones(30) / 30, 'same') + 1e-9); y *= 10 ** (np.interp(np.arange(len(y)), np.arange(len(e)) * h, np.clip(-.45 * 20 * np.log10(e / np.sqrt((e ** 2).mean())), -5, 5)) / 20)[:, None]
        k = max(2, int(fi * SR)); y[:k] *= np.linspace(0, 1, k)[:, None]; k = max(2, int(fo * SR)); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; i = int(a * SR); mu[i:i + len(y)] += y; log.append((round(a, 1), round(b, 1), name))
    # music steps back while someone speaks
    e = np.convolve(np.abs(vo)[::441], np.ones(25) / 25, 'same') > .012; e = np.convolve(e.astype(float), np.ones(45) / 45, 'same'); duck = 10 ** (-11.5 * np.interp(np.arange(N), np.arange(len(e)) * 441, np.clip(e * 1.4, 0, 1)) / 20)
    ir = rng.standard_normal((int(1.6 * SR), 2)) * np.exp(-T(1.6) / .35)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); m = mu * duck[:, None] * .9
    dry = fx; wet = np.stack([fftconvolve(.7 * fx[:, c] + .3 * fx[:, 1 - c] + .10 * vo, ir[:, c])[:N] for c in (0, 1)], 1) * .16
    len(sys.argv) > 2 and np.savez_compressed(sys.argv[2], vo=vo[::4].astype(np.float32), m=m[::4].mean(1).astype(np.float32)); room = np.stack([noise(D, 90, 1400)[:N] for _ in (0, 1)], 1); X = vo[:, None] + m + dry + wet + room * 10 ** (-52 / 20) / room.std()
    # one fixed gain, so quiet moments stay quiet; only the highest peaks are held back
    o = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=X.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); gain = -14.3 - float(o.split('I:')[-1].split()[0])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', f'volume={gain:.2f}dB,aresample=176400,alimiter=limit=0.76:attack=4:release=90:level=0,aresample=44100', '-b:a', '192k', str(R / 'deleted-day.mp3')], input=X.astype(np.float32).tobytes(), check=True)
    for l in log: print(*l)
    print('music on', round(100 * sum(b - a for a, b, _ in log) / D), '% of the time')
main(sys.argv[1])
