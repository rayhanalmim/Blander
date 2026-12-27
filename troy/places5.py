"""Film 5 for shadow/film.py (FILM_PLACES=places5): one world, one sky for every hour, tiny people and a giant.
The shots are written in Wexby units; in Blender 1 unit is one metre and Wexby is K times bigger (50 m tall)."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ships6 import *
import bl, world as wd, stage as st, people as pp, sky5 as sk
import __main__ as mn
K = 28.57; UPK = Matrix.Diagonal((K, K, K, 1)) @ bl.UP
for m_ in (bl, wd, st, mn): m_.UP = UPK
_cam = bl.camera
def camera(d, W, H, f=None, focus=None):   # the eye itself is not big, only its way is
    o = _cam(d, W, H, f, focus); l, q, _ = o.matrix_world.decompose(); o.matrix_world = Matrix.Translation(l) @ q.to_matrix().to_4x4(); o.data.clip_start = .02; return o
mn.camera = st.camera = camera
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
    tp = n("CombineXYZ", X=val("tx", 0.), Y=val("ty", 0.), Z=val("tz", -1e4)).outputs[0]; dt = n("VectorMath", {"operation": "DISTANCE"}, i0=p, i1=tp).outputs[1]; k2 = n.rng(n.math("SUBTRACT", n.math("ADD", val("tr", 0.), n.math("MULTIPLY", n.math("SUBTRACT", b, .5), .8)), dt), -.03, .10); k = n.math("MAXIMUM", k1, k2, clamp=True); k = n.math("MULTIPLY", k, n.math("SUBTRACT", 1., val("free", 0.)))
    vv = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n("VectorMath", {"operation": "ADD"}, i0=n.scale(p, .16), i1=n.scale(n("TexNoise", Vector=n.scale(p, .5), Scale=1., Detail=6.).outputs[1], .8)).outputs[0], Scale=1.).outputs[0]; cr = n.rng(vv, .022, .004); sc = n.mix(a, lin("#6f706e"), lin("#a9a69d")); sc = n.mix(n.math("MULTIPLY", b, .6), sc, lin("#c9c4b6")); sc = n.mix(n.math("MULTIPLY", c, .5), sc, n.scale(sc, .55)); sc = n.mix(cr, sc, lin("#2e2c29")); mo = n.math("MULTIPLY", n.rng(n.math("ADD", n.math("MULTIPLY", nz, .4), a), .72, .88), .5); sc = n.mix(mo, sc, lin("#5d6a38"))
    h = n.math("ADD", n.math("ADD", n.math("MULTIPLY", b, .9), n.math("MULTIPLY", c, .22)), n.math("MULTIPLY", cr, -.5)); sb = n("BsdfPrincipled", Base_Color=sc, Roughness=.9, Normal=n("Bump", Strength=.8, Distance=.30, Height=h)); s2 = n("MixShader", i0=k, i1=s1, i2=sb); gl = n("Emission", Color=lin("#59ff9a"), Strength=n.math("MULTIPLY", edge, val("glow", 0.))); n.set(out.inputs["Surface"], n("AddShader", i0=s2, i1=gl))
def fx5(p, tie=()):   # sets his state: post.fx = {stone: level in metres, tip: [x, y, z, r], flour: 0..1, ash: 0..1, glow, tie: 0..1}
    f = p.get("fx") or {}; tp = f.get("tip") or (0, 0, -1e4, 0); FX.clear(); FX.update(stone=f.get("stone", -1e4), tx=tp[0], ty=tp[1], tz=tp[2], tr=tp[3], flour=f.get("flour", 0.), ash=f.get("ash", 0.), glow=f.get("glow", 0.), free=0.)
def apply_fx(objs, p):
    f = p.get("fx") or {}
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
def beauty(C, hd, p, tod, r=None):   # soft film light. r: how big the head is (metres)
    if hd is None or p.get("nokey"): return
    k = p.get("key", 1.); s = p.get("ks", -1); rt, fw, up = Vector(C.col[0][:3]).normalized(), -Vector(C.col[2][:3]).normalized(), Vector((0, 0, 1)); q = r or (K if p.get("star", "wexby") == "wexby" else 1.); kc, rc, kw, rw = {"night": ((.70, .82, 1.), (.55, .72, 1.), 26, 150), "dusk": ((1., .86, .72), (.55, .7, 1.), 36, 120), "fire": ((1., .80, .62), (1., .55, .28), 60, 200), "eve": ((1., .80, .62), (1., .55, .28), 60, 200)}.get(tod, ((1., .95, .88), (1., .92, .80), 40, 90)); area("key", hd + rt * 1.5 * s * q + up * .9 * q - fw * 1.8 * q, hd, 1.1 * q, p.get("keyc", kc), kw * k * q * q); area("rimk", hd - rt * 1.2 * s * q + up * .8 * q + fw * 1.5 * q, hd, .7 * q, p.get("rimc", rc), rw * k * p.get("rim", 1.) * q * q)
# ---------- the world
def troy_make(d):
    p = d["post"]; v = dict(p.get("v") or {}); tod = p.get("tod", "day"); AIR["night"] = {"fire": .75, "eve": .8, "dusk": 1., "night": 1.}.get(tod, 0.); AIR["night"] = v.get("lamps", AIR["night"]); hs = v.get("horse")
    v.get("city", 1) and city6(0., v.get("shut", -1.), v.get("gate", 0.), v.get("stalls", 1), v.get("people", 0), v.get("keep"))
    if hs: x, y, rz = hs[:3]; hm = horse(Matrix.Translation((x, y, hs[3] if len(hs) > 3 else float(gz5(x, y)))) @ Matrix.Rotation(math.radians(rz), 4, "Z"), v.get("door", 0.))
    v.get("land", 1) and landmesh(); v.get("trees", 1) and groves6(); cl = [tuple(c) for c in v.get("clear", ())]
    for m in v.get("grass", ()): x, y, r, dx, dy, h = m; meadow(x, y, r, look=(dx, dy) if dx or dy else None, half=h, clear=cl, n=v.get("ng", 26000)); poppies(x, y, r * .7, 1500, look=(dx, dy) if dx or dy else None, clear=cl); rocks6(x + dx * .3, y + dy * .3)
    v.get("mount", 1) and mountains6(); v.get("hills", 1) and hills(0.)
    for q in v.get("ships", ()): i, x, y, rz, sail = q; copy(shape(f"ship6h_{i}_{sail}", lambda i=i, sail=sail: ship6(i, sail=sail, oars=sail < 1)), (x, y, -1.), rz, 1., "ship6")
    v.get("fleet") and fleet6(**{k: tuple(e) if isinstance(e, list) else e for k, e in v["fleet"].items()})
    sk.sky5(tod); v.get("extra") and EXTRA[v["extra"]](v, d)
EXTRA = {}
def folk5(p, t, C):   # the main people, with real faces. each: id, pose, x, y, z (None: on the ground), rz, o(ptions)
    for id, ps, x, y, z, rz, o in p.get("folk", []):
        z = float(gz5(x, y)) if z is None else z; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(o.get("s", 1.), 4); b = fig6(id, M, {**POSES.get(ps[0], lambda k: {})(ps[1] if len(ps) > 1 else 0.), **{k: hv(e) for k, e in (o.get("pose") or {}).items()}}, o.get("face") or {}, t, tuple(o.get("look", (0., 0.))), **(o.get("more") or {})); FOLKHEAD[id] = M @ b.hd.translation if hasattr(b.hd, "translation") else M.translation + Vector((0, 0, 1.6))
FOLKHEAD = {}
hv = lambda e: {k: tuple(q) if isinstance(q, list) else q for k, q in e.items()} if isinstance(e, dict) else tuple(e) if isinstance(e, list) else e
POSES = dict(stand=lambda k: {}, walk=walk5, run=run5, talk=lambda k: TALKP, carry=lambda k: CARRY, point=lambda k: POINTP, up=lambda k: LOOKUP, sit=lambda k: SITTING)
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
    tod = p.get("tod", "day"); q = p.get("sea"); BODY[0] = Body(d.get("wex") or ()) if any(p.get(k) for k in ("army", "m_threads", "onbody")) else None
    if q: at = C.translation; f = -Vector(C.col[2][:3]); sea6(t, tuple(at), (f.x, f.y), beach=q.get("beach", True), rings=[tuple(r) for r in q.get("rings", ())], ways=[tuple(r) for r in q.get("ways", ())])
    folk5(p, t, C); [who6(stamp6(id, POSES[ps](k), f"{ps}{round(k, 2)}", None, **({"gear": g} if g else {})) if not g else soldier(id, ps, k, g), x, y, z=BODY[0].z(x, y, hi) - .03, rz=rz) for id, ps, k, g, x, y, rz, hi in p.get("army", ())]
    p.get("crowd") and crowd6([tuple(c[:4]) for c in p["crowd"]], p.get("crowdpose"))
    for h in p.get("hillsup", ()): giant(*h)
    for k in ("horse", "boat", "threads"): p.get("m_" + k) and MOVE[k](p["m_" + k], t, d, C)
    s = p.get("star", "wexby"); beauty(C, FOLKHEAD.get(s, hd) if s != "wexby" else hd, p, tod); sk.air5(Matrix.Translation(C.translation) @ C.to_quaternion().to_matrix().to_4x4(), tod, p.get("haze", 1.))
MOVE = dict(threads=threads)
def soldier(id, ps, k, gear): return stamp6(id, {**POSES[ps](k), "gear": gear}, f"{ps}{round(k, 2)}{gear}")
PLACES = {"troy": dict(make=troy_make, move=troy_move, look="High Contrast", ev=0.)}
