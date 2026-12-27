"""The beach of the last scenes: palms, a wooden pier with lamps and a small boat, a hut with a straw roof, a lighthouse on a rock, a castle of sand. And real puffy clouds.
All made here from simple bodies."""
from stage import *; from stage import _m
from halls import shape
import city3; from city3 import flat_
def ground(x, y): import sea3; return float(sea3.sandz(np.array(float(x)), np.array(float(y))))
def wood(name="plank", col="#7a5a44"): return pbr("weathered_brown_planks", .6, col, .8, .9, (.6, .95), .5, .006)
def palm2(i):   # a palm with bent trunk, rings, long leaves with many thin blades, nuts
    rg = np.random.default_rng(810 + i); h = (7.6, 9.4, 6.2, 8.4)[i]; b_ = (1.9, 1.2, 2.6, .5)[i]; bk = flat_("pbark", "#7a5f48", .95); dk = flat_("pbark2", "#4d3a2c", .95); lf = once("palmleaf", lambda: (lambda n: n.end(n("MixShader", i0=.3, i1=n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.obj(), Scale=1.1, Detail=5.).outputs[0], lin("#2f5a30"), lin("#7f9a45")), Roughness=.55), i2=n("BsdfTranslucent", Color=lin("#9ab84a")))))(N("palmleaf")))
    at = lambda q: Vector((b_ * q ** 2.1, 0, h * q - .5)); Q = np.linspace(0, 1, 27); [cyl(at(a), at(b), .24 - .10 * a + .03, (bk, dk)[k % 2], .22 - .10 * b, 14) for k, (a, b) in enumerate(zip(Q, Q[1:]))]; top = at(1.); V_ = []; F = []
    for k in range(17):
        a = TAU * k / 17 + rg.uniform(-.14, .14); L = rg.uniform(3.1, 4.1); lift = rg.uniform(.3, 1.5) if k % 3 else rg.uniform(1.6, 2.2); u = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-math.sin(a), math.cos(a), 0)); c = lambda q: top + u * L * (q - .10 * q * q) + Vector((0, 0, lift * q - (lift + 1.5) * q * q)); K = 26
        for j in range(K):
            q = .08 + .90 * j / K; p = c(q); t_ = (c(q + .02) - p).normalized(); w = .95 * math.sin(math.pi * min(1, q * .82 + .16)) + .10
            for e in (-1, 1): b = len(V_); d = (s * e * .86 + t_ * .52).normalized(); m = p + d * w * .55 + Vector((0, 0, .04)); V_ += [p - t_ * .035, p + t_ * .035, m + t_ * .045, m - t_ * .045, p + d * w - Vector((0, 0, .26 * w)), p + d * w - Vector((0, 0, .26 * w)) + t_ * .01]; F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 5, b + 4)]
        P = [c(q) for q in np.linspace(0, 1, 9)]; [cyl(x, y, .035, dk, .025, 6) for x, y in zip(P, P[1:])]
    mesh("fronds", V_, F=F, mat=lf, smooth=False); [ball("nut", top + Vector((.26 * math.cos(a), .26 * math.sin(a), -.22)), .15, dk, 16) for a in (.3, 1.7, 3.0, 4.4, 5.5)]
def pier(i):   # out into the sea along +y, 30 long, 2.6 wide, floor at 1.15
    wd_ = wood(); dk = flat_("pbark2", "#4d3a2c", .95); rg = np.random.default_rng(3); L = 30
    for k in range(int(L / .30)): y = k * .30; e = rg.uniform(-.07, .07); box_((-1.3 + e, y, 1.10 + rg.uniform(0, .02)), (1.3 + e, y + .26, 1.17 + rg.uniform(0, .02)), wd_, .01)
    [box_((x - .07, 0, .90), (x + .07, L, 1.10), wd_, .01) for x in (-1., 1.)]
    for k in range(11):
        y = .4 + k * 2.92; [cyl((x, y, -3), (x, y, 2.05 if k % 2 == 0 else 1.5), .12, wd_, .11, 12) for x in (-1.32, 1.32)]; box_((-1.4, y - .07, .72), (1.4, y + .07, .90), wd_, .01)
        if k % 2 == 0 and k < 10: [[cyl((x, y + 5.84 * a, 1.95 - 1.5 * a * (1 - a)), (x, y + 5.84 * b, 1.95 - 1.5 * b * (1 - b)), .022, dk, seg=6) for a, b in zip(np.linspace(0, 1, 9), np.linspace(0, 1, 9)[1:])] for x in (-1.32, 1.32)]
        if k in (1, 5, 9): x = -1.32; cyl((x, y, 1.4), (x, y, 3.3), .06, dk, seg=10); cyl((x, y, 3.25), (x + .5, y, 3.25), .035, dk, seg=8); cyl((x + .5, y, 3.25), (x + .5, y, 3.05), .012, dk, seg=5); ball("lan", (x + .5, y, 2.90), .15, m_glow("#ffb45a", 5.5), 20); cyl((x + .5, y, 3.02), (x + .5, y, 3.08), .11, dk, .05, 14)
def boat(i):   # a small sailing boat, sail rolled in. Front to +y
    wt = flat_("boatw", "#d9d2c4", .6); rd = flat_("boatr", "#a33a2c", .6); wd_ = wood(); V_ = []; S = 15
    for y, w, z0, z1 in ((-2.6, .75, .10, .78), (-1.6, 1.0, -.10, .74), (0, 1.12, -.18, .76), (1.4, .92, -.12, .86), (2.4, .46, .10, 1.0), (3.0, .03, .5, 1.12)): V_ += [(w * math.sin(a), y, z1 - (z1 - z0) * math.cos(a) ** .8) for a in np.linspace(-math.pi / 2, math.pi / 2, S)]
    o = mesh("hull", V_, F=[(r * S + j, r * S + j + 1, (r + 1) * S + j + 1, (r + 1) * S + j) for r in range(5) for j in range(S - 1)], mat=rd, smooth=True); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .07; [box_((-w, y - .16, .55), (w, y + .16, .60), wd_, .01) for y, w in ((-1.6, .95), (-.2, 1.05), (1.2, .9))]; mesh("back", [(-.75, -2.6, .78), (.75, -2.6, .78), (.45, -2.6, .15), (-.45, -2.6, .15)], F=[(0, 1, 2, 3)], mat=wt, smooth=False)
    cyl((0, .7, 0), (0, .7, 5.4), .06, wd_, .04, 12); cyl((0, .6, 1.5), (0, -2.3, 1.7), .045, wd_, seg=10); cyl((0, .4, 1.62), (0, -2.1, 1.82), .15, wt, .09, 14); [cyl((0, .7, 5.3), p, .010, wd_, seg=4) for p in ((0, 2.95, 1.1), (-1.05, 0, .8), (1.05, 0, .8), (0, -2.55, .8))]; mesh("flag", [(0, .7, 5.35), (0, .1, 5.2), (0, .1, 4.98), (0, .7, 5.0)], F=[(0, 1, 2, 3)], mat=rd, smooth=False)
def hut(i):   # a hut on posts with a straw roof and warm light. Its front looks to +y
    wd_ = wood(); dk = flat_("pbark2", "#4d3a2c", .95); st_ = once("straw", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(n.obj(), (6., 6., .8)), Scale=1.4, Detail=6.).outputs[0], lin("#6d5030"), lin("#d0a865")), Roughness=1., Normal=n("Bump", Strength=1., Distance=.10, Height=n("TexNoise", Vector=n.scale(n.obj(), (9., 9., 1.)), Scale=1.4, Detail=6.).outputs[0]).outputs[0])))(N("straw"))); wm = m_glow("#ffb765", 3.2)
    [cyl((x, y, -1), (x, y, 3.3), .11, wd_, seg=12) for x in (-2.6, 0, 2.6) for y in (-1.8, 1.8)]; [box_((-2.9, -2.1 + .3 * k, .62), (2.9, -1.84 + .3 * k, .70), wd_, .01) for k in range(17)]; [box_((-2.6, -1.86, .7 + .27 * k), (2.6, -1.76, .94 + .27 * k), wd_, .01) for k in range(9)]; [box_((s * 2.6 - .05, -1.8, .7 + .27 * k), (s * 2.6 + .05, 1.8, .94 + .27 * k), wd_, .01) for s in (-1, 1) for k in range(4)]; box_((-2.6, 1.55, 1.62), (1.0, 2.05, 1.72), wd_, .02); [box_((-2.6, 1.76, .7 + .27 * k), (1.0, 1.84, .94 + .27 * k), wd_, .01) for k in range(3)]
    for z, w, d_, h in ((3.05, 3.7, 3.0, 1.5), (3.75, 2.9, 2.2, 1.35)): P = [(-w, -d_, z), (w, -d_, z), (w, d_, z), (-w, d_, z), (-w * .55, 0, z + h), (w * .55, 0, z + h)]; mesh("roof", P, F=[(0, 1, 5, 4), (2, 3, 4, 5)], mat=st_, smooth=False); mesh("roof2", P, F=[(1, 2, 5), (3, 0, 4)], mat=st_, smooth=False); mesh("under", [P[0], P[1], P[2], P[3]], F=[(0, 1, 2, 3)], mat=dk, smooth=False)
    rg = np.random.default_rng(2); [cyl((x, s * 3.0, 3.08), (x + rg.uniform(-.06, .06), s * 3.12, 2.72 - rg.uniform(0, .16)), .035, st_, .01, 4) for s in (-1, 1) for x in np.arange(-3.7, 3.7, .10)]; [ball("lan", (x, 1.5, 2.55), .16, wm, 18) for x in (-1.8, -.3, 1.4)]; [cyl((x, 1.5, 2.6), (x, 1.5, 3.2), .012, dk, seg=5) for x in (-1.8, -.3, 1.4)]; [box_((-2.0 + .9 * k, -1.74, 1.7), (-1.55 + .9 * k, -1.68, 2.2), wm, .02) for k in range(5)]
    box_((1.5, 1.8, .2), (2.5, 2.5, .34), wd_, .01); [cyl((x, 1.7, .70), (x, 1.7, .70 + h), .10, flat_(c, k, .5), .07, 14) for x, h, c, k in ((-2.2, 1.3, "bt0", "#2f7f7a"), (-1.9, 1.25, "bt1", "#c9533a"))]
def light_(i):   # a lighthouse on a rock in the sea
    wt = flat_("lhw", "#e6dfd2", .6); rd = flat_("boatr", "#a33a2c", .6); dk = flat_("dkm", "#30353a", .5, .5); spin((0, 0, 0), [(26, -6), (21, 2), (15, 5), (9, 8), (0, 9)], flat_("lrock", "#4b4038", .95), 13)
    for k in range(6): r0, r1 = 4.2 - .32 * k, 4.2 - .32 * (k + 1); cyl((0, 0, 8 + 5 * k), (0, 0, 13 + 5 * k), r0, (wt, rd)[k % 2], r1, 40)
    cyl((0, 0, 38), (0, 0, 38.7), 3.5, dk, seg=40); cyl((0, 0, 38.7), (0, 0, 42.2), 1.7, m_glow("#ffd68a", 7.), seg=28); [cyl((1.8 * math.cos(a), 1.8 * math.sin(a), 38.7), (1.8 * math.cos(a), 1.8 * math.sin(a), 42.2), .09, dk, seg=6) for a in np.arange(0, TAU, TAU / 8)]; spin((0, 0, 42.2), [(2.4, 0), (1.5, 1.4), (.2, 2.4), (0, 3.4)], rd, 32); box_((7, -4, 6.5), (14, 3, 11), wt, .1); mesh("lr", [(6.5, -4.6, 11), (14.5, -4.6, 11), (14.5, -.5, 13.6), (6.5, -.5, 13.6), (14.5, 3.6, 11), (6.5, 3.6, 11)], F=[(0, 1, 2, 3), (3, 2, 4, 5)], mat=rd, smooth=False); [box_((x, -4.06, 8.2), (x + 1.1, -3.98, 9.6), m_glow("#ffb765", 3.2), 0) for x in (8, 11.4)]
def castle(i):   # a small castle of sand with three points, like the crown
    import desert; sd = desert.m_sand(); T = [(-.30, .18, .30, .11), (.30, .18, .30, .11), (0, -.22, .36, .12), (0, .06, .52, .15)]
    spin((0, 0, -.03), [(.74, 0), (.62, .08), (.50, .11), (0, .12)], sd, 40)
    for x, y, h, r in T: cyl((x, y, .06), (x, y, .06 + h), r * 1.1, sd, r * .92, 28); spin((x, y, .06 + h), [(r * .80, 0), (r * .5, r * 1.0), (0, r * 2.1)], sd, 28); [box_((x + r * .92 * math.cos(a) - .022, y + r * .92 * math.sin(a) - .022, .05 + h), (x + r * .92 * math.cos(a) + .022, y + r * .92 * math.sin(a) + .022, .10 + h), sd, .006) for a in np.arange(0, TAU, TAU / 9)]
    for (x, y, *_), (X, Y, *_2) in zip(T[:3], T[1:3] + T[:1]): d = Vector((X - x, Y - y, 0)); n_ = Vector((-d.y, d.x, 0)).normalized() * .035; mesh("w", [Vector((x, y, .05)) + n_, Vector((X, Y, .05)) + n_, Vector((X, Y, .24)) + n_, Vector((x, y, .24)) + n_, Vector((x, y, .05)) - n_, Vector((X, Y, .05)) - n_, Vector((X, Y, .24)) - n_, Vector((x, y, .24)) - n_], F=[(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7)], mat=sd, smooth=False)
    cyl((0, .06, .8), (0, .06, 1.02), .008, flat_("pbark2", "#4d3a2c", .95), seg=6); mesh("fl", [(0, .06, 1.01), (.13, .06, .965), (0, .06, .92)], F=[(0, 1, 2)], mat=flat_("boatr", "#a33a2c", .6), smooth=False)
def lamps(P):   # a line of small warm lamps between two palms
    dk = flat_("pbark2", "#4d3a2c", .95); a, b = Vector(P[0]), Vector(P[1]); L = (b - a).length; at = lambda q: a.lerp(b, q) - Vector((0, 0, .55 * L * .22 * 4 * q * (1 - q))); Q = np.linspace(0, 1, 25); [cyl(at(x), at(y), .012, dk, seg=5) for x, y in zip(Q, Q[1:])]; [ball("sl", at(q) - Vector((0, 0, .10)), .075, m_glow(("#ffbe6a", "#ff8a6a", "#ffd98a")[k % 3], 6.), 14) for k, q in enumerate(np.linspace(.06, .94, 11))]
def make():
    S = lambda f, i, x, y, rz=0., s=1., z=None: copy(shape(f"be{f.__name__}{i}", lambda: f(i)), (x, y, ground(x, y) if z is None else z), rz, s, name="beach")
    for i, x, y, rz, s in ((0, 3.6, -35, 200, .62), (1, -4.4, -38, 250, .66), (2, -9.4, -34, 330, .74), (3, -13.5, -40, 20, .72), (1, -17.5, -36, 100, .66), (0, 7.5, -42, 340, .8), (2, 12, -34, 20, .9), (3, 18, -40, 140, 1.), (0, -23, -44, 220, 1.), (1, -28, -38, 60, 1.), (2, -7, -50, 80, .9), (3, 1.5, -52, 10, .9), (0, 7.8, -2.6, 200, .60), (2, 9.6, -5.0, 10, .72)): S(palm2, i, x, y, rz, s, ground(x, y) - .1)
    S(hut, 0, -.2, -38, 4); S(pier, 0, -8.6, -4.2, 3, 1., 0.); S(boat, 0, -5.9, 16.5, 14, 1., -.05); S(light_, 0, 150, 330, 200, 1., -1.); S(castle, 0, 2.3, -6.9, 30)
    lamps(((-4.4, -38, ground(-4.4, -38) + 4.4), (-9.6, -34, ground(-9.4, -34) + 3.7))); lamps(((-9.6, -34, ground(-9.4, -34) + 3.6), (-13.5, -40, ground(-13.5, -40) + 4.6)))
    for i, (x, y, s) in enumerate(((8.2, 1.2, 1.5), (9.6, 2.6, 2.1), (11.6, 1.8, 1.7), (13.5, 3.4, 2.6), (7.2, 3.6, 1.1), (-12.6, .5, 1.6), (-14.2, 2.4, 2.4))): put(("boulder_01", "rock_07")[i % 2], (x, y, max(-.3, ground(x, y)) - .25), i * 71, s)
def night():   # the light of the lamps
    for at, e in (((-.2, -36.6, ground(0, -37) + 2.6), 260), ((-9.4, -1.0, 2.8), 60), ((-9.9, 10.6, 2.8), 60), ((-7, -35.5, ground(-7, -36) + 3.2), 140)): l = bpy.data.lights.new("bl", "POINT"); l.energy = e; l.color = (1, .62, .30); l.shadow_soft_size = .3; o = bpy.data.objects.new("bl", l); bpy.context.scene.collection.objects.link(o); o.location = at
# ---- clouds
def m_cloud(name="cumulus", col=(.80, .84, .95, 1)): return once(name, lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=col, Roughness=1., Specular_IOR_Level=0., Subsurface_Weight=.55, Subsurface_Radius=(1., 1., 1.), Subsurface_Scale=.10, Normal=n("Bump", Strength=.35, Distance=.05, Height=n("TexNoise", Vector=n.obj(), Scale=7., Detail=9., Roughness=.65).outputs[0]).outputs[0])))(N(name)))
CL = {}
def cumulus(i, mat=None):   # one puffy cloud, about 2 wide. Many balls melted into one, then made rough
    if i in CL: return CL[i]
    rg = np.random.default_rng(900 + i); tex = []; bpy.ops.object.select_all(action="DESELECT"); L = []
    for sc in (.42, .15): q = bpy.data.textures.new("cu", "CLOUDS"); q.noise_scale = sc; q.noise_depth = 3; tex.append(q)
    w = (1., .8, 1.15, .7, .95, 1.2)[i]
    for k in range(46):
        a = rg.uniform(0, TAU); d = rg.random() ** .6; x, y = w * d * math.cos(a), .72 * w * d * math.sin(a); top = (1 - d ** 1.6) * (.75, .95, .5, 1.1, .7, .45)[i]; z = top * rg.random() ** .7; r = rg.uniform(.16, .34) * (1.1 - .45 * d); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, z)); L.append(bpy.context.object)
    [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .026; m = o.modifiers.new("s", "SMOOTH"); m.factor = .5; m.iterations = 4
    for q, s in zip(tex, (.26, .11)): m = o.modifiers.new("d", "DISPLACE"); m.texture = q; m.strength = s; m.mid_level = .45; m.texture_coords = "LOCAL"
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.materials.clear(); me.materials.append(mat or m_cloud()); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.use_fake_user = True; bpy.data.objects.remove(o); CL[i] = me; return me
def cloud(i, at, s, rz=0., name="cloud"): o = bpy.data.objects.new(name, cumulus(i)); bpy.context.scene.collection.objects.link(o); o.location = at; o.scale = s if isinstance(s, tuple) else (s, s, s * .85); o.rotation_euler = (0, 0, rz); return o
def cloudsea(z=-46.):   # a floor of clouds up to the horizon, with towers here and there
    rg = np.random.default_rng(12)
    for r in range(26):
        y = -80 + 26 * r * (1 + r * .035); n = int(12 + r * .9)
        for k in range(n):
            x = (k + .5 * (r % 2) - n / 2) / n * (440 + 2.3 * max(0, y + 80)) + rg.uniform(-14, 14); s = rg.uniform(30, 52) * (1 + max(0, y) / 900); cloud(int(rg.integers(0, 6)), (x, y + rg.uniform(-10, 10), z - rg.uniform(4, 22)), (s * 1.25, s * 1.25, s * rg.uniform(.7, 1.05)), rg.uniform(0, TAU))
    for x, y, s in ((-260, 520, 120), (300, 600, 150), (-420, 760, 190), (90, 900, 150), (520, 880, 210), (-150, 1050, 190), (-120, 250, 60), (170, 300, 70)): cloud(int(rg.integers(0, 6)), (x, y, z - 12), (s, s, s * 1.15), rg.uniform(0, TAU))
def daycloud(i):   # the same cloud with its own bright paint, for the noon sky
    if ("day", i) not in CL: me = cumulus(i).copy(); m = m_cloud("cumulusday", (.92, .93, .95, 1)); b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (.80, .88, 1., 1); b.inputs["Emission Strength"].default_value = .38; me.materials.clear(); me.materials.append(m); me.use_fake_user = True; CL["day", i] = me
    return CL["day", i]
def horizonclouds(rg_=5):   # white towers over the sea, far away
    rg = np.random.default_rng(rg_)
    for k in range(34): w = rg.uniform(70, 200); o = cloud(int(rg.integers(0, 6)), (rg.uniform(-1500, 1500), rg.uniform(1250, 1500), (40, 150, 280)[k % 3] + rg.uniform(-20, 20)), (w * 1.35, w, w * .95), rg.uniform(-.5, .5), "hcloud"); o.data = daycloud(int(rg.integers(0, 6))); o.visible_diffuse = o.visible_shadow = False
