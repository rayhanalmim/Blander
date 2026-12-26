"""Our own colour cloud between the stars (hiccup/art/nebula.jpg): folded noise, no photo. python hiccup/nebula.py"""
import numpy as np, os; from scipy import ndimage; from PIL import Image
W, H = 2048, 1152; rg = np.random.default_rng(21)
def noise(f, oct=8, r=.55, sq=1.):
    a = np.zeros((H, W), np.float32); k = 1.; s = 0
    for o in range(oct):
        n = int(f * 2 ** o); g = rg.random((max(4, int(n * H / W * sq)) + 4, n + 4)).astype(np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32); a += k * ndimage.map_coordinates(g, [y / H * (g.shape[0] - 4) + 1.5, x / W * (g.shape[1] - 4) + 1.5], order=3 if n < 200 else 1); s += k; k *= r
    return a / s
def warp(a, u, v, k): y, x = np.mgrid[0:H, 0:W].astype(np.float32); return ndimage.map_coordinates(a, [y + (u - .5) * k, x + (v - .5) * k], order=1, mode="reflect")
st = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1)); u, v = noise(2, 6), noise(2, 6); A = warp(noise(3, 9, .58), u, v, 900); B = warp(noise(4, 9, .60), v, u, 700); C = warp(noise(3, 8, .56), v, v, 800); D = warp(noise(5, 9, .62), u, u, 600)
rid = lambda a: 1 - np.abs(a - .5) * 2; y, x = np.mgrid[0:H, 0:W].astype(np.float32); x = x / W * 2 - 1; y = y / H * 2 - 1; band = np.exp(-((y - .35 * x + .10) / .62) ** 2)
g = st(A, .42, .64) * band; h = st(B, .44, .62) * band; f = st(rid(D), .84, .985) * st(A, .40, .56) * band; d = st(C, .47, .60)
P = g[..., None] * np.array([.95, .20, .30]) * .85 + h[..., None] * np.array([.05, .42, .62]) * .80 + (g * h)[..., None] * np.array([1.0, .62, .30]) * .9 + f[..., None] * np.array([1.0, .55, .45]) * .55 + band[..., None] * np.array([.05, .03, .10])
P *= (1 - .86 * d * st(rid(C), .55, .95))[..., None]; P *= (.55 + .75 * st(noise(9, 7, .62), .35, .65))[..., None]
s = np.zeros((H, W), np.float32); n = 3000; s[rg.integers(0, H, n), rg.integers(0, W, n)] = rg.random(n) ** 9 * 3 + .12; b = np.zeros((H, W), np.float32); m = 26; b[rg.integers(0, H, m), rg.integers(0, W, m)] = rg.random(m) ** 2 * 60 + 12; s = ndimage.gaussian_filter(s, .6) * 3 + ndimage.gaussian_filter(b, 1.1) * 1.5 + ndimage.gaussian_filter(b, 7) * 3; P = P + s[..., None] * np.array([.9, .95, 1.]); P = 1 - np.exp(-P ** 1.35 * 1.05)
Image.fromarray((np.clip(P, 0, 1) ** (1 / 1.35) * 255).astype(np.uint8)).save(os.path.dirname(os.path.abspath(__file__)) + "/art/nebula.jpg", quality=90)
