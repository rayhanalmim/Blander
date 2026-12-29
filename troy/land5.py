"""The land of Troy: plain, beach, fields, groves, seven green hills, far mountains, sea, sky. One unit is one metre.
The city stands at (0, 0). South (-y) is the beach and the sea, north (+y) are the seven hills."""
from fig import *
import bmesh
from places3 import ocean, seaface
SHORE = -300.   # here the sea begins
def ease_(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rgf(seed): return np.random.default_rng(seed)
_N = {}
def noise2(x, y, s, seed=0):   # soft hills of numbers, -1..1
    if seed not in _N: _N[seed] = ndimage.gaussian_filter(rgf(seed).normal(size=(256, 256)), 1.2, mode="wrap") * 3.2
    x, y = np.asarray(x, float) / s, np.asarray(y, float) / s; return ndimage.map_coordinates(_N[seed], [np.ravel(x) % 255, np.ravel(y) % 255], order=1, mode="wrap").reshape(np.shape(x))
from scipy import ndimage
_B5 = {}
def ball(name, at, r, mat, seg=128, rot=(0, 0, 0)):   # the same ball as in far.py, but made without Blender's slow buttons
    if (r, seg) not in _B5: bm = bmesh.new(); bm.loops.layers.uv.new("UVMap"); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r, calc_uvs=True); me = bpy.data.meshes.new("ball"); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(None); me.use_fake_user = True; _B5[r, seg] = me
    o = bpy.data.objects.new(name, _B5[r, seg]); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = rot; o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat; return o
CR = 92.   # the wall of the city: half its width
def wallr(a): return CR * (1 + .045 * np.sin(3 * np.asarray(a) + .6) + .03 * np.sin(5 * np.asarray(a) + 2.))   # a: angle, 0 is east
def mound(x, y): r2 = ((x + 2) / 62.) ** 2 + ((y - 24) / 50.) ** 2; return 25. * np.exp(-r2 ** 1.35)   # the city climbs up to the palace
AG = (0., -56., 25., 17.)   # the great square behind the gate
def cityz(x, y): x, y = np.asarray(x, float), np.asarray(y, float); k = ease_(1.5 - np.hypot((x - AG[0]) / AG[2], (y - AG[1]) / AG[3])); return mound(x, y) * (1 - k) + .6 * k
def shore(x): return SHORE + 16 * np.sin(np.asarray(x, float) * .011 + .5) + 6 * np.sin(np.asarray(x, float) * .031)
HILLS = [(-338, 40, 74, 92, 78), (-300, 205, 88, 84, 92), (-168, 318, 92, 88, 104), (-8, 372, 78, 74, 88), (142, 326, 96, 86, 112), (290, 214, 86, 90, 90), (346, 52, 80, 88, 74)]   # x, y, half width, half depth, height
def hillz(x, y):   # what lies between and around them (the hills themselves are giants, see giants5.py)
    z = np.zeros(np.shape(x))
    for X, Y, a, b, h in HILLS: z = np.maximum(z, h * .16 * np.exp(-(((x - X) / (a * 1.25)) ** 2 + ((y - Y) / (b * 1.25)) ** 2) ** 1.2))
    return z
def road5(x, y):   # 1 on the way from the gate to the beach and round the wall
    x, y = np.asarray(x, float), np.asarray(y, float); c = 14 * np.sin((y + 95) * .018); d = np.where(y < -88, np.abs(x - c) - (3.3 + 2.2 * np.exp(-((y + 97) / 9.) ** 2)), 99.); r = np.hypot(x, y); d2 = np.abs(r - wallr(np.arctan2(y, x)) - 9) - 2.6; e = np.abs(y + 186 - 9 * np.sin(x * .02)) - 1.5; e = np.where(np.abs(x) < 330, e, 99.); return ease_(1 - np.minimum(np.minimum(d, d2), e) / 1.6)
def gz5(x, y):   # the height of the ground
    x, y = np.asarray(x, float), np.asarray(y, float); s = shore(x); q = y - s; pl = 2.6 + 1.4 * noise2(x, y, 60., 1) + .5 * noise2(x, y, 18., 2); z = np.where(q > 0, pl * ease_(q / 60.) + .035 * np.minimum(q, 60) , .075 * q); r = np.hypot(x, y); w = wallr(np.arctan2(y, x)); k = ease_((w + 26 - r) / 24.); z = z * (1 - k) + 2.2 * k; z = np.where(r < w, 2.2 + cityz(x, y), z); mill = 15 * np.exp(-(((x - 168) / 60) ** 2 + ((y + 62) / 26) ** 2)); z = z + mill * (1 - k) + hillz(x, y) * (1 - k); rd = road5(x, y) * (r > w); return z - .25 * rd
def m_land():
    def f():
        n = N("land5"); a = n("SeparateColor", i0=n("Attribute", {"attribute_name": "c"}).outputs["Color"]).outputs; sand, road, city = a[0], a[1], a[2]; p = n.pos(); px, py, pz = n.xyz(p); T = lambda t, k, kind="Diffuse": n.tex(ph(t, kind), p, k, kind != "Diffuse", .2)
        big = n("TexNoise", Vector=n.scale(p, .012), Scale=1., Detail=6., Roughness=.6).outputs[0]; mid = n("TexNoise", Vector=n.scale(p, .09), Scale=1., Detail=6., Roughness=.65).outputs[0]; fine = n("TexNoise", Vector=n.scale(p, .9), Scale=1., Detail=5.).outputs[0]
        g1 = n("HueSaturation", Color=T("leafy_grass", .35), Saturation=1.15, Value=1.15).outputs[0]; g2 = n("HueSaturation", Color=T("sparse_grass", .11), Saturation=1.1, Value=1.25).outputs[0]; gr = n.mix(n.rng(mid, .42, .62), g1, g2); gr = n.mix(.55, gr, n.mix(n.rng(big, .35, .65), lin("#4f7a24"), lin("#8f9c38")), "MULTIPLY"); gr = n.mix(.42, n.scale(gr, 2.6), n.mix(n.rng(mid, .30, .70), lin("#477a22"), lin("#87a840"))); clod = n("TexNoise", Vector=n.scale(p, 5.), Scale=1., Detail=8., Roughness=.75).outputs[0]; m3 = n("TexNoise", Vector=n.scale(p, .32), Scale=1., Detail=8., Roughness=.7).outputs[0]; earth = n.mix(clod, lin("#6f5232"), lin("#c2a06a")); earth = n.mix(.5, earth, n("HueSaturation", Color=T("rocky_trail", .30), Saturation=.9, Value=1.3).outputs[0]); gr = n.mix(n.rng(clod, .38, .66), n.scale(gr, .52), n.scale(gr, 1.12)); gr = n.mix(n.math("MULTIPLY", n.rng(n.math("ADD", m3, n.math("MULTIPLY", clod, .25)), .60, .72), .85), gr, earth)
        # fields: a patchwork with hedges, every field has its own colour and its own rows
        rt = n("Mapping", Vector=p, Rotation=(0, 0, .32), Scale=(1 / 34., 1 / 34., 1.)).outputs[0]; br = n("TexBrick", {"offset": .37, "squash": 1.4, "squash_frequency": 3}, Vector=rt, Color1=(0, 0, 0, 1), Color2=(1, 1, 1, 1), Mortar=(0, 0, 0, 1), Scale=1., Mortar_Size=.022, Mortar_Smooth=.2, Bias=0., Brick_Width=1.35, Row_Height=.80).outputs; idn = n("SeparateColor", i0=br["Color"]).outputs[0]; hed = br["Fac"]; ro = n("Mapping", Vector=p, Rotation=(0, 0, .32)).outputs[0]; rx, ry, _ = n.xyz(ro); row = n.math("SINE", n.math("MULTIPLY", n.mix(n.math("GREATER_THAN", idn, .5), n("CombineXYZ", X=rx).outputs[0], n("CombineXYZ", X=ry).outputs[0]), 3.4)); row = n.rng(n.math("ADD", row, n.math("MULTIPLY", n.math("SUBTRACT", fine, .5), 1.6)), -.8, .8)
        fc = n.ramp(idn, [(0, lin("#d8b24a")), (.16, lin("#7f9a3a")), (.32, lin("#e3c878")), (.46, lin("#6b4a2c")), (.58, lin("#a9b04a")), (.72, lin("#c99a3c")), (.86, lin("#8f7fb0")), (.95, lin("#e6cf86"))], "CONSTANT"); fc = n.mix(n.math("MULTIPLY", row, .55), fc, n.scale(fc, .45)); fc = n.mix(n.math("MULTIPLY", fine, .25), fc, n.scale(fc, 1.5)); fc = n.mix(hed, fc, lin("#2f4a1c")); c = n.mix(a[3] if len(a) > 3 else 0., gr, fc)
        fl = n("Attribute", {"attribute_name": "f"}).outputs["Fac"]; c = n.mix(fl, gr, fc)
        fw = n("TexVoronoi", Vector=n.scale(p, 1.6), Scale=1.).outputs; dot = n.math("MULTIPLY", n.rng(fw["Distance"], .20, .12), n.math("MULTIPLY", n.math("GREATER_THAN", n("SeparateColor", i0=fw["Color"]).outputs[0], .55), n.rng(big, .50, .60))); c = n.mix(n.math("MULTIPLY", dot, n.math("SUBTRACT", 1., fl)), c, n.mix(n.math("GREATER_THAN", n("SeparateColor", i0=fw["Color"]).outputs[1], .5), lin("#f6f0d8"), lin("#f0c53a")))
        sd = n.mix(.6, n("HueSaturation", Color=T("coast_sand_01", .16), Saturation=.55, Value=1.9).outputs[0], n.mix(mid, lin("#e6d3ac"), lin("#f8efdc"))); wet = n.rng(pz, .85, .10); sd = n.mix(n.math("MULTIPLY", wet, .75), sd, lin("#a98f68")); c = n.mix(sand, c, sd); dirt = n.mix(n.rng(mid, .3, .7), lin("#b9935f"), lin("#dcbf8c")); c = n.mix(road, c, n.mix(.72, dirt, n("HueSaturation", Color=T("rocky_trail", .22), Saturation=.85, Value=1.7).outputs[0])); pv = n("HueSaturation", Color=T("cobblestone_floor_04", .30), Saturation=.45, Value=1.35).outputs[0]; c = n.mix(city, c, n.mix(.45, pv, lin("#b99c70"))); h = n.math("ADD", n.math("ADD", n.math("MULTIPLY", fine, .6), n.math("MULTIPLY", clod, 1.1)), n.math("MULTIPLY", T("leafy_grass", .35, "Displacement"), .8)); h = n.mix(road, n("CombineXYZ", X=h).outputs[0], n("CombineXYZ", X=n.math("MULTIPLY", T("rocky_trail", .22, "Displacement"), 1.6)).outputs[0]); h = n.xyz(h)[0]; hs = T("coast_sand_01", .16, "Displacement"); r = n.math("SUBTRACT", .92, n.math("MULTIPLY", n.math("MULTIPLY", wet, sand), .72))
        return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=r, Sheen_Weight=.10, Coat_Weight=n.math("MULTIPLY", n.math("MULTIPLY", wet, sand), .5), Coat_Roughness=.12, Normal=n("Bump", Strength=.55, Distance=.16, Height=n.mix(sand, n("CombineXYZ", X=h).outputs[0], n("CombineXYZ", X=n.math("MULTIPLY", hs, .5)).outputs[0]))))
    return once("land5", f)
def fields(x, y): return fields_(x, y) * ease_((np.hypot((np.asarray(x) - 0) / 75., (np.asarray(y) + 165) / 62.) - .85) / .3)   # no fields before the gate: a meadow
def fields_(x, y): r = np.hypot(x, y); w = wallr(np.arctan2(y, x)); m = ease_((r - w - 34) / 18.) * ease_((y - shore(x) - 84) / 24.) * ease_((300 - r) / 40.); return m * ease_((noise2(x, y, 120., 4) + .55) / .25) * (1 - ease_((np.exp(-(((x - 168) / 70) ** 2 + ((y + 62) / 34) ** 2)) - .2) / .3))
def axis(lo, hi, c0, c1, fine_, far_): a = np.arange(c0, c1, fine_); q = [c0]; s = fine_; R = [c1]
def grid1(lo, c0, c1, hi, st, g=1.10):   # fine in the middle, wide outside
    a = list(np.arange(c0, c1 + st, st)); s = st; x = a[0]
    while x > lo: s *= g; x -= s; a.insert(0, x)
    s = st; x = a[-1]
    while x < hi: s *= g; x += s; a.append(x)
    return np.array(a)
BEACH = 47.   # how wide the sand is
def landmesh(city=True):
    X, Y = np.meshgrid(grid1(-2600, -230, 230, 2600, 2.0), grid1(-420, -330, 120, 3000, 2.0), indexing="ij"); Z = gz5(X, Y); far = ease_((np.hypot(X, Y) - 480) / 500); Z = Z + far * (40 * noise2(X, Y, 260., 7) + 26 * noise2(X, Y, 95., 8) + 30) * ease_((Y - SHORE - 40) / 200); m, n = X.shape; i0 = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); o = mesh("land", np.stack([X, Y, Z], -1).reshape(-1, 3), F=np.stack([i0, i0 + n, i0 + n + 1, i0 + 1], 1), mat=m_land(), smooth=True); q = Y - shore(X); r = np.hypot(X, Y); w = wallr(np.arctan2(Y, X)); sand = ease_((BEACH + 9 * noise2(X, Y, 14., 3) - q) / 12.); C = np.stack([sand, road5(X, Y) * (r > w), ease_((w + 3 - r) / 2.) * (1. if city else 0.)], -1).reshape(-1, 3); color(o, C); a = o.data.attributes.new("f", "FLOAT", "POINT"); a.data.foreach_set("value", fields(X, Y).ravel().astype(np.float32)); return o
FOOT = {}
def stand5(x, y):   # where a shoe really stands: on the finished land, the square and its steps (gz5 is the wish, the mesh is a little different)
    L = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] in ("land", "square5", "kerb") and o.users_scene]; k = tuple(o.as_pointer() for o in L)
    if not L or L[0].name.split(".")[0] == "none": return float(gz5(x, y))
    if FOOT.get("k") != k:
        from mathutils.bvhtree import BVHTree
        V, F = [], []
        for o in L:
            P = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); g = (np.abs(P[:, 0]) < 420) & (P[:, 1] > -420) & (P[:, 1] < 330); q = [tuple(p.vertices) for p in o.data.polygons if g[p.vertices[0]]]; b = len(V); M = o.matrix_world; V += [M @ Vector(p) for p in P]; F += [tuple(b + i for i in f) for f in q]
        FOOT.update(k=k, t=BVHTree.FromPolygons(V, F))
    h = FOOT["t"].ray_cast(Vector((x, y, float(gz5(x, y)) + 1.2)), Vector((0, 0, -1)), 6.); return h[0].z if h[0] is not None else float(gz5(x, y))
# ---------- trees with real leaves
def m_leaf5(c1, c2): return once(("leaf5", c1, c2), lambda: (lambda n: (lambda a, r: fin(n, n("MixShader", i0=.30, i1=n("BsdfPrincipled", Base_Color=n.mix(a, lin(c1), lin(c2)), Roughness=.55, Sheen_Weight=.15), i2=n("BsdfTranslucent", Color=n.mix(a, lin(c1), n.scale(lin(c2)[:3], 1.4))))))(n("SeparateColor", i0=n("Attribute", {"attribute_name": "c"}).outputs["Color"]).outputs[0], 0))(N("leaf5")))
def cards5(C_, N_, s, mat, seed=1, long_=1., name="leaves5"):   # one small bent leaf for every point
    rg = rgf(seed); n = len(C_); N_ = N_ / (np.linalg.norm(N_, axis=1)[:, None] + 1e-9); f = np.cross(N_, rg.normal(size=(n, 3))); f /= np.linalg.norm(f, axis=1)[:, None] + 1e-9; x = np.cross(N_, f); s = (s * rg.uniform(.7, 1.35, n))[:, None]; V_ = np.stack([C_ - f * s * .55 * long_, C_ + x * s * .32 + N_ * s * .10, C_ + f * s * .60 * long_ - N_ * s * .10, C_ - x * s * .32 + N_ * s * .10], 1).reshape(-1, 3); q = 4 * np.arange(n)[:, None]; o = mesh(name, V_, F=q + np.array([[0, 1, 2, 3]]), mat=mat, smooth=False); k = np.repeat(rg.random(n), 4); color(o, np.stack([k, k, k], 1)); return o
def m_bark5(col="#6b5138"): return once(("bark5", col), lambda: (lambda n: (lambda p: n.end(n("BsdfPrincipled", Base_Color=n.mix(.55, n("HueSaturation", Color=n.tex(ph("bark_brown_02"), p, 1.1, box=.2), Saturation=.8, Value=1.5).outputs[0], lin(col)), Roughness=.9, Normal=n("Bump", Strength=.7, Distance=.05, Height=n.tex(ph("bark_brown_02", "Displacement"), p, 1.1, True, .2)))))(n.obj()))(N("bark5")))
def puffs(L, n, rg, dn=.35):   # points on many round heads of leaves. L: middle, size
    P, Q = [], []; w = np.array([a[1][0] * a[1][1] for a in L]); w = w / w.sum()
    for (c, r), k in zip(L, (w * n).astype(int)): d = rg.normal(size=(k, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d = d[d[:, 2] > -.75 + .3 * rg.random(len(d))]; q = rg.uniform(.80, 1.08, len(d))[:, None]; P.append(A(c) + d * A(r) * q); Q.append(d + rg.normal(0, .45, d.shape) + (0, 0, dn))
    return np.concatenate(P), np.concatenate(Q)
def tree5(kind, seed=0, n=15000):
    rg = rgf(seed + 50); bk = m_bark5()
    if kind == "olive":   # old, twisted, silver green
        L = []; [L.append(((rg.uniform(-1.6, 1.6), rg.uniform(-1.4, 1.4), rg.uniform(2.6, 4.0)), (rg.uniform(.8, 1.35), rg.uniform(.8, 1.3), rg.uniform(.6, .95)))) for _ in range(8)]; [tube(cv([(0, 0, -.2), (rg.uniform(-.2, .2), rg.uniform(-.2, .2), .8), (rg.uniform(-.5, .5), .1, 1.5), tuple(A(c) * A((.8, .8, .9)))], 12), np.linspace(.30, .06, 12), bk, 8, "trunk") for c, _ in L[:5]]; P, Q = puffs(L, n, rg); cards5(P, Q, .155, m_leaf5("#4d6238", "#a8b58a"), seed, 1.5)
    elif kind == "cypress":
        h = rg.uniform(9, 12); tube([(0, 0, -.2), (0, 0, 2.)], .22, bk, 8, "trunk"); z = rg.random(n) ** .85; r = (.95 * np.sin(math.pi * np.clip(z * .93 + .07, 0, 1)) ** .72 * (1.12 - .5 * z)); a = rg.uniform(0, TAU, n); r = r * (1 + .14 * np.sin(a * 7 + z * 25)) * rg.uniform(.85, 1.08, n); P = np.stack([r * np.cos(a), r * np.sin(a), .7 + z * h], 1); Q = np.stack([np.cos(a), np.sin(a), np.full(n, .5)], 1) + rg.normal(0, .3, (n, 3)); cards5(P, Q, .19, m_leaf5("#1b3d1c", "#3f6a34"), seed, 1.5)
    elif kind == "pine":   # an umbrella pine
        h = rg.uniform(8, 11); L = []; [L.append(((3.0 * math.cos(b) * q, 3.0 * math.sin(b) * q, h + .9 * (1 - q) + rg.uniform(-.2, .2)), (1.55, 1.55, .72))) for b, q in [(TAU * i / 9 + rg.uniform(-.2, .2), rg.uniform(.6, 1.)) for i in range(9)] + [(1, .1), (3, .3), (5, .35)]]; T_ = cv([(0, 0, -.3), (.3, .1, h * .4), (0, 0, h * .78)], 12); tube(T_, np.linspace(.34, .20, 12), bk, 10, "trunk"); [tube(cv([(0, 0, h * .74), tuple(A(c) * A((.5, .5, 1)) - A((0, 0, 1.1))), tuple(A(c) - A((0, 0, .3)))], 8), np.linspace(.16, .05, 8), bk, 6, "trunk") for c, _ in L[:9]]; P, Q = puffs(L, n, rg, .5); cards5(P, Q, .22, m_leaf5("#26501f", "#79a040"), seed, 1.6)
    elif kind == "round":   # oak and fruit trees
        h = rg.uniform(3.0, 3.8); L = [((0, 0, h + 1.4), (2.0, 2.0, 1.6))] + [((1.75 * math.cos(b), 1.75 * math.sin(b), h + rg.uniform(.1, 1.5)), (rg.uniform(1.0, 1.4),) * 2 + (1.05,)) for b in np.arange(8) * TAU / 8 + rg.uniform(0, .5, 8)]; tube(cv([(0, 0, -.3), (.1, 0, 1.4), (0, 0, h + .6)], 10), np.linspace(.36, .16, 10), bk, 10, "trunk"); [tube(cv([(0, 0, h * .6), tuple(A(c) * A((.5, .5, .85))), c], 8), np.linspace(.15, .04, 8), bk, 6, "trunk") for c, _ in L[1:]]; P, Q = puffs(L, n, rg); cards5(P, Q, .21, m_leaf5("#2c5a1c", "#8fb23c"), seed)
        if seed % 3 == 0: k = rg.choice(len(P), 70); [ball("fruit", tuple(P[i]), .11, plain_("#f0902c", .4, 0., .3), 10) for i in k]
    elif kind == "bush": L = [((rg.uniform(-.5, .5), rg.uniform(-.5, .5), .35), (rg.uniform(.45, .7), rg.uniform(.45, .7), rg.uniform(.35, .6))) for _ in range(5)]; P, Q = puffs(L, n // 3, rg); cards5(P, Q, .10, m_leaf5("#35591f", "#9db552"), seed); fc = ("#f7efe0", "#c86aa8", "#f0c53a", "#8a7ad0")[seed % 4]; k = rg.choice(len(P), 160); cards5(P[k] + Q[k] * .03, Q[k], .13, m_leaf5(fc, fc), seed + 9, .8)
def tree(kind, i): return shape(f"tree{kind}{i}", lambda: tree5(kind, i))
def plant(L, name="tree"):   # L: kind, x, y, size[, z]
    for j, (k, x, y, s, *z) in enumerate(L): copy(tree(k, j * 7 % (4 if k != "bush" else 6)), (x, y, z[0] if z else float(gz5(x, y)) - .05), (j * 77) % 360, s, name)
def groves(seed=3):   # olive rows, lines of cypresses along the road, pines, bushes
    rg = rgf(seed); L = []
    for cx, cy, a, m, n in ((-168, -30, .3, 9, 7), (-150, -205, -.15, 8, 6), (120, -190, .25, 9, 6), (205, 40, .1, 7, 7), (-215, 95, .5, 7, 6)):
        for i in range(m):
            for j in range(n): x, y = (i - m / 2) * 8.5, (j - n / 2) * 8.5; x, y = cx + x * math.cos(a) - y * math.sin(a) + rg.uniform(-.8, .8), cy + x * math.sin(a) + y * math.cos(a) + rg.uniform(-.8, .8); L.append(("olive", x, y, rg.uniform(.85, 1.2)))
    for y in np.arange(-112, -262, -13.): c = 14 * math.sin((y + 95) * .018); [L.append(("cypress", c + s * 9.5, y + rg.uniform(-1, 1), rg.uniform(.85, 1.15))) for s in (-1, 1)]
    for cx, cy, rx, ry, m in ((-255, -120, 46, 34, 95), (-120, 150, 60, 24, 100), (80, 165, 64, 22, 100), (255, 120, 40, 40, 90), (250, -170, 50, 30, 80), (-250, 40, 26, 40, 60)):   # small woods
        for _ in range(m): a, q = rg.uniform(0, TAU), math.sqrt(rg.random()); x, y = cx + rx * q * math.cos(a), cy + ry * q * math.sin(a); road5(x, y) < .02 and L.append((rg.choice(["round", "pine", "round", "cypress"], p=[.42, .28, .2, .1]), x, y, rg.uniform(.9, 1.5)))
    for i in range(420):
        a, r = rg.uniform(0, TAU), rg.uniform(112, 330) ; x, y = r * math.cos(a), r * math.sin(a)
        if y < SHORE + 48 or road5(x, y) > .02 or (float(fields(np.array(x), np.array(y))) > .4 and rg.random() < .85): continue
        k = rg.choice(["round", "pine", "bush", "bush", "cypress", "round"]); L.append((k, x, y, rg.uniform(.8, 1.35) * (1.4 if k == "bush" else 1)))
    for i in range(60): x = rg.uniform(-220, 220); y = float(shore(x)) + rg.uniform(38, 60); abs(x - 14) > 14 and L.append((rg.choice(["bush", "pine", "bush"]), x, y, rg.uniform(.7, 1.2)))
    plant(L)
def cow5(i=0):   # a round, calm cow
    c = [("#f2e8d8", "#5a3420"), ("#6b3c22", "#f0e2c8"), ("#e9dcc6", "#2a201c")][i % 3]; f = lambda p: (lambda x: sm(sm(sm(sm(sm(egg(p, (0, 0, 1.02), (.46, .82, .44)), limb(p, (0, -.70, 1.18), (0, -1.02, 1.42), .27, .20), .2), egg(p, (0, -1.22, 1.44), (.21, .34, .21)), .12), egg(p, (0, -1.50, 1.36), (.155, .12, .125)), .08), egg(x, (.30, -1.02, 1.54), (.15, .05, .075)), .04), np.minimum(limb(x, (.25, -.52, .8), (.25, -.52, .08), .135, .085), limb(x, (.25, .55, .8), (.25, .57, .08), .15, .085)), .12))(np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)); P, F = kept(f"cow{i % 3}1", lambda: clay.skin(f, (-.7, -1.8, -.05), (.7, 1.0, 1.95), 90)); mesh("cow", P, F=F, smooth=True, mat=once(("cow", i % 3), lambda: (lambda n: fin(n, n("BsdfPrincipled", Base_Color=n.mix(n.rng(n("TexNoise", Vector=n("VectorMath", {"operation": "ADD"}, i0=n.scale(n.obj(), 1.15), i1=(i * 3.1, 0, 0)).outputs[0], Scale=1., Detail=1.5).outputs[0], .50, .53), lin(c[0]), lin(c[1])), Roughness=.7, Sheen_Weight=.4)))(N("cow"))))
    for s in (-1, 1): e = ball("ceye", (0, 0, 0), 1., plain_("#0c0806", .1, 0., 1.), 16); e.matrix_world = Matrix.Translation((s * .165, -1.36, 1.55)) @ Matrix.Diagonal((.040, .045, .055, 1)); tube(cv([(s * .12, -1.02, 1.62), (s * .28, -1.04, 1.70), (s * .32, -1.10, 1.88)], 8), np.linspace(.045, .012, 8), plain_("#e9dcbc", .4), 8, "horn")
    m = ball("muz", (0, 0, 0), 1., plain_("#d9a08c", .5), 18); m.matrix_world = Matrix.Translation((0, -1.56, 1.34)) @ Matrix.Diagonal((.145, .085, .105, 1)); tube(cv([(0, .80, 1.25), (0, 1.0, 1.0), (.05, .98, .55)], 10), np.linspace(.04, .03, 10), plain_(c[1], .7), 6, "tail"); ball("tuft", (.05, .98, .48), .07, plain_("#2a1a12", .8), 10); tube([(.2 * math.sin(a), -.80 + .05 * math.cos(a), 1.16 + .25 * math.cos(a)) for a in np.linspace(0, TAU, 20)], .025, plain_("#8a4a24", .6), 6, "col"); cyl((0, -.86, .90), (0, -.86, .78), .035, GDc(), .06, 12)
def m_grass5():
    def f(): n = N("grass5"); p = n.pos(); a = n("TexNoise", Vector=n.scale(p, .22), Scale=1., Detail=5.).outputs[0]; b = n("TexNoise", Vector=n.scale(p, 9.), Scale=1., Detail=2.).outputs[0]; h = n("HairInfo").outputs["Intercept"]; c = n.mix(n.rng(a, .35, .65), lin("#5f8a2c"), lin("#a8a646")); c = n.mix(n.math("MULTIPLY", n.rng(b, .4, .7), .6), c, lin("#cdbb62")); c = n.mix(h, n.scale(c, .45), n.scale(c, 1.25)); return fin(n, n("MixShader", i0=.35, i1=n("BsdfPrincipled", Base_Color=c, Roughness=.6, Specular_IOR_Level=.3), i2=n("BsdfTranslucent", Color=c)), .3)
    return once("grass5", f)
def grass5(cx, cy, r=40., n=120000, h=.30, seed=1, hold=0.):   # real grass round a place where the camera is near the ground. hold: no grass this close
    rg = rgf(seed); q = hold + (r - hold) * rg.random(n) ** .75; a = rg.uniform(0, TAU, n); x, y = cx + q * np.cos(a), cy + q * np.sin(a); d = noise2(x, y, 3.1, 21); w = np.hypot(x, y); k = (road5(x, y) + .22 * d < .12) & (y > shore(x) + 46) & (w > wallr(np.arctan2(y, x)) + 5.5) & (fields(x, y) < .3) & (rg.random(n) < .55 + .6 * noise2(x, y, 7., 22)); x, y, q = x[k], y[k], q[k]; n = len(x)
    if not n: return
    z = gz5(x, y); H = h * rg.uniform(.35, 1.25, n) * (1 + .5 * noise2(x, y, 5., 23)) * (1 + .012 * q); b = rg.uniform(0, TAU, n); l = H * rg.uniform(.15, .75, n); U = np.linspace(0, 1, 5)[None, :]; S_ = np.stack([x[:, None] + (l * np.cos(b))[:, None] * U ** 2, y[:, None] + (l * np.sin(b))[:, None] * U ** 2, z[:, None] - .02 + H[:, None] * U * (1 - .18 * U)], -1); R_ = (.0032 + .00022 * q)[:, None] * (1 - .85 * U); curves("grass5", S_.astype(np.float32), R_.astype(np.float32), m_grass5())
    f = rg.choice(n, min(n, int(n * .012)), replace=False)   # flowers in the grass
    for i, c in enumerate(("#f6f0dc", "#e9a62c", "#d8567a", "#8a6ad0")): e = f[i::4]; P = np.repeat(np.stack([x[e], y[e], z[e] + H[e] * .95], 1), 6, 0); an = np.tile(np.arange(6) * TAU / 6, len(e)); P += np.stack([np.cos(an), np.sin(an), np.zeros(len(an))], 1) * .022; cards5(P, np.tile([[0, 0, 1.]], (len(P), 1)) + rg.normal(0, .15, P.shape), .045, m_leaf5(c, c), i, 1., "flowers5")
def stones5(cx, cy, r=30., n=140, seed=2):   # small stones and pebbles beside the way
    rg = rgf(seed); m = m_stone5(); me = [shape(f"stone5_{i}", lambda i=i: (lambda o: None)(stone5(i, m))) for i in range(4)]
    for i in range(n): q, a = r * math.sqrt(rg.random()), rg.uniform(0, TAU); x, y = cx + q * math.cos(a), cy + q * math.sin(a); (math.hypot(x, y) > float(wallr(math.atan2(y, x))) + 5) and copy(me[i % 4], (x, y, float(gz5(x, y)) - .02), rg.uniform(0, 360), rg.uniform(.05, .16) * (2.4 if rg.random() < .07 else 1), "stone5")
def m_stone5(): return once("stone5", lambda: (lambda n: fin(n, n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(n.obj(), 2.), Scale=1., Detail=8., Roughness=.7).outputs[0], lin("#8f8573"), lin("#e6d9be")), Roughness=.85, Normal=n("Bump", Strength=.6, Distance=.1, Height=n("TexNoise", Vector=n.scale(n.obj(), 4.), Scale=1., Detail=8.).outputs[0]))))(N("stone5")))
def stone5(i, m):
    f = lambda p: np.maximum.reduce([np.linalg.norm(p * (1, 1.25, 1.5), axis=-1) - 1.] + [(p @ (v := rgf(i * 9 + j).normal(size=3)) / np.linalg.norm(v)) - rgf(i * 9 + j + 50).uniform(.5, .8) for j in range(9)]); P, F = clay.skin(f, (-1.1, -1.1, -1.1), (1.1, 1.1, 1.1), 40); mesh("stone5", P, F=F, mat=m, smooth=True)
def GDc(): return m_bronze5("#f0b848", .18, .7)
def cows(n=26, seed=4):
    rg = rgf(seed)
    for i in range(n): x, y = rg.normal(-118, 16), rg.normal(-146, 12); copy(shape(f"cow{i % 3}", lambda i=i: cow5(i % 3)), (x, y, float(gz5(x, y))), rg.uniform(0, 360), rg.uniform(.9, 1.15), "cow")
# ---------- far away
def farhills():   # blue mountains in three layers behind the seven hills
    for i, (d, h, s, c) in enumerate(((760, 120, 90., "#7d8f7a"), (1300, 250, 150., "#8496a4"), (2300, 520, 260., "#a0b0c4"))):
        a = np.linspace(-.35, math.pi + .35, 260); v = np.linspace(0, 1, 16); P = []; hh = h * (.45 + .55 * np.clip(.6 + .5 * noise2(a * d, a * 0 + i * 40, s * 1.6, 11 + i) + .22 * noise2(a * d, a * 0 + i * 60, s * .5, 12 + i), 0, 2))
        for q in v: r = d + h * 1.5 * q; P += [(r * math.cos(b), r * math.sin(b), z * q ** .9 * (1 + .10 * float(noise2(b * d, q * 200, s * .35, 13))) - 4) for b, z in zip(a, hh)]
        m = len(a); mesh("farh", P, F=[(j * m + k, (j + 1) * m + k, (j + 1) * m + k + 1, j * m + k + 1) for j in range(15) for k in range(m - 1)], mat=once(("farh", c), lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(n.pos(), 7. / h), Scale=1., Detail=8.).outputs[0], n.scale(lin(c)[:3], .7), lin(c)), Roughness=1., Normal=n("Bump", Strength=.8, Distance=h * .05, Height=n("TexNoise", Vector=n.scale(n.pos(), 4. / h), Scale=1., Detail=9.).outputs[0]))))(N("farh"))), smooth=True)
def m_foam5():
    def f(): n = N("foam5"); u = n("UVMap", {"uv_map": "u"}).outputs[0]; x, y, _ = n.xyz(u); p = n.pos(); a = n("TexNoise", Vector=n.scale(p, .35), Scale=1., Detail=8., Distortion=.8).outputs[0]; v = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n.scale(p, .9), Scale=1.).outputs["Distance"]; k = n.math("MULTIPLY", n.math("MULTIPLY", n.rng(y, 0., .10), n.rng(y, 1., .15)), n.math("MAXIMUM", n.rng(v, .12, .02), n.rng(n.math("SUBTRACT", a, n.math("MULTIPLY", y, .25)), .36, .50))); return n.end(n("MixShader", i0=n.math("MULTIPLY", k, .92), i1=n("BsdfTransparent"), i2=n("BsdfDiffuse", Color=(.88, .94, .95, 1))))
    return once("foam5", f)
def sea5(t, amp=.55, col=("#04364a", "#1f9aa0"), foam=True, hole=None):   # the sea, and white water that comes and goes at the beach
    o = ocean(2600., 460 if bpy.context.scene.render.resolution_x > 1000 else 340, amp, 0., t, seaface(col), hole=None, fine=1.); n = len(o.data.vertices); v = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v[:, 1] += SHORE - 260; q = v[:, 1] - shore(v[:, 0]); v[:, 2] = v[:, 2] * np.clip(-q / 60, .06, 1) - np.clip(q + 2, 0, 1e9) * .10 + .15
    if hole: v[:, 2] += hole(v[:, 0], v[:, 1])
    o.data.vertices.foreach_set("co", v.ravel()); o.data.update()
    if foam:
        P, U, F = [], [], []; X = np.linspace(-420, 420, 300); K = 7
        for w in range(3):
            s = (t * .11 + w / 3) % 1; adv = 7 * math.sin(math.pi * s) * (1 - .2 * w); b = len(P)
            for x in X: e = float(shore(x)) - 12 + adv + 2.2 * math.sin(x * .11 + w * 2) + .9 * math.sin(x * .33 + w + 1); P += [(x, e + (1 - q_) * 9. - 6., max(.20, float(gz5(x, e + (1 - q_) * 9. - 6.)) + .06) + .03 * w) for q_ in np.linspace(0, 1, K)]; U += [(x, q_) for q_ in np.linspace(0, 1, K)]
            F += [(b + i * K + j, b + i * K + j + 1, b + (i + 1) * K + j + 1, b + (i + 1) * K + j) for i in range(len(X) - 1) for j in range(K - 1)]
        mesh("foam5", P, F=F, mat=m_foam5(), uv=U, smooth=True).visible_shadow = False
    return o
