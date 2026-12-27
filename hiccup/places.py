"""More places and things of film 2: farm, beach, sea, the time of the dinosaurs, the young solar system, the old space machine, and every small thing that flies around."""
from world import *; import world as wd
from sets import m_sea, m_hill
HERE = os.path.dirname(os.path.abspath(__file__)); A_ = np.array
def js(at, rot=(0, 0, 0), k=1.): S = Matrix.Diagonal((*(k if hasattr(k, "__len__") else (k, k, k)), 1)); R = Matrix.Rotation(rot[0], 4, "X") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[2], 4, "Z"); return UP @ Matrix.Translation(at) @ R @ S @ UP.inverted()   # a place in the space of the shot list
def bag(f):   # everything that f makes
    b = set(bpy.data.objects); f(); return [o for o in bpy.data.objects if o not in b]
KEEP = {}
def thing(name, make, M):   # made once, then only copied and moved
    if name not in KEEP:
        L = bag(make); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); KEEP[name] = []
        for o in L:
            if o.type != "MESH": continue
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.use_fake_user = True; KEEP[name].append((me, o.matrix_world.copy()))
        [bpy.data.objects.remove(o) for o in L]
    out = []
    for me, m in KEEP[name]: o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = M @ m; out.append(o)
    return out
def grown(parts, vox, mat, soft=8, name="grown"):   # soft body from balls and cones: (from, to, r1, r2) or (middle, (rx, ry, rz)), melted together
    bm = bmesh.new()
    for p in parts:
        if len(p) == 2: bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1, matrix=Matrix.Translation(p[0]) @ Matrix.Diagonal((*p[1], 1)))
        else:
            a, b, r1, r2 = Vector(p[0]), Vector(p[1]), p[2], p[3]; n = max(2, int((b - a).length / (min(r1, r2) * .35)))
            for i in range(n + 1): bmesh.ops.create_icosphere(bm, subdivisions=2 if n > 12 else 3, radius=r1 + (r2 - r1) * i / n, matrix=Matrix.Translation(a.lerp(b, i / n)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vox; s = o.modifiers.new("s", "SMOOTH"); s.factor = .6; s.iterations = soft; bpy.context.view_layer.update(); q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q.materials.clear(); q.materials.append(mat); q.polygons.foreach_set("use_smooth", np.full(len(q.polygons), True)); o.modifiers.clear(); o.data = q; return o
def hide(c1, c2, sc_, bump=.6, belly=None, wet=.45):   # skin of an animal: folds, warts, darker back
    n = N("hide"); o = n.obj(); x, y, z = n.xyz(o); a = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=o, Scale=sc_).outputs[0]; b = n("TexNoise", Vector=o, Scale=sc_ * .22, Detail=9., Roughness=.65).outputs[0]; c = n.mix(n.rng(b, .35, .65), lin(c1), lin(c2)); c = n.mix(n.rng(a, .0, .09, .30, 0.), c, (.02, .018, .014, 1))
    if belly: c = n.mix(n.rng(n.xyz(n("NewGeometry").outputs["Normal"])[2], .15, -.75), c, lin(belly))
    return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=wet, Subsurface_Weight=.08, Subsurface_Radius=(1, .4, .3), Subsurface_Scale=.02, Normal=n("Bump", Strength=bump, Distance=.25 / sc_, Height=n.math("ADD", n.rng(a, 0., .16), n.math("MULTIPLY", b, 1.2))).outputs[0]))
# ---- animals
def pig():
    m = once("pighide", lambda: hide("#d99a92", "#c27f78", 95., .22, None, .5)); H_ = (0, -.62, .60)
    grown([((0, .02, .50), (.265, .47, .255)), ((0, -.40, .55), (.20, .20, .20)), ((0, -.56, .54), (.17, .17, .165)), ((0, -.62, .50), (0, -.79, .47), .095, .078)] + [((x, y, .34), (x, y - .01, .06), .085, .052) for x in (-.14, .14) for y in (-.28, .33)] + [((x, -.50, .69), (x * 1.75, -.60, .78), .060, .022) for x in (-.095, .095)] + [((0, .46, .58), (.03, .56, .62), .02, .014), ((.03, .56, .62), (-.02, .60, .57), .014, .010)], .016, m, 6)
    for x in (-.03, .03): bpy.ops.mesh.primitive_uv_sphere_add(radius=.013, location=(x, -.862, .475), scale=(1, .4, 1.3)); bpy.context.object.data.materials.append(plain_("#7a3f3c", .6))
    for x in (-.088, .088): bpy.ops.mesh.primitive_uv_sphere_add(radius=.024, location=(x, -.700, .60)); bpy.context.object.data.materials.append(plain_("#0c0a0a", .06, 0., 1.)); bpy.ops.object.shade_smooth()
    for x in (-.14, .14):
        for y in (-.29, .32): cyl((x, y, 0), (x, y, .065), .046, plain_("#4a302a", .5), .052, 20, .008)
DN = {}
def dinosaur(at, rz, s, rise, t):   # our own long-necked giant; its neck is bent anew for every picture
    if "P" not in DN:
        L = 11.; o = grown([((0, 0, 4.4), (3.3, 1.65, 1.75)), ((1.7, 0, 4.9), (1.9, 1.35, 1.45)), ((-2., 0, 4.3), (1.7, 1.3, 1.4)), ((2.6, 0, 5.3), (5.4, 0, 5.5), 1.05, .66), ((5.4, 0, 5.5), (3.0 + L, 0, 5.5), .66, .36), ((3.0 + L, 0, 5.5), (3.9 + L, 0, 5.42), .40, .44), ((3.9 + L, 0, 5.40), (4.65 + L, 0, 5.25), .40, .24), ((-3., 0, 4.3), (-7., 0, 3.3), .95, .42), ((-7., 0, 3.3), (-13., 0, 2.5), .42, .06)] + [((x, y * 1.05, 3.9), (x + .12, y * 1.12, 2.0), .80 if x > 0 else .86, .50) for x in (1.9, -1.75) for y in (-1, 1)] + [((x + .12, y * 1.12, 2.0), (x, y * 1.12, .30), .50, .46) for x in (1.9, -1.75) for y in (-1, 1)], .115, hide("#77805c", "#4f5c4a", 10., .55, "#a99a78", .6), 5, "dino"); n = len(o.data.vertices); P = np.empty(n * 3); o.data.vertices.foreach_get("co", P); DN.update(P=P.reshape(-1, 3), me=o.data, L=L); o.data.use_fake_user = True; bpy.data.objects.remove(o)
    P = DN["P"].copy(); x0 = 3.6; k = np.linspace(0, 13.5, 160); th = (.10 + .98 * rise) * np.clip(k / 3.2, 0, 1) - (.55 + .75 * rise) * np.clip((k - 6.2) / 4.6, 0, 1) + .05 * math.sin(t * .9) * np.clip(k / 6, 0, 1); yaw = .10 * math.sin(t * .6) + .30 * rise; d = k[1] - k[0]; cx = np.concatenate([[0], np.cumsum(np.cos(th[:-1])) * d]); cz = np.concatenate([[0], np.cumsum(np.sin(th[:-1])) * d]); f = P[:, 0] > x0; q = P[f]; s_ = q[:, 0] - x0; T_ = np.interp(s_, k, th); h = q[:, 2] - 5.5; X = np.interp(s_, k, cx) - np.sin(T_) * h; Z = np.interp(s_, k, cz) + np.cos(T_) * h; a = yaw * np.clip(s_ / 10, 0, 1); P[f] = np.stack([x0 + X, q[:, 1] + X * np.sin(a), 5.5 + Z], 1)
    f = P[:, 0] < -4; P[f, 1] += .10 * (-4 - P[f, 0]) ** 1.35 * np.sin(t * .7 - (P[f, 0] + 4) * -.25) * .6; me = DN["me"].copy(); me.vertices.foreach_set("co", P.ravel()); me.update(); o = bpy.data.objects.new("dino", me); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Scale(s, 4)
    hd = (3.6 + np.interp(10.8, k, cx), np.interp(10.8, k, cz) + 5.5); th1 = float(np.interp(10.8, k, th)); ya = yaw
    for sd in (-1, 1): e = cyl((0, 0, 0), (0, .02, 0), .01, plain_("#120d08", .05, 0., 1.)); bpy.data.objects.remove(e); bpy.ops.mesh.primitive_uv_sphere_add(radius=.085); e = bpy.context.object; e.data.materials.append(plain_("#120d08", .05, 0., 1.)); bpy.ops.object.shade_smooth(); e.matrix_world = o.matrix_world @ Matrix.Translation((hd[0] - math.sin(th1) * .12, (hd[0] - 3.6) * math.sin(ya) + sd * .385, hd[1] + math.cos(th1) * .12))
# ---- small things
def probe():   # an old space machine: big dish, box with ten sides, a long arm. Our own shape
    wh = plain_("#e9e6de", .35, 0., .2); gold = once("foil", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin("#c98f2e"), Metallic=1., Roughness=.24, Normal=n("Bump", Strength=.8, Distance=.02, Height=n("TexVoronoi", Vector=n.obj(), Scale=17.).outputs[0]).outputs[0])))(N("foil"))); dk = plain_("#25262b", .5, .4); st = plain_("#b9bec8", .25, 1.)
    P = [(r, .30 * (r / 1.35) ** 2 * 1.5 + .42) for r in np.linspace(.0, 1.35, 16)]; o = spin((0, 0, 0), P + [(r, z + .03) for r, z in P[::-1]], wh, 72); [cyl((.95 * math.cos(a), .95 * math.sin(a), .64), (0, 0, 1.42), .012, st, seg=8) for a in (0.4, 2.5, 4.6)]; spin((0, 0, 1.36), [(0, 0), (.13, .02), (.16, .10), (0, .12)], dk, 32); cyl((0, 0, .40), (0, 0, .62), .16, dk, .08, 24)
    cyl((0, 0, -.02), (0, 0, .40), .72, gold, seg=10, bev=.02); [box_((.70 * math.cos(a) - .12, .70 * math.sin(a) - .12, .06), (.70 * math.cos(a) + .12, .70 * math.sin(a) + .12, .34), dk, .01) for a in np.arange(.3, 6.2, 1.256)]; cyl((.62, .28, .19), (.66, .30, .19), .17, plain_("#e0b04a", .15, 1.), seg=48)
    def truss(a, b, w, n):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 0, 1))).normalized() * w; v = d.cross(u); C = [u, (-u * .5 + v * .87), (-u * .5 - v * .87)]; [cyl(a + c, b + c, .008, st, seg=6) for c in C]
        for i in range(n): p, q = a.lerp(b, i / n), a.lerp(b, (i + 1) / n); [cyl(p + C[j], q + C[(j + 1) % 3], .005, st, seg=5) for j in range(3)]
    truss((-.7, 0, .2), (-3.6, .3, -.1), .06, 16); truss((.7, .1, .2), (2.1, .5, .0), .07, 8); box_((2.05, .28, -.25), (2.45, .72, .2), dk, .02); cyl((2.25, .28, .05), (2.25, .10, .05), .08, st, seg=24); cyl((2.36, .30, -.12), (2.36, .16, -.12), .06, st, seg=24); [cyl((-.3, -.6, .1), e, .012, st, seg=8) for e in ((-1.9, -3.2, .5), (1.6, -3.3, .3))]; truss((0, -.6, 0), (.4, -2.0, -.7), .06, 8); [cyl((.4 + .1 * i, -2.0 - .32 * i, -.7 - .12 * i), (.48 + .1 * i, -2.26 - .32 * i, -.8 - .12 * i), .14, gold if i % 2 else dk, seg=20, bev=.01) for i in range(3)]
def spoon(): m = plain_("#d5d9e0", .10, 1.); o = spin((0, 0, 0), [(0, -.010), (.016, -.008), (.0225, 0), (.0215, .001), (.015, -.006), (0, -.0075)], m, 40); o.scale = (1.55, 1., 1.); o.location = (.075, 0, 0); cyl((.045, 0, 0), (-.10, 0, .012), .0040, m, .0065, 16, .001)
def toast():
    crumb = once("crumb", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(n("TexNoise", Vector=n.obj(), Scale=28., Detail=8.).outputs[0], .35, .65), lin("#e2a75a"), lin("#a8621f")), Roughness=.9, Normal=n("Bump", Strength=.9, Distance=.006, Height=n("TexVoronoi", Vector=n.obj(), Scale=70.).outputs[0]).outputs[0])))(N("crumb"))); crust = plain_("#7a3f14", .7); pr = [(-.085, -.09), (.085, -.09), (.09, .04), (.105, .075), (.085, .105), (.03, .112), (-.03, .112), (-.085, .105), (-.105, .075), (-.09, .04)]
    for k, h, m in ((1., .012, crust), (.93, .0145, crumb)): P = [(x * k, z * k, s * h) for s in (-1, 1) for x, z in pr]; n = len(pr); o = mesh("toast", P, F=None, tri=[(0, i + 1, i) for i in range(1, n - 1)] + [(n, n + i, n + i + 1) for i in range(1, n - 1)] + [q for i in range(n) for q in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))], mat=m, smooth=False); b = o.modifiers.new("b", "BEVEL"); b.width = .006; b.segments = 3
def crumbs(): rg = np.random.default_rng(3); [bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.003 + .005 * rg.random(), location=rg.normal(0, .08, 3)) or bpy.context.object.data.materials.append(plain_("#a8621f", .8)) for _ in range(14)]
def tile(col): return lambda: box_((-.45, -.45, -.45), (.45, .45, .45), once(("tile", col), lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin(col), Roughness=.28, Coat_Weight=.8, Emission_Color=lin(col), Emission_Strength=.28)))(N("tile"))), .10)
def coffee(M, k, t):   # a wobbling ball of coffee
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.); o = bpy.context.object; n = len(o.data.vertices); P = np.empty(n * 3); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); x, y, z = P.T; P = P * (1 + .10 * np.sin(3 * x + t * 6) * np.cos(2 * z + t * 4) + .07 * np.sin(4 * y - t * 7) + .05 * np.cos(5 * z + 3 * x + t * 9))[:, None]; o.data.vertices.foreach_set("co", P.ravel()); bpy.ops.object.shade_smooth(); o.data.materials.append(once("coffee", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.13, .040, .010, 1), Roughness=.05, Coat_Weight=1., Subsurface_Weight=.2, Subsurface_Radius=(1, .4, .1), Subsurface_Scale=.05)))(N("coffee")))); o.matrix_world = M; return [o]
ROCK = [("moon_rock_02", 7.), ("moon_rock_03", 15.), ("boulder_01", 1.1)]
def prop(name, at, rot, k, t):
    if name.startswith("rock"): n, f = ROCK[int(name[4:]) % 3]; S = Matrix.Diagonal((*k, 1)); R = Matrix.Rotation(rot[0], 4, "X") @ Matrix.Rotation(rot[2], 4, "Z"); M = UP @ Matrix.Translation(at) @ S @ R @ UP.inverted() @ Matrix.Scale(f, 4); L = put(n); [setattr(o, "matrix_world", M @ o.matrix_world) for o in L]; return L
    if name == "coffee": return coffee(js(at, rot, k), k, t)
    if name == "spoon": return thing(name, spoon, js(at, rot, A_(k) * 1.5))
    f = dict(pig=pig, probe=probe, toast=toast, crumbs=crumbs, tileR=tile("#ff5a4a"), tileY=tile("#ffc22e"), tileG=tile("#3fe07a"))[name]; return thing(name, f, js(at, rot, k))
def note():   # a paper dollar of our own: only a number and a smile
    im = Im.new("RGB", (700, 320), "#dfe8cf"); d = ImageDraw.Draw(im); g = "#3f7a4c"; d.rectangle((18, 18, 682, 302), outline=g, width=9); d.rectangle((36, 36, 664, 284), outline=g, width=3); d.ellipse((250, 60, 450, 260), outline=g, width=8); d.ellipse((310, 125, 330, 150), fill=g); d.ellipse((370, 125, 390, 150), fill=g); d.arc((300, 130, 400, 220), 20, 160, fill=g, width=8); [d.text(p, "1", font=font(110), fill=g, anchor="mm") for p in ((115, 160), (585, 160))]; return pic_mat(im, .85)
def pay(k, left, cam, t):   # two dollars on his table, and the coffee
    m = once("note", note); T = Vector((-1.06, -1.12, .690)); mug = [(0, .003), (.036, .003), (.040, .012), (.042, .095), (.038, .095), (.036, .014), (0, .012)]; te = plain_("#1f7f78", .2, 0., 1.)
    for i in range(2): a = .5 + .5 * i; h = (1 - min(1, k * 1.3)) * .22; c, s_ = math.cos(a), math.sin(a); o = mesh("note", [(x * c - y * s_, x * s_ + y * c, .004 * math.sin(x * 40 + i) + .003 * i) for y in (-.033, .033) for x in np.linspace(-.072, .072, 9)], F=[(j, j + 1, j + 10, j + 9) for j in range(8)], uv=[(x, y) for y in (0, 1) for x in np.linspace(0, 1, 9)], mat=m); o.location = T + Vector((.13 + .05 * i, -.12 + .03 * i + -.1 * h, .004 + h))
    if left:
        c = T + Vector((-.02, .06, 0)); spin(c, [(0, 0), (.05, 0), (.075, .010), (.075, .014), (0, .008)], plain_("#f6f1e6", .2, 0., 1.), 40); spin(c + Vector((0, 0, .010)), [(r * 1.05, z * .8) for r, z in mug], te, 40); cyl(c + Vector((0, 0, .076)), c + Vector((0, 0, .078)), .037, plain_("#2a120a", .12)); steam(c + Vector((0, 0, .075)), cam, t, 1.5)
def mug(P):   # in June's right hand
    bpy.context.view_layer.update(); r = P["rig"]; M = r.matrix_world; a = M @ r.pose.bones["finger3-1.R"].head; b = M @ r.pose.bones["finger2-2.R"].tail; w = M @ r.pose.bones["wrist.R"].head; te = plain_("#1f7f78", .2, 0., 1.); f = (a - w).normalized(); d = (M @ r.pose.bones["finger2-1.R"].head - M @ r.pose.bones["finger5-1.R"].head).normalized(); n = f.cross(d); n = n if n.dot(b - a) > 0 else -n; c = a + n * .045 + f * .015; up = (d if d.z > 0 else -d); up = (up + Vector((0, 0, .5))).normalized() if up.z > .2 else up
    wt = plain_("#f6f1e6", .35); L = [spin((0, 0, 0), [(0, .003), (.036, .003), (.050, .130), (.052, .132), (.050, .136), (.047, .130), (.034, .010), (0, .010)], wt, 40), spin((0, 0, 0), [(.0365, .003), (.0375, .003), (.0412, .034), (.0402, .034)], te, 40), spin((0, 0, 0), [(.0486, .112), (.0496, .112), (.0514, .127), (.0504, .127)], te, 40), cyl((0, 0, .116), (0, 0, .118), .047, plain_("#2a120a", .12))]; X = Matrix.Translation(c - up * .065) @ up.to_track_quat("Z", "Y").to_matrix().to_4x4()   # a paper cup like his
    for o in L: o.matrix_world = X @ o.matrix_world
def frontwall():   # the door side of the cafe, seen from inside
    teal = plain_("#1f6f68", .38, 0., .4); brick = pbr("red_brick_03", .42, "#ffe2cc", .8, 1.45, (.55, .95), .8, .02); y = -7.3
    for a, b, c, d in ((-4.8, 0, -4.1, 3.7), (4.1, 0, 4.8, 3.7), (-4.8, 2.9, 4.8, 3.7), (-4.1, 0, -.85, .7), (.85, 0, 4.1, .7)): box_((a, y - .2, b), (c, y, d), brick, 0)
    for a, b in ((-4.1, -.85), (.85, 4.1)):
        for q in np.linspace(a, b, 4): box_((q - .04, y - .12, .7), (q + .04, y - .02, 2.9), teal, .006)
        for h in (.72, 2.2, 2.88): box_((a, y - .11, h - .04), (b, y - .03, h + .04), teal, .006)
    for q in (-.85, .85): box_((q - .07, y - .14, 0), (q + .07, y + .02, 2.9), teal, .006)
    box_((-.85, y - .12, 2.4), (.85, y - .02, 2.48), teal, .006); im = bpy.data.images.load(HERE + "/art/street-out.jpg", check_existing=True) if os.path.exists(HERE + "/art/street-out.jpg") else None; n = N("outside"); e = n("Emission", Color=n("TexImage", {"image": im}, Vector=n("TexCoord").outputs["UV"]).outputs[0] if im else (.8, .8, .7, 1), Strength=1.15); board((0, y - 4.5, 2.2), 14, 7.9, n.end(e), (-1, 0, 0)).visible_shadow = False; area("doorsun", (0, y + .3, 1.8), (0, 0, 1.0), 6., (1, .86, .66), 90)
def swing(a):   # the door itself
    teal = plain_("#1f6f68", .38, 0., .4); M = Matrix.Translation((-.78, -7.37, 0)) @ Matrix.Rotation(a, 4, "Z")
    for p, q in (((0, -.03, .02), (.13, .03, 2.38)), ((1.43, -.03, .02), (1.56, .03, 2.38)), ((0, -.03, .02), (1.56, .03, .75)), ((0, -.03, 2.22), (1.56, .03, 2.38)), ((0, -.03, 1.40), (1.56, .03, 1.47))): o = box_(p, q, teal, .008); o.matrix_world = M @ o.matrix_world
    o = box_((1.44, .03, 1.02), (1.50, .10, 1.20), plain_("#c9963f", .2, 1.), .01); o.matrix_world = M; o = board((.78, 0, 1.5), 1.35, 1.5, glass()); o.matrix_world = M @ o.matrix_world; o.visible_shadow = False
# ---- the places
def ground(tex, k, tint, val, size=400, z=0., sat=1., hills=0.):
    n = 120; q = np.sign(np.linspace(-1, 1, n)) * np.abs(np.linspace(-1, 1, n)) ** 2.2 * size; X, Y = np.meshgrid(q, q); r = np.hypot(X, Y); Z = z + hills * np.clip((r - 25) / 120, 0, 1) ** 1.3 * (np.sin(X * .021 + 1) * np.cos(Y * .017) + .6 * np.sin(X * .05 + Y * .03)); I = np.arange(n * n).reshape(n, n); return mesh("ground", np.stack([X, Y, Z], -1).reshape(-1, 3), F=np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4), mat=pbr(tex, k, tint, sat, val, (.6, .95), .6, .04))
def tufts(name, n, a, b, k, seed, no=None, part=None):
    rg = np.random.default_rng(seed)
    for _ in range(n):
        x, y = rg.uniform(a[0], b[0]), rg.uniform(a[1], b[1])
        if no and no(x, y): continue
        put(name, (x, y, 0), rg.uniform(0, 360), k * rg.uniform(.7, 1.3), part)
def farm():
    ph("leafy_grass"), ph("leafy_grass", "Rough"), ph("leafy_grass", "Displacement"); ground("leafy_grass", .35, "#b5d070", .85, 400, 0, 1.3, 5.); road = pbr("coast_sand_01", .35, "#d9b98e", 1.05, (.7, .95), .5, .03) if 0 else pbr("coast_sand_01", .35, "#d9b98e", .8, 1.05, (.7, .95), .5, .03); mesh("road", [(1.3 + .25 * math.sin(y * .3) + w, -12 + y, .012) for y in range(0, 70, 2) for w in (0, 2.4)], F=[(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(34)], mat=road)
    red = pbr("weathered_brown_planks", .32, "#d2452f", 1.1, 1.35, (.6, .9), .6, .01, 0., (0, math.pi / 2, 0)); wh = pbr("weathered_brown_planks", .5, "#fff6e4", .15, 2.3, (.6, .9), .4, .006); rf = pbr("weathered_brown_planks", .4, "#6f6a70", .3, .9, (.6, .95), .7, .012); dk = plain_("#15100d", .9); M = Matrix.Translation((-9.5, 17, 0)) @ Matrix.Rotation(-.42, 4, "Z"); K = Kit(Matrix(M @ Matrix.Diagonal((1, -1, 1, 1))))
    K.box((-4.5, -5.5, 0), (-1.6, 5.5, 5), red); K.box((1.6, -5.5, 0), (4.5, 5.5, 5), red); K.box((-1.6, -5.5, 3.4), (1.6, 5.5, 5), red); K.box((-1.6, -5.5, 0), (1.6, 4.6, 3.4), dk)
    for a, b in (((-1.75, 5.5, 0), (-1.55, 5.62, 3.5)), ((1.55, 5.5, 0), (1.75, 5.62, 3.5)), ((-1.75, 5.5, 3.35), (1.75, 5.62, 3.55)), ((-4.55, 5.5, 0), (-4.3, 5.60, 5)), ((4.3, 5.5, 0), (4.55, 5.60, 5)), ((-4.5, 5.5, 4.9), (4.5, 5.62, 5.1))): K.box(a, b, wh)
    for s_ in (-1, 1):   # the open doors
        x = s_ * 3.25; K.box((x - .80, 5.64, .1), (x + .80, 5.72, 3.35), red); [K.box((x - .82, 5.72, h), (x + .82, 5.77, h + .16), wh) for h in (.1, 1.65, 3.2)]; K.box((x - .09, 5.72, .1), (x + .09, 5.76, 4.0), wh, ((x, 0, 1.7), "Y", s_ * 26))
    K.end(.01); q = [(-5, 5), (-3.4, 7.6), (0, 8.9), (3.4, 7.6), (5, 5)]; P = [(x, y, z) for y in (-5.7, 5.55) for x, z in [(-4.5, 5), (-3.2, 7.45), (0, 8.65), (3.2, 7.45), (4.5, 5)]]; mesh("gable", P, F=None, tri=[(0, 1, 2), (0, 2, 3), (0, 3, 4), (5, 7, 6), (5, 8, 7), (5, 9, 8)], mat=red, M=M @ Matrix.Diagonal((1, -1, 1, 1)), smooth=False)
    for (x0, z0), (x1, z1) in zip(q[:-1], q[1:]): o = mesh("roof", [(x0, 6.1, z0), (x1, 6.1, z1), (x1, -6.1, z1), (x0, -6.1, z0)], F=[(0, 1, 2, 3)], mat=rf, M=M @ Matrix.Diagonal((1, -1, 1, 1)), smooth=False); s_ = o.modifiers.new("s", "SOLIDIFY"); s_.thickness = .14; s_.offset = 0
    K = Kit(M @ Matrix.Diagonal((1, -1, 1, 1))); K.box((-.7, 5.5, 6.0), (.7, 5.62, 7.2), wh); K.box((-.55, 5.6, 6.12), (.55, 5.66, 7.08), dk); K.end(.01)
    F = Kit(Matrix.Identity(4)); [F.box((-14 + i * 1.7, 5.34, 0), (-13.86 + i * 1.7, 5.48, 1.15), wh) for i in range(20)]; [F.box((-14, 5.30, h), (18.5, 5.35, h + .13), wh) for h in (.42, .82)]; F.end(.008)
    tufts("grass_medium_01", 260, (-9, -4), (9, 9), 1.0, 3, lambda x, y: .9 < x < 4.3 or (abs(x + .3) < .35 and abs(y - 1.1) < .4)); tufts("shrub_03", 7, (-12, 5.8), (0, 7), .8, 5); put("wine_barrel_01", (-3.2, 4.4, 0), 0, 1.1); put("wooden_bucket_01", (-1.7, 2.2, 0), 30, 1.1); put("wooden_crate_01", (-4.2, 4.3, 0), 20, 1.); put("dead_tree_trunk", (4.9, 3.0, .05), 160, 1.); [put("island_tree_02", (x, y, 0), x * 40, k) for x, y, k in ((-26, 40, 2.4), (-17, 52, 2.8), (13, 47, 2.6), (24, 36, 2.2), (34, 55, 3.), (4, 66, 3.))]
    world("kloofendal_48d_partly_cloudy_puresky", rot=2.2, light=1.0, show=.95, sat=1.15); sun((.50, .62, -.62), 5., (1, .85, .62), .7)
def fields():   # the last houses, then grass
    wd.street(False); z = .16
    for s_, y, f, c, q in ((-1, -59.16, 3, "#f3dfb8", 4), (1, -60.16, 3, "#e8b7a6", 9)): wd.house(Matrix(((1, 0, 0, -11.2 if s_ < 0 else 5.02), (0, -1, 0, y - .32), (0, 0, 1, z - .02), (0, 0, 0, 1))), 6.2, f, c, q, None, .33)   # real house fronts at the end of the street, no empty walls
    g = pbr("leafy_grass", .35, "#b5d070", 1.3, .85, (.6, .95), .6, .04)
    for s_ in (-1, 1): mesh("grass", [(s_ * 3.9, -140, z), (s_ * 90, -140, z), (s_ * 90, -58.4, z), (s_ * 3.9, -58.4, z)], F=[(0, 1, 2, 3) if s_ > 0 else (3, 2, 1, 0)], mat=g); [put("island_tree_01", (s_ * x, y, z), y * 9, k) for x, y, k in ((7.5, -61.5, .8), (13, -60, 1.1))]; [put("grass_medium_01", (s_ * (4.1 + 5 * abs(math.sin(i * 7.3))), -61 - i * .28, z), i * 77, 1.) for i in range(60)]
def coast(d):
    sand = pbr("coast_sand_01", .30, "#ffe9c4", .9, 1.35, (.55, .95), .7, .04); n = 90; X, Y = np.meshgrid(np.linspace(-60, 60, n), np.linspace(-40, 22, n)); Z = -.055 * (Y - 2.0 + 1.2 * np.sin(X * .16)) - .05 * np.sin(X * .9 + Y * .6) * .3; Z = np.minimum(Z, .5); I = np.arange(n * n).reshape(n, n); mesh("sand", np.stack([X, Y, Z], -1).reshape(-1, 3), F=np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4), mat=sand); waves(-.12); [put("coast_rocks_05", (x, y, z), r, k) for x, y, z, r, k in ((-6.5, 8, -.35, 20, 1.5), (7.5, 12, -.6, 140, 2.2), (-13, 17, -.8, 250, 2.6), (4.2, 3.2, -.1, 60, .6))]; [put("moon_rock_02", (x, y, .05), x * 50, 1.6) for x, y in ((1.7, -1.4), (-2.4, .6), (2.8, 1.2))]; daylight()
def waves(z=0., big=0.):   # real moving water near him, a flat sea behind it
    m = m_sea("#0a4f78", "#1f98a8"); n = 220; q = np.sign(np.linspace(-1, 1, n)) * np.abs(np.linspace(-1, 1, n)) ** 1.8 * 75; X, Y = np.meshgrid(q, q); Y = Y + 34; r = np.hypot(X, Y - 34); k = np.clip(1.25 - r / 70, 0, 1) * (1 + big); Z = z + k * (.13 * np.sin(X * .7 + Y * .5) + .10 * np.sin(-X * .5 + Y * 1.1 + 2) + .06 * np.sin(X * 1.9 - Y * .7 + 1) + .035 * np.sin(X * 2.7 + Y * 3.1)); I = np.arange(n * n).reshape(n, n); mesh("sea", np.stack([X, Y, Z], -1).reshape(-1, 3), F=np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4), mat=m); mesh("sea2", [(-6000, -6000, z - .3), (6000, -6000, z - .3), (6000, 6000, z - .3), (-6000, 6000, z - .3)], F=[(0, 1, 2, 3)], mat=m)
def daylight(): world("kloofendal_48d_partly_cloudy_puresky", rot=2.2, light=1.0, show=.95, sat=1.2); sun((.50, .62, -.60), 5., (1, .86, .64), .7)
def sea(d):
    waves(0., 1.); p = d["post"]; daylight()
    if p.get("fins"):
        m = once("shark", lambda: hide("#3c4a58", "#2c3844", 60., .2, None, .18)); pr = [(-.36, -.25), (-.20, .10), (.02, .42), (.30, .62), (.27, .40), (.24, .15), (.34, -.25)]
        for a, r, k in ((.3, 2.3, 1.), (2.3, 2.9, .85), (4.4, 2.1, .75), (1.4, 5.5, 1.2)): P = [(x, s_ * (.045 * (1 - max(0, z) / .8)), z) for s_ in (-1, 1) for x, z in pr]; n = len(pr); o = mesh("fin", P, tri=[(0, i, i + 1) for i in range(1, n - 1)] + [(n, n + i + 1, n + i) for i in range(1, n - 1)] + [q for i in range(n) for q in ((i, n + i, n + (i + 1) % n), (i, n + (i + 1) % n, (i + 1) % n))], mat=m, smooth=True); o.location = (r * math.cos(a), -r * math.sin(a), 0); o.rotation_euler = (0, 0, -a + 1.5); o.scale = (k,) * 3
    if p.get("ship"): put("dutch_ship_large_01", (5, 38, 0), 208, 1.)
def fog(L, col=(1, .78, .52), k=.5):   # thin sheets of mist between near and far
    from far import blob, cards
    cards("fog", blob(1.2), [(Vector(at), Vector((w, 0, 0)), Vector((0, 0, h)), tuple(c * a for c in col)) for at, w, h, a in L], k)
def cretaceous():
    ground("leafy_grass", .30, "#b9c77a", 1.15, 500, 0, .95, 7.); tufts("fern_02", 210, (-11, -9), (11, 14), 1.9, 2, lambda x, y: abs(x + .3 + (y + 9) * -.05) < .8 and y < -3); tufts("shrub_03", 26, (-16, 3), (16, 24), 1.3, 7); tufts("grass_medium_01", 90, (-6, -9), (6, 2), 1.3, 9)
    for x, y, k in ((-13, 14, 3.6), (14, 17, 4.2), (-19, 32, 5.5), (22, 38, 6.), (-9, 58, 6.), (11, 66, 7.), (-30, 60, 7.), (34, 70, 8.), (3, 90, 8.)): put("island_tree_02", (x, y, -.2), x * 31, k)
    world("kloppenheim_06_puresky", rot=2.6, light=.8, show=.9, sat=1.15, tint=(1, .88, .72, 1)); sun((.62, -.62, -.36), 5.2, (1, .68, .36), 1.); fog([((0, 28, 3), 60, 10, .55), ((-10, 48, 6), 70, 16, .7), ((8, 80, 8), 110, 26, .9), ((0, 14, .6), 30, 2.4, .35)])
def young():   # before there was an Earth: a young sun in a wide wheel of dust and stones
    from far import blob, cards, ball, m_sun, stars, hidden
    stars(.25, .8); c = Vector((3.2, 34, 4.2)); T = Matrix.Translation(c) @ Matrix.Rotation(-.20, 4, "X") @ Matrix.Rotation(.16, 4, "Y"); hidden(ball("sun", c, 1.5, m_sun(), 96)); cards("corona", blob(3.), [(c + Vector((0, 1, 0)), Vector((13, 0, 0)), Vector((0, 0, 13)), (1., .50, .18))], 1.5); n = N("disk"); o = n.obj(); r = n("VectorMath", {"operation": "LENGTH"}, i0=o).outputs[1]; u = n.rng(r, 2.2, 40.); a = n("TexNoise", {"noise_dimensions": "1D"}, W=u, Scale=16., Detail=6., Roughness=.7).outputs[0]; b = n("TexNoise", Vector=n("Mapping", Vector=o, Scale=(.5, .5, 3.)).outputs[0], Scale=.9, Detail=9., Distortion=1.2).outputs[0]; k = n.math("MULTIPLY", n.math("MULTIPLY", n.rng(a, .36, .62), n.rng(b, .3, .65)), n.math("MULTIPLY", n.rng(u, 0., .05), n.rng(u, 1., .5))); hot = n.rng(u, .45, 0.); col = n.mix(hot, (.50, .20, .10, 1), (1., .62, .25, 1)); m = n.end(n("AddShader", i0=n("MixShader", i0=n.math("MULTIPLY", k, .55), i1=n("BsdfTransparent"), i2=n("BsdfDiffuse", Color=(.20, .10, .06, 1))), i1=n("Emission", Color=col, Strength=n.math("MULTIPLY", k, n.math("ADD", .10, n.math("MULTIPLY", hot, 1.8))))))
    for dz in (-.25, 0, .25): bpy.ops.mesh.primitive_circle_add(vertices=128, radius=42, fill_type="NGON"); q = bpy.context.object; q.data.materials.append(m); q.matrix_world = T @ Matrix.Translation((0, 0, dz)); hidden(q)
    rg = np.random.default_rng(4)
    for i in range(420):
        a, r = rg.uniform(0, 6.283), 6 + 32 * rg.random() ** .7; p = T @ Vector((r * math.cos(a), r * math.sin(a), rg.normal(0, .35)))
        if p.y < -4.3 and abs(p.x) < 1.2: continue
        [setattr(o, "matrix_world", Matrix.Translation(p) @ Matrix.Rotation(rg.uniform(0, 6), 4, "X") @ Matrix.Rotation(rg.uniform(0, 6), 4, "Z") @ Matrix.Scale((1.2 + 7 * rg.random() ** 5), 4)) for o in put("moon_rock_02" if i % 2 else "moon_rock_03")]
    for x, y, z, k in ((-3.1, 4.5, .1, 9.), (2.6, 2.2, -.7, 5.), (-1.2, 9, 3.4, 6.), (5.5, 9, .2, 11.)): [setattr(o, "matrix_world", Matrix.Translation((x, y, z)) @ Matrix.Rotation(x * 3, 4, "X") @ Matrix.Scale(k, 4)) for o in put("moon_rock_02")]
    l = bpy.data.lights.new("young", "POINT"); l.energy = 26000; l.color = (1, .62, .30); l.shadow_soft_size = 1.5; o = bpy.data.objects.new("young", l); bpy.context.scene.collection.objects.link(o); o.location = c; area("fill", (-4, -6, 5), (0, 4, 1), 6, (.40, .45, 1), 160)
def studio():   # dark blue room without walls, with a floor of light lines: here things are explained
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; n = N("", w); z = n.xyz(n("TexCoord").outputs["Generated"])[2]; n.end(n("Background", Color=n.mix(n.rng(z, .0, .50), (.034, .070, .20, 1), (.004, .006, .025, 1)), Strength=1.)); n = N("grid"); p = n("NewGeometry").outputs["Position"]; x, y, _ = n.xyz(p); L = lambda v: n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", v, .75)), .5)), .485, .5); r = n("VectorMath", {"operation": "LENGTH"}, i0=p).outputs[1]; g = n.math("MULTIPLY", n.math("MAXIMUM", L(x), L(y)), n.rng(r, 13., 1.)); mesh("floor", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], F=[(0, 1, 2, 3)], mat=n.end(n("MixShader", Fac=n.rng(r, 5., 26.), i1=n("AddShader", i0=n("BsdfPrincipled", Base_Color=(.012, .02, .055, 1), Roughness=.75), i1=n("Emission", Color=(.16, .42, 1., 1), Strength=n.math("MULTIPLY", g, .9))), i2=n("Emission", Color=(.034, .070, .20, 1), Strength=1.))))
def desk():   # big paper on dark wood
    plain = bpy.data.worlds.new("w"); bpy.context.scene.world = plain; n = N("", plain); n.end(n("Background", Color=(.9, .85, .8, 1), Strength=.28)); o = box_((-6, .02, -4), (6, .3, 6), pbr("oak_wood_planks", .55, "#8a5a34", .9, 1., (.2, .5), .35, .004, .3, (math.pi / 2, 0, 0)), 0); area("desk", (-2.6, -2.6, 3.4), (0, 0, 1), 1.2, (1, .86, .66), 190); area("desk2", (3, -3, .5), (0, 0, 1), 2.5, (.7, .82, 1), 26)
