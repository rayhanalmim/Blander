"""The desert over Area 51: fence, towers, road, hills, a city, mountains. Evening, night, noon and morning. The endless shadow is laid over it."""
from stage import *; from stage import _m; import halls
from halls import shape
import mathutils
FRONT = []   # how far the dark has come: windows nearer than this are out
def road(y): y = np.asarray(y, float); return 24 * np.sin(np.maximum(y - 30, 0) / 150.) * np.clip((y - 30) / 160, 0, 1) - 2
def gz(x, y):   # the height of the ground
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y); s = lambda a, b: np.clip((r - a) / (b - a), 0, 1)
    near = .22 * np.sin(x * .31 + .6 * np.sin(y * .13)) * np.cos(y * .23 + 1) * s(5, 22) + .9 * np.sin(x * .045 + 2) * np.sin(y * .05 + x * .01) * s(24, 70)
    hills = 30 * np.exp(-((y - 285) / 115) ** 2) * (.42 + .38 * np.sin(x * .016 + 1.2) * np.cos(x * .007 - y * .012) + .2 * np.sin(x * .034 + y * .02)); side = 60 * np.clip((np.abs(x) - 330) / 500, 0, 1) ** 1.4 * (1 + .4 * np.sin(x * .011 + y * .008))
    q = np.clip((y - 1500) / 900, 0, 1); mt = 330 * q * (.35 + .65 * np.abs(np.sin(x * .0031 + .8 * np.sin(y * .0017)) * np.cos(x * .0013 + 1))) + 26 * q * np.sin(x * .02 + y * .013) * np.cos(y * .017); back = 14 * np.clip((-y - 90) / 500, 0, 1) * (1 + .5 * np.sin(x * .012))
    mesa = 15 * np.exp(-(((x - 15) / 17) ** 4 + ((y + 44) / 17) ** 4)); flat = 1 - np.exp(-((x - road(y)) / 26) ** 2) * (y > 20) * .72; return near * flat + hills * flat + side + mt + back + mesa
def dunes(X, Y): return 1.6 * np.sin(X * .03 + np.sin(Y * .02)) * np.cos(Y * .025) + .8 * np.sin(X * .09 + Y * .05)
def m_sand():
    def f():
        n = N("sand"); p = n.pos(); f_ = ph("coast_sand_01"); g = n.tex(f_, p, .22); g2 = n.tex(f_, p, .031); big_ = n("TexNoise", Vector=n.scale(p, .012), Scale=1., Detail=9., Roughness=.6).outputs[0]; mid = n("TexNoise", Vector=n.scale(p, .22), Scale=1., Detail=8., Roughness=.65).outputs[0]
        c = n.mix(n.rng(big_, .35, .65), lin("#c98a55"), lin("#e6b27c")); c = n.mix(n.rng(mid, .45, .75, 0, .55), c, lin("#9c6238")); c = n.mix(.55, c, n.mix(.5, g, g2), "OVERLAY"); w = n("TexWave", {"bands_direction": "Y"}, Vector=n.scale(p, (.55, 1.6, .5)), Scale=1.1, Distortion=5., Detail=3., Detail_Scale=.7).outputs[1]
        return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.92, Normal=n("Bump", Strength=.55, Distance=.05, Height=n.math("ADD", n.math("MULTIPLY", w, .7), n.math("MULTIPLY", mid, 1.2))).outputs[0]))
    return once("dsand", f)
def land(sx=2700., y0=-700., y1=3300., nx=330, ny=430):
    u = np.linspace(-1, 1, nx); x = np.sign(u) * np.abs(u) ** 2.3 * sx; a = np.linspace(-(abs(y0) ** (1 / 2.3)), y1 ** (1 / 2.3), ny); y = np.sign(a) * np.abs(a) ** 2.3; X, Y = np.meshgrid(x, y); i0 = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); mesh("land", np.stack([X, Y, gz(X, Y)], -1).reshape(-1, 3), F=np.stack([i0, i0 + 1, i0 + nx + 1, i0 + nx], 1), mat=m_sand(), smooth=True)
def roadstrip():
    def f(): n = N("asphalt"); u = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(u); a = n("TexNoise", Vector=n.scale(n.pos(), 1.5), Scale=1., Detail=9.).outputs[0]; e = n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", x, .5)), .47, .5); li = n.math("MULTIPLY", n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", x, .5)), .018, .014), n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", y, 1 / 9.)), .5)), .26, .25)); c = n.mix(n.rng(a, .35, .7), lin("#2c2b2e"), lin("#55504c")); c = n.mix(li, c, lin("#e2b43a")); c = n.mix(n.math("MULTIPLY", e, n.rng(a, .3, .6)), c, lin("#c08250")); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.75))
    ys = np.linspace(26 ** .5, 1100 ** .5, 260) ** 2; P = []; U = []
    for y in ys: x = float(road(y)); P += [(x + e * 3.8, y, max(float(gz(x + e * 3.8, y)), float(gz(x, y)) - .3) + .10 + .0009 * y) for e in (-1, -.33, .33, 1)]; U += [((e + 1) / 2, y) for e in (-1, -.33, .33, 1)]
    mesh("road", P, F=[(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(len(ys) - 1) for j in range(3)], mat=once("asphalt", f), uv=U, smooth=True)
def polesline():
    wd_ = pbr("weathered_brown_planks", .6, "#7a5a44", .8, .9, (.6, .95), .5, .006); dk = plain_("#17181b", .6); T = []
    for i in range(20): y = 52 + i * 34.; x = float(road(y)) + 8.5; z = float(gz(x, y)) - .2; cyl((x, y, z), (x, y, z + 9.2), .16, wd_, .11, 12); box_((x - 1.3, y - .07, z + 8.2), (x + 1.3, y + .07, z + 8.42), wd_, .01); [cyl((x + e, y, z + 8.42), (x + e, y, z + 8.65), .05, dk, .03, 8) for e in (-1.1, 1.1)]; T.append((x, y, z + 8.62))
    for a, b in zip(T, T[1:]):
        for e in (-1.1, 1.1): q = [Vector((a[0] + e + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u - 4 * 1.1 * u * (1 - u))) for u in np.linspace(0, 1, 9)]; [cyl(c, d, .022, dk, seg=5) for c, d in zip(q, q[1:])]
def m_link():
    def f(): n = N("link"); u = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(u); g = lambda v: n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", v, 7.)), .5)), .43, .47); k = n.math("MAXIMUM", g(n.math("ADD", x, y)), g(n.math("SUBTRACT", x, y))); return n.end(n("MixShader", i0=k, i1=n("BsdfTransparent"), i2=n("BsdfPrincipled", Base_Color=lin("#a9adb0"), Metallic=.8, Roughness=.45)))
    return once("link", f)
FY = 38.
def fence():
    st_ = m_metal("#8b8f92", .4); yl = plain_("#e8b21c", .5); gx = float(road(FY)); X = [x for x in np.arange(-120, 121, 3.) if abs(x - gx) > 5.4]; g = lambda x: float(gz(x, FY))
    for x in X:
        cyl((x, FY, g(x) - .3), (x, FY, g(x) + 3.1), .045, st_, seg=10); cyl((x, FY, g(x) + 3.1), (x, FY + .42, g(x) + 3.55), .03, st_, seg=8)
        if x + 3 in X:
            z0, z1 = g(x), g(x + 3); mesh("lnk", [(x, FY, z0), (x + 3, FY, z1), (x + 3, FY, z1 + 3.05), (x, FY, z0 + 3.05)], F=[(0, 1, 2, 3)], mat=m_link(), uv=[(x, 0), (x + 3, 0), (x + 3, 3), (x, 3)], smooth=False); [cyl((x, FY + .14 * j, z0 + 3.1 + .15 * j), (x + 3, FY + .14 * j, z1 + 3.1 + .15 * j), .014, st_, seg=5) for j in range(4)]; cyl((x, FY, z0 + 3.05), (x + 3, FY, z1 + 3.05), .025, st_, seg=6)
    for x in (-34.5, -16.5, 13.5, 31.5): z = g(x); box_((x - .8, FY - .09, z + 1.1), (x + .8, FY - .05, z + 2.3), yl, .01); board((x, FY - .11, z + 1.7), .95, .95, m_sign("#15120a"))
    for s in (-1, 1): x = gx + s * 5.4; box_((x - .3, FY - .3, g(x) - .3), (x + .3, FY + .3, g(x) + 3.6), st_, .03); ball("lampg", (x, FY, g(x) + 3.85), .20, m_glow("#ffd9a0", 2.2), 24)
    for x in (gx - 15, gx + 17): tower3((x, FY + 5.5, g(x)))
def tower3(at):
    x, y, z = at; st_ = m_metal("#6f7680", .4); dk = m_metal("#39404a", .45); gl = plain_("#0d1a22", .06, 0., 1.)
    for a in (-1, 1):
        for b in (-1, 1): cyl((x + a * 2.1, y + b * 2.1, z - .5), (x + a * 1.4, y + b * 1.4, z + 9), .11, st_, seg=10)
    for h in range(4): w = 2.05 - h * .17; z0 = z + h * 2.2 + .3; [cyl((x + a * w, y + b * w, z0), (x + c * (w - .17), y + d_ * (w - .17), z0 + 2.2), .045, st_, seg=6) for a, b, c, d_ in ((-1, -1, 1, -1), (1, -1, -1, -1), (-1, 1, 1, 1), (1, 1, -1, 1), (-1, -1, -1, 1), (1, -1, 1, 1))]
    box_((x - 2.2, y - 2.2, z + 9), (x + 2.2, y + 2.2, z + 9.2), dk, .02); box_((x - 1.7, y - 1.7, z + 9.2), (x + 1.7, y + 1.7, z + 10.2), st_, .03); box_((x - 1.6, y - 1.6, z + 10.2), (x + 1.6, y + 1.6, z + 11.3), gl, .02); box_((x - 2.1, y - 2.1, z + 11.3), (x + 2.1, y + 2.1, z + 11.6), dk, .04)
def bunker():   # the way out: a concrete mouth in a hill of sand
    co = pbr("white_rough_plaster", .25, "#a08f7c", .7, .9, (.6, .95), .6, .02); dk = plain_("#07080a", .9); st_ = m_metal("#6f7680", .4); X, Y = 15., -27.; box_((X - 7.4, Y - 9, -1), (X - 4.2, Y + 3, 8.2), co, .1); box_((X + 4.2, Y - 9, -1), (X + 7.4, Y + 3, 8.2), co, .1); box_((X - 7.4, Y - 9, 5.8), (X + 7.4, Y + 3.4, 9.2), co, .1); box_((X - 4.2, Y - 8, -.2), (X + 4.2, Y - 7.8, 6), dk, 0); box_((X - 4.2, Y - 8, -.3), (X + 4.2, Y + 9, .06), co, .02); board((X, Y + 3.42, 7.5), 2.5, 2.5, m_sign("#2a211a", 0., .7), (-1, 0, 0)); [box_((X + s * 4.2 - .15, Y + .5, 0), (X + s * 4.2 + .15, Y + 1.1, 5.8), st_, .02) for s in (-1, 1)]
def m_win(seed, col):   # a tower wall: many windows, some with light
    def f():
        n = N("win"); p = n.obj(); x, y, z = n.xyz(p); u = n.math("MULTIPLY", n.math("ADD", x, y), 1 / 3.2); v = n.math("MULTIPLY", z, 1 / 3.6); wy = n.xyz(n.pos())[1]; c_ = n("CombineXYZ", X=n.math("FLOOR", u), Y=n.math("FLOOR", v), Z=seed * 7.3 + .5).outputs[0]; loc = n("VectorMath", {"operation": "ADD"}, i0=c_, i1=n("ObjectInfo").outputs["Location"]).outputs[0]; r = n("TexWhiteNoise", {"noise_dimensions": "3D"}, Vector=loc).outputs[0]
        ins = n.math("MULTIPLY", n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", u), .5)), .38, .34), n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", v), .5)), .34, .30)); up_ = n.rng(n.xyz(n("NewGeometry").outputs["Normal"])[2], .5, .4); ins = n.math("MULTIPLY", ins, up_); vl = n("Value"); vl.outputs[0].default_value = -1e4; FRONT.append(vl); k = n("Value"); k.outputs[0].default_value = 1.; LAMP.append(k); on = n.math("MULTIPLY", n.math("MULTIPLY", n.math("GREATER_THAN", wy, vl.outputs[0]), n.math("GREATER_THAN", r, .36)), k.outputs[0]); warm = n.mix(n("TexWhiteNoise", {"noise_dimensions": "3D"}, Vector=n.scale(loc, 1.7)).outputs[0], (1., .52, .18, 1), (1., .88, .62, 1)); return n.end(n("BsdfPrincipled", Base_Color=n.mix(ins, lin(col), lin("#0c151f")), Roughness=n.rng(ins, 0., 1., .7, .12), Emission_Color=warm, Emission_Strength=n.math("MULTIPLY", n.math("MULTIPLY", on, ins), 2.6)))
    return once(("win", seed, col), f)
LAMP = []
def tower4(i):
    rg = np.random.default_rng(40 + i); w, d = rg.uniform(18, 32), rg.uniform(18, 30); h = (28, 40, 55, 70, 90, 120, 155, 48, 34, 82)[i]; m = m_win(i, ("#8a7f78", "#5d6b7c", "#a78f78", "#70675f", "#4e5b6a")[i % 5]); z = -4.
    for j in range(1 + (h > 50) + (h > 85)): q = h * (1., .62, .38)[0] * (.62 if h > 50 and j == 0 else .28 if j else 1.); box_((-w / 2, -d / 2, z), (w / 2, d / 2, z + q), m, 0); z += q; w *= .76; d *= .76
    st_ = m_metal("#6f7680", .4); box_((-w * .3, -d * .3, z), (w * .3, d * .3, z + 3), st_, 0); h > 85 and cyl((0, 0, z), (0, 0, z + h * .22), .7, st_, .1, 8)
def city():
    rg = np.random.default_rng(21); r0 = float(road(720))
    for ix in range(-7, 8):
        for iy in range(8):
            x = r0 + ix * 44 + (12 if ix >= 0 else -12); y = 640 + iy * 44; q = math.hypot(ix / 5.5, (iy - 3.5) / 4.)
            if q > 1.15 or rg.random() < .10: continue
            i = int(np.clip((1 - q) * 7 + rg.uniform(-1.2, 1.6), 0, 6)); i = (0, 8, 7, 2, 3, 9, 4, 5, 6)[min(8, i + (rg.random() < .15))]; copy(shape(f"ctower{i}", (lambda a: lambda: tower4(a))(i)), (x + rg.uniform(-5, 5), y + rg.uniform(-5, 5), float(gz(x, y))), 90 * rg.integers(0, 4), 1., name="ctower")
    def f(): n = N("glowg"); p = n.pos(); x, y, _ = n.xyz(p); a = n("TexNoise", Vector=n.scale(p, .10), Scale=1., Detail=4.).outputs[0]; r = n.math("SQRT", n.math("ADD", n.math("POWER", n.math("ABSOLUTE", n.math("DIVIDE", n.math("SUBTRACT", x, r0), 330.)), 2.), n.math("POWER", n.math("ABSOLUTE", n.math("DIVIDE", n.math("SUBTRACT", y, 795.), 190.)), 2.))); vl = n("Value"); vl.outputs[0].default_value = -1e4; FRONT.append(vl); k = n("Value"); k.outputs[0].default_value = 1.; LAMP.append(k); return n.end(n("MixShader", i0=n.math("MULTIPLY", n.rng(r, 1., .55), n.rng(a, .35, .7, .25, .9)), i1=n("BsdfTransparent"), i2=n("Emission", Color=(1., .50, .18, 1), Strength=n.math("MULTIPLY", n.math("MULTIPLY", n.math("GREATER_THAN", y, vl.outputs[0]), k.outputs[0]), .9))))
    q = np.linspace(-1, 1, 12); X, Y = np.meshgrid(r0 + q * 340, 795 + q * 200); i0 = (np.arange(11)[:, None] * 12 + np.arange(11)[None]).ravel(); mesh("glowg", np.stack([X, Y, gz(X, Y) + 1.2], -1).reshape(-1, 3), F=np.stack([i0, i0 + 1, i0 + 13, i0 + 12], 1), mat=once("glowg", f), smooth=False)
def cactus(i):
    rg = np.random.default_rng(60 + i); m = once("cact", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.obj(), Scale=3., Detail=5.).outputs[0], lin("#3f6b3a"), lin("#7d9450")), Roughness=.7)))(N("cact"))); h = rg.uniform(2.6, 4.4); r = .20
    def rib(pts, r):   # a trunk with ribs
        P = []; F = []; k = 26
        for j, (p, s) in enumerate(pts): P += [(p[0] + r * s * (1 + .13 * math.cos(b * 13)) * math.cos(b), p[1] + r * s * (1 + .13 * math.cos(b * 13)) * math.sin(b), p[2]) if True else 0 for b in np.linspace(0, TAU, k * 2, endpoint=False)]
        for j in range(len(pts) - 1): F += [(j * k * 2 + a, j * k * 2 + (a + 1) % (k * 2), (j + 1) * k * 2 + (a + 1) % (k * 2), (j + 1) * k * 2 + a) for a in range(k * 2)]
        mesh("rib", P, F=F, mat=m, smooth=True)
    rib([((0, 0, -.3), .9), ((0, 0, h * .4), 1.), ((0, 0, h * .8), 1.), ((0, 0, h * .95), .8), ((0, 0, h), .05)], r)
    for s in ((-1, 1) if i % 2 else (1,)): z = h * rg.uniform(.35, .55); ball("elb", (s * .55, 0, z + .02), .15, m, 20); cyl((s * .1, 0, z), (s * .55, 0, z + .02), .13, m, seg=16); rib([((s * .55, 0, z), .75), ((s * .57, 0, z + .7), .8), ((s * .57, 0, z + 1.1), .7), ((s * .57, 0, z + 1.2), .05)], .19)
def make(d):
    land(); copy(shape("droad", roadstrip), (0, 0, 0)); copy(shape("dpoles", polesline), (0, 0, 0)); copy(shape("dfence", fence), (0, 0, 0)); bunker(); city(); rg = np.random.default_rng(33)
    for i in range(130):
        r = 9 + 230 * rg.random() ** 1.6; a = rg.uniform(0, TAU); x, y = r * math.sin(a), r * math.cos(a)
        if abs(x - float(road(y))) < 7 or (abs(x) < 4 and y > -6) or (abs(x - 15) < 12 and y < -10): continue
        z = float(gz(x, y))
        if i % 3 == 0: copy(shape(f"cact{i % 4}", (lambda q: lambda: cactus(q))(i % 4)), (x, y, z), rg.uniform(0, 360), rg.uniform(.8, 1.3), name="cactus")
        elif i % 3 == 1: put("rock_07" if i % 2 else "boulder_01", (x, y, z - .15), rg.uniform(0, 360), rg.uniform(.5, 1.6))
        else: put(("shrub_02", "shrub_03", "shrub_04")[i % 9 // 3], (x, y, z - .05), rg.uniform(0, 360), rg.uniform(.6, 1.2))
def lastdoor(f=1.):   # the steel door lies in the sand
    o = copy(shape("doorwide", lambda: halls.door_panel(7.6, 5.4)), (0, 0, 0), name="wreck"); o.matrix_world = Matrix.Translation((-9.5, 13, .5)) @ mathutils.Euler((-1.32, .12, .5)).to_matrix().to_4x4()
def longshade(i, L_, box2, dark, op):   # the shadow of him, laid over the land up to the horizon. at: where the feet are; L: length; W: width at the far end
    if L_.get("stand"): x, y, z = L_["stand"]; s = L_["s"]; x0, x1, y0, y1 = box2; return shade_card(i, ((x, y, z), (s, 0, 0), (0, 0, s)), (x0, x1, y0, y1), dark, op, "king")
    ax, ay = L_["at"]; L, W, rz = L_["L"], L_["W"], math.radians(L_.get("rz", 0)); x0, x1, y0, y1 = box2; gx, gy = 34, 300; P = []; U = []; y_ = min(3.2, L)
    for v in np.linspace(0, 1, gy):
        y = y_ * v + (L - y_) * v ** 2.1; w = 1 + (W - 1) * v ** 1.75
        for u in np.linspace(0, 1, gx): x = (x0 + (x1 - x0) * u) * w; X, Y = ax + x * math.cos(rz) + y * math.sin(rz), ay + y * math.cos(rz) - x * math.sin(rz); P.append((X, Y)); U.append((u, v))
    P = np.array(P); r = np.hypot(P[:, 0], P[:, 1]); Z = gz(P[:, 0], P[:, 1]) + .015 + .0045 * r + .000004 * r * r; n = N("king"); k = n("TexImage", {"image": i, "extension": "CLIP"}, Vector=n("TexCoord").outputs["UV"]).outputs[0]; k = n.math("MULTIPLY", n("RGBToBW", i0=k).outputs[0], op); mt = n.end(n("MixShader", i0=k, i1=n("BsdfTransparent"), i2=n("BsdfDiffuse", Color=(*dark, 1))))
    o = mesh("king", np.concatenate([P, Z[:, None]], 1), F=[(j * gx + a, j * gx + a + 1, (j + 1) * gx + a + 1, (j + 1) * gx + a) for j in range(gy - 1) for a in range(gx - 1)], mat=mt, uv=U, smooth=True); o.visible_shadow = o.visible_diffuse = False; return o
def redsun(e, az=.05, k=1., R=2600., s=1.):   # the evening sun as we see it. e: height in degrees
    v = Vector((-az, -1, math.tan(math.radians(e)))).normalized() * R; o = ball("redsun", v, 105. * s, once("redsun", lambda: (lambda n: n.end(n("Emission", Color=n.mix(n.rng(n.xyz(n.obj())[2], -90, 90), (1., .16, .03, 1), (1., .50, .14, 1)), Strength=3.2)))(N("redsun"))), 64); hidden(o); hidden(cards("sunglow", blob(1.8), [(v * .985, Vector((620 * s, 0, 0)), Vector((0, 0, 430 * s)), (1., .34, .08))], .55 * k))
def values(p):
    for L, x in ((FRONT, p.get("front", -1e4)), (LAMP, p.get("cityl", 1.))):
        for v in list(L):
            try: v.outputs[0].default_value = x
            except ReferenceError: L.remove(v)
def move(p, t, d, C, hd):
    import places3 as p3, dark4, lantern; tod = p.get("tod", "eve"); values(p); hot = dict(key=(1., .82, .62), rim=(1., .55, .28)); W = .30
    if tod == "eve":
        e = p.get("sunh", 5.); k = min(1., max(0., (e + 1.5) / 4)); world("belfast_sunset_puresky", rot=ROT["belfast_sunset_puresky"], light=.10 + .34 * k, show=.35 + .55 * k, sat=1.25, tint=(1.12, .84, .74, 1)); e > -1 and sun((.05, 1, -math.tan(math.radians(max(1.2, e)))), 4.6 * k, (1, .46, .20), .6); e > -3 and redsun(e, k=k); fog(C, [(260, .10), (560, .16), (1100, .30), (1900, .42)], (.86 * (.25 + .75 * k), .40 * (.25 + .75 * k), .24 * (.3 + .7 * k)))
    if tod == "night":
        k = p.get("amb", 1.); world("qwantani_night_puresky", rot=1.0, light=.10 * k, show=.35 * k, sat=1.1, tint=(.45, .55, 1.3, 1)); p.get("storm") is not None and lantern.swirl(C, t, p["storm"], p.get("stormz", 210.), p.get("eye", .2)); hot = dict(key=(1., .60, .30), rim=(.35, .5, 1.)); W = .10 * k; fog(C, [(40, .15), (120, .25), (400, .45)], (.006, .008, .020))
    if tod in ("noon", "morn"):
        n_ = tod == "noon"; world("kloofendal_43d_clear_puresky" if n_ else "kloofendal_48d_partly_cloudy_puresky", rot=ROT["kloofendal_48d_partly_cloudy_puresky"] + .5, light=.75, show=.95, sat=1.15, tint=(1., .99, .97, 1) if n_ else (1.08, .96, .86, 1)); sun((.02, .05, -1) if n_ else (.62, .50, -.52), 5.4 if n_ else 4.2, (1, .95, .86) if n_ else (1, .84, .62), .6); fog(C, [(420, .08), (900, .16), (1700, .30)], (.80, .74, .70)); hot = dict(key=(1., .94, .86), rim=(1., .95, .88))
    lastdoor()
    if p.get("kneel") is not None: kneelers(p, t)
    if p.get("folk"): folk3(p, t)
    for th in p.get("threads", []): thread(th["p"], th.get("k", 1.), th.get("r", .02), t, glow_=th.get("c"))
    dark4.sunny(p, t)
    if p.get("bandat"): x, y, z = p["bandat"]; [spin((x, y, z), pr, m, 40) for pr, m in (([(.064, 0), (.070, .085), (.060, .085), (.055, 0)], plain_("#10181f", .25, .6, .5)), ([(.0665, .022), (.0720, .062)], m_glow("#49e0ff", 2.)))]
    if hd is not None: p3.beauty_(C, hd, p, W=W, **hot)
def kneelers(p, t):   # the guards in the sand, without helmets of fear: a big half circle around him. kneel 1 .. 0 stand up
    k = p["kneel"]; ids = ("guard", "guard2")
    for j in range(p.get("n", 84)):
        row = j % 4; a = -1.25 + 2.5 * ((j // 4) + .5 * (row % 2)) / (p.get("n", 84) / 4 - 1); r = p.get("r0", 6.5) + row * 2.1; x, y = r * math.sin(a), r * math.cos(a) * (-1 if p.get("behind") else 1) + p.get("ky", 0.); w = min(1, max(0, (1 - k) * 1.8 - .8 * ((j * 37) % 100) / 100)); q = round(w * 4) / 4; copy(press(ids[j % 2], "kneel", q)[0] if q < 1 else press(ids[j % 2], "stand", 0.)[0], (x, y, float(gz(x, y))), math.degrees(math.atan2(x, -y)) * -1 + (0 if y > 0 else 0) + 4 * math.sin(j * 2.3), 1. + .03 * math.sin(j * 5.1))
def folk3(p, t):   # the people of the city of masks see the sky. They stand in the sand and wave
    ids = ("man1", "wom1", "man2", "wom2", "mother"); rg = np.random.default_rng(5); c = p["folk"]
    for i in range(p.get("fn", 60)):
        x, y = c[0] + rg.uniform(-c[2], c[2]), c[1] + rg.uniform(-c[3], c[3]); u = (t * .8 + rg.random()) % 1; wv = i % 3 == 0; copy(press(ids[i % 5], "wave" if wv else "stand", int(u * 6) / 6 if wv else 0.)[0], (x, y, float(gz(x, y))), math.degrees(math.atan2(x - 0, -(y - 0))) * -1 + rg.uniform(-14, 14), rg.uniform(.94, 1.05))
ROT = {"belfast_sunset_puresky": .914, "kloofendal_48d_partly_cloudy_puresky": .976}
