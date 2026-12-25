# last touch on a picture: soft glow around fire, colour, dark corners, a little film grain
import numpy as np
from scipy import ndimage
def finish(rgb, bloom=.55, sat=1.16, con=1.10, vig=.42, grain=.010, warm=.03, seed=0):   # rgb: display values 0..1
    a = rgb.astype(np.float32); h, w = a.shape[:2]; k = h / 540; lum = a.max(-1, keepdims=True); hot = a * np.clip((lum - .72) / .28, 0, 1) ** 2 * np.clip((a[..., :1] - a[..., 2:]) * 2.2 + .12, 0, 1); g = sum(ndimage.gaussian_filter(hot, (s * k, s * k, 0)) * m for s, m in ((3, .35), (11, .35), (38, .45))); g *= np.array([1., .56, .26]); a = 1 - (1 - a) * (1 - np.clip(g * bloom * 1.6, 0, 1))
    a = np.clip(a, 0, 1); a = a + (a - .5) * (con - 1) * (4 * a * (1 - a)); y = (a * [.21, .72, .07]).sum(-1, keepdims=True); a = y + (a - y) * sat; a += (y - .5) * warm * np.array([1., .15, -1.]); yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)); a *= 1 - vig * np.clip((r - .55) / .9, 0, 1)[..., None] ** 1.6
    a += np.random.default_rng(seed).normal(0, grain, (h, w, 1)); return np.clip(a, 0, 1)
def file(src, dst, **k):
    from PIL import Image; a = np.asarray(Image.open(src).convert("RGB"), np.float32) / 255; Image.fromarray((finish(a, **k) * 255 + .5).astype(np.uint8)).save(dst, quality=95)
