"""Clay for film 4: soft shapes made of numbers (balls, limbs) that melt together, and a skin around them. All our own."""
import numpy as np
A = lambda v: np.asarray(v, np.float32)
def sm(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25   # two shapes melt together
def cut(a, b, k): return -sm(-a, b, k)   # b is taken out of a
def rotm(rx=0., ry=0., rz=0.):   # degrees
    x, y, z = np.radians((rx, ry, rz)); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z); return A([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ A([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ A([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def egg(p, c, r, R=None):   # a ball with three sizes
    q = p - A(c); q = q @ A(R) if R is not None else q; r = A(r); a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / (r * r), axis=-1); return a * (a - 1) / (b + 1e-9)
def limb(p, a, b, r1, r2=None):   # from a to b, thick r1 to r2
    a, b = A(a), A(b); d = b - a; t = np.clip(((p - a) @ d) / (d @ d + 1e-12), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (r1 + ((r2 if r2 is not None else r1) - r1) * t)
def way(p, L, R, k):   # a chain of limbs
    d = None
    for (a, b), (r, s) in zip(zip(L, L[1:]), zip(R, R[1:])): e = limb(p, a, b, r, s); d = e if d is None else sm(d, e, k)
    return d
def skin(f, lo, hi, n=110):   # the skin of a shape: points and four-cornered faces. n: steps on the longest side
    lo, hi = A(lo), A(hi); h = float((hi - lo).max()) / n; m = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[i] + h * np.arange(m[i], dtype=np.float32) for i in range(3)]; D = np.concatenate([f(np.stack(np.meshgrid(ax[0][i:i + 24], ax[1], ax[2], indexing="ij"), -1)) for i in range(0, m[0], 24)], 0).astype(np.float32)
    s = D < 0; c = [D[i:m[0] - 1 + i, j:m[1] - 1 + j, k:m[2] - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]; q = np.stack([x < 0 for x in c]); act = q.any(0) & ~q.all(0); idx = np.full(act.shape, -1, np.int64); I = np.argwhere(act); idx[act] = np.arange(len(I)); v = np.stack([x[act] for x in c], 1); C = A([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]); P = np.zeros((len(I), 3), np.float32); W = np.zeros(len(I), np.float32)
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(C[a] - C[b]).sum() == 1: x = (v[:, a] < 0) != (v[:, b] < 0); t = np.where(x, v[:, a] / np.where(x, v[:, a] - v[:, b], 1), 0); P += np.where(x[:, None], C[a] + (C[b] - C[a]) * t[:, None], 0); W += x
    P = (P / W[:, None] + I) * h + lo; F = []
    for d in range(3):
        e, g = (d + 1) % 3, (d + 2) % 3; a = np.moveaxis(s, (d, e, g), (0, 1, 2)); jd = np.moveaxis(idx, (d, e, g), (0, 1, 2)); x = a[:-1, 1:-1, 1:-1] != a[1:, 1:-1, 1:-1]; J = np.argwhere(x); up = a[:-1, 1:-1, 1:-1][x]; i, j, k = J.T; fc = np.stack([jd[i, j, k], jd[i, j + 1, k], jd[i, j + 1, k + 1], jd[i, j, k + 1]], 1); F.append(np.where(up[:, None], fc, fc[:, ::-1]))
    return P, np.concatenate(F)
def grad(f, P, e=1e-3): g = np.stack([f(P + A(v) * e) - f(P - A(v) * e) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1); return g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9)
def tris(F): return np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
