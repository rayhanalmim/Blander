"""Grown-up people for film 5: real proportions (MakeHuman, CC0), and our own hair, beards, brows, cloth and armour on top.
Head space: the middle between the eyes is 0, one unit is half the distance between the eyes; he looks to -y."""
from fig import *; import people as pp
from mathutils import Quaternion
ZERO = {k: 0. for k in pp.FILMLOOK}
def lr(k, v): return {f"l-{k}": v, f"r-{k}": v}
def who(id, shape={}, **k): pp.CAST[id] = {**dict(race=(0, 0, 1), eye=.22, eyes=.07, eyer=.07, nose=.0, skull=1., head=1.10, brows="eyebrow012", hair="short02", clothes=[], mood={"mouth-corner-puller": .1}), **k, "shape": {**ZERO, **shape}}
def evald(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); M = np.array(e.matrix_world); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); e.to_mesh_clear(); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], t.reshape(-1, 3)
def headframe(P):   # where the head is now, how it is turned, how big one unit is
    bpy.context.view_layer.update(); r = P["rig"]; b = r.pose.bones["head"]; R = r.matrix_world.to_3x3().normalized() @ (b.matrix.to_3x3().normalized() @ r.data.bones["head"].matrix_local.to_3x3().normalized().inverted()); e = next(o for o in P["all"] if "high-poly" in o.name); X, _ = evald(e); c = X.mean(0); d = (X - c) @ np.array(R)[:, 0]; u = d[d > 0].mean(); return Matrix.Translation(c) @ R.to_4x4() @ Matrix.Scale(u, 4)
def tohead(X, M): m = np.array(M.inverted()); return X @ m[:3, :3].T + m[:3, 3]
def hairline(y, hi=2.25, side=.1, nape=-1.7): return np.interp(y, [-.2, .6, 1.15, 1.55, 1.9, 2.25, 2.6, 3.3, 3.8, 4.6], [hi, hi - .12, hi - .5, .95, side, side, .55, .35, nape + .4, nape])
def ear(q): return (np.abs(q[:, 0]) > 2.22) & (q[:, 1] > 1.85) & (q[:, 1] < 3.7) & (q[:, 2] > -1.5) & (q[:, 2] < 1.05)
def scalp(q, **k): return (q[:, 2] > hairline(q[:, 1], **k)) & ~ear(q) & (q[:, 1] > -.6)
def beardmask(q, mz, full=1., high=.0):   # where a beard grows. mz: height of the mouth
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; line = np.interp(x, [0, .35, .75, 1.1, 1.6, 2.1, 2.5], [mz + .48, mz + .46, mz + .12, mz - .05 + high, mz + .45 + high, mz + 1.3 + high, .2]); lips = (x < .84 - .5 * np.abs(z - mz)) & (np.abs(z - mz + .02) < .30); return (z < line) & ~lips & (y < 2.45) & (z > mz - 2.6 + .5 * np.clip(y - .6, 0, 9)) & ~ear(q) & (y < np.interp(z, [mz - 2.6, mz - 1.4], [1.0, 2.6]))
def pick(X, T, ok, n, rg):   # random places on the skin
    t = T[ok[T].all(1)]; a, b, c = X[t[:, 0]], X[t[:, 1]], X[t[:, 2]]; N_ = np.cross(b - a, c - a); A_ = np.linalg.norm(N_, axis=1); i = rg.choice(len(t), n, p=A_ / A_.sum()); u, v = rg.random(n), rg.random(n); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; return a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None], N_[i] / (A_[i][:, None] + 1e-12)
def grow(X, T, ok, style, n=16000, guides=700, m=14, seed=1, clump=.55, wild=.05, guard=None):   # X: skin in head space. style(root, normal, rg) -> first direction, length, fall (0..1), curl size, curl turns, lift
    rg = np.random.default_rng(seed); bv = BVHTree.FromPolygons([tuple(map(float, p)) for p in X], [tuple(map(int, t)) for t in T]); G, GN = pick(X, T, ok, guides, rg); D, L, fall, cu, tn, lift = style(G, GN, rg); D = D / (np.linalg.norm(D, axis=1)[:, None] + 1e-9); S = [G.copy()]; p = G.copy(); d = D.copy(); h = (L / (m - 1))[:, None]
    for j in range(1, m):
        k = j / (m - 1); d = d + np.array([0, 0, -1.]) * (fall * 3.2 / m)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; p = p + d * h; want = np.minimum(lift, .06 + lift * j / 3.)
        for i in range(len(p)):
            q, nn, _, ds = bv.find_nearest(Vector(p[i]))
            if q is not None: v = (Vector(p[i]) - q).dot(nn); 
            if q is not None and v < want[i]: p[i] = np.array(p[i]) + np.array(nn) * (want[i] - v)
        if guard is not None: p = guard(p, G)
        q = p - S[-1]; d = .6 * d + .4 * q / (np.linalg.norm(q, axis=1)[:, None] + 1e-9); S.append(p.copy())
    S = np.stack(S, 1); C_, CN = pick(X, T, ok, n, rg); from scipy.spatial import cKDTree; dist, near = cKDTree(G).query(C_, k=3); w = 1 / (dist + .05) ** 2; ow = rg.random(n) < .8; w[ow, 1:] *= .12; w /= w.sum(1)[:, None]; off = (S[near] - S[near][:, :, :1]); B_ = (off * w[:, :, None, None]).sum(1); t = np.linspace(0, 1, m)[None, :, None]; root = C_[:, None]; g0 = G[near[:, 0]][:, None]; cl = clump * t ** .8; O = root + B_ + (g0 - root) * cl; l = L[near[:, 0]] * rg.uniform(.80, 1.08, n)
    O = root + (O - root) * (l / L[near[:, 0]])[:, None, None]; ph_ = rg.uniform(0, .9, n) + near[:, 0] * 2.4; a = ph_[:, None] + t[..., 0] * tn[near[:, 0]][:, None] * TAU; c = cu[near[:, 0]][:, None] * np.sin(np.minimum(1, t[..., 0] * 2.2) * 1.57); ax = CN; X1 = np.cross(ax, [0, 0, 1.] + rg.normal(0, .01, (n, 3))); X1 /= np.linalg.norm(X1, axis=1)[:, None] + 1e-9; O = O + X1[:, None] * (np.cos(a) * c)[..., None] + ax[:, None] * ((np.sin(a) * .8 + .5) * c)[..., None] + rg.normal(0, wild, (n, 1, 3)) * t ** 1.5 + rg.normal(0, wild * .10, (n, m, 3)) * t; 
    if guard is not None: O = guard(O.reshape(-1, 3), np.repeat(root[:, 0], m, 0)).reshape(n, m, 3)
    return O.astype(np.float32)
def faceguard(part=0., w=2.05, top=2.75):   # long hair stays beside the face, never across it
    def f(p, r): p = p.copy(); lim = w * np.clip((top - p[:, 2]) / 1.5, 0, 1) ** .6; s = np.where(r[:, 0] >= part, 1., -1.); a = p[:, 0] * s; lim = lim * (1 + .30 * np.sin(r[:, 0] * 53 + r[:, 1] * 71 + r[:, 2] * 29) ** 2); k = (p[:, 1] < 1.5) & (a < lim); p[k, 0] = (lim[k] + .12 * np.abs(np.sin(r[k, 2] * 37 + r[k, 0] * 91))) * s[k]; return p
    return f
def m_strand(c1, c2, r=.34):   # real hair: light goes through it
    def f():
        n = N("strand"); hi = n("HairInfo").outputs; c = n.mix(n.math("MULTIPLY", n.rng(hi["Random"], .05, .95), n.math("ADD", .65, n.math("MULTIPLY", hi["Intercept"], .35))), lin(c1), lin(c2)); q = n("BsdfHairPrincipled", {"model": "CHIANG", "parametrization": "COLOR"}); s_ = q if hasattr(q, "inputs") else q.node; n.set(s_.inputs["Color"], c); [setattr(s_.inputs[k], "default_value", v) for k, v in (("Roughness", r), ("Radial Roughness", .45), ("Coat", .12), ("Random Roughness", .25)) if k in s_.inputs]; return n.end(s_)
    return once(("strand", c1, c2, r), f)
def skinimage(t):   # the photo of the skin (it can sit in a group)
    for n in t.nodes:
        if n.type == "TEX_IMAGE" and n.image and "sss" not in n.image.name.lower() and any(l.to_socket.type == "RGBA" for l in n.outputs[0].links): return n.image
        if n.type == "GROUP" and n.node_tree:
            i = skinimage(n.node_tree)
            if i: return i
def skin5(P, tint=(1, 1, 1), sat=1., val=1., pores=1., creases=1., rough=.46, scales=None, flush=1., lids=.75, stone=False, young=0.):   # the photo skin, with pores, soft shine and small creases
    m = next(m for m in P["body"].data.materials if m); im = skinimage(m.node_tree); ob = P["body"]; uvn = ob.data.uv_layers[0].name
    n = N("skin6"); uv = n("UVMap", {"uv_map": uvn}).outputs[0]; im.colorspace_settings.name = "sRGB"; T = n("TexImage", {"image": im, "interpolation": "Cubic"}, Vector=uv).outputs[0]; p = n("TexCoord").outputs["Object"]; lid = n("SeparateColor", i0=n("Attribute", {"attribute_name": "scale"}).outputs["Color"]).outputs[1]; T = n.mix(n.math("MULTIPLY", lid, lids), T, n("HueSaturation", Color=T, Saturation=.62, Value=1.55).outputs[0]);
    if young:   # a child has even, soft skin: the photo of a grown man only stays a little
        c0 = (.60, .36, .265, 1); T = n.mix(young, T, n.mix(n.rng(n("RGBToBW", Color=T).outputs[0], .05, .22), n.scale(T, 1.6), c0)); q_ = n("SeparateColor", i0=n("Attribute", {"attribute_name": "scale"}).outputs["Color"]).outputs; T = n.mix(n.math("MULTIPLY", q_[0], .55), T, n.mix(1., T, (1., .62, .56, 1), "MULTIPLY")); T = n.mix(n.math("MULTIPLY", q_[2], .80), T, (.50, .175, .150, 1))
    c = n("HueSaturation", Color=T, Saturation=sat, Value=val).outputs[0]; c = n.mix(1., c, (*tint, 1), "MULTIPLY"); lum = n("RGBToBW", Color=T).outputs[0]; mott = n("TexNoise", Vector=n.scale(p, 60.), Scale=1., Detail=5., Roughness=.7).outputs[0]; c = n.mix(n.math("MULTIPLY", n.rng(mott, .45, .75), .10 * flush), c, n.mix(1., c, (1., .55, .45, 1), "MULTIPLY")); fine = n("TexVoronoi", Vector=n.scale(p, 950.), Scale=1.).outputs["Distance"]; wr = n("TexNoise", Vector=n.scale(p, 330.), Scale=1., Detail=4., Roughness=.7).outputs[0]; h = n.math("ADD", n.math("MULTIPLY", fine, .30 * pores), n.math("MULTIPLY", wr, .55 * pores)); nb = n("Bump", Strength=.55, Distance=.0009, Height=h).outputs[0]; nb = n("Bump", Strength=min(1., .75 * creases), Distance=.0075, Height=lum, Normal=nb).outputs[0]; r = n.math("ADD", rough - .10, n.math("MULTIPLY", wr, .22)); coat = .10
    if scales:   # fine scales at the temples, the neck and the shoulders
        a = n("SeparateColor", i0=n("Attribute", {"attribute_name": "scale"}).outputs["Color"]).outputs[0]; v = n("TexVoronoi", {"feature": "F1"}, Vector=n.scale(p, (150., 150., 118.)), Scale=1.).outputs; e = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n.scale(p, (150., 150., 118.)), Scale=1.).outputs["Distance"]; k = n.rng(n.math("ADD", a, n.math("MULTIPLY", n.math("SUBTRACT", mott, .5), .9)), .38, .62); sc_ = n.mix(n("SeparateColor", i0=v["Color"]).outputs[0], lin(scales[0]), lin(scales[1])); sc_ = n.mix(n.rng(e, .10, .02), sc_, (.012, .025, .018, 1)); c = n.mix(n.math("MULTIPLY", k, .85), c, sc_); nb = n("Bump", Strength=n.math("MULTIPLY", k, .9), Distance=.0016, Height=n.rng(e, 0., .30), Normal=nb).outputs[0]; r = n.math("SUBTRACT", r, n.math("MULTIPLY", k, .04)); coat = n.math("ADD", .06, n.math("MULTIPLY", k, .10))
    o = fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=r, Subsurface_Weight=.16, Subsurface_Radius=(1., .30, .14), Subsurface_Scale=.009, Specular_IOR_Level=.42, Coat_Weight=coat, Coat_Roughness=.28, Normal=nb)); 
    for i, q in enumerate(ob.data.materials):
        if q == m: ob.data.materials[i] = o
    o.use_fake_user = True; return o
def eyes5(P, c1, c2, glow_=0., slit=False, white="#d9cfc6"):   # living eyes: they can look around (gaze)
    e = next(o for o in P["all"] if "high-poly" in o.name); n = N("eye6"); p = n.pos(); V = []
    def vec(k): q = n.t.nodes.new("ShaderNodeCombineXYZ"); q.label = k; V.append(q); return q.outputs[0]
    sub = lambda a, b: n("VectorMath", {"operation": "SUBTRACT"}, i0=a, i1=b).outputs[0]; ln = lambda a: n("VectorMath", {"operation": "LENGTH"}, i0=a).outputs["Value"]; dot = lambda a, b: n("VectorMath", {"operation": "DOT_PRODUCT"}, i0=a, i1=b).outputs["Value"]; cL, cR, gz_, ux, uz = vec("cl"), vec("cr"), vec("gaze"), vec("ux"), vec("uz"); dl, dr = sub(p, cL), sub(p, cR); s = n.math("LESS_THAN", ln(dl), ln(dr)); d = n("VectorMath", {"operation": "NORMALIZE"}, i0=n("Mix", {"data_type": "VECTOR"}, i0=s, i4=dr, i5=dl).outputs[1] if 0 else n("VectorMath", {"operation": "ADD"}, i0=n("VectorMath", {"operation": "SCALE"}, i0=dl, Scale=s).outputs[0], i1=n("VectorMath", {"operation": "SCALE"}, i0=dr, Scale=n.math("SUBTRACT", 1., s)).outputs[0]).outputs[0]).outputs[0]
    x, z, f = dot(d, ux), dot(d, uz), dot(d, gz_); r = n.math("MULTIPLY", n.math("ARCCOSINE", n.math("MINIMUM", n.math("MAXIMUM", f, -1.), 1.)), 57.2958); an = n.math("ARCTAN2", x, z); fib = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", n.math("SINE", an), 11.), Y=n.math("MULTIPLY", n.math("COSINE", an), 11.), Z=n.math("MULTIPLY", r, .10)).outputs[0], Scale=1., Detail=5., Roughness=.7).outputs[0]; IR = 36.; pw = n.math("MULTIPLY", r, 1 / IR); ir = n.mix(n.math("ADD", n.math("MULTIPLY", n.rng(fib, .30, .70), .7), n.rng(pw, .75, .40, 0, .3)), lin(c1), lin(c2)); ir = n.mix(n.rng(pw, .78, 1.), ir, n.scale(lin(c1)[:3], .25)); ps = n.math("MULTIPLY", n("VectorMath", {"operation": "LENGTH"}, i0=n("CombineXYZ", X=n.math("MULTIPLY", x, 3.6), Y=n.math("MULTIPLY", z, .85)).outputs[0]).outputs["Value"], 57.3) if slit else r; ir = n.mix(n.rng(ps, 14., 12.), ir, (.002, .002, .002, 1)); ve = n("TexNoise", Vector=n.scale(p, 420.), Scale=1., Detail=6., Distortion=2.2).outputs[0]; wh = n.mix(n.math("MULTIPLY", n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", ve, .5)), .035, .0), n.rng(r, 42., 72., 0., .35)), lin(white), (.55, .10, .07, 1)); wh = n.mix(n.rng(r, 48., 84., 0, .45), wh, (.60, .30, .25, 1)); c = n.mix(n.rng(r, IR + 1.6, IR - 1.2), wh, ir); em = n.math("MULTIPLY", n.math("MULTIPLY", n.rng(r, IR, IR - 4), n.rng(ps, 12., 16.)), glow_) if glow_ else 0.
    o = n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.28, Specular_IOR_Level=.5, Coat_Weight=1., Coat_Roughness=.01, Coat_IOR=1.45, Subsurface_Weight=.08, Subsurface_Scale=.004, Emission_Color=n.mix(.4, ir, lin(c2)), Emission_Strength=em)); o.use_fake_user = True; e.data.materials.clear(); e.data.materials.append(o); [setattr(q, "material_index", 0) for q in e.data.polygons]; P["eye"] = {q.label: q for q in V}; P["gazeoff"] = None
def gaze(P, look=(0., 0.), M=None):   # look: degrees to his left, and up
    M = M or headframe(P); e = next(o for o in P["all"] if "high-poly" in o.name); X, _ = evald(e); q = tohead(X, M); R = M.to_3x3().normalized(); d = R @ (Matrix.Rotation(math.radians(look[0]), 3, "Z") @ Matrix.Rotation(math.radians(-look[1]), 3, "X") @ Vector((0, -1, 0))); up = R @ Vector((0, 0, 1)); up = (up - d * up.dot(d)).normalized(); sx = up.cross(d)
    for k, v in (("cl", X[q[:, 0] > 0].mean(0)), ("cr", X[q[:, 0] < 0].mean(0)), ("gaze", d), ("ux", sx), ("uz", up)): [setattr(P["eye"][k].inputs[i], "default_value", float(v[i])) for i in range(3)]
def keptS(name, f):
    import hashlib; g = f"{CACHE}/{hashlib.md5(name.encode()).hexdigest()[:16]}s.npy"
    try: return np.load(g)
    except Exception: S = f(); np.save(g + f".{os.getpid()}.npy", S); os.replace(g + f".{os.getpid()}.npy", g); return S
def lay_hair(P, S, mat, r, name="strands", M=None): m = S.shape[1]; u = np.linspace(0, 1, m); R = np.broadcast_to(r * (1 - .75 * u ** 2.5), S.shape[:2]).copy(); return curves(name, S, R, mat, M if M is not None else headframe(P))
def brows(X, T, mat, M, inn=.42, out=1.75, z=.70, arch=.16, thick=.16, n=900, L=.42, r=.013, seed=3, tilt=0., taper=.72):
    rg = np.random.default_rng(seed); bv = BVHTree.FromPolygons([tuple(map(float, p)) for p in X], [tuple(map(int, t)) for t in T]); S = []
    for i in range(n * 2):
        sd = 1 if i % 2 else -1; k = rg.random() ** .9; x = inn + (out - inn) * k; w = thick * (1 - taper * k) * (.55 + .45 * min(1, k * 4)); v = rg.uniform(-1, 1); 
        if rg.random() > .30 + 4. * k: continue
        zz = z + tilt * (k - .4) + arch * math.sin(math.pi * min(1, k * .78 + .08)) - .10 * k ** 3 + w * v; d = Vector((sd * (.35 + .75 * k), 0, (.95 * (1 - k) ** 1.6 - .28 * k - .35 * v * (.4 + k)))).normalized(); l = L * rg.uniform(.6, 1.1) * (1 - .35 * k); q = []
        for j in range(5):
            u = j / 4; h = bv.ray_cast(Vector((sd * x, -6, zz)) + d * l * u, Vector((0, 1, 0)))[0]
            if h is None: break
            q.append((h.x, h.y - .012 - .055 * math.sin(u * 2.4), h.z))
        if len(q) == 5: S.append(q)
    S = np.array(S); return curves("brow", S, np.broadcast_to(r * (1 - .7 * np.linspace(0, 1, 5)), S.shape[:2]).copy(), mat, M)
def nohelper(P):   # only the real skin
    b = P["body"]; g = {v.index: v.name for v in b.vertex_groups}; return b
def skin_of(P): X, T = evald(P["body"]); return X, T
