"""The sea: the triangle that is a crown, the coast with the dark hand, the beach at evening. Also the Earth from space with its lights, and the night above the clouds."""
from stage import *; from stage import _m; import halls, math, rich, wild
from halls import shape
from scipy import ndimage
import mathutils
def m_obsid():   # black stone, wet, with thin gold in its cracks
    def f(): n = N("obsid"); p = n.obj(); a = n("TexNoise", Vector=n.scale(p, .10), Scale=1., Detail=10., Roughness=.62).outputs[0]; v = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n("VectorMath", {"operation": "ADD"}, i0=n.scale(p, .055), i1=n.scale(n("TexNoise", Vector=n.scale(p, .07), Scale=1., Detail=4.).outputs[1], .6)).outputs[0], Scale=1.).outputs["Distance"]; g = n.math("MULTIPLY", n.rng(v, .020, .004), n.rng(a, .48, .60)); return n.end(n("BsdfPrincipled", Base_Color=n.mix(g, n.mix(a, (.004, .005, .010, 1), (.030, .032, .045, 1)), lin("#d9a03c")), Metallic=n.math("MULTIPLY", g, .9), Roughness=n.math("ADD", .12, n.math("MULTIPLY", a, .28)), Coat_Weight=.6, Coat_Roughness=.08, Emission_Color=(1., .52, .12, 1), Emission_Strength=n.math("MULTIPLY", g, .5), Normal=n("Bump", Strength=.6, Distance=2., Height=a).outputs[0]))
    return once("obsid", f)
R_, H_ = 62., 96.
def crown3(at, s=1., close=0., rot=0., tilt=(0, 0)):   # close: the three points fold in like a flower
    P, F = tricrown(H_, R_, .24, 288, .12, .13); P = np.array(P); z = P[:, 2] / H_; k = np.clip((z - .22) / .78, 0, 1); a = 2.0 * close * k ** 1.2; r = np.hypot(P[:, 0], P[:, 1]); r2 = r - R_ * .96 * close * k ** .8 * (1.25 - .25 * k); z2 = P[:, 2] - H_ * .26 * close * k * k; P = np.stack([P[:, 0] / r * r2, P[:, 1] / r * r2, z2], 1); o = mesh("crown3", P, F=F, mat=m_obsid(), smooth=True, sharp=45); o.matrix_world = Matrix.Translation(at) @ mathutils.Euler((tilt[0], tilt[1], rot)).to_matrix().to_4x4() @ Matrix.Scale(s, 4); return o
def falls(at, t, k, r=R_ * 1.05, h=20.):   # water that runs off the crown
    n = N("falls"); u = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(u); a = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", x, 90.), Y=n.math("ADD", n.math("MULTIPLY", y, 1.6), t * 2.6)).outputs[0], Scale=1., Detail=6.).outputs[0]; m = n.end(n("MixShader", i0=n.math("MULTIPLY", n.math("MULTIPLY", n.rng(a, .42, .66), n.rng(y, 1.02, .55, .1, 1.)), .85 * k), i1=n("BsdfTransparent"), i2=n("BsdfPrincipled", Base_Color=(.78, .90, .95, 1), Roughness=.35, Emission_Color=(.5, .75, .85, 1), Emission_Strength=.10))); P = []; U = []; F = []; q = 160
    for j in range(9): v = j / 8; P += [(at[0] + (r + 7 * (1 - v) ** 2) * math.cos(b), at[1] + (r + 7 * (1 - v) ** 2) * math.sin(b), h * v) for b in np.linspace(0, TAU, q)]; U += [(i / (q - 1), v) for i in range(q)]
    F = [(j * q + i, j * q + i + 1, (j + 1) * q + i + 1, (j + 1) * q + i) for j in range(8) for i in range(q - 1)]; mesh("falls", P, F=F, mat=m, uv=U, smooth=True).visible_shadow = False
    rg = np.random.default_rng(3); L = []
    for i in range(110): b = TAU * i / 110 + rg.uniform(-.04, .04); w = rg.uniform(8, 19); L.append(((at[0] + (r + 9) * math.cos(b), at[1] + (r + 9) * math.sin(b), 2.5 + 2 * math.sin(t * 2 + i)), w, w * .55))
    return L
def spray(C, L, k, col=(.62, .72, .80)): from far import blob, cards; rt, up = Vector(C.col[0][:3]), Vector(C.col[1][:3]); hidden(cards("spray", blob(1.4), [(Vector(p), rt * w, up * h, col) for p, w, h in L], k))
SKY3 = {"eve": ("belfast_sunset_puresky", .55, .9, (1.05, .82, .78, 1)), "night": ("qwantani_night_puresky", .30, .6, (.55, .65, 1.3, 1)), "noon": ("kloofendal_43d_clear_puresky", .8, .95, (1, 1, 1, 1)), "dusk": ("qwantani_dusk_2_puresky", .55, .9, (1.05, .92, .95, 1))}
def sky3(p):
    import desert; tod = p.get("tod", "eve"); f, l, s, c = SKY3[tod]; k = p.get("day", 1.); n = world(f, rot=p.get("skyrot", desert.ROT.get(f, 0.)), light=l * k, show=s * k, sat=1.15, tint=c); tod == "eve" and wild.dusk(n, 1., .05, .9 * k, (p.get("sunx", .16), 1, .05) if p.get("sunh") is not None else None)
def tri_make(d): pass
def tri_move(p, t, d, C, hd):
    if p.get("tod") == "noon": import beach; beach.horizonclouds()
    from places3 import ocean, seaface; sky3(p); tod = p.get("tod", "eve"); r = p.get("rise", 1.); cl = p.get("close", 0.); at = Vector((0, 260, -H_ * 1.12 * (1 - r) - 2.)); dirt = p.get("dirt", 1. if 0 < r < 1 else .4)
    def ring(X, Y): q = np.hypot(X, Y - 260); return 3.4 * dirt * np.exp(-((q - R_ * 1.12) / 9) ** 2) * (1 + .5 * np.sin(np.arctan2(Y - 260, X) * 9 + t * 3)) + 1.8 * dirt * np.sin(q * .16 - t * 3.2) * np.exp(-np.maximum(q - R_, 0) / 90) * (q > R_ * .9)
    ocean(1500., 460 if bpy.context.scene.render.resolution_x > 1000 else 320, .9, 0., t, seaface(*((("#04141d", "#0e3c44"),) if tod != "noon" else (("#05455c", "#17a0a8"),))), ring)
    crown3(at, 1., cl, p.get("rot", 0.)); L = falls((0, 260), t, dirt, h=max(2., min(9., (H_ * .24 + at.z + 2) * .45))) if r > .25 and dirt > .02 else []; tod == "eve" and sun((.30, .92, -.10), 4.2, (1, .46, .22), .8); tod == "night" and area("moon", (-300, -160, 300), (0, 260, 30), 120., (.45, .62, 1.), 3.2e6); tod == "noon" and sun((.15, .25, -1), 5., (1, .96, .88), .6)
    r > .25 and rich.foamring((0, 260), R_ * 1.02, t, min(1., .35 + dirt)); L and spray(C, L, .16 * dirt * (1. if tod != "night" else .35)); area("rimc", (160, 420, 120), (0, 260, 40), 60., (1., .50, .28) if tod == "eve" else (.6, .8, 1.), 9e5)
    for i, (x, y, z, rz, a, b) in enumerate(p.get("ships", [])):   # old ships: how small they are
        q = put("dutch_ship_large_01", (0, 0, 0), 0, .8); M = Matrix.Translation((x, y, z)) @ mathutils.Euler((a, b, math.radians(rz))).to_matrix().to_4x4()
        for o in q: o.matrix_world = M @ o.matrix_world
    if p.get("hand3"): hand3(p["hand3"], t)
    fog(C, [(200, .07), (420, .13), (900, .28)], (.66, .36, .28) if tod == "eve" else (.01, .02, .05) if tod == "night" else (.70, .82, .88))
def hand3(q, t):   # the hand of the King, as big as a hill. q: x, y, z, turn x, y, z, size, curl
    import deep; x, y, z, a, b, c, s, curl = q; ink = once("ink3", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.004, .004, .010, 1), Roughness=.42, Coat_Weight=.4, Normal=n("Bump", Strength=.5, Distance=1.5, Height=n("TexNoise", Vector=n.obj(), Scale=.25, Detail=8.).outputs[0]).outputs[0])))(N("ink3"))); cu = round(curl * 5) / 5
    me = deep.soft(deep.hand_(cu) + [((0, 5 + u * 14, -30 - u * 120), 9 + 9 * u) for u in np.linspace(0, 1, 18)], f"kinghand{cu}", .9, 5, (("CLOUDS", 6., 1.6),), ink); o = copy(me, (0, 0, 0), name="kinghand"); o.matrix_world = Matrix.Translation((x, y, z + 1.2 * math.sin(t * 1.3))) @ mathutils.Euler((a, b, c)).to_matrix().to_4x4() @ Matrix.Scale(s, 4)
# ---- coast and beach. The sea is at y > 0
def sandz(X, Y): return np.where(Y < 4, (4 - Y) * .035 + .5 * np.clip((-Y - 20) / 40, 0, 1) * (1 + np.sin(X * .06 + Y * .04)) + .05 * np.sin(X * .9 + 2 * np.sin(Y * .5)) * np.clip(-Y / 8, 0, 1), (4 - Y) * .06)
def coast_make(d):
    import desert; n = 360; u = np.linspace(-1, 1, n); x = np.sign(u) * np.abs(u) ** 2.2 * 900; y = np.sign(u) * np.abs(u) ** 2.2 * 700; X, Y = np.meshgrid(x, y); i0 = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); keep = (Y.ravel()[i0] < 60); i0 = i0[keep]; mesh("sand", np.stack([X, Y, sandz(X, Y)], -1).reshape(-1, 3), F=np.stack([i0, i0 + 1, i0 + n + 1, i0 + n], 1), mat=desert.m_sand(), smooth=True); rg = np.random.default_rng(17)
    for i in range(26):
        x, y = rg.uniform(-60, 60), rg.uniform(-46, -13)
        if abs(x) < 6 or (abs(x + 6) < 12 and y < -26): continue
        put(("shrub_02", "shrub_03", "rock_07", "boulder_01")[i % 4], (x, y, float(sandz(np.array(x), np.array(y))) - .08), rg.uniform(0, 360), rg.uniform(.6, 1.5))
    import beach; beach.make()
def foamline(t, big_=1.):   # the edge of the water: comes and goes
    n = N("foam"); u = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(u); p = n.pos(); a = n("TexNoise", Vector=n.scale(p, .55 / big_), Scale=1., Detail=8., Distortion=.8).outputs[0]; v = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n.scale(p, 1.6 / big_), Scale=1.).outputs["Distance"]; k = n.math("MULTIPLY", n.math("MULTIPLY", n.rng(y, 0., .10), n.rng(y, 1., .15)), n.math("MAXIMUM", n.rng(v, .10, .02), n.rng(n.math("SUBTRACT", a, n.math("MULTIPLY", y, .25)), .36, .50))); m = n.end(n("MixShader", i0=n.math("MULTIPLY", k, .9), i1=n("BsdfTransparent"), i2=n("BsdfDiffuse", Color=(.86, .92, .94, 1)))); P = []; U = []; X = np.linspace(-300, 300, 240)
    for w in range(2):
        s = (t * .16 + w * .5) % 1; y0 = 7.5 - 6.8 * math.sin(math.pi * s) * (1 - .25 * w)
        for x in X: e = y0 + 1.0 * math.sin(x * .11 + w * 2) + .5 * math.sin(x * .33 + w + 1); P += [(x, e + q * 7. * big_, max(.05, float(sandz(np.array(x), np.array(e + q * 7. * big_)))) + .05 + .02 * w) for q in np.linspace(0, 1, 6)]; U += [(x, q) for q in np.linspace(0, 1, 6)]
    mm = len(X); F = [(w * mm * 6 + i * 6 + j, w * mm * 6 + (i + 1) * 6 + j, w * mm * 6 + (i + 1) * 6 + j + 1, w * mm * 6 + i * 6 + j + 1) for w in range(2) for i in range(mm - 1) for j in range(5)]; mesh("foam", P, F=F, mat=m, uv=U, smooth=True).visible_shadow = False
def handcard(k, t, w=300., op=.95):   # the flat dark hand that comes over the land and touches the sea. k: how far
    im = Im.new("L", (900, 1300)); dr = ImageDraw.Draw(im); wob = lambda i: 10 * math.sin(t * 2 + i)
    dr.polygon([(300, 1300), (600, 1300), (575, 820), (325, 820)], fill=255); dr.ellipse((265, 560, 635, 960), fill=255)
    for i, (x0, y0, x1, y1, r) in enumerate(((315, 640, 190, 250, 40), (400, 590, 350, 90, 44), (490, 585, 520, 60, 44), (580, 640, 680, 190, 40), (610, 800, 830, 560, 42))):
        for u in np.linspace(0, 1, 40): x = x0 + (x1 - x0) * u + wob(i) * u * u + 26 * math.sin(u * 3.1) * (1 if i > 1 else -1); y = y0 + (y1 - y0) * u; q = r * (1 - .72 * u ** 2.2) + 5 * math.sin(u * 9); dr.ellipse((x - q, y - q, x + q, y + q), fill=255)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(4)), np.float32) / 255; i = bpy.data.images.new("handc", 900, 1300); p = np.ones((1300, 900, 4), np.float32); p[..., :3] = a[::-1, :, None]; i.colorspace_settings.name = "Non-Color"; i.pixels.foreach_set(p.ravel()); i.pack(); h = w * 1300 / 900; y1 = -120 + 330 * k; return shade_card(i, ((0, 0, 0), (1, 0, 0), (0, 1, 0)), (-w / 2, w / 2, y1 - h, y1), (.003, .003, .008), op, "handc", lambda x, y: max(1.1, float(sandz(np.array(x), np.array(y))) + .5), (30, 60))
def coast_move(p, t, d, C, hd):
    from places3 import ocean, seaface; import places3 as p3, dark4; tod = p.get("tod", "eve"); sky3(p); ocean(1500., 420 if bpy.context.scene.render.resolution_x > 1000 else 300, .22, 0., t, seaface(("#062a3c", "#1b6a74") if tod == "dusk" else ("#04202c", "#12505a")), hole=lambda X, Y: -1.2 * np.clip((5 - Y) / 6, 0, 1)); foamline(t, p.get("foam", 1.))
    if tod == "eve": sun((.10, 1, -.13), 4.4, (1, .48, .22), .6)
    if p.get("sunh") is not None:   # the big sun goes down over the sea
        e = p["sunh"]; k = min(1., max(0., (e + 1.) / 3)); v = Vector((p.get("sunx", .16), 1, math.tan(math.radians(e)))).normalized() * 2400; o = ball("redsun", v, 88., once("redsun", lambda: (lambda n: n.end(n("Emission", Color=n.mix(n.rng(n.xyz(n.obj())[2], -90, 90), (1., .16, .03, 1), (1., .50, .14, 1)), Strength=3.2)))(N("redsun"))), 64); hidden(o); hidden(cards("sunglow", blob(1.8), [(v * .985, Vector((520, 0, 0)), Vector((0, 0, 380)), (1., .34, .10))], .5 * k)); k > 0 and sun(-Vector((v.x, v.y, max(v.z, 90))), 3.4 * k, (1, .50, .24), .6)
    if p.get("moonh") is not None: v = Vector((p.get("moonx", -.10), 1, math.tan(math.radians(p["moonh"])))).normalized() * 2300; hidden(ball("moon3", v, 62., once("moon3", lambda: (lambda n: n.end(n("Emission", Color=n.mix(n.rng(n("TexNoise", Vector=n.scale(n.obj(), .022), Scale=1., Detail=8.).outputs[0], .35, .7), (.95, .96, 1., 1), (.55, .60, .74, 1)), Strength=1.7)))(N("moon3"))), 64)); hidden(cards("moonglow", blob(2.), [(v * .985, Vector((300, 0, 0)), Vector((0, 0, 300)), (.40, .52, .9))], .5)); sun(-v, p.get("moonk", 1.5), (.62, .76, 1.), .8)
    if tod == "dusk": import beach; beach.night()
    if p.get("handk") is not None: handcard(p["handk"], t)
    dark4.sunny(p, t); fog(C, [(220, .06), (500, .13), (1000, .26)], (.80, .48, .38) if tod in ("eve", "dusk") else (.05, .08, .16)) if not p.get("nofog") else None
    if hd is not None: p3.beauty_(C, hd, p, W=.20, key=(1., .78, .58), rim=(.70, .74, 1.))
# ---- the Earth in the night. Lights go out one after another; the edge of the dark has fingers
def space_make(d):
    n = N("earthn"); o = n("VectorMath", {"operation": "SCALE"}, i0=n.obj(), Scale=1 / 60.).outputs[0]; import far; im = bpy.data.images.load(far.HERE + "/art/earth.jpg", check_existing=True); im.use_fake_user = True; col = n("TexImage", {"image": im}, Vector=n("TexCoord").outputs["UV"]).outputs[0]; sp_ = n("SeparateColor", i0=col); r, g, b = sp_.outputs[0], sp_.outputs[1], sp_.outputs[2]; land = n.rng(n.math("SUBTRACT", n.math("MULTIPLY", r, 1.5), b), -.01, .03); ice = n.rng(b, .55, .40); a = n("TexNoise", Vector=o, Scale=7., Detail=5.).outputs[0]; dot = lambda s, w: n.rng(n("TexVoronoi", Vector=o, Scale=s).outputs["Distance"], w, w * .2)
    net = n.math("MULTIPLY", n.rng(n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=o, Scale=46.).outputs["Distance"], .035, .0), .30); li = n.math("ADD", n.math("ADD", dot(120., .34), n.math("MULTIPLY", dot(300., .40), .5)), net); li = n.math("MULTIPLY", n.math("MULTIPLY", li, n.rng(a, .42, .60)), n.math("MULTIPLY", land, ice)); wp = n("Mapping", Vector=n.pos(), Scale=(1 / 60.,) * 3).outputs[0]; x, y, z = n.xyz(wp); vl = n("Value"); vl.outputs[0].default_value = 9.; vl.label = "front"; SP.append(vl); fing = n.math("MULTIPLY", n.math("POWER", n.math("ABSOLUTE", n.math("SINE", n.math("ADD", n.math("MULTIPLY", z, 5.2), .6))), .6), .55); w2 = n.math("MULTIPLY", n("TexNoise", Vector=o, Scale=14.).outputs[0], .10); on = n.rng(n.math("SUBTRACT", n.math("ADD", n.math("SUBTRACT", 0., x), n.math("SUBTRACT", w2, fing)), n.math("SUBTRACT", 0., vl.outputs[0])), 0., .03); m = n.end(n("BsdfPrincipled", Base_Color=n("HueSaturation", Color=col, Saturation=1.2, Value=1.1).outputs[0], Roughness=.55, Emission_Color=n("VectorMath", {"operation": "ADD"}, i0=n("VectorMath", {"operation": "SCALE"}, i0=(1., .62, .26), Scale=n.math("MULTIPLY", n.math("MULTIPLY", li, on), 5.5)).outputs[0], i1=n.scale(n.mix(.45, col, (.10, .16, .30, 1)), .11)).outputs[0], Emission_Strength=1.)); ball("earthn", (0, 0, 0), 60., m, 384, (.25, .1, .20))
SP = []
def space_move(p, t, d, C, hd):
    import far
    for v in list(SP):
        try: v.outputs[0].default_value = p.get("front", 9.)
        except ReferenceError: SP.remove(v)
    fw, up_ = -Vector(C.col[2][:3]), Vector(C.col[1][:3]); far.stars(.5, 1., way=.34, to=(fw, up_)); q = C.translation + fw * 900 + Vector(C.col[0][:3]) * 330 + up_ * 170; hidden(ball("moon3", q, 26., once("moon3", lambda: (lambda n: n.end(n("Emission", Color=n.mix(n.rng(n("TexNoise", Vector=n.scale(n.obj(), .05), Scale=1., Detail=8.).outputs[0], .35, .7), (.95, .96, 1., 1), (.50, .55, .68, 1)), Strength=1.2)))(N("moon3"))), 64)); area("fillE", C.translation + up_ * 60, (0, 0, 0), 90., (.45, .62, 1.), 1.1e5); a = p.get("sunaz", 1.2); sun((-math.sin(a), math.cos(a), -.12), 4.4, (1, .93, .84), .5); hidden(ball("air", (0, 0, 0), 61.2, far.haze(60., 61.2, .55), 256))
# ---- above the clouds, in the middle of the night
def clouds_make(d): import beach; beach.cloudsea()
def clouds_move(p, t, d, C, hd):
    import dark4; world("qwantani_night_puresky", rot=1.0, light=.5, show=1.5, sat=1.25, tint=(.55, .62, 1.5, 1)); sun((.75, .35, -.42), .55, (.55, .68, 1.), 1.); li = max(0., math.sin(t * 2.1)) ** 4; area("li", (-260, 520, -60), (-200, 500, 60), 160., (.5, .7, 1.), 3e6 * li); dark4.sunny(p, t)
    if p.get("sun"): x, y, z = p["sun"][:3]; l = bpy.data.lights.new("cl", "POINT"); l.energy = 2.2e5 * p.get("shine", 1.); l.color = (1, .55, .22); l.shadow_soft_size = 3.; o = bpy.data.objects.new("cl", l); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z)
    if p.get("crownat"): x, y, z, s, a, r = p["crownat"]; crown3((x, y, z), s, 0., r, (a, 0)); area("cr", (x - 160, y - 260, z + 120), (x, y, z + 30), 60., (1., .62, .34), 2.6e6)
    if p.get("hand3"): hand3(p["hand3"], t)
    fog(C, [(260, .07), (600, .16), (1000, .30)], (.05, .07, .18))
