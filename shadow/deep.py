"""Behind the first door: a sea that hangs on the ceiling, ships upside down, and the sea giant."""
from stage import *; from stage import _m; import halls
from halls import shape, kitbash
def soft(L, name, vox, smooth=6, disp=(), mat=None):   # many balls (middle, radii) melt into one body
    def f():
        for c, r in L: bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=c); o = bpy.context.object; o.scale = r if hasattr(r, "__len__") else (r,) * 3
        os_ = [o for o in bpy.context.scene.objects if o.name.startswith("Sphere")]; me = halls.join(os_, name + "0"); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); q = o.modifiers.new("r", "REMESH"); q.mode = "VOXEL"; q.voxel_size = vox; q = o.modifiers.new("s", "SMOOTH"); q.iterations = smooth; q.factor = .6
        for i, (kind, size, k) in enumerate(disp): t = bpy.data.textures.new(f"{name}{i}", kind); t.noise_scale = size; q = o.modifiers.new(f"d{i}", "DISPLACE"); q.texture = t; q.strength = k; q.mid_level = .5; q.texture_coords = "LOCAL"
        o.data.materials.clear(); o.data.materials.append(mat)
    me = shape(name, f); [setattr(p, "use_smooth", True) for p in me.polygons] if not me.get("sm") else None; me["sm"] = 1; return me
def m_beast(moss=1.):   # wet old rock skin, green on top, small shells, blue light in the cracks
    def f():
        n = N("beast"); p = n.obj(); a = n("TexNoise", Vector=p, Scale=.10, Detail=12., Roughness=.68).outputs[0]; v = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n("VectorMath", {"operation": "ADD"}, i0=p, i1=n("VectorMath", {"operation": "SCALE"}, i0=n("TexNoise", Vector=p, Scale=.3, Detail=5.).outputs[1], Scale=3.).outputs[0]).outputs[0], Scale=.16).outputs["Distance"]; b = n("TexVoronoi", {"feature": "F1"}, Vector=p, Scale=.55).outputs["Distance"]; up = n.xyz(n("NewGeometry").outputs["Normal"])[2]
        c = n.mix(n.rng(a, .35, .68), lin("#3f7d7a"), lin("#1c3f4a")); c = n.mix(n.rng(b, .22, .10, 0, .7), c, lin("#8fb0a0")); c = n.mix(n.math("MULTIPLY", n.rng(n.math("ADD", up, n.math("MULTIPLY", a, .6)), .62, .95), moss), c, lin("#5d9a3a")); cr = n.math("MULTIPLY", n.rng(v, .016, .0), n.rng(a, .50, .62)); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=n.rng(a, .3, .7, .25, .7), Coat_Weight=.35, Coat_Roughness=.2, Emission_Color=(.05, .75, .85, 1), Emission_Strength=n.math("MULTIPLY", cr, .7), Normal=n("Bump", Strength=.9, Distance=1.2, Height=n.math("ADD", n.math("MULTIPLY", a, 1.4), n.math("SUBTRACT", n.rng(v, 0., .05), n.math("MULTIPLY", b, .5)))).outputs[0]))
    return once(("beast", moss), f)
HEAD = [((0, 0, 0), (26, 22, 21)), ((0, 5, 13), (22, 19, 15)), ((0, -8, 9), (22, 13, 6)), ((0, -13, -4), (18, 11, 9)), ((0, -20, 0), (5.5, 6, 5)), ((-14, -10, -5), (9, 9, 8)), ((14, -10, -5), (9, 9, 8)), ((0, -12, 12), (18, 9, 5)), ((-25, 4, 4), (6, 5, 9)), ((25, 4, 4), (6, 5, 9)), ((0, 20, -8), (18, 20, 18))]
JAW = [((0, -10, -14), (18, 13, 6)), ((0, -18, -14), (12, 7, 5.5)), ((-13, -2, -12), (8, 12, 6)), ((13, -2, -12), (8, 12, 6)), ((0, 4, -15), (15, 12, 8))]
def finger(a, L, r, curl, y0=0.):   # balls along a bent finger
    out = []; p = Vector(a); d = 0.; 
    for i in range(12): u = i / 11; out.append((tuple(p), r * (1.12 - .34 * u + (.10 if i in (4, 8) else 0)))); d += curl / 11; p = p + Vector((0, math.sin(d) * L / 11, math.cos(d) * L / 11))
    return out
def hand_(curl, spread=1.):   # palm looks to -y... fingers up
    L = [((0, 0, 0), (11, 5.5, 10)), ((0, .5, 8), (12, 5, 6)), ((0, 2, -12), (8, 6, 10)), ((0, 4, -24), (8.5, 7.5, 14))]
    for i, x in enumerate((-9, -3, 3, 9)): L += finger((x, 0, 12), (19, 23, 22, 18)[i], 3.1, -curl)
    return L + [((11 + u * 9, -1 - 3 * u * (1 + curl), -3 + 13 * u), 3.6 - 1.0 * u) for u in np.linspace(0, 1, 8)]
def giant(at, rz=0., rx=0., jaw=0., lid=1., look=(0, 0), hands=None, t=0., s=1., neck=True):   # face looks to -y. hands: list of (place, turn matrix angles, curl, side)
    M = Matrix.Translation(at) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Scale(s, 4); dsp = (("CLOUDS", 9., 5.), ("CLOUDS", 2.6, 1.3)); mb = m_beast(); g = lambda me, m: (lambda o: (setattr(o, "matrix_world", M @ m), o)[1])(copy(me, (0, 0, 0), name="giant"))
    g(soft(HEAD, "ghead", .62, 5, dsp, mb), Matrix.Identity(4)); J = Matrix.Translation((0, 4, -8)) @ Matrix.Rotation(jaw * .55, 4, "X") @ Matrix.Translation((0, -4, 8)); g(soft(JAW, "gjaw", .62, 5, dsp, mb), J)
    dk = plain_("#07080c", .5); tk = plain_("#c9c3a4", .35, 0., .4); o = ball("throat", (0, 0, 0), 1., dk, 48); o.matrix_world = M @ Matrix.Translation((0, -6, -11)) @ Matrix.Diagonal((15, 12, 5 + 5 * jaw, 1))
    if jaw > .1:
        for i in range(11): a = (i - 5) * .24; w = (-18 * math.sin(a), -9 - 12 * math.cos(a)); q = cyl((0, 0, 0), (0, 0, -4.6), 1.5, tk, .25, 14); q.matrix_world = M @ Matrix.Translation((w[0], w[1] + 1.5, -9.5)) @ Matrix.Translation((0, 0, -2.3)) @ Matrix.Rotation(math.pi, 4, "X"); q = cyl((0, 0, 0), (0, 0, 4.), 1.4, tk, .25, 14); q.matrix_world = M @ J @ Matrix.Translation((w[0] * .92, w[1] + 3, -11.5 + 2)) if i % 2 else M @ J @ Matrix.Translation((w[0] * .92, w[1] + 3, -12.2 + 2))
    def eye():
        n = N("geye"); x, y, z = n.xyz(n.obj()); r = n("VectorMath", {"operation": "LENGTH"}, i0=n("CombineXYZ", X=x, Y=0., Z=n.math("MULTIPLY", z, .62))).outputs[1]; r = n.math("DIVIDE", r, 5.6); ir = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", n.math("ARCTAN2", z, x), 3.), Y=n.math("MULTIPLY", r, .6)), Scale=4., Detail=5.).outputs[0]; c = n.ramp(r, [(.0, (0, 0, 0)), (.17, (0, 0, 0)), (.20, (1., .42, .03)), (.42, (1., .72, .12)), (.62, (.55, .85, .30)), (.72, (.02, .12, .12)), (1., (.02, .10, .11))]); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.05, Coat_Weight=1., Emission_Color=c, Emission_Strength=n.math("ADD", .10, n.math("MULTIPLY", ir, .55))))
    for sd in (-1, 1):
        c = Matrix.Translation((sd * 10.2, -16.4, 3.6)); e = ball("geye", (0, 0, 0), 5.6, once("geye", eye), 64); e.matrix_world = M @ c @ Matrix.Rotation(sd * .22 + look[0] * .5, 4, "Z") @ Matrix.Rotation(look[1] * .5, 4, "X")
        me = shape("glid", lambda: mesh("glid", *(lambda a, b: ([(6.3 * math.cos(x) * math.sin(y), -6.3 * math.cos(x) * math.cos(y), 6.3 * math.sin(x)) for x in a for y in b], [(i * 40 + j, i * 40 + j + 1, i * 40 + 40 + j + 1, i * 40 + 40 + j) for i in range(19) for j in range(39)]))(np.linspace(0, math.pi / 2 * .99, 20), np.linspace(-1.75, 1.75, 40)), mat=mb).modifiers.new("s", "SOLIDIFY").__setattr__("thickness", .5)); cl = 1.25 * (1 - lid)
        for up in (1, -1): g(me, c @ Matrix.Rotation(-.55 * up * 0 + (cl - .50) * up * (1. if up > 0 else .75), 4, "X") @ (Matrix.Identity(4) if up > 0 else Matrix.Diagonal((1, 1, -1, 1))))
    if neck:   # the long back, up into the sea
        me = soft([((0, 16 + 34 * u + 10 * math.sin(u * 3), 10 + 95 * u ** 1.5), (17 + 13 * u, 15 + 9 * u, 17)) for u in np.linspace(0, 1, 12)], "gneck", 1.3, 6, (("CLOUDS", 12., 7.), ("CLOUDS", 3., 1.6)), mb); g(me, Matrix.Identity(4))
    rg = np.random.default_rng(3)
    for i in range(30):   # small trees and bushes grow on his head: he was an island
        a, r = rg.uniform(0, TAU), 19 * math.sqrt(rg.random()); x, y = r * math.cos(a), 5 + r * .75 * math.sin(a); z = 27.2 * math.sqrt(max(0, 1 - (x / 27) ** 2 - ((y - 4) / 23) ** 2)) + .3
        if z < 14: continue
        o = copy(tree(i % 4), (0, 0, 0), name="tree"); o.matrix_world = M @ Matrix.Translation((x, y, z - 1.)) @ Matrix.Rotation(a * 3, 4, "Z") @ Matrix.Scale(.8 + .5 * rg.random(), 4)
    for (p, e, curl, sd) in hands or []:
        me = soft(hand_(curl), f"ghand{curl}", .62, 4, (("CLOUDS", 5., 1.6), ("CLOUDS", 1.8, .6)), mb); o = copy(me, (0, 0, 0), name="ghand"); o.matrix_world = Matrix.Translation(p) @ Euler_(e) @ Matrix.Diagonal((sd * s, s, s, 1))
from mathutils import Euler
def Euler_(e): return Euler(e, "XYZ").to_matrix().to_4x4()
Z0 = 74.   # height of the hanging sea
def m_hang():
    def f():
        n = N("hang"); p = drift(n, n.pos(), .5, .8, .3); a = n("TexNoise", Vector=n.scale(p, .035), Scale=1., Detail=9., Roughness=.6).outputs[0]; v = n("TexVoronoi", {"feature": "SMOOTH_F1"}, Vector=n("VectorMath", {"operation": "ADD"}, i0=n.scale(p, .06), i1=n.scale(n("TexNoise", Vector=n.scale(p, .05), Scale=1., Detail=3.).outputs[1], .8)).outputs[0], Scale=1.).outputs["Distance"]; ca = n.math("POWER", n.rng(v, .25, .85), 3.); foam = n.rng(a, .60, .68, 0, .7); c = n.mix(foam, n.mix(n.rng(a, .3, .65), lin("#0a5f78"), lin("#1fb8b4")), (.8, .95, 1., 1))
        return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.10, IOR=1.33, Emission_Color=n.mix(ca, (.01, .22, .32, 1), (.25, .95, .90, 1)), Emission_Strength=n.math("ADD", .22, n.math("MULTIPLY", ca, .75)), Normal=n("Bump", Strength=.6, Distance=1.4, Height=n("TexNoise", Vector=n.scale(p, .25), Scale=1., Detail=8., Roughness=.62).outputs[0]).outputs[0]))
    return once("hang", f)
SHIPS = [(-26, 58, 25, 1.), (30, 96, 160, 1.1), (4, 142, 70, 1.2), (-70, 120, 200, 1.2), (74, 66, 100, 1.), (-52, 190, 20, 1.3), (62, 210, 300, 1.3), (-12, 250, 130, 1.4)]
def seahall(d):
    import places3 as p3; p3.ocean(620., 260, 1.5, Z0, 2., m_hang(), flip=True, fine=.7); b = shape("island", lambda: rockisland())
    for x, y, a, s in ((58, 128, 0, 1.), (-90, 170, 2, 1.4), (20, 230, 4, 1.7)): o = copy(b, (0, 0, 0), name="island"); o.matrix_world = Matrix.Translation((x, y, Z0 + 1)) @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Rotation(a, 4, "Z") @ Matrix.Scale(s, 4)
    for q in range(9):   # the walls of the endless room, with small lamps for the size
        a = (q - 4) * .30; me = shape("farwall", farwall); o = copy(me, (330 * math.sin(a), 330 * math.cos(a), -120), -math.degrees(a), name="farwall")
    balcony(); light0_((.10, .42, .52), .22)
def light0_(col, k): w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; n = N("", w); n.end(n("Background", Color=(*col, 1), Strength=k))
def farwall():   # the other side of the great shaft: floors with galleries, groups of round-topped windows, big ribs, round doors with a ring of light
    dk = plain_("#1c4250", .55); md = plain_("#2f6674", .45); rg = np.random.default_rng(5); L = [m_glow(c, k) for c, k in (("#ffcf7a", 4.), ("#ffb45a", 2.2), ("#ffd99a", 1.1))]; off_ = plain_("#0c2029", .2); box_((-52, 0, 0), (52, 6, 330), dk, 0); arch = [(-.55, 0), (.55, 0), (.55, 1.5)] + [(.55 * math.cos(a), 1.5 + .55 * math.sin(a)) for a in np.linspace(.3, math.pi - .3, 6)] + [(-.55, 1.5)]
    for q, z in enumerate(range(8, 320, 13)):
        box_((-52, -3.4, z), (52, 0, z + 1.1), md, 0); box_((-52, -3.5, z + 2.4), (52, -3.3, z + 2.7), md, 0); [box_((x, -3.45, z + 1.1), (x + .16, -3.35, z + 2.5), md, 0) for x in np.arange(-51, 52, 2.6)]; box_((-52, -3.2, z - .5), (52, -2.9, z - .3), L[1] if q % 3 == 0 else md, 0)
        for x0 in np.arange(-46, 47, 8.4):
            if abs(abs(x0) - 17) < 3 or rg.random() < .30: continue
            k = int(rg.integers(2, 5)); on = rg.random() < .62; m = L[int(rg.integers(3))]
            for e in range(k): x = x0 + (e - (k - 1) / 2) * 1.55; mesh("fwin", [(x + a, -.12, z + 4.2 + b * 1.25) for a, b in arch], F=[tuple(range(len(arch)))], mat=m if on and rg.random() < .85 else off_, smooth=False)
            box_((x0 - k * .8, -.5, z + 3.8), (x0 + k * .8, 0, z + 4.1), md, 0)
    for x in (-50, -17, 17, 50): box_((x - 2, -6, 0), (x + 2, 0, 330), md, 0); [box_((x - 2.6, -6.6, z + 5), (x + 2.6, 0, z + 6.2), dk, 0) for z in range(8, 320, 26)]
    for x, z in ((0, 66), (0, 144), (33, 105), (-33, 183), (0, 222)):
        for r0, r1, y, m in ((7.4, 6.2, -3.9, md), (6.2, 5.8, -4.0, L[0]), (5.8, .01, -3.8, off_)): a = np.linspace(0, TAU, 49); mesh("fdoor", [(x + r * math.cos(b), y, z + r * math.sin(b)) for r in (r0, r1) for b in a], F=[(i, i + 1, 50 + i, 49 + i) for i in range(48)], mat=m, smooth=False)
def tree(v=0):   # a small pine of our own: many ragged skirts of needles
    def f():
        rg = np.random.default_rng(20 + v); P = []; F = []; m = 26; H_ = 9.; g = once("needle", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.obj(), Scale=1.6, Detail=6.).outputs[0], lin("#2f6b35"), lin("#8fb84a")), Roughness=.85, Normal=n("Bump", Strength=.7, Distance=.1, Height=n("TexNoise", Vector=n.obj(), Scale=9., Detail=5.).outputs[0]).outputs[0])))(N("needle"))); cyl((0, 0, -1), (0, 0, H_ * .8), .28, plain_("#5a4030", .9), .06, 8)
        for j in range(9):
            z = 1.2 + j * .86; r = (2.5 - j * .25) * (1 + .1 * rg.random()); b = len(P); P.append((0, 0, z + 1.5))
            for i in range(m): a = TAU * i / m + j; q = r * (1. if i % 2 else .70) * rg.uniform(.85, 1.12); P += [(q * .5 * math.cos(a), q * .5 * math.sin(a), z + .62 + rg.uniform(-.08, .08)), (q * math.cos(a), q * math.sin(a), z - .10 + rg.uniform(-.18, .12))]
            for i in range(m): k = (i + 1) % m; F += [(b, b + 1 + 2 * i, b + 1 + 2 * k), (b + 1 + 2 * i, b + 2 + 2 * i, b + 2 + 2 * k), (b + 1 + 2 * i, b + 2 + 2 * k, b + 1 + 2 * k)]
        mesh("needles", P, tri=F, mat=g, smooth=False)
    return shape(f"tree{v}", f)
def rockisland():
    me = soft([((0, 0, -3), (26, 20, 7)), ((8, 4, 4), (12, 10, 9)), ((-10, -3, 3), (11, 9, 6)), ((13, -6, 1), (9, 8, 5))], "isle0", .8, 4, (("CLOUDS", 8., 7.), ("CLOUDS", 2.4, 2.)), once("islerock", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(n.xyz(n("NewGeometry").outputs["Normal"])[2], .1, .6), lin("#7a7466"), lin("#4f8a3c")), Roughness=.9, Normal=n("Bump", Strength=.8, Distance=.8, Height=n("TexNoise", Vector=n.obj(), Scale=.5, Detail=9.).outputs[0]).outputs[0])))(N("islerock")))); copy(me, (0, 0, 0)); rg = np.random.default_rng(2)
    for i in range(46): x, y = rg.uniform(-20, 20), rg.uniform(-14, 14); copy(tree(i % 4), (x, y, 5.5 - .012 * (x * x + 1.6 * y * y) + 3.5 * math.exp(-((x - 8) ** 2 + (y - 4) ** 2) / 60) - 1.2), i * 50, .7 + .6 * rg.random(), name="tree")
def balcony():   # where he stands: an iron bridge out of the wall, far above nothing
    dk = m_metal("#4a5664", .34); wt = m_white("#8d97a5"); li = m_glow("#ffb155", 3.); rust = m_metal("#8a5a3c", .4); box_((-3.4, -4.6, -.22), (3.4, 5.2, 0), dk, .02); [box_((-3.3, y, 0), (3.3, y + .05, .015), wt, .003) for y in np.arange(-4.5, 5.1, .22)]
    for x in (-3.3, 3.3): [cyl((x, y, 0), (x, y, 1.15), .03, wt, seg=10) for y in np.arange(-4.4, 5.3, 1.2)]; [cyl((x, -4.6, z), (x, 5.2, z), .035 if z > 1 else .018, wt, seg=12) for z in (.4, .78, 1.15)]; cyl((x * .8, 4.5, -.3), (x * .4, -6, -9), .16, rust, seg=12)
    for x0, x1 in ((-3.3, -1.1), (1.1, 3.3)): [cyl((x0, 5.15, z), (x1, 5.15, z), .035 if z > 1 else .018, wt, seg=12) for z in (.4, .78, 1.15)]
    [cyl((x, 5.15, 0), (x, 5.15, 1.15), .03, wt, seg=10) for x in (-1.1, 1.1)]; [ball("lampb", (x, 5.15, 1.25), .10, li, 20) for x in (-3.3, 3.3)]
    sw = once("sidew", lambda: m_white("#76808d")); [box_(p, q, sw, .03) for p, q in (((-9, -5.6, -14), (-1.45, -4.7, 12)), ((1.45, -5.6, -14), (9, -4.7, 12)), ((-1.45, -5.6, 3.35), (1.45, -4.7, 12)), ((-1.45, -5.6, -14), (1.45, -4.7, 0)))]; bay_ = shape("bay", lambda: halls.bay(5.4, 4.3, 4., False)); [copy(bay_, (0, -5.6 - 4. * (i + 1), 0), 0, name="bay") for i in range(5)]; copy(shape("vault", lambda: halls.vaultdoor(2.)), (0, -25.4, 0), 180, name="vault"); [box_(p, q, m_glow("#ffd9a0", 3.), 0) for p, q in (((-1.52, -4.70, 0), (-1.45, -4.66, 3.42)), ((1.45, -4.70, 0), (1.52, -4.66, 3.42)), ((-1.52, -4.70, 3.35), (1.52, -4.66, 3.42)))]; me = shape("sidedoor2", lambda: halls.door_panel(3.0, 3.4)); 
    copy(shape("seawall", seawall), (0, 0, 0), 0, name="seawall")
def seawall():   # the wall behind him, like the side of an old iron ship: plates with rivets, round windows with warm light, pipes, ladders, lamps. Its front looks to +y
    Y = -4.70; pl = [once(("iron", i), lambda i=i: (lambda n: (lambda a, r: n.end(n("BsdfPrincipled", Base_Color=n.mix(r, n.mix(a, lin(("#4f7480", "#3f626e", "#5c7f86")[i]), lin(("#6d929a", "#587d88", "#7a9ba0")[i])), lin("#7a4526")), Roughness=n.rng(a, .3, .7, .35, .7), Metallic=.35, Normal=n("Bump", Strength=.25, Distance=.02, Height=a).outputs[0])))(n("TexNoise", Vector=n.obj(), Scale=2.2, Detail=8.).outputs[0], n.rng(n("TexNoise", Vector=n.scale(n.obj(), (1.6, 1.6, .35)), Scale=1.4, Detail=9.).outputs[0], .60, .74)))(N("iron"))) for i in range(3)]
    dk = m_metal("#26323c", .4); br = m_metal("#b98a45", .26); cu = m_metal("#a8623a", .34); wt = m_metal("#8a9aa6", .35); gl = once("port", lambda: (lambda n: n.end(n("Emission", Color=n.mix(n.rng(n.xyz(n.obj())[2], -.5, .5), (1., .30, .06, 1), (1., .58, .22, 1)), Strength=1.25)))(N("port"))); am = m_glow("#ffb155", 6.); rg = np.random.default_rng(21); door = lambda x0, x1, z0, z1: x1 > -4.8 and x0 < 1.56 and z1 > 0 and z0 < 3.6
    for j in range(17):
        z = -13.6 + j * 1.5
        for i in range(9):
            x0 = -9 + i * 2.1 - (1.05 if j % 2 else 0); x1 = x0 + 2.06; cut = [(x0, x1)] if not door(x0, x1, z, z + 1.46) else [q for q in ((x0, min(x1, -4.85)), (max(x0, 1.60), x1)) if q[1] - q[0] > .25]
            for a, b in cut:
                e = .05 * rg.random(); box_((a, Y - .05, z), (b, Y + .06 + e, z + 1.46), pl[int(rg.integers(3))], .025)
                if -3 < z < 9: [cyl((x, Y + .05 + e, q), (x, Y + .085 + e, q), .026, dk, seg=6) for x in np.arange(a + .10, b - .05, .30) for q in (z + .09, z + 1.37)]
    for x, z, r in ((3.6, 2.0, .62), (6.9, 2.0, .62), (-6.6, 2.0, .62), (-2.6, 6.1, .50), (.2, 6.1, .50), (3.0, 6.1, .50), (6.0, 6.1, .50), (-5.6, 6.1, .50), (4.6, -3.4, .62), (-5, -3.4, .62)):   # round windows with brass rings
        M = Matrix.Translation((x, Y + .1, z)) @ Matrix.Rotation(-math.pi / 2, 4, "X"); L = [spin((0, 0, 0), [(r * 1.34, 0), (r * 1.36, .10), (r * 1.22, .20), (r * 1.02, .20), (r, .08), (r, 0)], br, 48), spin((0, 0, 0), [(r * 1.01, .05), (0, .05)], gl, 48)] + [cyl((r * 1.2 * math.cos(a), r * 1.2 * math.sin(a), .16), (r * 1.2 * math.cos(a), r * 1.2 * math.sin(a), .24), .035, dk, seg=8) for a in np.arange(0, TAU, TAU / 10)] + [box_((-r, -.02, .06), (r, .02, .10), dk, 0), box_((-.02, -r, .06), (.02, r, .10), dk, 0)]
        for o in L: o.matrix_world = M @ o.matrix_world
    for x, r, m in ((2.15, .17, cu), (2.55, .10, wt), (5.2, .24, wt), (5.62, .10, cu), (8.3, .20, cu), (-5.2, .20, cu), (-5.6, .10, wt), (-8.2, .24, wt)): cyl((x, Y + .34, -13), (x, Y + .34, 12), r, m, seg=18); [cyl((x, Y + .34, z), (x, Y + .34, z + .14), r * 1.45, dk, seg=18) for z in np.arange(-6.2 + x * .1, 11, 2.3)]
    for z, r, m in ((4.45, .26, wt), (4.95, .12, cu), (7.6, .32, cu)): cyl((-9, Y + .62, z), (9, Y + .62, z), r, m, seg=20); [cyl((x, Y + .62, z), (x + .16, Y + .62, z), r * 1.35, dk, seg=20) for x in np.arange(-8.2, 8.5, 2.6)]
    for x in (7.75,): [cyl((x + s * .24, Y + .5, -4), (x + s * .24, Y + .5, 9), .03, dk, seg=8) for s in (-1, 1)]; [cyl((x - .24, Y + .5, z), (x + .24, Y + .5, z), .02, dk, seg=6) for z in np.arange(-3.8, 9, .32)]
    for x in (-6.6, 1.95, 4.4): cyl((x, Y + .1, 3.55), (x, Y + .5, 3.75), .03, dk, seg=8); spin((x, Y + .5, 3.38), [(.13, 0), (.15, .12), (.12, .28), (.05, .36), (0, .36)], am, 16); spin((x, Y + .5, 3.60), [(.30, 0), (.12, .20), (0, .22)], dk, 20)
    for x, z in ((3.35, .55), (6.35, .62)): M = Matrix.Translation((x, Y + .22, z)) @ Matrix.Rotation(-math.pi / 2, 4, "X"); o = spin((0, 0, 0), [(.26, -.03), (.32, 0), (.26, .03), (.23, 0), (.26, -.03)], plain_("#b3261d", .35, 0., .4), 32); o.matrix_world = M; [cyl((x, Y + .22, z), (x + .27 * math.cos(a), Y + .22, z + .27 * math.sin(a)), .02, dk, seg=6) for a in np.arange(.3, TAU, TAU / 5)]
def doorway(k):   # the open door behind him with warm light. k: how open
    me = shape("sidedoor2", lambda: halls.door_panel(3.0, 3.4)); o = copy(me, (0, 0, 0), name="d2"); o.matrix_world = Matrix.Translation((-3.1 * k, -4.62, 0)) @ Matrix.Rotation(math.pi, 4, "Z"); k > .1 and ([area("corl", (0, y, 4.0), (0, y, 0), 2.2, (1., .84, .62), 130 * k) for y in (-9, -15, -21)], area("doorl", (0, -4.5, 1.7), (0, 3, .5), 1.6, (1., .80, .55), 160 * k))
def updrops(t, n=240, near=False):   # water that falls up
    rg = np.random.default_rng(6); m = once("drop", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.35, .85, .95, 1), Roughness=.03, Coat_Weight=1., Emission_Color=(.2, .8, .9, 1), Emission_Strength=.25)))(N("drop")))
    for i in range(n):
        x, y = rg.uniform(-9, 9), rg.uniform(-3.8, 26); v = rg.uniform(3., 6.); z = (rg.uniform(0, 14) + v * t) % 14 - 4
        if abs(x) < 3.2 and y < 5 and z < 0: continue
        o = ball("drop", (x, y, z), (.006 + .005 * rg.random()) * (1 if y > 1 else .6) if y < 8 else .012, m, 12); o.scale = (1, 1, 8. + 5. * rg.random()); o.visible_shadow = False
def upfalls(t):   # three rivers climb into the ceiling
    def f(): n = N("fall"); u = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(u); c = clock(n); w = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", x, 34.), Y=n.math("SUBTRACT", n.math("MULTIPLY", y, 5.), n.math("MULTIPLY", c, 1.1))), Scale=1., Detail=7., Roughness=.65, Distortion=.4).outputs[0]; a = n.math("MULTIPLY", n.rng(w, .24, .78, .10, 1.), n.math("MULTIPLY", n.rng(n.math("ADD", n.math("ABSOLUTE", n.math("SUBTRACT", x, .5)), n.math("MULTIPLY", n.math("SUBTRACT", w, .5), .30)), .50, .22), n.rng(y, 1., .90))); return n.end(n("MixShader", i0=n.math("MULTIPLY", a, .85), i1=n("BsdfTransparent"), i2=n("Emission", Color=n.mix(n.rng(w, .4, .75), (.10, .48, .56, 1), (.60, 1., 1., 1)), Strength=.80)))
    m = once("fall", f)
    for x, y, w in ((-40, 100, 13), (56, 150, 20), (-120, 230, 30), (12, 290, 26)): o = mesh("upfall", [(x - w / 2, y, -120), (x + w / 2, y, -120), (x + w * .9, y, Z0 + 2), (x - w * .9, y, Z0 + 2)], F=[(0, 1, 2, 3)], mat=m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False); hidden(o); hidden(cards("fallmist", blob(1.5), [(Vector((x + w * 1.1 * math.sin(i * 2.4 + t * .3), y - 3, Z0 - 3 - 5 * (i % 3))), Vector((w * .8, 0, 0)), Vector((0, 0, w * .42)), (.24, .62, .68)) for i in range(7)], .34))
def seahall_move(p, t, d, C, hd):
    import places3 as p3
    for i, (x, y, a, s) in enumerate(SHIPS):
        if p.get("skipship") == i: continue
        q = put("dutch_ship_large_01", (x + 1.1 * t * math.cos(math.radians(a)) * .6 % 30 - 9, y, Z0 - .6 + .5 * math.sin(t * .8 + i)), 0, s * .92, rx=180 + 3 * math.sin(t * .7 + i * 2)); 
        for o in q: o.matrix_world = Matrix.Translation(o.matrix_world.translation) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Translation(-o.matrix_world.translation) @ o.matrix_world
        area("shipl", (x, y - 4, Z0 - 12), (x, y, Z0 - 4), 3., (1., .72, .38), 2600)
    doorway(p.get("door", 1.)); updrops(t, 260); upfalls(t)
    area("seal", (0, 60, Z0 - 4), (0, 40, 0), 90., (.30, .92, .95), 70000, shape="SQUARE"); area("seal2", (0, 14, 34), (0, 0, 0), 16., (.42, .95, 1.), 5200)
    g = p.get("giant")
    if g: giant_scene(g, t, C)
    if p.get("lightball"): b = Vector(p["lightball"]); redlight(b, t, p.get("lb", 1.))
    if p.get("thread"): thread(p["thread"], p.get("tk", 1.), .007, t)
    if p.get("fallship") is not None: z = p["fallship"]; fallship(z, t)
    fog(C, [(46, .10), (90, .17), (150, .24), (240, .34)], (.035, .20, .25))
    if hd is not None: p3.beauty_(C, hd, p, W=p.get("bw", .5), key=(1., .90, .78), rim=(.35, .95, 1.))
def giant_scene(g, t, C):   # g: name of the moment and how far it is (0..1)
    how, k = g; br = .5 * math.sin(t * 1.1)
    if how == "island": o = giant((-6 + 2 * math.sin(k * 3), 112, Z0 + 14 - 30 * max(0, k - .55)), math.radians(6), math.pi * .985, 0., min(1., max(0., (k - .22) / .16)), (0, .3), None, t, .9, False)
    if how == "dive": u = k * k * (3 - 2 * k); giant((4 * (1 - u), 160 - 100 * u, 62 - 58 * u + br), 0, .9 * (1 - u) ** 1.2, min(1, k * 1.5), 1., (0, -.4 * u), [((-46 + 6 * u, 150 - 86 * u, 40 - 40 * u), (.5, .2, .5), .6, 1), ((50 - 8 * u, 150 - 86 * u, 40 - 42 * u), (.5, -.2, -.5), .6, -1)], t, .8)
    if how == "stare": giant((0, 60 + 5 * k, 4 + br), 0, 0., 1. - .92 * k, 1.12, (.0, -.4 - .5 * k), [((-40, 64, 0 + br), (.3, .2, .5), .6, 1), ((42, 64, -2 + br), (.3, -.2, -.5), .6, -1)], t, .8)
    if how == "hide":   # both hands in front of the eyes, like a child
        u = min(1., k * 1.6); u = u * u * (3 - 2 * u); a = lambda p, q: tuple(x + (y - x) * u for x, y in zip(p, q)); pk = .22 * math.sin(max(0, t - 85.) * 2.2) if t > 85 else 0.; sh = .35 * math.sin(t * 13) * u; giant((sh, 64 + 3 * u, 2 + br), 0, .16 * u, .06, 1. - .8 * u, (0, -.3), [(a((-40, 64, 0), (-9.5 - 5 * pk + sh, 43.5, 1.5)), a((.3, .2, .5), (-.10, -.28, .06)), .25, 1), (a((42, 64, -2), (9.5 + sh, 43.5, 1.5)), a((.3, -.2, -.5), (-.10, .28, -.06)), .25, -1)], t, .8)
    if how == "offer": u = k; sh = .2 * math.sin(t * 11); giant((sh, 70, 6 + br), 0, .12, .0, .15, (0, -.2), [((-9.5 + sh, 49, 5.), (-.10, -.28, .06), .25, 1), ((3, 25 + 14 * (1 - u), -7.5 - 14 * (1 - u) + br * .3), (-1.42, .10, .05), .6, -1)], t, .8)
def redlight(b, t, k=1.): ball("red", b, .20 * k, m_glow("#ff2a1c", 3.2), 48); hidden(cards("redglow", blob(2.4), [(b, Vector((2.6, 0, 0)), Vector((0, 0, 2.6)), (.8, .08, .04)), (b, Vector((.8, 0, 0)), Vector((0, 0, .8)), (1.2, .22, .10))], .55 * k * (.9 + .1 * math.sin(t * 7)))); l = bpy.data.lights.new("redl", "POINT"); l.energy = 130 * k; l.color = (1, .22, .12); l.shadow_soft_size = .3; o = bpy.data.objects.new("redl", l); bpy.context.scene.collection.objects.link(o); o.location = b
def fallship(z, t):   # a ship that fell from the ceiling, its bow on his hand. z: height of the bow
    q = put("dutch_ship_large_01", (0, 0, 0), 0, .92); M = Matrix.Translation((.20, .16, z)) @ Matrix.Rotation(math.radians(-90 + 14), 4, "Z") @ Matrix.Rotation(math.radians(47), 4, "Y") @ Matrix.Translation((-15.3, 0, .9))
    for o in q: o.matrix_world = M @ o.matrix_world
    area("shipu", (-7, -2, 3), (0, 6, 9), 4., (.55, .95, 1.), 1500); area("shipw", (6, -1, 5), (0, 7, 10), 3., (1., .75, .45), 1200)
