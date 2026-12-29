"""The people of film 5. All shapes are our own: heads and hands of soft clay, clothes with real folds that follow the body.
A person is about 1.65 m high, looks to -y, z is up. His left hand is at +x.
fig(WHO[...], M, pose, face, t) puts one person into the picture; crowd(...) gives one pressed shape for many copies."""
from stage import *; from stage import _m; from clay import *; import clay
from mathutils.bvhtree import BVHTree
from halls import shape
FLOUR = []   # every paint of ours can get white from flour (0..1)
def flour(k):
    for v in list(FLOUR):
        try: v.outputs[0].default_value = k
        except ReferenceError: FLOUR.remove(v)
def fin(n, bs, up=.35):   # the last step of every paint: flour lies on everything that looks up
    v = n("Value"); v.label = "flour"; v.outputs[0].default_value = 0.; FLOUR.append(v); nz = n.xyz(n("NewGeometry").outputs["Normal"])[2]; a = n("TexNoise", Vector=n.scale(n.obj(), 5.), Scale=1., Detail=5., Roughness=.7).outputs[0]
    k = n.math("MULTIPLY", n.rng(v.outputs[0], 0., .15), n.rng(n.math("ADD", n.math("MULTIPLY", nz, up), n.math("ADD", n.math("MULTIPLY", a, .8), n.math("SUBTRACT", n.math("MULTIPLY", v.outputs[0], 1.5), 1.2))), .02, .42)); w = n("BsdfPrincipled", Base_Color=(.86, .83, .76, 1), Roughness=.95, Subsurface_Weight=.15, Subsurface_Scale=.02, Normal=n("Bump", Strength=.5, Distance=.01, Height=a)); return n.end(n("MixShader", i0=k, i1=bs, i2=w))
def color(o, c, name="c"):
    a = o.data.color_attributes.new(name, "FLOAT_COLOR", "POINT"); q = np.ones((len(c), 4), np.float32); q[:, :3] = c; a.data.foreach_set("color", q.ravel())
CACHE = os.path.join(__import__("tempfile").gettempdir(), "troy5"); os.makedirs(CACHE, exist_ok=True)
def kept(name, f):   # clay that was calculated once is kept on the disk for the next start
    import hashlib; g = f"{CACHE}/{hashlib.md5(name.encode()).hexdigest()[:16]}.npz"
    try: q = np.load(g); return q["P"], q["F"]
    except Exception: pass
    P, F = f(); tmp = f"{g}.{os.getpid()}.npz"; np.savez(tmp, P=P, F=F); os.replace(tmp, g); return P, F
def rgb(h): return A(lin(h)[:3])
def rot(v, ax, deg): return Matrix.Rotation(math.radians(deg), 3, ax) @ Vector(v)
# ---------- paints
def m_skin5():
    def f(): n = N("skin5"); c = n("Attribute", {"attribute_name": "c"}).outputs["Color"]; a = n("TexNoise", Vector=n.scale(n.obj(), 9.), Scale=1., Detail=4.).outputs[0]; return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=n.math("ADD", .40, n.math("MULTIPLY", a, .10)), Subsurface_Weight=.28, Subsurface_Radius=(1., .35, .18), Subsurface_Scale=.012, Coat_Weight=.12, Coat_Roughness=.35))
    return once("skin5", f)
def m_flesh(c, k=1.): c = tuple(np.clip(A(c) * k, 0, 1)); return once(f"flesh{np.round(c, 3)}", lambda: (lambda n: fin(n, n("BsdfPrincipled", Base_Color=(*map(float, c), 1), Roughness=.45, Subsurface_Weight=.22, Subsurface_Radius=(1., .35, .18), Subsurface_Scale=.012)))(N("flesh")))
def key_im():   # one step of the Greek border: white on black
    f = HERE_T + "/art/key.png"
    if not os.path.exists(f):
        os.makedirs(HERE_T + "/art", exist_ok=True); i = Im.new("L", (256, 256), 0); d = ImageDraw.Draw(i); L = [(0, 214), (214, 214), (214, 44), (72, 44), (72, 150), (142, 150), (142, 112)]; d.line(L, fill=255, width=30, joint="curve"); d.line([(214, 214), (256, 214)], fill=255, width=30); d.rectangle((0, 0, 256, 12), fill=255); d.rectangle((0, 244, 256, 256), fill=255); i.save(f)
    return f
HERE_T = os.path.dirname(os.path.abspath(__file__))
def wrinkles(n, p, w, a):   # threads, small creases, and soft long folds that run down
    q = n("TexNoise", Vector=n.scale(p, 1.7), Scale=1., Detail=2.).outputs["Color"]; z = n("VectorMath", {"operation": "ADD"}, i0=n.scale(p, (17., 17., 5.)), i1=n("VectorMath", {"operation": "SCALE"}, i0=q, Scale=3.2).outputs[0]).outputs[0]; l = n("TexNoise", Vector=z, Scale=1., Detail=3., Roughness=.45).outputs[0]; l = n.math("SUBTRACT", 1., n.math("ABSOLUTE", n.math("MULTIPLY", n.math("SUBTRACT", l, .5), 4.2))); m = n("TexNoise", Vector=n.scale(p, (60., 60., 34.)), Scale=1., Detail=4., Roughness=.6, Distortion=.6).outputs[0]
    b = n("Bump", Strength=.42, Distance=.010, Height=l).outputs[0]; b = n("Bump", Strength=.40, Distance=.0035, Height=m, Normal=b).outputs[0]; t = n("TexNoise", Vector=n.scale(p, 1100.), Scale=1., Detail=1.).outputs[0]; return n("Bump", Strength=.30, Distance=.0008, Height=n.math("ADD", w, t), Normal=b).outputs[0]
def m_cloth5(col, trim=None, reps=14, band=(.80, .97), rough=.82, sheen=.35, weave=260., gold=1., silk=0., stripes=None):   # cloth with fine threads and a woven border at its lower end (v = 1)
    def f():
        n = N("cloth5"); u = n("UVMap", {"uv_map": "u"}).outputs[0]; x, y, _ = n.xyz(u); p = n.obj(); a = n("TexNoise", Vector=n.scale(p, 3.5), Scale=1., Detail=5.).outputs[0]; w = n("TexNoise", Vector=n.scale(p, weave), Scale=1., Detail=2.).outputs[0]; c0 = lin(col); c = n.mix(n.rng(a, .30, .72), tuple(v * .74 for v in c0[:3]) + (1,), tuple(min(1, v * 1.14) for v in c0[:3]) + (1,)); me = 0.
        if stripes: s = n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", x, stripes[1])), .5)), .30, .34); c = n.mix(s, c, lin(stripes[0]))
        r = rough
        if trim:
            v = n.math("DIVIDE", n.math("SUBTRACT", y, band[0]), band[1] - band[0]); on = n.math("MULTIPLY", n.math("GREATER_THAN", v, 0.), n.math("LESS_THAN", v, 1.)); i = bpy.data.images.load(key_im(), check_existing=True); i.colorspace_settings.name = "Non-Color"; k = n("TexImage", {"image": i, "extension": "REPEAT"}, Vector=n("CombineXYZ", X=n.math("MULTIPLY", x, reps), Y=v)).outputs[0]; dark = tuple(v_ * .42 for v_ in c0[:3]) + (1,); c = n.mix(on, c, n.mix(k, dark, lin(trim))); me = n.math("MULTIPLY", n.math("MULTIPLY", on, k), .85 * gold); r = n.mix(me, (rough,) * 3 + (1,), (.28,) * 3 + (1,))
        return fin(n, n("BsdfPrincipled", Base_Color=c, Metallic=me, Roughness=r if trim else rough, Sheen_Weight=sheen, Sheen_Roughness=.4, Subsurface_Weight=.06, Subsurface_Scale=.01, Coat_Weight=silk, Coat_Roughness=.3, Normal=wrinkles(n, p, w, a)))
    return once(("cloth5", col, trim, reps, band, silk, stripes), f)
def m_bronze5(col="#c98a3c", rough=.26, dirt=1.):   # hammered bronze, darker in its corners
    def f(): n = N("bronze5"); p = n.obj(); a = n("TexNoise", Vector=n.scale(p, 6.), Scale=1., Detail=7., Roughness=.65).outputs[0]; h = n("TexVoronoi", {"feature": "SMOOTH_F1"}, Vector=n.scale(p, 34.), Scale=1.).outputs["Distance"]; pt = n.rng(n("NewGeometry").outputs["Pointiness"], .44, .52); c = n.mix(n.rng(a, .25, .75), tuple(v * .55 for v in lin(col)[:3]) + (1,), lin(col)); c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1., pt), .55 * dirt), c, (.045, .030, .018, 1)); return fin(n, n("BsdfPrincipled", Base_Color=c, Metallic=.95, Roughness=n.math("ADD", rough, n.math("MULTIPLY", a, .22)), Normal=n("Bump", Strength=.10, Distance=.004, Height=h)))
    return once(("bronze5", col, rough), f)
def m_hair5(c1, c2, fine=16., wave=0.):
    def f(): n = N("hair5"); p = n.obj(); x, y, z = n.xyz(p); a = n.math("ARCTAN2", x, y); s = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", a, fine), Y=n.math("MULTIPLY", z, 1.6), Z=n.math("MULTIPLY", y, 2.)), Scale=1., Detail=3., Distortion=wave).outputs[0]; return fin(n, n("BsdfPrincipled", Base_Color=n.mix(s, lin(c1), lin(c2)), Roughness=.42, Sheen_Weight=.15, Coat_Weight=.22, Coat_Roughness=.28, Normal=n("Bump", Strength=.45, Distance=.03, Height=s)))
    return once(("hair5", c1, c2, fine), f)
def m_eye5(c1, c2, glow_=0., slit=False, white="#fbf6ee"):   # white, a ring of colour, a black middle
    def f():
        n = N("eye5"); p = n.obj(); x, y, z = n.xyz(p); r = n("VectorMath", {"operation": "LENGTH"}, i0=n("CombineXYZ", X=x, Y=n.math("MULTIPLY", z, .92))).outputs[1]; fr = n.math("LESS_THAN", y, 0.); lo = n.rng(z, .40, -.55); st = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", n.math("ARCTAN2", x, z), 7.), Y=r), Scale=1., Detail=3.).outputs[0]
        ir = n.mix(n.math("ADD", n.math("MULTIPLY", lo, .75), n.math("MULTIPLY", st, .35)), lin(c1), lin(c2)); c = n.mix(n.rng(r, .72, .68), lin(white), tuple(v * .35 for v in lin(c1)[:3]) + (1,)); c = n.mix(n.rng(r, .64, .58), c, ir); pr = n("VectorMath", {"operation": "LENGTH"}, i0=n("CombineXYZ", X=n.math("MULTIPLY", x, 3.2), Y=n.math("MULTIPLY", z, .80))).outputs[1] if slit else r; c = n.mix(n.rng(pr, .38, .34), c, (.004, .003, .003, 1)); c = n.mix(fr, lin(white), c); g = n.math("MULTIPLY", n.math("MULTIPLY", n.rng(r, .68, .60), n.rng(pr, .34, .42)), glow_) if glow_ else .10
        return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=.12, Coat_Weight=1., Coat_Roughness=.03, Emission_Color=n.mix(.35, c, lin(c2)) if glow_ else c, Emission_Strength=g), .2)
    return once(("eye5", c1, c2, glow_, slit), f)
# ---------- shapes
def tube(L, R, mat, seg=14, name="tube", cap=True, flat_=1., up=None):   # a round body along points. R: how thick at every point
    L = [Vector(p) for p in L]; n = len(L); R = np.broadcast_to(np.asarray(R, float), (n,)) if np.ndim(R) else np.full(n, float(R)); T = [(L[min(i + 1, n - 1)] - L[max(i - 1, 0)]).normalized() for i in range(n)]; u = Vector(up) if up else (Vector((0, 0, 1)) if abs(T[0].z) < .9 else Vector((0, -1, 0))); X = (u - T[0] * u.dot(T[0])).normalized(); P = []; U = []
    for i in range(n):
        X = (X - T[i] * X.dot(T[i])).normalized(); Y = T[i].cross(X)
        for j in range(seg + 1): a = TAU * j / seg; P.append(tuple(L[i] + (X * math.cos(a) * flat_ + Y * math.sin(a)) * float(R[i]))); U.append((j / seg, i / (n - 1)))
    m = seg + 1; F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(seg)]
    if cap:
        for e, s in ((0, -1), (n - 1, 1)):
            b = len(P); P += [tuple(L[e] + T[e] * s * float(R[e]) * .55 + (Vector(P[e * m + j]) - L[e]) * .62) for j in range(m)]; U += [(j / seg, e / (n - 1)) for j in range(m)]; c = len(P); P.append(tuple(L[e] + T[e] * s * float(R[e]) * .80)); U.append((.5, e / (n - 1)))
            for j in range(seg): q = (e * m + j, b + j, b + j + 1, e * m + j + 1); F.append(q if s > 0 else q[::-1]); q = (b + j, c, c, b + j + 1); F.append((b + j, b + j + 1, c, c) if s > 0 else (b + j + 1, b + j, c, c))
    return mesh(name, P, F=F, mat=mat, uv=U, smooth=True)
def cv(L, n=24):   # a soft way through points
    L = np.asarray([tuple(p) for p in L], float); m = len(L)
    if m == 2: return [tuple(L[0] + (L[1] - L[0]) * u) for u in np.linspace(0, 1, n)]
    Q = np.concatenate([[2 * L[0] - L[1]], L, [2 * L[-1] - L[-2]]]); out = []
    for s in np.linspace(0, m - 1, n): i = min(int(s), m - 2); u = s - i; a, b, c, d = Q[i:i + 4]; out.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    return out
def loft(R_, mat, name="loft", M=None, close=True, thick=0., uvn=1.):   # rings of points -> skin
    R_ = np.asarray(R_, float); m, k = R_.shape[:2]; F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(m - 1) for j in range(k - 1)]; o = mesh(name, R_.reshape(-1, 3), F=F, mat=mat, uv=[(j / (k - 1) * uvn, i / (m - 1)) for i in range(m) for j in range(k)], M=M, smooth=True)
    if thick: q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = thick; q.offset = -1
    return o
HAND = {}
def hand_f(c, spread=.10, point=False):   # fingers along +z, the inside looks to -y, thumb at +x. c: how closed
    def g(p):
        d = egg(p, (0, 0, .034), (.036, .017, .040));
        for i, (x, l, a) in enumerate(((.026, .040, 1.2), (.009, .046, .4), (-.009, .044, -.4), (-.026, .036, -1.2))):
            q = 0. if point and i == 0 else c; b = Vector((x, 0, .062)); D = Vector((math.sin(a * spread), 0, math.cos(a * spread))); L = [tuple(b)]; an = 0.
            for s in (.42, .32, .26): an += q * 1.35; v = Vector((D.x, -math.sin(an), D.z * math.cos(an))); b = b + v * l * s; L.append(tuple(b))
            d = sm(d, way(p, L, (.0118, .0115, .0108, .0098), .006), .010)
        t = Vector((.030, -.004, .018)); d = sm(d, way(p, [tuple(t), tuple(t + Vector((.020 - .010 * c, -.010 - .014 * c, .018))), tuple(t + Vector((.026 - .030 * c, -.016 - .026 * c, .040)))], (.0135, .0120, .0105), .006), .012); return sm(d, limb(p, (0, 0, -.03), (0, 0, .02), .020, .026), .02)
    return g
def handmesh(c, point, q):
    k = (round(c * 5) / 5, point, q)
    if k not in HAND: HAND[k] = kept(f"hand1{k[0], point, q > .6}", lambda: clay.skin(hand_f(k[0], .16 * (1 - k[0]), point), (-.06, -.075, -.035), (.075, .035, .13), 64 if q > .6 else 26))
    return HAND[k]
def frame3(z, y):   # a turn: z goes along z, -y looks along y as well as it can
    z = Vector(z).normalized(); y = -Vector(y); y = (y - z * y.dot(z)); y = y.normalized() if y.length > 1e-4 else z.orthogonal().normalized(); x = y.cross(z); return Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z)))
def bend(s, h, a, b, pole):   # shoulder, hand, two lengths: where the elbow is
    s, h = Vector(s), Vector(h); d = h - s; L = min(d.length, (a + b) * .998); D = d.normalized(); h = s + D * L; x = (a * a - b * b + L * L) / (2 * L); y = math.sqrt(max(0, a * a - x * x)); p = Vector(pole); p = (p - D * p.dot(D)); p = p.normalized() if p.length > 1e-4 else D.orthogonal().normalized(); return s + D * x + p * y, h
# ---------- heads. Size 1 = half the width of the head; he looks to -y; the middle of the head is 0
HD = {}
def f_head(w):
    jw, jz, ch, nw, nd, nz, ck, br = [w.get(k, d) for k, d in (("jaw", .40), ("jawz", -.66), ("chin", 0.), ("nw", .105), ("nd", .10), ("nz", -.225), ("cheek", .46), ("browb", 0.))]
    def f(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(p, (0, 0, .06), (1., .95, .97)); d = sm(d, egg(x, (ck, -.42, -.40), (.46, .42, .38)), .22); d = sm(d, egg(p, (0, -.40, jz), (jw, .40, .26)), .25)
        if ch: d = sm(d, egg(p, (0, -.62, jz - .10), (.20 * ch, .20, .14)), .14)
        if br: d = sm(d, limb(x, (.10, -.86, .22), (.55, -.72, .20), .10 * br), .10)
        d = sm(d, egg(p, (0, -.955, nz), (nw, nd, .085 * w.get("nh", 1.))), .09)
        if w.get("bridge"): d = sm(d, limb(p, (0, -.86, .08), (0, -.99, nz), .05, nw * .7), .08)
        e = w.get("ear", 1.); d = sm(d, egg(x, (1.0, .06, -.10), (.09 * e, .19 * e, .25 * e), rotm(0, 8, 0)), .06); return cut(d, egg(x, (1.10, -.02, -.09), (.05, .11, .16)), .05)
    return f
def f_hair(w):   # a soft cap with a clean front line, and thick tufts
    c = w.get("cap", {}); fz, fr, side, low = [c.get(k, d) for k, d in (("fz", -.30), ("fr", 1.02), ("side", .36), ("low", -1.25))]
    def f(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(p, (0, .05, .12), (1.055, .985, 1.02))
        if c.get("long"): d = sm(d, egg(p, (0, .42, -.45), (1.02, .60, c["long"])), .20)
        d = cut(d, egg(p, (0, -.80, fz), (.95, .82, fr)), .06)
        if not c.get("long"): d = cut(d, egg(p, (0, -.1, low), (1.6, 1.5, .95)), .10)
        if side: d = cut(d, egg(x, (1.12, -.10, -.30), (.30, side, .42)), .05)
        for (a, m, b, r) in w["tufts"]: d = sm(d, limb(p, a, m, r, r * .85), .10); d = sm(d, limb(p, m, b, r * .85, .020), .05)
        return d
    return f
def f_beard(L):   # L: [from, middle, to, thick]
    def f(p):
        d = None
        for (a, m, b, r) in L: e = sm(limb(p, a, m, r, r * .92), limb(p, m, b, r * .92, .022), .05); d = e if d is None else sm(d, e, .055)
        return d
    return f
def curls(c, n, r, seed=1):   # many small round curls inside an egg c, r (on its skin)
    rg = np.random.default_rng(seed); G = np.arange(n); z = 1 - 2 * (G + .5) / n; a = G * 2.399963; s = np.sqrt(1 - z * z); return [tuple(A(c) + A((s[i] * math.cos(a[i]), s[i] * math.sin(a[i]), z[i])) * A(r)) for i in G]
def headparts(w, q=1.):
    k = (w["id"], q)
    if k in HD: return HD[k]
    D = {}; sg = lambda *K: str([(q_, w.get(q_)) for q_ in K]) + str(q > .6); P, F = kept("head1" + sg("jaw", "jawz", "chin", "nw", "nd", "nz", "cheek", "browb", "nh", "bridge", "ear"), lambda: clay.skin(f_head(w), (-1.25, -1.25, -1.15), (1.25, 1.1, 1.15), int(150 * (1 if q > .6 else .38)))); x = np.abs(P[:, 0]); b = np.exp(-((x - .58) ** 2 / .034 + (P[:, 2] + .36) ** 2 / .022)) * (P[:, 1] < -.3); n = np.exp(-(P[:, 0] ** 2 / .016 + (P[:, 2] - w.get("nz", -.225)) ** 2 / .012)) * (P[:, 1] < -.85); e = np.clip((x - .95) / .12, 0, 1); m = np.clip((w.get("blush", .60) * b + .30 * n + .35 * e), 0, 1)[:, None]; sk = A(w["skin"]); D["head"] = (P, F, sk * (1 - m) + A(w.get("bc", sk * A((1.10, .50, .48)))) * m)
    if w.get("shadow"): m = np.exp(-(((x - .385) / .26) ** 2 + ((P[:, 2] + .30) / .13) ** 2))[:, None] * (P[:, 1] < -.3)[:, None] * w["shadow"]; D["head"] = (P, F, D["head"][2] * (1 - m) + A(w.get("shc", (.16, .10, .14))) * m)
    D["bvh"] = BVHTree.FromPolygons([tuple(v) for v in P], [tuple(int(i) for i in f) for f in F]); lo, hi = w.get("hb", ((-1.45, -1.35, -1.6), (1.45, 1.5, 1.7)))
    if w.get("tufts") is not None: D["hair"] = kept("hair1" + sg("cap", "tufts", "hb"), lambda: clay.skin(f_hair(w), lo, hi, int(170 * (1 if q > .6 else .38))))
    if w.get("beard"): L = w["beard"]; Q = np.concatenate([[a, m_, b_] for a, m_, b_, _ in L]); r = max(l[3] for l in L) + .06; D["beard"] = kept("beard1" + sg("beard"), lambda: clay.skin(f_beard(L), Q.min(0) - r, Q.max(0) + r, int(130 * (1 if q > .6 else .4))))
    HD[k] = D; return D
def onskin(D, u, v, up=.012): h = D["bvh"].ray_cast(Vector((u, -2., v)), Vector((0, 1, 0)))[0]; return (u, (h.y if h is not None else -.8) - up, v)
def patch(D, M, L0, L1, mat, up, name):
    n = len(L0); k = 6; P = [onskin(D, *(A(L0[i]) * (1 - j / k) + A(L1[i]) * j / k), up) for j in range(k + 1) for i in range(n)]; return mesh(name, P, F=[(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k) for i in range(n - 1)], mat=mat, M=M, smooth=True)
def lid(M, c, turn_, er, e0, e1, mat, lash, s, wing=0.):
    n, m = 25, 9; T = Matrix.Translation(c) @ turn_ @ Matrix.Diagonal((er[0] * 1.07, er[1] * 1.10, er[2] * 1.05, 1)); P = []
    for j in range(m):
        e = math.radians(e0 + (e1 - e0) * j / (m - 1))
        for i in range(n): a = math.radians(-100 + 200 * i / (n - 1)); P.append((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
    mesh("lid", P, F=[(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)], mat=mat, M=M @ T, smooth=True)
    if lash:
        L = [M @ T @ (Vector(P[i]) * 1.03) for i in range(2, n - 2)]
        if wing: q = 1 if c[0] > 0 else -1; L = L if q > 0 else L[::-1]; L.append(L[-1] + (M.to_3x3() @ Vector((q * .09, -.01, .05))) * wing)
        tube(L, np.concatenate([np.linspace(.016, .034, len(L) - 1), [.008]]) * s if wing else .030 * s, plain_("#120b08", .4), 8, "lash")
SKY_ = dict(smile=0., open=0., inn=0., up=0., slit=0., wide=0., angry=0., o=0., side=0.)
def head5(w, M, fc, t, look=(0., 0.), q=1.):   # fc: smile, open, inn (sad brows), up, slit (closed eyes), wide, angry, o (round mouth), side (crooked mouth)
    s = M.to_scale()[0]; D = headparts(w, q); g = {**SKY_, **fc}; sk = m_flesh(w["skin"], .93); o = mesh("head5", D["head"][0], F=D["head"][1], M=M, mat=m_skin5(), smooth=True); color(o, D["head"][2]); hc = w.get("hairc", ("#17100d", "#33221a")); hm = m_hair5(*hc, w.get("fine", 16.))
    if "hair" in D and not w.get("nohair"): mesh("hair5", D["hair"][0], F=D["hair"][1], M=M, mat=hm, smooth=True)
    if "beard" in D: jaw = Matrix.Translation((0, 0, -.05 * g["open"])); mesh("beard5", D["beard"][0], F=D["beard"][1], M=M @ jaw, mat=m_hair5(*w.get("beardc", hc), w.get("fine", 16.)), smooth=True)
    es = w.get("es", 1.); ER = (.255 * es, .19 * es, .315 * es * w.get("eh", 1.)); ex = w.get("ex", .385); ez = w.get("ez", -.07); sm_, op, inn, up, wide, an = g["smile"], g["open"], g["inn"], g["up"], g["wide"], g["angry"]; hd = w.get("hood", 0.)
    b = (t * .37 + w.get("bl", .15)) % 1; b += (t * .37 // 1) % 3 == 1 and -.03 or 0; bl = max(math.exp(-((b - .5) / .022) ** 2) if not g.get("noblink") else 0., g["slit"]); e_up = (44 + 16 * wide + 8 * up - 9 * inn * (1 - sm_) - 26 * max(0, sm_ - .6) - 16 * an - 26 * hd * (1 - wide)) * (1 - bl) - 14 * bl; e_dn = -52 + 20 * max(0, sm_ - .3) + 34 * bl + 10 * an
    for sd in (-1, 1):
        c = (sd * ex, w.get("ey", -.715), ez); R = Matrix.Rotation(sd * math.radians(24), 4, "Z") @ Matrix.Rotation(math.radians(-4), 4, "X"); E = M @ Matrix.Translation(c) @ R
        if not w.get("noeyes"):
            e = ball("eye5", (0, 0, 0), 1., m_eye5(*w.get("eye", ("#3a1c0c", "#a85a22"))), 40 if q > .6 else 14); e.matrix_world = E @ Matrix.Diagonal((*ER, 1)) @ Matrix.Rotation(math.radians(look[0] - sd * 15), 4, "Z") @ Matrix.Rotation(math.radians(-look[1]), 4, "X")
            tilt = Matrix.Rotation(sd * math.radians(-16 * an + 10 * inn), 4, "Y"); lid(M, c, R @ tilt, ER, 92, max(e_up, -13), sk if not w.get("lidc") else m_flesh(w["lidc"]), w.get("lash", 1) and q > .3, s, w.get("wing", 0.)); lid(M, c, R, ER, -92, min(e_dn, e_up - 1), sk, False, s)
            if q > .6:
                for (u, v, r) in ((-.30, .36, .085), (.26, -.22, .040)): z = v * ER[2] * .9; x = u * ER[0]; y = -ER[1] * math.sqrt(max(0, 1 - (x / ER[0]) ** 2 - (z / ER[2]) ** 2)) * 1.03; k = ball("spark", (0, 0, 0), 1., m_glow("#ffffff", 2.2), 14); k.matrix_world = E @ Matrix.Translation((x, y, z)) @ Matrix.Diagonal((r * .55 * es, .012, r * .65 * es, 1)); k.hide_render = math.degrees(math.asin(min(1, v + .2))) > e_up
        zb = ez + .455 * es + .10 * up + .06 * wide - .05 * an + w.get("bz", 0.); bw = w.get("brow", .042);
        if bw: L = [M @ Vector(onskin(D, sd * (ex - .215 + .42 * k), zb + .13 * inn * (1 - k) - .02 * inn * k - .16 * an * (1 - k) + .04 * an * k + .075 * math.sin(math.pi * (.15 + .7 * k)) - .05 * k + (.05 * g["side"] * sd), .02)) for k in np.linspace(0, 1, 14)]; tube(L, bw * s * (np.sin(np.linspace(.35, 2.95, 14)) ** .6 if w.get("bush") is None else 1 + .25 * np.sin(np.arange(14) * 2.1)), once(("brow5", w.get("browc", hc[0])), lambda: (lambda n: fin(n, n("BsdfPrincipled", Base_Color=lin(w.get("browc", hc[0])), Roughness=.6)))(N("brow5"))), 8, "brow")
    if w.get("nomouth"): return D
    ww = (.175 + .085 * sm_ - .05 * min(1, op * 2.2) * (1 - sm_)) * w.get("mw", 1.) * (1 - .45 * g["o"]); cv_ = .075 * sm_ - .055 * inn * (1 - sm_) + .012 - .03 * an; U = np.linspace(-1, 1, 19); zm = w.get("mz", -.505); lipc = plain_(w.get("lip", "#5a2116"), .45); top = [(ww * u, zm + cv_ * (u * u - .35) + .030 * g["side"] * u) for u in U]
    if op > .03:
        h = min(.30, .05 + op * .50); bot = [(ww * u * .98, z - h * (1 - u * u) ** .6) for u, (_, z) in zip(U, top)]; patch(D, M, top, bot, plain_("#3a0c0a", .5), .010, "mouth"); patch(D, M, [(x * .60, z0 * .42 + z1 * .58) for (x, z0), (_, z1) in zip(top, bot)], [(x * .60, z0 * .03 + z1 * .97) for (x, z0), (_, z1) in zip(top, bot)], plain_("#c9564c", .4), .016, "tongue"); h > .10 and patch(D, M, [(x * .74, z - .004) for x, z in top], [(x * .72, min(z - .006, max(z, zm - cv_ * .35) - min(.042, h * .28))) for x, z in top], plain_("#fff8ec", .25), .017, "teeth")
        tube([M @ Vector(onskin(D, x, z, .012)) for x, z in bot], .014 * s, lipc, 6, "lip")
    tube([M @ Vector(onskin(D, x, z, .010)) for x, z in top], (.021 if op <= .03 else .015) * s * w.get("lipk", 1.), lipc, 6, "lip"); return D
# ---------- bodies
HR = .222; SH, UA, LA = (.150, .0, 1.035), .205, .195; HIPZ, KN = .60, .285   # half head, shoulder, arm, leg
class Fig: pass
def body(w, M, pz):   # bones of one person in this moment. pz: hip, lean, side, twist, nod, turn, tilt, hl, hr (hands), pl, pr (elbows), fl, fr (feet)
    b = Fig(); g = pz.get; b.M = M; hip = Vector(g("hip", (0, 0, 0))); b.pel = Matrix.Translation(Vector((0, 0, HIPZ)) + hip) @ Matrix.Rotation(math.radians(g("hipt", 0.)), 4, "Z"); b.ch = b.pel @ Matrix.Translation((0, 0, .06)) @ Matrix.Rotation(math.radians(g("twist", 0.)), 4, "Z") @ Matrix.Rotation(math.radians(g("lean", 0.)), 4, "X") @ Matrix.Rotation(math.radians(g("side", 0.)), 4, "Y") @ Matrix.Translation((0, 0, -HIPZ - .06)); nk = b.ch @ Vector((0, .0, 1.10)); b.hd = Matrix.Translation(nk) @ (b.ch.to_3x3().to_4x4()) @ Matrix.Rotation(math.radians(g("turn", 0.)), 4, "Z") @ Matrix.Rotation(math.radians(g("nod", 0.)), 4, "X") @ Matrix.Rotation(math.radians(g("tilt", 0.)), 4, "Y"); b.nk = nk
    b.arm = {}; b.leg = {}; wd_ = w.get("sh", 1.)
    for sd, k in ((1, "l"), (-1, "r")):
        s = b.ch @ Vector((SH[0] * sd * wd_, SH[1], SH[2])); a = g("h" + k); a = a or dict(at=(.235 * sd * max(1, w.get("wide", 1.)), -.045, .625), dir=(0, -.15, -1), palm=(-sd, 0, 0), curl=.45); h = Vector(a["at"]); h = b.ch @ h if a.get("ch", 1) else h; e, h = bend(s, h, UA, LA, b.ch.to_3x3() @ Vector(a.get("pole", (sd * .6, .75, -.35)))); d = Vector(a.get("dir", tuple(h - e))); p = Vector(a.get("palm", (0, -1, 0))); b.arm[sd] = (s, e, h, frame3(b.ch.to_3x3() @ d if a.get("ch", 1) else d, b.ch.to_3x3() @ p if a.get("ch", 1) else p), a.get("curl", .3), a.get("point", False))
        f = g("f" + k) or (.082 * sd, -.0, .0); f = Vector(f[:3]); h0 = b.pel @ Vector((.072 * sd, 0, -.02)); an = f + Vector((0, .012, .055)); kn, an = bend(h0, an, KN, KN, g("k" + k, (sd * .10, -1, .0))); b.leg[sd] = (h0, kn, an, (g("t" + k, 8. * sd)), g("p" + k, 0.))
    return b
def sup(P, a, r): return max(p[0] * math.sin(a) - p[1] * math.cos(a) + r_ for p, r_ in zip(P, r))
def skirt(b, w, hem, mat, wid=.17, flare=.10, pleat=.012, np_=22, t=0., q=1., top=.70, thick=.006, wind=(0, 0), name="skirt", grow=1., open_=None):   # cloth that hangs from the waist to hem (height). It follows both legs
    m, k = int(30 * max(.4, q)), int(132 * max(.35, q)) + 1; wi = w.get("wide", 1.); z0 = top; R_ = []; pl = b.pel; feet = [b.leg[s][2] for s in (1, -1)]; kn = [b.leg[s][1] for s in (1, -1)]; h0 = [b.leg[s][0] for s in (1, -1)]; seed = w.get("seed", 1)
    for i in range(m):
        v = i / (m - 1); z = z0 + (hem - z0) * v; c0 = pl @ Vector((0, .004, z - HIPZ)); pts = []
        for s in (0, 1):   # where the two legs are at this height
            zz = c0.z; H_, K_, F_ = h0[s], kn[s], feet[s]; seg_ = (H_, K_) if zz > K_.z else (K_, F_); d = seg_[1].z - seg_[0].z; u = min(1, max(0, (zz - seg_[0].z) / d)) if abs(d) > .02 else 1.; pts.append(seg_[0].lerp(seg_[1], u))
        cx, cy = c0.x * (1 - v) + (pts[0].x + pts[1].x) / 2 * v, c0.y * (1 - v) + (pts[0].y + pts[1].y) / 2 * v; ring = []; bell = v ** 1.2 * flare
        for j in range(k):
            a = TAU * j / (k - 1); base = 1 / math.sqrt((math.sin(a) / ((wid * wi + bell))) ** 2 + (math.cos(a) / (wid * .84 * wi ** 1.25 + bell)) ** 2); r = max(base, sup([(p.x - cx, p.y - cy) for p in pts], a, (.075, .075)) if v > .12 else 0); f = pleat * (.25 + v ** .8) * grow; r += f * (math.sin(a * np_ + 1.2 * math.sin(a * 3 + seed) + .8 * math.sin(v * 3 + a)) + .45 * math.sin(a * (np_ * 2 + 1) + seed * 2)) + .010 * v * math.sin(a * 5 + seed + t * 1.7)
            ring.append((cx + r * math.sin(a) + wind[0] * v * v * (.6 + .4 * math.sin(t * 5 + a)), cy - r * math.cos(a) + wind[1] * v * v * (.6 + .4 * math.sin(t * 5.6 + a)), c0.z + .010 * v * math.sin(a * np_ * .5 + 2)))
        R_.append(ring)
    R_ = np.array(R_); s_ = R_.copy()
    for _ in range(2): s_[:, 1:-1] = (R_[:, :-2] + 2 * R_[:, 1:-1] + R_[:, 2:]) / 4
    if open_: j0, j1 = int(open_[0] * (k - 1)), int(open_[1] * (k - 1)); R_ = R_[:, j0:j1 + 1]
    return loft(R_, mat, name, M=b.M, thick=thick)
def tor(w, z, a, off=0.):   # how far the skin of the upper body is from its middle
    wi, wa, sw = w.get("wide", 1.), w.get("waist", 1.), w.get("sh", 1.); T = [(.60, .152 * wi * wa, .118 * wi ** 1.3 * wa), (.74, .150 * wi * wa, .118 * wi ** 1.35 * wa), (.86, .160 * (wi * .7 + .3 * sw), .122 * wi ** .9), (.95, .168 * sw, .120), (1.02, .160 * sw, .104), (1.06, .120 * sw, .086), (1.085, .078, .070), (1.12, .062, .060)]; z_ = [r[0] for r in T]; rx, ry = np.interp(z, z_, [r[1] for r in T]) + off, np.interp(z, z_, [r[2] for r in T]) + off; r = 1 / math.sqrt((math.sin(a) / rx) ** 2 + (math.cos(a) / ry) ** 2); return r + .012 * w.get("belly", 0.) * math.exp(-((z - .76) / .10) ** 2) * max(0, math.cos(a)) ** 2
def torso(b, w, mat, neck=1.085, low=.64, pleat=.004, n=26, off=0., q=1., name="torso", vneck=.03):   # the upper body with cloth on it
    m, k = int(22 * max(.5, q)), int(96 * max(.4, q)) + 1; R_ = []
    for i in range(m):
        z = low + (neck - low) * i / (m - 1); ring = []
        for j in range(k): a = TAU * j / (k - 1); r = tor(w, z, a, off) + pleat * math.sin(a * n + 2.2 * math.sin(z * 9 + a * 2)) * (.4 + .6 * abs(math.cos(a))); dz = -vneck * max(0, math.cos(a)) * max(0, (z - .98) / .10); ring.append(tuple(b.ch @ Vector((r * math.sin(a), -r * math.cos(a), z + dz))))
        R_.append(ring)
    return loft(R_[::-1], mat, name, M=b.M)
def limbs(b, w, q=1., sleeve=None, leg=True, foot="sandal", armc=None, thick=1.):   # arms, hands, legs, feet
    sk = m_flesh(w["skin"]); M = b.M; seg = 16 if q > .6 else 8; n = 18 if q > .6 else 8; H_ = {}
    for sd in (1, -1):
        s, e, h, R, c, pt = b.arm[sd]; th = w.get("arm", 1.) * thick; mid = lambda a, b_, u: a.lerp(b_, u); L = cv([s, mid(s, e, .55), e, mid(e, h, .5), h], n); o = tube([M @ Vector(p) for p in L], np.interp(np.linspace(0, 1, n), [0, .25, .5, .68, 1], [.050, .047, .040, .041, .027]) * M.to_scale()[0] * th, armc or sk, seg, "arm"); P, F = handmesh(c, pt, q); k = w.get("hand", 1.12); mm = Matrix.Translation(h) @ R.to_4x4() @ Matrix.Diagonal((k * sd, k, k, 1)); mesh("hand", P, F=F if sd > 0 else F[:, ::-1], M=M @ mm, mat=w.get("glove") or sk, smooth=True); H_[sd] = M @ mm
        if sleeve:
            mt, l, r = sleeve; d = (e - s).normalized(); K = 41 if q > .6 else 15; X = d.orthogonal().normalized(); Y = d.cross(X); full = l > 1; path = cv([s - d * .035 + Vector((0, 0, .012)), s.lerp(e, .5), e, e.lerp(h, .5), h], 40); nn = 16 if q > .6 else 6; R_ = []
            for i in range(nn):
                v = i / (nn - 1); u = v * min(1, l * .5); p = Vector(path[min(39, int(u * 39))]); p2 = Vector(path[min(39, int(u * 39) + 1)]); p1 = Vector(path[max(0, int(u * 39) - 1)]); d = (p2 - p1).normalized(); X = (X - d * X.dot(d)).normalized(); Y = d.cross(X); ra = (.062 + (r - .062) * v ** 1.4) * th; ring = []
                for j in range(K): a = TAU * j / (K - 1); rr = ra * (1 + .07 * math.sin(a * 9 + sd) * v + .05 * math.sin(a * 4 + v * 5)); q_ = p + (X * math.cos(a) + Y * math.sin(a)) * rr; q_.z -= (r - .05) * .9 * v * v * (1 - abs(d.z)); ring.append(tuple(q_))
                R_.append(ring)
            loft(R_, mt, "sleeve", M=M, thick=.005)
        h0, kn, an, tn, pt_ = b.leg[sd]
        if leg: L = cv([h0, h0.lerp(kn, .55), kn, kn.lerp(an, .45), an], n); tube([M @ Vector(p) for p in L], np.interp(np.linspace(0, 1, n), [0, .3, .5, .70, 1], [.072, .062, .047, .049, .030]) * M.to_scale()[0] * w.get("legk", 1.), w.get("legm") or sk, seg, "leg")
        T_ = M @ Matrix.Translation(an) @ Matrix.Rotation(math.radians(tn), 4, "Z") @ Matrix.Rotation(math.radians(pt_), 4, "X"); shoe(T_, foot, sk, w, q)
    return H_
FOOT = {}
def foot_f(kind):
    def f(p):
        d = egg(p, (0, -.052, -.026), (.040, .078, .030)); d = sm(d, egg(p, (0, .008, -.012), (.032, .036, .040)), .03)
        for x, r in ((-.024, .0145), (-.008, .0125), (.007, .0115), (.020, .010)): d = sm(d, egg(p, (x, -.122 + abs(x + .02) * .30, -.036), (r, .020, r)), .008)
        return np.maximum(d, -.055 - p[..., 2])
    def g(p): d = egg(p, (0, -.050, -.020), (.048, .090, .040)); d = sm(d, limb(p, (0, .008, -.02), (0, .006, .14), .042, .046), .035); return np.maximum(d, -.055 - p[..., 2])
    return g if kind == "boot" else f
def shoe(T_, kind, sk, w, q=1.):
    k = (kind == "boot", q > .6)
    if k not in FOOT: FOOT[k] = kept(f"foot1{k}", lambda: clay.skin(foot_f("boot" if k[0] else "bare"), (-.06, -.16, -.07), (.06, .06, .20), 70 if q > .6 else 22))
    P, F = FOOT[k]; lt = w.get("shoe") or plain_("#6b4122", .6); mesh("foot", P, F=F, M=T_, mat=lt if kind == "boot" else sk, smooth=True); s = T_.to_scale()[0]
    if kind == "sandal" and q > .3:
        a = np.linspace(0, TAU, 28); mesh("sole", [(.050 * math.cos(v) * (1 - .12 * math.sin(v)), -.054 + .098 * math.sin(v), z) for z in (-.066, -.050) for v in a[:-1]], F=[(i, (i + 1) % 27, 27 + (i + 1) % 27, 27 + i) for i in range(27)], M=T_, mat=lt, smooth=False)
        for L in ([(-.040, -.085, -.045), (-.022, -.082, -.004), (.018, -.078, -.002), (.038, -.075, -.045)], [(-.040, -.02, -.045), (-.030, -.022, .014), (.026, -.020, .015), (.036, -.01, -.045)], [(0, -.110, -.022), (0, -.075, .004), (0, -.02, .022)]): tube([T_ @ Vector(p) for p in cv(L, 12)], .0055 * s, lt, 6, "strap", flat_=.5)
        q > .6 and [tube([T_ @ Vector((.036 * math.cos(v) * (1 + .12 * i), .006 + .036 * math.sin(v) * (1 + .1 * i), .02 + .045 * i + .02 * math.sin(v + i))) for v in np.linspace(0, TAU, 20)], .0045 * s, lt, 6, "strap") for i in range(3)]
def cape(b, w, mat, L=.95, wid=.20, t=0., wind=(0, .25), q=1., pin=None, name="cape", low=None):   # hangs from both shoulders, moves in the wind
    m, k = int(26 * max(.4, q)), int(56 * max(.4, q)); sw = w.get("sh", 1.) * max(1, w.get("wide", 1.) * .9); R_ = []
    for i in range(m):
        v = i / (m - 1); row = []
        for j in range(k):
            u = j / (k - 1) * 2 - 1; a = u * 1.75; rx, ry = (.172 * sw + .07 * v + (wid - .17) * v), (.118 + .07 * v); x = rx * math.sin(a) * (1 + .10 * v); y = ry * math.cos(a) + .012; z = 1.055 - .035 * abs(u) ** 2 - L * v; f = .016 * (.2 + v) * math.sin(u * 13 + 1.5 * math.sin(v * 4 + t * 2.)) ; p = b.ch @ Vector((x, y, 1.055 - .035 * abs(u) ** 2)); p = p + Vector((0, 0, -L * v)); p.y += f + .05 * v; p.x += f * .4; wv = .25 + .75 * v; amp = v ** 1.3; p.x += wind[0] * amp * (1 + .22 * math.sin(t * 5.2 - v * 5 + u * 2)); p.y += wind[1] * amp * (1 + .30 * math.sin(t * 6.1 - v * 6 + u * 1.5)); p.z += (abs(wind[1]) + abs(wind[0])) * .55 * amp * v; p.z = max(p.z, low if low is not None else .02); row.append(tuple(p))
        R_.append(row)
    o = loft(R_, mat, name, M=b.M, thick=.007)
    for s in (-1, 1): p = b.M @ (b.ch @ Vector((.142 * sw * s, -.082, 1.045))); e = ball("pin", (0, 0, 0), 1., pin or m_bronze5("#e6b04a", .2), 16); e.matrix_world = Matrix.Translation(p) @ b.M.to_3x3().normalized().to_4x4() @ Matrix.Diagonal((.024, .013, .024, 1)) @ Matrix.Scale(b.M.to_scale()[0], 4)
    return o
def ringband(b, w, z, h, mat, off=.012, space="ch", name="belt", k=60):   # a belt round the body
    if isinstance(mat, str): mat = plain_(mat, .7)
    T = b.ch if space == "ch" else b.pel @ Matrix.Translation((0, 0, -HIPZ)); R_ = []
    for zz, o_ in ((z - h / 2, off * .3), (z - h / 2, off), (z - h * .2, off + .004), (z + h * .2, off + .004), (z + h / 2, off), (z + h / 2, off * .3)): R_.append([(lambda r: tuple(T @ Vector((r * math.sin(a), -r * math.cos(a), zz))))(tor(w, z, a, o_)) for a in np.linspace(0, TAU, k)])
    return loft(R_, mat, name, M=b.M)
def headat(b, w): s = HR * w.get("hs", 1.); return b.M @ b.hd @ Matrix.Translation((0, -.012, .245 * w.get("hs", 1.))) @ Matrix.Scale(s, 4)
def neck(b, w, q=1.): tube([b.M @ (b.ch @ Vector((0, .005, 1.03))), b.M @ (b.ch @ Vector((0, 0, 1.08))), b.M @ (b.hd @ Vector((0, -.004, .06)))], .056 * b.M.to_scale()[0] * w.get("neck", 1.), m_flesh(w["skin"], .9), 16 if q > .6 else 8, "neck")
WHO = {}   # filled in cast5.py: id -> dict(..., wear=function)
def fig(id, M, pose=None, face=None, t=0., q=1., look=(0, 0), **more):
    w = {**WHO[id], **more}; w["id"] = w.get("id", id); pose = pose or {}; sc_ = w.get("size", 1.); M = Matrix(M) @ Matrix.Scale(sc_, 4); b = body(w, M, pose); b.w, b.t, b.q, b.pose = w, t, q, pose; H_ = headat(b, w); b.head = H_; neck(b, w, q); b.D = head5(w, H_, face or {}, t, look, q); b.H = w["wear"](b, w, t, q) or {}; return b
def place(x, y, z=0., rz=0., s=1.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(s, 4)
# ---------- poses
def hand(x, y, z, d=(0, -1, 0), p=(0, 0, -1), c=.3, pole=None, **k): r = dict(at=(x, y, z), dir=d, palm=p, curl=c, **k); pole and r.update(pole=pole); return r
def mirror(h): f = lambda v: (-v[0], *v[1:]); return {**h, **{k: f(h[k]) for k in ("at", "dir", "palm", "pole") if k in h}}
def both(h): return dict(hl=h, hr=mirror(h))   # h: for his left hand (+x)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "toon")); import life
def gait5(k, g, lean):   # the real walk of toon/life.py, in the measures of this body (its leg is .60 long)
    q = life.gait(k % 1, g); u = .745; f = {s: ((.072 if s == "L" else -.072), -q[s][0] * u, (q[s][1] - .082) * u) for s in "LR"}; return q, dict(hip=(q["sway"] * u, 0, (q["hips"] - .885) * u), hipt=math.degrees(q["turn"]), lean=lean, twist=-math.degrees(q["turn"]) - 4 * q["arm"], fl=f["L"], fr=f["R"], pl=math.degrees(q["L"][2]), pr=math.degrees(q["R"][2]), pl_=math.degrees(q["L"][2]), pr_=math.degrees(q["R"][2]))
def walk5(k):   # k: steps (1 = both legs once)
    q, d = gait5(k, life.WALK(1.), 4); a = q["arm"]; h = lambda s, w: hand(s * (.215 - .02 * max(0, w)), -.05 - .15 * w, .70 + .035 * max(0, w), (-s * .1 * max(0, w), -.25 - .45 * w, -1), (-s, 0, 0), .5); return {**d, "hl": h(1, a), "hr": h(-1, -a)}
def run5(k): q, d = gait5(k, life.RUN(1.24), 13); a = q["arm"]; h = lambda s, w: hand(s * (.19 - .05 * max(0, w)), -.09 - .20 * w, .85 + .08 * w, (-s * .3 * max(0, w), -.8, .45 + .3 * w), (-s, 0, 0), .8); return {**d, "hl": h(1, a), "hr": h(-1, -a), "nod": -9}
SITTING = dict(hip=(0, .04, -.36), fl=(.09, -.42, .0), fr=(-.09, -.42, .0), kl=(.1, -.4, 1), kr=(-.1, -.4, 1))
def talk(t, k=1.): return dict(open=k * (.10 + .34 * abs(math.sin(t * 9.7)) * (.6 + .4 * math.sin(t * 4.1))))
