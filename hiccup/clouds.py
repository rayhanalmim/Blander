"""Makes the cloud map of the Earth on the YouTube picture (hiccup/art/globe-clouds.jpg). Our own: calculated noise, turned by storms. python hiccup/clouds.py OUT.jpg [width]"""
import sys, numpy as np; from scipy.ndimage import map_coordinates, gaussian_filter; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
W = int(sys.argv[2]) if len(sys.argv) > 2 else 6144; H = W // 2; rg = np.random.default_rng(21); G = [rg.random((64, 64, 64)).astype(np.float32) for _ in range(4)]
def noise(p, f, i): return map_coordinates(G[i % 4], p * f + 7.3 * i + 100., order=1, mode="grid-wrap", prefilter=False)
def fbm(p, f, n, g=.55):
    s = 0; a = 1.; t = 0
    for i in range(n): s = s + a * noise(p, f, i); t += a; a *= g; f *= 2.03
    return s / t
ST = []   # storms: place, size, how much they turn. North of the middle one way round, south the other way
for k in range(40):
    la = rg.choice([-1, 1]) * rg.uniform(34, 62) if k < 24 else rg.choice([-1, 1]) * rg.uniform(9, 24); lo = rg.uniform(-180, 180); lo = lo + 110 if -150 < lo < -55 and la > 18 else lo; a, b = np.radians(la), np.radians(lo); ST.append((np.array([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], np.float32), rg.uniform(.075, .155) if k < 24 else rg.uniform(.035, .06), (1 if la > 0 else -1) * rg.uniform(2.2, 4.2), k >= 24))
def row(js):
    v = (np.pi / 2 - (js + .5) / H * np.pi)[:, None]; u = ((np.arange(W) + .5) / W * 2 * np.pi - np.pi)[None]; p = np.stack([np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v) * np.ones_like(u)]).astype(np.float32); arm = np.zeros(p.shape[1:], np.float32); eye = arm.copy()
    q = p.copy()
    for c, s, t, hot in ST:
        d = np.sqrt(np.maximum(0, 2 - 2 * np.tensordot(c, q, 1))); m = d < s * 3.2
        if not m.any(): continue
        x = q[:, m]; dm = d[m]; an = t * np.exp(-(dm / s) ** 1.9); k = c[:, None]; cr = np.cross(c, x.T).T; q[:, m] = x * np.cos(an) + cr * np.sin(an) + k * (c @ x) * (1 - np.cos(an)); arm[m] += (.17 if hot else .055) * np.exp(-(dm / s / 1.1) ** 2); eye[m] += (np.exp(-(dm / s / .10) ** 2) if hot else 0)
    w = np.stack([noise(q, 2.6, i) for i in range(3)]) - .5; z = q + w * .22; z = z * np.array([1, 1, 1.7], np.float32)[:, None, None]
    big = fbm(z, 2.4, 6, .55); mid = fbm(z, 7.5, 7, .62); fine = fbm(z, 46., 5, .66); la = np.degrees(v)
    band = .055 * np.exp(-((la - 6) / 8) ** 2) + .075 * np.exp(-((np.abs(la) - 50) / 15) ** 2) - .085 * np.exp(-((np.abs(la) - 24) / 10) ** 2)
    h = .50 * big + .34 * mid + .16 * fine + band + arm - .125 * np.exp(-((la - 47) / 21) ** 2 - ((np.degrees(u) + 94) / 30) ** 2) - .04 * np.exp(-((la + 12) / 16) ** 2 - ((np.degrees(u) + 58) / 16) ** 2); c = np.clip((h - .515) / .15, 0, 1); wisps = np.clip((fbm(z * np.array([1, 1, 2.2], np.float32)[:, None, None], 11., 6, .68) - .50) / .28, 0, 1) * .34; c = np.maximum(c ** 1.15 * (.55 + .75 * fine), wisps * np.clip((big - .42) / .15, 0, 1)); return c * (1 - np.clip(eye, 0, 1))
with ThreadPoolExecutor(4) as ex: A = np.concatenate(list(ex.map(row, np.array_split(np.arange(H), 24))))
A = np.clip(A, 0, 1) ** .9; Image.fromarray((A * 255).astype(np.uint8)).save(sys.argv[1], quality=88)
