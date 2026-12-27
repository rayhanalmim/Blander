"""Behind the long windows of the corridor: rooms where strange things are kept. A crystal that glows, a red tree, a small moon in a ring, an old ship, a machine. All made here."""
from stage import *
import halls
KINDS = ("crystal", "tree", "moon", "ship", "machine"); LIGHT = dict(crystal=((.55, .35, 1.), 240), tree=((1., .80, .55), 330), moon=((.55, .80, 1.), 260), ship=((.30, .95, .80), 260), machine=((1., .55, .25), 260))
D = 5.2   # how deep a room is
def cell(kind):   # the window is at x = 0 and y 0 .. 4, the room goes to +x
    wt = m_white(("#8f9aa8", "#b8a98c", "#6c7888", "#4d6f70", "#7c6f66")[KINDS.index(kind)], .5); dk = m_metal("#323b47", .4); st = m_metal("#8a94a4", .28); c = LIGHT[kind][0]; h_ = "#" + "".join("%02x" % int(255 * v ** (1 / 2.2)) for v in c); li = m_glow(h_, 5.); Y0, Y1 = -1.95, 5.95
    box_((.3, Y0, -.1), (D, Y1, 0), dk, 0); box_((D, Y0, 0), (D + .1, Y1, 4.2), wt, 0); [box_((.3, y, 0), (D, y + .04, 4.2), wt, 0) for y in (Y0, Y1 - .04)]; box_((.3, Y0, 4.2), (D, Y1, 4.3), dk, 0); [box_((D - .10, y, .2), (D, y + 1.05, z1), wt, .04) for y in np.arange(Y0 + .1, Y1 - 1, 1.2) for z1 in (4.0,)]; [box_((D - .12, y, .4), (D - .10, y + .05, 3.9), li, 0) for y in np.arange(Y0 + 1.2, Y1 - .2, 1.2)]
    [cyl((x, Y0, z), (x, Y1, z), r, mt, seg=12) for x, z, r, mt in ((4.7, 3.7, .12, st), (4.4, 3.85, .07, m_metal("#c07a45", .3)), (1.0, 3.9, .09, dk))]; area_ = mesh("top", [(1.2, -1., 4.12), (4.2, -1., 4.12), (4.2, 5., 4.12), (1.2, 5., 4.12)], F=[(3, 2, 1, 0)], mat=li, smooth=False)
    for q, x in ((-1.55, 1.0), (Y1 - .4, 1.0)):   # shelves with glass jars at both ends
        for y_ in (q,): [box_((.6, y_ - .02 if q < 0 else y_ - .30, z), (4.9, y_ + .34 if q < 0 else y_ + .02, z + .05), st, .01) for z in (.5, 1.25, 2.0, 2.75)]; [(cyl((X, y_ + (.16 if q < 0 else -.14), z), (X, y_ + (.16 if q < 0 else -.14), z + .42), .12, m_glow((h_, "#ffb155", "#6fffb0", "#7fd0ff")[int(X * 7 + z * 5) % 4], .9), seg=12), cyl((X, y_ + (.16 if q < 0 else -.14), z + .42), (X, y_ + (.16 if q < 0 else -.14), z + .50), .13, dk, seg=12)) for z in (.55, 1.30, 2.05) for X in np.arange(.9, 4.8, .42) if int(X * 13 + z * 7) % 4]
    for v, (x, y, k) in enumerate(((2.9, 2., 1.), (1.75, -.05, .70), (1.75, 4.05, .70))):
        b = set(bpy.data.objects); thing(kind, v, wt, dk, st, li); M = Matrix.Translation((x, y, 0)) @ Matrix.Scale(k, 4); [setattr(o, "matrix_world", M @ o.matrix_world) for o in bpy.data.objects if o not in b]
def thing(kind, v, wt, dk, st, li):   # one of the things they keep, on its round stand, at 0, 0, 0
    m = Vector((0, 0, 0)); bpy.context.view_layer.update()
    spin(m, [(1.55, 0), (1.55, .10), (1.40, .16), (1.40, .26), (1.15, .32), (0, .32)], dk, 48); spin(m + Vector((0, 0, .11)), [(1.56, 0), (1.60, .03), (1.56, .06)], li, 48); rg = np.random.default_rng(KINDS.index(kind) + 5 + v)
    if kind == "crystal":
        g = once("crys", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin("#7a4be0"), Roughness=.08, Coat_Weight=1., Emission_Color=n.mix(n("TexNoise", Vector=n.obj(), Scale=1.6, Detail=4.).outputs[0], lin("#4a1fd0"), lin("#d8a8ff")), Emission_Strength=1.7)))(N("crys")))
        for i in range(13):
            a, t_ = rg.uniform(0, TAU), rg.uniform(.05, .75) if i else 0.; ln = 2.1 if i == 0 else rg.uniform(.6, 1.5); r = .26 if i == 0 else rg.uniform(.09, .19); d = Vector((math.cos(a) * math.sin(t_), math.sin(a) * math.sin(t_), math.cos(t_))); p = m + Vector((0, 0, .25)) + Vector((d.x, d.y, 0)) * .35; cyl(p, p + d * ln * .8, r * .8, g, r, 6); cyl(p + d * ln * .8, p + d * ln, r, g, .01, 6)
        for a in np.arange(0, TAU, TAU / 3): v = Vector((math.cos(a), math.sin(a), 0)); cyl(m + v * 1.25 + Vector((0, 0, .3)), m + v * 1.35 + Vector((0, 0, 1.9)), .06, st, seg=10); cyl(m + v * 1.35 + Vector((0, 0, 1.9)), m + v * .75 + Vector((0, 0, 2.1)), .05, st, .02, 10)
    if kind == "tree":
        import city4; b = set(bpy.data.objects); city4.tree4(0); M = Matrix.Translation(m + Vector((0, 0, .35))) @ Matrix.Scale(.50, 4); [setattr(o, "matrix_world", M @ o.matrix_world) for o in bpy.data.objects if o not in b]; spin(m + Vector((0, 0, .3)), [(1.12, 0), (1.12, .12), (1.0, .16), (0, .24)], plain_("#4b3a28", .95), 40)
        lf = plain_("#d8502c", .8); [board(m + Vector((rg.uniform(-1.6, 1.9), rg.uniform(-1.9, 1.9), .012 if abs(1) else 0)), .10, .07, lf, (math.cos(i), math.sin(i), 0), (-math.sin(i), math.cos(i), 0)) for i in range(46)]
    if kind == "moon":
        k = once("cmoon", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.obj(), Scale=1.3, Detail=9.).outputs[0], lin("#6f7686"), lin("#e8e6dc")), Roughness=.9, Emission_Color=lin("#cfe0ff"), Emission_Strength=.22, Normal=n("Bump", Strength=.9, Distance=.12, Height=n("TexVoronoi", Vector=n.obj(), Scale=2.6).outputs["Distance"]).outputs[0])))(N("cmoon"))); q = m + Vector((0, 0, 1.75)); r = .82; spin(q, [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(.001, math.pi - .001, 32)], k, 48)
        for t_, R_ in ((.35, 1.12), (-.5, 1.24)): o = spin((0, 0, 0), [(R_, -.05), (R_ + .07, -.05), (R_ + .07, .05), (R_, .05), (R_, -.05)], st, 72); o.matrix_world = Matrix.Translation(q) @ Matrix.Rotation(t_, 4, "X") @ Matrix.Rotation(t_ * .8, 4, "Y")
        [cyl(m + Vector((0, s * 1.3, .2)), m + Vector((0, s * 1.27, 1.75)), .07, st, seg=12) for s in (-1, 1)]
    if kind == "ship":   # a ship as long as a car, held by two arms
        wd_ = pbr("weathered_brown_planks", 1.2, "#8a5a3a", 1.1, 1., (.35, .7), .5, .005); sl = plain_("#d9ccb0", .9); P = []; n = 17
        for i in range(n):
            u = i / (n - 1) * 2 - 1; w = .46 * (1 - abs(u) ** 2.8) + .015; z = .72 + .34 * abs(u) ** 2.6; P += [(m.x - w, m.y + u * 1.75, z + .35), (m.x - w * .8, m.y + u * 1.70, z), (m.x, m.y + u * 1.5, z - .30), (m.x + w * .8, m.y + u * 1.70, z), (m.x + w, m.y + u * 1.75, z + .35)]
        mesh("hull", P, F=[(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n - 1) for j in range(4)] + [(i * 5, i * 5 + 5, i * 5 + 9, i * 5 + 4) for i in range(n - 1)], mat=wd_, smooth=False)
        for y, h in ((-.85, 2.0), (.1, 2.4), (1.0, 1.7)):
            cyl((m.x, m.y + y, .9), (m.x, m.y + y, .9 + h), .035, wd_, .02, 8)
            for a, b, w in ((.35, .95, .72), (1.05, 1.6, .55)):
                if b < h: mesh("sail", [(m.x + w * (x - .5) * 2 , m.y + y + .20 * math.sin(math.pi * v) * (1 - (2 * x - 1) ** 2 * .4), .9 + a + (b - a) * v) for v in np.linspace(0, 1, 6) for x in np.linspace(0, 1, 7)], F=[(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(5) for j in range(6)], mat=sl, smooth=True); cyl((m.x - w, m.y + y, .9 + b), (m.x + w, m.y + y, .9 + b), .02, wd_, seg=6)
        [cyl(m + Vector((0, y, .25)), m + Vector((0, y, .62)), .09, st, seg=12) for y in (-.8, .8)]
    if kind == "machine":
        import hall2; b = set(bpy.data.objects); hall2.tower(); M = Matrix.Translation(m) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Scale(.47, 4); [(setattr(o, "matrix_world", M @ o.matrix_world)) for o in list(bpy.data.objects) if o not in b]
        for y in (-1.9, 1.9): box_((-.4, y - .35, 0), (.8, y + .35, 2.7), dk, .04); [box_((-.42, y - .28, z), (-.40, y - .28 + .08 * (1 + (j * 3) % 6), z + .03), m_glow(("#7fd0ff", "#ffb155", "#6fffb0")[j % 3], 3.), 0) for j, z in enumerate(np.arange(.4, 2.5, .13))]
def milky(kind):   # glass that only lets the coloured light through
    def f():
        n = N("milk"); x, y, z = n.xyz(n.obj()); c = LIGHT[kind][0]; e = n.math("MULTIPLY", n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", y, 2.)), 1.9, .4, .45, 1.), n.rng(z, .5, 2.6, .55, 1.)); a = n("TexNoise", Vector=n.obj(), Scale=.7, Detail=3.).outputs[0]
        return n.end(n("Emission", Color=(*(v ** 1.25 for v in c), 1), Strength=n.math("MULTIPLY", e, n.rng(a, .3, .7, .62, .92))))
    return once(("milk", kind), f)
def put(side, w, y, j, milk=False):   # side: -1 left wall, 1 right wall
    kind = KINDS[(j * 2 + 1) % 5]
    if milk: copy(halls.shape("milk_" + kind, lambda: board((0, 2.14, 1.86), 3.3, 2.3, milky(kind), (0, -1, 0))), (w / 2 + .035, y, 0), 0, name="bay"); return
    me = halls.shape("cell_" + kind, lambda: cell(kind)); copy(me, (side * (w / 2 + .02), y if side > 0 else y + 4., 0), 0 if side > 0 else 180, name="bay")
    c, W = LIGHT[kind]; x = side * (w / 2 + 2.4); area("cell", (x - side * .6, y + 2, 4.0), (x, y + 2, 0), 3.4, c, W * 1.5, spread=math.radians(150))
