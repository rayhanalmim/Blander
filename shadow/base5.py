"""Outside: the yard of the secret base (hangars, radar, water tower, trucks, masts, flood lights) and what lies around the city (ring road, houses, round fields,
solar panels, wind wheels, long roads). All made here from simple bodies; no real place is copied."""
from desert import *
import city3; from stage import _m
from city3 import flat_, lamp_, PX, PY, Y0
def corr(name, col): return once("corr_" + name, lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(n("TexNoise", Vector=n.scale(n.obj(), (1.2, 1.2, .3)), Scale=.8, Detail=9.).outputs[0], .42, .72), lin(col), lin("#7a4a30")), Roughness=.55, Metallic=.45, Normal=n("Bump", Strength=.7, Distance=.08, Height=n.math("SINE", n.math("MULTIPLY", n.xyz(n.obj())[1], 14.))).outputs[0])))(N("corr")))
def hangar(i):   # a round metal hall, 20 wide and 28 long. Its door looks to -y
    sk = corr(("a", "b")[i % 2], ("#a9adae", "#8d9a86")[i % 2]); dk = flat_("dkm", "#30353a", .5, .5); st_ = flat_("steel", "#7d848a", .45, .7); wm = lamp_("hgw", "#ffc27a", 2.6); rd = lamp_("hgr", "#ff3a22", 5.); R = 10.; A = np.linspace(0, math.pi, 33); P = [(R * math.cos(a), y, 8.4 * math.sin(a) + .6) for y in (-14, 14) for a in A]; n = len(A)
    o = mesh("roof", P, F=[(j, j + 1, j + 1 + n, j + n) for j in range(n - 1)], mat=sk, smooth=True); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .25; [mesh("wall", [(R * math.cos(a), y, 8.4 * math.sin(a) + .6) for a in A] + [(0, y, .6)], F=[(j, j + 1, n) for j in range(n - 1)], mat=sk, smooth=False) for y in ((13.8,) if i % 2 == 0 else (13.8, -13.2))]
    [cyl((R * 1.01 * math.cos(a), y, 8.5 * math.sin(a) + .6), (R * 1.01 * math.cos(b), y, 8.5 * math.sin(b) + .6), .22, st_, seg=8) for y in (-14, 0, 14) for a, b in zip(A, A[1:])]; box_((-10.6, -14.4, -2), (10.6, 14.4, .62), flat_("conc", "#a39a8c", .9), .05)
    if i % 2 == 0:   # open: warm light, a covered round thing inside, boxes
        [box_((s * 9.6, -14.1, .6), (s * 6.0, -13.8, 6.2), corr("d", "#6f7a80"), .02) for s in (-1, 1)]; [box_((-3 + 3 * j, -10 + 6 * k, 7.0), (-2.4 + 3 * j, -6 + 6 * k, 7.12), wm, 0) for j in range(3) for k in range(4)]; spin((0, 0, 1.6), [(0, 0), (3.2, .2), (5.0, 1.0), (3.4, 1.7), (1.6, 2.6), (0, 2.9)], flat_("cover", "#5f6a52", .95), 40); [cyl((x, y, .6), (x * .8, y * .8, 2.0), .10, dk, seg=8) for x, y in ((3, 2), (-3, 2), (3, -2), (-3, -2))]
        [box_((x, y, .6), (x + 1.5, y + 1.2, 1.7), flat_("box", "#7a6a3f", .9), .03) for x, y in ((6, -9), (6.2, -6.5), (-7.6, -8), (-7.8, -10.4))]
    else: [box_((s * .1, -13.5, .6), (s * 5.0, -13.25, 6.0), corr("d", "#6f7a80"), .02) for s in (-1, 1)]; board((0, -13.56, 3.7), 2.6, 2.6, m_sign("#171a1c", 0., .6))
    for s in (-1, 1): box_((s * 5.6 - .3, -14.5, 6.6), (s * 5.6 + .3, -14.2, 6.9), wm, .02)
    cyl((0, -14, 9.0), (0, -14, 10.4), .06, st_, seg=8); spin((0, -14, 10.4), [(.16, 0), (.16, .22), (0, .32)], rd, 12)
def dish(i):   # a big radar on a tower of steel
    st_ = flat_("steel", "#7d848a", .45, .7); wt = flat_("white5", "#dcd8cf", .5); dk = flat_("dkm", "#30353a", .5, .5); cy = Vector((0, 0, 12.5)); box_((-4, -4, -2), (4, 4, 3.4), flat_("conc", "#a39a8c", .9), .06); [box_((x - .7, -4.06, 1.5), (x + .7, -3.98, 2.4), lamp_("hgw", "#ffc27a", 2.6), 0) for x in (-2.4, 0, 2.4)]; spin((0, 0, 3.4), [(2.6, 0), (1.5, 1.0), (1.2, 6.0), (1.7, 6.6), (1.7, 7.4), (0, 7.4)], wt, 32)
    M = Matrix.Translation(cy) @ Matrix.Rotation(math.radians(52), 4, "X"); L = [spin((0, 0, 0), [(7.2 * u, 2.6 * u * u) for u in np.linspace(.0001, 1, 14)] + [(7.2 * u, 2.6 * u * u - .18) for u in np.linspace(1, .0001, 14)], wt, 64)] + [cyl((6.6 * math.cos(a), 6.6 * math.sin(a), 2.2), (0, 0, 6.2), .08, st_, seg=8) for a in np.arange(.5, TAU, TAU / 3)] + [spin((0, 0, 5.8), [(0, 0), (.55, .1), (.55, .7), (0, .9)], dk, 20)] + [cyl((0, 0, -.1), (7.0 * math.cos(a), 7.0 * math.sin(a), 2.35), .10, st_, seg=6) for a in np.arange(0, TAU, TAU / 12)] + [cyl((0, 0, -1.8), (0, 0, .1), 1.1, st_, .8, 20)]
    for o in L: o.matrix_world = M @ o.matrix_world
def watert(i):   # a water tower on six legs
    st_ = flat_("steel", "#7d848a", .45, .7); wt = flat_("white5", "#dcd8cf", .5); [cyl((3.6 * math.cos(a), 3.6 * math.sin(a), -2), (2.5 * math.cos(a), 2.5 * math.sin(a), 13), .16, st_, seg=10) for a in np.arange(0, TAU, TAU / 6)]
    for z in (3.5, 8.): r = 3.45 - z * .073; [cyl((r * math.cos(a), r * math.sin(a), z), (r * math.cos(a + TAU / 6), r * math.sin(a + TAU / 6), z), .07, st_, seg=6) for a in np.arange(0, TAU, TAU / 6)]; [cyl((r * math.cos(a), r * math.sin(a), z), ((r - .3) * math.cos(a + TAU / 6), (r - .3) * math.sin(a + TAU / 6), z + 4.3), .035, st_, seg=5) for a in np.arange(0, TAU, TAU / 6)]
    spin((0, 0, 12.6), [(0, 0), (2.4, .5), (3.5, 1.6), (3.6, 5.0), (2.2, 6.4), (0, 7.0)], wt, 40); spin((0, 0, 14.0), [(3.55, 0), (4.2, 0), (4.2, .08), (3.55, .08)], st_, 40); [cyl((4.15 * math.cos(a), 4.15 * math.sin(a), 14), (4.15 * math.cos(a), 4.15 * math.sin(a), 15), .03, st_, seg=5) for a in np.arange(0, TAU, TAU / 20)]; cyl((0, 0, 0), (0, 0, 12.8), .28, st_, seg=12); board((0, -3.66, 16.0), 2.6, 2.6, m_sign("#8a1f1a", 0., .6)); spin((0, 0, 19.6), [(.2, 0), (.2, .3), (0, .45)], lamp_("hgr", "#ff3a22", 5.), 12)
def truck(i):   # a sand coloured truck with a cloth roof, or an open car. Front to +y
    c = flat_(("tr0", "tr1")[i % 2], ("#8f8159", "#6f7552")[i % 2], .7, .1); dk = flat_("rub", "#17181a", .8); gl = plain_("#0d1a22", .06, 0., 1.); L = 3.3 if i % 2 else 2.2; h = 1.0
    for x in (-1.05, 1.05):
        for y in ((-L + .8, -L + 2.0, L - .9) if i % 2 else (-L + .7, L - .7)): cyl((x - .17, y, .52), (x + .17, y, .52), .52, dk, seg=24, bev=.04); cyl((x - .18, y, .52), (x + .18, y, .52), .24, c, seg=14)
    box_((-1.0, -L, .62), (1.0, L, .92), dk, .03); box_((-1.08, L - 1.5, .9), (1.08, L, 1.55), c, .10); box_((-1.05, L - 2.7, .9), (1.05, L - 1.35, 2.35), c, .10); box_((-.92, L - 1.42, 1.60), (.92, L - 1.30, 2.22), gl, .02); [box_((s * 1.06, L - 2.5, 1.62), (s * 1.02, L - 1.55, 2.2), gl, .01) for s in (-1, 1)]; [cyl((s * .72, L - .02, 1.2), (s * .72, L + .04, 1.2), .15, lamp_("hl", "#ffe6b8", 3.), seg=16) for s in (-1, 1)]; box_((-1.1, L - .02, .70), (1.1, L + .14, .92), dk, .03)
    if i % 2: P = [(1.08 * math.cos(a), y, 1.7 + 1.15 * max(0, math.sin(a)) ** .7) for y in (-L, L - 2.8) for a in np.linspace(0, math.pi, 13)]; mesh("cloth", P + [(0, -L, 1.4)], F=[(j, j + 1, j + 14, j + 13) for j in range(12)], mat=flat_("cloth", "#7d7a5a", .95), smooth=True); box_((-1.08, -L, .92), (1.08, L - 2.8, 1.72), c, .03)
    else: box_((-1.05, -L, .9), (1.05, L - 2.7, 1.45), c, .06); [cyl((s * .95, -L + .9, 1.4), (s * .95, -L + .9, 2.4), .05, dk, seg=8) for s in (-1, 1)]; cyl((-.95, -L + .9, 2.4), (.95, -L + .9, 2.4), .05, dk, seg=8); cyl((-.3, -L - .1, 1.25), (-.3, -L - .32, 1.25), .42, dk, seg=20)
def hut(i):   # long low houses for the guards
    w = flat_(("hut0", "hut1")[i % 2], ("#b5a27c", "#9aa08a")[i % 2], .85); dk = flat_("dkm", "#30353a", .5, .5); wm = lamp_("hgw", "#ffc27a", 2.6); box_((-9, -3.2, -2), (9, 3.2, 3.1), w, .05); P = [(-9.5, -3.8, 3.0), (9.5, -3.8, 3.0), (9.5, 0, 4.7), (-9.5, 0, 4.7), (9.5, 3.8, 3.0), (-9.5, 3.8, 3.0)]; o = mesh("rf", P, F=[(0, 1, 2, 3), (3, 2, 4, 5)], mat=corr("r", "#77593f"), smooth=False); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .12; [mesh("gab", [(x, -3.2, 3.0), (x, 3.2, 3.0), (x, 0, 4.6)], F=[(0, 1, 2)], mat=w, smooth=False) for x in (-8.99, 8.99)]
    for s in (-1, 1): [(box_((x - .65, s * 3.22 - .03, 1.1), (x + .65, s * 3.22 + .03, 2.2), wm if (j * 3 + i + s) % 4 else dk, 0), box_((x - .75, s * 3.25 - .03, .98), (x + .75, s * 3.25 + .03, 1.1), dk, 0), box_((x - .03, s * 3.27 - .02, 1.1), (x + .03, s * 3.27 + .02, 2.2), dk, 0)) for j, x in enumerate((-7, -4.6, -2.2, 2.2, 4.6, 7))]; box_((-.6, s * 3.22 - .05, 0), (.6, s * 3.22 + .05, 2.2), dk, .01)
    [box_((x - .7, -1.8, 4.0), (x + .7, -.6, 4.9), flat_("steel", "#7d848a", .45, .7), .03) for x in (-5, 4)]; [cyl((x, .8, 4.2), (x, .8, 5.8), .10, dk, seg=8) for x in (-2, 7)]
def mast(i):   # a thin mast of steel with red lamps, and wires that hold it
    st_ = flat_("mst", "#b0452f", .6, .3); wt = flat_("white5", "#dcd8cf", .5); H = 34.
    for k in range(17): z = k * 2.; m = st_ if k % 4 < 2 else wt; w = .55 - .012 * k; Q = [(w * math.cos(a), w * math.sin(a)) for a in (0, TAU / 3, 2 * TAU / 3)]; [(cyl((x, y, z), (x, y, z + 2), .05, m, seg=6), cyl((x, y, z), (X, Y, z + 2), .025, m, seg=5), cyl((x, y, z), (X, Y, z), .025, m, seg=5)) for (x, y), (X, Y) in zip(Q, Q[1:] + Q[:1])]
    [spin((0, 0, z), [(.22, 0), (.22, .3), (0, .45)], lamp_("hgr", "#ff3a22", 5.), 12) for z in (17, 34)]; [cyl((0, 0, z), (13 * math.cos(a), 13 * math.sin(a), 0), .018, flat_("steel", "#7d848a", .45, .7), seg=4) for z in (18, 32) for a in (.4, .4 + TAU / 3, .4 + 2 * TAU / 3)]; [spin((0, -.6, z), [(0, 0), (.7, .3), (.72, .36), (0, .1)], wt, 20) for z in (24, 28)]
def flood(i):   # a post with four strong lamps
    st_ = flat_("steel", "#7d848a", .45, .7); cyl((0, 0, -1), (0, 0, 9), .13, st_, .09, 10); box_((-1.3, -.1, 8.8), (1.3, .1, 9.0), st_, .02); [(box_((x - .26, -.26, 8.95), (x + .26, .10, 9.45), flat_("dkm", "#30353a", .5, .5), .03), box_((x - .21, -.28, 9.0), (x + .21, -.26, 9.40), lamp_("fl", "#fff0cf", 6.), 0)) for x in (-1.0, -.34, .34, 1.0)]
def crates(i):
    rg = np.random.default_rng(i + 4); [box_((x - .8, y - .6, z), (x + .8, y + .6, z + 1.1), flat_(("box", "box2")[int(rg.integers(2))], ("#7a6a3f", "#5f6a4a")[int(rg.integers(2))], .9), .03) for x, y, z in ((0, 0, -.1), (1.9, .2, -.1), (.8, .1, 1.0), (-.2, 1.7, -.1), (3.9, -.3, -.1))]; [cyl((5.6 + .75 * (k % 3), -.6 + .8 * (k // 3), -.1), (5.6 + .75 * (k % 3), -.6 + .8 * (k // 3), .95), .32, flat_("brl", "#8a3a26", .5, .4), seg=20) for k in range(5)]
def yard():
    S = lambda f, i, x, y, rz=0., s=1., dz=0.: copy(shape(f"b5{f.__name__}{i}", lambda: f(i)), (x, y, float(gz(x, y)) + dz), rz, s, name="base")
    S(hangar, 0, -60, 12, 62); S(hangar, 1, -66, -24, 80); S(hangar, 0, 72, 4, -72, 1.); S(hut, 0, 40, 27, 8); S(hut, 1, 64, 30, -4); S(hut, 1, -39, 30, -6); S(dish, 0, 49, 9, 28); S(watert, 0, -36, 17, 24); S(mast, 0, -30, 58); S(mast, 0, 52, 66)
    for i, x, y, rz in ((1, -13.5, 30, 200), (1, -18, 31, 196), (0, 11.5, 31.5, 160), (0, 26, 20, 120), (1, 30.5, 13, 95), (0, -27, 9, 250), (1, -46, 2, 330)): S(truck, i, x, y, rz)
    [S(flood, 0, x, 35.6, 0) for x in (-52, -36, -21, 21, 36, 52)]; [S(crates, i % 3, x, y, rz) for i, (x, y, rz) in enumerate(((24, 29, 10), (-29, 25, 70), (33, 20, -40), (-47, 20, 20), (55, 18, 0)))]
    back(S); rg = np.random.default_rng(71)
    for i in range(190):   # along the road to the city: bushes, stones, cactuses, signs
        y = 46 + 500 * rg.random() ** 1.3; x = float(road(y)) + (-1, 1)[i % 2] * (8 + 75 * rg.random() ** 1.6); z = float(gz(x, y))
        if abs(x - float(road(y)) - 8.5) < 1.2: continue
        if i % 7 == 0: copy(shape(f"cact{i % 4}", (lambda q: lambda: cactus(q))(i % 4)), (x, y, z), rg.uniform(0, 360), rg.uniform(.8, 1.4), name="cactus")
        elif i % 7 == 3: put(("rock_07", "boulder_01")[i % 2], (x, y, z - .15), rg.uniform(0, 360), rg.uniform(.8, 2.6))
        else: put(("shrub_02", "shrub_03", "shrub_04")[i % 3], (x, y, z - .05), rg.uniform(0, 360), rg.uniform(.9, 1.9))
    for y in (70, 150, 240, 340, 450): S(rsign, 0, float(road(y)) - 6.5, y, 180); S(rsign, 1, float(road(y + 30)) + 6.2, y + 30, 0)
def rsign(i):   # a sign at the road. Its face looks to -y
    st_ = flat_("steel", "#7d848a", .45, .7); yl = flat_("sgn", "#e3a51d", .5); dk = flat_("dkm", "#30353a", .5, .5); cyl((0, 0, -.5), (0, 0, 2.7), .05, st_, seg=8); a = .62
    for q, m, y in ((1., dk, -.06), (.88, yl, -.08)): mesh("sg", [(0, y, 2.3 + a * q), (-a * q, y, 2.3), (0, y, 2.3 - a * q), (a * q, y, 2.3)], F=[(0, 1, 2, 3)], mat=m, smooth=False)
    box_((-.05, -.10, 2.1), (.05, -.09, 2.55), dk, 0); box_((-.05, -.10, 1.95), (.05, -.09, 2.03), dk, 0)
def ctower(i):   # the tower that watches the runway: a neck of concrete and a round room of glass
    co = flat_("conc", "#a39a8c", .9); st_ = flat_("steel", "#7d848a", .45, .7); wm = lamp_("hgw", "#ffc27a", 2.6); rd = lamp_("hgr", "#ff3a22", 5.); box_((-6, -4, -2), (6, 4, 4), co, .08); [box_((x - .8, s * 4.02 - .03, 1.4), (x + .8, s * 4.02 + .03, 2.7), wm, 0) for x in (-4.2, -1.4, 1.4, 4.2) for s in (-1, 1)]
    spin((0, 0, 4), [(2.3, 0), (1.8, 1.5), (1.8, 11), (3.6, 13), (4.1, 13.2), (4.1, 13.7), (3.5, 13.7)], co, 40); [box_((-.35, s * 1.84 - .04, 6 + 2.6 * k), (.35, s * 1.84 + .04, 7.1 + 2.6 * k), wm, 0) for k in range(3) for s in (-1, 1)]; spin((0, 0, 17.7), [(3.3, 0), (3.9, 2.4)], lamp_("ctg", "#ffb05a", 1.3), 40); [cyl((3.33 * math.cos(a), 3.33 * math.sin(a), 17.7), (3.95 * math.cos(a), 3.95 * math.sin(a), 20.1), .08, st_, seg=6) for a in np.arange(0, TAU, TAU / 14)]
    spin((0, 0, 20.1), [(0, -.02), (4.4, 0), (4.4, .35), (2.6, .8), (0, .9)], st_, 40); [cyl((4.05 * math.cos(a), 4.05 * math.sin(a), 17.7), (4.05 * math.cos(a), 4.05 * math.sin(a), 18.6), .03, st_, seg=5) for a in np.arange(0, TAU, TAU / 24)]; cyl((0, 0, 21), (0, 0, 25), .07, st_, seg=8); spin((0, 0, 25), [(.2, 0), (.2, .3), (0, .45)], rd, 12); [cyl((x, .8, 21), (x, .8, 23), .04, st_, seg=6) for x in (-1.6, 1.6)]
def plane(i):   # a dark flying triangle under a cloth, our own shape
    dk = flat_("pl", "#2b3036", .45, .5); P = [(0, 7, 1.5), (-6.5, -4.5, 1.4), (6.5, -4.5, 1.4), (0, -3.2, 1.5), (0, 0, 2.7), (0, 0, 1.0)]; mesh("pl", P, F=[(0, 4, 1), (0, 2, 4), (1, 4, 3), (2, 3, 4), (0, 1, 5), (0, 5, 2), (1, 3, 5), (3, 2, 5)], mat=dk, smooth=False); [cyl((x, y, 0), (x, y, 1.6), .12, dk, seg=8) for x, y in ((0, 4), (-2.4, -2), (2.4, -2))]; [cyl((x - .15, y, .3), (x + .15, y, .3), .3, dk, seg=16) for x, y in ((0, 4), (-2.4, -2), (2.4, -2))]; box_((-.5, 2.2, 1.95), (.5, 3.8, 2.15), lamp_("hgw", "#ffc27a", 2.6), .05)
def rlamp(i): cyl((0, 0, -.2), (0, 0, .45), .07, flat_("dkm", "#30353a", .5, .5), seg=8); spin((0, 0, .42), [(.17, 0), (.17, .16), (0, .28)], lamp_(("rl0", "rl1")[i], ("#ffd08a", "#7fc8ff")[i], 7.), 12)
def back(S):   # behind him: the runway, hangars, a tower, a radar. Low and far, so that the evening sky stays free
    way("runway", [(-150 + 5 * k, -74 - .10 * k) for k in range(26)], 9., .12); way("runway2", [(44 + 5 * k, -78 - .10 * k) for k in range(26)], 9., .12)
    [S(rlamp, k % 2, -150 + 10 * k, -62.5 - .2 * k) for k in range(13)]; [S(rlamp, k % 2, 48 + 10 * k, -66.5 - .2 * k) for k in range(11)]
    S(hangar, 0, -44, -100, 168); S(hangar, 1, -72, -98, 176); S(hangar, 0, -100, -92, 190); S(hangar, 0, 60, -104, 190); S(hangar, 1, 90, -98, 200); S(ctower, 0, -20, -92, 0); S(dish, 0, -52, -52, 200, .8); S(watert, 0, 47, -60, 180, .9); S(hut, 0, -33, -46, 24); S(hut, 1, 45, -34, -24); S(mast, 0, -84, -120); S(mast, 0, 34, -118)
    S(plane, 0, -38, -70, 60); S(plane, 0, -64, -72, 40); S(plane, 0, 66, -72, -60)
    for i, x, y, rz in ((1, -21, -40, 65), (0, -25, -36, 40), (1, 38, -26, 200), (0, 33, -20, 160), (1, -46, -36, 100)): S(truck, i, x, y, rz)
    [S(flood, 0, x, y, rz) for x, y, rz in ((-24, -50, 180), (-42, -44, 180), (-62, -60, 180), (38, -44, 180), (56, -52, 180))]; [S(crates, i % 3, x, y, rz) for i, (x, y, rz) in enumerate(((-17, -30, 20), (-30, -40, 80), (36, -32, 30), (-40, -52, 0)))]
# ---- around the city
def edge(a, k=1.): c, s = math.cos(a), math.sin(a); r = (abs(c / 366.) ** 2.4 + abs(s / 216.) ** 2.4) ** (-1 / 2.4) * k; return float(road(720)) + r * c, 800 + r * s
def way(name, pts, w=4.2, z=.62):   # a road over the land
    p = np.array(pts, float); t_ = np.gradient(p, axis=0); t_ /= np.linalg.norm(t_, axis=1)[:, None] + 1e-9; q = np.stack([-t_[:, 1], t_[:, 0]], 1); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); P = []; U = []
    for i in range(len(p)): e_ = [p[i] + q[i] * w * e for e in (-1, -.33, .33, 1)]; h = max(float(gz(*e)) for e in e_); P += [(e[0], e[1], h + z) for e in e_]; U += [((e + 1) / 2, d[i]) for e in (-1, -.33, .33, 1)]
    mesh(name, P, F=[(i * 4 + j, i * 4 + j + 4, i * 4 + j + 5, i * 4 + j + 1) for i in range(len(p) - 1) for j in range(3)], mat=_m["asphalt"], uv=U, smooth=True)
def field(k, x0, y0, r):   # a round green field, as they are in dry lands
    def f():
        n = N("field"); u = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(u); M = n.math; g = n("TexNoise", Vector=n.scale(n.pos(), .16), Scale=1., Detail=7.).outputs[0]; a = lin(("#5f7f34", "#8f9a45", "#466b33", "#b59a4d")[k % 4]); b = lin(("#7d9a45", "#b3b45c", "#6a8c40", "#cfb566")[k % 4]); ln = M("GREATER_THAN", M("FRACT", M("MULTIPLY", x, 13.)), .5); c = n.mix(n.rng(g, .3, .7), a, b); c = n.mix(M("MULTIPLY", ln, .22), c, lin("#5a4a2c")); c = n.mix(M("GREATER_THAN", M("FRACT", M("MULTIPLY", y, 1.)), .985), c, lin("#8a6f48")); return n.end(n("MixShader", i0=n.rng(M("ADD", x, M("MULTIPLY", M("SUBTRACT", g, .5), .05)), .985, .955), i1=n("BsdfTransparent"), i2=n("BsdfPrincipled", Base_Color=city3.shaded(n, c), Roughness=.95)))
    R_ = np.linspace(.02, 1, 14); A = np.linspace(0, TAU, 64, endpoint=False); P = [(x0 + r * q * math.cos(a), y0 + r * q * math.sin(a), 0) for q in R_ for a in A]; P = [(x, y, float(gz(x, y)) + .5) for x, y, _ in P]; mesh("field", P, F=[(j * 64 + i, (j + 1) * 64 + i, (j + 1) * 64 + (i + 1) % 64, j * 64 + (i + 1) % 64) for j in range(13) for i in range(64)], mat=once(("field", k % 4), f), uv=[(q, a / TAU * 4) for q in R_ for a in A], smooth=True)
def panel(i): fr = flat_("steel", "#7d848a", .45, .7); mesh("pv", [(-9, -1.4, .7), (9, -1.4, .7), (9, 1.4, 2.4), (-9, 1.4, 2.4)], F=[(0, 1, 2, 3)], mat=once("pv", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n.math("GREATER_THAN", n.math("FRACT", n.math("MULTIPLY", n.xyz(n.obj())[0], .55)), .94), lin("#15284f"), lin("#9aa6b5")), Roughness=.12, Coat_Weight=1.)))(N("pv"))), smooth=False); [cyl((x, 0, -1), (x, 0, 1.5), .10, fr, seg=6) for x in (-6, 0, 6)]
def mill(i): wt = flat_("white5", "#dcd8cf", .5); cyl((0, 0, -4), (0, 0, 66), 2.0, wt, 1.1, 16); box_((-1.5, -2.6, 65), (1.5, 4.6, 68), wt, .5)
def rotor(i):   # three wings, middle at 0
    wt = flat_("white5", "#dcd8cf", .5); spin((0, 0, 0), [(0, -1.4), (1.2, -.6), (1.2, .8), (0, 1.2)], wt, 16); L = []
    for a in (0, TAU / 3, 2 * TAU / 3): P = [(x, z, y) for y, w, tw in ((1, 1.0, .5), (7, 1.7, .35), (18, 1.2, .15), (32, .35, .02)) for x, z in ((-w * math.cos(tw), -w * math.sin(tw)), (w * math.cos(tw), w * math.sin(tw)))]; o = mesh("wing", P, F=[(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(3)], mat=wt, smooth=True); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .3; o.matrix_world = Matrix.Rotation(a, 4, "Y") @ Matrix.Identity(4)
MILLS = []
def around():
    rg = np.random.default_rng(44); r0 = float(road(720)); S = lambda f, i, x, y, rz=0., s=1., pre="b5": copy(shape(f"{pre}{f.__name__}{i}", lambda: f(i)), (x, y, float(gz(x, y)) + .35), rz, s, name="ctower"); clear = lambda x, y, w=11: y < 640 and abs(x - float(road(y))) < w
    way("ring", [edge(a, 1.055) for a in np.linspace(0, TAU, 181)], 5.)
    W = [(r0 - 386 - 950 * u, 800 + 60 * math.sin(u * 5) + 120 * u) for u in np.linspace(0, 1, 60)]; E = [(r0 + 386 + 950 * u, 790 - 70 * math.sin(u * 4.4) + 90 * u) for u in np.linspace(0, 1, 60)]; B = [(r0 + 40 + 70 * math.sin(u * 5), 1028 + 520 * u) for u in np.linspace(0, 1, 50)]; [way(q, p) for q, p in (("west", W), ("east", E), ("north", B))]; near = lambda x, y, w: any(math.hypot(x - a, y - b) < w for a, b in (*W, *E, *B))
    F_ = [(r0 - 520, 690, 62), (r0 - 655, 700, 58), (r0 - 560, 1010, 64), (r0 + 545, 905, 62), (r0 + 690, 915, 60), (r0 - 500, 560, 50), (r0 + 430, 1080, 55), (r0 - 330, 1090, 58), (r0 + 640, 640, 60)]; [field(k, *f) for k, f in enumerate(F_)]; nofield = lambda x, y, m=6: all(math.hypot(x - a, y - b) > r + m for a, b, r in F_); solar = lambda x, y: r0 + 335 < x < r0 + 560 and 545 < y < 700
    for j in range(5):   # rings of houses, fewer and fewer
        for a in np.arange(rg.uniform(0, .1), TAU, (.052, .058, .070, .10, .15)[j]):
            x, y = edge(a + rg.uniform(-.008, .008), 1.10 + .075 * j + rg.uniform(-.012, .012))
            if rg.random() < .10 + .09 * j or clear(x, y, 14) or near(x, y, 13) or not nofield(x, y) or solar(x, y): continue
            S(city3.house, int(rg.integers(0, 8)), x, y, math.degrees(a) + 90 + rg.uniform(-8, 8), rg.uniform(.9, 1.15), "c3"); [S((city3.treec, city3.palmc)[int(rg.random() < .4)], int(rg.integers(0, 4)), x + rg.uniform(-11, 11), y + rg.uniform(-11, 11), rg.uniform(0, 360), rg.uniform(.7, 1.3), "c3") for _ in range(2)]
    for q in range(420):   # trees and bushes, thinner to the outside
        a = rg.uniform(0, TAU); x, y = edge(a, 1.09 + .75 * rg.random() ** 1.7)
        if clear(x, y) or near(x, y, 8) or not nofield(x, y, 1) or solar(x, y): continue
        S((city3.treec, city3.palmc)[int(rg.random() < .25)], int(rg.integers(0, 4)), x, y, rg.uniform(0, 360), rg.uniform(.5, 1.1), "c3")
    [S(panel, 0, r0 + 350 + 21 * i, 560 + 8.5 * j, 0) for i in range(9) for j in range(15)]
    for P in (W, E, B): [S(city3.car, int(rg.integers(0, 6)), P[k][0] + 1.9, P[k][1] + 1.9 * (P is not B), 90 if P is not B else 0, 1., "c3") for k in rg.integers(1, 40, 12)]
    MILLS.clear()
    for i in range(16): x = (-1, 1)[i % 2] * rg.uniform(470, 980) + r0; y = rg.uniform(1130, 1500) + (i % 4) * 30; S(mill, 0, x, y); MILLS.append((x, y - 3.2, float(gz(x, y)) + 66.8, rg.uniform(0, 6)))
def wings(t):   # the wind wheels turn slowly
    me = shape("b5rotor", lambda: rotor(0))
    for x, y, z, p in MILLS: o = copy(me, (x, y, z), 0, name="rotor"); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(t * 1.1 + p, 4, "Y")
