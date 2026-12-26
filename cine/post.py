# last touch on a picture: soft glow around fire, colour, dark corners, a little film grain
import numpy as np
from scipy import ndimage
from PIL import Image
_V = {}
def _size(a, w, h, how): return np.stack([np.asarray(Image.fromarray(a[..., i]).resize((w, h), how)) for i in range(3)], -1)
def _soft(a, s):   # a wide blur needs no small dots: made on a small picture, many times faster
    h, w = a.shape[:2]; q = max(1, int(s / 2.5)); b = _size(a, max(1, w // q), max(1, h // q), Image.BOX) if q > 1 else a; b = ndimage.gaussian_filter(b, (s / q, s / q, 0), truncate=3.); return _size(b, w, h, Image.BICUBIC) if q > 1 else b
def finish(rgb, bloom=.55, sat=1.16, con=1.10, vig=.42, grain=.010, warm=.03, seed=0):   # rgb: display values 0..1
    f = np.float32; a = rgb.astype(f); h, w = a.shape[:2]; k = h / 540; lum = a.max(-1, keepdims=True); hot = a * np.clip((lum - f(.72)) / f(.28), 0, 1) ** 2 * np.clip((a[..., :1] - a[..., 2:]) * f(2.2) + f(.12), 0, 1); g = sum(_soft(hot, s * k) * f(m) for s, m in ((3, .35), (11, .35), (38, .45))); g *= np.array([1., .56, .26], f); a = 1 - (1 - a) * (1 - np.clip(g * f(bloom * 1.6), 0, 1))
    a = np.clip(a, 0, 1); a = a + (a - f(.5)) * f(con - 1) * (4 * a * (1 - a)); y = (a @ np.array([.21, .72, .07], f))[..., None]; a = y + (a - y) * f(sat); a += (y - f(.5)) * f(warm) * np.array([1., .15, -1.], f)
    if (h, w) not in _V: yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)); _V[h, w] = (np.clip((r - .55) / .9, 0, 1)[..., None] ** 1.6).astype(f)
    a *= 1 - f(vig) * _V[h, w]; a += np.random.default_rng(seed).standard_normal((h, w, 1), dtype=f) * f(grain); return np.clip(a, 0, 1)
def file(src, dst, **k):
    a = np.asarray(Image.open(src).convert("RGB"), np.float32) / 255; Image.fromarray((finish(a, **k) * 255 + .5).astype(np.uint8)).save(dst, quality=95)
