"""The city of lanterns from above: ring streets around the high tower, a round canal with bridges and boats, a river that leaves through the valley,
stone terraces with rows of houses, temples, small towers, red trees, lanterns that fly in the sky. All made here."""
import math, numpy as np
from stage import *; from stage import _m
from halls import shape
import lantern as la
RING = (30., 54., 80.); M0, M1, T0, TW = 100., 115., 121., 26.   # streets inside, the canal, first terrace and its width
def rx(y): return 16 * np.sin(np.asarray(y, float) * .018) * np.clip((-np.asarray(y, float) - 100) / 80, 0, 1)   # the middle of the river
def ss(x, a, b): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
def bend(a): return .085 * np.sin(3 * a + .6) + .050 * np.sin(5 * a + 2.)   # the terraces follow the hills: they are not round
def out_(r0, a):   # the true distance from the tower for a street with the number r0
    r = np.asarray(r0, float) * 1.
    for _ in range(6): r = r0 / (1 + bend(a) * ss(r, 118, 190))
    return r
def turn(r): return .24 * np.sin((np.asarray(r, float) - 118) / 62.) * ss(np.asarray(r, float), 118, 200)   # the straight ways bend outside the canal
def cg(x, y):   # the height of the land
    x, y = np.asarray(x, float), np.asarray(y, float); r0 = np.hypot(x, y); r = r0 * (1 + bend(np.arctan2(x, y)) * ss(r0, 118, 190)); k = np.maximum(0, (r - T0) / TW); kf = np.floor(k); st_ = kf + ss(k - kf, .80, .86); h = 7.5 * np.minimum(st_, 9) * (1 + .035 * np.minimum(st_, 9)); far_ = np.clip((r - T0 - 9 * TW) / 160, 0, 3); h = h + 78 * far_ ** 1.2 * (.65 + .35 * np.sin(x * .021 + 1.3 * np.sin(y * .013)) * np.cos(y * .017)) + 5 * far_ * np.sin(x * .07) * np.cos(y * .06)
    v = np.where(y < -60, ss(np.abs(x - rx(y)), 20, 120), 1.); v = v + (1 - v) * ss(-y, 60, 100) * 0 if False else np.where(y < -60, 1 - (1 - v) * ss(-y, 60, 110), 1.); h = h * v
    moat = ss(r, M0, M0 + 1.2) * (1 - ss(r, M1 - 1.2, M1)); riv = (1 - ss(np.abs(x - rx(y)), 9.5, 11.)) * ss(-y, 104, 108); return h - 3.4 * np.maximum(moat, riv)
def lit(n, k=1.): v = n("Value"); v.outputs[0].default_value = 1.; la.CITY.append(v); return n.math("MULTIPLY", v.outputs[0], k)
def m_land():
    def f():
        n = N("cityland"); M = n.math; p = n.pos(); x, y, z = n.xyz(p); r = n("VectorMath", {"operation": "LENGTH"}, i0=n("CombineXYZ", X=x, Y=y).outputs[0]).outputs[1]; an = M("ARCTAN2", x, y); b_ = n.rng(r, 118, 190); sn = lambda k, o, w: M("MULTIPLY", M("SINE", M("ADD", M("MULTIPLY", an, k), o)), w); r0 = r; r = M("MULTIPLY", r, M("ADD", 1., M("MULTIPLY", M("ADD", sn(3., .6, .085), sn(5., 2., .050)), b_))); an2 = M("ADD", an, M("MULTIPLY", M("MULTIPLY", M("SINE", M("DIVIDE", M("SUBTRACT", r0, 118.), 62.)), .24), n.rng(r0, 118, 200))); up_ = n.xyz(n("NewGeometry").outputs["Normal"])[2]; big = n("TexNoise", Vector=n.scale(p, .05), Scale=1., Detail=8.).outputs[0]; fine = n("TexNoise", Vector=n.scale(p, .8), Scale=1., Detail=6.).outputs[0]
        d = 1e3
        for s in RING: q = M("ABSOLUTE", M("SUBTRACT", r, s)); d = q if isinstance(d, float) else M("MINIMUM", d, q)
        k = M("DIVIDE", M("SUBTRACT", r, T0 + 4.), TW); dt = M("MULTIPLY", M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("ADD", k, .5)), .5)), TW); dt = n.mix(M("GREATER_THAN", r, T0 - 2), (99., 99., 99., 1), dt); d = M("MINIMUM", d, n("RGBToBW", i0=dt).outputs[0])
        sec = M("MULTIPLY", M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("ADD", M("DIVIDE", an2, TAU / 12), .5)), .5)), TAU / 12); da = M("MULTIPLY", sec, r); d2 = M("MINIMUM", d, da); inn = M("LESS_THAN", r, T0 + 9 * TW + 6); plaza = M("LESS_THAN", r, 24.)
        way = M("MULTIPLY", M("MAXIMUM", n.rng(d2, 3.6, 3.3), plaza), inn); vo = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n.scale(p, .9), Scale=1.).outputs["Distance"]; stone = n.mix(n.rng(vo, .10, .02), n.mix(fine, lin("#5b5668"), lin("#8b8390")), lin("#2b2833")); circ = n.rng(M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("DIVIDE", r, 6.)), .5)), .44, .47); stone = n.mix(M("MULTIPLY", M("MULTIPLY", circ, plaza), .8), stone, lin("#b99a5a"))
        yard = n.mix(n.rng(big, .35, .65), lin("#1e3038"), lin("#4a4a52")); wild = n.mix(n.rng(big, .35, .65), lin("#16262c"), lin("#38503f")); c = n.mix(inn, wild, yard); c = n.mix(way, c, stone); wall = n("TexBrick", Vector=n("CombineXYZ", X=M("MULTIPLY", an, 60.), Y=z).outputs[0], Color1=lin("#5f5a6a"), Color2=lin("#494555"), Mortar=lin("#22202a"), Scale=.8, Mortar_Size=.02).outputs[0]; c = n.mix(M("MULTIPLY", n.rng(up_, .80, .60), inn), c, wall)
        along = M("MULTIPLY", an, r); pool = n.rng(M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("DIVIDE", along, 9.)), .5)), .5, .0); pool2 = n.rng(M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("DIVIDE", r, 7.)), .5)), .5, .0); glow = M("MAXIMUM", M("MULTIPLY", n.rng(d, 8.5, 0.), n.rng(pool, 0, 1, .35, 1.)), M("MULTIPLY", n.rng(da, 7., 0.), n.rng(pool2, 0, 1, .35, 1.))); glow = M("MULTIPLY", M("MULTIPLY", M("MAXIMUM", glow, M("MULTIPLY", plaza, .7)), inn), lit(n, .62))
        return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.7, Emission_Color=n.mix(.90, c, (1., .36, .09, 1)), Emission_Strength=glow))
    return once("cityland", f)
def m_canal(): return once("canal", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin("#0a1c2a"), Roughness=.07, Specular_IOR_Level=.8, Normal=n("Bump", Strength=.35, Distance=.25, Height=n("TexNoise", Vector=n.scale(n.pos(), .7), Scale=1., Detail=5.).outputs[0]))))(N("canal")))
def temple(i):   # a big hall: steps, columns, light behind paper, two heavy roofs with gold
    wood = pbr("weathered_brown_planks", .6, "#8a3a26", 1.1, 1., (.35, .7), .5, .005); wall = pbr("white_rough_plaster", .4, "#c9b9a0", 1., 1., (.5, .9), .5, .01); rf = m_metal(("#234a55", "#5a3038")[i % 2], .42); gd = m_metal("#d9a03c", .3); [box_((-11 + k * .5, -8 + k * .5, -2 + k * .5), (11 - k * .5, 8 - k * .5, -1.5 + k * .5), wall, .02) for k in range(5)]
    box_((-7, -4.5, .5), (7, 4.5, 6), wall, .05); [box_((x - .8, s * 4.56 - .05, 1), (x + .8, s * 4.56 + .05, 5), la.paperlight(1), 0) for x in (-5.4, -3.2, -1., 1.2, 3.4, 5.4) for s in (-1, 1)]; [box_((s * 7.06 - .05, y - .8, 1), (s * 7.06 + .05, y + .8, 5), la.paperlight(0), 0) for y in (-2.6, 0, 2.6) for s in (-1, 1)]; [cyl((x, y, .5), (x, y, 6), .30, wood, seg=12) for x in np.linspace(-8.5, 8.5, 7) for y in (-6, 6)]
    la.eaves(17, 12, 5.8, 3.6, 2.2, rf); box_((-4.6, -3., 8.6), (4.6, 3., 11.6), wall, .05); [box_((x - .7, s * 3.06 - .05, 9), (x + .7, s * 3.06 + .05, 11), la.paperlight(1), 0) for x in (-3.2, -1.1, 1.1, 3.2) for s in (-1, 1)]; la.eaves(10, 7, 11.4, 3.4, 1.8, rf); [spin((s * 3., 0, 14.6), [(.0, 0), (.5, .3), (.2, 1.), (.4, 1.4), (0, 2.4)], gd, 12) for s in (-1, 1)]
def bridge(i):   # a round red bridge over the water, 19 long
    rd = pbr("weathered_brown_planks", .6, "#b03a22", 1.2, 1., (.35, .7), .5, .005); L = 9.5; z = lambda u: 2.6 * (1 - u * u); U = np.linspace(-1, 1, 21)
    for a, b in zip(U, U[1:]):
        p, q = Vector((0, a * L, z(a))), Vector((0, b * L, z(b))); mesh("deck", [(-2.2, p.y, p.z), (2.2, p.y, p.z), (2.2, q.y, q.z), (-2.2, q.y, q.z), (-2.2, p.y, p.z - .4), (2.2, p.y, p.z - .4), (2.2, q.y, q.z - .4), (-2.2, q.y, q.z - .4)], F=[(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (0, 3, 7, 4)], mat=rd, smooth=False)
        for s in (-1, 1): cyl((s * 2.1, p.y, p.z + 1.1), (s * 2.1, q.y, q.z + 1.1), .09, rd, seg=8); cyl((s * 2.1, p.y, p.z), (s * 2.1, p.y, p.z + 1.2), .07, rd, seg=8)
def boat(i):   # a small boat with a roof and a lamp
    wd_ = pbr("weathered_brown_planks", .6, "#6a4030", 1.1, 1., (.35, .7), .5, .005); P = []; F = []; m = 13
    for j in range(m):
        u = j / (m - 1) * 2 - 1; w = 1.05 * (1 - abs(u) ** 2.6) + .05; k = .9 + .9 * abs(u) ** 3; P += [(-w, u * 4, k), (-w * .55, u * 3.7, 0), (w * .55, u * 3.7, 0), (w, u * 4, k)]
    for j in range(m - 1): F += [(j * 4 + a, j * 4 + a + 1, j * 4 + a + 5, j * 4 + a + 4) for a in range(3)]
    mesh("hull", P, F=F, mat=wd_, smooth=False); box_((-.9, -1.4, .9), (.9, 1.4, 1.), wd_, .01); [cyl((x, y, .9), (x, y, 2.3), .05, wd_, seg=6) for x in (-.8, .8) for y in (-1.3, 1.3)]; mesh("roofb", [(1.2 * math.sin(a), y, 2.2 + .55 * math.cos(a)) for y in (-1.7, 1.7) for a in np.linspace(-1.35, 1.35, 9)], F=[(k, k + 1, k + 10, k + 9) for k in range(8)], mat=pbr("weathered_brown_planks", .9, "#8a6a40", 1.1, 1., (.5, .9), .5, .005), smooth=True)
def tree4(i):   # round red, pink and gold trees, and dark pines
    rg = np.random.default_rng(80 + i); bk = plain_("#3a2a26", .9)
    if i >= 4:
        lf = once("pine4", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.obj(), Scale=1.2, Detail=5.).outputs[0], lin("#132a26"), lin("#34584a")), Roughness=.9)))(N("pine4"))); h = rg.uniform(7, 11); cyl((0, 0, -1), (0, 0, h * .4), .22, bk, .15, 6); [spin((0, 0, h * (.16 + .19 * k)), [((2.5 - .5 * k), 0), ((2.5 - .5 * k) * .55, h * .13), (.05, h * .30)], lf, 11) for k in range(4)]; return
    lf = once(("leaf4", i), lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.obj(), Scale=1.7, Detail=6.).outputs[0], lin(("#7a1f1a", "#a8486a", "#a8641c", "#8a2a2a")[i]), lin(("#d8502c", "#f0a8bc", "#e8b040", "#e06a3a")[i])), Roughness=.85, Normal=n("Bump", Strength=.8, Distance=.3, Height=n("TexNoise", Vector=n.obj(), Scale=2.8, Detail=5.).outputs[0]))))(N("leaf4"))); h = rg.uniform(3, 4.4); cyl((0, 0, -1), (.2, 0, h), .24, bk, .12, 7)
    for k in range(8): r = rg.uniform(1.0, 1.8); x, y, z = rg.uniform(-1.7, 1.7), rg.uniform(-1.7, 1.7), h + rg.uniform(-.3, 1.5); spin((x, y, z - r * .8), [(r * math.sin(a) * (1 + .12 * math.sin(a * 8)), .8 * (r - r * math.cos(a))) for a in np.linspace(.05, math.pi - .05, 8)], lf, 11)
def gate4(i):   # a high gate over a street, with the sign
    rd = pbr("weathered_brown_planks", .6, "#b03a22", 1.2, 1., (.35, .7), .5, .005); [cyl((s * 3.4, 0, -1), (s * 3.2, 0, 7), .34, rd, .28, 14) for s in (-1, 1)]; box_((-4.4, -.3, 5.6), (4.4, .3, 6.1), rd, .04); la.eaves(8.6, 1.4, 6.9, 1.1, .7, m_metal("#234a55", .42), False); board((0, -.36, 5.85), 1.1, 1.1, m_sign("#ffcf6a", .9)); board((0, .36, 5.85), 1.1, 1.1, m_sign("#ffcf6a", .9), (-1, 0, 0))
def make(d):
    R = np.concatenate([np.linspace(0, M0 - 1, 40), np.linspace(M0, M0 + 1.4, 5), np.linspace(M0 + 3, M1 - 3, 4), np.linspace(M1 - 1.4, M1, 5), *[T0 + TW * k + TW * np.array((.0, .15, .3, .45, .6, .74, .795, .81, .83, .85, .865, .92)) for k in range(9)], T0 + TW * 9 + np.linspace(2, 1., 1), T0 + TW * 9 + 6 + 400 * np.linspace(0, 1, 40) ** 1.4]); A = np.linspace(0, TAU, 360, endpoint=False); RR, AA = np.meshgrid(R, A, indexing="ij"); RR = out_(RR, AA); X, Y = RR * np.sin(AA), RR * np.cos(AA); m, k = X.shape
    j, i = np.meshgrid(np.arange(m - 1), np.arange(k), indexing="ij"); i2 = (i + 1) % k; F = np.stack([j * k + i, (j + 1) * k + i, (j + 1) * k + i2, j * k + i2], -1).reshape(-1, 4)[:, ::-1]; mesh("land", np.stack([X, Y, cg(X, Y) - .02], -1).reshape(-1, 3), F=F, mat=m_land(), smooth=False); wz = -1.3
    mesh("canal", [(-720, -720, wz), (720, -720, wz), (720, 720, wz), (-720, 720, wz)], F=[(0, 1, 2, 3)], mat=m_canal(), smooth=False); rg = np.random.default_rng(12); H = lambda q: shape(f"lh{q % 6}", lambda: la.lhouse(q % 6)); Z = lambda x, y: float(cg(x, y)); wet = lambda x, y, w=19.: y < -88 and abs(x - float(rx(y))) < w; LAN = []
    def lan(x, y, z, s=1.7): LAN.append((x, y, z, s))
    def row(r, inside, big=0.):   # a row of houses on one side of a street
        a = rg.uniform(0, .1); special = 0
        while a < TAU - 4. / r:
            s = rg.uniform(.92, 1.22); st_ = 6.35 * s / r; m_ = a + st_ / 2; rt = float(out_(r, m_)); sec = abs(((m_ + float(turn(rt))) / (TAU / 12) + .5) % 1 - .5) * TAU / 12 * rt; x, y = rt * math.sin(m_), rt * math.cos(m_); a += st_; sl = math.degrees(math.atan(float((out_(r, m_ + .01) - out_(r, m_ - .01)) / .02 / rt)))
            if sec < 4.6 + 3 * s or wet(x, y): continue
            q = rg.random(); special -= 1
            if q < .10: [copy(shape(f"t4{(b := int(rg.integers(0, 4)))}", (lambda c: lambda: tree4(c))(b)), (x + rg.uniform(-1.5, 1.5) , y + rg.uniform(-1.5, 1.5), Z(x, y) - .1), rg.uniform(0, 360), rg.uniform(.7, 1.1), name="tree") for _ in range(2)]; continue
            if big and q < .10 + big and special < 0:
                special = 7; rb = rt + 4 if not inside else rt - 4; x, y = rb * math.sin(m_), rb * math.cos(m_)
                if rg.random() < .55: copy(shape("temple%d" % (b := int(rg.integers(0, 2))), (lambda c: lambda: temple(c))(b)), (x, y, Z(x, y) + .6), -math.degrees(m_) + 180 * inside, .82, name="house"); a += 12. / r
                else: copy(shape("ltower", la.tower_), (x, y, Z(x, y) - .4), -math.degrees(m_), rg.uniform(.42, .60), name="house"); a += 3. / r
                continue
            copy(H(int(rg.integers(0, 6))), (x, y, Z(x, y) - .35), -math.degrees(m_) + 180 * inside + sl + rg.uniform(-3, 3), s * (1.18 if rg.random() < .12 else 1.), name="house")
    for s in RING: row(s + 4.2, 0, .03); row(s - 4.2, 1)
    for k_ in range(9): row(T0 + 4 + TW * k_ + 4.0, 0, .05)
    for s in (*RING, *[T0 + 4 + TW * q for q in range(9)]):   # lamps along the streets
        n_ = int(TAU * s / 8.5)
        for q in range(n_): b = TAU * (q + .5) / n_; e = 2.7 * (-1) ** q; s_ = float(out_(s, b)); x, y = (s_ + e) * math.sin(b), (s_ + e) * math.cos(b); wet(x, y, 12) or lan(x, y, Z(x, y) + 3.3)
    for g in range(12):   # the straight ways: steps, gates, ropes of light
        b = TAU * g / 12; sx, sy = math.sin(b), math.cos(b); way = lambda q: b - float(turn(q))
        for r in np.arange(27, T0 + 9 * TW, 6.5):
            sx, sy = math.sin(way(r)), math.cos(way(r))
            if M0 - 3 < r < M1 + 3 or wet(r * sx, r * sy, 14): continue
            [lan(r * sx + e * 2.9 * sy, r * sy - e * 2.9 * sx, Z(r * sx, r * sy) + 3.6) for e in (-1, 1)]
        sx, sy = math.sin(b), math.cos(b)
        for r in (26., M1 + 4): wet(r * sx, r * sy, 16) or copy(shape("gate4", lambda: gate4(0)), (r * sx, r * sy, Z(r * sx, r * sy)), -math.degrees(b), 1., name="gate"); 
        if not wet((M0 + 7.5) * sx, (M0 + 7.5) * sy, 6): rm = (M0 + M1) / 2; copy(shape("bridge4", lambda: bridge(0)), (rm * sx, rm * sy, .1), -math.degrees(b), 1., name="bridge"); [lan(rm * sx + e * 2.3 * sy + f * 6 * sx, rm * sy - e * 2.3 * sx + f * 6 * sy, 3.6, 1.3) for e in (-1, 1) for f in (-1, 1)]
    for y in (-150, -215, -290): copy(shape("bridge4", lambda: bridge(0)), (float(rx(y)), y, 0.), 90, 1.45, name="bridge")
    for q in range(20): b = TAU * q / 20 + rg.uniform(-.08, .08); r = rg.uniform(M0 + 4.5, M1 - 4.5); copy(shape("boat4", lambda: boat(0)), (r * math.sin(b), r * math.cos(b), wz - .25), -math.degrees(b) + 90, .9, name="boat"); lan(r * math.sin(b), r * math.cos(b), wz + 2.6, 1.2)
    for q in range(16): y = -125 - q * 17 + rg.uniform(-4, 4); x = float(rx(y)) + rg.uniform(-6, 6); copy(shape("boat4", lambda: boat(0)), (x, y, wz - .25), rg.uniform(-14, 14), 1., name="boat"); lan(x, y, wz + 2.7, 1.3)
    for q in range(1100):   # the wood on the mountains
        b = rg.uniform(0, TAU); r = T0 + 9 * TW + 8 + 250 * rg.random() ** 1.3; x, y = r * math.sin(b), r * math.cos(b); c = 4 + q % 3 if q % 5 else q % 4; wet(x, y, 16) or copy(shape(f"t4{c}", (lambda c: lambda: tree4(c))(c)), (x, y, Z(x, y) - .3), rg.uniform(0, 360), rg.uniform(1., 1.9), name="tree")
    for q in range(260):   # lanterns that fly
        b = rg.uniform(0, TAU); r = 48 + 230 * rg.random() ** .8; x, y = r * math.sin(b), r * math.cos(b); lan(x, y, Z(x, y) + rg.uniform(16, 62), rg.uniform(1.8, 2.8))
    for x, y, z, s in LAN: copy(la.lanternm(int(rg.integers(0, 4)) if rg.random() < .35 else int(rg.integers(0, 2))), (x, y, z), 0, s, name="lan")
    for i in range(4): la.lanternm(i); _m[("lan", i)].cycles.emission_sampling = "NONE"
    for i in range(3): la.paperlight(i).cycles.emission_sampling = "NONE"
