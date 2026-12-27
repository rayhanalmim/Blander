"""The wild land around the base: red table mountains and rock needles in layers, a crag over the way out, gravel, dry grass, tyre tracks, sandbags, and evening clouds. All made here."""
from stage import *; from stage import _m
from halls import shape
A = np.array; SS = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
def m_rock(name="redrock", k=1., cols=("#a4573a", "#d79a6c", "#7a3b2c", "#e6c09a")):   # sandstone in level layers, with dark stains that run down. k: how fine
    def f():
        n = N(name); p = n.pos(); x, y, z = n.xyz(p); no = n("TexNoise", Vector=n.scale(p, .07 * k), Scale=1., Detail=9., Roughness=.62).outputs[0]; fi = n("TexNoise", Vector=n.scale(p, .9 * k), Scale=1., Detail=8., Roughness=.68).outputs[0]; zz = n.math("ADD", n.math("MULTIPLY", z, .16 * k), n.math("MULTIPLY", no, 1.1)); L = n("TexNoise", {"noise_dimensions": "1D"}, W=zz, Scale=1.6, Detail=6., Roughness=.72).outputs[0]
        c = n.mix(n.rng(L, .38, .62), lin(cols[0]), lin(cols[1])); c = n.mix(n.rng(L, .60, .68, 0, .75), c, lin(cols[3])); c = n.mix(n.rng(L, .40, .33, 0, .7), c, lin(cols[2])); st_ = n("TexNoise", Vector=n.scale(p, (.35 * k, .35 * k, .022 * k)), Scale=1., Detail=7., Roughness=.7).outputs[0]; up = n.xyz(n("NewGeometry").outputs["Normal"])[2]; wall = n.math("SUBTRACT", 1., n.rng(up, .25, .6)); c = n.mix(n.math("MULTIPLY", n.rng(st_, .50, .68, 0, .62), wall), c, lin("#4a2620")); c = n.mix(n.rng(fi, .5, .8, 0, .35), c, lin("#5d3024")); c = n.mix(n.math("MULTIPLY", n.rng(up, .55, .85), .8), c, lin("#cf9566"))
        cr = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n("VectorMath", {"operation": "ADD"}, i0=n.scale(p, (.34 * k, .34 * k, .11 * k)), i1=n.scale(n("TexNoise", Vector=n.scale(p, .3 * k), Scale=1., Detail=5.).outputs[1], .9)), Scale=1.).outputs[0]; cr = n.math("MULTIPLY", n.rng(cr, .0, .05), 1.); c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1., cr), .45), c, lin("#3d1f1a")); hh = n.math("ADD", n.math("ADD", n.math("MULTIPLY", L, 2.2), n.math("MULTIPLY", fi, 1.3)), n.math("MULTIPLY", cr, .7)); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.93, Normal=n("Bump", Strength=.9, Distance=.35 / k, Height=hh)))
    return once(name, f)
def rockform(seed, rx, ry, h, prof, na=300, rough=1., mat=None):   # a body of rock from an outline that changes with the height
    rg = np.random.default_rng(700 + seed); a = np.linspace(0, TAU, na, endpoint=False); K = [(k, rg.uniform(0, TAU), rg.uniform(-1, 1), .34 * rough * k ** -.82) for k in (2, 3, 4, 5, 7, 9, 12, 16, 21, 29, 40, 57, 83)]; P = []
    for j, (r, z, fl) in enumerate(prof):
        w = sum(b * np.sin(a * k + s + v * z * 1.2) for k, s, v, b in K); rib = sum(.05 * rough * np.abs(np.sin(a * k / 2 + s)) for k, s in ((18, rg.uniform(0, 6) * 0 + seed), (31, seed * 2.), (52, seed * 3.))); q = r * (1 + .55 * w * min(1, .25 + r)) - fl * rib * r + .012 * rough * rg.normal(0, 1, na) * (r > .05); zz = z * h * (1 + (.05 * np.sin(a * 2 + seed) + .035 * np.sin(a * 5 + seed * 2)) * (z > .7)) + .010 * h * rough * rg.normal(0, 1, na) * (z > .02); P.append(np.stack([q * rx * np.cos(a), q * ry * np.sin(a), zz], 1))
    m = len(prof); P = np.concatenate(P); F = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(m - 1) for i in range(na)]; return mesh("rock", P, F=F, mat=mat or m_rock(), smooth=True, sharp=38)
def layers(kind, rg):   # outline: [radius, height, how deep the ribs are]
    L = [(1.75, -.10, 0), (1.62, 0, 0), (1.45, .07, .1), (1.28, .16, .2), (1.14, .26, .4)]
    if kind == "mesa": z = .30; r = 1.04; n = 5; top = .74
    elif kind == "needle": L = [(2.3, -.08, 0), (1.9, 0, 0), (1.45, .09, .2), (1.12, .18, .5)]; z = .20; r = 1.; n = 7; top = .46
    else: L = [(1.35, -.12, 0), (1.25, 0, .3), (1.15, .10, .6)]; z = .12; r = 1.08; n = 5; top = .62
    hs = np.cumsum(rg.uniform(.6, 1.4, n)); hs = z + (1 - z) * hs / hs[-1]; rs = np.linspace(r, top, n + 1) + np.r_[0, rg.uniform(-.03, .03, n)]; z0 = z
    for i in range(n): L += [(rs[i], z0 + .01, .9), (rs[i] * .985, z0 + (hs[i] - z0) * .33, 1.), (rs[i] * .975, z0 + (hs[i] - z0) * .66, 1.), (rs[i] * .965, hs[i] - .012, .9), (rs[i] * .93, hs[i], .7)]; z0 = hs[i]
    return L + [(top * .7, 1.0, .1), (top * .35, 1.01, 0), (.01, 1.01, 0)]
def butte(i, kind, rx, ry, h, k=.35, na=300): return shape(f"butte{kind}{i}", lambda: rockform(i, rx, ry, h, layers(kind, np.random.default_rng(40 + i)), na, 1. if kind != "crag" else 1.25, m_rock("redrock" + ("n" if kind == "crag" else ""), 1.6 if kind == "crag" else k)))
def mountains(gz):   # in layers: near ones left and right, lower ones behind the city, needles between them
    M = [butte(i, "mesa", rx, ry, h) for i, (rx, ry, h) in enumerate(((70, 48, 62), (54, 60, 78), (95, 50, 54), (44, 40, 70)))]; T = [butte(10 + i, "needle", rx, ry, h) for i, (rx, ry, h) in enumerate(((11, 9, 62), (16, 12, 74), (8, 9, 50)))]
    for i, (x, y, s, rz) in enumerate(((-235, 330, .62, 20), (-330, 520, .95, 70), (-470, 420, 1.2, 130), (250, 300, .55, 200), (345, 470, .92, 250), (480, 620, 1.35, 300), (-520, 900, 1.8, 10), (560, 1000, 2.0, 95), (-260, 1330, 2.0, 40), (150, 1480, 2.4, 170), (420, 1420, 2.2, 260), (-640, 1350, 2.6, 0), (800, 1500, 3.0, 50),
        (-190, -260, .62, 30), (-330, -330, 1.0, 110), (-90, -420, .85, 200), (70, -330, .60, 260), (190, -280, .72, 320), (330, -360, 1.1, 40), (20, -620, 1.5, 90), (-260, -700, 1.9, 150), (260, -680, 1.7, 10), (-600, -250, 1.6, 60), (560, -160, 1.4, 220))): copy(M[i % 4], (x, y, float(gz(x, y)) - 5 * s), rz, s, name="butte").visible_shadow = y > 0
    for i, (x, y, s, rz) in enumerate(((-165, 262, .52, 0), (-182, 288, .36, 80), (190, 250, .46, 40), (-400, 640, 1.2, 20), (420, 520, 1.0, 100), (-120, -215, .50, 60), (128, -230, .55, 200), (-10, -400, .9, 10), (-420, -420, 1.3, 30), (300, 700, 1.1, 0), (690, 900, 1.8, 70))): copy(T[i % 3], (x, y, float(gz(x, y)) - 3 * s), rz, s, name="butte").visible_shadow = y > 0   # the low sun stands behind the ones at the back: their shadow would cover everything
def crags(X=15., Y=-27.):   # the hill of the bunker is living rock
    C = [butte(20 + i, "crag", rx, ry, h, na=360) for i, (rx, ry, h) in enumerate(((9.5, 8, 15), (8, 9.5, 12), (15, 9, 13.5), (4.2, 3.6, 5.2), (2.6, 3.4, 3.2)))]
    for i, x, y, z, rz, s in ((0, X - 17.5, Y - 7.5, -.8, 10, 1.), (1, X + 17.5, Y - 7.5, -.8, 40, 1.05), (2, X - 1, Y - 17.5, 7.6, 0, 1.), (0, X - 24, Y - 20, -.8, 200, 1.35), (1, X + 25, Y - 21, -.8, 150, 1.45), (3, X + 9.8, Y - 5.4, 5.6, 30, 2.1), (3, X - 9.8, Y - 5.4, 5.4, 210, 2.1), (3, X - 11.6, Y + 1.2, -.5, 70, 1.), (3, X + 12.0, Y + .6, -.5, 250, .9), (4, X - 9.6, Y + 4.6, -.3, 20, .8), (4, X + 10.2, Y + 4.4, -.3, 120, .7), (4, X - 15.5, Y + 5.2, -.3, 200, 1.), (4, X + 17, Y + 6., -.3, 310, 1.1), (3, X - 22, Y + 3.5, -.6, 160, 1.2), (3, X + 24, Y + 2., -.6, 20, 1.3)): copy(C[i], (x, y, z), rz, s, name="crag").visible_shadow = i > 2
def tuft(i):   # dry grass
    rg = np.random.default_rng(300 + i); P, F = [], []; m = once("dryg3", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(n.obj(), 6.), Scale=1., Detail=3.).outputs[0], lin("#7d6a3c"), lin("#d9bf80")), Roughness=.8)))(N("dryg3")))
    for _ in range(170):
        a = rg.uniform(0, TAU); r = .16 * math.sqrt(rg.random()); h = rg.uniform(.22, .62); o = rg.uniform(.15, .75); w = .006; b = len(P); L = [(r * math.cos(a) + o * h * math.cos(a) * u ** 1.6, r * math.sin(a) + o * h * math.sin(a) * u ** 1.6, h * (u - .30 * u * u * o)) for u in (0, .35, .7, 1.)]; t_ = (-math.sin(a) * w, math.cos(a) * w); P += [q for j, c in enumerate(L) for q in ((c[0] - t_[0] * (1 - j * .3), c[1] - t_[1] * (1 - j * .3), c[2]), (c[0] + t_[0] * (1 - j * .3), c[1] + t_[1] * (1 - j * .3), c[2]))]; F += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(3)]
    mesh("tuft", P, F=F, mat=m, smooth=False)
BOX8 = A([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float); BOXF = A([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def pebbles(x, y, r, gz, rg, name="pebbles"):   # many small broken stones in one shape
    n = len(x); V_ = BOX8[None] * (r[:, None, None] * rg.uniform(.5, 1.2, (n, 1, 3))) * rg.uniform(.65, 1.15, (n, 8, 3)); a = rg.uniform(0, TAU, n); c, s = np.cos(a)[:, None], np.sin(a)[:, None]; V_ = np.stack([V_[..., 0] * c - V_[..., 1] * s, V_[..., 0] * s + V_[..., 1] * c, V_[..., 2] * .75], -1); V_ += np.stack([x, y, gz(x, y) + r * .22], 1)[:, None]; return mesh(name, V_.reshape(-1, 3), F=(BOXF[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 4), mat=m_rock("pebr", 6.), smooth=False)
def track(gz):   # the wheels of many cars came this way: from the gate to the bunker, and to the hangars
    def f():
        n = N("track"); u = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(u); no = n("TexNoise", Vector=n.scale(n.pos(), 1.3), Scale=1., Detail=7.).outputs[0]; e = n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", x, .5)), .50, .34); tr = n.math("SINE", n.math("ADD", n.math("MULTIPLY", y, 34.), n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", x, .5)), 9.))); k = n.math("MULTIPLY", n.math("MULTIPLY", e, n.rng(no, .30, .58)), n.rng(tr, -.6, .5, .45, .85)); return n.end(n("MixShader", i0=k, i1=n("BsdfTransparent"), i2=n("BsdfPrincipled", Base_Color=lin("#7d4c30"), Roughness=.95, Normal=n("Bump", Strength=.6, Distance=.03, Height=tr))))
    m = once("track", f)
    for k, pts in enumerate((((-2, 36), (-1, 22), (4, 8), (11, -6), (14.6, -23)), ((-3, 36), (-8, 26), (-18, 14), (-34, 8), (-50, 8)), ((-1, 35), (4, 24), (16, 17), (34, 12), (55, 8)), ((12, -20), (4, -14), (-8, -14), (-22, -22), (-34, -40)))):
        q = A(pts, float); t = np.linspace(0, len(q) - 1, 160); from_ = lambda c: np.array([sum(q[i][c] * w for i, w in zip(*spl(s, len(q)))) for s in t]); x, y = from_(0), from_(1); d = np.stack([np.gradient(x), np.gradient(y)], 1); L = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; d /= np.linalg.norm(d, axis=1)[:, None]; nx, ny = -d[:, 1], d[:, 0]
        for off in (-1.0, -.72, .72, 1.02):
            P, U = [], []
            for i in range(len(t)):
                w_ = .06 * math.sin(L[i] * .7 + off * 5)
                for e in (-.21, .21): X, Y = x[i] + nx[i] * (off + w_ + e), y[i] + ny[i] * (off + w_ + e); P.append((X, Y, float(gz(X, Y)) + .022 + .0006 * abs(off * 10))); U.append(((e + .21) / .42, L[i]))
            o = mesh("track", P, F=[(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(t) - 1)], mat=m, uv=U, smooth=True); o.visible_shadow = False
def spl(s, n):   # smooth way through points
    i = min(int(s), n - 2); u = s - i; I = [max(0, i - 1), i, i + 1, min(n - 1, i + 2)]; return I, [.5 * (-u + 2 * u * u - u ** 3), .5 * (2 - 5 * u * u + 3 * u ** 3), .5 * (u + 4 * u * u - 3 * u ** 3), .5 * (-u * u + u ** 3)]
def bags(n=7, rows=4, bend=.0):   # a wall of sandbags
    m = pbr("weathered_brown_planks", 2.2, "#b59a6c", .25, 1., (.8, .98), .15, .004); rg = np.random.default_rng(n * 10 + rows)
    for r in range(rows):
        for i in range(n - r % 2): u = (i - (n - 1 - r % 2) / 2) * .66; o = ball("bag", (u, bend * u * u + rg.uniform(-.03, .03), .13 + r * .205), .5, m, 20); o.scale = (.72, .40 - .02 * r, .25); o.rotation_euler = (rg.uniform(-.08, .08), rg.uniform(-.06, .06), 2 * bend * u + rg.uniform(-.08, .08))
def barrier(i=0):   # a red and white bar on two feet, with a lamp
    st_ = m_metal("#7d848a", .4); a, b = plain_("#d8432c", .45), plain_("#efe9dc", .45); [(cyl((s * 1.1, -.3, 0), (s * 1.1, 0, 1.05), .03, st_, seg=8), cyl((s * 1.1, .3, 0), (s * 1.1, 0, 1.05), .03, st_, seg=8)) for s in (-1, 1)]
    for z in (.55, .92): [box_((-1.4 + .35 * q, -.03, z - .09), (-1.05 + .35 * q, .03, z + .09), a if q % 2 else b, .005) for q in range(8)]
    [ball("bl", (s * 1.2, 0, 1.12), .07, m_glow("#ffab3a", 5.), 16) for s in (-1, 1)]
def cone(i=0): o = plain_("#e2562a", .5); w = plain_("#efe9dc", .5); box_((-.2, -.2, 0), (.2, .2, .04), o, .02); spin((0, 0, .04), [(.15, 0), (.10, .22)], o, 24); spin((0, 0, .04), [(.10, .22), (.075, .34)], w, 24); spin((0, 0, .04), [(.075, .34), (.03, .58), (0, .59)], o, 24)
def near(gz):   # what stands and lies around the way out and in the yard
    rg = np.random.default_rng(91); Z = lambda x, y: float(gz(x, y)); S = lambda f, a, x, y, rz=0., s=1.: copy(shape(f"w{f.__name__}{a}", lambda: f(*a)), (x, y, Z(x, y)), rz, s, name="near")
    for a, x, y, rz in (((7, 4, .03), 7.0, -19.5, 200), ((7, 4, .03), 23.4, -19.2, 160), ((5, 3), 4.2, -21.8, 250), ((5, 3), 26.4, -21.6, 110), ((7, 4, .03), -8.6, 30.5, 170), ((7, 3), 5.4, 31.5, 185)): S(bags, a, x, y, rz)
    for x, y, rz in ((8.6, -16.4, 12), (21.8, -16.2, -15), (-7.2, 33.6, 0), (3.6, 34.2, 6)): S(barrier, (0,), x, y, rz)
    for x, y in ((9.8, -20.6), (20.2, -20.6), (10.4, -14.8), (19.8, -14.6), (-6, 30.8), (2.6, 31)): S(cone, (0,), x, y, rg.uniform(0, 90))
    D = [shape(f"tuft{i}", lambda i=i: tuft(i)) for i in range(3)]
    for k in range(230):
        r = 5 + 60 * rg.random() ** 1.3; a = rg.uniform(0, TAU); x, y = r * math.sin(a), r * math.cos(a)
        if 7 < x < 23 and y < -14 or y > .3 and abs(x - .5) < 2.6 + .34 * y or y > 24 and abs(x + 2) < 4.6: continue   # not where the great shadow lies: it is a flat picture, things would stick out of it
        copy(D[k % 3], (x, y, Z(x, y) - .02), rg.uniform(0, 360), rg.uniform(.6, 1.5), "tuft")
    c = np.stack([rg.normal(0, 26, 60), rg.normal(-2, 24, 60)], 1); j = rg.integers(0, 60, 2600); x = np.r_[c[j, 0] + rg.normal(0, 1.5, 2600), rg.normal(0, 26, 1500)]; y = np.r_[c[j, 1] + rg.normal(0, 1.5, 2600), rg.normal(-2, 26, 1500)]; r = rg.uniform(.012, .05, 4100) * (1 + 2.2 * (rg.random(4100) < .05)); ok = (np.hypot(x, y) > 1.6) & ~((np.abs(x - 15) < 4.4) & (y < -20)) & ~((y > .3) & (np.abs(x - .5) < 2.6 + .34 * y)); pebbles(x[ok], y[ok], r[ok], gz, rg)
def tunnel(X=15., y0=-35.2, n=9):   # behind the broken door the white way goes deep into the rock: the same one he ran through
    import halls; [copy(shape(f"bay5.44.3False{(0, 0)}", lambda: halls.bay(5.4, 4.3, 4., False, (0, 0))), (X, y0 - 4. * (i + 1), 0), name="bay") for i in range(n)]; o = copy(shape("vault19", lambda: halls.vaultdoor(1.9)), (X, y0 - 4 * n + .6, 0), 180, name="vault"); lt = m_glow("#dcecff", 5.); [box_((X - .9, y0 - 4 * i - 2.6, 4.12), (X + .9, y0 - 4 * i - 1.4, 4.16), lt, 0) for i in range(n)]
def dusk(n, k, az=.05, bright=1., to=None):   # n: the world. The evening sky as the camera sees it: deep blue above, fire at the sun, rose on the other side, long clouds lit from under them. k: 1 evening .. 0 the sun is gone
    old = n.out.inputs[0].links[0].from_socket; g = n("TexCoord").outputs["Generated"]; x, y, z = n.xyz(g); sd = Vector(to or (-az, -1, .05)).normalized(); dt = n("VectorMath", {"operation": "DOT_PRODUCT"}, i0=g, i1=tuple(sd)).outputs["Value"]; s = n.rng(dt, -.35, .95); h = n.rng(z, -.02, .80, smooth=False); a, b, c_ = lin("#ff7a2e"), lin("#ffb066"), lin("#c9708a")
    far = n.ramp(h, [(0, lin("#c98f8c")), (.10, lin("#d08a92")), (.24, lin("#9a7aa6")), (.50, lin("#4d5d9c")), (1, lin("#1b2f66"))]); hot = n.ramp(h, [(0, lin("#ff8a3a")), (.09, lin("#ffae62")), (.22, lin("#f39a78")), (.42, lin("#a3789a")), (.70, lin("#47578f")), (1, lin("#1b2f66"))]); c = n.mix(s, far, hot)
    zz = n.math("ADD", n.math("MAXIMUM", z, .0), .085); v = n("CombineXYZ", X=n.math("DIVIDE", x, zz), Y=n.math("DIVIDE", y, zz)).outputs[0]; q = n.scale(v, (.16, .42, 1.)); f = lambda dx: n("TexNoise", Vector=n("VectorMath", {"operation": "ADD"}, i0=q, i1=(3.1 + dx, 1.7 + dx * 2.6, 0)), Scale=1.5, Detail=10., Roughness=.60, Distortion=.35).outputs[0]
    m = f(0.); m2 = f(.05); cl = n.math("MULTIPLY", n.rng(m, .41, .60), n.rng(z, .015, .10)); li = n.rng(n.math("SUBTRACT", m, m2), -.05, .07); warm = n.mix(s, lin("#f2a08e"), lin("#ffc27c")); sh = n.mix(s, lin("#6c5c8c"), lin("#8a4a5a")); c = n.mix(n.math("MULTIPLY", cl, .92), c, n.mix(li, sh, warm)); gl = n.math("POWER", n.math("MAXIMUM", dt, 0.), 26.); c = n.mix(n.math("MULTIPLY", gl, .8), c, lin("#ffd9a0"))
    c = n.mix(1. - k, c, n.mix(.80, c, (.010, .016, .055, 1))); e = n("Background", Color=c, Strength=bright * (.22 + .78 * k)); n.t.links.new(n("MixShader", i0=n("LightPath").outputs["Is Camera Ray"], i1=old, i2=e).outputs[0], n.out.inputs[0])
