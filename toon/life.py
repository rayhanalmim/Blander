"""The same life as in toon/move.js for people made in Blender: where the eyes look, when they blink, how the head follows. t in seconds, s: a number for the person."""
import math
S_ = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1., max(0., x))); mix = lambda a, b, k: a + (b - a) * k
def hs(i, s): v = math.sin(i * 127.1 + s * 311.7 + 17.3) * 43758.5453; return v - math.floor(v)
def target(i, s): return (0., 0.) if hs(i, s) < .42 else ((hs(i, s + 1) * 2 - 1) * .95, (hs(i, s + 2) * 2 - 1) * .55 - .08)
CELL, BC = 1.35, 3.1
def when(i, s): return (i + .12 + .70 * hs(i, s + 3)) * CELL
def eyes(t, s=1, slow=.055):
    i = math.floor(t / CELL); i -= t < when(i, s); a, b = target(i - 1, s), target(i, s); k = S_((t - when(i, s)) / slow); j = math.floor(t * 2.3 + s); return [mix(a[n], b[n], k) + .05 * (hs(j, s + 5 + n) * 2 - 1) for n in (0, 1)]
def shut(d): return 1. if d < 0 or d > .24 else 1 - S_(d / .075) if d < .075 else 0. if d < .11 else S_((d - .11) / .13)
def lid(t, s=1):   # 1 open, 0 closed
    k = 1.
    for i in (math.floor(t / BC) - 1, math.floor(t / BC)):
        a = (i + .1 + .8 * hs(i, s + 9)) * BC; k = min(k, shut(t - a), shut(t - a - .30) if hs(i, s + 10) < .22 else 1.)
    return k
def head(t, s=1): e = [eyes(t - .10 - q * .12, s, .30) for q in range(3)]; return [sum(x[n] for x in e) / 3 for n in (0, 1)]
def num(id): return sum(map(ord, id)) % 97 + 1   # a number for a name
# ---- the same walk and run as in toon/move.js (his legs are .805 long there). ph: 0..1 = both legs once
H_, HEEL, BALL, LEG = .082, -.075, .080, .805
def over(zp, a): c, s = math.cos(a), math.sin(a); return H_ * c + zp * s, H_ * s - zp * c
def footat(p, g):   # forward, height of the ankle, how far the heel is up (radians)
    D, L = g["D"], g["L"]
    def st(q):
        z0 = g["front"] - L * q; hit = -g["hit"] * (1 - S_(q / (D * .22))); up = g["off"] * S_((q - D * .5) / (D * .5)) ** 1.25
        if hit < -.0005: y, z = over(HEEL, hit); return z0 + HEEL + z, y, hit
        y, z = over(BALL, up); return z0 + BALL + z, y, up
    if p <= D: return st(p)
    u = (p - D) / (1 - D); a, b, e, W = st(D), st(0.), 1e-3, 1 - D; va, vb = (a[0] - st(D - e)[0]) / e * W, (st(e)[0] - b[0]) / e * W; z = (2 * u ** 3 - 3 * u * u + 1) * a[0] + (u ** 3 - 2 * u * u + u) * va + (3 * u * u - 2 * u ** 3) * b[0] + (u ** 3 - u * u) * vb
    pi_ = mix(a[2], a[2] + g["kick"], S_(u / .30)) if u < .30 else mix(a[2] + g["kick"], b[2], S_((u - .30) / .62)); y = mix(a[1], b[1], S_(u)) + g["high"] * max(0., math.sin(math.pi * u ** g["early"])) ** 1.2; toe = a[2] * (1 - S_(u / .35))
    return z, max(y, .026 * max(0., math.sin(math.pi * u)) ** .6 + max(over(BALL, pi_)[0], over(HEEL, pi_)[0], over(.150, pi_)[0] - .07 * math.sin(toe))), pi_
WALK = lambda k: (lambda L, a: dict(L=L, D=.62, front=L * .62 * .47, off=.62 * a, hit=.34 * a, high=.05 * a, early=.8, kick=.14, tall=.872, bob=.013 * a, top=.31, hip=.11 * a, tilt=.03 * a, sway=.02, arm=a))(1.12 * k ** .62, min(1.15, max(.3, .25 + .75 * k)))
RUN = lambda k: (lambda L: dict(L=L, D=.27, front=L * .27 * .40, off=.85, hit=.10, high=.205, early=.62, kick=.75, tall=.845, bob=-.034, top=.135, hip=.20, tilt=.045, sway=.01, arm=1.))(2.55 * (k / 1.55) ** .6)
def gait(ph, g):   # right foot, left foot (forward, up, pitch), hips: height, to his left, turn, tilt; arm: 1 = the left arm is in front
    T = 2 * math.pi; f = [footat((ph + o) % 1., g) for o in (0., .5)]; py = g["tall"] + g["bob"] * math.cos(2 * T * (ph - g["top"])); py = min([py] + [y + math.sqrt(max(.1, .797 ** 2 - z * z)) + .02 for z, y, _ in f]); q = math.sin(T * (ph - g["D"] / 2 + .25))
    return dict(R=f[0], L=f[1], hips=py, sway=-g["sway"] * q, turn=g["hip"] * math.cos(T * (ph - .02)), tilt=-g["tilt"] * q, arm=math.cos(T * (ph - .03)) * g["arm"])
def knee(dz, dy, a=.405, b=.400):   # a leg from the hip to the ankle: directions of the upper and the lower part (forward, up)
    L = min(math.hypot(dz, dy), (a + b) * .996); n = math.hypot(dz, dy); ux, uy = dz / n, dy / n; x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0., a * a - x * x)); px, py = -uy, ux   # the knee goes to the front
    kx, ky = ux * x + px * h, uy * x + py * h; return (kx, ky), (ux * L - kx, uy * L - ky)
