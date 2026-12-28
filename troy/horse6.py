"""The wooden horse of film 5, second and much richer version. The body is a real horse shape (muscles, knees, hooves), covered with hundreds of
curved old boards; head, neck and mane come from the scanned bust "horse_head" of Poly Haven (CC0). Inside, wheels and door place as in horse5.py."""
from horse5 import *
from giants5 import fastskin
AXB = 4.92
def torso_f(p):
    a = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = limb(p * (1.03, 1, 1), (0, -1.45, 4.98), (0, 1.35, 4.92), 1.36, 1.34); d = sm(d, egg(p, (0, -2.30, 4.92), (1.16, 1.12, 1.26)), .35); d = sm(d, limb(p, (0, -1.75, 6.02), (0, -.35, 5.98), .42, .30), .5); d = sm(d, egg(a, (.50, 2.05, 5.12), (.94, 1.22, 1.26)), .30); d = sm(d, egg(a, (.92, -1.90, 4.78), (.52, .78, 1.12)), .18); d = sm(d, egg(a, (.40, -2.95, 4.75), (.46, .50, .62)), .16)
    d = cut(d, egg(a, (1.52, 1.05, 4.05), (.30, .40, .45)), .30); return d   # the soft place in front of the back leg
FL5 = [(.90, -1.92, 4.45), (.96, -1.98, 3.55), (.93, -1.96, 2.92), (.93, -1.98, 2.10), (.93, -2.00, 1.80), (.93, -2.12, 1.52)]; BL5 = [(.80, 2.10, 4.80), (.98, 1.72, 3.85), (.95, 2.42, 3.05), (.95, 2.36, 2.10), (.95, 2.32, 1.82), (.95, 2.20, 1.52)]
def legs_f(p, back):
    a = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); L = BL5 if back else FL5; r = (.92, .52, .30, .205, .225, .27) if back else (.62, .40, .285, .200, .225, .27); d = limb(a, L[0], L[1], r[0], r[1]); k = .10
    for i in range(1, 5): d = sm(d, limb(a, L[i], L[i + 1], r[i] * (.92 if i in (2,) else 1), r[i + 1] * (.86 if i == 1 else 1)), k)
    if back: d = sm(d, egg(a, (.95, 2.60, 3.10), (.20, .20, .26)), .10); d = sm(d, egg(a, (.98, 1.80, 4.25), (.60, .72, .80)), .2)
    else: d = sm(d, egg(a, (.95, -2.06, 2.92), (.27, .28, .27)), .10); d = sm(d, egg(a, (.98, -1.98, 3.75), (.44, .46, .62)), .15)
    return d
def hoof(s_, x, y, m): n = 30; P = [((x + s_ * 0 + r * math.cos(q)), y - .10 * (1.5 - z) + r * 1.12 * math.sin(q) - (.05 if math.sin(q) < 0 else 0), z) for z, r in ((1.27, .37), (1.33, .375), (1.50, .315), (1.62, .275), (1.66, .24)) for q in np.linspace(0, TAU, n, endpoint=False)]; mesh("hoof", P, F=[(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)], mat=m, smooth=True, sharp=40)
class Clad:   # lays curved boards on any shape
    def __init__(s, way, K, seed, long=(1.7, 2.9), up=(1., 0, 0), turn=0., full=.9): s.full = full; s.W = np.array(way, float); s.K, s.seed, s.long, s.up, s.turn = K, seed, long, A(up), turn; T = np.diff(s.W, axis=0); s.L = np.linalg.norm(T, axis=1); s.T = T / s.L[:, None]; s.S = np.append(0, np.cumsum(s.L))
    def uv(s, P):   # place along the way, angle round it, distance from it
        best = np.full(len(P), 1e9); U = np.zeros(len(P)); C_ = np.zeros((len(P), 3)); T = np.zeros((len(P), 3))
        for i in range(len(s.L)):
            q = P - s.W[i]; t = q @ s.T[i]; lo, hi = (-9 if i == 0 else 0), (s.L[i] + 9 if i == len(s.L) - 1 else s.L[i]); tc = np.clip(t, lo, hi); d = np.linalg.norm(q - tc[:, None] * s.T[i], axis=1); k = d < best; best[k] = d[k]; U[k] = s.S[i] + tc[k]; C_[k] = (s.W[i] + tc[:, None] * s.T[i])[k]; g = np.clip(tc / s.L[i], 0, 1)[:, None]; a = s.T[max(0, i - 1)] if i else s.T[0]; b = s.T[min(len(s.L) - 1, i + 1)]; TT = np.where(g < .5, s.T[i] * (.5 + g) + a * (.5 - g), s.T[i] * (1.5 - g) + b * (g - .5)); T[k] = TT[k]
        T /= np.linalg.norm(T, axis=1)[:, None]; e1 = s.up - T * (T @ s.up)[:, None]; e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(T, e1); r = P - C_; return U, np.arctan2((r * e2).sum(1), (r * e1).sum(1)) + s.turn, np.linalg.norm(r, axis=1)
    def lay(s, P, N_, th=.055, gap=.011):   # new points with grooves, colour and texture place of every point
        U, a, r = s.uv(P); f = (a / TAU * s.K) % s.K; k = np.floor(f).astype(int) % s.K; v = f - np.floor(f) - .5; w = TAU * np.maximum(r, .05) / s.K; e = (.5 - np.abs(v)) * w; rg = rgf(s.seed); J = []; j = np.zeros(len(P), int); ej = np.full(len(P), 9.)
        for i in range(s.K):
            q = k == i; x = -9. + rg.uniform(0, 3); cuts = []
            while x < s.S[-1] + 9: cuts.append(x); x += rg.uniform(*s.long)
            cuts = np.array(cuts); n = np.searchsorted(cuts, U[q]); j[q] = n + i * 50; d = np.abs(U[q][:, None] - cuts[None]).min(1); ej[q] = d; J.append(cuts)
        n_ = s.K * 50 + 60; R1, R2, R3 = rg.random(n_), rg.random(n_), rg.normal(0, 1, n_); g = np.minimum(e, ej); wob = .0035 * np.sin(U * 9 + j * 1.7) + .002 * np.sin(U * 31 + j); rk = np.clip(r / s.full, .16, 1.); th = th * rk; x = np.clip((g + wob * rk - gap * rk) / (.030 * rk), 0, 1); h = (1 - (1 - x) ** 2.5) * th - th + R3[j] * .010 + .012 * (R1[j] - .5) * (v * 2) + .008 * np.exp(-((np.abs(v) - .15) / .02) ** 2) * -1. * (R2[j] > .72); Q = P + N_ * h[:, None]; dark = np.clip(1 - x, 0, 1); return Q, np.stack([R1[j], dark, R2[j]], 1), np.stack([U + R2[j] * 9, v * w + R1[j] * 5], 1), J
def normals(P, F):
    t = clay.tris(F) if F.shape[1] == 4 else F; n = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); N_ = np.zeros_like(P, float); [np.add.at(N_, t[:, i], n) for i in range(3)]; return N_ / (np.linalg.norm(N_, axis=1)[:, None] + 1e-12)
def m_old(p1="#2e86c4", p2="#174f80", p3="#79b4d8"):   # hundreds of years old wood: deep grain, cracks, sun-grey ridges, honey in the shade of the grooves; blue boat paint where "b" is 1
    def f():
        n = N("old5"); c = n("SeparateColor", i0=n("Attribute", {"attribute_name": "c"}).outputs["Color"]).outputs; r, dk, r2 = c[0], c[1], c[2]; b = n("SeparateColor", i0=n("Attribute", {"attribute_name": "b"}).outputs["Color"]).outputs; bl_, let = b[0], b[1]; u, v, _ = n.xyz(uvc(n)); ob = n.obj()
        T = lambda t, k, nc, su=.42, sv=.42: n.tex(ph(t, k), n("CombineXYZ", X=n.math("MULTIPLY", v, sv), Y=n.math("MULTIPLY", u, su)), 1., nc, None); D = n("TexImage", Vector=n("CombineXYZ", X=n.math("MULTIPLY", v, .50), Y=n.math("MULTIPLY", u, .50)).outputs[0]); D.image = bpy.data.images.load(ph("weathered_brown_planks", "Diffuse"), check_existing=True)
        lp = n("CombineXYZ", X=n.math("MULTIPLY", u, .8), Y=n.math("MULTIPLY", v, 22.), Z=n.math("MULTIPLY", r2, 60.)).outputs[0]; g = n("TexNoise", Vector=lp, Scale=1., Detail=11., Roughness=.72, Distortion=.9).outputs[0]; fine = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", u, 3.), Y=n.math("MULTIPLY", v, 130.), Z=r).outputs[0], Scale=1., Detail=4., Roughness=.7).outputs[0]; crack = n.rng(n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", u, .55), Y=n.math("MULTIPLY", v, 11.), Z=n.math("MULTIPLY", r, 90.)).outputs[0], Scale=1., Detail=7., Roughness=.60, Distortion=.4).outputs[0], .335, .30)
        tone = n.ramp(r, [(0, lin("#6e4526")), (.16, lin("#a87040")), (.30, lin("#c08a54")), (.44, lin("#5f3d26")), (.58, lin("#97673e")), (.72, lin("#cfa36c")), (.86, lin("#81552f"))], "CONSTANT"); w = n.mix(n.math("MULTIPLY", n.rng(g, .36, .66), .80), tone, n.scale(tone, (.30, .25, .20))); w = n.mix(.38, w, n.mix(1., n.scale(D.outputs[0], 2.6), tone, "MULTIPLY")); w = n.mix(n.math("MULTIPLY", n.rng(fine, .45, .75), .30), w, n.scale(tone, 1.45)); w = n("HueSaturation", Color=w, Saturation=1.08, Value=1.10).outputs[0]
        up = n.rng(n.xyz(n("NewGeometry").outputs["Normal"])[2], .15, .95); big = n("TexNoise", Vector=n.scale(ob, .9), Scale=1., Detail=8., Roughness=.7).outputs[0]; sun = n.math("MULTIPLY", n.math("MULTIPLY", up, n.rng(big, .38, .66)), .55); w = n.mix(sun, w, n.mix(n.rng(g, .35, .65), lin("#cfc2a8"), lin("#8f7f68")))
        ch = n.rng(n.math("ADD", n.math("MULTIPLY", n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", u, 1.6), Y=n.math("MULTIPLY", v, 9.), Z=r2).outputs[0], Scale=1., Detail=11., Roughness=.78).outputs[0], 1.), n.math("MULTIPLY", dk, .16)), .60, .555); pb = n.mix(n.math("MULTIPLY", n.rng(g, .3, .7), .55), lin(p1), lin(p2)); pb = n.mix(n.math("MULTIPLY", n.rng(fine, .5, .8), .35), pb, lin(p3)); pb = n.mix(let, pb, lin("#f6f0e2")); w = n.mix(n.math("MULTIPLY", bl_, ch), w, pb)
        w = n.mix(n.math("MULTIPLY", crack, .85), w, (.018, .010, .006, 1)); w = n.mix(n.math("POWER", dk, 1.3), w, (.012, .007, .004, 1)); ao = n("AmbientOcclusion", Distance=.55); w = n.mix(n.math("MULTIPLY", n.rng(ao.outputs["AO"], .80, .25), .60), w, n.scale(w, (.30, .24, .20))); h = n.math("ADD", n.math("ADD", n.math("MULTIPLY", g, .7), n.math("MULTIPLY", fine, .30)), n.math("MULTIPLY", crack, -1.6)); h = n.math("ADD", h, n.math("MULTIPLY", n.math("MULTIPLY", bl_, ch), .35))
        return fin(n, n("BsdfPrincipled", Base_Color=w, Roughness=n.math("SUBTRACT", n.math("ADD", .50, n.math("MULTIPLY", g, .35)), n.math("MULTIPLY", n.math("MULTIPLY", bl_, ch), .22)), Specular_IOR_Level=.42, Normal=n("Bump", Strength=.95, Distance=.028, Height=h)), .5)
    return once(("old5", p1), f)
def lettermap(P):   # WEXB on both sides of the belly: how white is every point
    im = Image.new("L", (1600, 400), 0); d = ImageDraw.Draw(im); from world import font; ft = font(420); tw = d.textlength("WEXB", font=ft); d.text(((1600 - tw) / 2, -60), "WEXB", fill=255, font=ft); a = np.asarray(im, float) / 255; out = np.zeros(len(P)); deg = np.degrees(np.arctan2(P[:, 2] - AXB, np.abs(P[:, 0]))); s_ = np.sign(P[:, 0]); x = np.where(s_ > 0, (P[:, 1] + 1.45) / 2.9, (1.45 - P[:, 1]) / 2.9); y = (deg + 66) / 38; k = (x > 0) & (x < 1) & (y > 0) & (y < 1); out[k] = a[((1 - y[k]) * 399).astype(int), (x[k] * 1599).astype(int)]; return out
def bluezone(P): deg = np.degrees(np.arctan2(P[:, 2] - AXB, np.abs(P[:, 0]))); return ((deg < -26 + 3 * np.sin(P[:, 1] * 2.1)) & (np.abs(P[:, 1]) < 2.75)).astype(float)
def cladmesh(name, P, F, cl, mat, blue=False, keep=None, th=.055):
    N_ = normals(P, F); Q, c, uv, J = cl.lay(P, N_, th); b = np.zeros((len(P), 3))
    if blue: b[:, 0] = bluezone(P); b[:, 1] = lettermap(P)
    if keep is not None: F = F[keep(P[F].mean(1))]
    u = np.unique(F); m = np.zeros(len(P), int); m[u] = np.arange(len(u)); F = m[F]; Q, c, uv, b = Q[u], c[u], uv[u], b[u]; o = mesh(name, Q, mat=mat, uv=uv, smooth=True, sharp=50, **({"tri": F} if F.shape[1] == 3 else {"F": F})); color(o, c); color(o, b, "b"); return o, J
def indoor6(q): return (q[:, 0] > .3) & (((q[:, 1] / .84) ** 4 + ((q[:, 2] - 4.98) / 1.0) ** 4) < 1)
def neckhead():   # the scanned bust: put in place, made finer. Returns points, triangles, how much mane
    import world; [bpy.data.objects.remove(o) for o in world.put("horse_head")]; _, d, m = world.LIB["horse_head"][0]; bm = bmesh.new(); bm.from_mesh(d); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.triangulate(bm, faces=bm.faces); seen = set(); isl = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); I = [v]
        while st:
            for e in st.pop().link_edges:
                for w in e.verts:
                    if w not in seen: seen.add(w); st.append(w); I.append(w)
        isl.append(I)
    isl.sort(key=lambda I: -max((m @ v.co).z for v in I)); top = max((m @ v.co).z for v in isl[0]); bmesh.ops.delete(bm, geom=[v for I in isl if max((m @ v.co).z for v in I) < .16 for v in I], context="VERTS"); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True); bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True); bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True); bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table(); [setattr(v, "index", i) for i, v in enumerate(bm.verts)]; P = np.array([tuple(m @ v.co) for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return P, F
HS, HO = 13.4, A((0, -1.95, 3.86))   # the bust: how big, where
def place_(P): return P * HS + HO
NECK = [place_(A(q)) for q in ((0, -.030, .075), (0, -.010, .16), (0, .002, .22), (0, -.012, .28), (0, -.045, .335), (0, -.075, .375))]; SKULL = [place_(A(q)) for q in ((0, -.040, .372), (0, -.095, .345), (0, -.150, .312), (0, -.215, .283))]
def smoothfield(F, n, x, k):   # makes a number on the points of a net softer
    from scipy.sparse import csr_matrix, diags
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); W = csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)); W = W + W.T; W = diags(1 / np.maximum(1, np.asarray(W.sum(1)).ravel())) @ W
    for _ in range(k): x = .5 * x + .5 * (W @ x)
    return x
def neck6():
    P, F = neckhead(); n = len(P); d = np.linalg.norm(P - smoothfield(F, n, P, 26), axis=1); ro = smoothfield(F, n, d, 14); L = np.array([(0, -.030, .075), (0, -.010, .16), (0, .000, .22), (0, -.018, .28), (0, -.050, .335), (0, -.075, .375)]); back = np.interp(P[:, 2], L[:, 2], L[:, 1]); mane = (ro > .00105) & (P[:, 1] > back + .012) & (P[:, 2] > .15); mane |= (P[:, 1] > back + .050) & (P[:, 2] > .19); mane |= (P[:, 0] < -.056) & (P[:, 2] > .235) & (P[:, 1] > -.10); mane |= (ro > .0013) & (P[:, 2] > .372) & (P[:, 1] < -.045) & (np.abs(P[:, 0]) < .03); mk = smoothfield(F, n, mane.astype(float), 10) > .5
    line = -.090 + (P[:, 2] - .270) * .48; head = (P[:, 1] < line) & (P[:, 2] > .245); return place_(P), F, mk, head, n
def m_mane():   # carved locks, darker wood with gold on the ridges
    def f():
        n = N("mane6"); ob = n.obj(); g = n("TexNoise", Vector=n.scale(ob, (9., 9., 3.)), Scale=1., Detail=11., Roughness=.72, Distortion=1.5).outputs[0]; fine = n("TexNoise", Vector=n.scale(ob, (30., 30., 7.)), Scale=1., Detail=6., Roughness=.7, Distortion=1.).outputs[0]; pt = n.rng(n("NewGeometry").outputs["Pointiness"], .49, .56); c = n.mix(n.rng(g, .35, .65), lin("#2f1b0f"), lin("#7a4c28")); c = n.mix(n.math("MULTIPLY", pt, .75), c, lin("#d8a868")); ao = n("AmbientOcclusion", Distance=.4); c = n.mix(n.rng(ao.outputs["AO"], .85, .30), c, (.012, .007, .004, 1))
        return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=.55, Specular_IOR_Level=.4, Normal=n("Bump", Strength=.9, Distance=.03, Height=n.math("ADD", g, n.math("MULTIPLY", fine, .6)))), .5)
    return once("mane6", f)
def pins(P, N_, J, cl, mat):   # bronze nails beside every end of a board
    U, a, r = cl.uv(P); f = (a / TAU * cl.K) % cl.K; k = np.floor(f).astype(int) % cl.K; v = f - np.floor(f) - .5; me = shape("pin6", lambda: ball("pin", (0, 0, 0), .026, mat, 10)); out = []
    for i in range(cl.K):
        q = np.where(k == i)[0]
        if not len(q): continue
        for x in J[i]:
            for s_ in (-1, 1):
                for w in (-.25, .25): d = np.abs(U[q] - x - s_ * .085) + np.abs(v[q] - w) * .3; m = int(np.argmin(d)); d[m] < .03 and out.append((P[q[m]], N_[q[m]]))
    for p, n_ in out: o = copy(me, tuple(p + n_ * .002), 0, 1., "pin")
def horsebody6():
    mb = m_old(); br = m_bronze5("#c08a42", .28, 1.2); gd = m_bronze5("#e8b048", .18, .7); rope = rope5(); dk = plain_("#0d0805", .95)
    body = Clad([(0, -2.6, AXB), (0, 0, AXB + .02), (0, 2.6, AXB + .1)], 32, 7, up=(0, 0, 1.)); P, F = fastskin(torso_f, (-1.75, -3.65, 3.2), (1.75, 3.55, 6.9), 250); F = clay.tris(F); hole = lambda q: ~indoor6(q); o, J = cladmesh("hbody", P, F, body, mb, True, hole); pins(P[~indoor6(P)], normals(P, F)[~indoor6(P)], J, body, br)
    P, F, mk, head, n = neck6(); m3 = mk[F].sum(1) >= 2; h3 = head[F].sum(1) >= 2
    for nm, k, cl in (("hneck", ~m3 & ~h3, Clad(NECK, 20, 21, up=(0, -1., 0), full=.6)), ("hhead", ~m3 & h3, Clad(SKULL, 11, 22, (1.1, 1.9), up=(0, 0, 1.), turn=.28, full=.62))): N_ = normals(P, F); Q, c, uv, J = cl.lay(P, N_, *((.040, .009) if nm == "hneck" else (.024, .006))); u = np.unique(F[k]); m = np.zeros(n, int); m[u] = np.arange(len(u)); o = mesh(nm, Q[u], tri=m[F[k]], mat=mb, uv=uv[u], smooth=True, sharp=50); color(o, c[u]); color(o, np.zeros((len(u), 3)), "b"); pins(P[u], N_[u], J, cl, br) if nm == "hneck" else None
    u = np.unique(F[m3]); m = np.zeros(n, int); m[u] = np.arange(len(u)); mesh("hmane", P[u] + normals(P, F)[u] * .012, tri=m[F[m3]], mat=m_mane(), smooth=True)
    for back in (0, 1):
        L = BL5 if back else FL5; P, F = fastskin(lambda p: legs_f(p, back), (.1, .9 if back else -3.0, 1.35), (1.75, 3.35 if back else -1.0, 5.6), 170); F = clay.tris(F); cl = Clad([L[0][:2] + (5.4,), *L], 9, 41 + back, (1.2, 2.2), up=(1., 0, 0), turn=.35, full=.3)
        for s_ in (1, -1): Q = P * (s_, 1, 1); G = F if s_ > 0 else F[:, ::-1]; c2 = Clad([tuple(A(p) * (s_, 1, 1)) for p in cl.W], 9, 41 + back * 3 + s_, (1.2, 2.2), up=(1., 0, 0), turn=.35, full=.3); cladmesh("hleg", Q, G, c2, mb, th=.045); hoof(s_, s_ * L[-1][0], L[-1][1], br); x, y, z = L[4]; [tube([(s_ * x + (r_ + .02) * math.cos(a), y + (r_ + .02) * math.sin(a), zz) for a in np.linspace(0, TAU, 30)], .035, rope, 8, "wrap") for zz, r_ in ((z + .02, .235), (z + .08, .23), (z + .14, .225))]
    # tail: thick ropes, bound with gold
    rg = rgf(31)
    for i in range(70): a = rg.uniform(0, TAU); r = .15 * math.sqrt(rg.random()); d = (r * math.cos(a), r * math.sin(a)); tube(cv([(d[0], 3.0, 5.75 + d[1]), (d[0] * 1.5, 3.62, 5.85 + d[1]), (d[0] * 3 + rg.normal(0, .05), 4.05 + d[1] * 2, 4.9), (d[0] * 4.4 + rg.normal(0, .08), 4.0 + d[1] * 3.4 + rg.normal(0, .06), 3.4), (d[0] * 3.4 + rg.normal(0, .10), 4.25 + d[1] * 3 + rg.normal(0, .08), 2.1 + rg.uniform(-.35, .35))], 22), np.linspace(.050, .022, 22), rope, 7, "tail")
    [tube([(.20 * math.cos(q), 3.60 + .03 * k, 5.84 + .20 * math.sin(q)) for q in np.linspace(0, TAU, 20)], .035, gd, 8, "tring") for k in range(3)]
    tors = lambda y, off: hull_loop(torso_f, y, off)
    for y in (-1.30, 1.32): [tube(tors(y + d, .085), .045, rope, 8, "hoop") for d in (-.10, -.01, .08, .17)]   # ropes round the body
    for y in (2.62,): Lp = tors(y, .075); tube(Lp, .055, br, 8, "hoopb", True, .35); [ball("hn", Lp[i], .055, gd, 10) for i in range(0, len(Lp), 5)]
    harness6(gd, br, rope); platform6(mb, br, rope); door6(br)
def hull_loop(f, y, off, n=96):   # a line round the body at y
    out = []
    for a in np.linspace(0, TAU, n):
        d = A((math.cos(a), 0, math.sin(a))); lo, hi = .2, 2.6
        for _ in range(22): m = (lo + hi) / 2; q = A((0, y, AXB)) + d * m; lo, hi = (m, hi) if f(q[None])[0] < 0 else (lo, m)
        out.append(tuple(A((0, y, AXB)) + d * (lo + off)))
    return out
def on6(f, a, d, off=.09):   # a point on the skin, seen from a along d
    a, d = A(a), A(d) / np.linalg.norm(d); t = np.linspace(0, 4, 400); q = a + t[:, None] * d; v = f(q); i = int(np.argmax(v < 0)); return a + d * (t[i] - off)
def harness6(gd, br, rope):   # breast collar with a golden sun, gold bridle, a garland of olive and flowers: a present
    L = []
    for u in np.linspace(-1, 1, 41): L.append(tuple(A((1.52 * math.sin(u * 1.45), -1.75 - 1.62 * math.cos(u * 1.45) ** .8, 5.15 - .55 * math.cos(u * 1.5)))))
    fb = lambda p: torso_f(p); q = [tuple(on6(fb, (p[0] * 1.9, p[1] - 1.0 * math.cos(math.asin(max(-1, min(1, p[0] / 1.53)))), p[2]), (-p[0] * 1.9, 1.6 + 0 * p[1], 0) if abs(p[0]) > .2 else (0, 1, 0), .06)) for p in L]
    s = q[len(q) // 2]; o = ball("sun6", (0, 0, 0), 1., gd, 40); o.matrix_world = Matrix.Translation(s) @ Matrix.Diagonal((.44, .16, .44, 1)); y = s[1] - .10
    for i in range(16): a = TAU * i / 16; l = 1.02 if i % 2 == 0 else .76; mesh("ray6", [(s[0] + r * math.cos(a + d), y + dy, s[2] + r * math.sin(a + d)) for r, d, dy in ((.42, -.15, .06), (.42, .15, .06), (l, 0, .16), (.44, 0, -.09))], tri=[(0, 3, 2), (3, 1, 2), (0, 1, 3)], mat=gd, smooth=False)
    tube([(s[0] + .50 * math.cos(a), y + .02, s[2] + .50 * math.sin(a)) for a in np.linspace(0, TAU, 40)], .03, br, 8, "sunr")
def garland6(L, n=900, r=.17, seed=3):   # leaves and flowers along a line
    rg = rgf(seed); L = np.array(cv(L, 80)); i = rg.uniform(0, 78.9, n); k = i.astype(int); p = L[k] + (L[k + 1] - L[k]) * (i - k)[:, None]; d = rg.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; cards5(p + d * r * rg.random(n)[:, None] ** .5, d, .15, m_leaf5("#5d7a3a", "#9aac62"), 1, 2.4, "garl"); m = n // 7
    for j, c in enumerate(("#f4ede0", "#e7a32e", "#d9607a")): e = rg.choice(n, m, replace=False); P = np.repeat(p[e] + d[e] * r * 1.05, 6, 0); T_ = np.cross(np.repeat(d[e], 6, 0), rg.normal(size=(m * 6, 3))); T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9; cards5(P + T_ * .045, np.repeat(d[e], 6, 0) + T_ * .5, .10, m_leaf5(c, c), j, 1.1, "garlf")
def platform6(mb, br, rope):
    F = Boards(50); rg = rgf(51); [F.strip([((x + dx, i * .30 - 3.45, 1.17), (0, 1, 0), (0, 0, 1)) for x in np.linspace(-1.74, 1.74, 9)], .285, .10) for i in range(24) for dx in (rg.uniform(-.06, .06),)]; o = F.end("hfloor", m_old6b())
    w_ = wood5("#5a3a22"); k = Kit(Matrix()); [k.box((q * 1.30 - .16, -3.65, .82), (q * 1.30 + .16, 3.6, 1.17), w_) for q in (-1, 1)]; [k.box((-1.78, y - .15, .74), (1.78, y + .15, .96), w_) for y in (-2.35, 2.35)]; [k.box((q * 1.76 - .05, -3.62, 1.02), (q * 1.76 + .05, 3.58, 1.36), w_) for q in (-1, 1)]; k.box((-1.78, -3.68, 1.02), (1.78, -3.58, 1.36), w_); k.end(.03)
    for s_ in (-1, 1): [(lambda o: setattr(o, "matrix_world", Matrix.Translation((s_ * 1.82, y, 1.19)) @ Matrix.Diagonal((.035, .13, .13, 1))))(ball("boss", (0, 0, 0), 1., br, 16)) for y in np.linspace(-3.3, 3.3, 12)]; tube([(s_ * 1.76, -3.66, 1.38), (s_ * 1.76, 3.6, 1.38)], .03, br, 8, "edge")
    for y in (-2.35, 2.35): cyl((-1.98, y, .97), (1.98, y, .97), .095, br, None, 18)
    for s_ in (-1, 1): tube([(s_ * 1.30 + .17 * math.cos(a), -3.72, 1.0 + .17 * math.sin(a)) for a in np.linspace(0, TAU, 20)], .04, br, 8, "eyelet")
def m_old6b(): return m_board()
def oval6(off, n=64, k=1.):   # the edge of the small door on the skin
    out = []
    for a in np.linspace(0, TAU, n): c, s = math.cos(a), math.sin(a); y, z = .84 * k * np.sign(c) * abs(c) ** .5, 4.98 + 1.0 * k * np.sign(s) * abs(s) ** .5; out.append(tuple(on6(torso_f, (3., y, z), (-1, 0, 0), off)))
    return out
def door6(br): w = wood5("#4a2e1a"); tube(oval6(.03), .075, w, 10, "jamb"); L = oval6(.10, 40); [ball("jn", p, .03, br, 8) for p in L]
def doorboards6():
    br = m_bronze5("#c08a42", .28, 1.2); body = Clad([(0, -2.6, AXB), (0, 0, AXB + .02), (0, 2.6, AXB + .1)], 32, 7, up=(0, 0, 1.)); P, F = fastskin(torso_f, (-1.75, -3.65, 3.2), (1.75, 3.55, 6.9), 250); F = clay.tris(F); o, J = cladmesh("hdoor", P, F, body, m_old(), True, indoor6); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .09; q.offset = -1
    for z in (4.45, 5.5): tube([tuple(on6(torso_f, (3., y, z), (-1, 0, 0), .10)) for y in np.linspace(-.55, .86, 12)], .05, br, 8, "hinge"); [ball("hn", tuple(on6(torso_f, (3., y, z), (-1, 0, 0), .15)), .04, br, 8) for y in (-.4, 0, .4)]
    p = on6(torso_f, (3., -.58, 4.98), (-1, 0, 0), .12); tube([tuple(p + (.06 * math.sin(q), 0, .16 * math.cos(q))) for q in np.linspace(0, math.pi, 12)], .025, br, 8, "grip")
def inner6(): inner(); P, F = fastskin(lambda p: torso_f(p) + .13, (-1.75, -3.65, 3.2), (1.75, 3.55, 6.9), 90); F = clay.tris(F); F = F[~indoor6(P[F].mean(1))]; mesh("hinner", P, tri=F[:, ::-1], mat=wood5("#6a4526"), smooth=True)
def pull6(): [tube(cv([(s_ * 1.30, -3.68, 1.0), (s_ * 1.05, -4.4, .55), (s_ * .6, -5.4, .08), (s_ * .5, -7.4, .055)], 26), .06, rope5(), 8, "pull") for s_ in (-1, 1)]   # the two ropes they pull it with
def horse(M, door=0., roll=0., lit=0., col=(.25, 1., .45), name="horse", pull=True):   # the same words as in horse5.py
    L = []; put_ = lambda me, m, nm: L.append(o := bpy.data.objects.new(nm, me)) or (bpy.context.scene.collection.objects.link(o), setattr(o, "matrix_world", M @ m)); put_(shape("horsebody6", horsebody6), Matrix(), name); pull and put_(shape("pull6", pull6), Matrix(), "hpull"); [put_(shape("wheel5", wheel5), Matrix.Translation((s_ * 1.80, y, .97)) @ Matrix.Rotation(roll / .97, 4, "X"), "hwheel") for s_ in (-1, 1) for y in (-2.35, 2.35)]
    h = Vector(on6(torso_f, (3., .88, 4.98), (-1, 0, 0), .02)); put_(shape("horsedoor6", doorboards6), Matrix.Translation(h) @ Matrix.Rotation(math.radians(118 * door), 4, "Z") @ Matrix.Translation(-h), "hdoor"); put_(shape("horsein6", inner6), Matrix(), "hin")
    if lit > 0: l = bpy.data.lights.new("hlamp", "POINT"); l.color = col; l.energy = 260 * lit * M.to_scale()[0] ** 2; l.shadow_soft_size = .15 * M.to_scale()[0]; o = bpy.data.objects.new("hlamp", l); bpy.context.scene.collection.objects.link(o); o.location = M @ Vector((-.5, -.2, 5.2)); L.append(o)
    return L
