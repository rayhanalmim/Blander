"""The second, richer layer of the city of film 5: old plaster where the stones look through, climbing flowers, real scanned pots, barrels, baskets,
crates, lines with flags over the streets, and a crowd of real people (the same detailed people as the main cast, used many times)."""
from cast6 import *
from wild6 import *
def m_lime6():   # lime plaster of many hundred years: cracks, patches where the stones look through, rain marks, dark foot, green in the shade
    def f():
        n = N("lime6"); p = n.obj(); x, y, z = n.xyz(p); r = n("ObjectInfo").outputs["Random"]; off = n("CombineXYZ", X=n.math("MULTIPLY", r, 40.), Y=n.math("MULTIPLY", r, 17.), Z=n.math("MULTIPLY", r, 9.)); q = n("VectorMath", {"operation": "ADD"}, i0=p, i1=off).outputs[0]; T = lambda t, k, kind="Diffuse": n.tex(ph(t, kind), q, k, kind != "Diffuse", .15); no = lambda s, d=8., ro=.66, di=0.: n("TexNoise", Vector=n.scale(q, s), Scale=1., Detail=d, Roughness=ro, Distortion=di).outputs[0]
        c = n.ramp(r, [(0, lin("#fbf6ea")), (.22, lin("#f7ead0")), (.36, lin("#f2cf9c")), (.46, lin("#faf5ec")), (.60, lin("#eec4a6")), (.70, lin("#f8f1e2")), (.82, lin("#e8b878")), (.90, lin("#dfe9e6")), (.96, lin("#fbf4e6"))], "CONSTANT"); big = no(.5); mid = no(1.7); fine = no(8.); run = no((3.2, 3.2, .20), 6.)
        c = n.mix(.50, c, n.mix(1., c, n("HueSaturation", Color=T("white_rough_plaster", .42), Saturation=.7, Value=1.45).outputs[0], "MULTIPLY")); c = n.mix(n.math("MULTIPLY", n.rng(big, .44, .70), .50), c, n.mix(1., c, lin("#cfa56c"), "MULTIPLY")); c = n.mix(n.math("MULTIPLY", n.rng(run, .50, .74), .50), c, n.mix(1., c, lin("#8d7354"), "MULTIPLY")); c = n.mix(n.math("MULTIPLY", n.rng(mid, .56, .72), .30), c, lin("#fffaf0"))
        ft = n.rng(n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", mid, .5), 2.6)), 1.35, .1); c = n.mix(n.math("MULTIPLY", ft, .62), c, lin("#8a7350")); m = n.math("ADD", no(.62, 9., .62, .5), n.math("MULTIPLY", ft, .075)); chip = n.rng(m, .600, .612); edge = n.math("MULTIPLY", n.rng(m, .575, .600), n.math("SUBTRACT", 1., chip)); st = n("HueSaturation", Color=T("old_stone_wall", .30), Saturation=.95, Value=1.5).outputs[0]; st = n.mix(.35, st, n.mix(1., st, lin("#e8bf86"), "MULTIPLY")); c = n.mix(n.math("MULTIPLY", edge, .55), c, lin("#a88c66")); c = n.mix(chip, c, st)
        cr = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n("VectorMath", {"operation": "ADD"}, i0=n.scale(q, .55), i1=n.scale(n("TexNoise", Vector=n.scale(q, 1.6), Scale=1., Detail=6.).outputs[1], .7)).outputs[0], Scale=1.).outputs[0]; cr = n.math("MULTIPLY", n.rng(cr, .012, .002), n.math("MULTIPLY", n.rng(big, .50, .62), n.math("SUBTRACT", 1., chip))); c = n.mix(n.math("MULTIPLY", cr, .7), c, lin("#5a4632"))
        h = n.math("ADD", n.math("ADD", n.math("MULTIPLY", T("white_rough_plaster", .42, "Displacement"), .5), n.math("MULTIPLY", fine, .14)), n.math("MULTIPLY", mid, .5)); h = n.math("ADD", h, n.math("MULTIPLY", chip, n.math("ADD", -1.5, n.math("MULTIPLY", T("old_stone_wall", .30, "Displacement"), 1.6)))); h = n.math("ADD", h, n.math("MULTIPLY", cr, -.6)); return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=.90, Normal=n("Bump", Strength=.85, Distance=.055, Height=h)), .5)
    return once("lime6", f)
def orange6():   # an orange tree: the scanned round tree with fruits
    me = tree6("round"); n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); q = P[(P[:, 2] > 1.9) & (np.hypot(P[:, 0], P[:, 1]) > .9)]; rg = rgf(5); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o); m = once("orange6", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(n.pos(), 3.), Scale=1.).outputs[0], lin("#e8701c"), lin("#f9b03a")), Roughness=.45, Subsurface_Weight=.15, Normal=n("Bump", Strength=.3, Distance=.004, Height=n("TexNoise", Vector=n.scale(n.obj(), 300.), Scale=1.).outputs[0]))))(N("orange6"))); [ball("fr", tuple(q[i] * (1.0, 1.0, 1) - (0, 0, .06)), .052, m, 12) for i in rg.choice(len(q), 130)]
def tree_(kind, i=0): return shape("orange6", orange6) if kind == "round" else tree6({"olive": "olive", "bush": "bush"}.get(kind, kind + str(i % 3) if kind in ("cypress", "pine") else kind))
def rich():
    from bl import _m; import troy5, land5; _m["lime5"] = m_lime6(); troy5.tree = land5.tree = tree_
def rich_old(): from bl import _m; _m["lime5"] = m_lime6()   # all walls use the new plaster
_PR = {}
def prop(name, H, *keys):   # scanned things, made as high as H
    k = (name, H, keys)
    if k not in _PR:
        L = []
        for me in models(name, *keys): q = me.copy(); P = np.empty(len(q.vertices) * 3, np.float32); q.vertices.foreach_get("co", P); P = P.reshape(-1, 3); s = H / max(.01, np.ptp(P[:, 2])); P[:, 2] -= P[:, 2].min(); q.vertices.foreach_set("co", (P * s).ravel()); q.use_fake_user = True; L.append(q)
        _PR[k] = L
    return _PR[k]
def housesize(i): rg = rgf(i * 7 + 5); return rg.uniform(6.2, 8.8), rg.uniform(5.6, 7.4), (2, 1, 2, 3, 2, 1, 2, 3, 2, 2, 1, 2, 3, 2)[i % 14]
def vine6(i, fc, fl):   # one house front grown over: up the corner, along the ledge, hanging down
    w, d, _ = housesize(i); rg = rgf(i + 640); y0, x0 = -d / 2, -w / 2; H = 2.9 * min(fl, 2); s_ = 1 if i % 2 else -1; pts = [(s_ * (w / 2 - .15 + .10 * math.sin(q * 2)), y0 - .14, q) for q in np.arange(.2, H + .5, .34)] + [(s_ * (w / 2 - q), y0 - .18, H + .25 + .18 * math.sin(q * 2.2)) for q in np.arange(.3, w * .62, .36)] + [(s_ * (w / 2 - q), y0 - .16, H + .2 - e) for q in np.arange(.5, w * .55, .8) for e in np.arange(.2, rg.uniform(.5, 1.5), .35)]
    bk = m_bark5(); tube(cv([(s_ * (w / 2 - .1), y0 - .25, 0), (s_ * (w / 2 - .25), y0 - .16, H * .5), (s_ * (w / 2 - .1), y0 - .14, H)], 14), np.linspace(.07, .03, 14), bk, 8, "vtrunk"); P, Q = puffs([(p, (.42 * rg.uniform(.7, 1.3), .20, .36 * rg.uniform(.7, 1.3))) for p in pts], 9000, rg); cards5(P, Q, .085, m_leaf5("#274d18", "#86ad44"), i, 1.3); k = (rg.random(len(P)) < .62) & (noise2(P[:, 0], P[:, 2], .8, 44) > -.25); cards5(P[k] + Q[k] * .05, Q[k], .095, m_leaf5(fc, fc), i + 1, .9)
def dress(seed=11):   # things in front of the doors, flowers on the walls
    rg = rgf(seed); bag = {}; add = lambda me, x, y, z, a, s=1.: bag.setdefault(me, []).append((x, y, z, a, s)); POTS = prop("ceramic_vase_01", .62) + prop("ceramic_vase_02", .7) + prop("ceramic_vase_03", .55) + prop("ceramic_vase_04", .75) + prop("antique_ceramic_vase_01", .8); BASK = prop("wicker_basket_01", .38)[:2] + prop("wicker_basket_02", .42)[:2]; BIG = prop("wooden_barrels_01", .95)[:3] + prop("wooden_crate_01", .55)[:2] + prop("wooden_crate_02", .5)[:2] + prop("barrel_03", .95)[:1]; GREEN = prop("potted_plant_01", 1.0)[:1] + prop("potted_plant_02", .85)[:1] + prop("potted_plant_04", .5)[:1] + prop("planter_pot_clay", .5)[:1]
    for x, y, a, i, r in lots():
        w, d, fl = housesize(i); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); at = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
        for _ in range(rg.integers(3, 8)): u, v = rg.uniform(-w / 2, w / 2), -d / 2 - rg.uniform(.35, .9); L = (POTS, POTS, BASK, BIG, GREEN, GREEN)[rg.integers(0, 6)]; q = at(u, v); add(L[rg.integers(0, len(L))], *q, float(gz5(*q)) + .03, rg.uniform(0, TAU), rg.uniform(.85, 1.25))
        if rg.random() < .42: fc = ("#d42f86", "#e85f9e", "#f2a03c", "#fbf1ee", "#9a4fc4")[rg.integers(0, 5)]; copy(shape(f"vine6{i}{fc}", lambda i=i, fc=fc, fl=fl: vine6(i, fc, fl)), (x, y, float(gz5(x, y)) + .1), a, 1., "vine6")
    for me, L in bag.items(): L = np.array(L); scatter(me, L[:, :3], L[:, 4], L[:, 3], name="prop6", seed=1)
    for j in range(rg.integers(60, 61)):   # herbs and grass in the cracks of the streets
        pass
def lines6(seed=5, n=26, t=0.):   # lines with flags from roof to roof
    rg = rgf(seed); L = lots(); m = 0; cols = [m_cloth5(c) for c in ("#e9a62c", "#1f9a9c", "#f7efe0", "#e8705a", "#2c5fa8")]
    for j, (x, y, a, i, r) in enumerate(L):
        for x2, y2, a2, i2, r2 in L[j + 1:]:
            d = math.hypot(x - x2, y - y2)
            if not 9.5 < d < 14.5 or rg.random() > .16 or m >= n or max(housesize(i)[2], housesize(i2)[2]) < 2: continue
            m += 1; u = A((x2 - x, y2 - y, 0)) / d; p = A((x, y, 0)) + u * 3.4; q = A((x2, y2, 0)) - u * 3.4; z = max(float(gz5(x, y)), float(gz5(x2, y2))) + 4.6; k = 26; W = [(p + (q - p) * v) * (1, 1, 0) + (0, 0, z - .55 * math.sin(math.pi * v)) for v in np.linspace(0, 1, k)]; tube(W, .015, plain_("#d8c8a8", .8), 5, "fline")
            for e in range(1, k - 1): o = W[e]; f = math.sin(t * 2.3 + e * .9 + m) * .10; mesh("flag6", [tuple(o - u * .15), tuple(o + u * .15), tuple(o + (f * u[1], -f * u[0], -.42))], tri=[(0, 1, 2)], mat=cols[(e + m) % 5], smooth=False)
# ---------- people
_CP = {}
def stamp6(id, pose, key, face=None, **more):   # one person in one pose, kept as a group that can be used many times
    k = (id, key)
    if k in _CP: return _CP[k]
    nm = f"p6_{id}_{key}"; pt = os.path.join(CACHE, nm + ".blend")
    if os.path.exists(pt) and not more:   # calculated before: take it from the disk
        with bpy.data.libraries.load(pt) as (a, b_): b_.collections = [nm]
        _CP[k] = b_.collections[0]; return _CP[k]
    b0 = {o for o in bpy.data.objects}; b = fig6(id, Matrix.Identity(4), pose, face or {}, .3, (0., 0.), **more); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); col = bpy.data.collections.new(f"p6_{id}_{key}"); mine = {o for o in bpy.data.objects if o not in b0} | set(b.P["all"])
    for o in mine:
        if o.hide_render or o.type not in ("MESH", "CURVES"): continue
        e = o.evaluated_get(dg)
        if o.type == "MESH": me = bpy.data.meshes.new_from_object(e)
        else: me = e.data.copy() if hasattr(e.data, "copy") else o.data.copy()
        q = bpy.data.objects.new("p6", me); q.matrix_world = e.matrix_world.copy()
        for i, s in enumerate(o.material_slots):
            if s.link == "OBJECT" and i < len(q.material_slots): q.material_slots[i].link = "OBJECT"; q.material_slots[i].material = s.material
        col.objects.link(q)
    own = set(b.P["all"]); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in b0 and o not in own and o.name not in col.objects]; pp.show(b.P, False); _CP[k] = col; more or (bpy.data.libraries.write(pt + ".tmp", {col}, fake_user=True, compress=False), os.replace(pt + ".tmp", pt)); return col
def who6(col, x, y, z=None, rz=0., s=1.): o = bpy.data.objects.new("man6", None); o.instance_type = "COLLECTION"; o.instance_collection = col; bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, float(gz5(x, y)) + .02 if z is None else z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(s, 4); return o
TALKP = dict(hl=hand(.22, -.26, .92, (.1, -.9, .35), (0, .2, 1), .25), hr=hand(-.16, -.10, .74, (.5, -.5, -.2), (0, 1, 0), .4), twist=6, turn=10); CARRY = dict(hl=hand(.13, -.27, .80, (-.6, -.7, 0), (0, 0, 1), .5), hr=hand(-.13, -.27, .80, (.6, -.7, 0), (0, 0, 1), .5), lean=-4); POINTP = dict(hr=dict(hand(-.30, -.36, 1.12, (-.3, -.9, .3), (0, 0, -1), .9), point=1), turn=-8, nod=-10); LOOKUP = dict(nod=-26, hl=hand(.10, -.17, 1.02, (-.5, -.3, .8), (0, 1, 0), .5), turn=4)
FOLK6 = ("man1", "wom1", "man2", "wom2", "man3", "wom3", "man4", "kid1", "kid2", "kid3")
def crowd6(L, pose=None, step=0., poses=("walk", "talk", "carry", "stand", "point")):   # L: (x, y, rz, i)
    for x, y, rz, i in L:
        id = FOLK6[i % len(FOLK6)]; ps = poses[(i // len(FOLK6) + i) % len(poses)] if pose is None else pose; k = (i % 4) / 4 if ps == "walk" else 0; pz = {"walk": walk5(k), "run": run5(k), "talk": TALKP, "carry": CARRY, "stand": {}, "point": POINTP, "up": LOOKUP}[ps]; who6(stamp6(id, pz, f"{ps}{k}", {"mouth-corner-puller": .5}), x, y, rz=rz, s=.96 + .08 * ((i * 37) % 10) / 10)
def townlife(n=70, seed=4, kinds=10):   # people on the square and in the main street. kinds: how many different people-and-poses
    rg = rgf(seed); L = []; tries = 0
    while len(L) < n and tries < 4000:
        tries += 1
        if rg.random() < .55: a, r = rg.uniform(0, TAU), math.sqrt(rg.random()); x, y = AG[0] + 23 * r * math.cos(a), AG[1] + 15.5 * r * math.sin(a)
        else: x, y = rg.uniform(-6.5, 6.5), rg.uniform(-86, 2)
        if any(math.hypot(x - q[0], y - q[1]) < .75 for q in L) or math.hypot(x - 15.5, y - AG[1] - 7.5) < 3.4: continue
        L.append((x, y, rg.uniform(0, 360), int(rg.integers(0, kinds) * 1)))
    crowd6(L); return L
def city6(t=0., shut=-1., gate_=0., stalls=True, people=60): rich(); city(t, shut, gate_, stalls); dress(); lines6(t=t); people and townlife(people)
