"""More things of film 4: crowds, the army, the bus that gets old, golden grains and golden wind, food, the box, the coins, the eyes in the dark."""
from giza import *; import giza, around as ar, elephant as E, snake as sn, stage as st
import people as pp, world as wd
def herd(L):   # many people. L: [who, pose, x, y, turn, size, step 0..1]
    for id, ps, x, y, rz, s, k in L: copy(st.press(id, ps, round(k * 16) / 16)[0], (x, y, float(dune(x, y))), rz, s, "herd")
def spear():   # what a soldier of old times has with him: a spear and a big round-topped shield
    wd_ = pbr("weathered_brown_planks", 1., "#8a5a35", .9, .95, (.4, .8), .4, .005); gd = m_gold(.25); cyl((-.42, -.12, 0), (-.42, -.12, 2.35), .018, wd_, seg=8); cyl((-.42, -.12, 2.33), (-.42, -.12, 2.62), .045, gd, .002, 8)
    P = [(-.26, .55), (.26, .55), (.26, 1.25)] + [(.26 * math.cos(a), 1.25 + .26 * math.sin(a)) for a in np.linspace(.2, math.pi - .2, 9)] + [(-.26, 1.25)]; n = len(P); hide = plain_("#c8862c", .7); mesh("shield", [(x + .10, -.36, z) for x, z in P] + [(x + .10, -.31, z) for x, z in P], F=[tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))], mat=hide, smooth=False); cord([(x + .10, -.36, z) for x, z in P + P[:1]], .018, gd, "srim"); ball("sb", (.10, -.37, 1.05), .08, gd, 20).scale = (1, .4, 1)
def army(x0=0, y0=0, rows=6, cols=22, k=0., rz=0., gap=(2.3, 2.6), flee=0.):   # soldiers in lines; k: step 0..1
    a = math.radians(rz); rg = np.random.default_rng(3); sp_ = shape("spear", spear)
    for j in range(rows):
        for i in range(cols):
            x, y = (i - (cols - 1) / 2) * gap[0] + rg.uniform(-.2, .2), j * gap[1] + rg.uniform(-.2, .2); X, Y = x0 + x * math.cos(a) - y * math.sin(a), y0 + x * math.sin(a) + y * math.cos(a); at = (X, Y, float(dune(X, Y))); q = (k + rg.random() * .15) % 1 if k else 0.; me = st.press("soldier", ("run" if flee else "walk") if k else "stand", round(q * 16) / 16)[0]; copy(me, at, rz, rg.uniform(.96, 1.05), "army"); flee or copy(sp_, at, rz, 1., "spear")
def elephants(L, t=0.):   # L: [x, y, z above the sand, turn, size, trunk 0 or 1]
    for i, (x, y, z, rz, s, up) in enumerate(L): E.elephant((x, y, (float(dune(x, y)) if z >= 0 else 0) + abs(z)), rz, s, up)
def oldbus(k=1.):   # the same bus after a thousand years: rust, holes instead of glass, sand in it, one side deep in the ground
    ru = once("rust", lambda: (lambda n: (lambda p: (lambda a, b: n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(b, .52, .60), n.mix(n.rng(a, .35, .7), lin("#5a2f1c"), lin("#a8623a")), lin("#cbbfa6")), Roughness=.92, Metallic=.15, Normal=n("Bump", Strength=.8, Distance=.03, Height=a))))(n("TexNoise", Vector=n.scale(p, 3.), Scale=1., Detail=10., Roughness=.75).outputs[0], n("TexNoise", Vector=n.scale(p, .9), Scale=1., Detail=8., Roughness=.7).outputs[0]))(n.obj()))(N("rust"))); dk = plain_("#120c08", .95); sa = m_sandw()
    ws = (-4.4, -2.7, -1.0, .7, 2.4)
    for s in (-1, 1):
        box_((s * 1.2 - .05, -5.4, .45), (s * 1.2 + .05, 5.4, 1.5), ru, .03); box_((s * 1.2 - .05, -5.4, 2.75), (s * 1.2 + .05, 4.6 if s > 0 else 1.6, 3.1), ru, .03); [box_((s * 1.2 - .05, y - .10, 1.5), (s * 1.2 + .05, y + .10, 2.76), ru, .02) for y in (-5.3, -3.55, -1.85, -.15, 1.55, 3.35, 5.3) if not (s < 0 and y > 1.6 and y < 5)]
        for y in (-3.4, 3.3): cyl((s * .98, y, .42), (s * 1.24, y, .42), .30, ru, seg=20)
    for i, y in enumerate(np.linspace(-5.2, 5.2, 12)): i in (4, 7, 8) or box_((-1.2, y - .42, 3.02), (1.2 if i != 5 else .1, y + .44, 3.10), ru, .02)
    box_((-1.2, -5.5, .45), (1.2, -5.4, 1.6), ru, .02); box_((-1.2, 5.4, .45), (1.2, 5.5, 1.4), ru, .02); box_((-1.15, -5.35, .40), (1.15, 5.35, .5), dk, 0); [(box_((x - .22, y - .2, .8), (x + .22, y + .2, .9), ru, .02), box_((x - .22, y - .24, .8), (x + .22, y - .18, 1.55), ru, .02)) for x in (-.7, .7) for y in (-4, -2.2, -.4, 1.4)]
    for x, y, r, h in ((.3, -1.2, 1.5, 1.05), (-.4, 3., 1.3, .9), (0, -4.2, 1.2, .8)): o = ball("heapin", (x, y, .3), 1., sa, 32); o.scale = (min(r, 1.1), r * 1.3, h)
def bus(at, rz, old=0., tilt=0.):   # old 0 new .. 1 a thousand years
    if old < .999:
        o = copy(shape("bus0", lambda: ar.bus(0)), at, rz, 1., "bus")
        if old > 0: o.matrix_world = o.matrix_world @ Matrix.Rotation(math.radians(5 * old), 4, "Y") @ Matrix.Diagonal((1, 1, 1 - .16 * old, 1))
    if old > .02:
        o = copy(shape("busold", oldbus), at, rz, 1., "busold"); o.matrix_world = Matrix.Translation(Vector(at) - Vector((0, 0, .42 * old + .02))) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(7 * old), 4, "Y") @ Matrix.Rotation(math.radians(-3 * old), 4, "X") @ Matrix.Scale(1.004, 4); sa = m_sandw()
        for x, y, r, h in ((1.9, -2.5, 2.4, .8), (-1.8, 2.0, 2.8, 1.0), (.4, 6.1, 2.0, .7), (-.5, -6.2, 2.2, .6)): c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); q = ball("drift", (at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] - .1), 1., sa, 40); q.scale = (r * 1.2, r, h * old)
def m_grain(k=6.): return once(f"grain{k}", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin("#f0b23c"), Metallic=.7, Roughness=.2, Emission_Color=(1., .55, .12, 1), Emission_Strength=k)))(N("grain")))
def grain(at, s=.006, k=1.):   # one golden grain: one day. A small round nugget with soft dents. It shines by itself
    def f():
        n, m = 40, 24; rg = np.random.default_rng(8); D = rg.normal(0, 1, (9, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; P = []
        for a in range(m + 1):
            for b in range(n): q = np.array((math.sin(math.pi * a / m) * math.cos(TAU * b / n), math.sin(math.pi * a / m) * math.sin(TAU * b / n), math.cos(math.pi * a / m))); P.append(tuple(q * (1 - .16 * sum(math.exp(-((1 - q @ d) / .10) ** 2) for d in D)) * (1., .86, .92)))
        mesh("grain", P, F=[(a * n + b, a * n + (b + 1) % n, (a + 1) * n + (b + 1) % n, (a + 1) * n + b) for a in range(m) for b in range(n)], mat=m_grain(2.2), smooth=True)
    return copy(shape("nugget", f), at, .6, s, "grain")
def glow(C, at, r, col=(1., .62, .20), k=1.): rt = Vector(C.col[0][:3]); up = Vector(C.col[1][:3]); return hidden(cards("gglow", blob(2.4), [(Vector(at), rt * r, up * r, col)], k))
def flow(C, t, path, w=1., n=1500, v=.25, s=.012, k=1., seed=3, spread=2.):   # golden grains fly along a way (Blender points). w: how wide, v: speed in ways per second, k: 0..1 how far it has come
    L, q = sn.smoothway(path, 200); rg = np.random.default_rng(seed); u = (rg.random(n) + t * v * rg.uniform(.7, 1.3, n)) % 1; ok = u < k; i = (u * (len(L) - 1)).astype(int); a = rg.uniform(0, TAU, n) + t * rg.uniform(.5, 2., n); r = w * rg.random(n) ** .6 * (.15 + u * spread) / (1 + spread) * 2; P = L[i] + np.stack([r * np.cos(a), r * np.sin(a) * .5, r * np.sin(a)], 1) + rg.normal(0, .05 * w, (n, 3)); P, S_ = P[ok], (s * rg.uniform(.5, 1.6, n))[ok]
    if len(P): dots(P, S_, m_grain(7.), 1., "flow"); rt = Vector(C.col[0][:3]); up = Vector(C.col[1][:3]); hidden(cards("fglow", blob(2.2), [(Vector(p), rt * z * 5, up * z * 5, (.55, .30, .08)) for p, z in zip(P[::3], S_[::3])], .8))
def bread(at, s=1., k=1., t=0., n=1):   # a round flat bread with one candle
    m = once("bread", lambda: (lambda n_: (lambda p: (lambda a: n_.end(n_("BsdfPrincipled", Base_Color=n_.mix(n_.rng(a, .38, .64), lin("#d8a25a"), lin("#8a4d1e")), Roughness=.75, Subsurface_Weight=.15, Subsurface_Scale=.01, Normal=n_("Bump", Strength=.5, Distance=.01, Height=a))))(n_("TexNoise", Vector=n_.scale(p, 14.), Scale=1., Detail=8., Roughness=.7).outputs[0]))(n_.obj()))(N("bread"))); x, y, z = at; spin((x, y, z), [(0, 0), (.15 * s, 0), (.185 * s, .025 * s), (.175 * s, .065 * s), (.11 * s, .098 * s), (0, .108 * s)], m, 48); spin((x, y, z - .012 * s), [(0, 0), (.25 * s, 0), (.29 * s, .025 * s), (.27 * s, .024 * s), (.20 * s, .012 * s), (0, .012 * s)], m_blue(), 48); se = plain_("#f2e6c6", .6); rg = np.random.default_rng(2)
    for i in range(46): r, a = .15 * s * rg.random() ** .5, rg.uniform(0, TAU); o = ball("seed", (x + r * math.cos(a), y + r * math.sin(a), z + (.108 - .9 * (r / s) ** 2 * 1.6) * s), .0042 * s, se, 8); o.scale = (1, 1.6, .5)
    cyl((x, y, z + .09 * s), (x, y, z + .22 * s), .011 * s, plain_("#f6efdc", .4, 0., .3), seg=16); k > .02 and __import__("inside").flame((x, y - .004, z + .215 * s), t, .17 * s, 1.1 * k, 5, 1.6)
def box(at, s=1., rz=0., open_=0.):   # his present: a wooden box with holes and a red ribbon. (The ribbon is one of his ties)
    def f(lid):
        w = pbr("weathered_brown_planks", 1.4, "#c08a52", .9, 1.1, (.5, .85), .4, .004); rd = m_cloth("#d11f24"); a = .19
        if not lid: [box_(p, q, w, .006) for p, q in (((-a, -a, 0), (a, -a + .016, .27)), ((-a, a - .016, 0), (a, a, .27)), ((-a, -a, 0), (-a + .016, a, .27)), ((a - .016, -a, 0), (a, a, .27)), ((-a, -a, 0), (a, a, .014)))]; [cyl((x, -a - .001, z), (x, -a + .004, z), .017, plain_("#120a05", .9), seg=20) for x, z in ((-.10, .18), (-.05, .09), (.06, .17), (.11, .08))]; [box_(p, q, rd, .002) for p, q in (((-.022, -a - .005, 0), (.022, -a, .272)), ((a, -.022, 0), (a + .005, .022, .272)), ((-a - .005, -.022, 0), (-a, .022, .272)))]
        else:
            box_((-a - .012, -a - .012, 0), (a + .012, a + .012, .035), w, .006); [box_(p, q, rd, .002) for p, q in (((-.022, -a - .018, -.002), (.022, a + .018, .040)), ((-a - .018, -.022, -.002), (a + .018, .022, .040)))]
            for sd in (-1, 1): L = [(0, 0, .045)] + [(sd * (.02 + .10 * math.sin(u * math.pi) * (1.1 - .2 * u)), .02 * math.sin(u * 6), .045 + .075 * math.sin(u * math.pi * 1.0) * (1 - .3 * u) + .01) for u in np.linspace(.1, .95, 14)] + [(0, 0, .05)]; P = [(x, y + e * .02, z) for x, y, z in L for e in (-1, 1)]; mesh("bow", P, F=[(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(L) - 1)], mat=rd, smooth=True)
            ball("knot", (0, 0, .055), .021, rd, 16)
    o = copy(shape("boxa", lambda: f(False)), at, rz, s, "boxa"); M = o.matrix_world.copy(); q = copy(shape("boxb", lambda: f(True)), at, rz, s, "boxb"); q.matrix_world = M @ Matrix.Translation((0, .19 * min(1, open_ * 2), .27)) @ Matrix.Rotation(math.radians(-115 * open_), 4, "X") @ Matrix.Translation((0, -.19 * min(1, open_ * 2), 0))
def coin(M, s=.03):   # one gold coin with the sun that smiles
    gd = m_gold(.16, "#f0b23c")
    def f(): cyl((0, 0, -.05), (0, 0, .05), .93, gd, seg=64); spin((0, 0, 0), [(.92, -.09), (1., -.09), (1., .09), (.92, .09), (.92, -.09)], gd, 64); [spin((0, 0, 0), [(.40, .05), (.47, .05), (.47, .09), (.40, .09), (.40, .05)], gd, 48)]; [cyl((.54 * math.cos(a), .54 * math.sin(a), .06), (.78 * math.cos(a), .78 * math.sin(a), .06), .035, gd, seg=8) for a in np.arange(10) * TAU / 10]; [ball("ce", (x, .10, .06), .05, gd, 12) for x in (-.15, .15)]; cord([(.22 * math.cos(a), .22 * math.sin(a) + .02, .06) for a in np.linspace(math.pi * 1.15, math.pi * 1.85, 10)], .03, gd, "cs")
    o = copy(shape("coin", f), (0, 0, 0), 0, 1., "coin"); o.matrix_world = M @ Matrix.Scale(s, 4); return o
def coins(C, t, L):   # L: [x, y, z, size, turn]
    for x, y, z, s, a in L: coin(Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(1.25 + .4 * math.sin(a * 2), 4, "X"), s)
def rain(t, at, n=420, r=9., h=16., s=.05, seed=4):   # gold coins fall
    rg = np.random.default_rng(seed); me = shape("coin", lambda: None) if False else None
    for i in range(n): x, y = at[0] + rg.uniform(-r, r), at[1] + rg.uniform(-r, r); z = at[2] + (h * rg.random() - 6.5 * t * rg.uniform(.8, 1.2)) % h; coin(Matrix.Translation((x, y, z)) @ Matrix.Rotation(t * rg.uniform(3, 9) + i, 4, (rg.uniform(-1, 1), rg.uniform(-1, 1), .3)), s * rg.uniform(.8, 1.2))
def eyes(C, L, k=.9):   # golden eyes in the dark. L: [x, y, z, size, lid]
    m = sn.m_goldeye(k)
    for x, y, z, r, lid in L:
        c = Vector((x, y, z)); f = (C.translation - c).normalized(); s_ = Vector((0, 0, 1)).cross(f).normalized(); u = f.cross(s_); M = Matrix(((s_.x, -f.x, u.x, 0), (s_.y, -f.y, u.y, 0), (s_.z, -f.z, u.z, 0), (0, 0, 0, 1)))
        for q in (-1, 1): b = ball("deye", (0, 0, 0), 1., m, 32); b.matrix_world = Matrix.Translation(c + s_ * q * r * 1.5) @ M @ Matrix.Rotation(math.radians(-q * 12), 4, "Y") @ Matrix.Diagonal((r, r * .5, r * .62 * lid, 1)); hidden(b)
        hidden(cards("deg", blob(2.), [(c + s_ * q * r * 1.5 + f * r * .6, s_ * r * 2.2, u * r * 2.2, (1., .55, .12)) for q in (-1, 1)], .30 * lid))
def sq(at=(NX, NY_), k=1.):   # the square of first stones in the sand
    newpyr(.18 * k)
def hair(P, Q, n=1): cord([tuple(Vector(P).lerp(Vector(Q), u) + Vector((0, 0, .025 * math.sin(math.pi * u)))) for u in np.linspace(0, 1, 14)], .0011, plain_("#e8e8ee", .3, .2, .5), "greyhair", 6)
def piles(n, at=(0, -.0)):   # small hills of sand that he has counted, in lines
    rg = np.random.default_rng(6); sa = m_sandw(); me = shape("pile", lambda: spin((0, 0, 0), [(.15, -.01), (.11, .03), (.05, .085), (0, .10)], sa, 24)); [copy(me, (-3.2 + .42 * (i % 16) + rg.uniform(-.04, .04), .9 + .46 * (i // 16), float(dune(-3.2 + .42 * (i % 16), .9 + .46 * (i // 16)))), 0, rg.uniform(.8, 1.2), "pile") for i in range(16 * n)]
def cast(p, t, C):   # everything a picture can ask for
    herd(p.get("herd", [])); p.get("piles") and piles(int(8 * p["piles"])); a = p.get("army"); a and army(**a); elephants(p.get("eles", []), t); b = p.get("bus"); b and bus(**b); [grain(*g) for g in p.get("grains", [])]; [glow(C, *g) for g in p.get("glows", [])]; [flow(C, t, **f) for f in p.get("flows", [])]; [bread(t=t, **q) for q in p.get("breads", [])]; [box(**q) for q in p.get("boxes", [])]; p.get("coins") and coins(C, t, p["coins"]); p.get("rain") and rain(t, **p["rain"]); p.get("eyes") and eyes(C, p["eyes"], p.get("eyek", .9)); [hair(*h) for h in p.get("hairs", [])]
    [topstone(q["at"], None if q.get("gold") else newm(), q.get("rz", 0), q.get("rx", 0)) for q in p.get("tops", [])]
    for q in p.get("lamps", []): area("xl", q[0], q[1], q[2], q[3], q[4])
def newm(): return pbr("white_rough_plaster", .5, "#f3e6cc", .6, 1.25, (.35, .75), .35, .02)
