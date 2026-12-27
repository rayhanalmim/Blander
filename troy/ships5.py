"""Ships of film 5, our own shapes: the ships of the Greeks (25 m), and the great ship MEDIUM, as big as the giant."""
from giants5 import *
SAILS = [("#e8705a", "#fbeee0"), ("#e9a62c", "#fbf1da"), ("#2f8f98", "#f8efdc"), ("#f4ead2", "#e6d2a6"), ("#7a5aa8", "#f6ecd8")]
def hullpt(u, v, L, B_, D):   # u: 0 stern .. 1 bow, v: 0 keel .. 1 rail (left side). It swims to -y
    w = B_ * (math.sin(math.pi * min(1, max(0, .06 + .90 * u))) ** .55) * (.18 + .82 * v ** .55); sheer = D * (1 + 1.1 * max(0, (.16 - u) / .16) ** 1.8 + .75 * max(0, (u - .84) / .16) ** 1.8); keel = D * .55 * max(0, (.10 - u) / .10) ** 2 + D * .30 * max(0, (u - .92) / .08) ** 2; return A((w, L / 2 - L * u, keel + (sheer - keel) * v))
def m_hull(c1, c2):   # boards in lines, painted bands
    def f(): n = N("hull5"); u, v, _ = n.xyz(uvc(n)); b = n.math("PINGPONG", n.math("MULTIPLY", v, 9.), 1.); g = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", u, .8), Y=n.math("MULTIPLY", v, 40.)).outputs[0], Scale=1., Detail=8., Roughness=.7).outputs[0]; w = n.mix(g, lin("#5e3b20"), lin("#b98450")); band = n.math("MULTIPLY", n.math("GREATER_THAN", v, .70), n.math("LESS_THAN", v, .92)); c = n.mix(band, w, n.mix(n.math("MULTIPLY", g, .4), lin(c1), n.scale(lin(c1)[:3], .5))); c = n.mix(n.math("GREATER_THAN", v, .94), c, lin(c2)); c = n.mix(n.math("LESS_THAN", v, .30), c, lin("#221a16")); return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=.55, Coat_Weight=.15, Normal=n("Bump", Strength=.7, Distance=.05, Height=n.math("ADD", n.rng(b, 0., .16), n.math("MULTIPLY", g, .3)))), .5)
    return once(("hull5", c1, c2), f)
def sail5(w, h, mat, belly=.22, z0=3., y=0., seed=0, n=22):   # a square sail full of wind (wind goes to -y), with ropes sewn on it
    P, U = [], []
    for j in range(n):
        v = j / (n - 1)
        for i in range(n): u = i / (n - 1); s = math.sin(math.pi * u) ** .8 * math.sin(math.pi * (.12 + .82 * v)) ** .9; P.append(((u - .5) * w * (1 - .06 * math.sin(math.pi * v)), y - belly * w * s, z0 + h * (1 - v) + .05 * h * math.sin(math.pi * u) * v)); U.append((u * w, v))
    mesh("sail5", P, F=[(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], mat=mat, uv=U, smooth=True)
def ship5(i=0, L=25., name=None, sail=True, oars=True):   # name: letters on the bow
    B_, D = L * .085, L * .105; c1, c2 = (("#2a5698", "#e8b048"), ("#b8482e", "#e8b048"), ("#1f7f86", "#f0e4c8"), ("#4a3a78", "#e8b048"))[i % 4]; mh = m_hull(c1, c2); nu, nv = 60, 14; w_ = wood5("#8a5f38"); gd = m_bronze5("#e2a640", .25, .7); q = L / 25
    for s_ in (-1, 1): P = [tuple(hullpt(u, v, L, B_, D) * (s_, 1, 1)) for u in np.linspace(0, 1, nu) for v in np.linspace(0, 1, nv)]; mesh("hull5", P, F=[((a * nv + b, a * nv + b + 1, (a + 1) * nv + b + 1, (a + 1) * nv + b) if s_ < 0 else (a * nv + b, (a + 1) * nv + b, (a + 1) * nv + b + 1, a * nv + b + 1)) for a in range(nu - 1) for b in range(nv - 1)], mat=mh, uv=[(u * L, v) for u in np.linspace(0, 1, nu) for v in np.linspace(0, 1, nv)], smooth=True, sharp=60); tube([tuple(hullpt(u, 1., L, B_, D) * (s_, 1, 1)) for u in np.linspace(0, 1, 50)], .10 * q, gd, 8, "rail")
    dk = [hullpt(u, .72, L, B_, D) for u in np.linspace(.04, .95, 30)]; mesh("deck5", [tuple(p * (s_, 1, 0) + (0, 0, D * .72)) for p in dk for s_ in (-.96, .96)], F=[(a * 2, a * 2 + 1, a * 2 + 3, a * 2 + 2) for a in range(29)], mat=wood5("#c09058", .5), smooth=False)
    t = hullpt(0, 1, L, B_, D); tube(cv([tuple(t * (0, 1, 1) + (0, -.6 * q, -.4 * q)), tuple(t * (0, 1, 1) + (0, .5 * q, 1.2 * q)), tuple(t * (0, 1, 1) + (0, -.1 * q, 2.7 * q)), tuple(t * (0, 1, 1) + (0, -1.5 * q, 3.0 * q))], 18), np.linspace(.34, .10, 18) * q, gd, 10, "tailh"); [tube(cv([tuple(t * (0, 1, 1) + (0, .3 * q, (1. + .5 * k) * q)), tuple(t * (0, 1, 1) + (0, 1.0 * q, (1.7 + .55 * k) * q)), tuple(t * (0, 1, 1) + (0, .7 * q, (2.5 + .55 * k) * q))], 10), np.linspace(.11, .03, 10) * q, gd, 7, "fan") for k in range(3)]
    b = hullpt(1, 1, L, B_, D); tube(cv([tuple(b * (0, 1, 1) + (0, .8 * q, -.6 * q)), tuple(b * (0, 1, 1) + (0, -.4 * q, .9 * q)), tuple(b * (0, 1, 1) + (0, .1 * q, 1.9 * q)), tuple(b * (0, 1, 1) + (0, .8 * q, 1.6 * q))], 18), np.linspace(.30, .12, 18) * q, gd, 10, "bowh")
    for s_ in (-1, 1):   # painted eyes at the bow
        p = hullpt(.885, .62, L, B_, D) * (s_, 1, 1); a = hullpt(.90, .62, L, B_, D) * (s_, 1, 1) - hullpt(.87, .62, L, B_, D) * (s_, 1, 1); rz = math.atan2(a[1], a[0]); Mx = Matrix.Translation(tuple(p)) @ Matrix.Rotation(rz, 4, "Z")
        for r, c, o in ((.62, "#f6ecd8", .0), (.36, "#1f8f98", .05), (.18, "#14100d", .09)): e = ball("shipeye", (0, 0, 0), 1., plain_(c, .4, 0., .4), 20); e.matrix_world = Mx @ Matrix.Diagonal((r * q * 1.25, (.10 + o) * q, r * q * .72, 1))
        if oars: [tube([tuple(hullpt(u, .80, L, B_, D) * (s_, 1, 1)), tuple(hullpt(u, .80, L, B_, D) * (s_, 1, 1) + A((s_ * 3.4, .5, -D * .78)) * (q, q, 1))], [.055 * q, .055 * q], w_, 6, "oar") for u in np.linspace(.20, .78, 15)]; [(lambda s: setattr(s, "matrix_world", Matrix.Translation(tuple(hullpt(u, 1.02, L, B_, D) * (s_, 1, 1) + (s_ * .06, 0, 0))) @ Matrix.Diagonal((.10 * q, .46 * q, .46 * q, 1))))(ball("shs", (0, 0, 0), 1., (gd, plain_(c1, .5))[k % 2], 18)) for k, u in enumerate(np.linspace(.23, .75, 11))]
    H = L * .52; tube([(0, 0, .5 * q), (0, 0, H)], np.array([.26, .17]) * q, w_, 12, "mast"); W_ = L * .50; yz = H * .90; tube([(-W_ / 2 * 1.06, -.15 * q, yz), (0, -.2 * q, yz + .1 * q), (W_ / 2 * 1.06, -.15 * q, yz)], .13 * q, w_, 10, "yard"); [tube([(0, 0, H * .97), p], .035 * q, rope5(), 5, "stay") for p in (tuple(t * (0, 1, 1)), tuple(b * (0, 1, 1)), (B_ * .9, 1.5 * q, D), (-B_ * .9, 1.5 * q, D))]; ball("mb", (0, 0, H + .1), .28 * q, gd, 14)
    if sail: sail5(W_, yz - D - 1.5 * q, m_awn(*SAILS[i % 5], w=L * .048), .20, D + 1.5 * q, -.25 * q, i)
    if name:
        from world import letters
        for s_ in (-1, 1): p = hullpt(.70, .80, L, B_, D) * (s_, 1, 1); letters(name, (float(p[0]) + s_ * .10 * q, float(p[1]), float(p[2]) - .5 * q), 1.5 * q, .08 * q, plain_("#fbf3e0", .4), s_ * 90)
def fleet(n=300, seed=3, at=(0, -620), w=900, d=420, t=0., rz=0., spread=8., s=1.):   # many ships on the sea
    rg = rgf(seed); P = []
    for _ in range(n * 6):
        if len(P) >= n: break
        x, y = at[0] + rg.uniform(-w / 2, w / 2), at[1] - d * rg.random() ** .8
        if all(abs(x - a) > 15 or abs(y - b) > 34 for a, b in P): P.append((x, y))
    for j, (x, y) in enumerate(P): i = j % 5; o = copy(shape(f"ship5_{i}", lambda i=i: ship5(i)), (x, y, -1.0 + .30 * math.sin(t * 1.1 + j * 1.7)), rz + rg.uniform(-spread, spread), s * rg.uniform(.85, 1.1), "ship5"); o.matrix_world = o.matrix_world @ Matrix.Rotation(.035 * math.sin(t * .9 + j), 4, "Y") @ Matrix.Rotation(.025 * math.sin(t * .8 + j * 2), 4, "X")
    return P
