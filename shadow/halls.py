"""Inside Area 51: the white hall, the corridor, the steel doors, the dark room. Everything our own, no real badges or flags."""
from stage import *; from stage import _m
def join(objs, name, bev=0.):   # many small parts become one shape that can be copied
    bpy.context.view_layer.update(); bm = bmesh.new(); mats = []; old = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); idx = []
        for m in me.materials:
            if m not in mats: mats.append(m)
            idx.append(mats.index(m))
        for p in me.polygons: p.material_index = idx[p.material_index] if idx else 0
        bm.from_mesh(me); old.append(me)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free(); [out.materials.append(m) for m in mats]; bpy.data.batch_remove(old + list(objs)); return out   # all at once: one by one is very slow in a big world
def kitbash(f, name):   # builds something with f() at the origin and returns it as one shape
    b = set(bpy.data.objects); f(); new = [o for o in bpy.data.objects if o not in b]
    for o in new:   # balls carry their paint on the object: put it on the shape, or it is lost when all becomes one
        if o.type == "MESH" and any(q.link == "OBJECT" for q in o.material_slots):
            L = [q.material for q in o.material_slots]; o.data = o.data.copy()
            for i, m in enumerate(L): o.material_slots[i].link = "DATA"; o.data.materials[i] = m
    return join(new, name)
SHAPES = {}
def shape(name, f):   # a thing that is built once and kept
    if name not in SHAPES: SHAPES[name] = kitbash(f, name); SHAPES[name].use_fake_user = True
    return SHAPES[name]
def ringcopies(me, n, r=0., skip=(), z=0., off=0.): return [copy(me, (r * math.sin(TAU * (i + off) / n), r * math.cos(TAU * (i + off) / n), z), -360 * (i + off) / n, name="wall") for i in range(n) if i not in skip]
def door_panel(w, h, big=True):   # a heavy steel door: ribs, bolts, wheel, warning edge and the sign with three points. Its front looks to -y, bottom middle at 0
    st = m_metal("#8a94a4", .26); dk = m_metal("#3a424f", .36); rd = plain_("#b3261d", .35, 0., .4); yl = plain_("#e3a51d", .4); bk = plain_("#15181e", .5)
    box_((-w / 2, 0, 0), (w / 2, .34, h), st, .04)
    for s in (-1, 1): box_((s * w / 2 - s * .02, -.10, .1), (s * (w / 2 - .34), .02, h - .1), dk, .03); [cyl((s * (w / 2 - .18), -.14, z), (s * (w / 2 - .18), -.08, z), .045, st, seg=12, bev=.01) for z in np.arange(.35, h - .2, .42)]
    for z in (h * .10, h * .90): box_((-w / 2 + .4, -.10, z - .16), (w / 2 - .4, .02, z + .16), dk, .03)
    for i in range(int(w / .22)): x = -w / 2 + .11 + i * .22; o = box_((x - .055, -.016, .02), (x + .055, -.002, .30), yl if i % 2 else bk, .002)
    board((0, -.012, h * .54), min(w, h) * .62, min(w, h) * .62, m_sign("#0f141c", 0., .5))
    for x in (-w * .40 + .1, w * .40 - .1): box_((x - .05, -.06, h * .22), (x + .05, .0, h * .84), st, .02)
def wallpart(R=20., n=24, H=9.):   # one of 24 pieces of the round wall. Inside looks to -y; it stands at y = 0
    w = 2 * R * math.tan(math.pi / n); wt = m_white("#aab3c0"); gy = m_white("#77818f", .36); dk = m_metal("#4a5464", .34); li = m_glow("#9fd0ff", 1.6); am = m_glow("#ffb155", 4.); bl = plain_("#0c1118", .12, 0., 1.)
    box_((-w / 2, .12, 0), (w / 2, .4, 5.2), gy, 0); box_((-w / 2, .12, 7.6), (w / 2, .4, H + 5), gy, 0); [box_((s * w / 2, .12, 5.2), (s * (w / 2 - .5), .4, 7.6), gy, 0) for s in (-1, 1)]; box_((-w / 2, -.10, 0), (w / 2, .14, .42), dk, .03); box_((-w / 2, -.04, .42), (w / 2, .14, .50), li, 0)
    for s in (-1, 1): box_((s * w / 2, -.34, .0), (s * (w / 2 - .34), .14, H), wt, .05); box_((s * (w / 2 - .34), -.24, .9), (s * (w / 2 - .39), -.12, H - .5), li, 0)
    for z0, z1 in ((.62, 2.5), (2.62, 4.5)):
        for x0, x1 in ((-w / 2 + .5, -.06), (.06, w / 2 - .5)): box_((x0, -.02, z0), (x1, .14, z1), wt, .05); [cyl((x, -.03, z), (x, 0, z), .022, dk, seg=8) for x in (x0 + .10, x1 - .10) for z in (z0 + .10, z1 - .10)]
    for j in range(7): box_((-w / 2 + .62, -.045, .80 + j * .10), (-.6, .0, .84 + j * .10), dk, .004)
    box_((.35, -.05, 1.25), (1.35, .0, 1.95), bl, .02); [box_((.42 + i * .30, -.056, 1.34), (.62 + i * .30, -.05, 1.38 + .13 * ((i * 7) % 4)), am if i % 2 else li, 0) for i in range(3)]
    box_((-w / 2, -1.55, 4.68), (w / 2, .14, 4.92), wt, .04); box_((-w / 2, -1.52, 4.62), (w / 2, -1.38, 4.68), li, 0); [cyl((x, -1.42, 4.92), (x, -1.42, 5.95), .022, dk, seg=10) for x in np.linspace(-w / 2 + .1, w / 2 - .1, 7)]; [cyl((-w / 2, -1.42, z), (w / 2, -1.42, z), .026 if z > 5.8 else .014, dk, seg=10) for z in (5.25, 5.6, 5.95)]
    [box_((x - .04, -.03, 5.2), (x + .04, .12, 7.6), dk, .01) for x in (-w / 6, w / 6)]; box_((-w / 2 + .5, -.03, 6.4), (w / 2 - .5, .12, 6.47), dk, .01)
    for z, r in ((8.05, .11), (8.35, .07), (8.55, .05)): cyl((-w / 2, -.12, z), (w / 2, -.12, z), r, dk if r < .1 else wt, seg=16)
    for x in (-w / 4, w / 4): box_((x - .06, -.26, 7.9), (x + .06, .1, 8.7), dk, .01)
def dome(R=20., n=24, H=9., top=15.5, hole=4.2):   # ribs and panels up to the great lamp
    wt = m_white("#9aa4b2"); gy = m_white("#77818f", .4); dk = m_metal("#4a5464", .34); li = m_glow("#9fd0ff", 1.3); C = [(R + .1, H - .2), (R - 1.2, H + 2.6), (R - 4.8, H + 4.6), (R - 9.6, H + 5.9), (hole, top)]; w = lambda r: r * math.tan(math.pi / n)
    for (r0, z0), (r1, z1) in zip(C, C[1:]):
        P = [(-w(r0) + .1, r0, z0), (w(r0) - .1, r0, z0), (w(r1) - .1 * r1 / R, r1, z1), (-w(r1) + .1 * r1 / R, r1, z1)]; o = mesh("p", P, F=[(3, 2, 1, 0)], mat=wt, smooth=False); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .12; m = o.modifiers.new("b", "BEVEL"); m.width = .04; m.segments = 2
        for s in (-1,): cyl((s * w(r0), r0 - .1, z0 - .1), (s * w(r1), r1 - .1, z1 - .1), .15, gy, .10, 12); cyl((s * w(r0), r0 - .30, z0 - .22), (s * w(r1), r1 - .30, z1 - .22), .035, li, .025, 8)
        cyl((-w(r1), r1 - .12, z1 - .08), (w(r1), r1 - .12, z1 - .08), .10, dk, seg=10)
def greatlamp(on=1., z=13.6, r=3.4):   # the cold lamp straight above him
    dk = m_metal("#39424f", .34); wt = m_white(); b = set(bpy.data.objects); spin((0, 0, z), [(r + .75, 0), (r + .8, .25), (r + .5, .75), (r * .5, 1.3), (.6, 1.7), (.6, 3.)], dk, 96); spin((0, 0, z - .04), [(r + .62, 0), (r + .8, 0), (r + .8, .16), (r + .62, .16)], wt, 96)
    o = mesh("lampface", [(r * 1.15 * math.cos(a), r * 1.15 * math.sin(a), z + .10) for a in np.linspace(0, TAU, 96, endpoint=False)], F=[list(range(96))], mat=m_glow("#e8f2ff", 9. * on + .02), smooth=False); [cyl((-r * 1.1, y, z + .02), (r * 1.1, y, z + .02), .03, dk, seg=6) for y in np.arange(-r, r + .1, .68)]; [cyl((x, -r * 1.1, z + .02), (x, r * 1.1, z + .02), .03, dk, seg=6) for x in np.arange(-r, r + .1, .68)]
    [cyl((r * .8 * math.cos(a), r * .8 * math.sin(a), z + .6), (r * 1.2 * math.cos(a), r * 1.2 * math.sin(a), z + 5), .05, dk, seg=8) for a in np.arange(0, TAU, TAU / 8)]; return [o for o in bpy.data.objects if o not in b]
def podium():   # the low round place where he wakes up
    wt = m_white("#7f8996", .2); dk = m_metal("#39424f", .3); li = m_glow("#bfe0ff", 5.); spin((0, 0, 0), [(2.6, 0), (2.6, .10), (2.5, .12), (2.5, .16), (2.42, .17), (0, .17)], wt, 128); spin((0, 0, 0), [(2.66, .03), (2.70, .05), (2.66, .07)], li, 128); board((0, 0, .176), 2.6, 2.6, m_sign("#141b26", 0., .25), (1, 0, 0), (0, 1, 0)); [cyl((2.05 * math.cos(a), 2.05 * math.sin(a), .16), (2.05 * math.cos(a), 2.05 * math.sin(a), .20), .09, dk, seg=20, bev=.01) for a in np.arange(0, TAU, TAU / 6)]
def hall(broken=False):
    R = 20.; mesh("floor", [(R * 1.1 * math.cos(a), R * 1.1 * math.sin(a), 0) for a in np.linspace(0, TAU, 96, endpoint=False)], F=[list(range(96))], mat=m_floor(), smooth=False)
    ringcopies(kitbash(wallpart, "wallpart"), 24, R); ringcopies(kitbash(dome, "domepart"), 24, 0.); podium()
    for i in (3, 9, 15, 21): a = TAU * i / 24; me = shape("doorbig", lambda: door_panel(4.3, 4.4)); copy(me, ((R - .42) * math.sin(a), (R - .42) * math.cos(a), 0), -math.degrees(a), name="wall")
    import hall2, os; os.environ.get("HIC_PLAIN") or hall2.fill()   # HIC_PLAIN=1: the empty red wall of the cover
def halllight(p, t):   # changes from picture to picture
    on = p.get("lamp", 1.); import hall2; hall2.power(.50 + .75 * min(1., on)); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; n = N("", w); n.end(n("Background", Color=(.62, .74, 1, 1), Strength=.02 + .02 * on)); greatlamp(on)
    if on > .02:
        area("great", (0, 0, 13.5), (0, 0, 0), 5.0, (.84, .92, 1.), 2100 * on, spread=math.radians(62)); p.get("noshaft") or shaft((0, 0, 13.6), 3.6, 5.2, 13.4, (.72, .85, 1.), .17 * on)
        for a in np.arange(0, TAU, TAU / 6): area("rim", (15 * math.cos(a), 15 * math.sin(a), 8.6), (0, 0, 0), 3., (.40, .62, 1.), 70 * on)
    if p.get("wash"): [area("wash", (sx * 9, 6.5, .6), (sx * 2.5, 18, 8), 3., tuple(p.get("washc", (1., .16, .05))), 5200 * p["wash"], spread=math.radians(120)) for sx in (-1, 1)]   # the cover: the wall glows behind the shadow
    s = p.get("side", 0.)
    if s: area("side", (6.5, -12.5, 3.4), (0, 2, 1.2), 1.2, (1., .46, .20), 640 * s, spread=math.radians(80)); area("side2", (-9., -9, 7), (0, 0, 0), 3., (.35, .52, 1.), 620 * s)
RNG = np.random.default_rng(51); RING = []
for r_, m_ in ((4.9, 10), (6.7, 15), (8.5, 20), (10.4, 25), (12.4, 30)):   # a hundred places in five half circles in front of him
    for i in range(m_): a = math.radians(-68 + 136 * (i + .5) / m_); RING.append((r_ * math.sin(a), -r_ * math.cos(a), math.degrees(a)))
def guards(p, t):   # how: kneel | run. look: 0 heads down .. 1 all look past him
    how = p.get("guards")
    if not how: return
    ids = ("guard", "guard2"); RING = [q for q in globals()["RING"] if not (p.get("gap") and abs(q[0]) < p["gap"] and q[1] < -2.5)]
    if how == "kneel":
        up = p.get("look", 0.); K = [[press(i, "kneel", k)[0] for k in ((0.,) if up <= 0 else (0., .22, .45))] for i in ids]
        for j, (x, y, a) in enumerate(RING): k = 0 if up <= 0 else int(min(2, max(0, (up * 1.6 - .6 * ((j * 37) % 100) / 100) * 2.2))); copy(K[j % 2][k], (x, y, 0), 180 + a + 4 * math.sin(j * 2.3), 1. + .03 * math.sin(j * 5.1))
    if how == "run":
        K = [[press(i, "run", k / 8)[0] for k in range(8)] for i in ids]; T0 = p.get("run0", 0.); d = t - T0
        for j, (x, y, a) in enumerate(RING):
            u = max(0., d - .5 * ((j * 53) % 100) / 100); a2 = math.radians(a) + (.30 if j % 2 else -.30); q = u * 5.6; X, Y = x + q * math.sin(a2), y - q * math.cos(a2)
            if math.hypot(X, Y) > 18.8: continue
            copy(K[j % 2][int((u * 1.7 + j * .13) * 8) % 8] if u > 0 else press(ids[j % 2], "kneel", .45)[0], (X, Y, 0), math.degrees(a2) if u > 0 else 180 + a)

def falling(p, t):   # one steel wall after another falls down between him and the way out. doors: list of [y, time]
    me = shape("doorwide", lambda: door_panel(7.6, 5.4))
    for y, t0 in p.get("doors", []):
        d = t - t0; z = 9. if d < 0 else max(0., 9. - 34. * d * d) if d < .515 else .10 * math.exp(-(d - .515) * 9) * abs(math.sin((d - .515) * 22))
        copy(me, (0, y, z), 0, name="fall")
        if 0 < d - .515 < 1.2: dusty((0, y - .3, .05), d - .515, 7.4)
def dusty(at, a, w, n=26, col=(.62, .68, .78)):   # dust that is blown out under a door
    rg = np.random.default_rng(int(abs(at[1]) * 10)); L = []
    for i in range(n): v = rg.uniform(.6, 2.6); x = rg.uniform(-w / 2, w / 2); q = 1 - math.exp(-a * 2.4); s = .25 + .9 * q; L.append((Vector((at[0] + x, at[1] - v * q, at[2] + .10 + .35 * q * rg.random())), Vector((s, 0, 0)), Vector((0, 0, s * .6)), tuple(c * max(0, 1 - a / 1.2) for c in col)))
    cards("dust", blob(1.6), L, .10)
def lampsparks(p, t):   # the lamp breaks: glass and sparks rain down
    d = t - p["break"]
    if not 0 <= d < 2.6: return
    rg = np.random.default_rng(8); P = []; T = []; m = m_glow("#ffd9a0", 14.); gl = plain_("#dfefff", .05, 0., 1.)
    for i in range(170):
        x, y = rg.uniform(-3.2, 3.2, 2); vz = rg.uniform(-3, 2); vx, vy = rg.normal(0, 1.6, 2); z = 13.4 + vz * d - 4.9 * d * d
        if z < .05: continue
        q = Vector((x + vx * d, y + vy * d, z)); v = Vector((vx, vy, vz - 9.8 * d)) * .022
        if i % 3: cyl(q, q + v, .010, m, .003, 5).visible_shadow = False
        else: o = ball("glass", q, .05, gl, 6); o.scale = (1., .4, .12); o.rotation_euler = tuple(rg.uniform(0, 6, 3) + d * 5)
# ---- the way out: a long corridor
def bay(w=5.4, h=4.3, L=4., red=False, win=(0, 0)):   # one piece of the corridor, 4 metres long, along y. win: which wall (left, right) has a long window
    wt = m_white("#aab3c0"); gy = m_white("#6f7a89", .36); dk = m_metal("#3d4755", .34); li = m_glow("#9fd0ff" if not red else "#ff5a3c", 1.5); bl = plain_("#0c1118", .12, 0., 1.); yl = plain_("#e3a51d", .45); cu = m_metal("#b87848", .3)
    box_((-w / 2 - .3, 0, -.2), (w / 2 + .3, L, 0), m_floor3(), 0); box_((-.85, 0, 0), (.85, L, .012), dk, 0); [box_((-.80, y, .010), (.80, y + .05, .022), gy, .004) for y in np.arange(.06, L, .16)]
    for s in (-1, 1):
        op = win[s > 0]
        if op:   # a long window: frame, two thin posts, glass edge with light
            for y0, y1, z0, z1 in ((0, .42, 0, h), (3.86, L, 0, h), (.42, 3.86, 0, .72), (.42, 3.86, 3.02, h)): box_((s * w / 2, y0, z0), (s * (w / 2 + .3), y1, z1), gy, 0)
            for y0, y1, z0, z1 in ((.42, 3.86, .42, .74), (.42, 3.86, 2.98, 3.12), (.42, .54, .74, 2.98), (3.74, 3.86, .74, 2.98)): box_((s * (w / 2 - .07), y0, z0), (s * (w / 2 + .02), y1, z1), wt, .03)
            [box_((s * (w / 2 - .02), y - .03, .74), (s * (w / 2 + .10), y + .03, 2.98), dk, .008) for y in (1.62, 2.72)]; box_((s * (w / 2 + .02), .54, .74), (s * (w / 2 + .05), 3.74, .78), li, 0); [box_((s * (w / 2 - .085), .60 + j * .12, .50), (s * (w / 2 - .06), .66 + j * .12, .64), yl if j % 2 else dk, 0) for j in range(26)]
        else: box_((s * w / 2, 0, 0), (s * (w / 2 + .3), L, h), gy, 0)
        box_((s * (w / 2 - .14), .0, 0), (s * (w / 2 + .1), L, .30), dk, .03); box_((s * (w / 2 - .10), 0, .32), (s * (w / 2), L, .37), li, 0)
        for y0 in () if op else (.42, 2.26):
            for z0, z1 in ((.48, 1.75), (1.85, 3.05)): box_((s * (w / 2 - .07), y0, z0), (s * w / 2, y0 + 1.70, z1), wt, .04); [cyl((s * (w / 2 - .085), y, z), (s * (w / 2 - .05), y, z), .02, dk, seg=8) for y in (y0 + .1, y0 + 1.6) for z in (z0 + .1, z1 - .1)]
        for z, r, m in ((3.25, .09, wt), (3.47, .06, cu), (3.63, .045, dk), (3.76, .035, cu)): cyl((s * (w / 2 - .16), 0, z), (s * (w / 2 - .16), L, z), r, m, seg=14)
        box_((s * (w / 2 - .32), -.16, 0), (s * (w / 2 + .1), .20, h), dk, .05); box_((s * (w / 2 - .34), -.06, .6), (s * (w / 2 - .31), .10, 3.6), li, 0); [box_((s * (w / 2 - .335), -.17 , z), (s * (w / 2 - .05), -.155, z + .09), yl if j % 2 else dk, 0) for j, z in enumerate(np.arange(.25, 1.2, .1))]
    box_((-w / 2 - .3, 0, h), (w / 2 + .3, L, h + .2), gy, 0); box_((-w / 2 - .1, -.16, h - .34), (w / 2 + .1, .20, h), dk, .05); [box_((x, .3, h - .12), (x + 1.1, L - .1, h - .04), wt, .03) for x in (-1.25, .15)]; cyl((0, 0, h - .22), (0, L, h - .22), .10, dk, seg=14); [cyl((x, 0, h - .20), (x, L, h - .20), .03, cu, seg=8) for x in (-.24, .24, .33)]
    if win[0]: return
    b = -w / 2 + .06; box_((b - .02, .9, 1.95), (b + .05, 1.7, 2.75), bl, .02); [box_((b + .05, 1.0 + i * .15, 2.05), (b + .056, 1.10 + i * .15, 2.12 + .10 * ((i * 5) % 4 + 1)), li, 0) for i in range(4)]
def m_floor3():
    def f(): n = N("floor3"); p = n.pos(); a = n("TexNoise", Vector=p, Scale=1.6, Detail=9., Roughness=.66).outputs[0]; return n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(a, .35, .7), lin("#5d6877"), lin("#39424f")), Roughness=n.rng(a, .3, .75, .07, .34), Coat_Weight=.5, Coat_Roughness=.05))
    return once("floor3", f)
def corridor(n0=-6, n1=6, w=5.4, h=4.3, red=False, doors=(), shut=(), milk=False):   # doors: [side, y] steel doors in the wall. shut: places without a window. milk: the right windows are milky glass, so that his shadow is easy to see on them
    import cells   # every second piece has windows: behind them is what they keep here
    for i in range(n0, n1):
        cut = [i % 2 == 1 and not any(sd == s and 4 * i - 1.1 < y < 4 * i + 5.1 for sd, y in (*doors, *shut)) for s in (-1, 1)]; k = tuple(map(int, cut)); copy(shape(f"bay{w}{h}{red}{k}", lambda: bay(w, h, 4., red, k)), (0, i * 4., 0), name="bay")
        for s, c in zip((-1, 1), cut): c and cells.put(s, w, i * 4., (i // 2) * 2 + (s > 0), milk and s > 0)
    if doors: dm = kitbash(lambda: door_panel(3.0, 3.2), "sidedoor"); [copy(dm, (s * (w / 2 - .30), y, 0), 90 if s < 0 else -90, name="sidedoor") for s, y in doors]
def lampover(y=0., z=3.3, on=1., W=260):   # one lamp straight above the way
    dk = m_metal("#39424f", .34); cyl((0, y, z + .28), (0, y, 4.3), .025, dk, seg=8); spin((0, y, z), [(.50, 0), (.52, .02), (.30, .20), (.10, .30), (0, .31)], dk, 48); o = mesh("lampdisc", [(.46 * math.cos(a), y + .46 * math.sin(a), z + .03) for a in np.linspace(0, TAU, 48, endpoint=False)], F=[list(range(48))], mat=m_glow("#fff0d2", 14. * on + .01), smooth=False)
    if on > .02: area("over", (0, y, z), (0, y, 0), .9, (1, .93, .80), W * on, spread=math.radians(95)); shaft((0, y, z), .46, 1.75, z - .02, (1., .90, .72), .42 * on)
def sirens(t, ys, w=5.4, k=1.):   # red lamps that turn slowly: well under three flashes a second
    for i, y in enumerate(ys): a = t * 3.6 + i * 1.3; s = 1 if i % 2 else -1; x = s * (w / 2 - .28); ball("siren", (x, y, 3.15), .09, m_glow("#ff2a18", 9.), 16); area("sirenl", (x, y, 3.15), (x - s * 2.5, y + 3 * math.cos(a), 1.0 + 1.2 * math.sin(a)), .25, (1., .16, .08), 240 * k * (.55 + .45 * math.sin(a)), spread=math.radians(110))

def roundend(y, r=2.3):   # the corridor ends at a great round door
    me = shape("vault", lambda: vaultdoor(r)); copy(me, (0, y, 0), name="vault")
def vaultdoor(r):
    dk = m_metal("#39424f", .36); st = m_metal("#7d8797", .26); li = m_glow("#ff7a3c", 2.4); box_((-4.6, .12, -.3), (4.6, .5, 5.8), dk, 0); c = Vector((0, 0, r + .35)); Q = Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, "X")
    for prof, m in (([(r + .5, -.1), (r + .5, .25), (r + .1, .32), (r + .02, .10)], dk), ([(r, .0), (r, .14), (r - .2, .34), (r * .62, .42), (r * .58, .30), (0, .30)], st), ([(r + .06, .12), (r + .09, .20), (r + .02, .16)], li)): o = spin((0, 0, 0), prof, m, 96); o.matrix_world = Q
    for a in np.arange(0, TAU, TAU / 8): o = cyl((r * .60, 0, .36), (r * .97, 0, .30), .10, dk, .07, 12); o.matrix_world = Q @ Matrix.Rotation(a, 4, "Z") @ o.matrix_world
    b = board((0, 0, 0), r * 1.0, r * 1.0, m_sign("#0c1118", 0., .4), (1, 0, 0), (0, 0, 1)); b.location = (0, -.47, r + .35)
