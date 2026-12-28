"""The living shadow on the YouTube picture of film 3: a giant of black smoke with Wexby's own hair, burning eyes and a grin, and two claws that come out of the wall. Everything is our own shape."""
from stage import *; import deep, lantern; from mathutils import Euler
def ink(): return once("ink6", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.0025, .002, .004, 1), Roughness=.62, Coat_Weight=.10, Coat_Roughness=.4, Normal=n("Bump", Strength=.55, Distance=.10, Height=n("TexNoise", Vector=n.scale(n.obj(), (1., 1., .30)), Scale=.55, Detail=9., Roughness=.65).outputs[0]).outputs[0])))(N("ink6")))
def body():   # in units of 1/10 metre, looks to -y
    L = [((0, 0, 78), (21, 20, 20.5))]
    L += [((0, 3, 54), (13, 10, 13)), ((0, 4, 38), (27, 13, 13)), ((-24, 4, 38), (14, 11, 11)), ((24, 4, 38), (14, 11, 11)), ((-38, 2, 30), (9, 9, 14)), ((38, 2, 30), (9, 9, 14)), ((0, 5, 14), (18, 11, 16)), ((0, 6, -8), (15, 10, 16))]
    def lock(a, b, c, r0, n=24):   # one pointed lock of hair
        a, b, c = (np.array(q, float) for q in (a, b, c))
        for i in range(n): u = i / (n - 1); L.append((tuple((1 - u) ** 2 * a + 2 * u * (1 - u) * b + u * u * c), r0 * (1.05 - .82 * u)))
    for q in (((-15, 0, 90), (-6, -4, 116), (26, -6, 112), 9), ((-8, -4, 94), (6, -8, 112), (34, -8, 102), 8), ((4, -4, 94), (18, -8, 104), (35, -6, 91), 7), ((-16, 4, 88), (-18, 2, 108), (4, 0, 122), 8), ((-19, 2, 84), (-30, 2, 96), (-26, 0, 110), 6), ((14, 4, 88), (24, 2, 90), (30, 0, 80), 6)): lock(*q)
    return L
def onface(P, r=(21.6, 20.8, 21.2)):   # from a flat drawing (x, z from the middle of the head) to the round face
    return [(x, -r[1] * math.sqrt(max(.02, 1 - (x / r[0]) ** 2 - (z / r[2]) ** 2)) - .9, 78 + z) for x, z in P]
def burn(name, P, M, k=1.):   # a burning hole: white hot in the middle, red at the edge
    c = np.mean(P, 0); R = [[(c + (np.array(p) - c) * s) for p in P] for s in (1., .72, .40)]; n_ = len(P); V_ = onface([tuple(q) for r in R for q in r] + [tuple(c)]); F = [f for j in range(2) for i in range(n_) for a, b in [(n_ * j + i, n_ * j + (i + 1) % n_)] for f in ((a, b, b + n_), (a, b + n_, a + n_))] + [(2 * n_ + i, 2 * n_ + (i + 1) % n_, 3 * n_) for i in range(n_)]
    o = mesh(name, V_, tri=F, mat=once(f"burn{k}", lambda: m_glow("#7fe6ff", 9. * k)), M=M, smooth=False); o.visible_shadow = False; return o
def make(p, C, t, tn, asp):   # places in the picture: x, y (-1 to 1) and metres from the camera
    q = p["king"][0]; F0 = C.translation; fw = -Vector(C.col[2][:3]); rt = Vector(C.col[0][:3]); up_ = Vector(C.col[1][:3]); view = lambda x, y, z: F0 + (fw + rt * x * tn * asp + up_ * y * tn) * z
    s = q["s"]; R = Matrix.Rotation(q.get("rz", .12), 4, "Z") @ Matrix.Rotation(q.get("rx", .16), 4, "X") @ Matrix.Rotation(q.get("ry", 0.), 4, "Y") @ Matrix.Scale(s, 4); M = Matrix.Translation(view(*q["head"]) - (R @ Vector((0, 0, 78)))) @ R
    o = copy(deep.soft(body(), "king6", .7, 3, (("CLOUDS", 6., 1.6),), ink()), (0, 0, 0), name="king6"); o.matrix_world = M
    for e in (-1, 1): burn("kingeye", [(e * x, z) for x, z in ((3.4, .2), (8.5, 2.8), (15.0, 8.2), (14.8, 3.4), (11.0, -.2), (6.4, -1.4))], M, 1.)
    up = []; lo = []   # a long thin grin that goes up at both ends, full of small sharp teeth
    for k in range(33): x = -15.5 + 31 * k / 32; m_ = -11.5 + .040 * x * x; o_ = 3.1 * (1 - (x / 15.6) ** 2) ** .6 + .05; z_ = .62 * o_ * (k % 2); up.append((x, m_ + o_ - z_)); lo.append((x, m_ - o_ + z_))
    lo = lo[::-1]
    P = up + lo; n_ = len(up); W_ = onface(up + lo[::-1]); g = mesh("kinggrin", W_, F=[(i, i + 1, n_ + i + 1, n_ + i) for i in range(n_ - 1)], mat=once("burn.8", lambda: m_glow("#5fd8ff", 7.)), M=M, smooth=False); g.visible_shadow = False
    me = deep.soft(lantern.claw_(), "kingclaw", .7, 4, (("CLOUDS", 5., .9),), ink())
    for j, (pos, F, B, sc_, side) in enumerate(q.get("claws", [])):
        F = Vector(F).normalized(); B = Vector(B); B = (B - F * B.dot(F)).normalized(); X = B.cross(F) * side; o = copy(me, (0, 0, 0), name="kingclaw"); o.matrix_world = Matrix.Translation(view(*pos)) @ Matrix((X, B, F)).transposed().to_4x4() @ Matrix.Scale(sc_, 4)
    for (x, y, z), to, w, col, sz in q.get("lights", []): area("kinglight", view(x, y, z), view(*to), sz, col, w)
    if q.get("tri"): triangle(q["tri"], view, rt, up_, fw)
    if q.get("sign"): sign(q["sign"], view, rt, up_, fw)
    if q.get("ship"):   # one of the lost ships
        g = q["ship"]; M = Matrix.Translation(view(*g["at"])) @ Euler(tuple(g["rot"])).to_matrix().to_4x4() @ Matrix.Scale(g["s"], 4)
        for o in put("dutch_ship_large_01", (0, 0, 0), 0, 1.): o.matrix_world = M @ o.matrix_world
    if q.get("smoke"):   # smoke of darkness around him, thick at the floor
        c = view(*q["head"]); n = N("kingsmoke"); g = n.pos(); d = n("VectorMath", {"operation": "LENGTH"}, i0=n("VectorMath", {"operation": "MULTIPLY"}, i0=n("VectorMath", {"operation": "SUBTRACT"}, i0=g, i1=tuple(c - Vector((0, 0, 32 * s)))).outputs[0], i1=(1 / (52 * s), 1 / (26 * s), 1 / (62 * s))).outputs[0]).outputs[1]; a = n("TexNoise", Vector=n.scale(g, (1., 1., .7)), Scale=.55, Detail=7., Roughness=.62, Distortion=1.1).outputs[0]
        v = n.math("MULTIPLY", n.rng(n.math("ADD", a, n.math("MULTIPLY", d, -.30)), .22, .42), q["smoke"]); m = n.end(vol=n("VolumePrincipled", Color=(.012, .004, .006, 1), Density=v, Anisotropy=.2)); b = box("kingsmoke", (c.x - 55 * s, c.y - 28 * s, .02), (c.x + 55 * s, c.y + 24 * s, c.z + 45 * s), m); b.visible_shadow = False
def triangle(q, view, rt, up_, fw):   # the Bermuda Triangle: a steel frame with burning edges, inside it the sea turns like a whirl and falls away into the dark
    x, y, z = q["at"]; h = q["h"]; c = view(x, y, z); rz = q.get("turn", 0.); a = [c + (rt * math.cos(b + rz) + up_ * math.sin(b + rz)) * h for b in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 + 2 * TAU / 3)]; n = N("sea6"); u = n("TexCoord").outputs["UV"]; X, Y, _ = n.xyz(u); M_ = n.math; X = M_("SUBTRACT", X, .5); Y = M_("SUBTRACT", Y, .5)
    r = M_("SQRT", M_("ADD", M_("MULTIPLY", X, X), M_("MULTIPLY", Y, Y))); an = M_("ARCTAN2", Y, X); tw = M_("ADD", an, M_("MULTIPLY", M_("LOGARITHM", M_("ADD", r, .02), 2.718), 2.6)); w = M_("MULTIPLY", M_("LOGARITHM", M_("ADD", r, .02), 2.718), 1.9)
    k = n("CombineXYZ", X=M_("MULTIPLY", M_("COSINE", tw), 1.6), Y=M_("MULTIPLY", M_("SINE", tw), 1.6), Z=w); f1 = n("TexNoise", Vector=k, Scale=2.1, Detail=10., Roughness=.62, Distortion=.6).outputs[0]; f2 = n("TexNoise", Vector=k, Scale=6.5, Detail=8., Roughness=.7).outputs[0]
    foam = M_("POWER", n.rng(M_("ADD", M_("MULTIPLY", f1, .7), M_("MULTIPLY", f2, .3)), .47, .66), 1.6); col = n.mix(n.rng(f1, .30, .62), (.000, .035, .075, 1), (.0, .42, .52, 1)); col = n.mix(foam, col, (.75, 1., 1., 1)); e = M_("MULTIPLY", n.rng(r, .02, .34, .10, 1.), q.get("k", 1.5))
    P = [tuple(p) for p in a] + [tuple(c)]; uv = [(.5 + .5 * math.cos(b), .5 + .5 * math.sin(b)) for b in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 + 2 * TAU / 3)] + [(.5, .5)]; hidden(mesh("sea6", P, tri=[(0, 1, 3), (1, 2, 3), (2, 0, 3)], mat=n.end(n("Emission", Color=col, Strength=e)), uv=uv, smooth=False))
    st_ = m_metal("#2a3038", .35); gl = m_glow("#6fe9ff", 11.)
    for i in range(3):
        p0, p1 = a[i], a[(i + 1) % 3]; o0, o1 = (c + (p - c) * 1.10 for p in (p0, p1)); cyl(tuple(o0 - fw * .1), tuple(o1 - fw * .1), h * .050, st_, seg=6); g = [cyl(tuple(p0 - fw * .25), tuple(p1 - fw * .25), h * .020, gl, seg=12)]; ball("joint6", o0 - fw * .1, h * .085, st_, 24)
    area("sealight", c - fw * 1.2, c - fw * 9 - up_ * 2, h * 1.1, (.15, .75, 1.), q.get("w", 900))
def sign(q, view, rt, up_, fw):   # a heavy warning sign on two chains, with a red lamp
    c = view(*q["at"]); s = q["s"]; t = q.get("turn", -.06); X = (rt * math.cos(t) + up_ * math.sin(t) + fw * q.get("yaw", .15)).normalized(); Z = (up_ - X * up_.dot(X)).normalized(); Y = Z.cross(X) * -1; n = N("sign6"); tx = n("TexImage", {"image": bpy.data.images.load(HERE + "/art/area51.jpg", check_existing=True)}, Vector=n("TexCoord").outputs["UV"]).outputs[0]; m = n.end(n("BsdfPrincipled", Base_Color=tx, Roughness=.42, Metallic=0., Coat_Weight=.25, Emission_Color=tx, Emission_Strength=q.get("glow", .35)))
    f = lambda x, y, z=0.: tuple(c + X * x * s + Z * y * s + fw * z * s); mesh("sign6", [f(-1, -1), f(1, -1), f(1, 1), f(-1, 1)], tri=[(0, 1, 2), (0, 2, 3)], mat=m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False); st_ = m_metal("#2f353d", .4)
    [cyl(f(*p), f(*r_), s * .075, st_, seg=10) for p, r_ in (((-1.03, -1.03), (1.03, -1.03)), ((1.03, -1.03), (1.03, 1.03)), ((1.03, 1.03), (-1.03, 1.03)), ((-1.03, 1.03), (-1.03, -1.03)))]; [ball("bolt6", Vector(f(x, y, -.03)), s * .06, m_metal("#8b95a5", .3), 16) for x in (-.88, .88) for y in (-.88, .88)]
    for x in (-.7, .7):
        for k in range(14): bpy.ops.mesh.primitive_torus_add(major_radius=s * .085, minor_radius=s * .026, major_segments=20, minor_segments=8, location=f(x, 1.12 + .125 * k), rotation=(math.pi / 2, 0, 1.57 * (k % 2) + .4)); bpy.context.object.data.materials.append(st_)
    area("signlight", Vector(f(-.8, 1.6, -2.6)), c, s * .8, (1, .90, .74), q.get("w", 160))
