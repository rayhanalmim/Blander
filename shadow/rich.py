"""Rich things for the inner places: clean cut sandstone and painted walls for the old kingdom, the cellar with jars and chains, tall coloured windows for the crown hall, the way seen from the last door."""
from stage import *; from stage import _m
from halls import shape
import halls
def m_cut(col="#e2b983", bh=.9, bw=1.8, joint=1., floor_=False, grain=1.):   # cut sandstone: every block has its own colour, thin joints, fine grain
    def f():
        n = N("cut"); p = n.pos(); x, y, z = n.xyz(p); u, v = (x, y) if floor_ else (n.math("ADD", x, y), z); r = n.math("FLOOR", n.math("DIVIDE", v, bh)); q = n.math("ADD", n.math("DIVIDE", u, bw), n.math("MULTIPLY", r, .5)); c0 = n.math("FLOOR", q); e = lambda s, k: n.math("SUBTRACT", .5, n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", s), .5)))
        a = n.math("MULTIPLY", e(n.math("DIVIDE", v, bh), 0), bh); b = n.math("MULTIPLY", e(q, 0), bw); g = n.rng(n.math("MINIMUM", a, b), .004 / grain, .030 / grain); w = n("TexWhiteNoise", {"noise_dimensions": "2D"}, Vector=n("CombineXYZ", X=c0, Y=r)).outputs[0]; fine = n("TexNoise", Vector=n.scale(p, 5. * grain), Scale=1., Detail=9., Roughness=.7).outputs[0]; big_ = n("TexNoise", Vector=n.scale(p, .22), Scale=1., Detail=7., Roughness=.6).outputs[0]; la = n("TexNoise", Vector=n.scale(p, (.8, .8, 7.)), Scale=1., Detail=6.).outputs[0]
        L = lin(col); d = tuple(v_ * .72 for v_ in L[:3]) + (1,); h = tuple(min(1, v_ * 1.16) for v_ in L[:3]) + (1,); c = n.mix(n.math("ADD", n.math("MULTIPLY", w, .55), n.math("MULTIPLY", big_, .45)), d, h); c = n.mix(n.rng(la, .55, .75, 0, .22), c, d); c = n.mix(n.rng(fine, .35, .75, 0, .25), c, d); j = n.math("MULTIPLY", n.math("SUBTRACT", 1., g), .60 * joint); c = n.mix(j, c, tuple(v_ * .30 for v_ in L[:3]) + (1,)); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=n.rng(fine, .3, .7, .45 if floor_ else .70, .75 if floor_ else .95), Normal=n("Bump", Strength=.55, Distance=.02 / grain, Height=n.math("ADD", n.math("MULTIPLY", g, joint), n.math("MULTIPLY", fine, .55)))))
    return once(("cut", col, bh, bw, joint, floor_, grain), f)
def frieze_im():   # a painted band of the old kingdom: people with gifts, birds, suns and the crown with three points
    im = Im.new("RGB", (2048, 256), (222, 184, 128)); d = ImageDraw.Draw(im); K = ((150, 44, 34), (32, 78, 112), (36, 104, 84), (206, 140, 40), (70, 40, 28)); rg = np.random.default_rng(3)
    for y0, y1, c in ((0, 16, 1), (16, 24, 3), (232, 240, 3), (240, 256, 0)): d.rectangle((0, y0, 2048, y1), fill=K[c])
    for i in range(16):
        x = 64 + 128 * i; c = K[i % 3]
        if i % 4 == 3: d.polygon([(x - 46, 196), (x - 46, 84), (x - 22, 140), (x, 60), (x + 22, 140), (x + 46, 84), (x + 46, 196)], fill=K[3], outline=K[4]); d.ellipse((x - 9, 40, x + 9, 58), fill=K[0])
        elif i % 4 == 1: d.ellipse((x - 34, 96, x + 34, 164), fill=K[0]); [d.line((x + 40 * math.cos(a), 130 + 40 * math.sin(a), x + 60 * math.cos(a), 130 + 60 * math.sin(a)), fill=K[3], width=7) for a in np.arange(0, TAU, TAU / 12)]
        else:   # a walking person who carries a bowl
            d.ellipse((x - 14, 48, x + 14, 78), fill=(120, 68, 42)); d.polygon([(x - 17, 82), (x + 17, 82), (x + 26, 176), (x - 26, 176)], fill=c); d.line((x - 10, 176, x - 20, 224), fill=(120, 68, 42), width=11); d.line((x + 10, 176, x + 22, 224), fill=(120, 68, 42), width=11); d.line((x + 12, 92, x + 44, 116), fill=(120, 68, 42), width=9); d.chord((x + 30, 96, x + 66, 132), 0, 180, fill=K[3])
    a = np.asarray(im, np.float32) / 255; a = a * (1 - .16 * rg.random((256, 2048, 1))); i = bpy.data.images.new("frieze", 2048, 256); q = np.ones((256, 2048, 4), np.float32); q[..., :3] = a[::-1]; i.pixels.foreach_set(q.ravel()); i.pack(); i.use_fake_user = True; return i
def frieze(a, b, z0, z1, off=.03):   # the band on a wall from a to b (x, y)
    m = once("frieze", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(n("TexNoise", Vector=n.scale(n.pos(), 1.8), Scale=1., Detail=8., Roughness=.7).outputs[0], .56, .70, 0, .7), n("TexImage", {"image": frieze_im(), "extension": "REPEAT"}, Vector=n("TexCoord").outputs["UV"]).outputs[0], lin("#d9b07a")), Roughness=.85)))(N("frieze"))); L = math.hypot(b[0] - a[0], b[1] - a[1]); r = L / ((z1 - z0) * 8); mesh("frieze", [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], F=[(0, 1, 2, 3)], mat=m, uv=[(0, 0), (r, 0), (r, 1), (0, 1)], smooth=False)
def firebowl(i=0):   # a big bowl with a fire on a post of stone
    gd = m_metal("#c98f36", .32); spin((0, 0, 0), [(.8, 0), (.8, .3), (.45, .5), (.36, 2.2), (.55, 2.45)], m_cut("#e8c491"), 32); spin((0, 0, 2.4), [(.2, 0), (.8, .18), (1.15, .55), (1.05, .55), (.7, .25), (0, .2)], gd, 40); m = m_glow("#ff9a3a", 9.); m2 = m_glow("#ffd27a", 14.)
    for k in range(9): a = TAU * k / 9; r = .0 if k == 0 else .5; h = 1.7 if k == 0 else .9 + .3 * math.sin(k * 3); o = spin((r * math.cos(a), r * math.sin(a), 2.75), [(.02, 0), (.24, .12 * h), (.27, .3 * h), (.16, .62 * h), (.05, .88 * h), (0, h)], m2 if k == 0 else m, 14); o.visible_shadow = False
# ---- the cellar
def shelf(i):   # a rack with jars: in some of them a small light sleeps
    wd_ = pbr("weathered_brown_planks", .8, "#6d5240", .8, .9, (.5, .9), .6, .006); ir = m_metal("#4a4c55", .45); rg = np.random.default_rng(50 + i); gl = glass("#cfe6f2"); [box_((x - .05, -.02, 0), (x + .05, .5, 2.7), wd_, .01) for x in (-1.3, 0, 1.3)]; Z = (.35, 1.0, 1.65, 2.3); [box_((-1.4, -.06, z - .05), (1.4, .52, z), wd_, .01) for z in Z]; C = ("#ffb14a", "#6fc7ff", "#b58cff", "#7fe0b0")
    for z in Z:
        x = -1.15
        while x < 1.15:
            k = rg.random(); r = rg.uniform(.07, .13); h = rg.uniform(.2, .42)
            if abs(x) < .16: x += .2; continue
            if k < .5: spin((x, .22, z), [(0, .004), (r, .004), (r, h * .75), (r * .6, h * .9), (r * .62, h)], gl, 24); cyl((x, .22, z + h), (x, .22, z + h + .05), r * .66, wd_, seg=16); (k < .26) and ball("spark", (x, .22, z + h * .4), r * .42, m_glow(C[int(rg.integers(4))], 5.), 16)
            elif k < .75: [box_((x - r, .08, z + j * .07), (x + r * rg.uniform(.7, 1.), .42, z + j * .07 + .06), plain_(("#6b2a2a", "#2d4a5a", "#6a5a34", "#3c3c52")[int(rg.integers(4))], .8), .008) for j in range(int(rg.integers(2, 5)))]
            else: spin((x, .22, z), [(r * .6, 0), (r, h * .3), (r * .9, h * .6), (r * .45, h * .8), (r * .55, h * .9)], pbr("clay_plaster", 1.5, "#a8623c", .9, .9, (.5, .8), .3, .01) if os.path.exists(TX + "clay_plaster_Diffuse_2k.jpg") else plain_("#9a5a3a", .7), 20)
            x += r * 2 + rg.uniform(.05, .16)
def chain(L, at, k=.0):   # links in a row, hanging
    ir = m_metal("#6a6158", .42); x, y, z = at
    for i in range(int(L / .11)):
        zz = z - i * .11; pts = [((.030 * math.cos(a), 0, .070 * math.sin(a)) if i % 2 else (0, .030 * math.cos(a), .070 * math.sin(a))) for a in np.linspace(0, TAU, 9)]; [cyl((x + p[0], y + p[1], zz + p[2]), (x + q[0], y + q[1], zz + q[2]), .011, ir, seg=6) for p, q in zip(pts, pts[1:])]
    return z - L
def emptycage(i=0):
    ir = m_metal("#5a5048", .45); r = .34; spin((0, 0, 0), [(r + .03, 0), (r + .03, .04), (0, .04)], ir, 32); [cyl((r * math.cos(a), r * math.sin(a), 0), (r * math.cos(a), r * math.sin(a), .5), .010, ir, seg=6) for a in np.linspace(0, TAU, 16, endpoint=False)]; [[cyl(p, q, .009, ir, seg=6) for p, q in zip(P, P[1:])] for a in np.linspace(0, TAU, 10, endpoint=False) for P in [[(r * math.cos(b) * math.cos(a), r * math.cos(b) * math.sin(a), .5 + .3 * math.sin(b)) for b in np.linspace(0, math.pi / 2, 7)]]]; chain(3.2, (0, 0, 4.0))
def cellar():   # what fills the dark room: racks, chains, cages, arches, a high window with bars, the old picture of the King on the wall
    st_ = pbr("dark_rock_02", .6, "#aab4cc", .5, 1.5, (.5, .9), .6, .02); ir = m_metal("#4a4c55", .45); [copy(shape(f"shelf{i}", lambda i=i: shelf(i)), at, rz, 1., name="shelf") for i, at, rz in ((0, (-2.05, 5.9, 0), 0), (1, (2.05, 5.9, 0), 0), (2, (-5.75, 4.4, 0), 90), (3, (5.75, -.6, 0), -90), (1, (-5.75, -.5, 0), 90), (0, (-3.4, -7.75, 0), 180), (2, (3.4, -7.75, 0), 180))]
    for y in (-5.4, -1.2, 3.0):   # stone arches carry the ceiling
        P = []; F = []; m = 28
        for j in range(m + 1): u = j / m * 2 - 1; z = 3.4 + 1.75 * math.sqrt(max(0, 1 - u * u)); P += [(u * 5.6, y - .3, z), (u * 5.6, y - .3, 5.3), (u * 5.6, y + .3, z), (u * 5.6, y + .3, 5.3)]
        for j in range(m): a, b = j * 4, j * 4 + 4; F += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a, a + 2, b + 2, b)]
        mesh("rib", P, F=F, mat=st_, smooth=False)
    [copy(shape("ecage", emptycage), at, rz, s, name="ecage") for at, rz, s in (((-3.1, 2.6, 2.6), 20, 1.1), ((3.6, 4.6, 2.9), 50, 1.3), ((-4.2, -3.6, 2.7), 0, 1.0), ((4.0, -4.6, 2.5), 80, 1.2), ((1.2, 5.2, 3.3), 80, .8))]; [chain(L, at) for L, at in ((1.6, (-1.5, 3.4, 5.1)), (1.1, (-1.2, 3.7, 5.1)), (2.0, (2.6, 2.2, 5.1)), (1.4, (4.6, 1.8, 5.0)), (1.2, (-4.8, .6, 5.0)))]
    m = once("kingpaint", lambda: (lambda n: (lambda a: n.end(n("MixShader", i0=n.math("MULTIPLY", n.rng(n("TexNoise", Vector=n.scale(n.pos(), 3.), Scale=1., Detail=8., Roughness=.7).outputs[0], .34, .52), .85), i1=n("BsdfTransparent"), i2=n("BsdfPrincipled", Base_Color=lin("#c9b48a"), Roughness=.9))))(0))(N("kingpaint"))); Y = 6.46
    def paint(L): mesh("kp", [(x, Y, z) for x, z in L], F=[tuple(range(len(L)))], mat=m, smooth=False)
    a = np.linspace(0, TAU, 40, endpoint=False); paint([(.42 * math.cos(q), 3.3 + .46 * math.sin(q)) for q in a][::-1]); paint([(-.50, 3.72), (.50, 3.72), (.62, 4.55), (.26, 4.02), (0, 4.75), (-.26, 4.02), (-.62, 4.55)]); paint([(-.45, 1.2), (.45, 1.2), (.62, 2.72), (-.62, 2.72)]); [paint([(s * .62, 2.72), (s * .60, 2.35), (s * 1.7, 3.05), (s * 1.95, 3.6), (s * 1.8, 3.6), (s * 1.6, 3.2)][::-s]) for s in (-1, 1)]; [paint([(s * .05 + s * .02, .42), (s * .38, .42), (s * .42, 1.16), (s * .05, 1.16)][::s]) for s in (-1, 1)]
    for k in range(14): b = TAU * (k + .5) / 14; c, s = math.cos(b), math.sin(b); (abs(c) < .92 or s > 0) and s > -.2 and paint([(2.2 * c - .035 * s, 3.2 + 1.55 * s + .035 * c), (2.2 * c + .035 * s, 3.2 + 1.55 * s - .035 * c), (2.65 * c, 3.2 + 1.85 * s)])
    for s in (-1, 1):   # the wall with the door: a lamp behind iron on both sides, and a pipe
        box_((s * 1.75 - .10, -7.98, 1.75), (s * 1.75 + .10, -7.86, 2.25), ir, .02); ball("wl", (s * 1.75, -7.78, 2.05), .085, m_glow("#ffb469", 7.), 20); [cyl((s * 1.75 + .11 * math.cos(q), -7.78 + .11 * math.sin(q), 1.9), (s * 1.75 + .11 * math.cos(q), -7.78 + .11 * math.sin(q), 2.2), .008, ir, seg=6) for q in np.arange(0, TAU, TAU / 6)]
    [cyl((-6, -7.8, z), (6, -7.8, z), r, m_metal(c, .4), seg=14) for z, r, c in ((3.3, .10, "#7a5238"), (3.55, .06, "#4a4c55"))]
    wm = m_glow("#ffb45a", 6.); wx = plain_("#e6d6b2", .5)
    for x, y, z in ((-3.6, 3.2, .98), (-3.45, 3.35, .98), (3.95, 3.55, 1.05), (-2.6, 1.0, .52), (2.9, 4.5, 1.15)): cyl((x, y, z), (x, y, z + .13), .035, wx, seg=14); o = spin((x, y, z + .13), [(0, 0), (.016, .02), (.012, .05), (0, .08)], wm, 10); o.visible_shadow = False
def doorview():   # what one sees through the open door: the white way, with its lamps
    [copy(shape(f"bay5.44.3False{(0, 0)}", lambda: halls.bay(5.4, 4.3, 4., False, (0, 0))), (0, -8.5 - 4. * (i + 1), 0), name="bay") for i in range(5)]; lt = m_glow("#cfe4ff", 5.); [box_((-.9, -8.5 - 4 * i - 2.8, 4.08), (.9, -8.5 - 4 * i - 1.2, 4.14), lt, 0) for i in range(5)]; copy(shape("vault19", lambda: halls.vaultdoor(1.9)), (0, -28.2, 0), 180, name="vault")
def cellar_light(p):   # a beam of the moon through the high window, small warm lamps at the door
    k = 1.; [area("wl", (s * 2.6, -5.9, 2.9), (s * 3.0, -8, 1.5), .5, (1., .60, .28), 85 * k) for s in (-1, 1)]; area("way", (0, -11.5, 4.0), (0, -11.5, 0), 1.6, (.72, .86, 1.), 160); area("cand", (-3.3, 3., 1.5), (-3.6, 5.8, 1.6), .3, (1., .58, .24), 22); area("cand2", (3.6, 4., 1.6), (2.4, 5.9, 1.4), .3, (1., .58, .24), 22); area("paint", (0, 3.2, .4), (0, 6.5, 3.4), .8, (.55, .70, 1.), 60)
# ---- the crown hall
def windows(R=104., n=16):   # tall coloured glass over every king
    def f():
        n = N("glasswin"); u = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(u); v = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n("CombineXYZ", X=n.math("MULTIPLY", x, 5.), Y=n.math("MULTIPLY", y, 8.)).outputs[0], Scale=1.).outputs[0]; c = n("TexVoronoi", Vector=n("CombineXYZ", X=n.math("MULTIPLY", x, 5.), Y=n.math("MULTIPLY", y, 8.)).outputs[0], Scale=1.).outputs["Color"]; h = n("SeparateColor", i0=c).outputs[0]; q = n.ramp(h, [(0, lin("#3a2a9a")), (.3, lin("#7a3fd0")), (.5, lin("#2f6fd8")), (.7, lin("#d8862a")), (1, lin("#c23a5a"))], "CONSTANT"); g = n.rng(v, .03, .06); return n.end(n("Emission", Color=n.mix(g, (.002, .002, .004, 1), q), Strength=n.rng(y, 0., 1., .8, 2.4)))
    m = once("glasswin", f); fr = m_metal("#d9a03c", .3)
    def win():
        L = [(-8, 0), (8, 0)] + [(8 * math.cos(a) ** .8, 13 + 9 * math.sin(a) ** 1.0) for a in np.linspace(.0, math.pi / 2 - .001, 14)] + [(-8 * math.sin(a) ** .8, 13 + 9 * math.cos(a)) for a in np.linspace(.001, math.pi / 2, 14)]; mesh("win", [(x, 0, z) for x, z in L], F=[tuple(range(len(L)))], mat=m, uv=[((x + 8) / 16, z / 22) for x, z in L], smooth=False); [cyl((a[0], -.2, a[1]), (b[0], -.2, b[1]), .5, fr, seg=8) for a, b in zip(L, L[1:] + L[:1])]; [cyl((x, -.2, 0), (x, -.2, 20 if x == 0 else 16), .3, fr, seg=8) for x in (-4, 0, 4)]
    for i in range(n): b = TAU * (i + .5) / n; copy(shape("kwin", win), (R * 1.245 * math.sin(b), R * 1.245 * math.cos(b), 64), -math.degrees(b), 1.25, name="kwin")
def bowls(R=88., n=16): [copy(shape("firebowl", firebowl), (R * math.sin(TAU * i / n), R * math.cos(TAU * i / n), -2.), 0, 3.4, name="fbowl") for i in range(n)]
# ---- the sea crown
def foamring(at, r, t, k, w=16.):   # white water around something big that comes out of the sea
    n = N("foamring"); u = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(u); p = n("VectorMath", {"operation": "ADD"}, i0=n.pos(), i1=(0, 0, t * .8)).outputs[0]; a = n("TexNoise", Vector=n.scale(p, .16), Scale=1., Detail=9., Roughness=.66, Distortion=.7).outputs[0]; v = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n("VectorMath", {"operation": "ADD"}, i0=n.scale(p, .30), i1=n.scale(n("TexNoise", Vector=n.scale(p, .3), Scale=1., Detail=4.).outputs[1], .8)), Scale=1.).outputs["Distance"]; e = n.math("MULTIPLY", n.rng(y, 0., .12), n.rng(y, 1., .25)); q = n.math("MULTIPLY", e, n.math("MAXIMUM", n.rng(v, .12, .02, 0, .8), n.rng(n.math("SUBTRACT", a, n.math("MULTIPLY", y, .30)), .30, .46))); m = n.end(n("MixShader", i0=n.math("MULTIPLY", q, .92 * k), i1=n("BsdfTransparent"), i2=n("BsdfDiffuse", Color=(.88, .94, .97, 1)))); P, U = [], []; Q = 200
    for j in range(8):
        for i in range(Q): b = TAU * i / (Q - 1); R = r - 3 + (w + 5 * math.sin(b * 5 + t * .7)) * j / 7; P.append((at[0] + R * math.cos(b), at[1] + R * math.sin(b), 2.2 + 1.2 * math.sin(b * 9 + t * 2) * (1 - j / 7) - 1.0 * j / 7)); U.append((i / (Q - 1), j / 7))
    mesh("foamring", P, F=[(j * Q + i, j * Q + i + 1, (j + 1) * Q + i + 1, (j + 1) * Q + i) for j in range(7) for i in range(Q - 1)], mat=m, uv=U, smooth=True).visible_shadow = False
