"""The place of the YouTube picture of film 4 ("pic"): the pyramid seen over its corner, a real sky with clouds, obelisks and palms, his stone with burning signs, flying pieces, sparks of golden sand, light for everybody. The film itself does not use it."""
from giza import *; import giza, around as ar, snake as sn, places4 as p4; from far import cards, blob; from stage import fog; from mathutils import Euler
PX, PZ = 104., 222.   # where the pyramid stands
def turned(f, at, rz, s=1.):   # builds something and turns all of it round a point
    b = set(bpy.data.objects); f(); M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(at))
    for o in set(bpy.data.objects) - b: o.matrix_world = M @ o.matrix_world
def make(d):
    land(); turned(lambda: pyramid(1., at=(PX, PZ), seed=3), (PX, PZ, 0), 36); turned(lambda: pyramid(1., at=(-330, 560), n=60, bl=5., seed=5), (-330, 560, 0), 50, .8); ar.cliffs()
    for x, y, r, s in ((-15, 5, 8, 1.), (27, 0, -10, 1.), (-46, 46, 20, 1.), (62, 30, 0, 1.)): copy(shape("obelisk", ar.obelisk), (x, y, float(dune(x, y)) - .1), r, s)
    rg = np.random.default_rng(4)
    for i, (x, y) in enumerate(((-9, -14), (-21, -20), (-6, 6), (19, -18), (23, -8), (12, 12), (33, 4), (-34, 0), (-26, 14), (40, -16))): copy(shape(f"palm{i % 3}", lambda i=i: palm(i % 3)), (x, y, float(dune(x, y)) - .1), i * 77, .8 + .12 * (i % 3), "palm")
    for i in range(90): x, y = rg.uniform(-30, 34), rg.uniform(-52, 24); put(("rock_07", "boulder_01", "moon_rock_03")[i % 3], (x, y, float(dune(x, y)) - .1), rg.uniform(0, 360), rg.uniform(.15, .9))
def block(at, h, rz, glow=.55):   # his stone: broken edges, on every side big signs that burn
    x, y, z = at; bricks([at], [(h, h, h)], [LIME * .60 + WARM * .40], m_block("sandstone_cracks", .55, 1.3), rz, "stone", h * .05); R = Matrix.Translation(at) @ Matrix.Rotation(math.radians(rz), 4, "Z"); e = .82 * h; q = h * 1.004
    for k, f in enumerate((lambda a, b: (a, -q, b), lambda a, b: (a, b, -q), lambda a, b: (q, a, b), lambda a, b: (-q, -a, b))): P4 = [tuple(R @ Vector(f(a, b))) for a, b in ((-e, -e), (e, -e), (e, e), (-e, e))]; panel(P4 if k != 1 else P4[::-1], m_sign(glyphs(2, 2, 70 + k, cols=3, px=1024), glow), "signs")
def m_sign(path, glow):   # dark worn stone with signs of old gold that are still hot inside
    n = N("sign4"); i = n("TexImage", {"image": img(path, True)}, Vector=n("UVMap", {"uv_map": "u"}).outputs[0]).outputs[0]; p = n.pos(); a = n("TexNoise", Vector=n.scale(p, 7.), Scale=1., Detail=9., Roughness=.7).outputs[0]; t_ = n.tex(ph("sandstone_cracks"), p, .8); i = n.math("MULTIPLY", i, n.rng(a, .30, .40)); st = n.mix(.6, lin("#4a3527"), t_, "OVERLAY"); st = n.mix(n.rng(a, .55, .75), st, lin("#8d6f4c"))
    return n.end(n("BsdfPrincipled", Base_Color=n.mix(i, st, (1., .56, .10, 1)), Metallic=n.math("MULTIPLY", i, .55), Roughness=n.mix(i, (.85, .85, .85, 1), (.30, .30, .30, 1)), Emission_Color=(1., .36, .03, 1), Emission_Strength=n.math("MULTIPLY", i, glow), Normal=n("Bump", Strength=1., Distance=-.03, Height=i, Normal=n("Bump", Strength=.8, Distance=.03, Height=a))))
def flying(view, L, seed=2):   # pieces of stone in the air. L: [x, y, metres, size]
    rg = np.random.default_rng(seed)
    for i, (x, y, z, s) in enumerate(L):
        b = put(("rock_07", "boulder_01", "moon_rock_03")[i % 3], (0, 0, 0)); bpy.context.view_layer.update(); V_ = A([tuple(o.matrix_world @ Vector(c)) for o in b for c in o.bound_box]); lo, hi = V_.min(0), V_.max(0); k = 2 * s / float((hi - lo).max())
        M = Matrix.Translation(view(x, y, z)) @ Euler(tuple(rg.uniform(0, 6, 3))).to_matrix().to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-Vector((lo + hi) / 2))
        for o in b: o.matrix_world = M @ o.matrix_world
def move(p, t, d, C, hd):
    q = p["pic"][0]; F0 = C.translation; fw = -Vector(C.col[2][:3]); rt = Vector(C.col[0][:3]); up = Vector(C.col[1][:3]); T = math.tan(math.radians(d["cam"]["fov"]) / 2); view = lambda x, y, z: F0 + (fw + rt * x * T * 16 / 9 + up * y * T) * z
    world("kloofendal_48d_partly_cloudy_puresky", rot=q.get("rot", 0.), light=.34, show=.62, res="4k", sat=1.25, tint=(.50, .86, 1.20, 1)); sun((.84, .30, -.45), 7.2, (1, .66, .32), .5); fog(C, [(150, .02), (500, .04), (900, .16)], (1., .74, .46))
    a = Vector((PX, PZ, PH + 2)); D = (a - F0).length; cards("halo", blob(2.2), [(F0 + (a - F0) * 1.35, rt * 120, up * 120, (1., .72, .34)), (F0 + (a - F0) * .97, rt * 26, up * 26, (1., .86, .55))], q.get("halo", .16))   # the golden point shines
    cards("halo2", blob(3.), [(F0 + (a - F0) * .965, rt * 95, up * 1.6, (1., .80, .48)), (F0 + (a - F0) * .964, rt * 1.6, up * 60, (1., .80, .48))], .6)
    block(tuple(q["stone"][:3]), *q["stone"][3:5]); flying(view, q.get("pieces", []))
    rg = np.random.default_rng(8); n = 420; z = rg.uniform(1.4, 9, n); P = A([tuple(view(rg.uniform(-1.05, 1.05), rg.uniform(-1, .95), k)) for k in z]); sn.dots(P, z * .0011 * rg.uniform(.5, 2.4, n), m_glow("#ffb84a", 9.), 1.8, "sparks")
    for at, to, size, col, W in q.get("lights", []): area("piclight", view(*at), view(*to), size, tuple(col), W)
    ey = N("eye6"); x, y, z = ey.xyz(ey.obj()); r = ey.math("SQRT", ey.math("ADD", ey.math("MULTIPLY", x, x), ey.math("MULTIPLY", z, z))); w = ey.math("ADD", ey.math("ABSOLUTE", x), ey.math("MULTIPLY", ey.math("MULTIPLY", z, z), .22)); g = ey("TexNoise", Vector=ey("CombineXYZ", X=ey.math("MULTIPLY", ey.math("ARCTAN2", x, z), 6.), Y=ey.math("MULTIPLY", r, 1.2)), Scale=2.2, Detail=7., Roughness=.7).outputs[0]
    c = ey.mix(ey.rng(r, .15, .85), (1., .27, .004, 1), (.55, .02, .0, 1)); c = ey.mix(ey.math("MULTIPLY", ey.rng(g, .45, .65), .55), c, (.35, .02, .0, 1)); k = ey.rng(w, .10, .15); eye = ey.end(ey("BsdfPrincipled", Base_Color=(.01, .004, .002, 1), Roughness=.06, Coat_Weight=.4, Emission_Color=c, Emission_Strength=ey.math("MULTIPLY", k, 1.0)))   # burning eyes, also in bright sun
    p4.things(p, t, C); [(o.data.materials.clear(), o.data.materials.append(m)) for n_, m in (("yeye", eye), ("ymaw", m_glow("#8a0f06", .35))) for o in bpy.data.objects if o.name.startswith(n_)]; [setattr(o.data, "energy", o.data.energy * k) for n_, k in (("snkey", .24), ("snrim", 1.3)) for o in bpy.data.objects if o.name.startswith(n_)]; p4.beauty(C, hd, p, (1., .92, .80), (1., .66, .30), .40)
