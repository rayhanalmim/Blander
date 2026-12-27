"""The old kingdom, ten thousand years ago: a great square between columns, a palace on steps, a throne. Gold evening for the memory of the throne, dark for the night when the hand was lifted."""
from stage import *; from stage import _m; import halls, rich
from halls import shape
def stone(col="#e2b983", k=.35): return rich.m_cut(col)
def column():
    st_ = rich.m_cut("#e8c491", 1.6, 40., .8); gd = m_metal("#d9a03c", .25); box_((-1.1, -1.1, 0), (1.1, 1.1, .7), st_, .06); P = []
    n = 60; pr = [(1.0, .7), (1.0, .95), (.82, 1.05), (.80, 6.), (.70, 11.), (.95, 11.5), (1.2, 11.9)]; o = spin((0, 0, 0), pr, st_, 60)
    for v in o.data.vertices:
        a = math.atan2(v.co.y, v.co.x); r = 1 - .055 * max(0, math.sin(a * 15)) ** 2 * (1.1 < v.co.z < 11.2); v.co.x *= r; v.co.y *= r
    spin((0, 0, 0), [(.90, 1.02), (.95, 1.12), (.90, 1.22)], gd, 48); spin((0, 0, 0), [(.76, 11.0), (.84, 11.12), (.76, 11.24)], gd, 48); box_((-1.3, -1.3, 11.9), (1.3, 1.3, 12.5), st_, .08)
def beam_(): st_ = stone("#d8ad76"); gd = m_metal("#d9a03c", .25); box_((-3, -1.2, 12.5), (3, 1.2, 14.), st_, .08); box_((-3, -1.32, 13.0), (3, -1.2, 13.14), gd, .02); box_((-3, -1.5, 14.), (3, 1.5, 14.5), st_, .1); [box_((x - .28, -1.34, 13.25), (x + .28, -1.2, 13.85), gd, .03) for x in (-2, -.7, .7, 2)]
def banner(col="#9c1f2b"):
    P = []; U = []; F = []; m = 24
    for i in range(m + 1):
        for j in range(9): z = -7. * i / m; x = (j / 8 - .5) * 1.7; P.append((x, .16 * math.sin(z * 1.1 + x) * i / m, z - (.55 * (1 - abs(x) / .85) if i == m else 0))); U.append((j / 8, 1 - i / m))
    F = [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(m) for j in range(8)]; mesh("banner", P, F=F, mat=m_weave(col, 60.), uv=U, smooth=True); board((0, -.24, -2.4), 1.25, 1.25, m_sign("#e2ae45", .05, .35)); cyl((-1.0, 0, .02), (1.0, 0, .02), .05, m_metal("#d9a03c", .25), seg=12)
def blockhouse(seed):   # a house of the old city: cubes with flat roofs, small windows, a dome now and then
    rg = np.random.default_rng(seed); st_ = stone(("#e8c491", "#dba873", "#f0d9b0", "#cf9a68")[seed % 4], .3); dk = plain_("#3a2418", .8); gd = m_metal("#d9a03c", .25); bl = plain_("#2f7f8c", .4); z = 0.; w, d = rg.uniform(7, 11), rg.uniform(7, 10)
    for f in range(rg.integers(2, 5)):
        h = rg.uniform(3., 4.2); box_((-w / 2, -d / 2, z), (w / 2, d / 2, z + h), st_, .12); box_((-w / 2 - .2, -d / 2 - .2, z + h - .3), (w / 2 + .2, d / 2 + .2, z + h + .15), st_, .08)
        for s in (-1, 1): [box_((x - .45, s * d / 2 - .06, z + 1.1), (x + .45, s * d / 2 + .06, z + 2.5), dk, .02) for x in np.arange(-w / 2 + 1.2, w / 2 - .8, 2.1)]; [box_((s * w / 2 - .06, y - .4, z + 1.1), (s * w / 2 + .06, y + .4, z + 2.4), dk, .02) for y in np.arange(-d / 2 + 1.2, d / 2 - .8, 2.2)]
        z += h; w *= rg.uniform(.62, .95); d *= rg.uniform(.62, .95)
    if seed % 3 == 0: spin((0, 0, z), [(w * .42, 0), (w * .42, .8), (w * .40, 1.4), (w * .30, 2.4), (w * .16, 3.1), (0, 3.4)], bl if seed % 2 else gd, 40); cyl((0, 0, z + 3.3), (0, 0, z + 4.8), .08, gd, .02, 8)
def plaza():
    fl = rich.m_cut("#dcb587", 1.5, 2.2, 1., True); box_((-70, -150, -.4), (70, 60, 0), fl, 0); gd = m_metal("#d9a03c", .25)
    for x in (-17, 17):
        for i in range(14): copy(shape("column", column), (x, 6 - i * 6, 0)); copy(shape("beam", beam_), (x, 3 - i * 6, 0), 90 if x < 0 else -90)
        for i in range(7): copy(shape("banner" + ("r" if i % 2 else "b"), (lambda c: lambda: banner(c))("#9c1f2b" if i % 2 else "#1c4f7c")), (x - math.copysign(1.7, x), 3 - i * 12, 11.2), 90 if x > 0 else -90)
    rg = np.random.default_rng(9)
    for i in range(150):   # the city behind it climbs up the hills
        s = 1 if i % 2 else -1; far = rg.random() ** .8; y = rg.uniform(-190, 30) if i < 90 else rg.uniform(-260, -100); x = s * (29 + 150 * far) if i < 90 else rg.uniform(-120, 120); 
        if abs(x) < 26 and y > -118: continue
        copy(shape(f"block{i % 8}", (lambda q: lambda: blockhouse(q))(i % 8)), (x, y, max(0, (abs(x) - 45) * .28 + max(0, -y - 130) * .30)), rg.integers(0, 4) * 90 + rg.uniform(-8, 8), rg.uniform(.9, 1.5))
    # the gate at the far end
    g = stone("#d8ad76"); 
    for x in (-13, 13): box_((x - 5.5, -98, 0), (x + 5.5, -88, 26), g, .3); box_((x - 6.2, -98.6, 25), (x + 6.2, -87.4, 27.2), g, .2); [box_((x + q - .9, -98.4, 27), (x + q + .9, -87.6, 29), g, .1) for q in (-5, -1.7, 1.7, 5)]
    box_((-8, -97, 15), (8, -89, 21), g, .3); board((0, -88.9, 18), 5, 5, m_sign("#8a4a1c", .0, .5), (-1, 0, 0))
    # the palace steps and the throne at y = 0 .. 20, 6 m high
    for i in range(16): box_((-11 - (16 - i) * .25, -9 + i * .55, i * .38), (11 + (16 - i) * .25, 24, (i + 1) * .38), stone("#f0d2a0", .4), .04)
    box_((-60, 23, 0), (60, 30, 34), stone("#d8ad76"), .3); [copy(shape("column", column), (x, 19, 6), 0, 1.5) for x in (-22, -15, -8.5, 8.5, 15, 22)]; Y = 22.96; gd = m_metal("#d9a03c", .25); dk = plain_("#2a1810", .9)
    for z0, z1 in ((9.2, 11.4), (26.5, 29.2)): rich.frieze((-60, Y - .02), (60, Y - .02), z0, z1); [box_((-60, Y - .25, z - .14), (60, Y + .1, z + .14), gd, .04) for z in (z0 - .1, z1 + .1)]   # painted bands with golden edges
    for x in (-52, -44, -36, -29, 29, 36, 44, 52): box_((x - 2., Y - .1, 12.5), (x + 2., Y + .02, 22), dk, .02); [box_((x + s * 2.0 - .2, Y - .4, 12.3), (x + s * 2.0 + .2, Y + .1, 22.2), gd, .04) for s in (-1, 1)]; box_((x - 2.4, Y - .5, 22.1), (x + 2.4, Y + .1, 22.7), gd, .05)
    [copy(shape("banner" + c, (lambda q: lambda: banner(q))(h)), (x, Y - .5, 25.8), 0, 1.75) for x, c, h in ((-18.6, "r", "#9c1f2b"), (-11.8, "b", "#1c4f7c"), (11.8, "b", "#1c4f7c"), (18.6, "r", "#9c1f2b"))]
    board((0, Y - .15, 20), 9.5, 9.5, m_sign("#c98f2c", .1, .3)); box_((-3.2, Y - .3, 6), (3.2, Y + .02, 14.6), dk, .03); [box_((s * 3.2 - .35, Y - .6, 6), (s * 3.2 + .35, Y + .1, 15), gd, .06) for s in (-1, 1)]; box_((-3.9, Y - .7, 14.6), (3.9, Y + .1, 15.4), gd, .06)
    [copy(shape("firebowl", rich.firebowl), (s * x, y, z), 0, 1., name="bowl") for s in (-1, 1) for x, y, z in ((13.2, -10.5, 0), (14.6, 1.5, 0), (13.6, -26, 0), (13.6, -50, 0), (6.6, 6.5, 6.08))]
    [rich.frieze((x0, -87.96), (x1, -87.96), 9, 11.2) for x0, x1 in ((18.4, 7.6), (-7.6, -18.4))]
def thronechair():
    bk = plain_("#15100e", .25, .4, .6); gd = m_metal("#d9a03c", .25)
    for s in (-1, 1): box_((s * .62, -1.35, 6.08), (s * 1.06, .5, 7.02), bk, .05); box_((s * .58, -1.42, 7.0), (s * 1.10, .5, 7.10), gd, .03); ball("knob", (s * .84, -1.42, 7.04), .20, gd, 32)
def blackhand(at, t):   # the hand on the arm of the throne. It is quite black
    ink = once("ink", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.001, .001, .003, 1), Roughness=.62, Coat_Weight=.04)))(N("ink"))); a = Vector(at)
    def f():
        L = [((0, .10, .07), (.115, .14, .07)), ((0, .42, .10), (.095, .25, .085)), ((0, .85, .14), (.12, .30, .11))]
        for i, x in enumerate((-.085, -.030, .030, .085)): L += [((x * (1 + .4 * u), -.02 - .27 * math.sin(u * 1.7), .085 - .17 * max(0, u - .35) ** 1.3 * 1.9), .036 - .016 * u) for u in np.linspace(0, 1, 9)]
        L += [((.12 + .05 * u, .10 - .20 * u, .06 - .03 * u), .038 - .014 * u) for u in np.linspace(0, 1, 6)]; import deep; copy(deep.soft(L, "bh0", .012, 3, (), ink), (0, 0, 0))
    copy(shape("blackhand", f), a)
def crowd(p, t, ps, k=0., rows=(10, 72), dense=1., ids=("old1", "old2", "man1", "wom1", "man2", "wom2"), dark=False):
    rg = np.random.default_rng(14); K = {}
    for y in np.arange(rows[0], rows[1], 2.1 / dense):
        for x in np.arange(-14, 14.1, 1.75 / dense):
            if rg.random() < .10: continue
            i = ids[rg.integers(len(ids))]; X, Y = x + rg.uniform(-.4, .4), -y + rg.uniform(-.4, .4); w = min(1., max(0., k * 1.9 - .9 * rg.random() * (y / rows[1]))) if ps == "kneel" else k; q = round((1 - w) * 3) / 3 if ps == "kneel" else 0.
            copy(press(i, "kneel" if ps == "kneel" else ps, q)[0], (X, Y, 0), 180 + rg.uniform(-8, 8), rg.uniform(.93, 1.05))
def silent(p, t):   # the day somebody asked: everybody stands, nobody speaks. last: we look from the front at the last row
    rg = np.random.default_rng(23); ids = ("old1", "old2", "man1", "wom1", "man2", "wom2"); last = p["old"] == "last"
    for y in np.arange(14 if not last else 15.5, 60 if not last else 19., 1.9 if not last else 1.2):
        for x in np.arange(-13, 13.1, 1.45):
            X, Y = x + rg.uniform(-.35, .35), y + rg.uniform(-.3, .3)
            if last and abs(X) < 2.3: continue
            i = ids[rg.integers(6)]; copy(press(i, "shy" if rg.random() < .55 else "stand", 0.)[0], (X, -Y, 0), 180 + rg.uniform(-14, 14), rg.uniform(.94, 1.05))
    if last:
        for i in range(26): copy(press(ids[i % 6], "shy" if i % 3 else "stand", 0.)[0], (rg.uniform(-9, 9) + (1.7 if i % 2 else -1.7), -20.6 - 6.5 * rg.random(), 0), 180 + rg.uniform(-14, 14), rg.uniform(.94, 1.05))
    else: [copy(press("guard", "stand", 0.)[0], (x, -11.4 + .3 * (abs(x) > 5), 0), 0, 1.06) for x in np.arange(-10.5, 10.6, 1.9) if abs(x) > 2.2]
def make(d):
    plaza(); 
    if d["post"]["place"] == "throne": thronechair()
def throne_move(p, t, d, C, hd):
    w = world("belfast_sunset_puresky", rot=2.0, light=.50, show=.85, sat=1.2, tint=(1.05, .92, .80, 1)); sun((.75, .45, -.34), 4.2, (1, .70, .40), 1.); silent(p, t) if p.get("old") else (crowd(p, t, "kneel", p.get("kneel", 1.)), blackhand((-.84, -1.12, 7.11), t)); fog(C, [(40, .10), (80, .16), (150, .28), (230, .40)], (.62, .36, .18)); area("fillt", (0, -2, 14), (0, -30, 0), 12, (1, .85, .65), 1800); area("fillp", (0, 8, 26), (0, -34, 0), 26, (1, .80, .58), 16000)
