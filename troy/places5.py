"""Film 5 for shadow/film.py (FILM_PLACES=places5): one world, one sky for every hour, tiny people and a giant.
The shots are written in Wexby units; in Blender 1 unit is one metre and Wexby is K times bigger (50 m tall)."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from giants5 import *
from horse6 import *
from sea6 import *
from ships6 import *
from props5 import *
import bl, world as wd, stage as st, people as pp, sky5 as sk
import __main__ as mn
K = 28.57; UPK = Matrix.Diagonal((K, K, K, 1)) @ bl.UP
for m_ in (bl, wd, st, mn): m_.UP = UPK
_cam = bl.camera
def camera(d, W, H, f=None, focus=None):   # the eye itself is not big, only its way is
    o = _cam(d, W, H, f, focus); l, q, _ = o.matrix_world.decompose(); o.matrix_world = Matrix.Translation(l) @ q.to_matrix().to_4x4(); o.data.clip_start = .02; return o
mn.camera = st.camera = camera
def drop5(L): g = {o for c in bpy.data.collections if c.name.startswith(("p6_", "px_")) for o in c.objects}; L = [o for o in L if o not in g]; L and bpy.data.batch_remove(L)   # people and things that are kept as groups stay for the next picture
mn.drop = drop5
# ---------- his cloth and skin belong to a body of 50 metres, and he can turn to stone
FX = {}   # value nodes of all his materials: stone, stone_z, tip (x y z), tip_r, flour
def giant_mat(m):   # bumps and skin light K times bigger; a layer of flour or ash; a layer of stone that climbs
    if m.get("k5"): return
    m["k5"] = 1; n = N.__new__(N); n.o = m; n.t = m.node_tree; nt = n.t
    for q in list(nt.nodes):
        if q.type == "BUMP": q.inputs["Distance"].default_value *= K
        if q.type == "DISPLACEMENT": q.inputs["Scale"].default_value *= K
        if q.type == "BSDF_PRINCIPLED": q.inputs["Subsurface Scale"].default_value *= K
    out = next((q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"), None)
    if not out or not out.inputs["Surface"].is_linked: return
    n.out = out; src = out.inputs["Surface"].links[0].from_socket
    def val(k, v): q = n("Value"); q.label = "fx_" + k; q.outputs[0].default_value = FX.get(k, v); return q.outputs[0]
    p = n.pos(); x, y, z = n.xyz(p); hair = any(q.type == "BSDF_HAIR_PRINCIPLED" for q in nt.nodes); no = lambda s, d=8.: n("TexNoise", Vector=n.scale(p, s), Scale=1., Detail=d, Roughness=.68).outputs[0]; a, b, c = no(.10), no(.9), no(7.)
    nx, ny, nz = n.xyz(n("NewGeometry").outputs["Normal"])
    fl = val("flour", 0.); fk = n.rng(n.math("ADD", n.math("ADD", n.math("MULTIPLY", nz, .30), n.math("MULTIPLY", a, .55)), n.math("ADD", n.math("MULTIPLY", b, .25), n.math("MULTIPLY", fl, 1.1))), .80, .98); fcol = n.mix(b, lin("#e6e0d4"), lin("#fbf8f0")); fcol = n.mix(val("ash", 0.), fcol, n.mix(b, lin("#8f8d88"), lin("#c2bfb7"))); fb = n("BsdfPrincipled", Base_Color=fcol, Roughness=.95, Sheen_Weight=.3); s1 = n("MixShader", i0=n.math("MULTIPLY", fk, n.math("GREATER_THAN", fl, .001)), i1=src, i2=fb)
    lv = n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", a, .5), 9.)); lv = n.math("ADD", lv, n.math("MULTIPLY", n.math("SUBTRACT", b, .5), 1.6)); k1 = n.rng(n.math("SUBTRACT", val("stone", -1e4), lv), -.05, .25); edge = n.math("MULTIPLY", n.rng(n.math("SUBTRACT", val("stone", -1e4), lv), -.9, -.05), n.math("SUBTRACT", 1., k1))
    tp = n("CombineXYZ", X=val("tx", 0.), Y=val("ty", 0.), Z=val("tz", -1e4)).outputs[0]; dt = n("VectorMath", {"operation": "DISTANCE"}, i0=p, i1=tp).outputs[1]; k2 = n.rng(n.math("SUBTRACT", n.math("ADD", val("tr", 0.), n.math("MULTIPLY", n.math("SUBTRACT", b, .5), .8)), dt), -.03, .10); iv = val("inv", 0.); k = n.math("MAXIMUM", k1, n.math("MULTIPLY", k2, n.math("SUBTRACT", 1., iv)), clamp=True); k = n.math("MULTIPLY", k, n.math("SUBTRACT", 1., n.math("MULTIPLY", k2, iv)))
    vv = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n("VectorMath", {"operation": "ADD"}, i0=n.scale(p, .16), i1=n.scale(n("TexNoise", Vector=n.scale(p, .5), Scale=1., Detail=6.).outputs[1], .8)).outputs[0], Scale=1.).outputs[0]; cr = n.rng(vv, .022, .004); sc = n.mix(a, lin("#6f706e"), lin("#a9a69d")); sc = n.mix(n.math("MULTIPLY", b, .6), sc, lin("#c9c4b6")); sc = n.mix(n.math("MULTIPLY", c, .5), sc, n.scale(sc, .55)); sc = n.mix(cr, sc, lin("#2e2c29")); mo = n.math("MULTIPLY", n.rng(n.math("ADD", n.math("MULTIPLY", nz, .4), a), .72, .88), .5); sc = n.mix(mo, sc, lin("#5d6a38"))
    sc = n.mix(n.math("MULTIPLY", iv, .45), sc, lin("#3a3a38")); h = n.math("ADD", n.math("ADD", n.math("MULTIPLY", b, .9), n.math("MULTIPLY", c, .22)), n.math("MULTIPLY", cr, -.5)); sb = n("BsdfPrincipled", Base_Color=sc, Roughness=.9, Normal=n("Bump", Strength=.8, Distance=.30, Height=h)); s2 = n("MixShader", i0=k, i1=s1, i2=sb); s2 = n("AddShader", i0=s2, i1=n("Emission", Color=lin("#fff1e6"), Strength=n.math("MULTIPLY", n.math("MULTIPLY", k2, iv), .14))); gl = n("Emission", Color=lin("#59ff9a"), Strength=n.math("MULTIPLY", edge, val("glow", 0.))); n.set(out.inputs["Surface"], n("AddShader", i0=s2, i1=gl))
def fx5(p, tie=()):   # sets his state: post.fx = {stone: level in metres, tip: [x, y, z, r], flour: 0..1, ash: 0..1, glow, tie: 0..1}
    f = dict(p.get("fx") or {}); tp = f.get("tip") or (0, 0, -1e4, 0); FX.clear(); FX.update(stone=f.get("stone", -1e4), tx=tp[0], ty=tp[1], tz=tp[2], tr=tp[3], flour=f.get("flour", 0.), ash=f.get("ash", 0.), glow=f.get("glow", 0.), inv=f.get("inv", 0.))
def apply_fx(objs, p):
    f = dict(p.get("fx") or {})
    for o in objs:
        for s in o.material_slots:
            m = s.material
            if not m or not m.use_nodes: continue
            giant_mat(m); red = any(k in m.name for k in ("silk", "c0141f")) and "tie" in f
            for q in m.node_tree.nodes:
                if q.type == "VALUE" and q.label.startswith("fx_"): k = q.label[3:]; q.outputs[0].default_value = f["tie"] if red and k == "stone" else FX.get(k, 0.)
_wex = wd.wexby
def wexby(fm, d, cam, t):
    b0 = set(bpy.data.objects); _wex(fm, d, cam, t); fx5(d["post"]); apply_fx([o for o in bpy.data.objects if o not in b0], d["post"])
wd.wexby = wexby
# ---------- light on faces
def beauty(C, hd, p, tod, r=None, only=None):   # soft film light. r: how big the head is (metres)
    if hd is None or p.get("nokey"): return
    k = p.get("key", 1.); s = p.get("ks", -1); rt, fw, up = Vector(C.col[0][:3]).normalized(), -Vector(C.col[2][:3]).normalized(), Vector((0, 0, 1)); q = r or (K if p.get("star", "wexby") == "wexby" else 1.); kc, rc, kw, rw = {"night": ((.70, .82, 1.), (.55, .72, 1.), 26, 150), "dusk": ((1., .86, .72), (.55, .7, 1.), 36, 120), "fire": ((1., .80, .62), (1., .55, .28), 60, 200), "eve": ((1., .80, .62), (1., .55, .28), 60, 200)}.get(tod, ((1., .95, .88), (1., .92, .80), 40, 90)); b0 = set(bpy.data.objects); area("key", hd + rt * 1.5 * s * q + up * .9 * q - fw * 1.8 * q, hd, 1.1 * q, p.get("keyc", kc), kw * k * q * q); area("rimk", hd - rt * 1.2 * s * q + up * .8 * q + fw * 1.5 * q, hd, .7 * q, p.get("rimc", rc), rw * k * p.get("rim", 1.) * q * q)
    if only:   # this light is only for him: sand and grass next to him stay as the sun makes them
        c = bpy.data.collections.get("onlyhim") or bpy.data.collections.new("onlyhim"); [c.objects.unlink(o) for o in list(c.objects)]; [c.objects.link(o) for o in only if o.type in ("MESH", "CURVES")]
        for o in bpy.data.objects:
            if o not in b0: o.light_linking.receiver_collection = c
# ---------- the world
def ready():   # every person of these pictures is made first, while the world is still empty (a full city makes that very slow)
    if READY: return
    READY.append(1); ids, st_, cr = {}, {}, {}
    for i in getattr(mn, "todo", range(len(mn.fm.ts))):
        q = mn.fm.frame(i)["post"]; t = mn.fm.ts[i]
        for id, ps, k, g, *_ in q.get("army", ()): st_[(id, ps, round(k, 2), g)] = 1
        for c in q.get("crowd", ()): cr[crowdman(int(c[3]), q.get("crowdpose"), t, get=False)] = 1
        for f in q.get("folk", ()):
            if f[6].get("stone"): st_[(f[0], f[1][0], 0., "stone")] = 1
            else: ids[f[0]] = 1
    v_ = [(FOLK6[i % 10], *crowdman(i, get=False)[1:]) for i in range(16)]; cr.update({c: 1 for c in v_ if c[1] != "walk"}); has = lambda id, key: os.path.exists(os.path.join(CACHE, f"p6_{id}_{key}.blend"))
    for id, ps, k in cr:
        key = f"{ps}{float(k) if ps == 'walk' else k}"; has(id, key) or print("person", id, key, flush=True) or stamp6(id, CROWDP[ps](k), key, {"mouth-corner-puller": .5})
    for id, ps, k, g in st_:
        if g == "stone": has(id, ps + "_st") or stamp6(id, POSES[ps](0.), ps + "_st")
        else: has(id, f"{ps}{k}{g}") or print("person", id, ps, k, g, flush=True) or soldier(id, ps, k, g)
    for id in ids: P = make(id); pp.show(P, False); print("person", id, mn.mem(), flush=True)
    [crowdman(FOLK6.index(id), ps, 0.) if ps not in ("walk", "run") else stamp6(id, CROWDP[ps](k), f"{ps}{float(k)}") for id, ps, k in cr]; [soldier(id, ps, k, g) for id, ps, k, g in st_ if g != "stone"]   # from the disk into the memory
    things = {k[2:] for i in getattr(mn, "todo", range(len(mn.fm.ts))) for k, e in mn.fm.frame(i)["post"].items() if k.startswith("m_") and e}; vs = [dict(mn.fm.frame(i)["post"].get("v") or {}) for i in getattr(mn, "todo", range(len(mn.fm.ts)))]; b0 = set(bpy.data.objects)   # big things too
    ("horse" in things or any(v.get("horse") for v in vs)) and horse(Matrix.Identity(4), 0.); "boat" in things and boat7(dict(at=(0, 0, 0)), 0., None, None); "medium" in things and medium7(dict(at=(0, 0, 0)), 0., None, None); "table" in things and tables(dict(at=(0, 0, 0)), 0., None, None); "fingers" in things and fingers7(dict(at=(0, 0, 0)), 0., None, None)
    for i in getattr(mn, "todo", range(len(mn.fm.ts))):
        q = mn.fm.frame(i)["post"]; [shape(f"ship6m_{e[0] % 6}_{e[4]}", lambda e=e: ship6(e[0] % 6, sail=e[4])) for e in dict(q.get("m_ships") or {}).get("L", ())]; [shape(f"cow{e[3]}_{e[4]}_{e[5]}", lambda e=e: cow(*e[3:6])) for e in q.get("cows", ())]
    if any(v.get("fleet") for v in vs): [shape(f"ship6_{i}", lambda i=i: ship6(i, fine=False)) for i in range(6)]
    if any(v.get("city", 1) for v in vs): [houseshape(i, False) for i in range(NH)]; any(v.get("shut", -1) > 0 for v in vs) or "shut" in things and [houseshape(i, True) for i in range(NH)]
    drop5([o for o in bpy.data.objects if o not in b0])
READY = []
def troy_make(d):
    ready()
    p = d["post"]; v = dict(p.get("v") or {}); tod = p.get("tod", "day"); AIR["night"] = {"fire": .75, "eve": .8, "dusk": 1., "night": 1.}.get(tod, 0.); AIR["night"] = v.get("lamps", AIR["night"]); hs = v.get("horse")
    v.get("city", 1) and city6(0., v.get("shut", -1.), v.get("gate", 0.), v.get("stalls", 1), v.get("people", 0), v.get("keep"))
    if hs: x, y, rz = hs[:3]; hm = horse(Matrix.Translation((x, y, hs[3] if len(hs) > 3 else float(gz5(x, y)))) @ Matrix.Rotation(math.radians(rz), 4, "Z"), v.get("door", 0.))
    v.get("land", 1) and landmesh(bool(v.get("city", 1))); v.get("trees", 1) and (groves6(), plain6()); cl = [tuple(c) for c in v.get("clear", ())]
    for m in v.get("grass", ()): x, y, r, dx, dy, h = m; meadow(x, y, r, look=(dx, dy) if dx or dy else None, half=h, clear=cl, n=v.get("ng", 26000)); poppies(x, y, r * .7, 1500, look=(dx, dy) if dx or dy else None, clear=cl); rocks6(x + dx * .3, y + dy * .3)
    v.get("mount", 1) and mountains6(); v.get("hills", 1) and hills(0.)
    for q in v.get("ships", ()): i, x, y, rz, sail = q; copy(shape(f"ship6h_{i}_{sail}", lambda i=i, sail=sail: ship6(i, sail=sail, oars=sail < 1)), (x, y, -1.), rz, 1., "ship6")
    v.get("fleet") and fleet6(**{k: tuple(e) if isinstance(e, list) else e for k, e in v["fleet"].items()})
    v.get("city", 1) and nightfires(tod)
    sk.sky5(tod); v.get("extra") and EXTRA[v["extra"]](v, d)
def x_beach(v, d):   # the beach of the thousand threads
    beach6(free=[tuple(q) for q in v.get("free", ((0, -286, 30), (-30, -286, 14), (30, -286, 14)))]); L_ = prop("wooden_ladder", 6.2)[0]
    for x, y, rz in v.get("ladders", ()): o = copy(L_, (x, y, float(gz5(x, y))), rz, 1., "ladder"); o.matrix_world = o.matrix_world @ Matrix.Rotation(math.radians(-24), 4, "X")
    crates = prop("wooden_crate_01", .7)[:1] + prop("wooden_barrels_01", 1.)[:2] + prop("wicker_basket_01", .5)[:1]; rg = rgf(4); [copy(crates[i % len(crates)], (x + rg.normal(0, 2.4), y + rg.normal(0, 1.6), float(gz5(x, y)) - .03), rg.uniform(0, 360), rg.uniform(.9, 1.3), "camp") for i in range(26) for x, y in (((-26, -268), (34, -270))[i % 2],)]
EXTRA = dict(beach=x_beach)
def folk5(p, t, C):   # the main people, with real faces. each: id, pose, x, y, z (None: on the ground), rz, o(ptions)
    FOLKHEAD.clear()
    for id, ps, x, y, z, rz, o in p.get("folk", []):
        z = BODY[0].z(x, y, o["on"]) - .03 if o.get("on") else float(gz5(x, y)) if z is None else z
        os.environ.get("ZLOG") and print("ZLOG", id, x, y, round(z, 2), flush=True)
        if o.get("stone"): stoneman(id, ps, x, y, z, rz); FOLKHEAD[id] = Vector((x, y, z + 1.6)); continue
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(o.get("s", 1.), 4); HK[0] = hairs(id, x, y, z + 1.6); b = fig6(id, M, {**POSES.get(ps[0], lambda k: {})(ps[1] if len(ps) > 1 else 0.), **{k: hv(e) for k, e in (o.get("pose") or {}).items()}}, o.get("face") or {}, t, tuple(o.get("look", (0., 0.))), **(o.get("more") or {})); o.get("fish") and fishon(b, M, t); FOLKHEAD[id] = M @ b.hd.translation if hasattr(b.hd, "translation") else M.translation + Vector((0, 0, 1.6))
def hairs(id, x, y, z):   # how big is this head in the whole shot, at the nearest moment (points of a full HD picture)?
    try:
        sh_ = mn.NOWSHOT[0]; T = sorted(mn.TAB[sh_], key=lambda e: e[0]); q = mn.fm.frame(min(range(len(mn.fm.ts)), key=lambda i: abs(mn.fm.ts[i] - T[0][0]))); f = next((f for f in q["post"].get("folk", ()) if f[0] == id), None) if q["shot"] == sh_ else None
        if f: x, y = f[2], f[3]
        px = 0.
        for t, m, fov in T[::max(1, len(T) // 8)] + T[-1:]:
            c = Vector((m[12], -m[14], m[13])) * K; px = max(px, .26 / max(.3, (c - Vector((x, y, z))).length) / math.tan(math.radians(fov) / 2) * 540)
        return 1 if px > 230 else 2 if px > 95 else 4
    except Exception as e: print("hairs", id, repr(e)[:80], flush=True); return 1
FOLKHEAD = {}
hv = lambda e: {k: tuple(q) if isinstance(q, list) else q for k, q in e.items()} if isinstance(e, dict) else tuple(e) if isinstance(e, list) else e
def m_greeneye():   # light in the middle, deep green at the rim, fine lines like in a real iris
    def f():
        n = N("greeneye"); x, y, z = n.xyz(n.obj()); r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", z, z))); ln = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", n.math("ARCTAN2", z, x), 9.), Y=n.math("MULTIPLY", r, .8), Z=0.).outputs[0], Scale=1., Detail=3.).outputs[0]
        k = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", ln, .5), .5)); c = n.mix(n.rng(k, .15, .60), lin("#8dff4a"), lin("#0fc25c")); c = n.mix(n.rng(k, .55, .98), c, lin("#03341a")); return n.end(n("Emission", Color=c, Strength=1.25))
    return once("greeneye5", f)
def greeneyes():   # her two eyes, seen in a mirror: green light, a small line for the pupil, a dark lid. The mirror itself must not show them a second time
    g = m_greeneye(); dk = plain_("#04140a", .1); ln = plain_("#0c1712", .6)
    for s_ in (-1, 1):
        a = ball("ge", (0, 0, 0), 1., g, 32); a.matrix_world = Matrix.Translation((s_ * .125, 0, 0)) @ Matrix.Rotation(s_ * -.16, 4, "Y") @ Matrix.Diagonal((.088, .008, .040, 1)); b = ball("gp", (0, 0, 0), 1., dk, 14); b.matrix_world = Matrix.Translation((s_ * .125, -.006, 0)) @ Matrix.Diagonal((.011, .008, .036, 1)); q_ = np.linspace(.02, math.pi - .02, 22)
        tube([(s_ * .125 + .100 * math.cos(q), -.005, s_ * .16 * .100 * math.cos(q) + .046 * math.sin(q)) for q in q_], [.005 + .010 * math.sin(q) for q in q_], ln, 8, "lid"); tube([(s_ * .125 + .096 * math.cos(q), -.004, s_ * .16 * .096 * math.cos(q) - .042 * math.sin(q)) for q in q_], [.003 + .003 * math.sin(q) for q in q_], ln, 8, "lid")
def eyeplace(col):   # the middle of the mirror in front of this soldier
    if col.name not in EYEAT:
        q = next(o for o in col.objects if o.type == "MESH" and any(m and m.name.startswith("mirror5") for m in [*o.data.materials, *[x.material for x in o.material_slots]])); P = [q.matrix_basis @ Vector(c) for c in q.bound_box]; a, b = [Vector(f(p[i] for p in P) for i in range(3)) for f in (min, max)]; EYEAT[col.name] = Vector(((a.x + b.x) / 2, a.y - .012, (a.z + b.z) / 2 + .06))
    return EYEAT[col.name]
EYEAT = {}
def m_stoneman(): return once("stoneman", lambda: (lambda n: (lambda a, b: n.end(n("BsdfPrincipled", Base_Color=n.mix(a, lin("#77776f"), lin("#b4b1a6")), Roughness=.9, Normal=n("Bump", Strength=.6, Distance=.006, Height=b))))(n("TexNoise", Vector=n.scale(n.obj(), 6.), Scale=1., Detail=8.).outputs[0], n("TexNoise", Vector=n.scale(n.obj(), 60.), Scale=1., Detail=8.).outputs[0]))(N("stoneman")))
def stoneman(id, ps, x, y, z, rz):   # one of the people as a gray statue
    col = stamp6(id, POSES[ps[0]](ps[1] if len(ps) > 1 else 0.), f"{ps[0]}_st"); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z")
    for o in col.objects:
        q = bpy.data.objects.new("stoneman", o.data.copy()); bpy.context.scene.collection.objects.link(q); q.matrix_world = M @ o.matrix_basis; q.data.materials.clear(); q.data.materials.append(m_stoneman()); [setattr(s_, "link", "OBJECT") or setattr(s_, "material", m_stoneman()) for s_ in q.material_slots]
def fishon(b, M, t):
    from cast5 import fish; H = M @ b.hd if hasattr(b.hd, "translation") else M @ Matrix.Translation((0, 0, 1.7)); fish(Matrix.Translation(H.translation + Vector((0, 0, .34))) @ Matrix.Rotation(M.to_euler().z + .5 + .2 * math.sin(t * 9), 4, "Z") @ Matrix.Scale(.30, 4), t)
FLY = dict(hl=hand(.52, -.1, 1.22, (.8, -.2, .6), (0, -1, 0), .1), hr=hand(-.50, .05, 1.28, (-.8, 0, .6), (0, -1, 0), .1), fl=(.22, -.10, .10), fr=(-.20, .16, .16), nod=-12); LAUGH = dict(lean=-14, nod=-22, hl=hand(.06, -.20, .84, (-.8, -.3, 0), (0, 1, 0), .4), hr=hand(-.06, -.20, .80, (.8, -.3, 0), (0, 1, 0), .4)); ORDER = dict(hr=dict(hand(-.26, -.44, 1.10, (-.15, -1, .15), (0, 0, -1), .9), point=1), hl=hand(.20, -.05, .74, (-.5, .2, -.6), (-1, 0, 0), .7), lean=4, twist=8); ARMSUP = dict(hl=hand(.30, -.04, 1.40, (.2, 0, 1), (0, -1, 0), .15), hr=hand(-.30, -.04, 1.40, (-.2, 0, 1), (0, -1, 0), .15), nod=-10); CALM = dict(hl=hand(.05, -.17, .72, (-.8, -.2, -.3), (0, 1, 0), .4), hr=hand(-.05, -.18, .74, (.8, -.2, -.3), (0, 1, 0), .4))
SHIELDY = dict(hl=hand(.12, -.26, .94, (-.9, -.2, .2), (0, 1, 0), .8), hr=hand(-.10, -.25, .90, (.9, -.2, .2), (0, 1, 0), .8))
HEART = dict(hl=hand(.02, -.17, 1.0, (-.8, .1, .3), (0, 1, 0), .25), hr=hand(-.30, -.20, .92, (-.6, -.6, .2), (0, .2, 1), .2), nod=6, tilt=8); WIDE = dict(hl=hand(.44, -.20, 1.02, (.8, -.5, .3), (0, -.4, 1), .15), hr=hand(-.44, -.20, 1.02, (-.8, -.5, .3), (0, -.4, 1), .15), nod=-6, lean=-3)
def polish5(k): a = TAU * k; return dict(hl=hand(.13, -.24, .92, (-.9, -.2, .2), (0, 1, 0), .8), hr=hand(-.03 + .06 * math.cos(a), -.27, .97 + .06 * math.sin(a), (.5, -.2, .7), (0, -1, 0), .15), nod=20)
WAVE = dict(hr=hand(-.30, -.10, 1.42, (-.15, -.1, 1), (0, -1, 0), .08), hl=hand(.22, -.05, .70, (0, -.3, -1), (-1, 0, 0), .4), nod=-6, lean=-2); SHOUT = dict(hl=hand(.10, -.17, 1.12, (-.6, -.2, .7), (-.3, .6, .4), .3), hr=dict(hand(-.34, -.34, 1.20, (-.4, -.8, .4), (0, 0, -1), .9), point=1), nod=-14, lean=-4)
SCARE = dict(hl=hand(.10, -.22, 1.24, (-.4, -.1, 1), (0, 1, 0), .15), hr=hand(-.10, -.22, 1.24, (.4, -.1, 1), (0, 1, 0), .15), nod=8, lean=-4)
MIRR = dict(hl=hand(.17, -.34, 1.12, (-.85, -.2, .3), (0, -1, 0), .8), hr=hand(-.14, -.33, 1.08, (.85, -.2, .3), (0, -1, 0), .8), sup=12); BOWP = dict(lean=38, nod=22, hl=hand(.12, -.42, .46, (0, -.3, -1), (-1, 0, 0), .5), hr=hand(-.12, -.42, .46, (0, -.3, -1), (1, 0, 0), .5))
KNOCK = dict(hr=hand(-.22, -.42, 1.42, (.0, -.5, .8), (0, -1, 0), .95), hl=hand(.20, -.05, .74, (-.5, .2, -.6), (-1, 0, 0), .7), lean=6, nod=-8)
POSES = dict(knock=lambda k: KNOCK, mirror=lambda k: MIRR, bow=lambda k: BOWP, scared=lambda k: SCARE, wave=lambda k: WAVE, shout=lambda k: SHOUT, heart=lambda k: HEART, wide=lambda k: WIDE, polish=polish5, fly=lambda k: FLY, laugh=lambda k: LAUGH, order=lambda k: ORDER, armsup=lambda k: ARMSUP, calm=lambda k: CALM, shield=lambda k: SHIELDY, stand=lambda k: {}, walk=walk5, run=run5, talk=lambda k: TALKP, carry=lambda k: CARRY, point=lambda k: POINTP, up=lambda k: LOOKUP, sit=lambda k: SITTING)
[CROWDP.setdefault(k_, f_) for k_, f_ in POSES.items()]   # the crowd can do all of this too
# ---------- things that touch the giant: people on his chest, threads over his body
from mathutils.bvhtree import BVHTree
class Body:   # his skin and clothes of this moment, to stand on
    def __init__(s, objs):
        dg = bpy.context.evaluated_depsgraph_get(); V, F, n = [], [], 0
        for o in objs:
            if o.type != "MESH" or o.hide_render: continue
            e = o.evaluated_get(dg); me = e.to_mesh(); k = len(me.vertices)
            if k: v = np.empty(k * 3, np.float32); me.vertices.foreach_get("co", v); m = np.array(e.matrix_world); V.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]); me.calc_loop_triangles(); f = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", f); F.append(f.reshape(-1, 3) + n); n += k
            e.to_mesh_clear()
        s.V = np.concatenate(V) if V else np.zeros((0, 3)); s.t = BVHTree.FromPolygons(s.V.tolist(), np.concatenate(F).tolist()) if V else None
    def z(s, x, y, hi=400., lo=None): h = s.t.ray_cast(Vector((x, y, hi)), Vector((0, 0, -1))) if s.t else (None,); return max(float(gz5(x, y)), h[0].z) if h[0] is not None else float(gz5(x, y))
    def near(s, q): h = s.t.find_nearest(Vector(q)); return h[0], h[1]
BODY = [None]
def threads(q, t, d, C):   # q: dict(a: [x, y] and b: [x, y] the line of his body, w: half width where the pegs stand, n: how many, up: 0 tied .. 1 broken)
    from ships5 import hullpt; B_ = BODY[0]; rg = rgf(q.get("seed", 3)); a, b = np.array(q["a"], float), np.array(q["b"], float); u = (b - a) / np.linalg.norm(b - a); v = np.array((-u[1], u[0])); L = np.linalg.norm(b - a); rope = rope5(); peg = shape("peg6", lambda: (tube([(0, 0, -.5), (.02, 0, .55)], [.075, .06], wood5("#8a6238"), 10, "peg"), tube([(0, .0, .30), (.10, .02, .33)], .03, wood5("#8a6238"), 8, "peg")))
    for i in range(q["n"]):
        s = (i + .5 + rg.uniform(-.3, .3)) / q["n"] * L; ds = rg.uniform(-1.6, 1.6); W = q["w"] * rg.uniform(.9, 1.15); P = []
        for e in np.linspace(-1, 1, 61): c = a + u * (s + ds * e) + v * W * e; P.append((e * W, B_.z(*c) + .05, *c))
        P = np.array(P); hull = []   # the thread is tight: only the highest points hold it
        for p_ in P:
            while len(hull) > 1 and (hull[-1][0] - hull[-2][0]) * (p_[1] - hull[-2][1]) - (hull[-1][1] - hull[-2][1]) * (p_[0] - hull[-2][0]) >= 0: hull.pop()
            hull.append(p_)
        X = P[:, 0]; Z = np.interp(X, [h[0] for h in hull], [h[1] for h in hull]); pts = [(c[2], c[3], z) for c, z in zip(P, Z)]; k = q.get("up", 0.)
        if k > 0:   # broken: both halves fly up and fall
            m = rg.integers(20, 40)
            for part in (pts[:m], pts[m:][::-1]): n = len(part); tube([(x + math.sin(j * .5 + i) * .4 * k * j / n, y + math.cos(j * .4 + i) * .4 * k * j / n, z + (6. * k - 9 * k * k) * (j / n) ** 1.5 * rg.uniform(.6, 1.2)) for j, (x, y, z) in enumerate(part)], q.get("r", .035), rope, 5, "thread")
        else: tube(pts, q.get("r", .035), rope, 5, "thread")
        for e in (0, -1): copy(peg, (pts[e][0], pts[e][1], float(gz5(pts[e][0], pts[e][1]))), rg.uniform(0, 360), 1., "peg")
def troy_move(p, t, d, C, hd):
    tod = p.get("tod", "day"); p["ev"] = p.get("ev", 0.) + sk.SKY5[tod][12]; q = dict(p.get("sea") or {}); BODY[0] = Body([o for o in d.get("wex") or () if not any(m.material and any(k in m.material.name for k in ("silk", "c0141f")) for m in o.material_slots)]) if (any(len(q) < 9 for q in p.get("army", ())) or p.get("m_threads") or any(q[6].get("on") for q in p.get("folk", ()))) else None
    if q: at = C.translation; f = -Vector(C.col[2][:3]); sea6(t, tuple(at), (f.x, f.y), beach=q.get("beach", True), rings=[tuple(r) for r in q.get("rings", ())], ways=[tuple(r) for r in q.get("ways", ())])
    flour(p.get("flour", 0.)); folk5(p, t, C)
    if os.environ.get("ZLOG") and BODY[0]: print("ZLOG body", [(x_, [round(BODY[0].z(x_, y_, 60), 1) for y_ in (-283, -280, -277, -274, -271)]) for x_ in range(-30, 40, 3)], flush=True)
    for id, ps, k, g, x, y, rz, hi, *r in p.get("army", ()):   # hi: he stands on what is under this height; or r = (z, tilt, roll): he flies
        o = who6(soldier(id, ps, k, g), x, y, z=r[0] if r else BODY[0].z(x, y, hi) - .03, rz=rz)
        if len(r) > 1: o.matrix_world = o.matrix_world @ Matrix.Translation((0, 0, .9)) @ Matrix.Rotation(math.radians(r[1]), 4, "X") @ Matrix.Rotation(math.radians(r[2] if len(r) > 2 else 0), 4, "Y") @ Matrix.Translation((0, 0, -.9))
        if g == "mirror" and p.get("greens"): e_ = copy(shape("geyes5", greeneyes), (0, 0, 0), 0, 1., "geyes"); e_.visible_glossy = False; e_.matrix_world = o.matrix_world @ Matrix.Translation(eyeplace(soldier(id, ps, k, g)))
    for x, y, z, rz in p.get("shields", ()): copy(shape("shieldlie", lambda: shield(Matrix.Translation((0, 0, .06)) @ Matrix.Rotation(math.radians(90), 4, "X"), True, .42)), (x, y, z), rz * 7., 1., "shieldlie")
    p.get("crowd") and crowd6([tuple(c[:4]) for c in p["crowd"]], p.get("crowdpose"), t); sway6(t)
    for i, k, pz, _, gt, *r in p.get("hillsup", ()):   # the seven: number, how far up, places of the hands, time, height, look, place
        H_, lk, at = (list(r) + [None] * 3)[:3]; giant(i, round(min(k, 1.) * 40) / 40, {a: tuple(b) for a, b in pz.items()} if pz else None, H_, gt, look=tuple(lk) if lk else None, at=tuple(at) if at else None, rz=0. if at and at[1] < -100 else None, trees=not at)
    if dict(p.get("v") or {}).get("city", 1): p["m_shut"] = p.get("m_shut") or [["k", float(dict(p.get("v") or {}).get("shut", -1.))]]; p["m_tower"] = p.get("m_tower") or [["lean", 7.]]; p["m_mills"] = p.get("m_mills") or [["speed", .35]]
    for k in MOVE:
        if p.get("m_" + k): MOVE[k]({**dict(p["m_" + k])}, t, d, C)
    p.get("cows") and cows(p["cows"], t); p.get("puffs") and puff7(p["puffs"], t, tod)
    s = p.get("star", "wexby"); c_ = bpy.context.scene.camera.data
    if s in FOLKHEAD and s != "wexby": q_ = FOLKHEAD[s] - C.translation; c_.dof.use_dof = True; c_.dof.focus_object = None; c_.dof.focus_distance = max(.3, (C.to_quaternion() @ Vector((0, 0, -1))).dot(q_)); c_.dof.aperture_fstop = p.get("f") or 2.8
    beauty(C, FOLKHEAD.get(s, hd) if s != "wexby" else hd, p, tod, only=d.get("wex") if s == "wexby" else None); sk.air5(Matrix.Translation(C.translation) @ C.to_quaternion().to_matrix().to_4x4(), tod, p.get("haze", 1.))
def boat7(q, t, d, C):   # his own small boat, blue, with his name. s: metres long
    M = hmat(q); L = q.get("L", 74.)
    def make():
        ks = 25. / 6.; hull6(25., 25. * .17, 25. * .15, PAINT[0], 260, 100, 9, seed=4); w_ = wood5("#7d5532"); H_ = lambda u, v, s_=1: A(hullpt(u, v, 25., 25. * .17, 25. * .15)) * (s_, 1, 1)
        for s_ in (-1, 1): tube([tuple(H_(u, 1., s_)) for u in np.linspace(0, 1, 60)], .22, w_, 12, "rail"); tube(cv([H_(.5, .8, s_) + (s_ * .5, 0, .6), H_(.62, .8, s_) + (s_ * 3.0, 0, -1.2), H_(.7, .8, s_) + (s_ * 5.6, 0, -3.6)], 14), .14, w_, 10, "oar")
        k = Kit(Matrix()); [k.box((-25. * .15, 12.5 - 25. * u - .7, 25. * .10), (25. * .15, 12.5 - 25. * u + .7, 25. * .112), w_) for u in (.30, .62)]; k.end(.05); from world import letters
        for s_ in (-1, 1): p = H_(.55, .80, s_); letters("WEXBY", (float(p[0]) + s_ * .16, float(p[1]), float(p[2])), 2.3, .06, plain_("#fbf3e0", .4), s_ * 90)
    use("boat7", make, M @ Matrix.Scale(L / 25., 4))
def medium7(q, t, d, C):   # the ship of the giants: as big as he is, with its name
    M = hmat(q); Z = 3.1
    def make():
        M_ = Matrix.Scale(Z, 4); o = copy(shape("ship6m_big", lambda: ship6(4, sail=1.)), (0, 0, 0), 0, 1., "medium"); o.matrix_world = M_; from world import letters
        for s_ in (-1, 1): p = A(hullpt(.50, .84, 25., 25. * .17, 25. * .15)) * (s_ * Z, Z, Z); letters("MEDIUM", (float(p[0]) + s_ * .45, float(p[1]), float(p[2])), 3.4, .12, plain_("#fbf3e0", .4), s_ * 90)
    use("medium7", make, M)
def ships7(q, t, d, C):   # ships that move: [number, x, y, turned, sail 0..1, pitch, roll, z, sailors, size]
    for i, x, y, rz, sail, pi, ro, z, cr, s in q["L"]:
        zz = -1. + .6 * float(height6(t, x, y)) if z is None else z; M = Matrix.Translation((x, y, zz)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(pi), 4, "X") @ Matrix.Rotation(math.radians(ro), 4, "Y") @ Matrix.Scale(s, 4); o = copy(shape(f"ship6m_{i % 6}_{sail}", lambda i=i, sail=sail: ship6(i % 6, sail=sail)), (0, 0, 0), 0, 1., "ship7"); o.matrix_world = M; cr and crew6(M, i, cr)
def lines7(q, t, d, C):   # tight or loose ropes: [x y z], [x y z], how much it hangs, thick
    for a, b, sag, r in q["L"]: a, b = A(a), A(b); tube([tuple(a + (b - a) * u - A((0, 0, 1)) * sag * 4 * u * (1 - u) + A((0, 0, 1)) * .05 * math.sin(u * 40 + t * 30) * (sag < .5)) for u in np.linspace(0, 1, 40)], r, rope5(), 6, "line")
MOVE = dict(lamp=lamp7, seat=seat7, pocket=pocket7, medium=medium7, fire=fire7, shut=lambda q, t, d, C: shutnow(q.get('k', 0.)), threads=threads, ships=ships7, lines=lines7, boat=boat7, gate=lambda q, t, d, C: gatedoors(q.get("k", 0.)), horse=horse7, cloth=cloth7, table=tables, fingers=fingers7, drops=drops7, mills=lambda q, t, d, C: mills(q.get("t", t), q.get("speed", .35)), tower=lambda q, t, d, C: tower(q.get("lean", 6.), q.get("az", 218.), q.get("drop", 0.)))
MOVE["pic"] = lambda *a: __import__("pic5").pic(*a)   # only the picture on YouTube
def soldier(id, ps, k, gear): return stamp6(id, {**POSES[ps](k), "gear": gear}, f"{ps}{round(k, 2)}{gear}")
PLACES = {"troy": dict(make=troy_make, move=troy_move, look="High Contrast", ev=0.)}
