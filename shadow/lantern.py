"""Behind the second door: a city at night, full of lanterns, where everybody wears his face. The street, the tower, the whole city from above; also the same city in the morning."""
from stage import *; from stage import _m; import halls
from halls import shape
WALLS = ("#24485e", "#6a2c3a", "#2d5a4e", "#5b3a6b", "#7a4a26", "#2b3d6e"); SEE = {"on": 1.}
def paperlight(i=0):   # a paper window with light behind it. Its strength can be changed for the whole city
    def f(): n = N("paper"); p = n.obj(); x, y, z = n.xyz(p); a = n("TexNoise", Vector=n.scale(p, (1.2, 1.2, 1.2)), Scale=1.1, Detail=3.).outputs[0]; c = n.mix(a, ((1., .36, .07, 1), (1., .46, .12, 1), (1., .28, .08, 1))[i], (1., .60, .22, 1)); v = n("Value"); v.label = "city"; v.outputs[0].default_value = 1.; CITY.append(v); return n.end(n("Emission", Color=c, Strength=n.math("MULTIPLY", v.outputs[0], n.math("ADD", .35, n.math("MULTIPLY", a, 1.1)))))
    return once(("paper", i), f)
CITY = []
def eaves(w, d, z, h, over, mat, tiles=True):   # a roof that curls up at its corners
    n = 14; P = []; F = []; W_, D_ = w / 2 + over, d / 2 + over; m = 4 * n
    ring = [(-1 + 2 * i / n, -1) for i in range(n)] + [(1, -1 + 2 * i / n) for i in range(n)] + [(1 - 2 * i / n, 1) for i in range(n)] + [(-1, 1 - 2 * i / n) for i in range(n)]
    for j in range(9):
        u = j / 8
        for a, b in ring: c = (abs(a) * abs(b)) ** 3; r = 1 - .80 * u; P.append((a * W_ * r * (1 + .06 * c * (1 - u)), b * D_ * (1 - .92 * u) * (1 + .06 * c * (1 - u)), z + h * u ** 1.55 + .55 * c * (1 - u) ** 3))
    F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(8) for i in range(m)]; mesh("rooftop", P[8 * m:], F=[list(range(m))], mat=mat, smooth=False); o = mesh("roof", P, F=F, mat=mat, smooth=True, sharp=35); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .14; q.offset = -1
    if tiles:
        for a, b in ring[::1]:
            pts = [(a * W_ * (1 - .80 * u), b * D_ * (1 - .92 * u), z + h * u ** 1.55 + .55 * (abs(a) * abs(b)) ** 3 * (1 - u) ** 3 + .03) for u in np.linspace(0, 1, 6)]; [cyl(p, q_, .05, mat, seg=6) for p, q_ in zip(pts, pts[1:])]
    cyl((-W_ * .22, 0, z + h + .06), (W_ * .22, 0, z + h + .06), .13, mat, seg=10)
def lhouse(seed):   # front looks to -y at y = 0, width about 6
    rg = np.random.default_rng(100 + seed); w = 6.; d = 6.; col = WALLS[seed % 6]; wall = pbr("white_rough_plaster", .5, col, 1.1, 1.0, (.5, .9), .5, .01); wood = pbr("weathered_brown_planks", .6, ("#8a3a26", "#5a3424", "#a04a2c")[seed % 3], 1.1, 1.0, (.35, .7), .5, .005); roof = once(("lroof", seed % 3), lambda: m_metal(("#234a55", "#3a3f5c", "#5a3038")[seed % 3], .42)); gd = m_metal("#d9a03c", .3); lit = lambda: paperlight(int(rg.integers(3))); z = 0.; n = 2 + seed % 3
    for f in range(n):
        h = 3.3 if f == 0 else 2.9; o_ = 0 if f == 0 else .55 * (f % 2); y0 = -o_; box_((-w / 2, y0, z), (w / 2, d, z + h), wall, .03)
        for x in np.linspace(-w / 2, w / 2, 5): box_((x - .11, y0 - .10, z), (x + .11, y0 + .05, z + h), wood, .02)
        for zz in (z + .02, z + h - .24): box_((-w / 2 - .1, y0 - .13, zz), (w / 2 + .1, y0 + .05, zz + .22), wood, .02)
        for i in range(4):   # paper windows and doors with fine bars
            x0 = -w / 2 + i * w / 4 + .18; x1 = x0 + w / 4 - .36; za, zb = (z + .15, z + 2.45) if f == 0 and i % 2 == seed % 2 else (z + .95, z + 2.45)
            if rg.random() < .12: continue
            box_((x0, y0 - .03, za), (x1, y0 + .02, zb), lit(), 0); [box_((x - .018, y0 - .06, za), (x + .018, y0 - .02, zb), wood, 0) for x in np.linspace(x0, x1, 5)]; [box_((x0, y0 - .06, q - .018), (x1, y0 - .02, q + .018), wood, 0) for q in np.arange(za, zb + .01, .38)]
        if f == 1:   # a balcony
            box_((-w / 2, y0 - 1.0, z - .06), (w / 2, y0, z + .06), wood, .02); [box_((x - .03, y0 - .98, z), (x + .03, y0 - .92, z + .85), wood, 0) for x in np.linspace(-w / 2 + .05, w / 2 - .05, 15)]; box_((-w / 2, y0 - 1.02, z + .80), (w / 2, y0 - .88, z + .92), wood, .02)
        if f < n - 1 and (f + seed) % 2 == 0: eaves(w, 2.0, z + h - .1, .7, .55, roof)
        z += h
    eaves(w, d * .9, z, 2.0 + .3 * (seed % 2), 1.0, roof); [cyl((x, -.9, z - .15), (x, -.9, z - .55), .012, gd, seg=6) for x in (-2.6, 2.6)]
    if seed % 2: box_((-.9, -.75, 2.6), (.9, -.60, 3.2), wood, .02); board((0, -.77, 2.9), .5, .5, m_sign("#ffcf6a", .6))
def lanternm(i=0):   # a round paper lantern
    cols = ((1., .13, .03, 1), (1., .40, .05, 1), (1., .08, .14, 1), (.06, .70, .60, 1)); 
    def f(): n = N("lantern"); z = n.xyz(n.obj())[2]; r = n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", z, 62.))); v = n("Value"); v.outputs[0].default_value = 1.; CITY.append(v); return n.end(n("BsdfPrincipled", Base_Color=cols[i], Roughness=.6, Emission_Color=cols[i], Emission_Strength=n.math("MULTIPLY", v.outputs[0], n.math("ADD", .55, n.math("MULTIPLY", r, .75)))))
    def g(): m = once(("lan", i), f); gd = m_metal("#d9a03c", .3); o = ball("lan", (0, 0, 0), .30, m, 32); o.scale = (1, 1, .82); cyl((0, 0, .22), (0, 0, .29), .13, gd, seg=16); cyl((0, 0, -.22), (0, 0, -.29), .13, gd, seg=16); cyl((0, 0, -.29), (0, 0, -.62), .03, m, .055, 8)
    return shape(f"lantern{i}", g)
def garland(a, b, sag, n, t0=0):   # lanterns on a rope across the street
    a, b = Vector(a), Vector(b); P = [a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u))) for u in np.linspace(0, 1, 20)]; m = plain_("#20160f", .8); [cyl(p, q, .012, m, seg=5) for p, q in zip(P, P[1:])]
    for i in range(n): u = (i + .5) / n; o = copy(lanternm((i * 7 + t0) % 4), a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u) + .32)), 0, 1., name="lan")
def tower_():   # the thin high tower: rings of roofs, a stair around it, a blue light on top
    wall = pbr("white_rough_plaster", .4, "#3b3560", 1., 1., (.5, .9), .5, .01); wood = pbr("weathered_brown_planks", .6, "#8a3a26", 1.1, 1., (.35, .7), .5, .005); roof = m_metal("#234a55", .42); z = 0.; w = 9.
    for i in range(9): h = 7. - i * .35; box_((-w / 2, -w / 2, z), (w / 2, w / 2, z + h), wall, .1); [[box_((s * x - .5, -w / 2 - .06, z + 1.4), (s * x + .5, w / 2 + .06, z + h - 1.7), paperlight(i % 3), 0), box_((-w / 2 - .06, s * x - .5, z + 1.4), (w / 2 + .06, s * x + .5, z + h - 1.7), paperlight((i + 1) % 3), 0)] for x in (w * .15, w * .36) for s in (-1, 1)]; [box_((sx * w / 2 - .2, sy * w / 2 - .2, z), (sx * w / 2 + .2, sy * w / 2 + .2, z + h), wood, .03) for sx in (-1, 1) for sy in (-1, 1)]; eaves(w, w, z + h - .3, 1.5, 1.3, roof, False); tl = once("towlan", lambda: (lambda n: (lambda v: (setattr(v.outputs[0], "default_value", 1.), CITY.append(v), n.end(n("Emission", Color=(1., .42, .12, 1), Strength=n.math("MULTIPLY", v.outputs[0], 5.)))))(n("Value"))[-1])(N("towlan"))); gd = m_metal("#d9a03c", .3); W2 = w / 2 + 1.25; [ball("tl", (sx * W2, sy * W2, z + h - .75), .34, tl, 16) for sx in (-1, 1) for sy in (-1, 1)]; [ball("tl", (sx * W2 * u, -W2 - .1, z + h - .55), .16, tl, 10) for sx in (-1, 1) for u in (.0, .33, .66)]; [box_((-W2, s * W2 - .06, z + h - .34), (W2, s * W2 + .06, z + h - .20), gd, .02) for s in (-1, 1)]; [box_((-w / 2 - .5, -w / 2 - .7, z + .5), (w / 2 + .5, -w / 2 - .6, z + .62), gd, .01), box_((-w / 2 - .6, -w / 2 - .7, z - .02), (w / 2 + .6, -w / 2, z + .10), wood, .02)] if i else None; z += h; w *= .93
    st_ = m_metal("#d9a03c", .22); cyl((0, 0, z + 1.4), (0, 0, z + 5.), .16, st_, .05, 12); ball("top", (0, 0, z + 2.6), .45, st_, 20)
    return z
TOP = sum(7. - i * .35 for i in range(9))
def street_make(d):
    fl = pbr("cobblestone_floor_04", .42, "#7f8fae", .6, .75, (.12, .5), .7, .02); box_((-60, -30, -.3), (60, 140, 0), fl, 0)
    for s in (-1, 1):
        for i in range(11): o = copy(shape(f"lh{(i * 5 + (s > 0) * 3) % 6}", (lambda q: lambda: lhouse(q))((i * 5 + (s > 0) * 3) % 6)), (s * 5.2, -9 + i * 6.25, 0), -90 * s, name="house")
    for i in range(9): y = -5 + i * 5.2; garland((-4.6, y, 5.6 + .5 * (i % 2)), (4.6, y + 1.2 * (-1) ** i, 5.9), .9, 6, i)
    copy(shape("ltower", tower_), (0, 78, 0), 0, name="tower"); hill(d, 95, 300, 120)
    for i in range(5): copy(shape(f"lh{(i * 2 + 1) % 6}", (lambda q: lambda: lhouse(q))((i * 2 + 1) % 6)), (-12.6 + i * 6.3, -17.5, 0), 180, name="house")
    st_ = m_metal("#39424f", .4); box_((-2.6, -17.3, 0), (2.6, -16.4, 5.0), st_, .1); copy(shape("doorside", lambda: halls.door_panel(2.6, 3.4)), (0, -16.35, 0), 180, name="gate")
    for i in range(8):
        for s in (-1, 1): y = -6 + i * 6.25 + 3.1; box_((s * 4.45 - .04, y - .04, 0), (s * 4.45 + .04, y + .04, 2.5), pbr("weathered_brown_planks", .6, "#8a3a26", 1.1, 1., (.35, .7), .5, .005), .01); copy(lanternm((i + (s > 0)) % 3), (s * 4.45, y, 2.2), 0, 1.15, name="lan")
def hill(d, y0, y1, n, seed=3):   # houses that climb up the mountains around the city
    rg = np.random.default_rng(seed)
    for i in range(n): x = rg.uniform(-190, 190); y = rg.uniform(y0, y1); z = ground(x, y); copy(shape(f"lh{i % 6}", (lambda q: lambda: lhouse(q))(i % 6)), (x, y, z - 1.), rg.uniform(-40, 40), rg.uniform(1., 1.5), name="house")
def ground(x, y): r = math.hypot(x, y - 60); return max(0., (r - 120) * .42) + (6 * math.sin(x * .03) * math.cos(y * .025) if r > 120 else 0)
def city_make(d):   # the whole city from above; the tower stands in the middle, its top platform is at 0, 0, TOP
    import city4; city4.make(d); copy(shape("ltower", tower_), (0, 0, 0), 0, name="tower"); platform_()
def platform_():
    wood = pbr("weathered_brown_planks", .6, "#8a3a26", 1.1, 1., (.35, .7), .5, .005); fl = pbr("oak_wood_planks", .4, "#7a5a4a", .8, .9, (.15, .5), .4, .004); gd = m_metal("#d9a03c", .3); z = TOP + 1.3; box_((-5, -5, TOP - .4), (5, 5, z), fl, .05)
    for x in np.linspace(-4.8, 4.8, 9): [box_((x - .05, s * 4.8 - .05, z), (x + .05, s * 4.8 + .05, z + .95), wood, .01) for s in (-1, 1)]; [box_((s * 4.8 - .05, x - .05, z), (s * 4.8 + .05, x + .05, z + .95), wood, .01) for s in (-1, 1)]
    for s in (-1, 1): box_((-4.9, s * 4.8 - .08, z + .9), (4.9, s * 4.8 + .08, z + 1.02), wood, .02); box_((s * 4.8 - .08, -4.9, z + .9), (s * 4.8 + .08, 4.9, z + 1.02), wood, .02)
    [ball("k", (sx * 4.8, sy * 4.8, z + 1.2), .20, gd, 24) for sx in (-1, 1) for sy in (-1, 1)]; spin((0, 1.5, z), [(.55, 0), (.6, .08), (.42, .14), (.30, .5), (.36, .8), (.50, .86), (.50, .94), (0, .94)], pbr("white_rough_plaster", .8, "#6a6f8a", .8, 1., (.4, .8), .5, .01), 48)
def citylight(k):   # k: 1 all lamps on, 0 dark
    for v in list(CITY):
        try: v.outputs[0].default_value = k
        except ReferenceError: CITY.remove(v)
def swirl(C, t, k, z=230., eye_=.75):   # clouds; they turn round when he lifts his hand. k: 0 calm .. 1 a great wheel
    n = N("swirl"); p = n.obj(); x, y, _ = n.xyz(p); r = n("VectorMath", {"operation": "LENGTH"}, i0=p).outputs[1]; an = n.math("ARCTAN2", y, x); tw = n.math("SUBTRACT", an, n.math("MULTIPLY", n.math("DIVIDE", 260. * k, n.math("ADD", r, 60.)), 2.4)); tw = n.math("SUBTRACT", tw, t * .55 * k); q = n("CombineXYZ", X=n.math("MULTIPLY", n.math("COSINE", tw), n.math("MULTIPLY", r, .0085)), Y=n.math("MULTIPLY", n.math("SINE", tw), n.math("MULTIPLY", r, .0085)), Z=t * .03).outputs[0]
    a = n("TexNoise", Vector=q, Scale=1.15, Detail=11., Roughness=.58, Distortion=.5).outputs[0]; e = n.rng(a, .36, .70); li = .5 + .5 * math.sin(t * 2.3) * math.sin(t * 1.1 + 1); eye = n.rng(r, 150, 6); c = n.mix(e, (.010, .012, .035, 1), (.12, .15, .30, 1)); c = n.mix(n.math("MULTIPLY", eye, eye_ * k), c, (.35 + .4 * li, .55 + .5 * li, 1.2, 1)); f = n.rng(r, 900, 420); o = hidden(mesh("swirl", [(1400 * math.cos(b), 1400 * math.sin(b), 0) for b in np.linspace(0, TAU, 64, endpoint=False)], F=[list(range(64))], mat=n.end(n("MixShader", i0=n.math("MULTIPLY", f, .97), i1=n("BsdfTransparent"), i2=n("Emission", Color=c, Strength=1.))), smooth=False)); o.location = (0, 0, z)
    k > .05 and area("eye", (0, 0, z - 30), (0, 0, TOP), 40., (.45, .65, 1.), 120000 * eye_ * k * (.6 + .4 * li))
def nightsky(k=.35, sat=1.1, tint=(.55, .65, 1.3, 1)): return world("qwantani_night_puresky", rot=1.0, light=k, show=.8, sat=sat, tint=tint)
MASKS = ("man1", "wom1", "man2", "wom2", "mother")
def dancers(p, t, y0=7., y1=40.):   # the crowd with his face. how: dance | stop | run
    how = p.get("folk", "dance"); T0 = p.get("run0", 0.); rg = np.random.default_rng(31); d = t - T0
    for i in range(int(p.get("n", 74))):
        x, y = rg.uniform(-3.6, 3.6), y0 + (y1 - y0) * rg.random() ** 1.25; id = MASKS[i % 5]; ph = rg.random(); rz = rg.uniform(-50, 50); s = rg.uniform(.94, 1.05)
        if abs(x) < 1.0 and y < 11: x += 1.6 * (1 if i % 2 else -1)
        if how == "dance": k = int((t * .85 + ph) * 8) % 8 / 8; copy(press(id, "dance", k, True)[0], (x + .25 * math.sin(t * 2 + ph * 6), y + .25 * math.cos(t * 1.7 + ph * 5), .06 * abs(math.sin((t * .85 + ph) * TAU))), rz + 25 * math.sin(t * 1.3 + ph * 7), s)
        elif how == "stop" or d < .45 * ph: copy(press(id, "stand" if ph < .6 else "wow", 0. if ph < .6 else .5, True)[0], (x, y, 0), rz * .12, s)
        else: u = (d - .45 * ph) * 5.0; k = int(((d + ph) * 1.7) * 8) % 8 / 8; copy(press(id, "run", k, True)[0], (x + .4 * math.sin(ph * 9), y + u, 0), 180 + 14 * math.sin(ph * 20), s)
def petals(t, n=170, y1=34.):   # paper snow
    rg = np.random.default_rng(8); ms = [plain_(c, .6) for c in ("#ffd76a", "#ff7a5a", "#7fe0d0", "#fff1d6")]; me = shape("petal", lambda: mesh("p", [(-.04, -.025, 0), (.04, -.025, .01), (.04, .025, 0), (-.04, .025, .01)], F=[(0, 1, 2, 3)], mat=None, smooth=False))
    for i in range(n): x, y = rg.uniform(-4.3, 4.3), rg.uniform(-3, y1); z = (rg.uniform(0, 7) - .55 * t * rg.uniform(.7, 1.3)) % 7; o = bpy.data.objects.new("petal", me); bpy.context.scene.collection.objects.link(o); len(me.materials) or me.materials.append(ms[0]); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = ms[i % 4]; o.location = (x + .3 * math.sin(t * 1.3 + i), y, z); o.rotation_euler = (t * 2 + i, t * 1.4 + i * 2, i)
def street_move(p, t, d, C, hd):
    day = p.get("day", 0.); import places3 as p3; k = p.get("city", 1.); citylight(k * (1 - .8 * day))
    if day: world("kloofendal_48d_partly_cloudy_puresky", rot=1.1, light=.75, show=.9, sat=1.15, tint=(1.05, .96, .86, 1)); sun((-.55, -.75, -.42), 4., (1, .80, .56), 1.)
    else: nightsky(.30); swirl(C, t, 0., 240.); [area("lanl", (0, y, 5.2), (0, y, 0), 3.2, (1., .50, .22), 620 * k) for y in (-3, 4, 11, 19, 28, 38)]; area("towl", (0, 58, 3), (0, 78, 34), 7., (1., .52, .30), 26000 * k); area("towb", (-34, 40, 40), (0, 78, 30), 14., (.42, .55, 1.), 30000); area("moon", (-22, -8, 34), (0, 14, 0), 8., (.40, .58, 1.), 9000 + 60000 * max(0., .5 - k)); k < .4 and area("moon2", (3, 40, 20), (0, 6, 0), 6., (.42, .56, 1.), 14000 * (.4 - k))   # when the lanterns are out only the moon is left
    if p.get("folk"): dancers(p, t)
    if p.get("petals", 1.): petals(t)
    if p.get("dark"):   # the lanterns behind him go out one after another: a dark hand of shadow on the ground
        pass
    if p.get("maskof"): id, up = p["maskof"]; mask_on(pp.ALL[id], up)
    if p.get("maskof2"): id, up = p["maskof2"]; mask_on(pp.ALL[id], up)
    fog(C, [(18, .07), (36, .12), (70, .20), (130, .32)], (.16, .10, .20) if not day else (.70, .60, .52))
    if hd is not None: p3.beauty_(C, hd, p, W=.45, key=(1., .80, .58), rim=(.50, .68, 1.) if not day else (1., .85, .6))
def bottle(at, t, open_=0., k=1.):   # a storm in a bottle
    a = Vector(at); gl = glass("#d8f0ff"); o = spin(a, [(.0, .0), (.20, .0), (.23, .03), (.23, .34), (.19, .44), (.085, .52), (.075, .64), (.095, .66)], gl, 64); o.visible_shadow = False; ck = pbr("weathered_brown_planks", 3., "#b07a4a", 1., 1., (.5, .8), .4, .004)
    if open_ < .05: cyl(a + Vector((0, 0, .60)), a + Vector((0, 0, .72)), .07, ck, .082, 24)
    n = N("bottled"); p = n.obj(); x, y, z = n.xyz(p); r = n("VectorMath", {"operation": "LENGTH"}, i0=n("CombineXYZ", X=x, Y=y)).outputs[1]; an = n.math("ADD", n.math("ARCTAN2", y, x), n.math("ADD", n.math("MULTIPLY", z, 14.), t * 4.)); q = n("CombineXYZ", X=n.math("MULTIPLY", n.math("COSINE", an), 1.4), Y=n.math("MULTIPLY", n.math("SINE", an), 1.4), Z=n.math("MULTIPLY", z, 5.)); c = n("TexNoise", Vector=q, Scale=1.6, Detail=8., Distortion=.8).outputs[0]; li = .5 + .5 * math.sin(t * 5.) * math.sin(t * 2.1)
    m = n.end(n("MixShader", i0=n.rng(c, .34, .62, 0, .95), i1=n("BsdfTransparent"), i2=n("Emission", Color=n.mix(n.rng(c, .5, .75), (.06, .12, .32, 1), (.55, .85, 1.3, 1)), Strength=(.8 + 1.4 * li) * k))); s = spin(a + Vector((0, 0, .02)), [(.0, .0), (.19, .01), (.205, .30), (.16, .42), (.07, .50), (0, .52)], m, 48); s.visible_shadow = False
    l = bpy.data.lights.new("bl", "POINT"); l.energy = (38 + 60 * li) * k; l.color = (.42, .68, 1.); l.shadow_soft_size = .15; o = bpy.data.objects.new("bl", l); bpy.context.scene.collection.objects.link(o); o.location = a + Vector((0, -.05, .3)); hidden(cards("bglow", blob(2.4), [(a + Vector((0, .1, .3)), Vector((1.2, 0, 0)), Vector((0, 0, 1.2)), (.16, .36, .9))], .5 * k))
def stormout(at, t, k):   # the storm leaves the bottle and climbs to the clouds
    a = Vector(at); n = N("spout"); u = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(u); q = n("CombineXYZ", X=n.math("ADD", n.math("MULTIPLY", x, 5.), n.math("ADD", n.math("MULTIPLY", y, 9.), -t * 1.6)), Y=n.math("SUBTRACT", n.math("MULTIPLY", y, 14.), t * 2.2)); c = n("TexNoise", Vector=q, Scale=1., Detail=8., Distortion=.6).outputs[0]; m = n.end(n("MixShader", i0=n.math("MULTIPLY", n.rng(c, .40, .66), n.rng(y, k + .001, k - .10)), i1=n("BsdfTransparent"), i2=n("Emission", Color=n.mix(n.rng(c, .5, .75), (.10, .20, .5, 1), (.6, .9, 1.4, 1)), Strength=1.3))); P = []; U = []; F = []; h = 165.
    for i in range(61): v = i / 60; z = h * v ** 1.8; r = .07 + 15. * v ** 2.2; P += [(a.x + r * math.cos(b) + 3 * v * math.sin(v * 7 + t * 2), a.y + r * math.sin(b) + 3 * v * math.cos(v * 6 + t * 1.7), a.z + z) for b in np.linspace(0, TAU, 40)]; U += [(j / 39, v) for j in range(40)]
    F = [(i * 40 + j, i * 40 + j + 1, (i + 1) * 40 + j + 1, (i + 1) * 40 + j) for i in range(60) for j in range(39)]; hidden(mesh("spout", P, F=F, mat=m, uv=U, smooth=True))
def claw_():   # a great open hand: fingers point to +z and are spread like a fan, its back looks to +y
    L = [((x, 0, z), (5.4, 3.4, 6)) for x in (-6.5, -2.2, 2.2, 6.5) for z in (-6, 1, 7)] + [((0, .8, -11), (7.5, 4.2, 7)), ((0, 1, -17), (5.4, 4.2, 7))] + [((0, 1.4 + u * 10, -20 - u * 110), 5.2 + 9 * u) for u in np.linspace(0, 1, 26)]
    def finger(b, ang, ln, r, bend_):   # three bones with thick joints and a sharp end
        p = np.array(b, float); a = 0.
        for k, l in enumerate((.42, .32, .30)):
            a += bend_ * (.5 + .5 * k); v = np.array((math.sin(ang) * math.cos(a), -math.sin(a), math.cos(ang) * math.cos(a))); n = 9
            for q in range(n): u = q / n; w = r * (1 - .16 * k) * (1.12 - .30 * math.sin(math.pi * u)) * (1 if k < 2 else 1 - .80 * u); L.append((tuple(p + v * ln * l * u), w))
            p = p + v * ln * l
    for x, a, ln in ((-8.4, -.36, 27), (-3., -.12, 33), (2.8, .10, 32), (8.2, .34, 25)): finger((x, 0, 9), a, ln, 2.7, .26)
    finger((9.5, -1, -7), 1.02, 23, 3.0, .22); return L
def darkhand(p, t):   # memory: a huge dark hand comes down from the clouds and moves over the roofs, every light under it goes out
    import deep; k = p["hand"]; ink = once("ink2", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.006, .004, .014, 1), Roughness=.62, Coat_Weight=.12, Coat_Roughness=.5, Normal=n("Bump", Strength=.7, Distance=2., Height=n("TexNoise", Vector=n.scale(n.obj(), (1., 1., .35)), Scale=.35, Detail=8.).outputs[0]).outputs[0])))(N("ink2"))); me = deep.soft(claw_(), "darkhand", .7, 4, (("CLOUDS", 5., .9),), ink); o = copy(me, (0, 0, 0), name="darkhand")
    F = Vector((-.30 + .10 * math.sin(t * .8), -.50, -.80)).normalized(); B = Vector((-.05, -.8, .5)); B = (B - F * B.dot(F)).normalized(); X = B.cross(F); R = Matrix((X, B, F)).transposed(); o.matrix_world = Matrix.Translation((135 - 130 * k, 118, 118 - 14 * k + 3 * math.sin(t))) @ R.to_4x4() @ Matrix.Scale(2.5, 4); area("handrim", (60, 320, 210), o.location, 70., (.50, .55, 1.), 1500000)
def city_move(p, t, d, C, hd):
    import places3 as p3; day = p.get("day", 0.); k = p.get("city", 1.); citylight(k * (1 - .85 * day))
    if day: world("belfast_sunset_puresky", rot=.4, light=.7, show=.95, sat=1.1, tint=(1.1, .98, .92, 1)); sun((-.55, -.5, -.30), 4.2, (1, .78, .52), 1.)
    else: nightsky(.38 + .1 * p.get("storm", 0)); swirl(C, t, p.get("storm", 0.)); area("moon", (-160, -120, 260), (0, 60, 20), 60., (.38, .55, 1.), 900000 * (1. if k > .5 else .8))
    if p.get("bottle"): bottle((0, 1.5, TOP + 2.24), t, p.get("open", 0.), 1 - .8 * p.get("open", 0.))
    if p.get("open", 0.) > .02: stormout((0, 1.5, TOP + 2.85), t, min(1., p["open"] * 1.02))
    if p.get("hand") is not None: darkhand(p, t)
    if p.get("thread"): thread(p["thread"], p.get("tk", 1.), .010, t)
    fog(C, [(140, .06), (240, .10), (360, .16), (520, .26)], (.13, .10, .22) if not day else (.85, .66, .50))
    if hd is not None: p3.beauty_(C, hd, p, W=.45, key=(1., .80, .58), rim=(.50, .72, 1.))
def nightover(p):   # the wave of darkness: which part of the city still has light
    pass
