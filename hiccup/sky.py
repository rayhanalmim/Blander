"""Pictures of far things for film 2, all calculated here (no photos, nothing to license). python hiccup/sky.py hole|galaxy OUT.png WIDTH"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
rng = np.random.default_rng(7)
def fbm(h, w, base=4, oct=7, seed=0):   # soft clouds
    r = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); k = 1.
    for o in range(oct):
        n = base * 2 ** o
        if n > min(h, w): break
        a += k * np.asarray(Image.fromarray(r.standard_normal((n + 3, n * w // h + 3)).astype(np.float32)).resize((w, h), Image.BICUBIC)); k *= .55
    return a / a.std()
def hole(W, inc=.13, dist=26., fov=.92, roll=-.22, wide=1.36):
    """Light is followed backwards from the eye and bent by the black hole (Schwarzschild). Hole radius = 1."""
    H = W * 9 // 16; y, x = np.mgrid[0:H, 0:W].astype(np.float32); x = (x - W / 2) / (H / 2) * np.tan(fov / 2) * wide; y = -(y - H / 2) / (H / 2) * np.tan(fov / 2) * wide; c, s = np.cos(roll), np.sin(roll); x, y = x * c - y * s, x * s + y * c
    ci, si = np.cos(inc), np.sin(inc); P = np.broadcast_to(np.array([0, dist * si, dist * ci], np.float32), (H * W, 3)).copy(); f = np.array([0, -si, -ci]); u = np.array([0, ci, -si]); r_ = np.array([1., 0, 0]); D = (f + x.ravel()[:, None] * r_ + y.ravel()[:, None] * u).astype(np.float32); D /= np.linalg.norm(D, axis=1)[:, None]; h2 = (np.cross(P, D) ** 2).sum(1); col = np.zeros((H * W, 3), np.float32); see = np.ones(H * W, np.float32); live = np.arange(H * W)
    tex = fbm(1024, 4096, 6, 7, 3); tex = .5 * (tex + tex[:, ::-1])   # joins at the ends
    for i in range(420):
        p, d = P[live], D[live]; r = np.linalg.norm(p, axis=1); dt = np.clip(.10 * r, .03, 1.6)[:, None]; acc = -1.5 * h2[live][:, None] * p / r[:, None] ** 5; d2 = d + acc * dt; q = p + d2 * dt
        hit = np.where(p[:, 1] * q[:, 1] < 0)[0]
        if len(hit):
            a, b = p[hit], q[hit]; t = (a[:, 1] / (a[:, 1] - b[:, 1]))[:, None]; m = a + (b - a) * t; R = np.hypot(m[:, 0], m[:, 2]); ok = (R > 2.6) & (R < 13.5); g = live[hit][ok]; m, R = m[ok], R[ok]; an = np.arctan2(m[:, 2], m[:, 0]); sw = an + 5.5 / np.sqrt(R)
            n = tex[np.clip(((R - 2.6) / 10.9) ** .8 * 1023, 0, 1023).astype(int), ((sw / (2 * np.pi)) % 1 * 4095).astype(int)]; n = np.clip(.62 + .34 * n, .04, 2.2); v = np.sqrt(.5 / (R - 1)); vx = -np.sin(an) * v; dop = 1 / (1 - vx * .75) ** 3   # one side comes toward us: brighter
            I = (3.0 / R) ** 2.1 * np.clip((R - 2.6) / .5, 0, 1) * np.clip((13.5 - R) / 5, 0, 1) * n * dop * 3.2; T = np.clip(1.15 - .075 * R + .10 * (dop - 1), 0, 1.25)[:, None]; c_ = np.concatenate([np.ones_like(T), .22 + .50 * T, .02 + .58 * T ** 2.6], 1); col[g] += see[g][:, None] * I[:, None] * c_; see[g] *= np.exp(-1.1 * np.clip(I, 0, 2))
        P[live], D[live] = q, d2; r2 = np.linalg.norm(q, axis=1); dead = r2 < 1.; see[live[dead]] = 0; live = live[~dead & ~((r2 > dist * 1.3) & ((q * d2).sum(1) > 0))]
        if not len(live): break
    a = col.reshape(H, W, 3); al = see.reshape(H, W); d_ = D.reshape(H, W, 3); d_ /= np.linalg.norm(d_, axis=2)[..., None]   # stars are bent as well
    st = np.zeros((2048, 4096, 3), np.float32); n = 15000; k = rng.random(n) ** 7 * 2.2 + .10; yy, xx = rng.integers(0, 2048, n), rng.integers(0, 4096, n); st[yy, xx] = k[:, None] * (np.array([1, .9, .8]) + rng.random((n, 1)) * np.array([-.3, 0, .35])); st = ndimage.gaussian_filter(st, (.6, .6, 0)) * 2.2
    a += al[..., None] * np.stack([ndimage.map_coordinates(st[..., i], [np.arccos(np.clip(d_[..., 1], -1, 1)) / np.pi * 2047, (np.arctan2(d_[..., 2], d_[..., 0]) / (2 * np.pi) + .5) * 4095], order=1) for i in range(3)], 2)
    return a
def galaxy(W):   # seen from straight above, Blender tilts it. A bar in the middle and arms, like ours
    H = W; y, x = np.mgrid[0:H, 0:W].astype(np.float32); x = (x / W - .5) * 2; y = (y / H - .5) * 2; r = np.hypot(x, y) + 1e-6; an = np.arctan2(y, x); n1, n2, n3 = fbm(H, W, 5, 8, 1), fbm(H, W, 9, 8, 2), fbm(H, W, 24, 6, 4); th = an - np.log(r / .16) / np.tan(.235) * 1. + .16 * n1
    arm = lambda ph, w: np.exp(-(1 - np.cos(2 * (th - ph))) / w); A = arm(0, .34) + .55 * arm(1.45, .28); rr = r * (1 + .10 * n1); env = np.exp(-rr / .25) * np.clip((r - .10) / .12, 0, 1) * np.clip((.95 - rr) / .45, 0, 1); dust = np.clip(arm(.42, .11) * (.8 + .5 * n2), 0, 1.6) * np.clip((r - .10) / .1, 0, 1)
    bx, by = x * np.cos(.5) + y * np.sin(.5), -x * np.sin(.5) + y * np.cos(.5); core = 2.4 * np.exp(-np.hypot(bx / .15, by / .075) ** 1.1) + .55 * np.exp(-r / .13); A = A * (1 + 1.6 * r); g = env * (.10 + 2.6 * A * np.clip(.72 + .55 * n2, .02, 3)); col = np.stack([core * 1.0, core * .74, core * .44], 2); col += g[..., None] * np.array([.62, .74, 1.12]) * 1.5 + (env * .55 * np.exp(-r / .25))[..., None] * np.array([.9, .72, .55])
    col *= np.exp(-1.5 * dust[..., None] * np.array([.75, 1., 1.3]) * np.clip(r / .2, 0, 1)[..., None]); hot = np.clip(n3 - 1.9, 0, 2) * env * A * 5; col += hot[..., None] * np.array([1.3, .32, .62])
    s = np.zeros((H, W, 3), np.float32); m = 60000 * W // 2048; q = rng.random((m * 3, 3)); yy, xx = (q[:, 0] * H).astype(int), (q[:, 1] * W).astype(int); k = q[:, 2] < np.clip(env * (.3 + A) * 1.5, 0, 1)[yy, xx]; yy, xx = yy[k], xx[k]; s[yy, xx] = (rng.random(len(yy)) ** 5 * 6 + .25)[:, None] * np.array([.85, .92, 1.1]); return np.clip(col + ndimage.gaussian_filter(s, (.7, .7, 0)), 0, None) * np.clip((1 - r) / .12, 0, 1)[..., None]
if __name__ == "__main__":
    a = dict(hole=hole, galaxy=galaxy)[sys.argv[1]](int(sys.argv[3])); np.save(sys.argv[2].replace(".png", ".npy"), a.astype(np.float16)); Image.fromarray((np.clip(1 - np.exp(-1.3 * a), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(sys.argv[2])
