"""Behind the third and fourth door: the dark room with the small sun, the fifty holes in the desert, the mountain of broken crowns, the last door."""
from stage import *; from stage import _m; import halls
from halls import shape
def cage(open_=0.):   # an old iron cage with a round top; the door is on the side of the camera
    ir = m_metal("#5a5048", .45); r = .30; z0 = 1.02; spin((0, 0, z0), [(r + .03, 0), (r + .03, .035), (0, .035)], ir, 40); [cyl((r * math.cos(a), r * math.sin(a), z0), (r * math.cos(a), r * math.sin(a), z0 + .42), .009, ir, seg=8) for a in np.linspace(0, TAU, 18, endpoint=False) if not (-math.pi / 2 - .62 < (a if a < math.pi else a - TAU) < -math.pi / 2 + .62)]
    for h, rr in ((.21, r), (.42, r)): [cyl((rr * math.cos(a), rr * math.sin(a), z0 + h), (rr * math.cos(b), rr * math.sin(b), z0 + h), .009, ir, seg=6) for a, b in zip(np.linspace(-math.pi / 2 + .62, 1.5 * math.pi - .62, 30), np.linspace(-math.pi / 2 + .62, 1.5 * math.pi - .62, 30)[1:])]
    for a in np.linspace(0, TAU, 12, endpoint=False): pts = [(r * math.cos(b) * math.cos(a), r * math.cos(b) * math.sin(a), z0 + .42 + .26 * math.sin(b)) for b in np.linspace(0, math.pi / 2, 8)]; [cyl(p, q, .008, ir, seg=6) for p, q in zip(pts, pts[1:])]
    [cyl((.05 * math.cos(a), 0, z0 + .73 + .05 * math.sin(a)), (.05 * math.cos(b), 0, z0 + .73 + .05 * math.sin(b)), .010, ir, seg=6) for a, b in zip(np.linspace(0, TAU, 13), np.linspace(0, TAU, 13)[1:])]
    A = -math.pi / 2 - .62; h0 = Vector((r * math.cos(A), r * math.sin(A), 0)); o_ = -open_ * 1.9
    b = set(bpy.data.objects)
    for a in np.linspace(A, -math.pi / 2 + .62, 7): cyl((r * math.cos(a), r * math.sin(a), z0 + .02), (r * math.cos(a), r * math.sin(a), z0 + .41), .008, ir, seg=8)
    for h in (.03, .21, .41): [cyl((r * math.cos(a), r * math.sin(a), z0 + h), (r * math.cos(c), r * math.sin(c), z0 + h), .008, ir, seg=6) for a, c in zip(np.linspace(A, -math.pi / 2 + .62, 8), np.linspace(A, -math.pi / 2 + .62, 8)[1:])]
    bpy.context.view_layer.update(); R = Matrix.Translation(h0) @ Matrix.Rotation(o_, 4, "Z") @ Matrix.Translation(-h0)
    for o in [o for o in bpy.data.objects if o not in b]: o.matrix_world = R @ o.matrix_world
def darkroom_make(d):
    wall = pbr("dark_rock_02", .35, "#8f97ab", .5, .9, (.4, .85), .8, .03); fl = pbr("cobblestone_floor_04", .4, "#7a8094", .4, .6, (.25, .7), .8, .02); dk = m_metal("#3a414c", .42); box_((-6, -8, -.2), (6, 7, 0), fl, 0); box_((-6.4, 6.5, 0), (6.4, 7, 6), wall, 0); [box_((s * 6, -8, 0), (s * 6.4, 7, 6), wall, 0) for s in (-1, 1)]; box_((-6.4, -8, 5.2), (6.4, 7, 5.6), wall, 0)
    for x in (-4, 0, 4): box_((x - .3, 6.0, 0), (x + .3, 6.6, 5.4), dk, .06)
    for x, y in ((-5.4, 2), (5.4, 2), (-5.4, -3), (5.4, -3)): box_((x - .35, y - .3, 0), (x + .35, y + .3, 5.4), dk, .06)
    wd_ = pbr("weathered_brown_planks", .8, "#8a6a50", .8, .9, (.5, .9), .6, .006); cyl((0, 0, 0), (0, 0, .94), .13, wd_, .10, 20); spin((0, 0, .94), [(.42, 0), (.44, .03), (.42, .07), (0, .08)], wd_, 48); rg = np.random.default_rng(4)
    for n_, x, y, s in (("wooden_crate_01", -3.6, 3.2, 1.2), ("wooden_crate_01", -4.4, 1.6, 1.), ("wine_barrel_01", 3.9, 3.6, 1.), ("wooden_barrels_01", 4.4, .8, 1.), ("wooden_crate_01", 3.0, 4.6, 1.4), ("wooden_stool_01", -2.6, 1.0, 1.), ("wooden_bucket_01", 2.4, 2.4, 1.2)): put(n_, (x, y, 0), rg.uniform(0, 360), s)
    for i in range(9):   # spider webs of dust in the corners: thin lines
        a = Vector((rg.uniform(-5.8, 5.8), 6.4, rg.uniform(3.5, 5.1))); [cyl(a, a + Vector((rg.uniform(-1.4, 1.4), -rg.uniform(.2, 1.5), rg.uniform(-.3, .6))), .002, plain_("#cfd2da", .9), seg=4) for _ in range(5)]
def motes(C, t, n=90, col=(1, .62, .30), k=.55):   # dust in the light
    rg = np.random.default_rng(3); fw = -Vector(C.col[2][:3]); L = []
    for i in range(n): z = rg.uniform(.8, 5.); p = C.translation + fw * z + Vector(C.col[0][:3]) * rg.uniform(-.9, .9) * z * .7 + Vector(C.col[1][:3]) * rg.uniform(-.5, .5) * z * .7 + Vector((math.sin(t * .4 + i) * .06, math.cos(t * .3 + i) * .06, math.sin(t * .23 + 2 * i) * .08)); s = .0045 * (1 + 2.5 * rg.random() ** 5); L.append((p, Vector(C.col[0][:3]) * s, Vector(C.col[1][:3]) * s, col))
    cards("motes", blob(1.5), L, k)
def sunny(p, t, C=None):   # the small sun as the shot list wants it: [x, y, z (Blender), brightness, look x, y, z, lid, mouth, sad, size]
    q = p.get("sun")
    if not q: return
    x, y, z, k, a, b, c, lid, m, sad, size = q; sh = p.get("shiver", 0.) * .006 * math.sin(t * 57); tiny((x + sh, y, z + sh * .5), (a, b, c), k, .062 * size, lid, m, sad, t, asleep=lid < .15, shine=p.get("shine", 1.))
def darkroom_move(p, t, d, C, hd):
    import places3 as p3; p3.light0((.30, .42, .75), .010 + .9 * p.get("noon", 0.)); cage(p.get("cage", 0.)); sunny(p, t); area("doorlight", (0, -7.6, 2.2), (0, 0, .6), 1.6, (.50, .70, 1.), 170 * p.get("door", 1.)); motes(C, t)
    if p.get("noon"): area("noon", (0, -1, 5.), (0, 0, 0), 7., (1., .95, .84), 2600 * p["noon"])
    if p.get("screen"): screen(p, t)
    if hd is not None: p3.beauty_(C, hd, p, W=.12 + .5 * p.get("noon", 0.), key=(.62, .76, 1.), rim=(.5, .7, 1.))
def noonroom_move(p, t, d, C, hd):   # the corridor in the one second of noon, and before and after it
    import places3 as p3; k = p.get("noon", 0.); p3.light0((1., .97, .90), .05 + 1.5 * k); halls.lampover(0, 3.3, 1.); sunny(p, t); [area("top", (0, y, 4.0), (0, y, 0), 3.0, (1., .95, .86), 60 + 900 * k) for y in (-20, -14, -8, -2, 4, 10, 17)]
    if hd is not None: p3.beauty_(C, hd, p, W=.36 + .3 * k)
def screen(p, t):   # a screen on the wall, cold light. Vega stands behind it (she is a person in front of a dark wall, seen through the frame)
    pass
def comms_make(d):   # the screen on the corridor wall: Vega seen in it. She stands in her own small set at y = 30
    halls.corridor(-4, 3, doors=((-1, -10),)); dk = m_metal("#222a35", .3); X = 2.55; box_((X - .02, -1.75, .95), (X + .16, 1.75, 3.05), dk, .05); [cyl((X + .02, s * 1.2, 3.0), (X + .02, s * 1.2, 4.2), .03, dk, seg=8) for s in (-1, 1)]
def comms_move(p, t, d, C, hd):
    import places3 as p3; p3.light0((.35, .45, .8), .06); f = HERE + "/art/vega-screen.jpg"; halls.lampover(-14, 3.3, 1.); sunny(p, t)
    n = N("scr"); u = n("TexCoord").outputs["UV"]; y = n.xyz(u)[1]; c = n("TexImage", {"image": VEGA(p, t)}, Vector=u).outputs[0]; ln = n.math("ADD", .82, n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", y, 620.)), .18)); m = n.end(n("Emission", Color=c, Strength=n.math("MULTIPLY", ln, 1.35 * p.get("on", 1.)))); b = board((2.52, 0, 2.0), 3.3, 1.9, m, (0, -1, 0)); hidden(b); area("scrl", (2.4, 0, 2.0), (0, 0, 1.4), 1.6, (.55, .78, 1.), 130 * p.get("on", 1.)); [area("top", (0, y, 4.1), (0, y, 0), 1.6, (.55, .76, 1.), 40) for y in (-9, 6)]
    if hd is not None: p3.beauty_(C, hd, p, W=.26, key=(.6, .8, 1.))
_V = {}
def VEGA(p, t):   # small pictures of her with the mouth open or closed, made once by vega.py
    k = 0 if not p.get("talk") else int(abs(math.sin(t * 9.)) * 2.99); f = f"{HERE}/art/vega{k}.jpg"; i = bpy.data.images.load(f, check_existing=True); i.use_fake_user = True; return i
# ---- fifty holes
def holes_make(d):
    import desert as de; world("kloofendal_43d_clear_puresky", rot=.6, light=.8, show=1., sat=1.1, tint=(1.06, .98, .90, 1)); sun((-.62, .30, -.52), 4.4, (1, .86, .66), .8); sand = de.m_sand(); n = 420; x = np.linspace(-520, 520, n); X, Y = np.meshgrid(x, x); Z = de.dunes(X, Y) * .8; rg = np.random.default_rng(5); HP = []; k = 0
    for j in range(5):
        for i in range(10): HP.append((-405 + i * 90 + rg.uniform(-9, 9) + (45 if j % 2 else 0), -170 + j * 88 + rg.uniform(-9, 9), rg.uniform(20, 28)))
    for hx, hy, r in HP: q = np.hypot(X - hx, Y - hy) + 2.2 * np.sin(np.arctan2(Y - hy, X - hx) * 7 + hx) + 1.1 * np.sin(np.arctan2(Y - hy, X - hx) * 17 + hy); u = q / r; Z = np.where(u < 1, -34 * (1 - np.clip(u, 0, 1) ** 5) - 3, Z + 6.5 * np.exp(-((u - 1.08) / .16) ** 2))
    i0 = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); mesh("sand", np.stack([X, Y, Z], -1).reshape(-1, 3), F=np.stack([i0, i0 + 1, i0 + n + 1, i0 + n], 1), mat=sand, smooth=True); blk = plain_("#050506", .9)
    for hx, hy, r in HP: o = mesh("deep", [(hx + r * .92 * math.cos(a), hy + r * .92 * math.sin(a), -24) for a in np.linspace(0, TAU, 40, endpoint=False)], F=[list(range(40))], mat=blk, smooth=False); dr = shape("doorbig", lambda: halls.door_panel(4.3, 4.4)); o = copy(dr, (0, 0, 0), name="brokendoor"); a = rg.uniform(0, TAU); o.matrix_world = Matrix.Translation((hx + (r + 9) * math.cos(a), hy + (r + 9) * math.sin(a), 3.)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(rg.uniform(-1.25, -.7), 4, "X") @ Matrix.Rotation(rg.uniform(-.3, .3), 4, "Y") @ Matrix.Scale(3.4, 4); o2 = copy(dr, (0, 0, 0), name="brokendoor"); o2.matrix_world = Matrix.Translation((hx + r * .55 * math.cos(a + 2), hy + r * .55 * math.sin(a + 2), -16)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(-.9, 4, "X") @ Matrix.Scale(3.0, 4)
def holes_move(p, t, d, C, hd): fog(C, [(330, .06), (560, .14), (850, .25)], (.72, .56, .42))
# ---- the mountain of crowns
def crown_(kind, broken=0):
    mt = [m_metal("#d9a03c", .22), m_metal("#c9ccd6", .22), m_metal("#b8692e", .28), m_metal("#e6b84a", .30)][kind % 4]; gem = [plain_(c, .05, 0., 1.) for c in ("#b01228", "#1656b8", "#0f8a5a")][kind % 3]; r = .32; n = 72; pk = (5, 7, 8, 6)[kind % 4]; P = []; F = []; a = np.linspace(0, TAU, n, endpoint=False); s = np.abs(((a * pk / TAU) % 1) * 2 - 1); top = .13 + .17 * s ** (1.5 if kind % 2 else .8); keep = [not (broken and .5 < x < .5 + .9) for x in a]
    for j, (rr, zz) in enumerate(((r, np.zeros(n)), (r * 1.06, top), (r * 1.02, top - .004), (r * .95, np.zeros(n)))): P += [(rr * math.cos(x), rr * math.sin(x), z) for x, z in zip(a, zz)]
    for j in range(4): F += [(j * n + i, j * n + (i + 1) % n, ((j + 1) % 4) * n + (i + 1) % n, ((j + 1) % 4) * n + i) for i in range(n) if keep[i] and keep[(i + 1) % n]]
    mesh("cr", P, F=F, mat=mt, smooth=True, sharp=40)
    for z in (.02, .10): b = [i for i in range(n) if keep[i] and keep[(i + 1) % n]]; [cyl((r * 1.035 * math.cos(a[i]), r * 1.035 * math.sin(a[i]), z), (r * 1.035 * math.cos(a[(i + 1) % n]), r * 1.035 * math.sin(a[(i + 1) % n]), z), .012, mt, seg=5) for i in b]
    for i in range(pk):
        x = TAU * (i + .5) / pk * 1.0
        if broken and .4 < x < 1.5: continue
        ball("g", (r * 1.05 * math.cos(x), r * 1.05 * math.sin(x), .06), .026, gem, 12); ball("g2", (r * 1.06 * math.cos(x + math.pi / pk), r * 1.06 * math.sin(x + math.pi / pk), .32), .024, mt, 12)
def peak(x, y): r = math.hypot(x, y * .9); return 46. * math.exp(-(r / 30.) ** 1.15) + 1.2 * math.sin(x * .5) * math.cos(y * .43) * min(1, r / 6) if r > 3.4 else 46. * math.exp(-(3.4 / 30.) ** 1.15)
PK = peak(0, 0)
def crowns_make(d):
    n = 150; x = np.linspace(-95, 95, n); X, Y = np.meshgrid(x, x); Z = np.vectorize(peak)(X, Y) - .35; i0 = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); mesh("hill", np.stack([X, Y, Z], -1).reshape(-1, 3), F=np.stack([i0, i0 + 1, i0 + n + 1, i0 + n], 1), mat=m_metal("#8a6524", .45), smooth=True); rg = np.random.default_rng(6); K = [shape(f"crown{i}", (lambda q: lambda: crown_(q % 4, q >= 4))(i)) for i in range(8)]; m = 9000
    for i in range(m):
        r = 3.6 + 72 * rg.random() ** 1.5; a = rg.uniform(0, TAU); s = rg.uniform(.8, 1.5) * (1 + r / 60); x_, y_ = r * math.cos(a), r * math.sin(a); o = bpy.data.objects.new("crown", K[int(rg.integers(8))]); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation((x_, y_, peak(x_, y_) + rg.uniform(-.12, .10))) @ Euler(tuple(rg.uniform(-1.5, 1.5, 2)) + (rg.uniform(0, 6),)).to_matrix().to_4x4() @ Matrix.Scale(s, 4)
    bk = plain_("#121017", .22, .3, .7); gd = m_metal("#d9a03c", .22); z = PK - .3; [box_((-1.7 + i * .3, -1.5 + i * .35, z + i * .22), (1.7 - i * .3, 1.6, z + (i + 1) * .22), bk, .03) for i in range(3)]; z += .66; box_((-.75, -.35, z), (.75, .95, z + .55), bk, .05); box_((-.85, .75, z), (.85, 1.05, z + 2.5), bk, .06)
    for s in (-1, 1): box_((s * .70, -.40, z + .5), (s * .92, .9, z + .95), bk, .04); box_((s * .68, -.44, z + .94), (s * .95, .9, z + 1.02), gd, .02)
    for x_, h in ((-.6, .7), (0, 1.15), (.6, .7)): o = cyl((x_, .9, z + 2.4), (x_ * 1.2, .9, z + 2.4 + h), .20, bk, .01, 4)
from mathutils import Euler
def nameword(t, k, at):   # one word made of black smoke. Nobody can read it
    rg = np.random.default_rng(2); ink = once("ink", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.002, .002, .005, 1), Roughness=.30, Coat_Weight=.6)))(N("ink"))); S = []; a = Vector(at)
    for i in range(340):
        c = rg.integers(0, 7); u0 = rg.uniform(0, TAU); L = []; sc = .8 + .4 * rg.random()
        for j in range(16):
            u = u0 + j * .10; x = (c - 3) * .15 + .062 * math.sin(u * (1 + c % 3) + c) * sc; z = .13 * math.cos(u * (1 + (c * 2) % 3) + c * 1.7) * sc; w = .012 + .10 * k; L.append((a.x + x * (1 + .5 * k) + w * math.sin(t * 1.9 + i + j * .3) * .5, a.y - .02 * math.sin(i) - .3 * k * j / 16, a.z + z * (1 + k) + w * math.cos(t * 1.6 + i * 1.3 + j * .3) * .5 + .012 * j))
        S.append(L)
    S = np.array(S); curves("name", S, np.full(S.shape[:2], .0042) * np.sin(np.linspace(.15, 3.0, 16))[None], ink); hidden(cards("nameglow", blob(1.6), [(a + Vector((0, .05, .05)), Vector((.95, 0, 0)), Vector((0, 0, .5)), (.42, .10, .75))], .35 + .3 * k))
def crowns_move(p, t, d, C, hd):
    import places3 as p3; p3.light0((.42, .30, .62), .16); area("sky1", (-30, -40, 95), (0, 0, 20), 30., (1., .74, .40), 62000); area("sky2", (60, 40, 70), (0, 0, 20), 26., (.52, .40, 1.), 42000); shaft((0, .4, PK + 34), 2.4, 4.8, 33.5, (1., .80, .50), .20); area("beam", (0, 0, PK + 26), (0, 0, PK), 4., (1., .80, .50), 3600, spread=math.radians(40))
    if p.get("name") is not None: nameword(t, p["name"], (0, -.42 + 1.12, PK + 1.75))
    if p.get("thread"): thread(p["thread"], p.get("tk", 1.), .022, t)
    sunny(p, t); motes(C, t, 70, (1, .8, .45), .7); fog(C, [(24, .06), (48, .12), (90, .24), (140, .5)], (.30, .17, .30))
    if hd is not None: p3.beauty_(C, hd, p, W=.42, key=(1., .86, .66), rim=(.62, .50, 1.))
# ---- the last door
def last_make(d): halls.corridor(-6, 3, 7.8, 5.4)
def last_move(p, t, d, C, hd):   # fly: seconds since the steel door was hit
    import places3 as p3; f = p.get("fly", -1.); p3.light0((.35, .45, .8), .08); me = shape("doorwide", lambda: halls.door_panel(7.6, 5.4))
    if f < 0: copy(me, (0, 8, 0), 0, name="last")
    else:   # it flies away like paper, behind it is the evening
        o = copy(me, (0, 0, 0), name="last"); o.matrix_world = Matrix.Translation((3.2 * f, 8 + 26 * f, 2.6 + 4.5 * f - 1.5 * f * f)) @ Euler((-3.1 * f, 1.3 * f, .8 * f)).to_matrix().to_4x4() @ Matrix.Translation((0, 0, -2.6)); hidden(mesh("evening", [(-40, 60, -8), (40, 60, -8), (40, 60, 34), (-40, 60, 34)], F=[(0, 1, 2, 3)], mat=(lambda n: n.end(n("Emission", Color=n.mix(n.rng(n.xyz(n.pos())[2], -6, 24), (1., .42, .12, 1), (.95, .62, .42, 1)), Strength=1.6)))(N("eve")), smooth=False)); area("eve", (0, 14, 3.), (0, 0, 1.), 5., (1., .55, .25), 5200 * min(1, f * 6)); halls.dusty((0, 7, .3), f * .8, 8., 40, (.9, .62, .42))
    if p.get("side"): area("side", tuple(p["side"]), (2.5, tuple(p["side"])[1] + 1.5, 1.6), .5, (1., .66, .40), 620)
    [area("top", (0, y, 5.2), (0, y, 0), 2.2, (.62, .80, 1.), 130 * p.get("lamp", 1.)) for y in (-14, -7, 0, 6)]; sunny(p, t)
    if hd is not None: p3.beauty_(C, hd, p, W=.42, key=(1., .90, .80))
