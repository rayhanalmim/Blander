"""Behind the third and fourth door: the dark room with the small sun, the fifty holes in the desert, the mountain of broken crowns, the last door."""
from stage import *; from stage import _m; import halls, rich, wild
from halls import shape
def cage(open_=0.):   # an old iron cage with a round top; the door is on the side of the camera
    ir = m_metal("#5a5048", .45); r = .30; z0 = 1.02; spin((0, 0, z0), [(r + .03, 0), (r + .03, .035), (0, .035)], ir, 40); [cyl((r * math.cos(a), r * math.sin(a), z0), (r * math.cos(a), r * math.sin(a), z0 + .42), .009, ir, seg=8) for a in np.linspace(0, TAU, 18, endpoint=False) if not (-math.pi / 2 - .62 < (a if a < math.pi else a - TAU) < -math.pi / 2 + .62)]
    for h, rr in ((.21, r), (.42, r)): [cyl((rr * math.cos(a), rr * math.sin(a), z0 + h), (rr * math.cos(b), rr * math.sin(b), z0 + h), .009, ir, seg=6) for a, b in zip(np.linspace(-math.pi / 2 + .62, 1.5 * math.pi - .62, 30), np.linspace(-math.pi / 2 + .62, 1.5 * math.pi - .62, 30)[1:])]
    for a in np.linspace(0, TAU, 12, endpoint=False): pts = [(r * math.cos(b) * math.cos(a), r * math.cos(b) * math.sin(a), z0 + .42 + .26 * math.sin(b)) for b in np.linspace(0, math.pi / 2, 8)]; [cyl(p, q, .008, ir, seg=6) for p, q in zip(pts, pts[1:])]
    [cyl((.05 * math.cos(a), 0, z0 + .73 + .05 * math.sin(a)), (.05 * math.cos(b), 0, z0 + .73 + .05 * math.sin(b)), .010, ir, seg=6) for a, b in zip(np.linspace(0, TAU, 13), np.linspace(0, TAU, 13)[1:])]
    A = -math.pi / 2 - .62; h0 = Vector((r * math.cos(A), r * math.sin(A), 0)); o_ = -open_ * 1.9
    b = set(bpy.data.objects)
    for a in np.linspace(A, -math.pi / 2 + .62, 4): cyl((r * math.cos(a), r * math.sin(a), z0 + .02), (r * math.cos(a), r * math.sin(a), z0 + .41), .008, ir, seg=8)
    for h in (.03, .21, .41): [cyl((r * math.cos(a), r * math.sin(a), z0 + h), (r * math.cos(c), r * math.sin(c), z0 + h), .008, ir, seg=6) for a, c in zip(np.linspace(A, -math.pi / 2 + .62, 8), np.linspace(A, -math.pi / 2 + .62, 8)[1:])]
    bpy.context.view_layer.update(); R = Matrix.Translation(h0) @ Matrix.Rotation(o_, 4, "Z") @ Matrix.Translation(-h0)
    for o in [o for o in bpy.data.objects if o not in b]: o.matrix_world = R @ o.matrix_world
def darkroom_make(d):
    wall = pbr("dark_rock_02", .35, "#d4dcee", .5, 1.7, (.4, .85), .8, .03); fl = pbr("cobblestone_floor_04", .4, "#7a8094", .4, .6, (.25, .7), .8, .02); dk = m_metal("#3a414c", .42); box_((-6, -8, -.2), (6, 7, 0), fl, 0); box_((-6.4, 6.5, 0), (6.4, 7, 6), wall, 0); [box_((s * 6, -8, 0), (s * 6.4, 7, 6), wall, 0) for s in (-1, 1)]; box_((-6.4, -8, 5.2), (6.4, 7, 5.6), wall, 0); [box_((s * 1.05 if s > 0 else -6.4, -8.4, 0), (6.4 if s > 0 else -1.05, -8, 5.4), wall, 0) for s in (-1, 1)]; box_((-1.05, -8.4, 2.7), (1.05, -8, 5.4), wall, 0); [box_((s * 1.12 - .12, -8.05, 0), (s * 1.12 + .12, -7.86, 2.8), dk, .03) for s in (-1, 1)]; box_((-1.24, -8.05, 2.66), (1.24, -7.86, 2.9), dk, .03); rich.doorview(); rich.cellar()
    for x in (-4, 4): box_((x - .3, 6.0, 0), (x + .3, 6.6, 5.4), dk, .06)
    for x, y in ((-5.4, 2), (5.4, 2), (-5.4, -3), (5.4, -3)): box_((x - .35, y - .3, 0), (x + .35, y + .3, 5.4), dk, .06)
    wd_ = pbr("weathered_brown_planks", .8, "#8a6a50", .8, .9, (.5, .9), .6, .006); cyl((0, 0, 0), (0, 0, .94), .13, wd_, .10, 20); spin((0, 0, .94), [(.42, 0), (.44, .03), (.42, .07), (0, .08)], wd_, 48); rg = np.random.default_rng(4)
    for n_, x, y, s in (("wooden_crate_01", -3.6, 3.2, 1.2), ("wooden_crate_01", -4.4, 1.6, 1.), ("wine_barrel_01", 3.9, 3.6, 1.), ("wooden_barrels_01", 4.4, .8, 1.), ("wooden_crate_01", 3.0, 4.6, 1.4), ("wooden_stool_01", -2.6, 1.0, 1.), ("wooden_bucket_01", 2.4, 2.4, 1.2)): put(n_, (x, y, 0), rg.uniform(0, 360), s)
    for i in range(9):   # spider webs of dust in the corners: thin lines
        a = Vector((rg.uniform(-5.8, 5.8), 6.4, rg.uniform(3.5, 5.1))); [cyl(a, a + Vector((rg.uniform(-1.4, 1.4), -rg.uniform(.2, 1.5), rg.uniform(-.3, .6))), .002, plain_("#cfd2da", .9), seg=4) for _ in range(1)]
def motes(C, t, n=90, col=(1, .62, .30), k=.55):   # dust in the light
    rg = np.random.default_rng(3); fw = -Vector(C.col[2][:3]); L = []
    for i in range(n): z = rg.uniform(.8, 5.); p = C.translation + fw * z + Vector(C.col[0][:3]) * rg.uniform(-.9, .9) * z * .7 + Vector(C.col[1][:3]) * rg.uniform(-.5, .5) * z * .7 + Vector((math.sin(t * .4 + i) * .06, math.cos(t * .3 + i) * .06, math.sin(t * .23 + 2 * i) * .08)); s = .0045 * (1 + 2.5 * rg.random() ** 5); L.append((p, Vector(C.col[0][:3]) * s, Vector(C.col[1][:3]) * s, col))
    cards("motes", blob(1.5), L, k)
def sunny(p, t, C=None):   # the small sun as the shot list wants it: [x, y, z (Blender), brightness, look x, y, z, lid, mouth, sad, size]
    q = p.get("sun")
    if not q: return
    x, y, z, k, a, b, c, lid, m, sad, size = q; sh = p.get("shiver", 0.) * .006 * math.sin(t * 57); tiny((x + sh, y, z + sh * .5), (a, b, c), k, .062 * size, lid, m, sad, t, asleep=lid < .15, shine=p.get("shine", 1.))
def lampat(q, W):   # its light in the whole room
    l = bpy.data.lights.new("warm", "POINT"); l.energy = W; l.color = (1, .50, .18); l.shadow_soft_size = .3; o = bpy.data.objects.new("warm", l); bpy.context.scene.collection.objects.link(o); o.location = (q[0], q[1] + .02, q[2] + .9)
def linked(o, obs, state):   # which things a lamp shines on
    c = bpy.data.collections.get("link_" + state) or bpy.data.collections.new("link_" + state); [c.objects.unlink(q) for q in list(c.objects)]; o.light_linking.receiver_collection = c
    for q in obs or (): c.objects.link(q)
    for q in c.collection_objects: q.light_linking.link_state = state
def notfor(o, obs): obs and linked(o, obs, "EXCLUDE")   # he wears black: the strong light from the door must not make his suit blue
def only(o, obs): linked(o, obs, "INCLUDE") if obs else o.hide_set(True); o.hide_render = not obs
def darkroom_move(p, t, d, C, hd):
    import places3 as p3; p3.light0((.30, .42, .75), .022 + .9 * p.get("noon", 0.)); rich.cellar_light(p); cage(p.get("cage", 0.)); sunny(p, t); shaft((-4.6, 1.8, 5.0), .35, 1.5, 4.9, (.50, .68, 1.), .16); dl = area("doorlight", (0, -7.6, 2.2), (0, 6, 3.4), 1.6, (.42, .62, 1.), 1900 * p.get("door", 1.)); notfor(dl, d.get("wex")); only(area("doorself", (0, -7.6, 3.2), (0, 0, 1.2), 1.6, (.66, .79, 1.), 420 * p.get("door", 1.)), d.get("wex")); q = p.get("sun"); q and lampat(q, 95 * q[3]); motes(C, t)
    if p.get("noon"): area("noon", (0, -1, 5.), (0, 0, 0), 7., (1., .95, .84), 2600 * p["noon"])
    if p.get("screen"): screen(p, t)
    if hd is not None: p3.beauty_(C, hd, p, W=.12 + .5 * p.get("noon", 0.), key=(.62, .76, 1.), rim=(.5, .7, 1.))
def noonroom_move(p, t, d, C, hd):   # the corridor in the one second of noon, and before and after it
    import places3 as p3; k = p.get("noon", 0.); p3.light0((1., .97, .90), .05 + 1.5 * k); halls.lampover(0, 3.3, 1.); sunny(p, t); [area("top", (0, y, 4.0), (0, y, 0), 3.0, (1., .95, .86), 60 + 900 * k) for y in (-20, -14, -8, -2, 4, 10, 17)]
    if hd is not None: p3.beauty_(C, hd, p, W=.36 + .3 * k)
def scr_im(k):   # a screen of the control room: waves, a round radar, a map of doors, lines of text
    im = Im.new("RGB", (640, 400), (4, 14, 26)); d = ImageDraw.Draw(im); rg = np.random.default_rng(70 + k); c = ((70, 190, 255), (90, 230, 255), (255, 96, 60), (120, 255, 200))[k % 4]; dim = tuple(v // 4 for v in c)
    for x in range(0, 640, 40): d.line((x, 0, x, 400), fill=(8, 26, 44))
    for y in range(0, 400, 40): d.line((0, y, 640, y), fill=(8, 26, 44))
    if k % 4 == 0: [d.line([(x, 90 + j * 105 + 34 * math.sin(x * (.02 + .013 * j) + k) * math.sin(x * .006 + j) + rg.uniform(-5, 5)) for x in range(20, 620, 5)], fill=c, width=4) for j in range(3)]
    if k % 4 == 1: [d.ellipse((320 - r, 200 - r, 320 + r, 200 + r), outline=c, width=4) for r in (60, 115, 170)]; d.pieslice((150, 30, 490, 370), 200, 245, fill=dim); [d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=c) for x, y in rg.uniform((180, 60), (460, 340), (7, 2))]
    if k % 4 == 2: [d.rectangle((60 + 110 * i, 50 + 110 * j, 140 + 110 * i, 130 + 110 * j), outline=c, width=4, fill=dim if (i + j) % 3 else c) for i in range(5) for j in range(3)]
    if k % 4 == 3: [d.rectangle((40, 40 + 30 * j, 40 + int(rg.uniform(120, 540)), 52 + 30 * j), fill=c if j % 4 else (255, 200, 90)) for j in range(11)]
    i = bpy.data.images.new(f"scr{k}", 640, 400); q = np.ones((400, 640, 4), np.float32); q[..., :3] = np.asarray(im, np.float32)[::-1] / 255; i.pixels.foreach_set(q.ravel()); i.pack(); return i
def vega_make(d):   # her control room: a wall of screens behind her, people at desks, red lamps
    rg = np.random.default_rng(12); dk = m_metal("#2a333f", .45); lt = m_metal("#5a6675", .4); box_((-8, 5.0, 0), (8, 5.4, 6), dk, 0); box_((-8, -4, -.2), (8, 5, 0), dk, 0); M = [(lambda k: (lambda n: n.end(n("Emission", Color=n("TexImage", {"image": scr_im(k)}, Vector=n("TexCoord").outputs["UV"]).outputs[0], Strength=2.0)))(N(f"scr{k}")))(k) for k in range(8)]
    for j in range(3):
        for i in range(8): x = -5.6 + i * 1.6; z = 1.0 + j * 1.08; board((x, 4.90, z), 1.46, .94, M[(i * 3 + j * 5) % 8]); [box_((x - .76, 4.86, z + e * .50 - .025), (x + .76, 4.98, z + e * .50 + .025), lt, 0) for e in (-1, 1)]; box_((x - .80, 4.84, z - .52), (x - .74, 4.98, z + .52), lt, 0)
    for i, x in enumerate((-3.2, -1.5, 1.7, 3.4)): box_((x - .75, 2.9, .72), (x + .75, 3.6, .78), lt, .01); board((x, 3.35, 1.10), .62, .40, M[(i * 3 + 1) % 8], (-1, 0, 0)); copy(press(("desk1", "desk2", "desk1", "desk2")[i], "stand", 0.)[0], (x + .1, 4.1, -.22), 0)
    for x in (-5.2, 5.2, 0): cyl((x, 4.7, 4.5), (x, 4.7, 4.75), .16, m_glow("#ff2a1a", 2.6), seg=20)
    for x in (-4.4, 4.4): box_((x - .25, 1.6, 0), (x + .25, 2.1, 5.8), dk, .04); box_((x - .28, 1.55, 1.2), (x - .22, 1.6, 4.8), m_glow("#59c8ff", 1.6), 0)
def vega_move(p, t, d, C, hd):
    import places3 as p3; p3.light0((.30, .45, .85), .05); area("sc", (-1.6, -1.8, 1.9), (0, 0, 1.5), 1.2, (.50, .75, 1.), 60); area("redl", (2.6, .8, 2.4), (0, 0, 1.5), .8, (1., .25, .15), 90 * (.6 + .4 * math.sin(t * 4))); area("back", (0, 1.4, 4.6), (0, 4.4, .8), 3., (.40, .65, 1.), 160)
    if hd is not None: p3.beauty_(C, hd, p, W=.34, key=(1., .88, .78), rim=(1., .32, .2))
def screen(p, t):   # a screen on the wall, cold light. Vega stands behind it (she is a person in front of a dark wall, seen through the frame)
    pass
def comms_make(d):   # the screen on the corridor wall: Vega seen in it. She stands in her own small set at y = 30
    halls.corridor(-4, 4, doors=((-1, -10),)); [setattr(o, "location", (o.location.x, o.location.y - 2., o.location.z)) for o in bpy.data.objects if o.name.startswith("bay")]; dk = m_metal("#222a35", .3); X = 2.55; box_((X - .02, -1.75, .95), (X + .16, 1.75, 3.05), dk, .05); [cyl((X + .02, s * 1.2, 3.0), (X + .02, s * 1.2, 4.2), .03, dk, seg=8) for s in (-1, 1)]
def comms_move(p, t, d, C, hd):
    import places3 as p3; p3.light0((.35, .45, .8), .06); f = HERE + "/art/vega-screen.jpg"; halls.lampover(-14, 3.3, 1.); sunny(p, t)
    n = N("scr"); u = n("TexCoord").outputs["UV"]; y = n.xyz(u)[1]; c = n("TexImage", {"image": VEGA(p, t)}, Vector=u).outputs[0]; ln = n.math("ADD", .82, n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", y, 620.)), .18)); m = n.end(n("Emission", Color=c, Strength=n.math("MULTIPLY", ln, 1.35 * p.get("on", 1.)))); b = board((2.52, 0, 2.0), 3.3, 1.9, m, (0, -1, 0)); hidden(b); area("scrl", (2.4, 0, 2.0), (0, 0, 1.4), 1.6, (.55, .78, 1.), 130 * p.get("on", 1.)); [area("top", (0, y, 4.1), (0, y, 0), 1.6, (.55, .76, 1.), 40) for y in (-9, 6)]
    if hd is not None: p3.beauty_(C, hd, p, W=.26, key=(.6, .8, 1.))
_V = {}
def VEGA(p, t):   # small pictures of her with the mouth open or closed, made once by vega.py
    k = 0 if not p.get("talk") else int(abs(math.sin(t * 9.)) * 2.99); f = f"{HERE}/art/vega{k}.jpg"; i = bpy.data.images.load(f, check_existing=True); i.use_fake_user = True; return i
# ---- fifty holes
def shaftring(k):
    rg = np.random.default_rng(80 + k); n = 96; P = []; F = []; a = np.linspace(0, TAU, n, endpoint=False); top = 2.6 + 1.6 * np.sin(a * 3 + k) * np.sin(a * 7) + rg.uniform(-.7, .7, n) - 5.5 * np.clip(np.cos(a - k) - .80, 0, 1) * 5
    for r, z in ((1., np.full(n, -34.)), (1., top), (1.13, top - .3), (1.17, np.full(n, -6.))): P += [(r * 24 * math.cos(b), r * 24 * math.sin(b), q) for b, q in zip(a, z)]
    for j in range(3): F += [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
    mesh("ring", P, F=F, mat=pbr("white_rough_plaster", .05, "#8f877c", .6, .85, (.6, .95), .6, .2), smooth=False); st_ = m_metal("#4a5058", .45)
    for z in (-3, -9, -16): spin((0, 0, z), [(23.9, 0), (22.6, 0), (22.6, 1.0), (23.9, 1.0)], st_, 64)
    for i in range(16): b = rg.uniform(0, TAU); q = Vector((24.8 * math.cos(b), 24.8 * math.sin(b), 1.)); cyl(q, q + Vector((rg.uniform(-3, 3), rg.uniform(-3, 3), rg.uniform(3, 7))), .22, st_, .12, 8)
    for i in range(26): b = rg.uniform(0, TAU); r = 24 * rg.uniform(1.15, 1.7); s_ = rg.uniform(.6, 2.4); box_((r * math.cos(b) - s_, r * math.sin(b) - s_ * .7, -.5), (r * math.cos(b) + s_, r * math.sin(b) + s_ * .7, s_ * .8), pbr("white_rough_plaster", .05, "#8f877c", .6, .85, (.6, .95), .6, .2), .1)
def holes_make(d):
    import desert as de; world("kloofendal_48d_partly_cloudy_puresky", rot=.6, light=.8, show=1., sat=1.1, tint=(1.06, .98, .90, 1)); sun((-.80, .34, -.36), 4.6, (1, .80, .58), .8); sand = de.m_sand(); n = 420; x = np.linspace(-520, 520, n); X, Y = np.meshgrid(x, x); Z = de.dunes(X, Y) * .8; rg = np.random.default_rng(5); HP = []; k = 0
    for j in range(5):
        for i in range(10): HP.append((-405 + i * 90 + rg.uniform(-9, 9) + (45 if j % 2 else 0), -170 + j * 88 + rg.uniform(-9, 9), rg.uniform(20, 28)))
    for hx, hy, r in HP: q = np.hypot(X - hx, Y - hy) + 2.2 * np.sin(np.arctan2(Y - hy, X - hx) * 7 + hx) + 1.1 * np.sin(np.arctan2(Y - hy, X - hx) * 17 + hy); u = q / r; Z = np.where(u < 1, -46., Z + 6.5 * np.exp(-((u - 1.08) / .16) ** 2))
    i0 = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); mesh("sand", np.stack([X, Y, Z], -1).reshape(-1, 3), F=np.stack([i0, i0 + 1, i0 + n + 1, i0 + n], 1), mat=sand, smooth=True); blk = plain_("#050506", .9)
    [copy(wild.butte(i % 4, "mesa", *((70, 48, 62), (54, 60, 78), (95, 50, 54), (44, 40, 70))[i % 4]), ((620 + 60 * ((i * 11) % 7)) * math.sin(a + .1 * math.sin(i * 5)), (620 + 60 * ((i * 11) % 7)) * math.cos(a + .1 * math.sin(i * 5)), -6), i * 67, .45 + 1.5 * ((i * 7) % 5) / 5, name="butte") for i, a in enumerate(np.arange(0, TAU, TAU / 19))]; [copy(shape(f"shaft{j % 4}", (lambda q: lambda: shaftring(q))(j % 4)), (hx, hy, 0), j * 47, r / 23.) for j, (hx, hy, r) in enumerate(HP)]
    for hx, hy, r in HP: o = mesh("deep", [(hx + r * .92 * math.cos(a), hy + r * .92 * math.sin(a), -31) for a in np.linspace(0, TAU, 40, endpoint=False)], F=[list(range(40))], mat=blk, smooth=False); dr = shape("doorbig", lambda: halls.door_panel(4.3, 4.4)); o = copy(dr, (0, 0, 0), name="brokendoor"); a = rg.uniform(0, TAU); o.matrix_world = Matrix.Translation((hx + (r + 9) * math.cos(a), hy + (r + 9) * math.sin(a), 3.)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(rg.uniform(-1.25, -.7), 4, "X") @ Matrix.Rotation(rg.uniform(-.3, .3), 4, "Y") @ Matrix.Scale(5.2, 4); o2 = copy(dr, (0, 0, 0), name="brokendoor"); o2.matrix_world = Matrix.Translation((hx + r * .55 * math.cos(a + 2), hy + r * .55 * math.sin(a + 2), -9)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(-.9, 4, "X") @ Matrix.Scale(4.6, 4)
def holes_move(p, t, d, C, hd): fog(C, [(330, .06), (560, .14), (850, .25)], (.72, .56, .42))
# ---- the mountain of crowns
def bead(at, r, mat): spin(at, [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(.01, math.pi - .01, 8)], mat, 12)
def crown_(kind, broken=0):
    mt = [m_metal("#d9a03c", .22), m_metal("#c9ccd6", .22), m_metal("#b8692e", .28), m_metal("#e6b84a", .30)][kind % 4]; gem = [plain_(c, .05, 0., 1.) for c in ("#b01228", "#1656b8", "#0f8a5a")][kind % 3]; r = .32; n = 72; pk = (5, 7, 8, 6)[kind % 4]; P = []; F = []; a = np.linspace(0, TAU, n, endpoint=False); s = np.abs(((a * pk / TAU) % 1) * 2 - 1); top = .13 + .17 * s ** (1.5 if kind % 2 else .8); keep = [not (broken and .5 < x < .5 + .9) for x in a]
    for j, (rr, zz) in enumerate(((r, np.zeros(n)), (r * 1.06, top), (r * 1.02, top - .004), (r * .95, np.zeros(n)))): P += [(rr * math.cos(x), rr * math.sin(x), z) for x, z in zip(a, zz)]
    for j in range(4): F += [(j * n + i, j * n + (i + 1) % n, ((j + 1) % 4) * n + (i + 1) % n, ((j + 1) % 4) * n + i) for i in range(n) if keep[i] and keep[(i + 1) % n]]
    mesh("cr", P, F=F, mat=mt, smooth=True, sharp=40)
    for z in (.02, .10): b = [i for i in range(n) if keep[i] and keep[(i + 1) % n]]; [cyl((r * 1.035 * math.cos(a[i]), r * 1.035 * math.sin(a[i]), z), (r * 1.035 * math.cos(a[(i + 1) % n]), r * 1.035 * math.sin(a[(i + 1) % n]), z), .012, mt, seg=5) for i in b]
    for i in range(pk):
        x = TAU * (i + .5) / pk * 1.0
        if broken and .4 < x < 1.5: continue
        bead((r * 1.05 * math.cos(x), r * 1.05 * math.sin(x), .06), .030, gem); bead((r * 1.06 * math.cos(x + math.pi / pk), r * 1.06 * math.sin(x + math.pi / pk), .315), .020, mt)
def peak(x, y): r = math.hypot(x, y * .9); return 46. * math.exp(-(r / 30.) ** 1.15) + 1.2 * math.sin(x * .5) * math.cos(y * .43) * min(1, r / 6) * min(1, max(0, (70 - r) / 30)) if r > 3.4 else 46. * math.exp(-(3.4 / 30.) ** 1.15)
PK = peak(0, 0)
def crowns_make(d):
    n = 150; x = np.linspace(-95, 95, n); X, Y = np.meshgrid(x, x); Z = np.vectorize(peak)(X, Y) - .35; i0 = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); mesh("hill", np.stack([X, Y, Z], -1).reshape(-1, 3), F=np.stack([i0, i0 + 1, i0 + n + 1, i0 + n], 1), mat=m_metal("#8a6524", .45), smooth=True); rg = np.random.default_rng(6); K = [shape(f"crown{i}", (lambda q: lambda: crown_(q % 4, q >= 4))(i)) for i in range(8)]; m = 13000
    for i in range(m):
        r = 3.6 + 88 * rg.random() ** 1.35; a = rg.uniform(0, TAU); s = rg.uniform(.8, 1.5) * (1 + r / 60); x_, y_ = r * math.cos(a), r * math.sin(a); o = bpy.data.objects.new("crown", K[int(rg.integers(8))]); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation((x_, y_, peak(x_, y_) + rg.uniform(-.12, .10))) @ Euler(tuple(rg.uniform(-1.5, 1.5, 2)) + (rg.uniform(0, 6),)).to_matrix().to_4x4() @ Matrix.Scale(s, 4)
    kinghall(); bk = plain_("#121017", .42, .2, .15); gd = m_metal("#d9a03c", .22); z = PK - .3; [box_((-1.7 + i * .3, -1.5 + i * .35, z + i * .22), (1.7 - i * .3, 1.6, z + (i + 1) * .22), bk, .03) for i in range(3)]; z += .66; box_((-.75, -.35, z), (.75, .95, z + .55), bk, .05); box_((-.85, .75, z), (.85, 1.05, z + 2.5), bk, .06)
    for s in (-1, 1): box_((s * .70, -.40, z + .5), (s * .92, .9, z + .95), bk, .04); box_((s * .68, -.44, z + .94), (s * .95, .9, z + 1.02), gd, .02)
    for x_, h in ((-.6, .7), (0, 1.15), (.6, .7)): o = cyl((x_, .9, z + 2.4), (x_ * 1.2, .9, z + 2.4 + h), .20, bk, .01, 4)
from mathutils import Euler
def kinghall():   # the hall around the mountain: giant columns, dark arches, stone kings that look down
    st_ = rich.m_cut("#8d84ac", 5., 11., .8, grain=.18); gd = m_metal("#d9a03c", .3); n = 16; R = 104.
    def col(): spin((0, 0, -6), [(7.5, 0), (7.5, 5), (5.4, 7), (4.8, 40), (4.8, 84), (6.4, 88), (8.5, 92), (8.5, 98)], st_, 28); [spin((0, 0, z), [(5.0, 0), (5.7, .8), (5.0, 1.6)], gd, 28) for z in (3, 40, 78)]
    def arch():   # between two columns, a dark arch with a point
        P = []; F = []; m = 24
        for j in range(m + 1): u = j / m * 2 - 1; z = 62 + 26 * (1 - abs(u) ** 1.7); P += [(u * 17, 0, z), (u * 17, 0, 98), (u * 17, 5, z), (u * 17, 5, 98)]
        for j in range(m): a, b = j * 4, j * 4 + 4; F += [(a, b, b + 1, a + 1), (a, a + 2, b + 2, b)]
        mesh("arch", P, F=F, mat=st_, smooth=False)
    dk = plain_("#08070c", .9); gl = once("kinggl", lambda: (lambda q: q.end(q("Emission", Color=(1., .55, .18, 1), Strength=5.)))(N("kinggl")))
    def cloak():   # a long cloak with real folds
        m = 96; q = 14; P = []; F = []
        for j in range(q):
            u = j / (q - 1); z = 41 - 45 * u; r = 5.6 + 6.6 * u ** .7
            for i in range(m): a = TAU * i / m; w = 1 + (.03 + .10 * u) * math.sin(a * 13 + 1.5 * math.sin(a * 3)); P.append((r * w * 1.12 * math.cos(a), r * w * .86 * math.sin(a) + 2, z))
        for j in range(q - 1): F += [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m) for i in range(m)]
        mesh("cloak", P, F=F, mat=st_, smooth=True)
    def king_():   # a king of stone with a crown, a beard and a sword that is taller than a house
        cloak(); box_((-10, -13, -6), (10, 13, -1), st_, .6); box_((-9, 9, -4), (9, 12, 58), st_, 1.); spin((0, 1, 36), [(9.6, 0), (9.2, 3), (6.5, 6.5), (3.2, 9)], st_, 32)
        spin((0, 0, 44), [(2.6, 0), (4.3, 2.5), (4.7, 6), (4.4, 9.5), (4.2, 11)], st_, 32); box_((-4.2, -5.2, 51.2), (4.2, -3.4, 52.6), st_, .4); box_((-.8, -6.3, 47.6), (.8, -4., 51.6), st_, .4)
        for s in (-1, 1): bead((s * 2., -4.35, 50.3), .95, dk); bead((s * 2., -5.05, 50.2), .30, gl); cyl((s * 8.6, 0, 40), (s * 10.5, -5, 27), 3., st_, 2.5, 18); cyl((s * 10.5, -5, 27), (s * 1.6, -12.5, 25.5), 2.5, st_, 1.9, 18); bead((s * 1.4, -12.8, 25.4), 2.3, st_)
        for k in range(5): x = (k - 2) * 1.35; cyl((x, -3.9, 47.2), (x * .55, -6.6, 37 + abs(k - 2) * 2.2), 1.15, st_, .25, 10)
        spin((0, 0, 53.4), [(4.5, 0), (4.9, .5), (4.6, 1.2), (4.9, 3.0), (4.6, 3.0), (4.2, 0)], gd, 32); [cyl((4.7 * math.sin(TAU * k / 7), -4.7 * math.cos(TAU * k / 7), 56), (5.6 * math.sin(TAU * k / 7), -5.6 * math.cos(TAU * k / 7), 61.5), 1.35, gd, .08, 8) for k in range(7)]
        sw = m_metal("#4a4438", .62); cyl((0, -13, 21), (0, -13, 30), .7, sw, seg=12); mesh("blade", [(-1.7, -13, 22), (0, -13.7, 22), (1.7, -13, 22), (0, -12.4, 22), (-1.5, -13, 0), (0, -13.6, 0), (1.5, -13, 0), (0, -12.4, 0), (0, -13, -4), (0, -13, -4), (0, -13, -4), (0, -13, -4)], F=[(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (4, 8, 9, 5), (5, 9, 10, 6), (6, 10, 11, 7), (7, 11, 8, 4)], mat=sw, smooth=False); [cyl((0, -13, 22.4), (s * 5.6, -13, 21.2 - .5), .9, gd, .45, 12) for s in (-1, 1)]; bead((0, -13, 30.4), 1.4, gd)
    for i in range(n): a = TAU * i / n; copy(shape("kcol", col), (R * math.sin(a), R * math.cos(a), 0)); b = a + TAU / n / 2; copy(shape("karch", arch), (R * math.sin(b), R * math.cos(b), 0), -math.degrees(b), 1.2); copy(shape("kking", king_), (R * 1.16 * math.sin(b), R * 1.16 * math.cos(b), 0), -math.degrees(b)); area("kl", (R * .80 * math.sin(b), R * .80 * math.cos(b), 6), (R * 1.16 * math.sin(b), R * 1.16 * math.cos(b), 42), 7., ((1., .52, .20), (.45, .42, 1.))[i % 2], (150000, 100000)[i % 2])
    rich.windows(R, n); rich.bowls(); spin((0, 0, -7), [(0, 0), (135, 0), (135, 110)], st_, 48)
def nameword(t, k, at):   # one word made of black smoke. Nobody can read it
    rg = np.random.default_rng(2); ink = once("ink", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.001, .001, .003, 1), Roughness=.62, Coat_Weight=.04)))(N("ink"))); S = []; a = Vector(at)
    for i in range(340):
        c = rg.integers(0, 7); u0 = rg.uniform(0, TAU); L = []; sc = .8 + .4 * rg.random()
        for j in range(16):
            u = u0 + j * .10; x = (c - 3) * .15 + .062 * math.sin(u * (1 + c % 3) + c) * sc; z = .13 * math.cos(u * (1 + (c * 2) % 3) + c * 1.7) * sc; w = .012 + .10 * k; L.append((a.x + x * (1 + .5 * k) + w * math.sin(t * 1.9 + i + j * .3) * .5, a.y - .02 * math.sin(i) - .3 * k * j / 16, a.z + z * (1 + k) + w * math.cos(t * 1.6 + i * 1.3 + j * .3) * .5 + .012 * j))
        S.append(L)
    S = np.array(S); curves("name", S, np.full(S.shape[:2], .0042) * np.sin(np.linspace(.15, 3.0, 16))[None], ink); hidden(cards("nameglow", blob(1.6), [(a + Vector((0, .05, .05)), Vector((.95, 0, 0)), Vector((0, 0, .5)), (.42, .10, .75))], .35 + .3 * k))
def crowns_move(p, t, d, C, hd):
    import places3 as p3; p3.light0((.42, .30, .62), .16); area("sky1", (-30, -40, 95), (0, 0, 20), 30., (1., .74, .40), 62000); area("sky2", (60, 40, 70), (0, 0, 20), 26., (.52, .40, 1.), 42000); shaft((0, .4, PK + 34), 2.4, 4.8, 33.5, (1., .80, .50), .20); area("beam", (0, 0, PK + 26), (0, 0, PK), 4., (1., .80, .50), 1700, spread=math.radians(40))
    if p.get("name") is not None: nameword(t, p["name"], (0, -.42 + 1.12, PK + 1.75))
    if p.get("thread"): thread(p["thread"], p.get("tk", 1.), .022, t)
    sunny(p, t); motes(C, t, 70, (1, .8, .45), .7); fog(C, [(30, .06), (60, .12), (95, .20)], (.085, .050, .115))
    if hd is not None: p3.beauty_(C, hd, p, W=.42, key=(1., .86, .66), rim=(.62, .50, 1.))
# ---- the last door
def lastdoor():   # the last door: the steel plate with a ring of light around the sign, twelve bolts, six thick bars, pistons, red lamps. All one piece, because it flies away as one
    halls.door_panel(7.6, 5.4); st_ = m_metal("#8a94a4", .24); dk = m_metal("#2c3440", .36); cu = m_metal("#b87848", .28); am = m_glow("#ff8a3c", 3.4); rd = m_glow("#ff2a18", 5.); li = m_glow("#7fd0ff", 2.2); yl = plain_("#e3a51d", .45); c = Vector((0, 0, 5.4 * .54)); Q = Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, "X")
    L = [spin((0, 0, 0), p, m, 96) for p, m in (([(1.80, .02), (1.80, .26), (1.90, .34), (2.14, .34), (2.26, .22), (2.26, .02)], st_), ([(1.72, .04), (1.80, .04), (1.80, .14), (1.72, .14)], am), ([(2.27, .06), (2.34, .10), (2.27, .14)], dk))]
    for i in range(12): a = TAU * i / 12; x, y = 2.02 * math.cos(a), 2.02 * math.sin(a); L += [cyl((x, y, .30), (x, y, .44), .105, dk, .09, 6), cyl((x, y, .44), (x, y, .47), .045, am if i % 3 == 0 else st_, seg=12)]
    for o in L: o.matrix_world = Q @ o.matrix_world
    for s in (-1, 1):
        for z in (1.35, 2.9, 4.45):   # bars that go into the wall
            r0 = 1.62 if z != 2.9 else 2.36; cyl((s * r0, -.24, z), (s * 3.86, -.24, z), .15, st_, seg=24); [(cyl((s * x, -.24, z), (s * (x + .24), -.24, z), .25, dk, seg=24, bev=.02), cyl((s * (x + .09), -.24, z), (s * (x + .15), -.24, z), .258, am if x > 3 else yl, seg=24)) for x in ((2.55, 3.35) if z != 2.9 else (2.62, 3.35))]
        cyl((s * 3.0, -.20, 1.65), (s * 3.0, -.20, 2.25), .10, st_, seg=18); cyl((s * 3.0, -.20, 2.05), (s * 3.0, -.20, 2.62), .15, dk, seg=18); cyl((s * 3.0, -.20, 3.55), (s * 3.0, -.20, 4.15), .10, st_, seg=18); cyl((s * 3.0, -.20, 3.18), (s * 3.0, -.20, 3.75), .15, dk, seg=18)
        cyl((s * 2.2, -.06, 5.12), (s * 2.2, -.20, 5.12), .20, dk, seg=24); spin((s * 2.2, -.22, 5.02), [(.13, 0), (.13, .12), (.07, .20), (0, .21)], rd, 20)
        for i in range(3): cyl((s * (.5 + .16 * i), -.10, 5.36), (s * (.5 + .16 * i), -.10, 4.95), .035, (cu, dk, cu)[i], seg=10)
        box_((s * 1.05 - .42, -.16, .42), (s * 1.05 + .42, -.04, .74), dk, .02); [box_((s * 1.05 - .34 + j * .14, -.17, .50), (s * 1.05 - .26 + j * .14, -.158, .54 + .04 * ((j * 3) % 4)), li if j % 2 else am, 0) for j in range(5)]
def last_make(d):
    if d["post"].get("v") == "out":   # behind the flying door is the real land in the evening
        import desert; b = set(bpy.data.objects); desert.land(); wild.mountains(desert.gz); wild.near(desert.gz); copy(shape("dfence", desert.fence), (0, 0, 0)); copy(shape("droad", desert.roadstrip), (0, 0, 0)); import city3; city3.city(); M = Matrix.Translation((-15, 33.5, -.05))
        for o in [o for o in bpy.data.objects if o not in b]: o.matrix_world = M @ o.matrix_world
    halls.corridor(-11, 3, 7.8, 5.4, shut=((-1, -12.5), (1, -9), (-1, -5.2), (1, -1.4), (-1, 2.4)), milk=True); copy(shape("vault", lambda: halls.vaultdoor(2.3)), (0, -43.6, 0), 180, name="vault"); box_((-5, -45, -1), (5, -44, 7), m_metal("#1a2028", .5), 0); lt = m_glow("#cfe4ff", 3.2); [box_((-1.1, y - .5, 5.12), (1.1, y + .5, 5.18), lt, 0) for y in np.arange(-41, -12, 4.)]
def last_move(p, t, d, C, hd):   # fly: seconds since the steel door was hit
    import places3 as p3; f = p.get("fly", -1.); p3.light0((.35, .45, .8), .08); me = shape("lastdoor", lastdoor)
    if f < 0: copy(me, (0, 8, 0), 0, name="last"); [area("redl", (sx * 2.2, 6.6, 5.0), (sx * 1.6, 8, 2.2), .4, (1., .20, .10), 130 * (.55 + .45 * math.sin(t * 3.2 + sx))) for sx in (-1, 1)]
    else:   # it flies away like paper, behind it is the evening
        o = copy(me, (0, 0, 0), name="last"); o.matrix_world = Matrix.Translation((3.2 * f, 8 + 26 * f, 2.6 + 4.5 * f - 1.5 * f * f)) @ Euler((-3.1 * f, 1.3 * f, .8 * f)).to_matrix().to_4x4() @ Matrix.Translation((0, 0, -2.6)); w0 = p3.light0((.62, .55, .62), .16); wild.dusk(w0, 1., .05, .9); sun((.05, 1, -.16), 4.2, (1, .55, .29), .6); area("eve", (0, 14, 3.), (0, 0, 1.), 5., (1., .55, .25), 5200 * min(1, f * 6)); halls.dusty((0, 7, .3), f * .8, 8., 40, (.9, .62, .42))
    for i, (sd, y, T) in enumerate(p.get("burst", [])):   # side doors that fly out of the walls
        u = t - T; pm = shape("doorside", lambda: halls.door_panel(2.6, 3.4))
        if u < 0: q = copy(pm, (sd * 3.72, y, 0), 90 * sd, name="sdoor"); continue
        k = min(1., u / .75); q = copy(pm, (0, 0, 0), name="sdoor"); q.matrix_world = Matrix.Translation((sd * (3.7 - 4.6 * k), y + .8 * k, 1.7 + 1.5 * math.sin(math.pi * k) - 1.45 * k * k)) @ Euler((-1.45 * k * k - .1, 0, 0)).to_matrix().to_4x4() @ Matrix.Rotation(math.radians(90 * sd) + .7 * k, 4, "Z") @ Matrix.Translation((0, 0, -1.7)); halls.dusty((sd * 3.4, y, .4), u * .8, 2.6, 12, (.55, .62, .72)) if u < 2.4 else None; area("sd", (sd * 5.2, y, 2.), (0, y, .6), 1.6, (.55, .80, 1.) if i % 2 else (1., .62, .30), 900 * min(1, u * 5))
    if p.get("side"): area("side", tuple(p["side"]), (2.5, tuple(p["side"])[1] + 1.5, 1.6), .5, (1., .66, .40), 620)
    [area("top", (0, y, 5.0 if y < -14 else 5.2), (0, y, 0), 2.2, (.62, .80, 1.), 130 * p.get("lamp", 1.)) for y in (-34, -23, -14, -7, 0, 6)]; sunny(p, t)
    if hd is not None: p3.beauty_(C, hd, p, W=.42, key=(1., .90, .80))
