"""Who plays in film 5, and what they wear. All our own designs; no real person."""
from fig import *; import fig as fg
BR = lambda: m_bronze5(); GD = lambda: m_bronze5("#f0b848", .18, .7); IR = lambda: m_bronze5("#b9bec8", .22)
def P_(b, sp, v): return b.M @ (sp @ Vector(v))
def sz(b): return b.M.to_scale()[0]
def pin(b, sp, v, r, mat, flat_=.5, d=(0, -1, 0)): p = P_(b, sp, v); z = (b.M.to_3x3().normalized() @ sp.to_3x3() @ Vector(d)).normalized(); e = ball("pin", (0, 0, 0), 1., mat, 20); e.matrix_world = Matrix.Translation(p) @ z.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((r * sz(b), r * sz(b), r * flat_ * sz(b), 1)); return e
def sash(b, w, mat, side=1, thick=.05, name="sash", off=.022):   # a band of cloth over one shoulder, round the body
    R_ = []; q = getattr(b, "q", 1.); K = 90 if q > .6 else 30
    for i in range(11):
        v = i / 10 - .5; row = []
        for a in np.linspace(0, TAU, K):
            u = .5 + .5 * math.sin(a); z = .800 + .262 * u ** 1.15 + v * thick * 2.1 * (1 - .25 * u); r = tor(w, min(z, 1.05), a, off + .006 * math.sin(v * 21 + a * 3 + 1.2 * math.sin(a * 5)) + .004 * math.sin(a * 11 + v * 6)); f = 1.; x = r * math.sin(a) * side; row.append(tuple(b.ch @ Vector((x, -r * math.cos(a), z + .012 * max(0, z - 1.03) / .04))))
        R_.append(row)
    return loft(R_, mat, name, M=b.M, thick=.010)
def strips(b, w, z0, L, mat, trim, n=18, out=.012, name="strip"):   # leather strips of the armour, they swing with the legs
    T = b.pel @ Matrix.Translation((0, 0, -HIPZ)); wi = w.get("wide", 1.); f = [b.leg[s][1] for s in (1, -1)]; P, F, U, K = [], [], [], []
    for row in range(2):
        for i in range(n):
            a = TAU * (i + .5 * row) / n; rx, ry = .160 * wi + out + .012 * (1 - row), .128 * wi ** 1.3 + out + .012 * (1 - row); da = TAU / n * .44; q = len(P)
            for j in range(5):
                v = j / 4; k = .035 * v + .012 * v * math.sin(b.t * 6 + i * 2.1) * b.pose.get("swing", .3); z = z0 - L * (1 - .25 * row) * v
                for s in (-1, 1):
                    c = T @ Vector(((rx + k) * math.sin(a + s * da), -(ry + k) * math.cos(a + s * da), z));
                    if v > .3:
                        for g in f: d = Vector((c.x - g.x, c.y - g.y)); l = d.length; c.x, c.y = (c.x + d.x / l * max(0, .085 - l) * v, c.y + d.y / l * max(0, .085 - l) * v) if l > 1e-4 else (c.x, c.y)
                    P.append(tuple(c)); U.append((s * .5 + .5, v))
            F += [(q + 2 * j, q + 2 * j + 1, q + 2 * j + 3, q + 2 * j + 2) for j in range(4)]
    o = mesh(name, P, F=F, mat=mat, uv=U, M=b.M, smooth=True); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .010; q.offset = 1
    q_ = o.modifiers.new("b", "BEVEL"); q_.width = .003; q_.segments = 2; return o
def m_strip(col, tip="#e6b04a"): return once(("strip", col), lambda: (lambda n: (lambda v: fin(n, n("BsdfPrincipled", Base_Color=n.mix(n.math("GREATER_THAN", v, .80), lin(col), lin(tip)), Metallic=n.math("MULTIPLY", n.math("GREATER_THAN", v, .80), .9), Roughness=.42, Coat_Weight=.2)))(n.xyz(n("UVMap", {"uv_map": "u"}).outputs[0])[1]))(N("strip")))
def cuirass_f(w):   # bronze breast plate with soft muscles, in the space of the chest
    wi, sw = w.get("wide", 1.), w.get("sh", 1.)
    def f(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(p, (0, 0, .92), (.186 * sw, .142 * wi ** .8, .20)); d = sm(d, egg(p, (0, -.004, .76), (.166 * wi, .134 * wi ** 1.25, .14)), .07); d = sm(d, egg(x, (.070 * sw, -.112, .955), (.066, .046, .052)), .03); [None for _ in ()]
        for z, y in ((.865, -.122), (.815, -.124), (.765, -.122)): d = sm(d, egg(x, (.034, y * wi ** 1.1, z), (.030, .024, .022)), .016)
        d = np.maximum(d, .690 + .012 * np.cos(p[..., 0] * 18) - p[..., 2]); d = np.maximum(d, -(np.hypot(p[..., 0] * 1.0, (p[..., 1] + .02) * 1.1) - .082) - np.maximum(0, 1.02 - p[..., 2]) * 9); d = cut(d, egg(x, (.190 * sw, 0, 1.0), (.050, .10, .085)), .02); return np.maximum(d, -(d + .016))
    return f
CU = {}
def cuirass(b, w, mat, q=1.):
    k = (w["id"], q > .6)
    if k not in CU: CU[k] = kept(f"cui1{w.get('wide', 1.), w.get('sh', 1.), q > .6}", lambda: clay.skin(cuirass_f(w), (-.27, -.24, .66), (.27, .24, 1.12), 130 if q > .6 else 46))
    P, F = CU[k]; mesh("cuirass", P, F=F, M=b.M @ b.ch, mat=mat, smooth=True)
def pauldron(b, w, mat, mat2):   # plates on the shoulders
    for sd in (1, -1):
        s, e = b.arm[sd][:2]; d = (e - s).normalized(); o = (Vector((sd, 0, .4))).normalized(); X = b.ch.to_3x3() @ Vector((0, 1, 0))
        for i in range(3): c = s + d * (.012 + .040 * i) + Vector((0, 0, .012 - .006 * i)); u = (Vector((sd * 1., 0, .55)) * (1 - i * .3) + (-d) * .4 * (1 - i * .4)); u = (u - d * u.dot(d) * .5).normalized(); Y = X; Z = u; W_ = Y.cross(Z).normalized(); e_ = ball("plate", (0, 0, 0), 1., mat if i % 2 == 0 else mat2, 28); e_.matrix_world = b.M @ Matrix.Translation(c) @ Matrix(((W_.x, Y.x, Z.x), (W_.y, Y.y, Z.y), (W_.z, Y.z, Z.z))).to_4x4() @ Matrix.Diagonal((.060 - .004 * i, .072 - .006 * i, .044 - .004 * i, 1))
def greaves(b, mat):
    for sd in (1, -1):
        h, k, a = b.leg[sd][:3]; M = b.M; L = [k.lerp(a, u) for u in np.linspace(.10, .92, 10)]; tube([M @ (p + Vector((0, -.004, 0))) for p in L], np.interp(np.linspace(0, 1, 10), [0, .3, 1], [.060, .062, .042]) * sz(b), mat, 20, "greave"); e = ball("kneecap", (0, 0, 0), 1., mat, 20); e.matrix_world = M @ Matrix.Translation(k + Vector((0, -.030, -.005))) @ Matrix.Diagonal((.046, .034, .050, 1))
def bracers(b, mat):
    for sd in (1, -1): s, e, h = b.arm[sd][:3]; tube([b.M @ e.lerp(h, u) for u in np.linspace(.35, .90, 8)], np.interp(np.linspace(0, 1, 8), [0, 1], [.046, .036]) * sz(b), mat, 18, "bracer")
# ---------- helmets, in the space of the head (1 = half a head)
HM = {}
def helm_f(open_=1., neck_=1.):
    def f(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(p, (0, .04, .12), (1.17, 1.14, 1.16)); d = sm(d, limb(x, (.98, -.28, -.15), (.80, -.62, -.72), .24, .13), .16); d = sm(d, limb(p, (0, .92, -.35), (0, 1.22, -.72), .30, .10) - .02, .30)
        inside = egg(p, (0, .04, .10), (1.075, 1.045, 1.07)); inside = sm(inside, limb(x, (.88, -.20, -.15), (.70, -.52, -.74), .23, .125), .16); d = np.maximum(d, -inside); d = np.maximum(d, -.80 - p[..., 2])
        face_ = np.maximum(np.maximum(x[..., 0] - .74 * open_ - .10 * np.clip(-p[..., 2] - .1, 0, 1), p[..., 2] - .46 + .10 * x[..., 0] ** 2), p[..., 1] + .10); d = cut(d, face_, .06); d = np.maximum(d, -np.maximum(-.42 - p[..., 2], np.maximum(p[..., 1] - .35, -p[..., 1] - .35)))
        rim = np.abs(np.maximum(x[..., 0] - .78 * open_, p[..., 2] - .50 + .10 * x[..., 0] ** 2)) - .045; return sm(d, np.maximum(np.maximum(rim, np.abs(egg(p, (0, .04, .12), (1.17, 1.14, 1.16))) - .05), np.maximum(p[..., 1] + .25, .30 - p[..., 2])), .04)
    return f
def crest(M, col, h=.55, L=2.5, cross=False, t=0., wind=0., n=5200, tail=1.):   # real hair on a bronze ridge
    rg = np.random.default_rng(3); a = np.linspace(-.95, L, 40); s = M.to_scale()[0]; X = Vector((1, 0, 0)); c = Vector((0, .04, .12)); R = lambda u, r: (c + Vector((0, -math.sin(-u) * -1. * r if 0 else math.sin(u) * r * 1.0, math.cos(u) * r))) if not cross else (c + Vector((math.sin(u - .75) * r, .05, math.cos(u - .75) * r)))
    ridge = [M @ R(u, 1.16 + .10) for u in a]; tube(ridge, .055 * s, GD(), 10, "ridge"); S, Rr = [], []; m = 7
    for i in range(n):
        u = rg.uniform(-.92, L - .03); v = (u + .92) / (L + .92); side = float(np.clip(rg.normal(0, .055), -.12, .12)); hh = h * (.72 + .5 * math.sin(math.pi * min(1, v * 1.15 + .12))) * rg.uniform(.85, 1.04); q = []
        for j in range(m): k = j / (m - 1); p = R(u + .16 * k * k * tail + wind * .10 * k * k * math.sin(t * 7 + u * 3), 1.24 + hh * k); p += (Vector((side * (1 + 2.2 * k), 0, 0)) if not cross else Vector((0, side * (1 + 2.2 * k), 0))); q.append(tuple(p))
        S.append(q); Rr.append(.017 * (1 - .45 * np.linspace(0, 1, m)))
    curves("crest", np.array(S), np.array(Rr), once(("crest", col), lambda: (lambda n_: (lambda hi: n_.end(n_("BsdfPrincipled", Base_Color=n_.mix(hi["Random"], tuple(v * .55 for v in lin(col)[:3]) + (1,), lin(col)), Roughness=.5, Sheen_Weight=.4)))(n_("HairInfo").outputs))(N("crest"))), M)
def crestmesh(M, col, h=.5):   # the same for the many copies: one shape
    a = np.linspace(-.92, 2.2, 26); P = [];
    for w_ in (-.09, .09):
        for r in (1.18, 1.18 + h):
            for u in a: k = 1.18 + (r - 1.18) * (.72 + .4 * math.sin(math.pi * min(1, (u + .92) / 3.1 * 1.1 + .1))); P.append((w_ * (1.6 if r > 1.2 else 1), .04 + math.sin(u) * k, .12 + math.cos(u) * k))
    n = 26; F = [];  G = lambda i, j: i * n + j
    for j in range(n - 1): F += [(G(0, j), G(1, j), G(1, j + 1), G(0, j + 1)), (G(2, j), G(2, j + 1), G(3, j + 1), G(3, j)), (G(1, j), G(3, j), G(3, j + 1), G(1, j + 1))]
    mesh("crestm", P, F=F, M=M, mat=m_hair5("#0d1c3a" if col == "#2456a8" else col, col, 30.), smooth=True)
def helmet(M, mat, crestc, q=1., t=0., wind=0., open_=1., gold=True, h=.55, L=2.5, cross=False):
    k = (open_, q > .6)
    if k not in HM: HM[k] = kept(f"helm1{open_, q > .6}", lambda: clay.skin(helm_f(open_), (-1.35, -1.3, -1.0), (1.35, 1.6, 1.4), 150 if q > .6 else 46))
    P, F = HM[k]; mesh("helmet", P, F=F, M=M, mat=mat, smooth=True); s = M.to_scale()[0]
    if q > .6 and gold: [tube([M @ Vector((x * (1.19 + .01 * u), -.05 - 1.12 * math.cos(x * .9) * 1. , .42 + .1 * u)) for x in np.linspace(-.62, .62, 16)], .030 * s, GD(), 8, "browband") for u in (0,)]
    crest(M, crestc, h, L, cross, t, wind) if q > .6 else crestmesh(M, crestc, h * .9)
def feather(M, t=0., wind=0., col="#f6efdc", L=1.9, to=(0, -1, 0), at=(0, -.75, 1.12), droop=.75):   # one long soft feather: a middle and hundreds of fine hairs
    d = Vector(to).normalized(); X = Vector((0, 0, 1)).cross(d).normalized(); sw = lambda u: .10 * math.sin(t * 3.1 + u * 2) * (1 + 2 * wind) * u; C_ = [Vector(at) + d * (L * .92 * u) + Vector((0, 0, L * (.62 * u - droop * u * u))) + X * sw(u) for u in np.linspace(0, 1, 40)]; tube([M @ p for p in C_], np.linspace(.030, .006, 40) * M.to_scale()[0], plain_("#efe3c4", .5), 6, "quill"); rg = np.random.default_rng(5); S = []; m = 6
    for i in range(3800):
        u = rg.uniform(.06, 1); j = min(38, int(u * 39)); p = C_[j].lerp(C_[j + 1], u * 39 - j); f = (C_[j + 1] - C_[j]).normalized(); sd = 1 if i % 2 else -1; N_ = X.cross(f); w = .36 * L / 1.9 * (math.sin(math.pi * min(1, .12 + u * .93)) ** .7) * rg.uniform(.75, 1.05); S.append([tuple(p + X * sd * w * k * (1 - .15 * k) + f * w * (.75 * k + .25 * k * k) - N_ * w * .25 * k * k + Vector((0, 0, -.10 * w * k * k))) for k in np.linspace(0, 1, m)])
    curves("feather", np.array(S), np.broadcast_to(.0075 * (1 - .6 * np.linspace(0, 1, m)), (len(S), m)).copy(), once(("fth", col), lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("HairInfo").outputs["Intercept"], lin("#d9c79e"), lin(col)), Roughness=.6, Sheen_Weight=.5)))(N("fth"))), M)
# ---------- shields
def m_mirror(): return once("mirror5", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.93, .95, .96, 1), Metallic=1., Roughness=.02)))(N("mirror5")))
def shield_im():   # the front of a shield of Troy: blue and gold, with a golden horse head in a sun
    f = HERE_T + "/art/shield.png"
    if not os.path.exists(f):
        z = 1024; i = Im.new("RGB", (z, z), (22, 52, 104)); d = ImageDraw.Draw(i); c = z // 2; g, g2, w = (226, 168, 62), (150, 98, 28), (238, 228, 204); d.ellipse((20, 20, z - 20, z - 20), fill=g); d.ellipse((74, 74, z - 74, z - 74), fill=(22, 52, 104))
        for k in range(24): a = TAU * k / 24; d.polygon([(c + 330 * math.sin(a - .07), c - 330 * math.cos(a - .07)), (c + 425 * math.sin(a), c - 425 * math.cos(a)), (c + 330 * math.sin(a + .07), c - 330 * math.cos(a + .07))], fill=w if k % 2 else g)
        d.ellipse((c - 310, c - 310, c + 310, c + 310), fill=g); d.ellipse((c - 286, c - 286, c + 286, c + 286), fill=(16, 38, 80)); H = [(-120, 230), (-105, 120), (-128, 30), (-108, -80), (-52, -165), (-40, -235), (0, -188), (40, -170), (110, -80), (178, 10), (186, 52), (150, 84), (118, 72), (70, 40), (36, 46), (60, 130), (130, 230)]; d.polygon([(c + x, c + y) for x, y in H], fill=g); d.line([(c + x, c + y) for x, y in H + H[:1]], fill=g2, width=9); d.ellipse((c + 40, c - 88, c + 64, c - 64), fill=(16, 38, 80)); [d.line([(c - 60 - 12 * k, c - 150 + 62 * k), (c - 150 - 6 * k, c - 110 + 66 * k)], fill=w, width=16) for k in range(6)]; i = i.filter(ImageFilter.GaussianBlur(1)); i.save(f)
    return f
def shield(M, inside=True, r=.30, q=1., grips=True):   # its front looks to -y. On the inside it is a mirror
    nn = 64 if q > .6 else 22; K = 12 if q > .6 else 5; P, U = [], []
    for j in range(K + 1): v = j / K; P += [(r * v * math.cos(a), -.075 * (1 - v * v) - .010, r * v * math.sin(a)) for a in np.linspace(0, TAU, nn)]; U += [(.5 + .5 * v * math.cos(a), .5 + .5 * v * math.sin(a)) for a in np.linspace(0, TAU, nn)]
    F = [(j * nn + i, j * nn + i + 1, (j + 1) * nn + i + 1, (j + 1) * nn + i) for j in range(K) for i in range(nn - 1)]
    def f(): n = N("shieldf"); i = bpy.data.images.load(shield_im(), check_existing=True); c = n("TexImage", {"image": i}, Vector=n("UVMap", {"uv_map": "u"}).outputs[0]).outputs[0]; a = n("TexNoise", Vector=n.scale(n.obj(), 9.), Scale=1., Detail=8., Roughness=.7).outputs[0]; r_ = n("SeparateColor", i0=c).outputs[0]; return fin(n, n("BsdfPrincipled", Base_Color=n.mix(n.math("MULTIPLY", n.rng(a, .56, .68), .7), c, (.10, .07, .05, 1)), Metallic=n.math("MULTIPLY", n.rng(r_, .4, .7), .85), Roughness=n.math("ADD", .22, n.math("MULTIPLY", a, .3)), Coat_Weight=.4))
    mesh("shield", P, F=F, mat=once("shieldf", f), uv=U, M=M, smooth=True); tube([M @ Vector((r * math.cos(a), -.008, r * math.sin(a))) for a in np.linspace(0, TAU, 48 if q > .6 else 18)], .016 * M.to_scale()[0], GD(), 8 if q > .6 else 5, "shrim", cap=False)
    if inside: P2 = [(x, y * .8 + .004, z) for x, y, z in P]; mesh("mirror", P2, F=[f_[::-1] for f_ in F], mat=m_mirror(), M=M @ Matrix.Scale(.97, 4), smooth=True); q > .6 and grips and [tube([M @ Vector(p) for p in cv([(s * .09, -.03, -.10), (s * .09, .035, 0), (s * .09, -.03, .10)], 12)], .011 * M.to_scale()[0], plain_("#5a3218", .6), 8, "grip") for s in (-1, 1)]
def onarm(b, sd=1): s, e, h = b.arm[sd][:3]; return b.M @ Matrix.Translation(e.lerp(h, .55))
def spear5(b, sd=-1, L=2.1): H_ = b.H_[sd]; p = H_.translation + H_.to_3x3() @ Vector((0, -.022, .05)); u = Vector((0, 0, 1)); s = sz(b); cyl(tuple(p - u * (p.z - b.M.translation.z)), tuple(p + u * (L * s - (p.z - b.M.translation.z))), .012 * s, m_wood("#7a5230"), None, 10); q = p + u * (L * s - (p.z - b.M.translation.z)); cyl(tuple(q), tuple(q + u * .20 * s), .026 * s, IR(), .001, 8)
# ---------- clothes for everybody
def w_long(b, w, t, q):   # a long dress in folds, a belt, a shawl
    d = w["d"]; m = m_cloth5(d["c"], d.get("trim", "#e2ac48"), d.get("reps", 16), stripes=d.get("stripes")); u = m_cloth5(d["c"]); skirt(b, w, d.get("hem", .055), m, wid=.166, flare=d.get("flare", .085), pleat=d.get("pleat", .013), np_=d.get("n", 20), t=t, q=q, wind=b.pose.get("wind", (0, 0))); torso(b, w, u, off=.010, q=q); b.H_ = limbs(b, w, q, (u, d.get("sl", 1.0), d.get("sr", .105)), foot=d.get("foot", "sandal")); ringband(b, w, .735, .035, d.get("belt") or GD(), .020); w.get("over") and w["over"](b, w, t, q); return b.H_
def w_short(b, w, t, q):   # a short tunic
    d = w["d"]; m = m_cloth5(d["c"], d.get("trim", "#f1e3c0"), d.get("reps", 14), (.76, .95)); u = m_cloth5(d["c"]); skirt(b, w, d.get("hem", .36), m, wid=.166, flare=d.get("flare", .060), pleat=.011, np_=17, t=t, q=q, wind=b.pose.get("wind", (0, 0))); torso(b, w, u, off=.010, q=q); b.H_ = limbs(b, w, q, (u, .62, .092), foot=d.get("foot", "sandal")); ringband(b, w, .735, .034, plain_("#6b4122", .55), .020); w.get("over") and w["over"](b, w, t, q); return b.H_
def shawl(col, side=1, trim="#e2ac48"): return lambda b, w, t, q: sash(b, w, m_cloth5(col, trim, 12, (.0, .18)), side, .062)
# ---- the general: as brave as he is small
def w_general(b, w, t, q):
    skirt(b, w, .40, m_cloth5("#f0e6d0", "#2456a8", 14, (.72, .93)), wid=.172, flare=.07, pleat=.010, np_=18, t=t, q=q); torso(b, w, m_cloth5("#f0e6d0"), low=.80, off=.004, q=q); b.H_ = limbs(b, w, q, (m_cloth5("#f0e6d0"), .55, .098), foot="boot"); cuirass(b, w, BR(), q); strips(b, w, .725, .235, m_strip("#1d3f7c"), None, 16); ringband(b, w, .728, .040, GD(), .030); greaves(b, BR()); bracers(b, BR()); pauldron(b, w, BR(), GD()); pin(b, b.ch, (0, -.168, .925), .036, GD(), .4); [tube([P_(b, b.ch, (.036 * math.sin(a) * r_, -.176, .925 + .036 * math.cos(a) * r_)) for r_ in (1.0, 1.55)], [.007 * sz(b), .002 * sz(b)], GD(), 6, "ray") for a in np.arange(12) * TAU / 12]
    w.get("cape", 1) and cape(b, w, m_cloth5("#2456a8", "#f0c050", 12, (.88, .98)), .84, .27, t, b.pose.get("wind", (0, .06)), q)
    if not w.get("nohelm"): M = b.head @ Matrix.Translation((0, 0, .03)); helmet(M, BR(), "#2f6fd0", q, t, .4, h=.62, L=2.35); w.get("fish") and fish(M @ Matrix.Translation((.1, -.15, 1.42)), t); q > .6 and w.get("feather", 1) and feather(M, t, to=w.get("fto", (.25, -1, .1)), L=w.get("fl", 1.9))
    return b.H_
def fish(M, t, col="#7fb4c8"):   # a surprised fish
    k = .10 * math.sin(t * 14); f = lambda p: sm(egg(p, (0, 0, 0), (.62, .22, .30)), egg(p, (.70, .0, .02), (.24, .05, .34)), .16); P, F = clay.skin(f, (-.75, -.35, -.5), (1.05, .35, .5), 70); P[:, 1] += k * np.clip(P[:, 0] + .1, 0, 2) ** 2; o = mesh("fish", P, F=F, M=M, mat=once("fishm", lambda: (lambda n: (lambda p: n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(n.xyz(p)[2], -.2, .15), lin("#e9eef0"), lin("#4f86a6")), Roughness=.18, Metallic=.35, Coat_Weight=1., Coat_Roughness=.05, Normal=n("Bump", Strength=.4, Distance=.01, Height=n("TexVoronoi", Vector=n.scale(p, 16.), Scale=1.).outputs["Distance"]))))(n.obj()))(N("fishm"))), smooth=True)
    for s in (-1, 1): e = ball("feye", (0, 0, 0), 1., plain_("#ffffff", .15, 0., 1.), 20); e.matrix_world = M @ Matrix.Translation((-.42, s * .165, .07)) @ Matrix.Scale(.085, 4); e = ball("fpup", (0, 0, 0), 1., plain_("#060505", .1, 0., 1.), 14); e.matrix_world = M @ Matrix.Translation((-.435, s * .225, .07)) @ Matrix.Diagonal((.045, .035, .045, 1))
    mo = ball("fm", (0, 0, 0), 1., plain_("#5a1f1c", .5), 14); mo.matrix_world = M @ Matrix.Translation((-.60, 0, -.04)) @ Matrix.Diagonal((.05, .06, .075, 1)); return o
# ---- soldiers of Troy
def w_soldier(b, w, t, q):
    skirt(b, w, .40, m_cloth5("#efe4cc", "#2456a8", 14, (.72, .93)), wid=.166, flare=.06, pleat=.010, np_=16, t=t, q=q); torso(b, w, m_cloth5("#efe4cc"), low=.80, off=.004, q=q); b.H_ = limbs(b, w, q, (m_cloth5("#efe4cc"), .55, .092), foot="boot" if q > .6 else "sandal"); cuirass(b, w, BR(), q); strips(b, w, .725, .215, m_strip("#1d3f7c"), None, 14 if q > .6 else 9); greaves(b, BR()); q > .6 and bracers(b, BR()); q > .6 and pauldron(b, w, BR(), GD())
    not w.get("nohelm") and helmet(b.head @ Matrix.Translation((0, 0, .03)), BR(), "#2456a8", q, t, .3)
    g = b.pose.get("gear", "both")
    if g in ("both", "spear"): spear5(b, -1)
    if g in ("both", "shield"): shield(b.M @ Matrix.Translation(b.arm[1][1].lerp(b.arm[1][2], .7) + Vector((.03, -.075, 0))) @ Matrix.Rotation(math.radians(b.pose.get("srz", 18)), 4, "Z"), q > .6, q=q)
    if g == "mirror": shield(b.M @ Matrix.Translation(b.arm[1][2].lerp(b.arm[-1][2], .5) + Vector((0, -.05, .02))) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.radians(-b.pose.get("sup", 0)), 4, "X"), True, .34, q=q)
    return b.H_
# ---- the king: warm smile, cold heart
def w_king(b, w, t, q):
    pu = "#5a1f6e"; skirt(b, w, .035, m_cloth5("#f4ead2", "#c98f2a", 18), wid=.176, flare=.105, pleat=.014, np_=24, t=t, q=q); torso(b, w, m_cloth5("#f4ead2"), off=.012, q=q); b.H_ = limbs(b, w, q, (m_cloth5(pu, "#e8b44c", 7, (.72, .97)), 1.75, .150), foot="boot"); robe5(b, w, m_cloth5(pu, "#e8b44c", 26, (.86, .975), silk=.12), t, q); sash(b, w, m_cloth5(pu, "#e8b44c", 12, (.0, .22), silk=.12), 1, .075); ringband(b, w, .742, .060, GD(), .026); pin(b, b.ch, (0, -.200 * w["wide"] ** .8, .742), .040, m_gem("#1f9d6a"), .5)
    K = [P_(b, b.ch, (.150 * math.sin(a), -.145 - .020 * math.cos(a), 1.0 - .105 * math.cos(a) ** 1)) for a in np.linspace(-1.35, 1.35, 17)]
    for i, p in enumerate(K): e = ball("chain", (0, 0, 0), 1., GD(), 14); e.matrix_world = Matrix.Translation(p) @ Matrix.Scale((.021 if i % 2 else .015) * sz(b), 4)
    pin(b, b.ch, (0, -.186, .880), .032, m_gem("#c2286a"), .5); crown(b.head @ Matrix.Translation((0, .0, .02)) @ Matrix.Rotation(math.radians(w.get("crt", 0)), 4, "Y")); q > .6 and rings(b); return b.H_
def rings(b):
    for sd in (1, -1):
        M = b.H_[sd]
        for x, c in ((.010, "#c2286a"), (-.026, "#1f9d6a")): p = M @ Vector((x, -.006, .074)); e = ball("ring", (0, 0, 0), 1., GD(), 14); e.matrix_world = Matrix.Translation(p) @ Matrix.Scale(.0155 * sz(b), 4); e = ball("gem", (0, 0, 0), 1., m_gem(c), 12); e.matrix_world = Matrix.Translation(M @ Vector((x, .012, .076))) @ Matrix.Scale(.0095 * sz(b), 4)
def m_gem(c): return once(("gem", c), lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin(c), Roughness=.04, Coat_Weight=1., Transmission_Weight=.35, IOR=1.7, Emission_Color=lin(c), Emission_Strength=.25)))(N("gem")))
def crown(M):   # tall, golden, much too big: towers and suns
    s = M.to_scale()[0]; g = GD(); n = 96; P = []; T_ = lambda a: .10 * max(0, math.cos(a * 4)) ** 6 * 5.2 + .10 * max(0, math.cos(a * 4 + math.pi)) ** 6 * 2.4; Rr = lambda z: 1.10 + .13 * z; R_ = [[(Rr(z0) * math.sin(a) * 1.0, .04 - Rr(z0) * .98 * math.cos(a), .44 + (z0 if z0 < .39 else .40 + T_(a))) for a in np.linspace(0, TAU, n)] for z0 in (0., .05, .12, .2, .3, .38, .5)]
    o = loft(R_, m_bronze5("#f2b63e", .14, .9), "crown", M=M, thick=.07); [tube([M @ Vector((Rr(z) * 1.012 * math.sin(a), .04 - Rr(z) * .99 * math.cos(a), .44 + z)) for a in np.linspace(0, TAU, 60)], r * s, g, 10, "crr", cap=False) for z, r in ((.02, .055), (.36, .038))]
    for i in range(8):
        a = TAU * i / 8; big = i % 2 == 0; z = .40 + (.52 if big else .24); p = M @ Vector((Rr(.5) * 1.03 * math.sin(a), .04 - Rr(.5) * 1.0 * math.cos(a), .44 + z + .05)); e = ball("cb", (0, 0, 0), 1., m_gem("#c2286a") if big else g, 18); e.matrix_world = Matrix.Translation(p) @ Matrix.Scale((.085 if big else .06) * s, 4); e = ball("cg", (0, 0, 0), 1., m_gem("#1f7fd0" if i % 2 else "#1f9d6a"), 18); e.matrix_world = M @ Matrix.Translation((Rr(.2) * 1.03 * math.sin(a), .04 - Rr(.2) * 1.01 * math.cos(a), .44 + .19)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Diagonal((.085, .05, .10, 1))
def robe5(b, w, mat, t, q):   # an open coat: hangs from the shoulders at the back and at both sides
    m, k = int(28 * max(.4, q)), int(90 * max(.4, q)); wi, sw = w.get("wide", 1.), w.get("sh", 1.); R_ = []
    for i in range(m):
        v = i / (m - 1); z = 1.05 + (.030 - 1.05) * v; row = []
        for j in range(k):
            a = math.pi + (j / (k - 1) * 2 - 1) * 2.45; r0 = .176 * max(sw, wi) + .035 + .13 * v ** 1.1; ry = .150 * wi + .02 + .15 * v ** 1.1; f = .017 * (.15 + v) * (math.sin(a * 21 + 1.3 * math.sin(v * 3)) + .4 * math.sin(a * 43)); top = min(1, v * 9); x = (r0 * (.62 + .38 * top) + f) * math.sin(a); y = -(ry * (.6 + .4 * top) + f) * math.cos(a); p = b.ch @ Vector((x, y, 1.05)); q_ = b.pel @ Vector((x, y, 0)); u = min(1, v * 1.4); p = Vector((p.x * (1 - u) + q_.x * u, p.y * (1 - u) + q_.y * u, p.z - (1.05 - z))); wd_ = b.pose.get("wind", (0, 0)); p.x += wd_[0] * v * v; p.y += wd_[1] * v * v + .03 * v * v * math.sin(t * 2 + a * 2) * .4; row.append(tuple(p))
        R_.append(row)
    return loft(R_, mat, "coat", M=b.M, thick=.010)
# ---- Cassandra: tired eyes, stars on her cloak
def m_stars(col="#26304f"):
    def f(): n = N("starcloth"); p = n.obj(); v = n("TexVoronoi", Vector=n.scale(p, 15.), Scale=1.).outputs; s = n.math("MULTIPLY", n.rng(v["Distance"], .13, .09), n.math("GREATER_THAN", n("SeparateColor", i0=v["Color"]).outputs[0], .35)); a = n("TexNoise", Vector=n.scale(p, 4.), Scale=1., Detail=5.).outputs[0]; w = n("TexNoise", Vector=n.scale(p, 260.), Scale=1.).outputs[0]; c0 = lin(col); return fin(n, n("BsdfPrincipled", Base_Color=n.mix(s, n.mix(a, tuple(v_ * .6 for v_ in c0[:3]) + (1,), tuple(v_ * 1.4 for v_ in c0[:3]) + (1,)), lin("#f0cf7c")), Metallic=n.math("MULTIPLY", s, .7), Roughness=n.math("SUBTRACT", .85, n.math("MULTIPLY", s, .5)), Sheen_Weight=.4, Normal=n("Bump", Strength=.2, Distance=.0015, Height=w)))
    return once(("stars", col), f)
def w_cass(b, w, t, q):
    d = w["d"]; m = m_cloth5("#8fa3b8", "#e6d9b8", 16); skirt(b, w, .05, m, wid=.158, flare=.075, pleat=.014, np_=21, t=t, q=q); torso(b, w, m_cloth5("#8fa3b8"), off=.008, q=q); b.H_ = limbs(b, w, q, (m_cloth5("#8fa3b8"), .8, .10)); ringband(b, w, .745, .030, plain_("#5a4632", .6), .018); cape(b, w, m_stars(), .96, .24, t, b.pose.get("wind", (0, .03)), q, m_bronze5("#c9ccd6", .2)); sash(b, w, m_stars(), -1, .055)
    if q > .6: H_ = b.head; tube([H_ @ Vector((1.045 * math.sin(a), .05 - 1.0 * math.cos(a), .52 - .06 * math.cos(a))) for a in np.linspace(-1.9, 1.9, 40)], .020 * H_.to_scale()[0], m_bronze5("#c9ccd6", .2), 8, "band"); e = ball("moonpin", (0, 0, 0), 1., m_bronze5("#e7e9f0", .12), 20); e.matrix_world = H_ @ Matrix.Translation((0, -.965, .47)) @ Matrix.Diagonal((.075, .035, .075, 1))
    return b.H_
# ---- Medusa
def m_scales(c1, c2, belly, k=17.):   # skin of a small snake. Attribute c: r = back or belly, g = along the body
    def f(): n = N("scl"); a = n("SeparateColor", i0=n("Attribute", {"attribute_name": "c"}).outputs["Color"]).outputs; p = n.obj(); v = n("TexVoronoi", Vector=n.scale(p, (k * 1.2, k * 1.2, k)), Scale=1.).outputs["Distance"]; b_ = n.math("SINE", n.math("MULTIPLY", a[1], 62.)); w = n("TexNoise", Vector=n.scale(p, 5.), Scale=1., Detail=3.).outputs[0]; c = n.mix(n.rng(n.math("ADD", b_, n.math("SUBTRACT", w, .5)), .1, .45), lin(c1), lin(c2)); c = n.mix(n.rng(a[0], .35, .65), c, lin(belly)); c = n.mix(n.math("MULTIPLY", n.rng(v, .28, .55), .35), c, (.02, .03, .02, 1)); return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=.30, Coat_Weight=.6, Coat_Roughness=.12, Subsurface_Weight=.12, Subsurface_Scale=.01, Normal=n("Bump", Strength=.5, Distance=.02, Height=n.math("SUBTRACT", 1., v))))
    return once(("scl", c1, c2), f)
SN5 = dict(L=dict(c=("#2f7f86", "#8fd0c8", "#e4efdc"), eye=("#4a3206", "#e6b12c"), h=.92, brow=0, inn=1.), R=dict(c=("#5a2f63", "#a86aa8", "#efdce0"), eye=("#5a1c08", "#f08030"), h=1.0, brow=1, inn=0.), K=dict(c=("#5f9a2c", "#c8dc4a", "#f7f2c4"), eye=("#1c3a0c", "#7cc23a"), h=1.14, brow=0, inn=.2, silly=1))
SNH = {}
def snakehead(id, M, fc, t, look=(0, 0), q=1.):   # M: middle of the head, it looks to -y; 1 = half its width
    S = SN5[id]; op = fc.get("open", 0.); o_ = round(min(1, op) * 5) / 5; k = (id, o_, q > .6); silly = S.get("silly", 0)
    if k not in SNH:
        def f(p):
            x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); up = egg(p, (0, .10, .08), (.92, 1.0, .70)); up = sm(up, egg(x, (.30, -.92, -.02), (.42, .52, .33)), .30); up = sm(up, egg(x, (.50, -.36, .42), (.42, .42, .40)), .20); a = .75 * o_; J = rotm(math.degrees(a)); pv = A((0, .25, -.22)); qq = (p - pv) @ J + pv; qx = np.stack([np.abs(qq[..., 0]), qq[..., 1], qq[..., 2]], -1); jaw = sm(egg(qx, (.26, -.80, -.34), (.40, .56, .17)), egg(qx, (0, .05, -.30), (.74, .75, .26)), .25)
            if o_ > .05: up = cut(up, egg(x, (0, -.75, -.36 - .1 * o_), (.62, .90, .16 + .30 * o_)), .06); jaw = cut(jaw, egg(qx, (0, -.72, -.22), (.50, .66, .12)), .05)
            d = sm(up, jaw, .05 if o_ > .05 else .03); return sm(d, limb(p, (0, .55, -.10), (0, 1.1, -.35), .62, .52), .30)
        SNH[k] = kept(f"snh1{o_, q > .6}", lambda: clay.skin(f, (-1.1, -1.65, -1.5), (1.1, 1.75, 1.05), 110 if q > .6 else 34))
    P, F = SNH[k]; s = M.to_scale()[0]; o = mesh("snh", P, F=F, M=M, mat=m_scales(*S["c"], 7.), smooth=True); col = np.zeros((len(P), 3), np.float32); col[:, 0] = np.clip((-P[:, 2] - .12) / .25, 0, 1); col[:, 1] = P[:, 1] * .05 + .3; color(o, col); bl = math.exp(-(((t * .31 + S["h"]) % 1 - .5) / .02) ** 2); ang = fc.get("angry", S["brow"] * .5); inn = fc.get("inn", S["inn"] * .5); slit = max(bl, fc.get("slit", 0.)); sk = plain_(S["c"][0], .35, 0., .4)
    for sd in (-1, 1):
        c = (sd * .50, -.52, .50); ER = (.34, .30, .37); R = Matrix.Rotation(sd * math.radians(22), 4, "Z") @ Matrix.Rotation(math.radians(-6), 4, "X"); E = M @ Matrix.Translation(c) @ R; lk = (look[0] - sd * 16 + (sd * 9 if silly else 0), look[1] + (sd * 5 if silly else 0)); e = ball("snye", (0, 0, 0), 1., m_eye5(*S["eye"], 0., True), 34); e.matrix_world = E @ Matrix.Diagonal((*ER, 1)) @ Matrix.Rotation(math.radians(lk[0]), 4, "Z") @ Matrix.Rotation(math.radians(-lk[1]), 4, "X"); top_ = (52 - 26 * ang - 8 * inn + (12 if silly else 0)) * (1 - slit) - 10 * slit; lid(M, c, R @ Matrix.Rotation(sd * math.radians(-20 * ang + 14 * inn), 4, "Y"), ER, 92, top_, sk, False, s); lid(M, c, R, ER, -92, -50 + 40 * slit + 10 * fc.get("smile", 0), sk, False, s); k_ = ball("spark", (0, 0, 0), 1., m_glow("#ffffff", 2.2), 12); k_.matrix_world = E @ Matrix.Translation((-.08, -.27, .13)) @ Matrix.Diagonal((.06, .02, .07, 1)); k_.hide_render = slit > .5
    w_ = .52; cu = .10 * fc.get("smile", .8 if silly else .1) - .10 * inn - .05 * ang; dn = plain_("#1c2416", .5)
    if o_ < .05: bv = BVHTree.FromPolygons([tuple(v) for v in P], [tuple(int(i) for i in f) for f in F]); L = [(u * w_, -.18 + cu * (u * u - .3)) for u in np.linspace(-1, 1, 21)]; H_ = [bv.ray_cast(Vector((x, -2.5, z)), Vector((0, 1, 0)))[0] for x, z in L]; tube([M @ (h + Vector((0, -.008, 0))) for h in H_ if h], .024 * s, dn, 6, "snm")
    else: m_ = ball("snt", (0, 0, 0), 1., plain_("#c9465a", .4), 16); m_.matrix_world = M @ Matrix.Translation((0, -.62, -.36 - .30 * o_)) @ Matrix.Rotation(.5 * o_, 4, "X") @ Matrix.Diagonal((.26, .48, .07, 1)); mm = ball("snin", (0, 0, 0), 1., plain_("#4a0f1c", .6), 16); mm.matrix_world = M @ Matrix.Translation((0, .0, -.26)) @ Matrix.Diagonal((.50, .45, .22, 1))
    if silly: e = ball("tooth", (0, 0, 0), 1., plain_("#fffaf0", .25, 0., .6), 14); e.matrix_world = M @ Matrix.Translation((.12, -1.27, -.27)) @ Matrix.Diagonal((.075, .05, .11, 1))
    for sd in (-1, 1): e = ball("nostril", (0, 0, 0), 1., dn, 10); e.matrix_world = M @ Matrix.Translation((sd * .20, -1.355, .06)) @ Matrix.Diagonal((.035, .02, .03, 1))
    fc.get("tongue") and tongue(M, s, t)
def tongue(M, s, t): w = .12 * math.sin(t * 21); L = [(0, -1.25, -.20), (w * .5, -1.7, -.22), (w, -2.0, -.16)]; m = plain_("#d23a55", .35); tube([M @ Vector(p) for p in cv(L, 10)], .035 * s, m, 6, "tng"); [tube([M @ Vector(p) for p in cv([L[-1], (w + sd * .10, -2.18, -.10), (w + sd * .20, -2.28, -.02)], 6)], [.030 * s, .025 * s, .02 * s, .016 * s, .012 * s, .006 * s], m, 6, "tng") for sd in (-1, 1)]
SNK = dict(L=((.52, .18, .74), (1.02, -.02, 1.10), (1.42, -.42, .92), 1.), R=((-.52, .18, .74), (-1.02, -.02, 1.10), (-1.40, -.42, .96), -1.), K=((.02, .10, 1.0), (.10, .20, 1.62), (.05, -.30, 2.02), 0.))
def snakes(b, w, t, fcs={}, looks={}, q=1., pos={}):   # three of them. pos: another place for a head (space of her head)
    H_ = b.head; s = H_.to_scale()[0]
    for id, (a, m, e, sd) in SNK.items():
        S = SN5[id]; wv = Vector((.07 * math.sin(t * 1.7 + sd * 2), .05 * math.sin(t * 1.3 + sd), .05 * math.sin(t * 2.1 + sd * 3))); e = Vector(pos.get(id, e)) + wv; m = Vector(m).lerp((Vector(a) + e) / 2, .35 if id in pos else 0) + wv * .5; lk = looks.get(id, (0, 0)); fw = Matrix.Rotation(math.radians(lk[0]), 3, "Z") @ Matrix.Rotation(math.radians(-lk[1] + 8), 3, "X"); bk = e - fw @ Vector((0, -.42 * S["h"], 0)); L = cv([Vector(a) - Vector((0, 0, .15)), a, m, bk, e], 44); R = np.interp(np.linspace(0, 1, 44), [0, .12, .5, .85, 1], [.20, .185, .160, .150, .165]) * S["h"]; o = tube(L, R, m_scales(*S["c"], 7.), 20 if q > .6 else 9, "snb"); o.matrix_world = H_; n = len(o.data.vertices); P = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); C = np.array(L); i = np.linalg.norm(P[:, None] - C[None], axis=2).argmin(1); col = np.zeros((n, 3), np.float32); col[:, 0] = np.clip((-(P[:, 1] - C[i, 1]) * .9 - (P[:, 2] - C[i, 2]) * .4) * 6 - .1, 0, 1); col[:, 1] = i / 44; color(o, col); snakehead(id, H_ @ Matrix.Translation(e) @ fw.to_4x4() @ Matrix.Scale(.30 * S["h"], 4), fcs.get(id, {}), t, (0, 0), q)
def blindfold(b, up=0., t=0., k=1., off=None):   # an old strip of cloth. up: pushed up; k 0..1 how loose; off: flies away (Matrix)
    H_ = b.head; m = m_linen(); n = 60; R_ = []; h = .23
    for v in np.linspace(-1, 1, 9): R_.append([((1.075 + .012 * math.sin(a * 9 + v * 3)) * math.sin(a), .0 - (1.045 + .012 * math.sin(a * 7 + v * 4)) * math.cos(a) * (1. if math.cos(a) < .2 else 1. - .045 * math.cos(a) ** 6 * 0), -.05 + up * (.62 - .25 * (1 - math.cos(a)) / 2) + v * h * (1 - .45 * abs(math.sin(a / 2)) ** 3) + .02 * math.sin(a * 11 + v * 2) + .10 * (1 - math.cos(a)) / 2) for a in np.linspace(0, TAU, n)])
    M = H_ if off is None else off; loft(R_, m, "blind", M=M, thick=.022)
    for sd in (-1, 1):   # the two ends behind her head
        W_ = [];
        for i in range(16): v = i / 15; c = Vector((sd * (.06 + .30 * v) + .10 * math.sin(t * 3 + v * 4 + sd) * v, 1.08 + .30 * v + .10 * math.sin(t * 2.6 + v * 5), .05 + up * .3 - (.95 + .2 * sd) * v ** 1.1 + .15 * k * math.sin(t * 2.2 + v * 3) * v)); W_.append([tuple(c + Vector((u * .13 * (1 - .15 * v), .03 * math.sin(u * 3 + v * 9), .02 * u))) for u in np.linspace(-1, 1, 7)])
        loft(W_, m, "blindend", M=M, thick=.018)
    e = ball("knot", (0, 0, 0), 1., m, 18); e.matrix_world = M @ Matrix.Translation((0, 1.08, .06 + up * .3)) @ Matrix.Diagonal((.13, .08, .10, 1))
def m_linen():   # old, thin, with small holes
    def f(): n = N("linen5"); p = n.obj(); x, y, z = n.xyz(p); g = n.math("MAXIMUM", n.math("SINE", n.math("MULTIPLY", z, 95.)), n.math("SINE", n.math("MULTIPLY", n.math("ARCTAN2", x, y), 95.))); a = n("TexNoise", Vector=n.scale(p, 4.), Scale=1., Detail=7., Roughness=.7).outputs[0]; c = n.mix(n.rng(a, .3, .7), lin("#a08a64"), lin("#e6d8b8")); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.95, Sheen_Weight=.4, Transmission_Weight=0., Normal=n("Bump", Strength=.5, Distance=.012, Height=n.math("ADD", g, n.math("MULTIPLY", a, 2.)))))
    return once("linen5", f)
def w_medusa(b, w, t, q):
    c = w.get("dress", "#6a2f62"); skirt(b, w, .05, m_cloth5(c, "#e2ac48", 16, silk=.10), wid=.150, flare=.085, pleat=.015, np_=23, t=t, q=q, wind=b.pose.get("wind", (0, 0))); torso(b, w, m_cloth5(c, silk=.10), off=.007, q=q, pleat=.006); b.H_ = limbs(b, w, q, (m_cloth5("#2f6f70", "#e2ac48", 7, (.74, .97)), .95, .115)); ringband(b, w, .755, .045, GD(), .016); sash(b, w, m_cloth5("#2f6f70", "#e2ac48", 14, (.0, .2)), 1, .050); pin(b, b.ch, (.095, -.112, 1.035), .026, m_gem("#1f9d6a"), .5); pin(b, b.ch, (0, -.142, .755), .026, m_gem("#1f9d6a"), .5)
    if q > .6:   # a golden ring in the shape of a snake round the arm
        s, e, h = b.arm[-1][:3]; d = (e - s).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); tube([b.M @ (s.lerp(e, .45 + .30 * u) + (X * math.cos(u * 15) + Y * math.sin(u * 15)) * .058) for u in np.linspace(0, 1, 50)], .0085 * sz(b), GD(), 8, "armring")
    n = w.get("bf", 0.)
    if n is not None: blindfold(b, n, t, b.pose.get("loose", .4))
    snakes(b, w, t, w.get("sf", {}), w.get("sl", {}), q, w.get("sp", {})); return b.H_
# ---------- everybody
SK1, SK2, SK3 = (.56, .33, .20), (.46, .25, .14), (.62, .40, .27); BLK, BRN, DKB, GRY, GIN, WHT = ("#120d0b", "#2c1e18"), ("#2a160b", "#5c351c"), ("#1a100b", "#3c2517"), ("#6e6a66", "#b9b3aa"), ("#5a2410", "#a8541f"), ("#b9b2a6", "#f1ebdf")
fringe = lambda k=1.: [((-.10, -.44, .96), (-.30, -.76, .80), (-.44, -.88, .60), .13 * k), ((.08, -.46, .97), (.02, -.82, .84), (-.12, -.95, .66), .13 * k), ((.30, -.40, .92), (.36, -.74, .80), (.28, -.90, .63), .13 * k), ((.52, -.30, .78), (.64, -.60, .66), (.68, -.74, .46), .12 * k), ((-.42, -.28, .86), (-.66, -.56, .68), (-.76, -.68, .46), .11 * k)]
def curly(r=.20, n=46, c=(0, .08, .20), rr=(.98, .92, .92), z0=.05, y0=-.55, seed=1): return [(p, tuple(A(p) + A((.05 * math.sin(i * 7), -.02, .05))), tuple(A(p) + A((.10 * math.sin(i * 7), -.05, .02))), r) for i, p in enumerate(curls(c, n, rr, seed)) if (p[2] > z0 or p[1] > .25) and not (p[1] < y0 and p[2] < .55)]
def longhair(n=11, L=1.3, r=.17, wave=.10, front=True, seed=2):
    rg = np.random.default_rng(seed); out = []
    for i in range(n): a = math.pi * (.10 + .80 * i / (n - 1)) ; x, y = 1.0 * math.cos(a), .95 * math.sin(a) * .95 + .02; l = L * rg.uniform(.85, 1.1); out.append(((x * .92, y * .85, .25), (x * 1.08 + rg.uniform(-wave, wave), y * 1.05 + .04, -.35 * l), (x * 1.0 + rg.uniform(-wave, wave), y * 1.0 + .06, -1.0 * l), r))
    return out + (fringe(.9) if front else [])
BEARDK = [((.86, -.28, -.10), (.80, -.52, -.52), (.62, -.80, -.92), .17), ((-.86, -.28, -.10), (-.80, -.52, -.52), (-.62, -.80, -.92), .17)] + [((x * .9, -.66 + .15 * abs(x), -.62), (x, -.88 + .2 * abs(x), -.92), (x * .9 + .06 * math.sin(x * 9), -.86 + .2 * abs(x), -1.28 + .25 * abs(x)), .16) for x in (-.55, -.33, -.11, .11, .33, .55)] + [((s * .06, -1.0, -.36), (s * .32, -.98, -.42), (s * .60, -.82, -.34), .080) for s in (-1, 1)]
MUST = [((s * .04, -1.02, -.36), (s * .34, -1.02, -.44), (s * .72, -.84, -.24), .105) for s in (-1, 1)]
SHORTB = [((s * .88, -.20, -.10), (s * .82, -.46, -.50), (s * .55, -.72, -.78), .13) for s in (-1, 1)] + [((x, -.70 + .15 * abs(x), -.66), (x, -.84 + .2 * abs(x), -.80), (x * .9, -.84 + .2 * abs(x), -.94), .13) for x in (-.36, -.12, .12, .36)] + [((s * .05, -1.0, -.37), (s * .30, -.97, -.42), (s * .54, -.82, -.40), .070) for s in (-1, 1)]
WHO.update({
    "medusa": dict(skin=(.27, .37, .22), bc=(.17, .33, .25), blush=.5, eye=("#06502c", "#5dffb0"), es=1.10, eh=1.0, lash=1, wing=1.2, lidc=(.20, .27, .22), hood=.30, brow=.028, hairc=("#0c2420", "#1f4a40"), browc="#0c2420", tufts=longhair(11, 1.15, .19, .14, False) + [((.10, -.52, .92), (.42, -.80, .74), (.78, -.66, .30), .15), ((-.02, -.52, .94), (-.40, -.80, .74), (-.80, -.64, .28), .15), ((.52, -.40, .72), (.86, -.48, .30), (.98, -.34, -.22), .13), ((-.52, -.40, .72), (-.88, -.46, .30), (-1.0, -.32, -.22), .13)], cap=dict(long=.75, side=0, fz=-.34, fr=1.0), lip="#4a2038", lipk=1.4, mw=.90, jaw=.33, chin=.6, ck=.40, waist=.80, sh=.90, wide=.94, neck=.86, arm=.86, hs=.98, size=1.02, wear=w_medusa, bf=0.),
    "general": dict(skin=SK2, eye=("#23160c", "#7a4a20"), es=.92, brow=.072, bush=1, hairc=BLK, beardc=("#17100c", "#38251a"), tufts=None, beard=MUST, jaw=.52, jawz=-.62, chin=1., nw=.14, nd=.13, nh=1.25, browb=.6, wide=1.12, sh=1.18, arm=1.15, legk=1.12, hs=1.04, size=.90, wear=w_general, seed=3),
    "king": dict(skin=SK3, eye=("#2a2436", "#7d86b8"), es=.86, hood=.35, brow=.052, hairc=WHT, browc="#8d8272", tufts=longhair(9, .62, .19, .10, False), cap=dict(long=.45, side=.2), beard=BEARDK, nw=.13, nd=.17, nh=1.4, bridge=1, jaw=.42, blush=.9, wide=1.42, belly=2.2, sh=1.12, hs=1.02, size=1.06, wear=w_king, seed=5),
    "cass": dict(skin=(.60, .40, .30), eye=("#33333f", "#8fa0b4"), es=1.12, hood=.42, shadow=.42, blush=.25, brow=.030, hairc=("#15101c", "#3a2f4a"), tufts=longhair(12, 1.65, .16, .22, False, 7) + [((.06, -.50, .95), (.30, -.86, .72), (.52, -.86, .24), .13), ((-.04, -.50, .95), (-.34, -.84, .72), (-.66, -.76, .20), .14), ((-.40, -.35, .85), (-.80, -.55, .45), (-.95, -.45, -.15), .12), ((.45, -.35, .82), (.86, -.50, .40), (.99, -.38, -.20), .12), ((.1, .1, 1.08), (.24, .0, 1.24), (.44, -.02, 1.25), .06)], cap=dict(long=.95, side=0), jaw=.33, mw=.72, lip="#6e3a3a", waist=.84, sh=.88, wide=.92, neck=.86, arm=.84, size=.98, wear=w_cass, d={}, seed=7),
    "capt": dict(skin=(.47, .24, .13), eye=("#1a3440", "#4f9ab8"), es=.90, brow=.060, bush=1, hairc=GIN, tufts=curly(.19, 50, seed=3), beard=BEARDK, nw=.15, nd=.14, nh=1.2, blush=1., wide=1.14, sh=1.16, arm=1.15, wear=w_short, d=dict(c="#2f7d86", trim="#f4ead0"), over=shawl("#e6d3a6", -1, "#2f7d86"), seed=4),
    "sol": dict(skin=SK1, eye=("#2a1a0e", "#8a5526"), brow=.048, hairc=BLK, tufts=None, wear=w_soldier, seed=2), "sol2": dict(skin=SK2, eye=("#23160c", "#6a4420"), brow=.050, hairc=DKB, beard=SHORTB, tufts=None, wide=1.08, sh=1.1, nw=.13, wear=w_soldier, seed=6), "sol3": dict(skin=SK3, eye=("#1e3a30", "#5f9a78"), brow=.044, hairc=GIN, beard=MUST, tufts=None, size=1.06, hs=.96, jaw=.34, wear=w_soldier, seed=8),
    "kid1": dict(skin=SK1, eye=("#2a1408", "#a2602a"), es=1.12, brow=.036, hairc=BRN, tufts=curly(.17, 52, seed=5), size=.70, hs=1.20, wear=w_short, d=dict(c="#e0a63a", trim="#fff3d6", hem=.38), blush=.9), "kid2": dict(skin=SK3, eye=("#143a2c", "#4faa80"), es=1.14, brow=.032, hairc=GIN, tufts=longhair(9, .95, .15, .1), cap=dict(long=.6, side=0), size=.66, hs=1.22, waist=.95, wear=w_long, d=dict(c="#58a8a4", trim="#fff3d6", hem=.17, sl=.6, flare=.10, belt="#f0e2c0"), over=lambda b, w, t, q: bow(b), blush=.9),
    "kid3": dict(skin=SK2, eye=("#1c120a", "#7a4a20"), es=1.10, brow=.040, hairc=BLK, tufts=fringe(1.1) + [((.05, .05, 1.05), (.12, -.02, 1.24), (.26, -.10, 1.32), .11), ((-.12, .15, 1.04), (-.20, .16, 1.18), (-.34, .10, 1.24), .10)], size=.60, hs=1.26, wear=w_short, d=dict(c="#d98a78", trim="#fff3d6", hem=.38), blush=.9), "kid4": dict(skin=SK1, eye=("#2a1a30", "#8a6aa0"), es=1.14, brow=.034, hairc=DKB, tufts=fringe(1.) + [((s * .85, .15, .55), (s * 1.18, .16, .72), (s * 1.30, .16, .42), .26) for s in (-1, 1)], size=.62, hs=1.24, wear=w_long, d=dict(c="#b98ac0", trim="#fff3d6", hem=.17, sl=.6, flare=.10), blush=.9),
    "man1": dict(skin=SK1, hairc=BRN, tufts=curly(.17, 50, seed=9), beard=SHORTB, wear=w_short, d=dict(c="#e8d9b4", trim="#2f7d86", hem=.32), over=shawl("#d0873c"), seed=11), "man2": dict(skin=SK2, hairc=GRY, tufts=curly(.14, 40, z0=-.1, y0=-.30, c=(0, .16, .02), rr=(1., .9, .72), seed=2), beard=BEARDK, brow=.055, wide=1.25, belly=1.4, wear=w_long, d=dict(c="#c9a26a", trim="#7a4a20", foot="sandal"), over=shawl("#f0e4c8", -1), seed=12), "man3": dict(skin=SK3, hairc=BLK, tufts=fringe(.9), wide=.94, wear=w_short, d=dict(c="#6f9f6a", trim="#f4ead0", hem=.34), seed=13), "man4": dict(skin=SK2, hairc=BLK, tufts=curly(.16, 48, seed=12), beard=MUST, wide=1.12, wear=w_short, d=dict(c="#f1e8d4", trim="#d98a2c", hem=.34), over=lambda b, w, t, q: apron5(b, w, q), seed=14),
    "wom1": dict(skin=SK1, hairc=BRN, brow=.030, tufts=longhair(9, .7, .17, .1, False) + [((s * .05, -.5, .95), (s * .45, -.80, .70), (s * .86, -.62, .26), .15) for s in (-1, 1)] + [((0, .62, .80), (0, .92, .90), (.05, 1.10, .74), .26)], cap=dict(long=.5, side=0), jaw=.34, waist=.86, sh=.90, wide=.96, neck=.86, arm=.86, lip="#8a3a34", wear=w_long, d=dict(c="#d9785a", trim="#fff0cc"), over=shawl("#f2e4c4"), seed=15), "wom2": dict(skin=SK3, hairc=DKB, brow=.030, tufts=longhair(11, 1.2, .16, .12), cap=dict(long=.7, side=0), jaw=.33, waist=.86, sh=.90, wide=.96, neck=.86, arm=.86, lip="#8a3a34", wear=w_long, d=dict(c="#4f8fb0", trim="#fff0cc"), over=shawl("#e9c46a", -1), seed=16), "wom3": dict(skin=SK2, hairc=WHT, brow=.034, browc="#a49a8a", tufts=longhair(9, .5, .18, .08, False) + [((s * .05, -.5, .95), (s * .45, -.80, .70), (s * .86, -.62, .26), .15) for s in (-1, 1)] + [((0, .50, .95), (0, .78, 1.10), (.05, .95, 1.0), .28)], cap=dict(long=.45, side=0), wide=1.18, waist=1.02, wear=w_long, d=dict(c="#e6c27a", trim="#7a3a54"), over=shawl("#8a4a6a"), seed=17),
})
def bow(b): s = b.head.to_scale()[0]; m = m_cloth5("#f2c14e"); [setattr((lambda e: e)(ball("bow", (0, 0, 0), 1., m, 18)), "matrix_world", b.head @ Matrix.Translation((sd * .20, -.10, 1.15)) @ Matrix.Rotation(sd * .5, 4, "Y") @ Matrix.Diagonal((.21, .07, .13, 1))) for sd in (-1, 1)]; e = ball("bowk", (0, 0, 0), 1., m, 14); e.matrix_world = b.head @ Matrix.Translation((0, -.12, 1.12)) @ Matrix.Scale(.085, 4)
def apron5(b, w, q): skirt(b, w, .38, m_cloth5("#cdb98c"), wid=.185, flare=.07, pleat=.006, np_=9, q=q, top=.75, open_=(.0, .22), name="apr"); skirt(b, w, .38, m_cloth5("#cdb98c"), wid=.185, flare=.07, pleat=.006, np_=9, q=q, top=.75, open_=(.78, 1.), name="apr")
FOLK5 = ["man1", "wom1", "man2", "wom2", "man3", "wom3", "man4"]; KIDS = ["kid1", "kid2", "kid3", "kid4"]
def crowd(id, key, pose, face=None, q=.4): return shape(f"cr_{id}_{key}_{q}", lambda: fig(id, Matrix.Identity(4), pose, face, .3, q))
