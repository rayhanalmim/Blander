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
def fruit6(q, x, rg):   # a box full of scanned fruit
    nm, H = (("food_apple_01", .085), ("food_lime_01", .065), ("lemon", .07), ("food_pears_asian_01", .09), ("food_pomegranate_01", .10), ("food_apple_01", .08))[q % 6]; me = prop(nm, H)[0]; n = 46; X = np.stack([x + rg.uniform(-.25, .25, n), rg.uniform(-.88, -.28, n), 0 * x + rg.uniform(.87, .99, n)], 1); X[:, 2] += .06 * np.cos((X[:, 0] - x) * 5); scatter(me, X, rg.uniform(.9, 1.15, n), rg.uniform(0, TAU, n), name="fruit6", seed=q); return True
def rich():
    from bl import _m; import troy5, land5; _m["lime5"] = m_lime6(); troy5.tree = land5.tree = tree_; troy5.REALFRUIT = fruit6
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
def thin(hc, k=5, m=9):   # hair of the crowd: every fifth hair, a bit thicker, with fewer points. Far away it looks the same, and it needs 1/15 of the memory
    n = len(hc.curves); N_ = len(hc.points)
    if n < 6000 or N_ % n: return None
    q = N_ // n; P = np.empty(N_ * 3, np.float32); hc.attributes["position"].data.foreach_get("vector", P); P = P.reshape(n, q, 3)[::k]; r = np.empty(N_, np.float32); hc.attributes["radius"].data.foreach_get("value", r); r = r.reshape(n, q)[::k] * k ** .62; j = np.round(np.linspace(0, q - 1, min(m, q))).astype(int); P, r = P[:, j], r[:, j]
    h = bpy.data.hair_curves.new("thin6"); h.add_curves([len(j)] * len(P)); h.attributes["position"].data.foreach_set("vector", P.ravel()); (h.attributes.get("radius") or h.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", r.ravel()); [h.materials.append(x) for x in hc.materials]; return h
SEEN = {}
def light6(col):   # makes a stored person light: thin hair, and every picture only once in the memory
    for o in col.objects:
        if o.type == "CURVES" and (h := thin(o.data)): ms = [(s.link, s.material) for s in o.material_slots]; o.data = h; [(setattr(s, "link", l), setattr(s, "material", x)) for s, (l, x) in zip(o.material_slots, ms)]
    for o in list(col.objects):
        if o.type != "MESH": continue
        o.vertex_groups.clear(); me = o.data; n = len(me.polygons)
        if n > 60000 and me.users == 1:   # the shield alone had 150,000 faces, for every pose again
            q = bpy.data.objects.new("dec6", me); bpy.context.scene.collection.objects.link(q); m = q.modifiers.new("d", "DECIMATE"); m.ratio = 30000 / n; bpy.context.view_layer.update(); w = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q); o.data = w; bpy.data.meshes.remove(me); me = w
        for k in [a.name for a in me.attributes if a.name.startswith((".select", ".uv_select"))]: me.attributes.remove(me.attributes[k])
    for m in {s.material for o in col.objects for s in o.material_slots if s.material and s.material.use_nodes}:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and n.image.filepath: i = n.image; n.image = SEEN.setdefault((bpy.path.abspath(i.filepath), i.colorspace_settings.name), i); n.image.use_fake_user = True
    return col
def pfile(id, key): return f"p6_{id}_{key}" + ("_g2" if key.startswith(("walk", "run")) else "")   # g2: the real walk
def stamp6(id, pose, key, face=None, **more):   # one person in one pose, kept as a group that can be used many times
    k = (id, key)
    if k in _CP: return _CP[k]
    nm = pfile(id, key); pt = os.path.join(CACHE, nm + ".blend")
    if os.path.exists(pt) and not more:   # calculated before: take it from the disk
        with bpy.data.libraries.load(pt) as (a, b_): b_.collections = [nm]
        _CP[k] = light6(b_.collections[0]); return _CP[k]
    b0 = {o for o in bpy.data.objects}; b = fig6(id, Matrix.Identity(4), pose, face or {}, .3, (0., 0.), **more); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); col = bpy.data.collections.new(pfile(id, key)); mine = {o for o in bpy.data.objects if o not in b0} | set(b.P["all"])
    for o in mine:
        if o.hide_render or o.type not in ("MESH", "CURVES"): continue
        e = o.evaluated_get(dg)
        if o.type == "MESH": me = bpy.data.meshes.new_from_object(e)
        else: me = e.data.copy() if hasattr(e.data, "copy") else o.data.copy()
        q = bpy.data.objects.new("p6", me); q.matrix_world = e.matrix_world.copy()
        for i, s in enumerate(o.material_slots):
            if s.link == "OBJECT" and i < len(q.material_slots): q.material_slots[i].link = "OBJECT"; q.material_slots[i].material = s.material
        col.objects.link(q)
    own = set(b.P["all"]); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in b0 and o not in own and o.name not in col.objects]; pp.show(b.P, False); light6(col); _CP[k] = col; more or (bpy.data.libraries.write(pt + ".tmp", {col}, fake_user=True, compress=False), os.replace(pt + ".tmp", pt)); return col
def vary(col):   # every man of the crowd wears his own colours, with older, paler cloth
    if col.get("v"): return col
    col["v"] = 1; done = {}
    for o in col.all_objects:
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.name.startswith("cloth5") or m.name in done.values(): continue
            if m.name not in done:
                q = m.copy(); q.name = "v_" + m.name; nt = q.node_tree; b = next((x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"), None)
                if b:
                    inp = b.inputs["Base Color"]; h = nt.nodes.new("ShaderNodeHueSaturation"); r = nt.nodes.new("ShaderNodeObjectInfo"); R = []
                    for w_, st in ((nt.nodes.new("ShaderNodeValToRGB"), ((.0, .50), (.16, .52), (.30, .46), (.42, .50), (.54, .97), (.64, .50), (.76, .44), (.90, .88))), (nt.nodes.new("ShaderNodeValToRGB"), ((.0, .80), (.2, 1.05), (.36, .35), (.5, .85), (.66, .60), (.8, .95), (.92, .20)))):
                        cr = w_.color_ramp; cr.interpolation = "CONSTANT"; [cr.elements.new(.5) for _ in range(len(st) - 2)]
                        for e, (p_, v_) in zip(cr.elements, st): e.position = p_; e.color = (v_, v_, v_, 1)
                        nt.links.new(r.outputs["Random"], w_.inputs[0]); R.append(w_)
                    nt.links.new(R[0].outputs[0], h.inputs["Hue"]); nt.links.new(R[1].outputs[0], h.inputs["Saturation"])
                    if inp.is_linked: nt.links.new(inp.links[0].from_socket, h.inputs["Color"])
                    else: h.inputs["Color"].default_value = inp.default_value
                    nt.links.new(h.outputs[0], inp)
                done[m.name] = q.name
            sl.material = bpy.data.materials[done[m.name]]
    return col
def who6(col, x, y, z=None, rz=0., s=1.): o = bpy.data.objects.new("man6", None); o.instance_type = "COLLECTION"; o.instance_collection = col; bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, stand5(x, y) if z is None else z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(s, 4); return o
TALKP = dict(hl=hand(.22, -.26, .92, (.1, -.9, .35), (0, .2, 1), .25), hr=hand(-.16, -.10, .74, (.5, -.5, -.2), (0, 1, 0), .4), twist=6, turn=10); CARRY = dict(hl=hand(.13, -.27, .80, (-.6, -.7, 0), (0, 0, 1), .5), hr=hand(-.13, -.27, .80, (.6, -.7, 0), (0, 0, 1), .5), lean=-4); POINTP = dict(hr=dict(hand(-.30, -.36, 1.12, (-.3, -.9, .3), (0, 0, -1), .9), point=1), turn=-8, nod=-10); LOOKUP = dict(nod=-26, hl=hand(.10, -.17, 1.02, (-.5, -.3, .8), (0, 1, 0), .5), turn=4)
FOLK6 = ("man1", "wom1", "man2", "wom2", "man3", "wom3", "man4", "kid1", "kid2", "kid3")
CROWDP = {"talk": lambda k: TALKP, "carry": lambda k: CARRY, "stand": lambda k: {}, "point": lambda k: POINTP, "up": lambda k: LOOKUP, "walk": lambda k: walk5(k), "run": lambda k: run5(k)}
def ckey(ps, k): return ps + str(round(float(k), 3) if ps in ('walk', 'run') else k)   # the name of one step of one pose
def crowdman(i, pose=None, t=0., poses=("stand", "talk", "carry", "stand", "point"), get=True):   # who is number i, and in which step of his walk is he at this time
    id = FOLK6[i % len(FOLK6)]; ps = poses[(i // len(FOLK6) + i) % len(poses)] if pose is None else pose; k = int(((t * (1.7 if ps == "run" else .95) + i * .37) % 1) * 12) / 12 if ps in ("walk", "run") else 0
    return stamp6(id, CROWDP[ps](k), ckey(ps, k), {"mouth-corner-puller": .5}) if get else (id, ps, k)
def crowd6(L, pose=None, t=0.):   # L: (x, y, rz, i)
    for x, y, rz, i in L: who6(vary(crowdman(int(i), pose, t)), x, y, rz=rz, s=.96 + .08 * ((i * 37) % 10) / 10)
def sway6(t):   # nobody stands like a stone: every man of the crowd moves a little
    for j, o in enumerate([o for o in bpy.context.scene.objects if o.name.startswith("man6")]):
        if "m0" not in o: o["m0"] = [v for r in o.matrix_world for v in r]
        m = o["m0"]; M = Matrix([m[i * 4:i * 4 + 4] for i in range(4)]); f = 1.1 + .5 * ((j * 7) % 5) / 5; o.matrix_world = M @ Matrix.Rotation(.055 * math.sin(t * f + j * 1.7), 4, "Z") @ Matrix.Rotation(.016 * math.sin(t * f * 1.6 + j), 4, "X") @ Matrix.Rotation(.014 * math.sin(t * f * 1.2 + j * 2.1), 4, "Y")
def townlife(n=70, seed=4, kinds=10, keep=None):   # people on the square and in the main street: small groups that talk, buyers at the stalls, walkers. keep: (x, y, r) stays free for the camera
    rg = rgf(seed); L = []; tries = 0; ok = lambda x, y, d=.7: all(math.hypot(x - q[0], y - q[1]) > d for q in L) and math.hypot(x - 15.5, y - AG[1] - 7.5) > 3.4 and (keep is None or math.hypot(x - keep[0], y - keep[1]) > keep[2])
    look = lambda x, y, tx, ty: math.degrees(math.atan2(ty - y, tx - x)) + 90
    while len(L) < n and tries < 4000:
        tries += 1
        if rg.random() < .62: a, r = rg.uniform(0, TAU), math.sqrt(rg.random()); x, y = AG[0] + 23 * r * math.cos(a), AG[1] + 15.5 * r * math.sin(a)
        else: x, y = rg.uniform(-6.0, 6.0), rg.uniform(-86, 2)
        if rg.random() < .55:   # a group round one point
            m = rg.integers(2, 5); a0 = rg.uniform(0, TAU); R = .52 + .10 * m
            if not ok(x, y, 1.9): continue
            for q in range(m): b = a0 + q * TAU / m + rg.uniform(-.2, .2); u, v = x + R * math.cos(b), y + R * math.sin(b); L.append((u, v, look(u, v, x, y) + rg.uniform(-10, 10), int(rg.choice([1, 3, 6, 10, 15, 8, 2, 9]))))
        elif ok(x, y): L.append((x, y, rg.choice([0., 180., 90., 270.]) + rg.uniform(-30, 30), int(rg.choice([0, 5, 2, 7]))))
    crowd6(L); return L
def doves6(L, seed=3, t=0.):   # white doves: L = (x, y, z) sitting; some fly
    def bird(fly):
        w = plain_("#f4f1ea", .75); g = plain_("#c9c6c0", .75); e = ball("b", (0, 0, .09), 1., w, 16); e.matrix_world = Matrix.Translation((0, 0, .085)) @ Matrix.Rotation(math.radians(-18), 4, "X") @ Matrix.Diagonal((.055, .115, .06, 1)); tube(cv([(0, -.06, .11), (0, -.105, .16), (0, -.115, .195)], 8), np.linspace(.040, .026, 8), w, 10, "nk"); ball("hd", (0, -.12, .205), .028, w, 12); tube([(0, -.142, .203), (0, -.172, .196)], [.008, .002], plain_("#d08a5a", .5), 6, "bk"); mesh("tl", [(-.02, .09, .075), (.02, .09, .075), (.045, .21, .05), (-.045, .21, .05)], F=[(0, 1, 2, 3)], mat=g)
        for q in (-1, 1):
            if fly: mesh("wg", [(q * .04, -.05, .12), (q * .04, .06, .11), (q * .20, .07, .24), (q * .36, .10, .28), (q * .22, -.04, .27)], F=[(0, 1, 2, 4)], tri=None, mat=w); mesh("wg", [(q * .22, -.04, .27), (q * .20, .07, .24), (q * .36, .10, .28)], F=[(0, 1, 2)], mat=g)
            else: tube(cv([(q * .045, -.06, .11), (q * .058, .04, .095), (q * .02, .17, .07)], 8), np.linspace(.03, .008, 8), g, 8, "wg"); tube([(q * .02, 0, .04), (q * .02, -.01, 0)], .004, plain_("#d88a70", .5), 5, "lg")
    rg = rgf(seed); a, b = shape("dove0", lambda: bird(False)), shape("dove1", lambda: bird(True)); [copy(b if q[2] > float(gz5(q[0], q[1])) + 2.5 and i % 2 else a, tuple(q), rg.uniform(0, 360), .95, "dove") for i, q in enumerate(L)]
def flock6(cx, cy, n=24, seed=5, r=2.6): rg = rgf(seed); P = [(cx + rg.normal(0, r * .5), cy + rg.normal(0, r * .4)) for _ in range(n)]; doves6([(x, y, float(gz5(x, y)) + .02) for x, y in P], seed)
def city6(t=0., shut=-1., gate_=0., stalls=True, people=60, keep=None): rich(); city(t, shut, gate_, stalls); dress(); lines6(t=t); people and (townlife(people, keep=keep), flock6(-3, -68), flock6(8, -60, 14, 6))
