"""Nature of film 5 with real scanned plants, stones and trees of Poly Haven (all CC0), planted by the ten thousands. Every kind is loaded once."""
from sea6 import *
import world as wd6
HD = {}
def models(name, *keys, skip=()):   # the parts of a scanned model whose names contain one of the keys, each moved to its own middle, all materials ready
    k = (name, keys, skip)
    if k in HD: return HD[k]
    [bpy.data.objects.remove(o) for o in wd6.put(name)]; out = []
    for a, d, m in wd6.LIB[name]:
        if (keys and not any(q in a for q in keys)) or any(q in a for q in skip) or "LOD1" in a or "LOD2" in a: continue
        me = d.copy(); me.transform(m); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); lo = P[P[:, 2] < P[:, 2].min() + .25 * np.ptp(P[:, 2]) + 1e-6]; c = (lo.min(0) + lo.max(0)) / 2; P[:, 0] -= c[0]; P[:, 1] -= c[1]; P[:, 2] -= 0 if len(wd6.LIB[name]) == 1 else max(0, P[:, 2].min()); me.vertices.foreach_set("co", P.ravel()); me.update(); me.use_fake_user = True; out.append(me)
    HD[k] = out; return out
def thin(me, keep, words=("leaves", "leaf"), grow=1.25, seed=1):   # fewer, bigger leaves: a lighter tree that looks the same
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    idx = [i for i, m in enumerate(me.materials) if m and any(w in m.name for w in words)]; n, nf = len(me.vertices), len(me.polygons); mi = np.empty(nf, np.int32); me.polygons.foreach_get("material_index", mi); E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); k, lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), False); ls = np.empty(nf, np.int32); me.polygons.foreach_get("loop_start", ls); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); fl = lab[vi[ls]]; leaf = np.zeros(k, bool); leaf[np.unique(fl[np.isin(mi, idx)])] = True; rg = rgf(seed); go = leaf & (rg.random(k) > keep)
    P = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); c = np.stack([np.bincount(lab, P[:, i], k) for i in range(3)], 1) / np.bincount(lab, minlength=k)[:, None]; g = leaf[lab]; P[g] = c[lab][g] + (P[g] - c[lab][g]) * grow; me.vertices.foreach_set("co", P.ravel()); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(go[lab])[0]], context="VERTS"); bm.to_mesh(me); bm.free(); return me
def tint6(me, sat=1., val=1., hue=.5, words=()):   # other colours for a model
    for i, m in enumerate(me.materials):
        if not m or (words and not any(w in m.name for w in words)): continue
        q = m.copy(); me.materials[i] = q; t = q.node_tree
        for b in [x for x in t.nodes if x.type == "BSDF_PRINCIPLED"]:
            L = b.inputs["Base Color"].links
            if L: h = t.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = val; h.inputs["Hue"].default_value = hue; t.links.new(h.inputs["Color"], L[0].from_socket); t.links.new(b.inputs["Base Color"], h.outputs[0])
    return me
def scatter(me, P, size=1., rz=None, N_=None, name="wild", seed=1):   # thousands of copies that cost almost nothing: one little face for every copy
    n = len(P)
    if not n: return
    rg = rgf(seed); P = np.asarray(P, float); s = np.broadcast_to(size, n); a = rg.uniform(0, TAU, n) if rz is None else np.asarray(rz); N_ = np.tile([[0, 0, 1.]], (n, 1)) if N_ is None else np.asarray(N_, float); N_ = N_ / np.linalg.norm(N_, axis=1)[:, None]; x = np.stack([np.cos(a), np.sin(a), 0 * a], 1); x -= N_ * (x * N_).sum(1)[:, None]; x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(N_, x); h = (s / 2)[:, None]; V_ = np.stack([P - x * h - y * h, P + x * h - y * h, P + x * h + y * h, P - x * h + y * h], 1).reshape(-1, 3); F = 4 * np.arange(n)[:, None] + np.array([[0, 1, 2, 3]]); o = mesh(name + "_at", V_, F=F, mat=None, smooth=False); o.instance_type = "FACES"; o.use_instance_faces_scale = True; o.instance_faces_scale = 1.; o.show_instancer_for_render = False; o.show_instancer_for_viewport = False; q = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(q); q.parent = o; return o
def slope(x, y, e=.4): return np.stack([-(gz5(x + e, y) - gz5(x - e, y)) / (2 * e), -(gz5(x, y + e) - gz5(x, y - e)) / (2 * e), np.ones(np.shape(x))], -1)
def meadow(cx, cy, r=60., n=26000, dens=1., seed=5, flowers=1., look=None, half=60., clear=()):
    """Real meadow round a camera that is near the ground: grass, dry grass, flowers, herbs, stones. look: only plants in this direction (dx, dy)."""
    rg = rgf(seed); q = r * rg.random(int(n * dens)) ** .62 + .25; a0 = math.atan2(look[1], look[0]) if look else 0; a = a0 + (np.radians(half) * rg.uniform(-1, 1, len(q)) if look else rg.uniform(-math.pi, math.pi, len(q))); x, y = cx + q * np.cos(a), cy + q * np.sin(a); d = noise2(x, y, 2.6, 21); d2 = noise2(x, y, 9., 22); w = np.hypot(x, y); wr = wallr(np.arctan2(y, x)); gr = (y > shore(x) + 57 + 6 * d2) & (w > wr + 4.) & (fields(x, y) < .35); rd = road5(x, y); g = gr & (rd < .25 + .35 * d) & (d + .6 * d2 > -1.05)
    for X, Y, R in clear: g &= np.hypot(x - X, y - Y) + 1.2 * d > R
    x, y, q, d, d2, rd = (v[g] for v in (x, y, q, d, d2, rd)); z = gz5(x, y); P = np.stack([x, y, z - .015], 1); N_ = slope(x, y); s = (1 + .012 * q) * rg.uniform(.75, 1.5, len(x)); T_ = rg.random(len(x))
    big = models("grass_medium_01", "large", "tall"); mid = models("grass_medium_02"); [tint6(m, 1.12, 1.6, .535) for m in big + mid if not m.get("t") and m.__setitem__("t", 1) is None]
    def put_(L, k, size, nm):
        i = np.where(k)[0]; j = rg.integers(0, len(L), len(i)); [scatter(me, P[i[j == b]], s[i[j == b]] * size, N_=N_[i[j == b]], name=nm, seed=seed + b) for b, me in enumerate(L)]
    put_(big[:4], T_ < .46, 1.35, "grassA"); put_(mid[:5], (T_ >= .46) & (T_ < .80), 1.7, "grassB"); f = flowers * .20; c = (T_ >= .80); u = (T_ - .80) / .20
    for i, (nm, keys, size, lo, hi) in enumerate((("flower_ursinia", (), 1.5, 0, .22), ("celandine_01", (), 1.4, .22, .40), ("flower_empodium", (), 1.6, .40, .50), ("periwinkle_plant", (), 1.0, .50, .64), ("dandelion_01", ("_c_", "_d_"), 1.7, .64, .74), ("weed_plant_02", (), 1.8, .74, .90), ("shrub_03", (), 1.6, .90, 1.))): L = models(nm, *keys)[:3]; put_(L, c & (u >= lo) & (u < hi) & (d2 + (.35 * math.sin(i * 2.1)) > -.3 if i < 5 else c & (u >= lo) & (u < hi)), size, nm)
def poppies(cx, cy, r=40., n=1500, seed=9, look=None, clear=()):   # red would steal the look from his tie: our poppies are coral and white
    rg = rgf(seed); q = r * rg.random(n) ** .6 + 1; a = rg.uniform(0, TAU, n) if not look else math.atan2(look[1], look[0]) + rg.uniform(-1.1, 1.1, n); x, y = cx + q * np.cos(a), cy + q * np.sin(a); k = (noise2(x, y, 8., 41) > .1) & (road5(x, y) < .1) & (y > shore(x) + 60) & (fields(x, y) < .4)
    for X, Y, R in clear: k &= np.hypot(x - X, y - Y) > R
    x, y = x[k], y[k]
    def make(c, i):
        rr = rgf(i); st = plain_("#6d8a3e", .6); tube(cv([(0, 0, 0), (.02, .01, .22), (.03, .015, .44)], 8), .0035, st, 5, "stem"); m = m_leaf5(c, c)
        for j in range(5): b = j * TAU / 5 + rr.uniform(-.2, .2); U = [(0, 0), (.028, -.030), (.052, -.022), (.058, .004), (.050, .026), (.026, .030)]; mesh("pet", [(.03 + u * math.cos(b) - v * math.sin(b), .015 + u * math.sin(b) + v * math.cos(b), .44 + 9 * u * u + rr.uniform(-.003, .003)) for u, v in U], F=[(0, 1, 2, 3), (0, 3, 4, 5)], mat=m, smooth=True)
        ball("mid", (.03, .015, .447), .010, plain_("#2c2a18", .7), 10)
    for i, c in enumerate(("#f08a6a", "#fbf2e2", "#f6b04a")): j = np.arange(len(x)) % 5; j = np.where(j < 3, 0, j - 2) == i; scatter(shape(f"poppy{i}", lambda c=c, i=i: make(c, i)), np.stack([x[j], y[j], gz5(x[j], y[j])], 1), rg.uniform(.8, 1.4, j.sum()), name="poppy", seed=i)
def rocks6(cx, cy, r=45., n=420, seed=6, big=8):   # stones on the ground, bigger ones half in the grass
    rg = rgf(seed); q = r * rg.random(n) ** .7 + .8; a = rg.uniform(0, TAU, n); x, y = cx + q * np.cos(a), cy + q * np.sin(a); k = (np.hypot(x, y) > wallr(np.arctan2(y, x)) + 5) & (y > shore(x) + 4); x, y = x[k], y[k]; P = np.stack([x, y, gz5(x, y) - .02], 1); L = models("namaqualand_stones_01")[:6]; j = rg.integers(0, len(L), len(x)); [scatter(me, P[j == b], rg.uniform(.6, 2.2, (j == b).sum()), name="pebble", seed=b) for b, me in enumerate(L)]
    M = models("namaqualand_boulders_01") + models("rock_moss_set_01")[:3]; m = big * 3; q = r * rg.random(m) ** .6 + 4; a = rg.uniform(0, TAU, m); x, y = cx + q * np.cos(a), cy + q * np.sin(a); k = (road5(x, y) < .02) & (np.hypot(x, y) > wallr(np.arctan2(y, x)) + 7) & (y > shore(x) + 10); x, y = x[k][:big], y[k][:big]; j = rg.integers(0, len(M), len(x)); [scatter(me, np.stack([x, y, gz5(x, y) - .12], 1)[j == b], rg.uniform(.5, 1.1, (j == b).sum()) * (1.8 if b < 2 else .35), name="boulder", seed=b) for b, me in enumerate(M)]
def kept6(name, f):   # a tree that was made lighter once is kept on the disk
    p = os.path.join(CACHE, name + ".blend")
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    if not os.path.exists(p): me = f(); me.name = name; bpy.data.libraries.write(p + ".tmp", {me}, fake_user=True, compress=False); os.replace(p + ".tmp", p); return me
    with bpy.data.libraries.load(p) as (a, b): b.meshes = [name]
    b.meshes[0].use_fake_user = True; return b.meshes[0]
def needles(C_, D, L_, w, mat, seed=1, name="needles6"):   # thin green needles, each with its own direction
    rg = rgf(seed); n = len(C_); D = D / (np.linalg.norm(D, axis=1)[:, None] + 1e-9); x = np.cross(D, rg.normal(size=(n, 3))); x /= np.linalg.norm(x, axis=1)[:, None] + 1e-9; l = (L_ * rg.uniform(.6, 1.3, n))[:, None]; w = np.broadcast_to(w, n)[:, None]; b = np.cross(D, x) * l * .10; V_ = np.stack([C_ - x * w * .4, C_ + x * w * .4, C_ + D * l * .55 + x * w * .5 + b, C_ + D * l * .55 - x * w * .5 + b, C_ + D * l + x * w * .1, C_ + D * l - x * w * .1], 1).reshape(-1, 3); q = 6 * np.arange(n)[:, None]; F = np.concatenate([q + np.array([[0, 1, 2, 3]]), q + np.array([[3, 2, 4, 5]])]); o = mesh(name, V_, F=F, mat=mat, smooth=False); k = np.repeat(np.clip(rg.normal(.5, .22, n), 0, 1), 6); color(o, np.stack([k, k, k], 1)); return o
def cypress6(seed):   # slim, dark, feathery, never quite even
    rg = rgf(seed + 70); h = rg.uniform(9.5, 12.5); bk = m_bark5(); tube(cv([(0, 0, -.3), (.04, .02, 1.2), (0, 0, h * .8)], 8), np.linspace(.24, .05, 8), bk, 9, "trunk"); m = 900; u = rg.random(m) ** .9; z = .55 + u * (h - .9); r = 1.02 * np.sin(math.pi * np.clip(u * .90 + .10, 0, 1)) ** .62 * (1.15 - .62 * u); a = rg.uniform(0, TAU, m); r = r * (1 + .20 * noise2(a * 1.2, z * .9, .8, 90 + seed)) * rg.uniform(.80, 1.05, m); tip = np.stack([r * np.cos(a), r * np.sin(a), z + .55], 1); C_, D = [], []
    for _ in range(95): t = rg.random(m)[:, None]; p = tip * (1, 1, 1) - np.stack([.42 * r * np.cos(a), .42 * r * np.sin(a), np.full(m, .75)], 1) * (1 - t); C_.append(p + rg.normal(0, .045, (m, 3))); D.append(np.stack([np.cos(a) * .55, np.sin(a) * .55, np.full(m, 1.)], 1) + rg.normal(0, .38, (m, 3)))
    needles(np.concatenate(C_), np.concatenate(D), .17, .030, m_leaf5("#122a14", "#3d6233"), seed)
def pine6(seed):   # the umbrella pine of the south: a bent red trunk, clouds of needles
    rg = rgf(seed + 90); h = rg.uniform(8.5, 11.5); bk = m_bark5("#8a5a3e"); b = rg.uniform(-.8, .8); T_ = cv([(0, 0, -.3), (b * .5, .1, h * .35), (b, .3, h * .72)], 16); tube(T_, np.linspace(.36, .20, 16), bk, 12, "trunk"); top = A(T_[-1]); C_, D = [], []
    for i in range(30):
        a = i * 2.4 + rg.uniform(-.3, .3); q = math.sqrt((i + .5) / 30) * rg.uniform(.85, 1.15); c = top + (3.7 * q * math.cos(a), 3.5 * q * math.sin(a), 1.9 + 1.15 * (1 - q ** 2) + rg.uniform(-.25, .25)); tube(cv([top - (0, 0, .5 * (1 - q)), top + (c - top) * (.45, .45, .62), c - (0, 0, .15)], 10), np.linspace(.12, .025, 10), bk, 6, "trunk"); rr = A((1.05, 1.05, .50)) * rg.uniform(.75, 1.2); n = 2400; d = rg.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d = d[d[:, 2] > -.35]; p = c + d * rr * rg.uniform(.55, 1.05, len(d))[:, None]; C_.append(p); D.append(d * .8 + (0, 0, .75) + rg.normal(0, .35, d.shape))
    needles(np.concatenate(C_), np.concatenate(D), .24, .026, m_leaf5("#1f3f1c", "#6f9440"), seed)
def tree6(kind):   # olive: silver green, old and twisted; round: a full green tree; bush: thick bush
    if kind == "olive": return kept6("t6olive", lambda: tint6(thin(models("island_tree_01")[0], .42, grow=1.45), .55, 1.35, .505, ("leaves",)))
    if kind == "round": return kept6("t6round", lambda: tint6(thin(models("tree_small_02")[0], .40, grow=1.45), 1.05, 1.25, .49, ("leaves",)))
    if kind == "bush": return kept6("t6bush", lambda: tint6(thin(models("searsia_lucida")[0], .8, grow=1.1), 1., 1.2, .5, ("leaves",)))
    if kind == "shrub": return models("shrub_02")[0]
    k, i = (kind[:-1], int(kind[-1])) if kind[-1].isdigit() else (kind, 0); return shape("tree6" + kind, lambda: (cypress6 if k == "cypress" else pine6)(i))
def trees6(L):   # L: (kind, x, y, size)
    L = [(k + str(i % 3) if k in ('cypress', 'pine') else k, x, y, s) for i, (k, x, y, s) in enumerate(L)]
    for kind in {k for k, *_ in L}: q = np.array([l[1:4] for l in L if l[0] == kind], float); me = tree6(kind); s = dict(olive=1.15, round=1.25, bush=.95, shrub=1.1).get(kind, 1.); scatter(me, np.stack([q[:, 0], q[:, 1], gz5(q[:, 0], q[:, 1]) - .08], 1), q[:, 2] * s, name="tree6", seed=len(kind))
def plain6(seed=8, n=60000, R=330.):   # tufts, herbs and flowers on the whole plain, for the eye of a giant
    rg = rgf(seed); a, r = rg.uniform(0, TAU, n), 88 + (R - 88) * rg.random(n) ** .8; x, y = r * np.cos(a), r * np.sin(a); d = noise2(x, y, 14., 31) + .6 * noise2(x, y, 4., 32); g = (np.hypot(x, y) > wallr(np.arctan2(y, x)) + 4) & (y > shore(x) + 56 + 8 * d) & (road5(x, y) < .15) & (fields(x, y) < .3) & (d > -.35); x, y = x[g], y[g]; P = np.stack([x, y, gz5(x, y) - .02], 1); T_ = rg.random(len(x)); big = models("grass_medium_01", "large", "tall"); [tint6(m, 1.12, 1.6, .535) for m in big if not m.get("t") and m.__setitem__("t", 1) is None]
    L = [(big[0], 0, .34, 1.9), (big[1 % len(big)], .34, .66, 1.9)] + [(models(nm, *k)[0], lo, hi, s) for nm, k, lo, hi, s in (("shrub_03", (), .66, .78, 2.0), ("weed_plant_02", (), .78, .88, 2.4), ("flower_ursinia", (), .88, .96, 3.4), ("celandine_01", (), .96, 1., 3.2))]
    for i, (me, lo, hi, s) in enumerate(L): j = (T_ >= lo) & (T_ < hi); scatter(me, P[j], rg.uniform(.7, 1.5, j.sum()) * s, name="plain6", seed=i)
def beach6(x0=-90., x1=90., seed=12, free=()):   # the beach: rocks at the edges, dune grass, drift wood, shells, a line of dry seaweed. free: (x, y, r) stays empty
    rg = rgf(seed); ok = lambda x, y, m=0.: all(math.hypot(x - a, y - b) > r + m for a, b, r in free)
    for nm, H, n, lo, hi in (("rock_07", 2.6, 9, -7, 6), ("boulder_01", 3.2, 7, -9, 5), ("rock_moss_set_01", 1.8, 9, -6, 9), ("dead_tree_trunk", .9, 4, 10, 30)):
        L = prop6_(nm, H)
        for i in range(n):
            for _ in range(40):
                x = rg.uniform(x0, x1); y = float(shore(x)) + rg.uniform(lo, hi)
                if ok(x, y, 6.): copy(L[i % len(L)], (x, y, float(gz5(x, y)) - H * .16), rg.uniform(0, 360), rg.uniform(.6, 1.5), "crock"); break
    n = 5200; x = rg.uniform(x0 - 40, x1 + 40, n); y = shore(x) + 34 + 34 * rg.random(n) ** .8; d = noise2(x, y, 7., 61) + .5 * noise2(x, y, 2.4, 62); g = (d > .22) & np.array([ok(a, b, -2.) for a, b in zip(x, y)]); x, y = x[g], y[g]; big = models("grass_medium_01", "large", "tall")[:3]; j = rg.integers(0, len(big), len(x)); [scatter(me, np.stack([x, y, gz5(x, y) - .03], 1)[j == b], rg.uniform(.8, 1.7, (j == b).sum()) * 1.3, name="dune", seed=b) for b, me in enumerate(big)]
    n = 2600; x = rg.uniform(x0, x1, n); y = shore(x) + np.abs(rg.normal(5, 5, n)) - 1.; L = models("namaqualand_stones_01")[:5]; j = rg.integers(0, len(L), n); [scatter(me, np.stack([x, y, gz5(x, y) - .01], 1)[j == b], rg.uniform(.25, 1.1, (j == b).sum()), name="shell", seed=b) for b, me in enumerate(L)]
def prop6_(nm, H): from city6 import prop; return prop(nm, H)
def groves6(seed=3):   # the trees of the plain: olive rows, cypress lines, pines, bushes; more and wilder than in land5.py
    rg = rgf(seed); L = []; ok = lambda x, y, m=8.: math.hypot(x, y) > float(wallr(math.atan2(y, x))) + m and y > float(shore(x)) + 60 and float(road5(x, y)) < .02
    for X, Y, a, nx, ny in ((-92, -178, .25, 11, 6), (118, -196, -.18, 9, 6), (-190, -60, .6, 10, 7), (205, 70, .3, 9, 6), (-130, 170, -.4, 9, 5)):
        for i in range(nx):
            for j in range(ny): u, v = (i - nx / 2) * 6.8 + rg.normal(0, .7), (j - ny / 2) * 7.4 + rg.normal(0, .7); x, y = X + u * math.cos(a) - v * math.sin(a), Y + u * math.sin(a) + v * math.cos(a); ok(x, y) and L.append(("olive", x, y, rg.uniform(.8, 1.25)))
    for y in np.arange(-262, -104, 9.5):
        for s_ in (-1, 1): x = 14 * math.sin((y + 95) * .018) + s_ * (9.5 + rg.normal(0, .4)); L.append(("cypress", x, y + rg.normal(0, .8), rg.uniform(.8, 1.25)))
    for _ in range(26):   # little woods
        a, r = rg.uniform(0, TAU), rg.uniform(125, 420); X, Y = r * math.cos(a), r * math.sin(a); m = rg.integers(6, 22); kd = rg.choice(["pine", "round", "round", "olive", "cypress"])
        for _ in range(m): x, y = X + rg.normal(0, 13), Y + rg.normal(0, 10); ok(x, y) and L.append((kd if rg.random() < .75 else rg.choice(["bush", "round", "pine"]), x, y, rg.uniform(.7, 1.4)))
    for _ in range(420):
        a, r = rg.uniform(0, TAU), rg.uniform(100, 480); x, y = r * math.cos(a), r * math.sin(a)
        if ok(x, y) and noise2(np.array([x]), np.array([y]), 30., 51)[0] > -.1: L.append((rg.choice(["bush", "shrub", "bush", "round", "olive"], p=[.34, .34, .12, .10, .10]), x, y, rg.uniform(.6, 1.3)))
    L = [l for l in L if math.hypot((l[1] - 0) / 46., (l[2] + 150) / 48.) > 1.]; trees6(L); return L
def mountains6():   # real mountains far behind the hills: ridges, rock, snow light, forests at their feet
    def make():
        X, Y = np.meshgrid(np.linspace(-5200, 5200, 620), np.linspace(900, 5200, 300), indexing="ij"); z = np.zeros_like(X); a, f = 1., 1 / 900.; w = np.ones_like(X)
        for i in range(8): v = 1 - np.abs(np.clip(noise2(X * 1.0 + 400 * i, Y * 1.15 - 300 * i, 1 / f / 4, 80 + i) * .9, -1, 1)); v = (v ** 1.35) * w; z += a * v; w = np.clip(v * 1.5, .15, 1); a *= .46; f *= 2.05
        e = ease_((Y - 950) / 1500.) * (.45 + .55 * ease_((np.abs(X) - 100) / 2600.) + .25 * noise2(X, Y, 1500., 95)); Z = np.maximum(z * 430 * e - 60, -20); m, n = X.shape; i0 = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); mesh("mount6", np.stack([X, Y, Z], -1).reshape(-1, 3), F=np.stack([i0, i0 + n, i0 + n + 1, i0 + 1], 1), mat=m_mount(), smooth=True)
    return copy(shape("mount6", make), (0, 0, 0))
def m_mount():
    def f():
        n = N("mount6"); p = n.pos(); z = n.xyz(p)[2]; nz = n.xyz(n("NewGeometry").outputs["Normal"])[2]; a = n("TexNoise", Vector=n.scale(p, .012), Scale=1., Detail=10., Roughness=.68).outputs[0]; b = n("TexNoise", Vector=n.scale(p, .06), Scale=1., Detail=8., Roughness=.7).outputs[0]; rk = n.mix(n.rng(a, .3, .7), lin("#6f6660"), lin("#b7a894")); rk = n.mix(.45, rk, n("HueSaturation", Color=n.tex(ph("cliff_side"), p, .006, box=.3), Saturation=.6, Value=1.5).outputs[0]); gr = n.mix(n.rng(b, .35, .65), lin("#2f4a24"), lin("#6f8040")); k = n.rng(n.math("ADD", nz, n.math("MULTIPLY", n.math("SUBTRACT", a, .5), .7)), .60, .80); k = n.math("MULTIPLY", k, n.rng(n.math("ADD", z, n.math("MULTIPLY", a, 260.)), 560., 260.)); c = n.mix(k, rk, gr); sn = n.math("MULTIPLY", n.rng(n.math("ADD", z, n.math("MULTIPLY", a, 180.)), 560., 640.), n.rng(nz, .45, .65)); c = n.mix(sn, c, lin("#f4f2f0")); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.9, Normal=n("Bump", Strength=.9, Distance=14., Height=n.math("ADD", a, n.math("MULTIPLY", b, .4)))))
    return once("mount6", f)
