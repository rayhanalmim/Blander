"""Things of film 5 that move: the horse in his hand, the cloth over it, cows, plates, mirror shields, feather, fingers of a giant, dust, splashes."""
from ships6 import *
from horse6 import *
from giants5 import fastskin
PROTO = {}
def proto(key, make):   # many objects kept as one group; every use is one light copy
    try: ok = len(PROTO[key].objects) > 0
    except (KeyError, ReferenceError): ok = False
    if not ok:
        b0 = set(bpy.data.objects); make(); new = [o for o in bpy.data.objects if o not in b0]; c = bpy.data.collections.new("px_" + str(key)); c.use_fake_user = True
        for o in new:
            [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o)
        PROTO[key] = c
    return PROTO[key]
def use(key, make, M, name="px"): o = bpy.data.objects.new(name, None); o.instance_type = "COLLECTION"; o.instance_collection = proto(key, make); bpy.context.scene.collection.objects.link(o); o.matrix_world = M; return o
def hmat(q):   # q: at (x y z metres), rz, rx, ry (degrees), s: size
    x, y, z = q["at"]; R = lambda a, e: Matrix.Rotation(math.radians(q.get(a, 0.)), 4, e); M = Matrix.Translation((x, y, z)) @ R("rz", "Z") @ R("rx", "X") @ R("ry", "Y") @ Matrix.Scale(q.get("s", 1.), 4)
    return Matrix(q["m"]) if q.get("m") else M
def horse7(q, t, d, C):   # the horse in one of its states. door 0 / 1, eye: green light inside
    M = hmat(q); dr = q.get("door", 0.); k = round(dr * 6) / 6; g = q["at"][2] < 7.; use(("horse", k, g), lambda: horse(Matrix.Identity(4), k, pull=g), M, "horse7"); lit = q.get("lit", 0.)
    if lit: l = bpy.data.lights.new("hlamp", "POINT"); l.color = q.get("col", (1., .62, .28)); l.energy = 260 * lit; l.shadow_soft_size = .15; o = bpy.data.objects.new("hlamp", l); bpy.context.scene.collection.objects.link(o); o.location = M @ Vector((-.5, -.2, 5.2))
# ---------- a big old sail lies over the horse
def cloth7(q, t, d, C):   # k: 0 it lies there .. 1 it is pulled up and away (to: where the hand holds it)
    M = hmat(q); k = q.get("k", 0.); key = "horsebvh"
    n = 230; X, Y = np.meshgrid(np.linspace(-5.6, 5.6, n), np.linspace(-8.6, 6.8, n), indexing="ij"); hx, hy = 11.2 / (n - 1), 15.4 / (n - 1)
    if key not in PROTO:   # the cloth lies on the real horse: ears, neck, back and wheels can be seen under it
        b0 = set(bpy.data.objects); horse(Matrix.Identity(4), 0., pull=False); bpy.context.view_layer.update(); H = np.full((n, n), -.0); from mathutils.bvhtree import BVHTree
        for o in [o for o in bpy.data.objects if o not in b0]:
            if o.type != "MESH": continue
            m = o.matrix_world; me = o.data; V_ = [m @ v.co for v in me.vertices]; bv = BVHTree.FromPolygons(V_, [tuple(f.vertices) for f in me.polygons])
            for a in range(n):
                for c in range(n):
                    q_ = bv.ray_cast(Vector((X[a, c], Y[a, c], 30.)), Vector((0, 0, -1)))
                    if q_[0] is not None: H[a, c] = max(H[a, c], q_[0].z)
        drop([o for o in bpy.data.objects if o not in b0]); B0 = ndimage.gaussian_filter(ndimage.grey_dilation(H, size=(5, 5)), 1.2) + .05; Z = B0.copy(); sl = lambda z: np.where(z > 2.2, 4.4, np.where(z > .9, 2.2, .9))
        for _ in range(150): Z = np.maximum(B0, np.maximum.reduce([np.roll(Z, 1, 0) - sl(Z) * hx, np.roll(Z, -1, 0) - sl(Z) * hx, np.roll(Z, 1, 1) - sl(Z) * hy, np.roll(Z, -1, 1) - sl(Z) * hy]))
        for _ in range(70): Z = np.maximum(B0, .25 * (np.roll(Z, 1, 0) + np.roll(Z, -1, 0) + np.roll(Z, 1, 1) + np.roll(Z, -1, 1)))   # it hangs tight between the high places
        PROTO[key] = (ndimage.gaussian_filter(Z, .9), ndimage.gaussian_filter(Z, 9.))
    Z, Zs = (z.copy() for z in PROTO[key]); g1, g2 = np.gradient(Zs, hx, hy); st_ = np.hypot(g1, g2); nx, ny = -g1 / (st_ + .05), -g2 / (st_ + .05); f_ = np.clip((st_ - .5) / 2.2, 0, 1) * np.clip(1.25 - Z / 9.5, .25, 1); a = np.arctan2(X, (Y + .8) * .62); w_ = np.sin(a * 21 + 2.2 * np.sin(a * 5) + .25 * Z); fo = f_ * (.24 * np.sign(w_) * np.abs(w_) ** .7 + .10 * np.sin(a * 47 + 3 * np.sin(a * 7) - .4 * Z)); wr = (1 - f_) * .035 * np.sin(X * 2.3 + 3 * np.sin(Y * 1.1)) * np.sin(Y * 1.9 + 2 * np.sin(X * .9)); X2 = X + nx * (fo + .10 * f_); Y2 = Y + ny * (fo + .10 * f_); Z = np.maximum(Z + wr + .06, .05 + .07 * (1 + np.sin(a * 23)) * np.clip(1.2 - Z, 0, 1))
    G = np.stack([X2, Y2, Z], -1)
    if k > 0:   # the hand takes it at the back and pulls: the nearer to the hand, the earlier it goes
        h = np.array(M.inverted() @ Vector(q["to"])); D = np.linalg.norm(G - A((0, 2.0, 8.)), axis=2) / 12.; s_ = np.clip(k * 1.9 - D * .9, 0, 1); s_ = s_ * s_ * (3 - 2 * s_); T = h + (G - A((0, 2., 8.))) * A((.30, .34, .55)) - np.stack([0 * D, 0 * D, D * 5.5], -1) + np.stack([np.sin(D * 9 + t * 5) * .5, np.cos(D * 8 + t * 4) * .5, 0 * D], -1); G = G * (1 - s_[..., None]) + T * s_[..., None] + np.stack([0 * D, 0 * D, np.sin(s_ * math.pi) * 1.2], -1)
    i0 = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); o = mesh("cover", G.reshape(-1, 3), F=np.stack([i0, i0 + 1, i0 + n + 1, i0 + n], 1)[:, ::-1], mat=m_sail6("stripe", "#2c5fa8", "#efe2c4") if q.get("blue") else m_cover(), uv=np.stack([X / 12.8 + .5, Y / 15.4 + .5], -1).reshape(-1, 2), smooth=True, M=M); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .05
def m_cover():   # heavy brown sail cloth with patches
    def f():
        n = N("cover7"); u = uvc(n); x, y, _ = n.xyz(u); p = n.obj(); a = n("TexNoise", Vector=n.scale(p, .5), Scale=1., Detail=8., Roughness=.65).outputs[0]; w = n("TexWave", Vector=n.scale(u, (150., 0, 0)), Scale=1.).outputs[1]; w2 = n("TexWave", Vector=n.scale(u, (0., 180., 0)), Scale=1.).outputs[1]; br = n("TexBrick", {"offset": .4}, Vector=n.scale(u, 7.), Color1=lin("#a98255"), Color2=lin("#c9a878"), Mortar=lin("#6a4c2c"), Scale=1., Mortar_Size=.012, Brick_Width=1.1, Row_Height=.8).outputs; c = n.mix(n.math("MULTIPLY", n.rng(a, .4, .7), .5), br["Color"], lin("#7d5f3c")); return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=.92, Sheen_Weight=.3, Normal=n("Bump", Strength=.5, Distance=.03, Height=n.math("ADD", n.math("MULTIPLY", n.math("ADD", w, w2), .2), n.math("MULTIPLY", br["Fac"], .8)))))
    return once("cover7", f)
def pocket7(q, t, d, C):   # the edge of Wexby's breast pocket, a man can stand in it
    def make():
        wl = once("pocketwool", lambda: (lambda n: fin(n, n("BsdfPrincipled", Base_Color=lin("#0b0c12"), Roughness=.85, Sheen_Weight=.3, Normal=n("Bump", Strength=.5, Distance=.03, Height=n.math("ADD", n("TexWave", Vector=n.scale(n.obj(), (11., 11., 11.)), Scale=1., Distortion=.3).outputs[1], n("TexNoise", Vector=n.scale(n.obj(), 30.), Scale=1., Detail=4.).outputs[0])))))(N("pocketwool"))); u, v = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(0, 1, 16), indexing="ij"); P = np.stack([u * 2.1, (-.42 - .16 * np.cos(u * math.pi / 2)) * np.sin(np.clip(v * 1.15, 0, 1) * math.pi / 2) ** .8 + .45 * (1 - v) ** 2 + .42 * np.abs(u) ** 6, -.45 + v * 1.40 + .10 * (1 - u ** 2) * v], -1); i = (np.arange(59)[:, None] * 16 + np.arange(15)[None]).ravel(); o = mesh("pocket", P.reshape(-1, 3), F=np.stack([i, i + 16, i + 17, i + 1], 1), mat=wl, smooth=True); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .16; m = o.modifiers.new("b", "SUBSURF"); m.levels = m.render_levels = 1
        for v_, r in ((.985, .045), (.80, .016)): z = -.45 + v_ * 1.40; tube([(a * 2.1, -.42 - .16 * math.cos(a * math.pi / 2) + .42 * abs(a) ** 6 - (.10 if r < .03 else .02), z + .10 * (1 - a * a) * v_) for a in np.linspace(-.99, .99, 40)], r, plain_("#6d7196", .4), 8, "welt")
    use("pocket", make, hmat(q), "pocket")
def seat7(q, t, d, C):   # a board on two ropes: the general stands on it in front of the big eye. at: where his feet are
    def make():
        w = wood5("#9a6a3c", 1.); r = rope5(); rg = rgf(4); [box_((-.85, y - .115, -.10), (.85, y + .115, -.02 - .012 * (i % 2)), w, .02) for i, y in enumerate((-.24, 0, .24))]; [box_((x - .07, -.40, -.19), (x + .07, .40, -.10), w, .02) for x in (-.62, .62)]
        for x in (-.72, .72):
            for y in (-.32, .32): tube([(x, y, -.20), (x, y * .9, .15), (x, y * .35, 1.2), (x, 0, 1.9)], .026, r, 10, "seat")
            tube([(x, 0, 1.85), (x * 1.01, .02, 6.), (x * .9, .05, 13.), (x * .8, -1.2, 17.), (x * .8, -3.5, 19.)], .036, r, 10, "seat"); tube([(x + .06 * math.cos(b), .06 * math.sin(b), 1.80 + .012 * b) for b in np.linspace(0, 18, 50)], .024, r, 8, "knot"); ball("knot", (x, 0, 1.94), .085, r, 14)
        tube([(.72, 0, 1.1), (0, -.10, 1.02), (-.72, 0, 1.1)], .022, r, 10, "seat")
    M = hmat(q); M = M @ Matrix.Rotation(.02 * math.sin(t * 1.4), 4, "Y"); use("seat7", make, M, "seat7")
def lamp7(q, t, d, C):   # a soft light without a body. at, to, e: watt, s: size, col
    l = bpy.data.lights.new("lamp7", "AREA"); l.energy = q.get("e", 100.); l.size = q.get("s", 1.); l.color = q.get("col", (1., .72, .45)); o = bpy.data.objects.new("lamp7", l); bpy.context.scene.collection.objects.link(o); p = Vector(q["at"]); o.matrix_world = Matrix.Translation(p) @ (Vector(q["to"]) - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
def nightfires(tod, shut=0):   # fire bowls on the towers, the great stairs, at the gate and round the square. Warm lights in the blue night
    if tod not in ("night", "dusk"): return
    P = []; k = 1. if tod == "night" else .6
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH": continue
        n = o.data.name
        if n.startswith("wtower1"): P.append((o.matrix_world @ Vector((0, 0, 18.3)), 1.5, 5200))
        elif n.startswith("pbowl"): P.append((o.matrix_world @ Vector((0, 0, 1.35)), .95, 1500))
    def bowl(): g = m_bronze5("#c08a42", .3, 1.); [tube([(.75 * math.cos(a), .75 * math.sin(a), 0), (.16 * math.cos(a + .5), .16 * math.sin(a + .5), 1.3), (.6 * math.cos(a + 1), .6 * math.sin(a + 1), 2.1)], .05, g, 8, "leg") for a in np.arange(3) * TAU / 3]; spin((0, 0, 2.0), [(0, 0), (.4, .02), (.72, .28), (.80, .48), (.74, .48), (.5, .3), (0, .25)], g, 28)
    for x, y in ((-13.5, -47), (13.5, -47), (-15, -66), (15, -66), (-8.6, -101.5), (8.6, -101.5)):
        z = float(gz5(x, y)); z = 2.84 if y > -70 else z; copy(shape("standbowl", bowl), (x, y, z), 0, 1.25, "sbowl"); P.append((Vector((x, y, z + 2.9)), .9, 1400))
    def flame():
        n = N("flame6"); p = n.obj(); z = n.xyz(p)[2]; q = n("LayerWeight", Blend=.35).outputs["Facing"]; c = n.ramp(n.rng(z, 0., 2.2), [(0, (1., .62, .20)), (.45, (1., .36, .06)), (1, (.85, .10, .01))]); f = n.math("MULTIPLY", n.rng(q, .35, .95, 1., 0.), n.rng(z, 1.2, 2.3, 1., .15)); m = n.end(n("MixShader", i0=f, i1=n("BsdfTransparent"), i2=n("Emission", Color=c, Strength=7.))); rg = rgf(3)
        for i in range(7):
            a = i * 2.4; r = .34 * (i > 0); h = (2.3 if i == 0 else rg.uniform(1.1, 1.8)); lean_ = rg.uniform(-.25, .25); pts = [(r * math.cos(a) * (1 - v) + lean_ * v * v + .10 * math.sin(v * 6 + i), r * math.sin(a) * (1 - v) + .08 * math.sin(v * 5 + i * 2), h * v) for v in np.linspace(0, 1, 14)]; tube(pts, [.34 * (1 - v) ** .8 * (.55 + 1.5 * v * (1 - v)) + .004 for v in np.linspace(0, 1, 14)], m, 14, "flame")
    fl = shape("flame6", flame)
    for i, (p, s, e) in enumerate(P):
        copy(fl, tuple(p), i * 67, s, "flame"); l = bpy.data.lights.get(f"nl{int(e)}") or bpy.data.lights.new(f"nl{int(e)}", "POINT"); l.color = (1., .47, .15); l.energy = e * k; l.shadow_soft_size = .7; o = bpy.data.objects.new("nlo", l); bpy.context.scene.collection.objects.link(o); o.location = p + Vector((0, 0, 1.6 * s)); o.visible_glossy = False
# ---------- a cow
def cow_f(k, graze=0., ph_=0.):
    st = [math.sin(ph_ + a) for a in (0, math.pi, math.pi * .9, -.1)]
    def f(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = clay.way(p, [(0, -.62, 1.10), (0, -.2, 1.02), (0, .35, 1.04), (0, .80, 1.16)], (.27, .37, .37, .29), .2); d = clay.sm(d, clay.egg(x, (.0, .05, .86), (.33, .55, .27)), .2); d = clay.sm(d, clay.egg(x, (.17, .74, 1.22), (.16, .22, .20)), .15)
        for j, (sx, y) in enumerate(((1, -.58), (-1, -.58), (1, .74), (-1, .74))): q = .16 * st[j]; back = y > 0; d = clay.sm(d, clay.way(p, [(.17 * sx, y, .85), (.17 * sx, y + (.06 if back else -.02) + q * .4, .48), (.17 * sx, y + (-.02 if back else 0) + q, .07)], (.15 if back else .12, .070, .058), .08), .08); d = clay.sm(d, clay.egg(p, (.17 * sx, y - .03 + q, .05), (.075, .10, .055)), .03)
        hz, hy = 1.42 - 1.05 * graze, -1.22 - .04 * graze; d = clay.sm(d, clay.limb(p, (0, -.66, 1.14), (0, hy + .10, hz), .22, .135), .14); a = math.radians(-35 - 30 * graze); h = lambda u, v: (0, hy - u * math.cos(a) , hz + u * math.sin(a) + v); d = clay.sm(d, clay.limb(p, h(-.02, 0), h(.34, -.0), .135, .088), .07); d = clay.sm(d, clay.egg(p, h(.40, -.01), (.105, .09, .085)), .04); d = clay.cut(d, clay.egg(x, (.045, h(.49, .015)[1], h(.49, .015)[2]), (.017, .03, .014)), .01); d = clay.sm(d, clay.egg(x, (.20, hy + .06, hz + .06), (.11, .035, .055)), .03); return clay.sm(d, clay.egg(p, (0, .62, .66), (.15, .17, .13)), .06)
    return f
def cow(k=0, graze=0., st=0):
    P, F = fastskin(cow_f(k, graze, st * TAU / 4), (-.6, -2.0, -.05), (.6, 1.35, 1.75), 190); c1, c2 = (("#f3ece0", "#7a4526"), ("#efe6d6", "#2c2522"), ("#c99a62", "#8a5a30"))[k % 3]; s_ = noise3x(P * 1.9 + k * 7.); w = np.clip((s_ - .02) / .06, 0, 1)[:, None]; col = A(lin(c1)[:3]) * (1 - w) + A(lin(c2)[:3]) * w; z = P[:, 2]; hd = (P[:, 1] < -1.45)[:, None]; col = np.where(hd, A(lin("#e8b8a4")[:3]) * .85, col); col = np.where((z < .10)[:, None], A((.06, .045, .035)), col)
    def f(): n = N("cow"); c = n("Attribute", {"attribute_name": "c"}).outputs["Color"]; p = n.obj(); a = n("TexNoise", Vector=n.scale(p, (60., 14., 60.)), Scale=1., Detail=4.).outputs[0]; return fin(n, n("BsdfPrincipled", Base_Color=n.mix(n.math("MULTIPLY", a, .35), c, n.scale(c, .5)), Roughness=.72, Sheen_Weight=.5, Normal=n("Bump", Strength=.4, Distance=.01, Height=a)))
    o = mesh("cow", P, F=F, mat=once("cow", f), smooth=True); color(o, col); hz, hy = 1.42 - 1.05 * graze, -1.22 - .04 * graze; hm = plain_("#e2d3b0", .4); ey = plain_("#0c0806", .08)
    for s in (-1, 1): tube(cv([(s * .07, hy + .07, hz + .11), (s * .20, hy + .05, hz + .17), (s * .25, hy + .0, hz + .30)], 10), np.linspace(.028, .006, 10), hm, 8, "horn"); a = math.radians(-35 - 30 * graze); ball("eye", (s * .115, hy - .10 * math.cos(a) - .02, hz + .10 * math.sin(a) + .055), .024, ey, 14)
    tube(cv([(0, 1.06, 1.24), (.02, 1.20, 1.0), (.04, 1.16, .62)], 12), np.linspace(.028, .014, 12), plain_(c2, .8), 8, "tail"); ball("tuft", (.04, 1.16, .56), .06, plain_("#3a2a20", .9), 10); R = ringcol = [(.20 * math.cos(b), -.80 + .06 * math.sin(b) - .02, 1.22 + .23 * math.sin(b)) for b in np.linspace(0, TAU, 24)]; tube(R, .016, lea6(), 6, "collar"); spin((0, -.90, .84), [(0, .10), (.03, .10), (.05, .02), (.06, 0), (0, 0)], m_bronze5("#d8a040", .25), 14)
def noise3x(p): return (np.sin(p[:, 0] * 2.1 + 1.3 * np.sin(p[:, 1] * 1.7)) * np.sin(p[:, 1] * 2.3 + 1.1 * np.sin(p[:, 2] * 2.9)) + .5 * np.sin(p[:, 2] * 3.7 + 2 * np.sin(p[:, 0] * 3.1)) * np.sin(p[:, 1] * 4.3)) * .6
def cows(L, t=0.):   # each: x, y, rz, kind, graze 0/1, walking step 0..3 or null, z above the ground
    for x, y, rz, k, g, st, z in L: copy(shape(f"cow{k}_{g}_{st}", lambda k=k, g=g, st=st: cow(k, g, st)), (x, y, float(gz5(x, y)) + z), rz, 1., "cow")
# ---------- a laid table; everything jumps when he steps
def tables(q, t, d, C):   # at, rz, j: 0 .. 1 height of the jump
    x, y, z = q["at"]; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(q.get("rz", 0.)), 4, "Z"); w = wood5("#8a5f38"); j = q.get("j", 0.); rg = rgf(8)
    def tab():
        k = Kit(Matrix()); [k.box((-1.3, -.55 + i * .22, .74), (1.3, -.345 + i * .22, .80), w) for i in range(5)]; [k.box((a - .05, b - .05, 0), (a + .05, b + .05, .75), w) for a in (-1.15, 1.15) for b in (-.42, .42)]; k.box((-1.2, -.95, .42), (1.2, -.68, .47), w); [k.box((a - .04, -.88, 0), (a + .04, -.75, .42), w) for a in (-1., 1.)]; k.end(.012)
        o = mesh("runner", [(x_, y_, .806 - .28 * max(0, (abs(x_) - 1.3) / .35) ** 1.2) for x_ in np.linspace(-1.62, 1.62, 40) for y_ in np.linspace(-.24, .24, 5)], F=[(a * 5 + b, (a + 1) * 5 + b, (a + 1) * 5 + b + 1, a * 5 + b + 1) for a in range(39) for b in range(4)], mat=m_cloth5("#2b9a9c", "#f0dca8", 6, (.80, .97)), uv=[(b / 4, a / 39) for a in range(40) for b in range(5)], smooth=True)
    use("table", tab, M); pl = m_painted(); cp = m_bronze5("#d8963c", .28)
    dish = shape("dish7", lambda: spin((0, 0, 0), [(0, .012), (.07, .012), (.13, .030), (.155, .045), (.16, .042), (.135, .018), (.07, 0), (0, 0)], pl, 40)); cup = shape("cup7", lambda: (spin((0, 0, 0), [(0, .01), (.035, .01), (.030, 0), (.012, .015), (.010, .06), (.035, .08), (.050, .12), (.052, .16), (.046, .16), (.030, .09), (0, .08)], cp, 24)))
    L = [(dish, x_, y_) for x_ in (-.95, -.32, .32, .95) for y_ in (-.30, .26)] + [(cup, x_ + .24, y_ + .05) for x_ in (-.95, -.32, .32, .85) for y_ in (-.30, .26)] + [(m_, x_, y_) for m_, x_, y_ in ((prop("ceramic_vase_03", .30)[0], 0., .02), (prop("food_pomegranate_01", .10)[0], -.6, .02), (prop("food_apple_01", .09)[0], -.48, .06), (prop("food_pears_asian_01", .09)[0], .55, .0), (prop("brass_vase_02", .26)[0], .72, .04), (prop("croissant", .07)[0], .15, -.05))]
    for me, a, b in L:
        h = j * rg.uniform(.35, .75); o = copy(me, (0, 0, 0), 0, 1., "tab7"); r = [rg.uniform(-50, 50) * j for _ in range(3)]; o.matrix_world = M @ Matrix.Translation((a + rg.uniform(-.06, .06) * j, b + rg.uniform(-.06, .06) * j, .806 + h)) @ Euler([math.radians(v) for v in r]).to_matrix().to_4x4()
from mathutils import Euler
def m_painted():   # a painted plate: blue waves round a golden sun
    def f(): n = N("plate7"); x, y, z = n.xyz(n.obj()); r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y))); a = n.math("ARCTAN2", y, x); w = n.math("ADD", r, n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", a, 14.)), .007)); c = n.mix(n.math("GREATER_THAN", w, .115), lin("#f4ead2"), lin("#2a5c9e")); c = n.mix(n.math("GREATER_THAN", w, .135), c, lin("#f4ead2")); s = n.math("LESS_THAN", n.math("ADD", r, n.math("MULTIPLY", n.math("PINGPONG", n.math("DIVIDE", a, TAU / 24), 1.), .02)), .055); c = n.mix(s, c, lin("#e0a030")); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.25, Coat_Weight=.6))
    return once("plate7", f)
# ---------- the fingers of somebody much, much bigger (the last picture)
def fingers7(q, t, d, C):   # two rock fingers hold the ship. at: the ship, k: how far they are up, s: metres
    s = q.get("s", 60.); x, y, z = q["at"]
    def make():
        def f(p):
            g = None
            for j, (sx, L) in enumerate(((1, [(1.6, .3, 2.6), (.95, .1, 1.35), (.42, 0, .30)]), (-1, [(-1.5, .3, 2.7), (-.86, .1, 1.4), (-.40, 0, .28)]))):
                e = clay.way(p, L, (.42, .36, .25) if sx < 0 else (.46, .40, .30), .12); g = e if g is None else clay.sm(g, e, .2)
            r = giants_noise(p); return g + .05 * r
        P, F = fastskin(f, (-2.6, -1., -.2), (2.8, 1.2, 3.3), 260); o = mesh("fingers7", P, F=F, mat=__import__("giants5").m_giant(), smooth=True)
    use("fingers7", make, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(q.get("rz", 0.)), 4, "Z") @ Matrix.Scale(s, 4))
def giants_noise(p): return np.abs(np.sin(p[..., 0] * 5.1 + 2 * np.sin(p[..., 2] * 3.3)) * np.sin(p[..., 1] * 4.7 + 1.3) * np.sin(p[..., 2] * 6.1 + np.sin(p[..., 0] * 4.1)))
# ---------- dust, flour, breath: soft clouds of real volume
PUFFLIT = dict(day=.55, gold=.40, dawn=.30, eve=.18, fire=.10, dusk=.08, night=.03)   # the light that goes through a cloud many times
def puff7(L, t, tod="day"):   # each: x, y, z, r (metres), thick 0..1, colour, seed
    for i, (x, y, z, r, k, c, sd) in enumerate(L):
        if k <= .01: continue
        def f(k=k, c=c, sd=sd, r=r):
            n = N("puff7"); p = n.obj(); ln = n("VectorMath", {"operation": "LENGTH"}, i0=p).outputs[1]; q = n("VectorMath", {"operation": "ADD"}, i0=p, i1=(sd * 3.1, sd * 1.7, -t * .15)).outputs[0]; a = n("TexNoise", Vector=n.scale(q, 2.0), Scale=1., Detail=7., Roughness=.62).outputs[0]; dn = n.rng(n.math("SUBTRACT", n.math("ADD", a, n.math("MULTIPLY", n.math("SUBTRACT", 1., ln), .75)), .62), 0., .35); dn = n.math("MULTIPLY", dn, n.rng(ln, 1., .75)); return n.end(vol=n("VolumePrincipled", Color=lin(c), Density=n.math("MULTIPLY", dn, 9. * k / r), Emission_Color=lin(c), Emission_Strength=n.math("MULTIPLY", dn, 9. * k / r * PUFFLIT.get(tod, .3)), Anisotropy=.25))
        m = f(); o = ball("puff7", (0, 0, 0), 1., m, 20); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Diagonal((r, r, r * .8, 1))
def drops7(q, t, d, C):   # flying water: at, r, k (0..1 of the time), n
    rg = rgf(q.get("seed", 2)); x, y, z = q["at"]; k = q["k"]; n = q.get("n", 900); r = q["r"]; a = rg.uniform(0, TAU, n); e = rg.uniform(.35, 1.45, n); v = r * rg.uniform(.5, 1.6, n); P = np.stack([x + np.cos(a) * np.cos(e) * v * k * 1.4, y + np.sin(a) * np.cos(e) * v * k * 1.4, z + np.sin(e) * v * (2.6 * k - 2.7 * k * k)], 1); g = P[:, 2] > z - .5; scatter(shape("drop7", lambda: ball("drop", (0, 0, 0), 1., once("water7", lambda: (lambda n_: n_.end(n_("BsdfPrincipled", Base_Color=(.82, .95, .98, 1), Roughness=.08, Transmission_Weight=.5, IOR=1.33)))(N("water7"))), 8)), P[g], (r * .012 * rg.uniform(.3, 1.8, n) * (1 - .5 * k))[g], name="drops", seed=3)

# ---------- a camp fire: logs, tongues of fire, sparks, warm light
def m_fire7():
    def f():
        n = N("fire7"); p = n.obj(); x, y, z = n.xyz(p); v = n("Value"); v.label = "time7"; TIMES.append(v); up = n("CombineXYZ", X=n.math("MULTIPLY", x, 1.4), Y=n.math("MULTIPLY", y, 1.4), Z=n.math("SUBTRACT", n.math("MULTIPLY", z, .75), n.math("MULTIPLY", v.outputs[0], 1.7))).outputs[0]; a = n("TexNoise", Vector=up, Scale=2.6, Detail=5., Roughness=.6, Distortion=.6).outputs[0]
        r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y))); h = n.rng(z, -1., 1.); wd_ = n.math("SUBTRACT", .78, n.math("MULTIPLY", h, .72)); q = n.math("ADD", n.math("SUBTRACT", wd_, r), n.math("MULTIPLY", n.math("SUBTRACT", a, .52), n.math("ADD", .55, n.math("MULTIPLY", h, 1.5)))); d = n.rng(q, .0, .30); c = n.mix(n.rng(q, .05, .55), lin("#ff3a06"), lin("#ffc65a")); return n.end(vol=n("Emission", Color=c, Strength=n.math("MULTIPLY", d, 9.)))
    return once("fire7", f)
def fire7(q, t, d, C):   # at, s: metres
    M = Matrix.Translation(q["at"]); s = q.get("s", 1.); k = q.get("k", 1.); rg = rgf(5)
    def logs(): w = plain_("#2a1a10", .95); [tube([(1.1 * math.cos(a), 1.1 * math.sin(a), .08), (-.18 * math.cos(a), -.18 * math.sin(a), .55)], [.13, .10], w, 12, "log") for a in np.linspace(0, TAU, 8)[:-1]]; [ball("coal", (.5 * math.cos(a * 2.4), .5 * math.sin(a * 2.4), .05), .12, m_glow("#ff5a14", 2.2), 10) for a in range(14)]
    use("logs7", logs, M @ Matrix.Scale(s, 4)); o = ball("fire7", (0, 0, 0), 1., m_fire7(), 16); o.matrix_world = M @ Matrix.Translation((0, 0, 1.45 * s)) @ Matrix.Diagonal((s, s, 1.55 * s, 1)); f = 1 + .10 * math.sin(t * 13) + .07 * math.sin(t * 23 + 2)
    l = bpy.data.lights.new("fire7", "POINT"); l.color = (1., .50, .18); l.energy = 420 * s * s * k * f; l.shadow_soft_size = .5 * s; o = bpy.data.objects.new("fire7l", l); bpy.context.scene.collection.objects.link(o); o.location = M @ Vector((0, 0, 1.6 * s))
    sp = shape("spark7", lambda: ball("sp", (0, 0, 0), 1., m_glow("#ffa040", 9.), 6))
    for i in range(46): u = (t * .32 + rg.random()) % 1; a, b = rg.uniform(0, TAU), rg.uniform(.1, .8); copy(sp, (q["at"][0] + s * (b * math.cos(a) + .5 * math.sin(u * 7 + i)), q["at"][1] + s * b * math.sin(a), q["at"][2] + s * (1.2 + 5. * u)), 0, s * .022 * (1 - u), "spark")
