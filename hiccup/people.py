"""Real people for film 2, made with MPFB / MakeHuman (bodies, clothes, hair and skins: CC0). Every person is dressed before anything is drawn."""
import bpy, os, sys, math, importlib
from mathutils import Vector, Matrix, Quaternion
def tool(name, key):
    m = next(k for k in sys.modules if k.endswith("mpfb.services." + name)); return getattr(importlib.import_module(m), key)
def start(zip_file):   # puts the builder into Blender once
    if not any(k.endswith("mpfb") for k in bpy.context.preferences.addons.keys()):
        try: bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
        except Exception: pass
        if not any(k.endswith("mpfb") for k in bpy.context.preferences.addons.keys()): bpy.ops.extensions.package_install_files(filepath=zip_file, repo="user_default", enable_on_install=True)
CAST = {   # age .5 = 25 years, .75 = about 60. paint: new colours for clothes (part of the name: hue, saturation, brightness)
    "june": dict(gender=0, age=.42, muscle=.45, weight=.50, height=.46, race=(0, .15, .85), skin="young_caucasian_female2", hair="elvs_unkempt_french_braid", brows="eyebrow001", clothes=["female_elegantsuit01", "toigo_flats"], paint={"elegantsuit": (None, .0, 2.4), "braid": (.05, 1.5, 2.2)}, apron="#1f7f78", eyes=.34, mood={"mouth-corner-puller": .8}),
    "farmer": dict(eyes=.16, gender=1, age=.56, muscle=.72, weight=.42, height=.55, race=(0, 0, 1), skin="young_caucasian_male", hair="short02", brows="eyebrow012", clothes=["male_worksuit01", "shoes03", "fedora01"], paint={"worksuit": (None, .55, .55), "fedora": (.08, 1.6, 1.5)}, shape={"chin-jaw-drop-incr": .5, "nose-volume-incr": .9, "nose-volume-decr": 0, "chin-width-incr": .9, "neck-scale-horiz-decr": 0, "neck-scale-depth-decr": 0, "head-round": .1, "eyebrows-trans-up": .2}),
    "oldfarmer": dict(eyes=.16, gender=1, age=.93, muscle=.72, weight=.52, height=.55, race=(0, 0, 1), skin="old_caucasian_male", hair="short02", brows="eyebrow012", clothes=["male_worksuit01", "shoes03", "fedora01"], paint={"worksuit": (None, .55, .55), "fedora": (.08, 1.2, 1.9), "short02": (None, 0., 3.)}, shape={"chin-jaw-drop-incr": .5, "nose-volume-incr": .9, "nose-volume-decr": 0, "chin-width-incr": .9, "neck-scale-horiz-decr": 0, "neck-scale-depth-decr": 0, "head-round": .1, "eyebrows-trans-up": .2}),
    "tom": dict(gender=1, age=.70, muscle=.35, weight=.72, height=.42, race=(0, 1, .2), skin="middleage_asian_male", hair="short04", brows="eyebrow012", clothes=["male_casualsuit05", "shoes02"], shape={"chin-width-incr": .7, "nose-volume-incr": .4}),
    "ella": dict(gender=0, age=.48, muscle=.45, weight=.45, height=.52, race=(0, 0, 1), skin="young_caucasian_female", hair="toigo_blunt_bob_with_bangs", brows="eyebrow002", clothes=["toigo_dress_with_tiered_skirt", "toigo_ballet_flats"], paint={"bob": (.06, 1.4, 3.)}),
    "leo": dict(gender=1, age=.52, muscle=.45, weight=.40, height=.56, race=(0, .1, .9), skin="young_caucasian_male2", hair="cortu_short_messy_hair", brows="eyebrow005", clothes=["male_casualsuit01", "shoes04"], paint={"messy": (.07, 1.2, 1.6), "casualsuit01": (.03, 1.3, 1.9)}),
    "mia": dict(gender=0, age=.46, muscle=.4, weight=.42, height=.44, race=(0, .8, .2), skin="young_asian_female", hair="toigo_blunt_bob", brows="eyebrow002", clothes=["female_elegantsuit01", "toigo_ballet_flats"], paint={"elegantsuit": (.95, .9, 1.6), "bob": (.05, .5, .35)}),
    "rosa": dict(gender=0, age=.86, muscle=.4, weight=.66, height=.36, race=(0, .3, .7), skin="old_caucasian_female", hair="toigo_curled_under_bob", brows="eyebrow011", clothes=["toigo_dress_with_tiered_skirt", "toigo_flats"], paint={"tiered": (.6, 1.1, .8), "bob": (None, 0., 2.2)}, shape={"nose-volume-incr": .6}),
    "ben": dict(gender=1, age=.45, muscle=.5, weight=.42, height=.55, race=(0, .2, .8), skin="young_caucasian_male", hair="short01", brows="eyebrow008", clothes=["male_casualsuit01", "shoes05"], shape={"nose-scale-vert-incr": .4})}
FILMLOOK = {"nose-scale-horiz-decr": .35, "nose-volume-decr": .45, "mouth-scale-horiz-decr": .15, "neck-scale-horiz-decr": .7, "neck-scale-depth-decr": .5, "head-round": .35, "chin-height-decr": .25, "eyebrows-trans-up": .7, "l-cheek-volume-incr": .2, "r-cheek-volume-incr": .2, "forehead-scale-vert-incr": .3}   # from a computer person to a film character
def person(id, **more):
    c = {**CAST[id], **more}; HS = tool("humanservice", "HumanService"); a, b, w = c["race"]; r = a + b + w; X = "caucasian" if w >= max(a, b) else "african" if a >= b else "asian"
    T = lambda f, n, v: {"target": n, "value": v}; big = c.get("eye", .6); t = [T(0, f"{s}-eye-scale-incr", big) for s in "lr"] + [T(0, f"{s}-eye-height2-incr", .35) for s in "lr"] + [T(0, k, v) for k, v in {**FILMLOOK, **c.get("shape", {})}.items()]
    info = HS._create_default_human_info_dict(); info["name"] = id; info["phenotype"].update(gender=c["gender"], age=c["age"], muscle=c["muscle"], weight=c["weight"], height=c["height"], proportions=.6, cupsize=.4, firmness=.6); info["phenotype"]["race"] = dict(african=a / r, asian=b / r, caucasian=w / r)
    info.update(rig="default", eyes="high-poly.mhclo", eyebrows=c["brows"] + ".mhclo", eyelashes="eyelashes02.mhclo", teeth="teeth_base.mhclo", tongue="tongue01.mhclo", hair=c["hair"] + ".mhclo", clothes=[k + ".mhclo" for k in c["clothes"]], skin_mhmat=c["skin"] + ".mhmat", skin_material_type="ENHANCED_SSS", targets=t)
    if not hasattr(HS, "film0"): HS.film0 = HS._load_targets
    HS._load_targets = staticmethod(lambda h, b: (HS.film0(h, b), filmface(b, c))); st = HS.get_default_deserialization_settings(); st.update(subdiv_levels=1); before = set(bpy.data.objects); body = HS.deserialize_from_dict(info, st); new = [o for o in bpy.data.objects if o not in before]; small(); rig = next(o for o in new if o.type == "ARMATURE"); rig.name = id; P = dict(rig=rig, body=body, all=new, c=c); rig.pose.bones["head"].scale = (c.get("head", 1.42),) * 3; looks(P); "apron" in c and apron(P, c["apron"]); face(P, **c.get("mood", {"mouth-corner-puller": .45})); return P
def small():   # nobody is that close: smaller pictures, so that the memory of the graphics card is enough
    for i in bpy.data.images:
        m = 2048 if "diffuse" in i.name and ("skin" in i.filepath or "suit" in i.name) else 1024
        if i.size[0] > m: i.scale(m, max(1, i.size[1] * m // i.size[0])); i.pack()
def filmface(body, c):   # my own face shaper, made before hair, brows, lashes and clothes are put on, so they all follow
    import numpy as np; n = len(body.data.vertices); base = np.empty(n * 3); body.data.vertices.foreach_get("co", base); base = base.reshape(-1, 3); X = base.copy(); K = body.data.shape_keys
    if K:
        K.key_blocks[0].data.foreach_get("co", (q := np.empty(n * 3))); B = q.reshape(-1, 3).copy(); X = B.copy()
        for k in K.key_blocks[1:]: k.data.foreach_get("co", q); X += (q.reshape(-1, 3) - B) * k.value
    g = {v.index: v.name for v in body.vertex_groups}; J = {}
    for v in body.data.vertices:
        for e in v.groups:
            if g[e.group] in ("joint-l-eye", "joint-r-eye"): J.setdefault(g[e.group], []).append(X[v.index])
    E = [np.mean(v, 0) for v in J.values()]; ez = E[0][2]; ey = E[0][1]; half = abs(E[0][0]); sm = lambda d, a, b: 1 - (lambda t: t * t * (3 - 2 * t))(np.clip((d - a) / (b - a), 0, 1)); Y = X.copy(); u = half / .031
    up = np.clip((X[:, 2] - ez + .02 * u) / (.07 * u), 0, 1); Y[:, 0] *= 1 + .07 * up * (X[:, 2] > ez - .1 * u) * c.get("skull", 1)
    f = (np.abs(X[:, 0]) < .012 * u) & (X[:, 2] < ez - .022 * u) & (X[:, 2] > ez - .06 * u) & (X[:, 1] < ey); tip = X[f][np.argmin(X[f][:, 1])]; N = tip + np.array([0, .016 * u, .004 * u]); d = np.linalg.norm((X - N) * [1, 1, .85], axis=1); Y += (N + (0, .012 * u, 0) - X) * (sm(d, .010 * u, .036 * u) * c.get("nose", .18))[:, None]
    k = c.get("eyes", .36)
    for e in E: d = np.linalg.norm((X - e) * [1, .8, 1.08], axis=1); w = sm(d, .021 * u, c.get("eyer", .085) * u); C = e + np.array([np.sign(e[0]) * -.0, .0145 * u * .55, .0]); Y += (X - C) * (w * k)[:, None] * [.92, 1, 1.05] + np.array([np.sign(e[0]) * .0025 * u, 0, 0]) * w[:, None]
    if not K: body.shape_key_add(name="Basis")
    s_ = body.shape_key_add(name="film", from_mix=False); q = np.empty(n * 3); body.data.shape_keys.key_blocks[0].data.foreach_get("co", q); s_.data.foreach_set("co", q + (Y - X).ravel()); s_.value = 1.
def recol(m, h=None, s=1., v=1.):   # another colour for the picture of a cloth
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and any(l.to_socket.type == "RGBA" and "olor" in l.to_socket.name for l in n.outputs[0].links)]:
        q = nt.nodes.new("ShaderNodeHueSaturation"); q.inputs["Saturation"].default_value = s; q.inputs["Value"].default_value = v
        if h is not None: q.inputs["Saturation"].default_value = 0; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; import colorsys; mx.inputs[7].default_value = (*colorsys.hsv_to_rgb(h, min(1, .55 * s), 1), 1)
        out = [l.to_socket for l in n.outputs[0].links]; nt.links.new(n.outputs[0], q.inputs["Color"]); e = q.outputs[0]
        if h is not None: nt.links.new(e, mx.inputs[6]); e = mx.outputs[2]
        for o in out: nt.links.new(e, o)
def looks(P):
    for o in P["all"]:
        if o.type != "MESH": continue
        for k, v in P["c"].get("paint", {}).items():
            if k in o.name: [recol(m, *v) for m in o.data.materials if m and m.node_tree]
    if "light" in P["c"]: [recol(m, None, 1., P["c"]["light"]) for m in P["body"].data.materials if m and m.node_tree]
def lin(c): return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1,)
def apron(P, col):   # cut from the front of the clothes, a little bigger: it moves with the body
    src = next(o for o in P["all"] if "suit" in o.name or "dress" in o.name); o = src.copy(); o.data = src.data.copy(); o.name = "apron"; bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); import bmesh; b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); b.normal_update(); H = max(v.co.z for v in b.verts)
    def keep(f): c = f.calc_center_median(); u = c.z / H; w = (.115 if u > .80 else .20 if u > .66 else .4); return f.normal.y < -.02 and .36 < u < .90 and abs(c.x) < w
    bmesh.ops.delete(b, geom=[f for f in b.faces if not keep(f)], context="FACES"); import numpy as np
    b.verts.ensure_lookup_table(); q = np.array([v.co for v in b.verts]); y = np.array([q[(np.abs(q[:, 2] - p[2]) < .035) & (np.abs(q[:, 0] - p[0]) < .11), 1].min() for p in q]); top = np.clip((q[:, 2] / H - .62) / .10, 0, 1); y = np.minimum(y, np.where(q[:, 2] / H < .70, y, y)); edge = np.clip(1 - np.abs(q[:, 0]) / .30, .0, 1); q[:, 1] = q[:, 1] + (y - q[:, 1]) * edge - .012   # hangs like cloth from its widest point
    nb = [[e.other_vert(v).index for e in v.link_edges] for v in b.verts]
    for _ in range(12): q[:, 1] = .5 * q[:, 1] + .5 * np.array([q[n, 1].mean() if n else q[i, 1] for i, n in enumerate(nb)])
    [setattr(v, "co", Vector(p)) for v, p in zip(b.verts, q)]; b.to_mesh(o.data); b.free(); m = bpy.data.materials.new("apron"); m.use_nodes = True; q = m.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = lin(col); q.inputs["Roughness"].default_value = .85; q.inputs["Sheen Weight"].default_value = .35; o.data.materials.append(m); s_ = o.modifiers.new("thick", "SOLIDIFY"); s_.thickness = .006; s_.offset = 1; P["all"].append(o); P["apron"] = o
    w = src.copy(); w.data = src.data.copy(); w.name = "wrap"; bpy.context.scene.collection.objects.link(w); w.data.materials.clear(); w.data.materials.append(m); b = bmesh.new(); b.from_mesh(w.data)   # the same cloth goes all the way round her skirt, also behind
    def low(f): c = f.calc_center_median(); return .30 < c.z / H < .60 and abs(c.x) < .205
    bmesh.ops.delete(b, geom=[f for f in b.faces if not low(f)], context="FACES"); b.normal_update(); [setattr(v, "co", v.co + Vector((v.normal.x, v.normal.y, 0)) * .009) for v in b.verts]; b.to_mesh(w.data); b.free(); s_ = w.modifiers.new("thick", "SOLIDIFY"); s_.thickness = .004; s_.offset = 1; P["all"].append(w)
def cap(P):   # no hair through the cap, and no long lashes
    import bmesh; hat = next(o for o in P["all"] if "fedora" in o.name); z = [v.co.z for v in hat.data.vertices]; lo = min(z) + .06 * (max(z) - min(z))
    for o in P["all"]:
        if "short0" in o.name: b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z > lo], context="VERTS"); b.to_mesh(o.data); b.free()
        if "eyelash" in o.name: o.scale = (0, 0, 0)
def beard(P, col="#eceae4", full=True):   # our own white beard: grown from the skin of the chin, so it moves with the face
    import bmesh; from mathutils import noise; src = P["body"]; o = src.copy(); o.data = src.data.copy(); o.name = "beard"; bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); X = [v.co.copy() for v in src.data.vertices]
    if src.data.shape_keys: k = src.shape_key_add(name="now", from_mix=True); X = [d.co.copy() for d in k.data]; src.shape_key_remove(k)
    g = {v.index: v.name for v in src.vertex_groups}; J = {}
    for v in src.data.vertices:
        for e in v.groups:
            if g[e.group] in ("joint-mouth", "joint-l-eye", "joint-r-eye", "joint-jaw", "joint-head-2"): J.setdefault(g[e.group], []).append(X[v.index])
    mid = lambda k: sum(J[k], Vector()) / len(J[k]); eye = (mid("joint-l-eye") + mid("joint-r-eye")) / 2; m = mid("joint-mouth"); w = abs(mid("joint-l-eye").x - eye.x); h = 2.35 * (eye.z - m.z); m = Vector((m.x, m.y, eye.z - h))   # the mark of the mouth lies too high for our faces
    if o.data.shape_keys: o.shape_key_clear()
    b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); [setattr(v, "co", X[v.index]) for v in b.verts]; b.normal_update()
    def k_(c):   # how long the hair is here, 0 = none
        x, u = abs(c.x) / w, (c.z - m.z) / h
        if c.y > eye.y + 2.2 * w or u < -.95 or u > .62 or x > 3.: return 0.
        if not full: return .7 if .06 < u < .36 and x < 1.05 and c.y < m.y + w else 0.   # only a moustache
        lip = x < .62 and -.17 < u < .07; side = u > .30 and x < 1.45 + .5 * u
        return 0. if lip or side else 1. - .55 * min(1., max(0., (u + .1) / .8))
    skin = {v.index for v in b.verts if any(g[i].startswith(("helper", "joint", "Helper", "Joint")) for i in v[b.verts.layers.deform.active].keys())} if b.verts.layers.deform.active else set()
    bmesh.ops.delete(b, geom=[f for f in b.faces if any(v.index in skin for v in f.verts) or not all(k_(v.co) > 0 for v in f.verts)], context="FACES"); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=2, use_grid_fill=True); b.normal_update()
    for v in b.verts:
        if v.is_boundary: continue
        k = k_(v.co); q = v.co / w; v.co += v.normal * w * k * (.20 + .16 * noise.noise(Vector((q.x * 7, q.y * 7, q.z * 2.2)))) + Vector((0, -.10, -.34)) * w * k * max(0., 1 - abs(q.x) / 1.6) * (1 if v.co.z < m.z else .1)
    b.to_mesh(o.data); b.free(); mt = bpy.data.materials.new("beard"); mt.use_nodes = True; q = mt.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = lin(col); q.inputs["Roughness"].default_value = .8; q.inputs["Sheen Weight"].default_value = .6; o.data.materials.append(mt)
    [o.modifiers.remove(x) for x in list(o.modifiers) if x.type not in ("ARMATURE",)]; [setattr(f, "use_smooth", True) for f in o.data.polygons]; P["all"].append(o)
ALL = {}   # everybody who was made; a person is made once and then only moves
def get(id):
    if id not in ALL: ALL[id] = person(id); id in ("farmer", "oldfarmer") and (cap(ALL[id]), beard(ALL[id], *(("#eceae4", True) if id == "oldfarmer" else ("#4a2c17", False)))); ALL[id]["units"] = set(); ALL[id]["key"] = None
    P = ALL[id]; show(P, True); return P
def show(P, on):
    for o in P["all"]: o.hide_render = not on
    P["on"] = on
def rest(P):   # back to the first stand, before a new pose
    for b in P["rig"].pose.bones: b.matrix_basis = Matrix.Identity(4)
    P["rig"].pose.bones["head"].scale = (P["c"].get("head", 1.42),) * 3
def mood(P, k):   # a new face: what is not named goes back to calm
    k = {a.replace("_", "-"): v for a, v in k.items()}; K = P["body"].data.shape_keys.key_blocks
    for u in P["units"] - set(k):
        if u in K: K[u].value = 0.
    if "mouth-open" in k: k.setdefault("mouth-corner-puller", .15)
    P["units"] |= set(k); face(P, **k)
def face(P, **k):   # muscles of the face: name of the unit = how strong
    TS = tool("targetservice", "TargetService"); LS = tool("locationservice", "LocationService"); root = LS.get_mpfb_data("targets"); a, b, w = P["c"]["race"]; X = "caucasian" if w >= max(a, b) else "african" if a >= b else "asian"
    for n, v in k.items():
        n = n.replace("_", "-"); f = os.path.join(root, "expression/units", X, n + ".target.gz"); q = P["body"].data.shape_keys and P["body"].data.shape_keys.key_blocks.get(n); 
        if q: q.value = v
        else: TS.load_target(P["body"], f, weight=v, name=n)
def aim(P, bone, d, roll=0.):   # turns a bone so that it points along d (in the space of the person)
    pb = P["rig"].pose.bones[bone]; bpy.context.view_layer.update(); y = (pb.matrix.to_3x3() @ Vector((0, 1, 0))).normalized(); q = y.rotation_difference(Vector(d).normalized()); m = pb.matrix.copy(); l = m.translation.copy(); R = Quaternion(Vector(d).normalized(), roll) @ q; m = R.to_matrix().to_4x4() @ m.to_3x3().to_4x4(); m.translation = l; pb.matrix = m
def turn(P, bone, x=0, y=0, z=0): pb = P["rig"].pose.bones[bone]; pb.rotation_mode = "XYZ"; pb.rotation_euler = [math.radians(v) for v in (x, y, z)]
def arm(P, side, up, low, hand=None, curl=20):   # side: L or R. up, low, hand: directions
    for b in ("upperarm01", "upperarm02"): aim(P, f"{b}.{side}", up)
    for b in ("lowerarm01", "lowerarm02"): aim(P, f"{b}.{side}", low)
    if hand: aim(P, f"wrist.{side}", hand)
    for f in range(2, 6):
        for j in (1, 2, 3): pb = P["rig"].pose.bones[f"finger{f}-{j}.{side}"]; pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(curl * (1 if j > 1 else .7)), 0, 0)
def leg(P, side, up, low):
    for b in ("upperleg01", "upperleg02"): aim(P, f"{b}.{side}", up)
    for b in ("lowerleg01", "lowerleg02"): aim(P, f"{b}.{side}", low)
