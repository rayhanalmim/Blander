# Film 2 in Blender: normal sets come from cine/film.py, everything in space is made here.
#   python hiccup/film.py dump_folder sky_folder out_folder width height samples [part/parts] [GPU: OPTIX or CUDA, - for none] [only these times]
import sys, os, json, math, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../cine"); A = sys.argv[1:]; SKY = A.pop(1); sys.argv = [sys.argv[0]] + A
import film as F; from film import *
from scipy import ndimage
TINT = {}; PICS = {}
def picture(name):   # a calculated picture with real brightness
    if name in PICS: return PICS[name]
    a = np.load(f"{SKY}/{name}.npy").astype(np.float32); h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, float_buffer=True, alpha=False); im.colorspace_settings.name = "Non-Color"; q = np.ones((h, w, 4), np.float32); q[..., :3] = a[::-1]; im.pixels.foreach_set(q.ravel()); im.pack(); PICS[name] = im; return im
def hidden(o): o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def cards(name, im, L, k=1.):   # many small light pictures in one shape. L: middle, half width, half height, brightness and colour
    P = []; T = []; U = []; C = []
    for i, (at, X, Y, c) in enumerate(L): P += [tuple(at - X - Y), tuple(at + X - Y), tuple(at + X + Y), tuple(at - X + Y)]; T.append([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3]); U += [[0, 0], [1, 0], [1, 1], [0, 1]]; C += [tuple(c)] * 4
    n = N("sky" + name); t = n("TexImage", {"image": im, "extension": "CLIP"}, Vector=n("TexCoord").outputs["UV"]); col = n("VectorMath", {"operation": "MULTIPLY"}, i0=t.outputs[0], i1=n("VertexColor", {"layer_name": "k"}).outputs[0]).outputs[0]; m = n.end(n("AddShader", i0=n("Emission", Color=col, Strength=k), i1=n("BsdfTransparent")))
    o = mesh(name, P, F=T, mat=m, uv=U, smooth=False); at = o.data.color_attributes.new("k", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.array([c + (1,) for c in C], np.float32).ravel()); return hidden(o)
def stars(k, many=1., base=(0, 0, 0)):
    w = bpy.data.worlds.new("w"); sc.world = w; n = N("", w); d = n("TexCoord").outputs["Generated"]; c = None
    for s_, r_, p_ in ((130., .055, 6.), (62., .030, 3.)):
        v = n("TexVoronoi", {"feature": "F1"}, Vector=d, Scale=s_); b = n.math("POWER", n.xyz(v.outputs["Color"])[0], p_ / many); q = n.math("MULTIPLY", n.rng(v.outputs["Distance"], r_, 0., 0., 1.), b); q = n.math("MULTIPLY", q, 9. * k); e = n.mix(n.xyz(v.outputs["Color"])[1], (1., .72, .50, 1), (.62, .78, 1., 1)); e = n("VectorMath", {"operation": "SCALE"}, i0=e, Scale=q).outputs[0]; c = e if c is None else n("VectorMath", {"operation": "ADD"}, i0=c, i1=e).outputs[0]
    n.end(n("Background", Color=n("VectorMath", {"operation": "ADD"}, i0=c, i1=base), Strength=n("LightPath").outputs["Is Camera Ray"]))
def ball(name, at, r, mat, seg=128, rot=(0, 0, 0)): bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=at, rotation=rot); o = bpy.context.object; o.name = name; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
def bubble(at, r, k=1.):   # the small ball of cafe air: only its edge can be seen
    def make(): n = N("bubble"); f = n.math("POWER", n("LayerWeight", Blend=.5).outputs["Facing"], 13.); f = n.math("MULTIPLY", f, n.math("ADD", .08, n.rng(n("TexNoise", Vector=n.obj(), Scale=1.1, Detail=4., Distortion=1.).outputs[0], .35, .68))); return n.end(n("AddShader", i0=n("BsdfTransparent"), i1=n("Emission", Color=(1., .78, .50, 1), Strength=n.math("MULTIPLY", f, .42 * k))))
    ball("bubble", at, r, once(f"bubble{k}", make)).visible_shadow = False
def seat(d):
    for o in d["obj"]:
        if o.get("act") or o["mat"]["k"] != "toon": continue
        P, I = fm.shape(o); q = mesh("chair", P, tri=I.reshape(-1, 3), mat=m_paint("#e0a01c", .38, .30), M=UP @ mat4(o["m"]), smooth=True, sharp=30); b = q.modifiers.new("b", "BEVEL"); b.width = .009; b.segments = 3; b.limit_method = "ANGLE"
def m_air(col, k, p): return (lambda n: n.end(n("AddShader", i0=n("BsdfTransparent"), i1=n("Emission", Color=col, Strength=n.math("MULTIPLY", n.math("POWER", n("LayerWeight", Blend=.5).outputs["Facing"], p), k)))))(N("air"))
def m_earth(low, c, r):   # low: near the ground only sea, islands and clouds; else the whole ball from the NASA picture
    n = N("earth"); o = n("VectorMath", {"operation": "SCALE"}, i0=n.obj(), Scale=1 / r).outputs[0]
    if low: isl = n("TexNoise", Vector=o, Scale=21., Detail=9., Roughness=.6).outputs[0]; col = n.mix(n.rng(isl, .635, .66), (.004, .028, .085, 1), (.02, .22, .24, 1)); col = n.mix(n.rng(isl, .668, .674), col, (.09, .12, .035, 1)); wet = n.rng(isl, .67, .66)
    else: im = bpy.data.images.load(HERE + "/art/earth.jpg", check_existing=True); col = n("TexImage", {"image": im}, Vector=n("TexCoord").outputs["UV"]).outputs[0]; col = n("HueSaturation", Color=col, Saturation=1.25, Value=1.15).outputs[0]; wet = .3
    s_ = 14. if low else 2.2; w = n("TexNoise", Vector=o, Scale=s_ * .5, Detail=3.).outputs[1]; q = n("VectorMath", {"operation": "ADD"}, i0=o, i1=n("VectorMath", {"operation": "SCALE"}, i0=w, Scale=.9 / s_).outputs[0]).outputs[0]; big = n("TexNoise", Vector=q, Scale=s_, Detail=14., Roughness=.66).outputs[0]; sm = n("TexNoise", Vector=q, Scale=s_ * 7, Detail=12., Roughness=.7).outputs[0]; cl = n.rng(n.math("ADD", n.math("MULTIPLY", big, .72), n.math("MULTIPLY", sm, .28)), .505, .64); col = n.mix(cl, col, (.86, .88, .92, 1))
    b = n("Bump", Strength=.5, Distance=r * .004, Height=cl).outputs[0]; ro = n.math("ADD", .28, n.math("MULTIPLY", cl, .6)); return n.end(n("BsdfPrincipled", Base_Color=col, Roughness=ro, Normal=b, Specular_IOR_Level=.4))
def m_moon():
    n = N("moon"); o = n.obj(); c = None
    for s_, k in ((.9, 1.), (2.2, .6), (6., .35), (15., .2)): v = n("TexVoronoi", {"feature": "F1"}, Vector=o, Scale=s_, Randomness=1.).outputs["Distance"]; h = n.math("MULTIPLY", n.math("SUBTRACT", n.rng(v, .0, .34), n.math("MULTIPLY", n.rng(v, .34, .5), .35)), k); c = h if c is None else n.math("ADD", c, h)
    q = n.math("ADD", c, n.math("MULTIPLY", n("TexNoise", Vector=o, Scale=8., Detail=12.).outputs[0], .5)); g = n.mix(n.rng(n("TexNoise", Vector=o, Scale=.8, Detail=5.).outputs[0], .42, .60), (.10, .10, .11, 1), (.40, .39, .37, 1)); return n.end(n("BsdfPrincipled", Base_Color=g, Roughness=1., Normal=n("Bump", Strength=1., Distance=.12, Height=q).outputs[0]))
def m_sun():
    n = N("sunball"); o = n.obj(); a = n("TexNoise", Vector=o, Scale=.55, Detail=14., Roughness=.72, Distortion=1.2).outputs[0]; b = n("TexVoronoi", {"feature": "SMOOTH_F1"}, Vector=o, Scale=3.2).outputs["Distance"]; h = n.rng(n.math("ADD", a, n.math("MULTIPLY", b, .22)), .42, .82); f = n("LayerWeight", Blend=.35).outputs["Facing"]; c = n.mix(h, (1., .62, .16, 1), (.95, .12, .01, 1)); c = n.mix(f, c, (.9, .10, .01, 1)); return n.end(n("Emission", Color=c, Strength=n.math("SUBTRACT", 5.2, n.math("MULTIPLY", f, 2.6))))
def m_bands(cols, k):
    n = N("bands"); x, y, z = n.xyz(n.obj()); w = n("TexNoise", Vector=n.obj(), Scale=.35, Detail=6.).outputs[0]; v = n.math("ADD", n.math("MULTIPLY", z, k), n.math("MULTIPLY", w, .35)); a = n("TexNoise", {"noise_dimensions": "1D"}, W=v, Scale=2.2, Detail=5.).outputs[0]; return n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(a, .36, .64), *cols), Roughness=.9))
def m_ring(r0, r1):
    n = N("ring"); r = n("VectorMath", {"operation": "LENGTH"}, i0=n.obj()).outputs[1]; u = n.rng(r, r0, r1); a = n("TexNoise", {"noise_dimensions": "1D"}, W=u, Scale=14., Detail=6., Roughness=.75).outputs[0]; k = n.math("MULTIPLY", n.rng(a, .34, .60), n.rng(u, 0., .06)); k = n.math("MULTIPLY", k, n.rng(u, 1., .97)); g = n.math("ABSOLUTE", n.math("SUBTRACT", u, .66)); k = n.math("MULTIPLY", k, n.rng(g, .02, .035)); return n.end(n("MixShader", i0=k, i1=n("BsdfTransparent"), i2=n("BsdfPrincipled", Base_Color=n.mix(a, (.42, .30, .18, 1), (.95, .82, .62, 1)), Roughness=.9)))
def blob(f):   # a soft round light as a picture
    if f in PICS: return PICS[f]
    q = np.linspace(-1, 1, 256); r = np.hypot(*np.meshgrid(q, q)); v = np.clip(1 - r, 0, 1) ** f; im = bpy.data.images.new(f"blob{f}", 256, 256, float_buffer=True); im.colorspace_settings.name = "Non-Color"; p = np.ones((256, 256, 4), np.float32); p[..., :3] = v[..., None]; im.pixels.foreach_set(p.ravel()); im.pack(); PICS[f] = im; return im
SP = {"shot": None}
def backdrop(d, place, C, tn, asp):   # everything far away; made once for a shot
    F0 = C.translation; fw = -Vector(C.col[2][:3]); rt = Vector(C.col[0][:3]); up = Vector(C.col[1][:3]); view = lambda x, y, z: F0 + (fw + rt * x * tn * asp + up * y * tn) * z; far = 400.
    def gal(L, k=1.): cards("gals", picture("galaxy"), L, k)
    def one(rg, x, y, size, k): u = rg.normal(size=3); u /= np.linalg.norm(u); n_ = Vector(u); X = (rt - n_ * rt.dot(n_)).normalized(); r = far * tn * size; w = rg.random(); return view(x, y, far), X * r, n_.cross(X) * r, tuple(k * v for v in (1.05 - .25 * w, .95, .80 + .4 * w))
    if place == "nowhere": stars(0.); rg = np.random.default_rng(12); gal([one(rg, -(1.12 - 2.25 * rg.random() ** 1.9), rg.uniform(-1.05, 1.05), .008 + .085 * rg.random() ** 7, .3) for _ in range(150)] and [one(rg, x, rg.uniform(-1.1, 1.1), .009 + .10 * rg.random() ** 6, .18 + 1.5 * max(0., min(1., (.6 - x) / 1.5)) * rg.random()) for x in (-1.15 + 2. * rg.random(190) ** 1.7)])
    if place == "edge":
        stars(0.); rg = np.random.default_rng(5); L = []
        for _ in range(1500):
            y = rg.uniform(-1.1, 1.1); e = -.02 - .34 * y * y; x = e - 1.15 * rg.random() ** 1.15; L.append(one(rg, x, y, .007 + .075 * rg.random() ** 9, .35 + 1.6 * rg.random() ** 2))
        gal(L); b = blob(2.); cards("edgeglow", b, [(view(-.02 - .34 * y * y, y, far + 3), rt * far * tn * .10, up * far * tn * .10, (.07, .13, .30)) for y in np.linspace(-1.2, 1.2, 60)], .55); cards("wall", b, [(view(-1.05, .1, far + 6), rt * far * tn * 2.1, up * far * tn * 1.7, (.10, .07, .22))], .5)
    if place == "earth":   # 191 km high. Home is on the edge of the ball, straight behind him
        stars(.16, .6); R = 6371.; back = Vector((0, 1573., 0)) * 1.; c = Vector((0, 1573., -6371.)); ball("earth", c, R, m_earth(1, c, R), 512); o = ball("air", c, R * 1.0095, m_air((.16, .42, 1., 1), 0., 3.), 512); o.data.materials[0] = haze(R, R * 1.0095); hidden(o); q = sun((-.75, -.55, -.62), 5.2, (1, .93, .84), .5)
    if place == "earth2": stars(.16, .6); c = view(-.52, .02, 60.); r = 60 * tn * .86; ball("earth", c, r, m_earth(0, c, r), 256, (.35, -.2, 2.6)); o = ball("air", c, r * 1.02, haze(r, r * 1.02, .8), 256); hidden(o); sun(fw * .55 + rt * .8 - up * .35, 4.6, (1, .95, .88), .5)
    if place == "moon": stars(.16, .6); c = view(.62, .12, 40.); r = 40 * tn * .82; o = ball("moon", c, r, m_moon(), 256); o.scale = (1, 1, 1); c2 = view(-.72, .52, 60.); r2 = 60 * tn * .085; ball("earth", c2, r2, m_earth(0, c2, r2), 96, (.35, 0, 1.)); sun(fw * .45 + rt * .85 - up * .25, 4.6, (1, .95, .88), .5)
    if place == "sun": stars(0.); c = view(-.62, .10, 60.); r = 60 * tn * .95; hidden(ball("sun", c, r, m_sun(), 256)); cards("corona", blob(3.), [(view(-.62, .10, 82.), rt * 82 * tn * 2.7, up * 82 * tn * 2.7, (1., .32, .06))], 2.4)
    if place == "ringed": stars(.16, .6); c = view(.55, .16, 60.); r = 60 * tn * .46; o = ball("planet", c, r, m_bands(((.80, .60, .34, 1), (.93, .82, .60, 1)), .8), 256, (.42, .30, 0)); bpy.ops.mesh.primitive_circle_add(vertices=256, radius=r * 2.25, fill_type="NGON", location=c, rotation=(.42, .30, 0)); bpy.context.object.data.materials.append(m_ring(r * 1.25, r * 2.25)); sun(fw * .75 + rt * .55 - up * .35, 4.6, (1, .95, .88), .3)
    if place == "stars": stars(.9, 1.6, (.002, .002, .006)); rg = np.random.default_rng(3); b = blob(4.); cards("near", b, [(view(rg.uniform(-1.1, 1.1), rg.uniform(-1.1, 1.1), far), rt * far * tn * s_, up * far * tn * s_, col) for s_, col in zip(.02 + .13 * rg.random(46) ** 5, [((1, .62, .35), (.55, .72, 1), (1, .92, .8))[i % 3] for i in range(46)])], 2.2); cards("mist", blob(1.5), [(view(rg.uniform(-1, 1), rg.uniform(-.5, .7), far + 9), rt * far * tn * .9, up * far * tn * .6, ((.10, .04, .20), (.02, .08, .18), (.16, .05, .08))[i % 3]) for i in range(9)], .30)
    if place == "galaxy": stars(.10, .5); n_ = (-fw * .42 + up * .90 + rt * .10).normalized(); X = (rt - n_ * rt.dot(n_)).normalized(); r = far * tn * asp * .93; cards("gal", picture("galaxy"), [(view(.08, .20, far), X * r, n_.cross(X) * r, (1, 1, 1))], 1.5)
    if place in ("field", "few"): stars(0.); rg = np.random.default_rng(7 if place == "field" else 2); m = 420 if place == "field" else 16; gal([one(rg, rg.uniform(-1.1, 1.1), rg.uniform(-1.1, 1.1), (.012 + .17 * rg.random() ** 7) if m > 99 else .012 + .02 * rg.random(), (.5 + 1.6 * rg.random()) if m > 99 else .5) for _ in range(m)])
    if place == "black": stars(0.)
    if place == "clouds":   # 750 metres: a floor of clouds, the sea far under it
        world(**SKIES["#1f8fe8"]["sky"]); sun((.50, .62, -.72), 4.4, (1, .86, .64)); mesh("sea", [(-9000, -9000, -240), (9000, -9000, -240), (9000, 9000, -240), (-9000, 9000, -240)], F=[(0, 1, 2, 3)], mat=m_sea("#0e5a86", "#25a3b0")); rg = np.random.default_rng(4); n = N("cloud"); m = n.end(n("BsdfPrincipled", Base_Color=(.93, .95, 1., 1), Roughness=1., Subsurface_Weight=.4, Subsurface_Radius=(1., 1., 1.), Subsurface_Scale=2., Normal=n("Bump", Strength=.55, Distance=1.2, Height=n("TexNoise", Vector=n("TexCoord").outputs["Object"], Scale=1.6, Detail=9.).outputs[0]).outputs[0]))
        t1 = bpy.data.textures.new("puff", "CLOUDS"); t1.noise_scale = .55; t1.noise_depth = 4; bs = []
        for j in range(5): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1, location=(j * 3, 0, -9999)); o = bpy.context.object; q = o.modifiers.new("d", "DISPLACE"); q.texture = t1; q.strength = .75; q.mid_level = .45; q.texture_coords = "GLOBAL"; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.materials.clear(); me.materials.append(m); bpy.data.objects.remove(o); [setattr(p, "use_smooth", True) for p in me.polygons]; bs.append(me)
        for j in range(420):
            y = 24 + 900 * rg.random() ** 1.8; x = rg.uniform(-1, 1) * (30 + y * .75); s_ = (5 + 11 * rg.random()) * (1 + y / 260); o = bpy.data.objects.new("cloud", bs[j % 5]); sc.collection.objects.link(o); o.location = (x, y, -30 - 9 * rg.random() + s_ * .25); o.scale = (s_ * 1.5, s_ * 1.3, s_ * .62); o.rotation_euler = (0, 0, rg.uniform(0, 6))
def haze(r0, r1, k=1.):   # the thin blue line of air: thickest just over the ground, nothing at its top
    n = N("haze"); g = n("NewGeometry"); I = g.outputs["Incoming"]; c = n("VectorMath", {"operation": "DOT_PRODUCT"}, i0=I, i1=g.outputs["Normal"]).outputs[1]; c = n.math("ABSOLUTE", c); s_ = n.math("MULTIPLY", n.math("SQRT", n.math("SUBTRACT", 1., n.math("MULTIPLY", c, c))), r1); h = n.rng(s_, r1, r0); e = n.math("POWER", h, 2.4); inn = n.rng(s_, r0 * .90, r0); m = n.math("MULTIPLY", n.math("MULTIPLY", e, n.math("ADD", .12, n.math("MULTIPLY", inn, .88))), g.outputs["Backfacing"]); front = n.math("MULTIPLY", n.math("MULTIPLY", e, n.math("ADD", .06, n.math("MULTIPLY", n.math("POWER", inn, 3.), .94))), n.math("SUBTRACT", 1., g.outputs["Backfacing"])); col = n.mix(n.math("POWER", h, 5.), (.05, .22, 1., 1), (.35, .68, 1., 1)); return n.end(n("AddShader", i0=n("BsdfTransparent"), i1=n("Emission", Color=col, Strength=n.math("MULTIPLY", front, 1.25 * k))))
LIGHT = {   # key, rim, second rim, fill: place (right, up, to the camera), colour, power
    "nowhere": (((-2.2, 1.7, 1.6), (1, .78, .54), 120, 1.4), ((1.5, 1.1, -1.6), (.38, .55, 1), 190, .8), ((-1.7, .2, -1.5), (.50, .42, 1), 90, .9), ((2, 0, 3), (.45, .55, 1), 14, 2.5)),
    "earth": (((-2.4, 1.4, 1.5), (1, .92, .82), 130, 1.1), ((1.5, .4, -1.5), (.40, .66, 1), 150, 1.), ((-1.4, 1.2, -1.4), (1, .93, .84), 160, .7), ((1.8, -1.6, 1.6), (.26, .50, 1), 60, 2.5)),
    "sun": (((-2.6, .4, -.6), (1, .48, .14), 330, 2.2), ((-1.4, .8, 1.6), (1, .56, .22), 70, 1.6), ((1.4, 1., -1.4), (1, .30, .12), 60, .8), ((2, .4, 2.6), (.55, .42, .9), 22, 2.2)),
    "galaxy": (((.4, 1.2, -2.6), (.72, .80, 1), 330, 3.), ((2.2, .3, -1.2), (1, .74, .48), 90, 1.2), ((-1.4, 1.2, 2.2), (.78, .82, 1), 70, 2.), ((1.6, 0, 2.6), (.6, .5, 1), 14, 2.5)),
    "clouds": (((-1.6, 1.2, 1.6), (1, .88, .70), 70, 1.), ((1.4, 1., -1.4), (1, .92, .78), 90, .8), ((0, -1.4, 1.2), (.8, .9, 1), 30, 2.), ((1.6, .4, 2.), (.7, .82, 1), 14, 2.))}
LIGHT["edge"] = LIGHT["black"] = LIGHT["few"] = LIGHT["field"] = LIGHT["nowhere"]; LIGHT["earth2"] = LIGHT["moon"] = LIGHT["ringed"] = LIGHT["earth"]; LIGHT["stars"] = LIGHT["galaxy"]
def inspace(i):
    t = fm.ts[i]; d = fm.frame(i); place = d["post"]["place"]; F.NOW["shot"] = None; asp = W / H
    if SP["shot"] != d["shot"]:
        drop(list(bpy.data.objects)); stage.clear(); L = sorted(TAB[d["shot"]], key=lambda e: e[0]); _, m, fov = L[-1]; SP.update(shot=d["shot"]); sc.view_settings.exposure = .35 if place != "clouds" else -.1; backdrop(d, place, UP @ mat4(m), math.tan(math.radians(fov) / 2), asp); SP["keep"] = set(bpy.data.objects)
    drop([o for o in bpy.data.objects if o not in SP["keep"]]); KEYS.clear(); HELD["lit"] = []; hd = (UP @ mat4(d["head"][0]["m"])).translation if d["head"] else Vector((.1, 0, 1.08)); cam = camera(d, W, H, 4. if place != "edge" else None, hd); cam.data.clip_end = 30000; cam.data.clip_start = .05; cm = cam.matrix_world.copy(); fw = -Vector(cm.col[2][:3]); rt = Vector(cm.col[0][:3]); up = Vector(cm.col[1][:3])
    if d["head"]: actor(fm, d); seat(d)
    for j, ((a, b, c), col, w, sz) in enumerate(LIGHT[place]): area(f"l{j}", hd + rt * a + up * b - fw * c, hd - up * (.25 if j else 0), sz, col, w)
    body = Vector((0 if d["post"].get("nob") else hd.x * .5, 0, .74))
    if place in ("nowhere", "edge", "earth2", "moon", "sun", "ringed", "stars", "galaxy", "field", "few", "black") and d["head"]: bubble(body, 1.22, .8 if place != "edge" else 3.)
    if place == "edge": e = ball("lamp", body, .8, once("lamp", lambda: (lambda n: n.end(n("AddShader", i0=n("BsdfTransparent"), i1=n("Emission", Color=(1, .66, .34, 1), Strength=n.math("MULTIPLY", n.math("POWER", n.math("SUBTRACT", 1., n("LayerWeight", Blend=.5).outputs["Facing"]), 2.), .10)))))(N("lamp"))), 48); hidden(e)
    k = d["post"].get("drops")
    if k:   # coffee that is not in a cup any more
        rg = np.random.default_rng(6); a = t - (9.91 if t < 20 else 47.3 if t < 50 else 58.37); m = once("coffee", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.16, .055, .015, 1), Roughness=.08, Coat_Weight=1.)))(N("coffee")))
        for j in range(16):
            v = rg.normal(size=3); r = .010 + .030 * rg.random() ** 2; p = Vector((-.05, -.40, .84)) + Vector(v) * (.05 + (.16 if k == 1 else .10) * (1 - math.exp(-a * 1.6)) + .02 * a) + Vector((0, 0, (.10 if k == 1 else .22) * a * rg.random())); o = ball("drop", p, r, m, 24); w = .22 * math.sin(a * (9 + 5 * rg.random()) + j); o.scale = (1 + w, 1 - w * .5, 1 - w * .5)
    for v in TIMES: v.outputs[0].default_value = t
    sc.render.use_motion_blur = False; sc.cycles.seed = i; sc.frame_set(10); return t, d, dict(name=place)
def _zoom(a, x, y, k, n=9): h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); out = 0
def warp(a, x, y, age):   # the jump: a flash, everything pulls away from him, and a ring of bent light runs out
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); dx = xx - x * w; dy = yy - y * h; r = np.hypot(dx, dy) / h + 1e-4; R = 1.9 * (1 - math.exp(-age * 5.)); wd = .05 + .12 * age; amp = .055 * math.exp(-age * 6); s_ = amp * np.exp(-((r - R) / wd) ** 2); zb = .16 * math.exp(-age * 16); out = np.zeros_like(a); n = 10 if zb > .012 else 1
    for j in range(n):
        f = 1 - s_ / r - zb * (j / max(1, n - 1)) * np.clip(r * 1.6 - .25, 0, 1)
        for c in range(3): out[..., c] += ndimage.map_coordinates(a[..., c], [y * h + dy * (f - (c - 1) * s_ * .25), x * w + dx * (f - (c - 1) * s_ * .25)], order=1, mode="nearest") / n
    g = np.exp(-(r / .55) ** 2) * math.exp(-age * 17) * .85 + np.exp(-((r - R) / wd) ** 2) * .22 * math.exp(-age * 7); return 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(g, 0, 1)[..., None] * np.array([1., .93, .78], np.float32))
def old(a, k, t, sweep=0):   # an old film: brown, dust, scratches, light that shakes
    h, w = a.shape[:2]; rg = np.random.default_rng(int(t * 12)); y = (a @ np.array([.30, .59, .11], np.float32)); y = np.clip((y - .5) * 1.12 + .53, 0, 1) * (1 + .05 * rg.normal()); s_ = np.stack([y ** .82, y ** 1.02 * .93, y ** 1.35 * .74], -1); q = Image.new("L", (w, h)); from PIL import ImageDraw; dr = ImageDraw.Draw(q)
    for _ in range(3): x = rg.uniform(0, w); dr.line([(x, 0), (x + rg.uniform(-3, 3), h)], fill=int(rg.uniform(30, 90)), width=1)
    for _ in range(14): x, z, r = rg.uniform(0, w), rg.uniform(0, h), h * .004 * rg.random() + .6; dr.ellipse([x - r, z - r * 1.6, x + r, z + r], fill=int(rg.uniform(90, 200)))
    m = np.asarray(q.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(h / 700)), np.float32)[..., None] / 255; s_ = s_ + (1 - s_) * m * .7; s_ += rg.normal(size=(h, w, 1)).astype(np.float32) * .035; return np.clip(a * (1 - k) + s_ * k, 0, 1)
FIN = post.finish; NOWP = {}
def finish(a, **o):
    d = NOWP["d"]; p = d["post"]; pl = p.get("place"); 
    if pl and pl != "clouds": o.update(bloom=.7, vig=.35, grain=.004)
    a = FIN(a, **o); r = p.get("ring"); s_ = p.get("sepia", 0); sw = p.get("sweep", 0)
    if r and 0 <= r[2] < .7: a = warp(a, *r)
    if sw and sw < 1: a = a * (.80 + .20 * math.sin(d["t"] * 26))
    if s_ > .01: a = old(a, s_, d["t"])
    return a
post.finish = finish
if __name__ == "__main__":
    made = 0; more = int(os.environ.get("CINE_MORE", 0)); fm.fps = 24
    for i in range(len(fm.ts)):
        if i % PART[1] != PART[0] or (ONLY and min(abs(fm.ts[i] - x) for x in ONLY) > .021): continue
        fn = f"{OUT}/{round(fm.ts[i] * 24):06d}.jpg"
        if os.path.exists(fn): continue
        if more and made >= more: sys.exit(75)
        made += 1; a = time.time(); pl = fm.frame(i)["post"].get("place"); t, d, st = inspace(i) if pl else F.frame(i); SP["shot"] = SP["shot"] if pl else None; d["t"] = t; NOWP["d"] = d; b = time.time(); raw = None
        if st: raw = f"{OUT}/raw{os.getpid()}.png"; sc.render.filepath = raw; bpy.ops.render.render(write_still=True)
        last(raw, fn, d, i, st); print(f"{t:.2f} shot {d['shot']} {st['name'] if st else 'flat'} set {b - a:.1f}s, light {time.time() - b:.1f}s", flush=True)
