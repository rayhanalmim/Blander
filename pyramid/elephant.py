"""An elephant of the army: our own shape, with a red cloth and gold. Looks to -y, about 3 m high at s = 1."""
from giza import *; from clay import *; import clay
from cat import cord, colour
from halls import shape
def body_f(up):   # up: 0 trunk hangs .. 1 trunk high (surprised)
    def g(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(p, (0, .55, 1.85), (.86, 1.35, .92)); d = sm(d, egg(p, (0, -.35, 1.80), (.74, .70, .80)), .35); d = sm(d, egg(p, (0, -1.32, 2.28), (.52, .55, .60)), .30); d = sm(d, egg(x, (.20, -1.32, 2.68), (.26, .32, .24)), .15); d = sm(d, egg(p, (0, -1.55, 1.85), (.30, .32, .28)), .15)
        for y, k in ((-.45, .0), (1.25, .06)): d = sm(d, way(x, [(.42, y, 1.55), (.44, y + k, .85), (.44, y, .10)], (.36, .25, .24), .10), .18); d = cut(d, egg(p, (0, y, -.10), (2., .9, .10)), .02)
        T = [(0, -1.75, 2.15), (0, -2.05, 1.75), (0, -2.15, 1.20), (0, -2.10, .65), (0, -2.30, .38)] if up < .5 else [(0, -1.75, 2.15), (0, -2.12, 2.05), (0, -2.40, 2.40), (0, -2.42, 2.90), (0, -2.65, 3.15)]; d = sm(d, way(p, T, (.27, .21, .165, .125, .105), .08), .12); return sm(d, way(p, [(0, 1.85, 2.15), (0, 2.02, 1.6), (0, 2.0, 1.05)], (.07, .045, .05), .04), .08)
    return g
def m_hide():
    def f(): n = N("hide"); p = n.obj(); a = n("TexNoise", Vector=n.scale(p, 1.6), Scale=1., Detail=8., Roughness=.7).outputs[0]; v = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n.scale(p, (22, 22, 38)), Scale=1.).outputs["Distance"]; w = n("TexWave", {"bands_direction": "Z"}, Vector=p, Scale=3.2, Distortion=3., Detail=3.).outputs[1]; return n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(a, .3, .7), lin("#5a5350"), lin("#9b8c80")), Roughness=.82, Normal=n("Bump", Strength=.55, Distance=.02, Height=n.math("ADD", n.math("MULTIPLY", n.rng(v, 0, .12), .6), n.math("MULTIPLY", w, .5)))))
    return once("hide", f)
def make(up=0):
    P, F = clay.skin(body_f(up), (-1.1, -2.85, -.02), (1.1, 2.25, 3.4), 120); mesh("ele", P, F=F, mat=m_hide(), smooth=True); iv = plain_("#f0e4c8", .3, 0., .5); gd = m_gold(.2)
    for s in (-1, 1):
        n, m = 18, 22; Q = []   # ear: a big soft leaf
        for i in range(n):
            u = i / (n - 1)
            for j in range(m): v = j / (m - 1); h = .95 * math.sin(math.pi * min(1, .12 + .85 * v)) ** .6 * u; Q.append((s * (.42 + h * .92), -1.12 + h * .50 + .05 * math.sin(v * 13) * u, 2.72 - 1.25 * v * (.35 + .65 * u) + .10 * u))
        o = mesh("eear", Q, F=[(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], mat=m_hide(), smooth=True); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .045; cord([(s * .24, -1.70, 1.86), (s * .33, -2.05, 1.62), (s * .37, -2.40, 1.62), (s * .35, -2.66, 1.80)], .085, iv, "tusk", 12); [cyl((s * .335, -2.07 - .1 * q, 1.62), (s * .345, -2.12 - .1 * q, 1.615), .092, gd, seg=16) for q in (0, 1)]; ball("eeye", (s * .445, -1.62, 2.40), .068, plain_("#1a0d06", .05, 0., 1.), 20); ball("ering", (s * .425, -1.60, 2.40), .085, plain_("#f4efe4", .3), 20); [ball("toe", (s * .44 + .13 * a, y - .20, .09), .065, iv, 12) for y in (-.45, 1.25) for a in (-1, 0, 1)]
    n, m = 15, 40; B_ = body_f(up); Q, U = [], []   # the cloth lies on the back
    for i in range(n):
        for j in range(m):
            y = -.25 + 1.75 * i / (n - 1); a = (j / (m - 1) * 2 - 1) * 1.75; c = np.array([0, y, 1.9]); d = np.array([math.sin(a), 0, math.cos(a)]); r = 2.
            for _ in range(24): r -= float(B_((c + d * r)[None].astype(np.float32))[0]) * .8
            Q.append(tuple(c + d * (r + .035))); U.append((i / (n - 1) * 3, j / (m - 1) * 5))
    o = mesh("ecloth", Q, F=[(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], uv=U, mat=once("ecl", lambda: (lambda n_: n_.end((lambda i: n_("BsdfPrincipled", Base_Color=n_.mix(i, lin("#9c1f22"), lin("#e2a431")), Metallic=i, Roughness=.55, Sheen_Weight=.4))(n_("TexImage", {"image": img(glyphs(2, 2, 12, cols=4), True), "extension": "REPEAT"}, Vector=n_("UVMap", {"uv_map": "u"}).outputs[0]).outputs[0])))(N("ecl"))), smooth=True); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .03; [cord([Q[i * m + j] for j in range(m)], .045, gd, "hem") for i in (0, n - 1)]; [cord([Q[i * m + j] for i in range(n)], .045, gd, "hem") for j in (0, m - 1)]
    b = ball("ecap", (0, 0, 0), 1., m_gold(.16), 32); b.matrix_world = Matrix.Translation((0, -1.62, 2.60)) @ Matrix.Rotation(.6, 4, "X") @ Matrix.Diagonal((.26, .10, .26, 1)); ball("egem", (0, -1.74, 2.64), .08, plain_("#127e86", .1, 0., 1.), 20)
def elephant(at, rz=0., s=1., up=0, M=None): o = copy(shape(f"elephant{int(up > .5)}", lambda: make(up)), at, rz, s, "elephant"); o.matrix_world = M or o.matrix_world; return o
