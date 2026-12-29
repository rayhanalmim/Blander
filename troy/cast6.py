"""Who plays in film 5: grown-up faces with a character. No real person is copied."""
from wear6 import *
HARD = {"chin-bones-incr": .35, "l-cheek-bones-incr": .45, "r-cheek-bones-incr": .45, "l-cheek-volume-decr": .35, "r-cheek-volume-decr": .35}
who("general", {**HARD, "chin-width-incr": .55, "chin-prominent-incr": .35, "chin-jaw-drop-incr": .25, "nose-hump-incr": .45, "nose-scale-vert-incr": .25, "nose-width1-incr": .3, "head-square": .45, "neck-scale-horiz-incr": .5, "forehead-trans-forward": .25, "mouth-scale-horiz-incr": .15, **lr("eye-bag-incr", .35)}, gender=1, age=.70, muscle=.86, weight=.55, height=.48, skin="middleage_caucasian_male", light=.80)
who("king", {"head-oval": .3, "nose-scale-vert-incr": .35, "nose-scale-depth-incr": .25, "nose-hump-incr": .25, "nose-point-down": .3, "neck-double-incr": .25, "head-fat-incr": .30, "chin-width-incr": .2, **lr("eye-bag-incr", .5), "forehead-scale-vert-incr": .25}, gender=1, age=.86, muscle=.45, weight=.72, height=.58, skin="old_caucasian_male", light=.95)
who("medusa", {"head-oval": .45, "l-cheek-bones-incr": .55, "r-cheek-bones-incr": .55, "l-cheek-volume-decr": .2, "r-cheek-volume-decr": .2, "chin-triangle": .3, "nose-scale-vert-incr": .1, "nose-greek-incr": .45, "nose-scale-horiz-decr": .35, "nose-point-width-decr": .3, "mouth-upperlip-volume-incr": .45, "mouth-lowerlip-volume-incr": .45, "mouth-cupidsbow-incr": .4, "neck-scale-vert-incr": .3, "neck-scale-horiz-decr": .3, **lr("eye-corner1-up", .5), **lr("eye-corner2-down", .15)}, gender=0, age=.56, muscle=.5, weight=.40, height=.58, eye=.42, eyes=.12, skin="young_caucasian_female", light=.9)
who("cass", {"head-oval": .3, "l-cheek-bones-incr": .35, "r-cheek-bones-incr": .35, "l-cheek-volume-decr": .45, "r-cheek-volume-decr": .45, "chin-triangle": .2, "nose-scale-horiz-decr": .2, "nose-scale-vert-incr": .1, "neck-scale-horiz-decr": .3, **lr("eye-bag-incr", .6), "mouth-angles-down": .2}, gender=0, age=.50, muscle=.45, weight=.34, height=.50, eye=.30, eyes=.09, skin="young_caucasian_female2", light=.95)
def st_short(L=1.0, fall=.35, curl=.0, turns=1., back=1.):
    def f(G, N_, rg): n = len(G); D = N_ * .45 + np.array([0, .9 * back, .15]) + np.stack([np.sign(G[:, 0]) * .25, 0 * G[:, 0], 0 * G[:, 0]], 1) + rg.normal(0, .18, (n, 3)); return D, L * rg.uniform(.75, 1.2, n), np.full(n, fall), np.full(n, curl), turns * rg.uniform(.8, 1.2, n), np.full(n, .10 + .16 * L)
    return f
def st_beard(L=1.6, curl=.08, turns=2., mz=-1.55, lift=.30, side=.55):
    def f(G, N_, rg):
        n = len(G); x, z = np.abs(G[:, 0]), G[:, 2]; must = (z > mz + .12) & (x < 1.0); D = N_ * .55 + np.array([0, -.10, -1.]) + np.stack([-G[:, 0] * .10, 0 * x, 0 * x], 1); D[must] = N_[must] * .30 + np.stack([np.sign(G[must, 0]) * 1.1, 0 * x[must], -.62 + 0 * x[must]], 1); l = L * (1 - side * np.clip((z - mz + .5) / 1.8, 0, 1)) * np.clip(1.15 - .22 * x, .5, 1.2); l[must] = .85 + .25 * x[must]; return D + rg.normal(0, .12, (n, 3)), l * rg.uniform(.8, 1.15, n), np.full(n, .35), np.full(n, curl), turns * rg.uniform(.8, 1.2, n), np.where(must, .12, lift * np.clip(.35 + (mz - z) * .6, .3, 1))
    return f
def st_long(L=9., curl=.16, turns=3., part=0., lift=.30, vol=1.):
    def f(G, N_, rg): n = len(G); sx = np.sign(G[:, 0] - part); top = np.clip((G[:, 2] - 1.0) / 2., 0, 1); fr = np.clip((1.2 - G[:, 1]) / 1.6, 0, 1); tg = np.stack([sx * (.25 + 1.1 * top), .55 - .15 * top, -.9 + .75 * top], 1); tg -= N_ * (tg * N_).sum(1)[:, None]; D = N_ * .30 * vol * (1 + .5 * top[:, None]) + tg + rg.normal(0, .08, (n, 3)); return D, L * rg.uniform(.82, 1.1, n), np.full(n, 2.6), np.full(n, curl), turns * rg.uniform(.75, 1.25, n), lift * rg.uniform(.5, 1.3, n) * vol
    return f
LOOK = {
    "general": dict(skin=dict(tint=(.92, .80, .72), creases=1.3, rough=.50), eye=("#1c0f07", "#6b4320"), hair=("#0d0a09", "#3a332e", "#8a857e"), line=dict(hi=2.45), short=(.62, .3, .05, 1.), beard=dict(L=.72, curl=.05, turns=1.5, lift=.20), brow=dict(thick=.12, L=.36, z=.50, n=480, tilt=.26)),
    "king": dict(skin=dict(tint=(1., .93, .88), creases=1.3, rough=.45), eye=("#1c2633", "#7f98a8"), hair=("#8f8880", "#ded8cd"), line=dict(hi=2.75), long=dict(L=5.4, curl=.20, turns=3.2, lift=.30), beard=dict(L=3.8, curl=.24, turns=3.4, lift=.55), brow=dict(thick=.14, L=.52, z=.64, n=520)),
    "medusa": dict(skin=dict(tint=(.74, .92, .72), sat=.80, lids=.3, creases=.5, rough=.40, scales=("#24483a", "#6f9474"), flush=.5), eye=("#04331c", "#38e08a", .35, True), hair=("#07110f", "#1c3a33"), line=dict(hi=2.45, side=.5), long=dict(L=9.5, curl=.26, turns=3.4, lift=.42, vol=1.2), brow=dict(thick=.065, L=.26, z=.68, tilt=.22, arch=.20, out=1.80, n=520, r=.008)),
    "cass": dict(skin=dict(tint=(.98, .94, .92), sat=.85, creases=.6, rough=.44, lids=.35), eye=("#22303a", "#9fb6c2"), hair=("#0a0708", "#2e1d18"), line=dict(hi=2.35, side=.4), long=dict(L=10., curl=.13, turns=2.4, lift=.24, part=.35), brow=dict(thick=.075, L=.28, z=.66, arch=.14, n=480, r=.008))}
def make(id, face=None):
    P = pp.get(id) if id not in pp.ALL else pp.ALL[id]; pp.show(P, True); hide = ("short02", "eyebrow") + (("eyelash",) if pp.CAST[id]["gender"] else ())
    for o in P["all"]:
        if any(h in o.name for h in hide): o.hide_render = True; o.scale = (0, 0, 0)
    if "stands" not in P:   # hair is grown once, on the calm face
        pp.rest(P); bpy.context.view_layer.update(); L = LOOK[id]; X, T = evald(P["body"]); M = headframe(P); q = tohead(X, M); near = (np.abs(q) < 9).all(1); T = T[near[T].all(1)]; J = LOOK[id].get("mz", -1.95); P["mz"] = J; P["stands"] = {}; print("mouth", J)
        if "short" in L: a = L["short"]; P["stands"]["hair"] = keptS(f"h{id}{L}6", lambda: grow(q, T, scalp(q, **L["line"]), st_short(*a), 42000, 1200, 9))
        if "long" in L: P["stands"]["hair"] = keptS(f"h{id}{L}6", lambda: grow(q, T, scalp(q, **L["line"]), st_long(**L["long"]), 60000, 900, 30, clump=.72, wild=.08, guard=faceguard(L["long"].get("part", 0.))))
        if "beard" in L: P["stands"]["beard"] = keptS(f"b{id}{L}{J}6", lambda: grow(q, T, beardmask(q, J), st_beard(mz=J, **L["beard"]), 40000, 1300, 12 if L["beard"]["L"] < 2 else 22, 5, clump=.6))
    pp.mood(P, face or {})
    if "eye" not in P: L = LOOK[id]; skin5(P, **L["skin"]); eyes5(P, *L["eye"]); scalemask(P, id == "medusa")
    return P
def scalemask(P, sc=True):   # where Medusa has scales
    X, _ = evald(P["body"]); M = headframe(P); b = P["body"]; k = b.data.shape_keys; n = len(b.data.vertices); q = np.empty(n * 3, np.float32); b.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); q = tohead(q @ np.array(b.matrix_world)[:3, :3].T + np.array(b.matrix_world)[:3, 3], M); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; w = np.maximum.reduce([np.clip((x - 1.55) / .7, 0, 1) * np.clip((z + .9) / .6, 0, 1), np.clip((z - 1.55) / .8, 0, 1) * .9, np.clip((-2.9 - z) / 1.0, 0, 1) * np.clip((x - .3) / 1.2, 0, 1) * np.clip((z + 9.) / 2., 0, 1), np.clip((x - 3.6) / 2, 0, 1) * (z < -4) * .95]); w = np.maximum(w, np.maximum(np.clip((z - 2.15) / .5, 0, 1), np.clip((y - 1.9) / .5, 0, 1) * np.clip((z + 1.2) / .6, 0, 1)) * 1.1); w *= 1 - np.clip((1. - np.hypot(x - 1.0, z)) / .3, 0, 1); a = b.data.color_attributes.new("scale", "FLOAT_COLOR", "POINT"); c = np.ones((n, 4), np.float32); c[:, 0] = w * sc; c[:, 1] = np.exp(-((x - 1.) / .62) ** 2 - ((z - .12) / .42) ** 2) * (y < 1.6); c[:, 2] = 0; a.data.foreach_set("color", c.ravel())
def mouthz(P, M):   # the line between the lips
    X, T = evald(P["body"]); q = tohead(X, M); s = q[(np.abs(q[:, 0]) < .12) & (q[:, 2] < -.9) & (q[:, 2] > -2.9) & (q[:, 1] < 1.2)]; b = np.linspace(-2.7, -1.0, 60); y = np.array([s[np.abs(s[:, 2] - z) < .10, 1].min() if (np.abs(s[:, 2] - z) < .10).any() else 9 for z in b]); lo = [(y[i], b[i]) for i in range(3, 57) if y[i] > y[i - 3] + .004 and y[i] > y[i + 3] + .004 and -2.3 < b[i] < -1.35]; return round(max(lo)[1], 2) if lo else -1.75
HK = [1]   # how light the hair of the next person is: 1 near, 2 half as many hairs, 4 far away (always the same inside one shot)
def thin(S):   # fewer and thicker hairs for people who are small in the picture: much less memory, the same look
    k = HK[0]
    if k == 1 or not len(S): return S, 1.
    m = S.shape[1]; return S[::k][:, np.unique(np.linspace(0, m - 1, max(6, m // k)).round().astype(int))], k ** .7
def grown(P, cut=None, look=(0., 0.), hair=True):   # hair, beard, brows and the look of the eyes, on the head as it is now
    L = LOOK[P["id"]]; M = headframe(P); c = L["hair"]; m = m_strand(c[0], c[1]); X, T = evald(P["body"]); q = tohead(X, M); near = (np.abs(q) < 5).all(1); T = T[near[T].all(1)]; gaze(P, look, M)
    if hair and "hair" in P["stands"]:
        S = P["stands"]["hair"]
        if cut is not None: S = S[S[:, :, 2].max(1) < cut]
        S, w = thin(S); len(S) and lay_hair(P, S, m, .0075 * w, "hair6", M)
    if "beard" in P["stands"]: S, w = thin(P["stands"]["beard"]); lay_hair(P, S, m, .0085 * w, "beard6", M)
    brows(q, T, m, M, **L["brow"]); return M
SKIRTN = {}
def facewords(face, id, t):   # short words for the face, and everybody blinks like we do (toon/life.py)
    f = dict(face or {}); c = f.pop("eyes_closed", 0); d = f.pop("mouth_corner_depressor", 0); n = life.num(id)
    if d: f["mouth_depression"] = d
    if t != .3: c = max(c, 1 - life.lid(t, n))   # .3: a person of the crowd, made once: his eyes stay open
    if c > .02: f["eye_left_closure"] = f["eye_right_closure"] = c
    e, o = life.eyes(t, n), f.get("mouth_open", 0); w = .10 * max(0, math.sin(t * .9 + n)) + .16 * max(0, e[1]) + .30 * o   # the brows live too, and go up on a strong word
    for q in ("left", "right"): f[f"eyebrows_{q}_up"] = min(1.1, f.get(f"eyebrows_{q}_up", 0) + w * (1 if q == "left" else .8))
    return f
def living(pose, look, id, t, talk=0.):   # small movements of the head, the chest and the eyes, on top of what the shot asks for
    n = life.num(id); h, e = life.head(t, n), life.eyes(t, n); p = dict(pose or {}); p["turn"] = p.get("turn", 0.) + 4.5 * h[0]; p["nod"] = p.get("nod", 0.) - 2.2 * h[1] + .8 * math.sin(t * 1.3 + n); p["tilt"] = p.get("tilt", 0.) + 1.2 * math.sin(t * .8 + n * 2); p["side"] = p.get("side", 0.) + .7 * math.sin(t * .7 + n); p["breath"] = p.get("breath", 0.) + .8 * math.sin(t * 1.9 + n)
    for a, c in (("hl", 1.), ("hr", 2.3)):   # the hands: they breathe with him, and a free hand beats with the words
        h = p.get(a)
        if isinstance(h, dict) and "at" in h: x, y, z = h["at"]; f = 1. if abs(x) > .24 else .25; p[a] = {**h, "at": (x + .008 * math.sin(t * 1.2 + n + c), y + .006 * math.sin(t * .9 + c) - .030 * f * talk, z + .009 * math.sin(t * 1.7 + n + c) + f * (.045 * talk + .022 * math.sin(t * 3.1 + c) * min(1., 3 * talk)))}
    return p, (look[0] + 9 * e[0], look[1] + 6 * e[1])
def fig6(id, M=Matrix.Identity(4), pose=None, face=None, t=0., look=(0., 0.), **more):   # one person, dressed, in one moment
    pose, look = living(pose, look, id, t, (face or {}).get("mouth_open", 0.)); P = make(id, facewords(face, id, t)); P["id"] = id; P["rig"].matrix_world = Matrix.Identity(4); b = Person(); b.pose = pose or {}; b.t = t; b.M = Matrix.Identity(4); b.J = pose6(P, b.pose); b.P = P; b.w = {**WEAR[id], **more}; b.arm = b.J["arm"]; b.H_ = {1: b.J["HL"], -1: b.J["HR"]}; r = P["rig"].data.bones; b.zneck = r["neck01"].head_local.z; b.zsh = r["upperarm01.L"].head_local.z; b.zhip = r["upperleg01.L"].head_local.z; b.zbelt = b.zhip + .13 * b.zhip / .92; b.xsh = r["upperarm01.L"].head_local.x
    n0 = set(bpy.data.objects); "wear" in P or b.w["cut"](b, P); [setattr(o, "hide_render", False) for o in P["all"]]; bpy.context.view_layer.update(); b.bv = b.bvt = bvh(P["wear"]["under"] if "under" in P["wear"] else P["body"]); b.hd = grown(P, b.w.get("hairtop"), look, not b.w.get("nohair")); b.head6 = headspace(b, b.hd); b.w["wear"](b, b.w, t)
    new = [o for o in bpy.data.objects if o not in n0 and o not in P["all"] and o.parent is None]   # everything that was made for this moment goes to its place in the world
    P["rig"].matrix_world = M
    for o in new: o.matrix_world = M @ o.matrix_world
    gaze(P, look, M @ b.hd); bpy.context.view_layer.update(); return b
V3 = lambda *a: Vector(a)
def torsocut(b, low, arm=.0, neck=.030, tilt=.55): z = b.zneck; return [(V3(0, 0, low), V3(0, 0, -1)), (V3(0, -.02, z - neck), V3(0, -tilt, 1).normalized()), (V3(b.xsh + arm, 0, b.zsh), V3(1, 0, .25).normalized()), (V3(-b.xsh - arm, 0, b.zsh), V3(-1, 0, .25).normalized())]
def drape(b, n=26, a=.0050): return lambda c, N_: a * (math.sin(math.atan2(c.x, -c.y) * n + 3.2 * math.sin(c.z * 9 + c.x * 6) + 1.7 * math.sin(c.x * 23)) * (.45 + .55 * min(1, abs(c.z - b.zneck) * 5))) 
def under(b, P, col, low=-.06, arm=.09, neck=.02, off=.010, **k): return shell(P, "under", m_cloth5(col, **k), torsocut(b, b.zbelt + low, arm, neck), off, "helper-tights", lambda c: c.z > b.zbelt + low - .05, 1, 8, drape(b), .003)
def m_muscle(): return BR()
# ---- the general
def cut_arm(b, P, col="#efe3c8", bronze=None):
    under(b, P, col, -.05, .075, .012, .006); B_ = bronze or BR(); z = b.zneck
    shell(P, "cuirass", B_, [(V3(0, 0, b.zbelt - .010), V3(0, .28, -1).normalized()), (V3(0, -.02, z - .026), V3(0, -.62, 1).normalized()), (V3(b.xsh - .022, 0, b.zsh), V3(1, 0, .55).normalized()), (V3(-b.xsh + .022, 0, b.zsh), V3(-1, 0, .55).normalized())], .021, "helper-tights", lambda c: c.z > b.zbelt - .08, 2, 12, muscle(b), .005)
    r = P["rig"].data.bones
    for s, sd in (("L", 1), ("R", -1)):
        k, f = r[f"lowerleg01.{s}"].head_local.copy(), r[f"foot.{s}"].head_local.copy(); d = (k - f).normalized(); shell(P, "greave" + s, B_, [(k + d * .055, V3(0, .55, 1).normalized()), (f + d * .055, V3(0, 0, -1))], .010, "helper-tights", lambda c, sd=sd, k=k: c.x * sd > .02 and c.z < k.z + .14, 1, 6, None, .004)
        e, h = r[f"lowerarm01.{s}"].head_local.copy(), r[f"wrist.{s}"].head_local.copy(); d = (h - e).normalized(); shell(P, "bracer" + s, B_, [(e.lerp(h, .30), -d), (e.lerp(h, .90), d)], .007, "helper-tights", lambda c, sd=sd, e=e, h=h: c.x * sd > .30 and c.z < e.z + .05 and c.z > h.z - .06, 1, 5, None, .003)
def plates6(b, mat, mat2, n=4):   # shoulder plates, one over the other
    for sd in (1, -1):
        s, e, h = b.J["arm"][sd]; d = (e - s).normalized(); up = (b.J["spine01"].to_3x3() @ V3(sd * .75, 0, 1)).normalized(); up = (up - d * up.dot(d)); up = up.normalized() if up.length > .2 else V3(0, 0, 1); Y = up.cross(d).normalized(); up = d.cross(Y) * (1 if d.cross(Y).dot(up) > 0 else -1)
        for i in reversed(range(n)):
            c = s + d * (-.034 + .042 * i) + up * .004; ra = .083 - .006 * i; R_ = []
            for v in np.linspace(0, 1, 9): R_.append([tuple(c + d * (.068 * v - .012 * math.cos(a) * v) + (up * math.cos(a) + Y * math.sin(a)) * (ra * (.72 + .30 * math.sin(v * 1.9)) + .004 * (v > .9))) for a in np.linspace(-1.9, 1.9, 41)])
            loft(R_, mat if i % 2 == 0 else mat2, "plate", M=b.M, thick=.004); tube([Vector(p) for p in R_[-1]], .0042, mat2 if i % 2 == 0 else mat, 8, "platerim")
def sunpin(b, r=.030, z=-.105):   # a golden sun that lies on the breast plate
    T = b.J["spine01"]; bv = bvh(b.P["wear"]["cuirass"]); R = T.to_3x3(); on = lambda x, zz, up=.004: (lambda h: h + (R @ V3(0, -1, 0)) * up if h is not None else None)(bv.ray_cast(T @ V3(x, -.6, b.zneck + z + zz), R @ V3(0, 1, 0))[0])
    c = on(0, 0); e = ball("sun", (0, 0, 0), 1., GD(), 30); e.matrix_world = Matrix.Translation(c) @ R.to_4x4() @ Matrix.Diagonal((r, r * .40, r, 1)); tube([on(r * 1.22 * math.sin(a), r * 1.22 * math.cos(a), .003) for a in np.linspace(0, TAU, 50)], .0030, GD(), 8, "sunring")
    for i in range(16):
        a = TAU * i / 16; l = 2.25 if i % 2 == 0 else 1.75; L = [on(r * k * math.sin(a), r * k * math.cos(a), .003) for k in np.linspace(1.28, l, 6)]; all(p is not None for p in L) and tube(L, np.linspace(.0062, .0010, 6), GD(), 8, "ray", flat_=.6)
def lea6(): return once("lea6", lambda: plain_("#5a3218", .5))
def wear_arm(b, w, t):
    sandals(b, b.P, lea6(), 1, GD())
    W_ = b.P["wear"]; zb = b.zbelt; c = w.get("cloth", "#efe3c8"); blue = w.get("blue", "#1d3f7c"); b.bvt = bvh(W_["cuirass"]); skirt6(b, zb - .02, b.zhip - .40, m_cloth5(c, blue, 16, (.80, .95)), "skirt", flare=.05, off=.002, t=t, pleat=.010, n=24, k_hip=.008); strips6(b, zb + .004, .27, m_strip(blue), 18, 2, .022); belt6(b, zb + .012, .046, GD(), .016)
    for k in ("cuirass", "greaveL", "greaveR", "bracerL", "bracerR"): rim(b.P, W_[k], .0052 if k == "cuirass" else .0040, GD())
    plates6(b, BR(), GD()); [strips_arm(b, sd, blue) for sd in (1, -1)]; w.get("sun", 1) and sunpin(b); w.get("cape") and cape6(b, m_cloth5(w["cape"], "#e9b64c", 16, (.90, .975)), w.get("capeL", 1.18), .30, b.pose.get("wind", (0, .10)), t)
    if not w.get("nohelm"): H_ = helmet6(b, BR(), w.get("plume", "#2f6fd0"), w.get("ph", .70)); w.get("feather") and feather(H_, t, to=(.35, -.6, .5), at=(.55, -.55, 1.05), L=2.0)
def strips_arm(b, sd, col):   # short leather strips under the shoulder plates
    s, e, h = b.J["arm"][sd]; d = (e - s).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); m = m_strip(col); P_, F, U = [], [], []
    for i in range(13):
        a0 = TAU * i / 13; q = len(P_)
        for v in range(6):
            for j in range(4): a = a0 + (j / 3 - .5) * .42; r = .064 + .020 * (v / 5) ** .7; P_.append(tuple(s + d * (.085 + .115 * v / 5) + (X * math.cos(a) + Y * math.sin(a)) * r)); U.append((j / 3, v / 5))
        F += [(q + 4 * v + j, q + 4 * v + j + 1, q + 4 * v + 5 + j, q + 4 * v + 4 + j) for v in range(5) for j in range(3)]
    o = mesh("armstrip", P_, F=F, mat=m, uv=U, M=b.M, smooth=True); k = o.modifiers.new("s", "SOLIDIFY"); k.thickness = .004; k.offset = 1
# ---- long robes
def cut_robe(b, P): under(b, P, b.w["c"], -.08, .10, b.w.get("neck", .006), b.w.get("fat", .014))
def wear_robe(b, w, t):
    sandals(b, b.P, lea6(), 1, GD())
    m = m_cloth5(w["c"], w.get("trim", "#e2ac48"), w.get("reps", 22), w.get("band", (.90, .975)), stripes=w.get("stripes"), silk=w.get("silk", 0.)); zb = b.zbelt + w.get("zb", .0); wi = b.pose.get("wind", (0, 0)); skirt6(b, zb, w.get("hem", .035), m, "robe", flare=w.get("flare", .13), off=.012, t=t, wind=wi, pleat=w.get("pleat", .017), n=w.get("n", 28), k_hip=w.get("k_hip", .018), k=241, m=60); mu = m_cloth5(w["c"], w.get("trim", "#e2ac48"), 8, (.86, .97), silk=w.get("silk", 0.)); [sleeve6(b, sd, mu, w.get("sl", 1.7), .075, w.get("sr", .15) * .92) for sd in (1, -1)]; belt6(b, zb + .004, .040, w["belt"]() if w.get("belt") else GD(), .016); w.get("front") and front6(b, w, t); w.get("over") and w["over"](b, w, t)
    rim(b.P, b.P["wear"]["under"], .0040, m_cloth5(w.get("trim", "#e2ac48")), "collar", lambda c: c.z > b.zneck - .16 and abs(c.x) < .08)
def over_king(b, w, t): cape6(b, m_cloth5("#4b1f6f", "#e9b64c", 18, (.90, .975)), 1.42, .36, b.pose.get("wind", (0, .04)), t, shoulder=.19); sash6(b, m_cloth5("#5a2a86", "#e9b64c", 14, (.02, .16)), 1, .17, .018); crown6(b); chain6(b)
def front6(b, w, t):   # a woven golden panel down the front of the robe
    G_ = skirtgrid(b, b.zbelt - .01, .16, flare=w.get("flare", .13) + .01, off=.046, t=t, pleat=.004, n=9, k=181, m=40, k_hip=.02); j = 10; R_ = G_[:, 90 - j:91 + j]; loft(R_, m_brocade(), "panel", M=b.M, thick=.004)
    for q in (R_[:, 0], R_[:, -1], R_[-1]): tube([Vector(p) for p in q], .0048, GD(), 8, "panelrim")
def m_brocade(c1="#4b1f6f", c2="#e2ac48"):   # heavy cloth with woven golden suns
    def f():
        n = N("brocade"); uv = n("UVMap", {"uv_map": "u"}).outputs[0]; x, y, _ = n.xyz(uv); fr = lambda v, k, o=0.: n.math("SUBTRACT", n.math("FRACT", n.math("ADD", n.math("MULTIPLY", v, k), o)), .5); g = None
        for ox in (0., .5):
            a, c = fr(x, 3., ox), fr(y, 10., ox); r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", c, c))); an = n.math("ARCTAN2", a, c); st = n.math("LESS_THAN", r, n.math("ADD", .20, n.math("MULTIPLY", n.math("COSINE", n.math("MULTIPLY", an, 8.)), .085))); ho = n.math("GREATER_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", r, .10)), .018); k = n.math("MULTIPLY", st, ho); g = k if g is None else n.math("MAXIMUM", g, k)
        e = n.math("GREATER_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", x, .5)), .43); g = n.math("MAXIMUM", g, e); we = n("TexNoise", Vector=n.scale(uv, (260., 900., 1.)), Scale=1., Detail=2.).outputs[0]; return fin(n, n("BsdfPrincipled", Base_Color=n.mix(g, lin(c1), lin(c2)), Metallic=n.math("MULTIPLY", g, .75), Roughness=n.math("SUBTRACT", .72, n.math("MULTIPLY", g, .34)), Sheen_Weight=.35, Normal=n("Bump", Strength=.45, Distance=.0016, Height=n.math("ADD", g, n.math("MULTIPLY", we, .5))).outputs[0]))
    return once(("brocade", c1, c2), f)
def crown6(b):
    M = b.head6; G_ = GD(); R_ = lambda a, z, k=1.: M @ V3(1.10 * k * math.sin(a), .04 - 1.09 * k * math.cos(a), z + .10 * math.cos(a) * -1.); A_ = np.linspace(0, TAU, 97); s = M.to_scale()[0]; loft([[tuple(R_(a, z, k)) for a in A_] for z, k in ((.44, 1.), (.44, 1.05), (.52, 1.065), (.72, 1.075), (.74, 1.02), (.44, 1.))], G_, "crown"); [tube([R_(a, z, 1.07) for a in A_], .022 * s, G_, 8, "crim") for z in (.45, .73)]
    for i in range(12):
        a = TAU * i / 12; L = .42 if i % 2 == 0 else .26   # golden laurel leaves
        for tw in (-.35, 0, .35): d = (R_(a + tw * .45, .74 + L, 1.12) - R_(a, .70, 1.05)); tube([R_(a, .70, 1.05) + d * u for u in np.linspace(0, 1, 9)], np.sin(np.linspace(.35, math.pi, 9)) * .075 * s + .002, G_, 8, "leaf", flat_=.35)
        e = ball("gem", (0, 0, 0), .055 * s, plain_("#7a35c8" if i % 2 else "#1fa08c", .05, 0., 1.), 18); e.matrix_world = Matrix.Translation(R_(a, .60, 1.09)) @ Matrix.Scale(.055 * s, 4)
def chain6(b):
    T = b.J["spine01"]; bv = b.bvt
    for rr, n in ((.0, 46), (.045, 62)):
        for i in range(n):
            u = i / (n - 1) * 2 - 1; a = u * (.98 + rr * 2); z = b.zneck - .070 - rr * .8 - (.115 + rr * 1.3) * math.cos(u * 1.57) ** 1.3; r = around(bv, T, z, a) + .030; e = ball("chain", (0, 0, 0), 1., GD(), 14); e.matrix_world = T @ Matrix.Translation((r * math.sin(a), .01 - r * math.cos(a), z)) @ Matrix.Diagonal((.0095, .0060, .0080, 1))
def over_medusa(b, w, t):   # her snakes look around on their own
    sash6(b, m_cloth5("#1f6f6a", "#e2ac48", 14, (.02, .14)), -1, .15, .012); M = b.hd; G_ = b.pose.get
    scalpsnakes(b); snakes6(b, w.get("snakes", 60), 0., G_("angry", 0.)); C = {"L": ("#16402a", "#6fa044", "#cfd6a0"), "R": ("#0c343c", "#3f9a98", "#c4dccb"), "K": ("#5a3a10", "#d8a63a", "#efe0ae")}; w1, w2, w3 = (math.sin(t * f + p) for f, p in ((1.7, 0), (1.3, 2), (2.1, 4)))   # Left, Right and Kevin: bigger, brighter, and they talk
    PT = {"L": [(1.4, 1.2, 3.0), (2.3, .6, 4.3), (3.7 + .2 * w1, .2, 4.4), (4.1, -.3, 3.3), (3.5, -1.1 + .2 * w2, 2.7), (3.9 + .2 * w1, -2.3, 2.9 + .25 * w3)], "R": [(-1.4, 1.2, 3.0), (-2.2, .6, 4.5), (-3.5, .3, 5.0 + .2 * w2), (-4.5, -.2, 4.1), (-4.0 + .2 * w3, -1.1, 3.3), (-3.6, -2.4 + .2 * w1, 3.7)], "K": [(.1, 1.0, 3.6), (.6, .6, 5.0), (1.5 + .2 * w3, .4, 6.2), (.7, .1, 7.1), (-.5 + .2 * w1, -.4, 6.7), (-.3, -1.5, 6.1 + .2 * w2)]}; sl, so, sp = G_("sl", {}), G_("so", {}), G_("sp", {})
    for k, d in (("L", (-.12, -1, -.12)), ("R", (.12, -1, -.05)), ("K", (.05, -1, -.22))): snake6(M, sp.get(k, PT[k]), .50, m_snake(*C[k]), 1.12, True, sl.get(k, d), round(so.get(k, 0.) * 5) / 5, eye=("#5a1c02", "#ffb02a"), tongue=1. if math.sin(t * 2.3 + ord(k)) > .3 and not so.get(k) else 0.)
    w.get("bf") and blindfold6(b, m_cloth5("#c9bfa8"), w.get("slip", 0.))
def over_cass(b, w, t): cape6(b, m_star6(), 1.36, .34, b.pose.get("wind", (0, .05)), t, shoulder=.155)
def m_star6(): return once("star6", lambda: (lambda n: (lambda uv: fin(n, n("BsdfPrincipled", Base_Color=n.mix(n.math("LESS_THAN", n("TexVoronoi", Vector=n.scale(uv, (26., 20., 1.)), Scale=1.).outputs["Distance"], .10), lin("#1b2a4e"), lin("#e8cf8a")), Roughness=.75, Sheen_Weight=.4, Normal=n("Bump", Strength=.15, Distance=.001, Height=n("TexNoise", Vector=n.scale(uv, 400.), Scale=1.).outputs[0]).outputs[0])))(n("UVMap", {"uv_map": "u"}).outputs[0]))(N("star6")))
WEAR = {
    "general": dict(cut=cut_arm, wear=wear_arm, cape="#2456a8", feather=1, plume="#2f6fd0", ph=.75, hairtop=1.2),
    "king": dict(cut=cut_robe, wear=wear_robe, c="#eadfc6", trim="#6a34a0", fat=.018, sl=1.8, sr=.165, flare=.10, k_hip=.012, front=1, over=over_king),
    "medusa": dict(nohair=1, cut=cut_robe, wear=wear_robe, c="#4a2140", trim="#c79a4a", sl=1.0, sr=.13, flare=.12, neck=.03, over=over_medusa),
    "cass": dict(cut=cut_robe, wear=wear_robe, c="#8fa3b8", trim="#e3e6ea", sl=1.6, sr=.15, flare=.12, neck=.02, over=over_cass, belt=lambda: plain_("#33405c", .6))}
# ---------- soldiers, the captain, the people and the children of Troy
def wear_soldier(b, w, t):
    wear_arm(b, w, t); g = b.pose.get("gear", "both")
    if g in ("both", "spear"): c5.spear5(b, -1, 2.35)
    if g in ("both", "shield"): s, e, h = b.J["arm"][1]; shield(Matrix.Translation(e.lerp(h, .75) + V3(.03, -.085, 0)) @ Matrix.Rotation(math.radians(b.pose.get("srz", 18)), 4, "Z"), True, .42)
    if g == "mirror": shield(Matrix.Translation(b.J["arm"][1][2].lerp(b.J["arm"][-1][2], .5) + V3(0, -.17 if b.pose.get("sup") else -.07, -.06 if b.pose.get("sup") else .03)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.radians(-b.pose.get("sup", 0)), 4, "X"), True, .44, grips=not b.pose.get("sup"))   # sup: he holds the mirror in front of him, the hands are behind it
def cut_tunic(b, P): under(b, P, b.w["c"], -.06, .09 * b.w.get("k", 1.), .012, .010)
def wear_tunic(b, w, t):
    k = w.get("k", 1.); sandals(b, b.P, lea6(), 1); m = m_cloth5(w["c"], w.get("trim", "#f1e3c0"), int(18 * k), (.84, .96)); skirt6(b, b.zbelt, w.get("hem", .50) * k, m, "tunic", flare=.09, off=.010, t=t, pleat=.013 * k, n=22, k_hip=.012 * k, wind=b.pose.get("wind", (0, 0))); [sleeve6(b, sd, m_cloth5(w["c"], w.get("trim", "#f1e3c0"), 8, (.80, .95)), w.get("sl", .75), .072 * k, .100 * k) for sd in (1, -1)]; belt6(b, b.zbelt + .004, .034 * k, lea6(), .012); w.get("over") and w["over"](b, w, t); rim(b.P, b.P["wear"]["under"], .0036, m_cloth5(w.get("trim", "#f1e3c0")), "collar", lambda c: c.z > b.zneck - .16 and abs(c.x) < .08)
def shawl6(col, trim="#e2ac48", side=1, w_=.15): return lambda b, w, t: sash6(b, m_cloth5(col, trim, 14, (.02, .14)), side, w_ * w.get("k", 1.), .012)
MAN = {"chin-bones-incr": .2, "l-cheek-bones-incr": .3, "r-cheek-bones-incr": .3, "chin-width-incr": .3}
FEM = {"head-oval": .3, "l-cheek-bones-incr": .3, "r-cheek-bones-incr": .3, "nose-scale-horiz-decr": .2, "neck-scale-horiz-decr": .2}
KID = {"head-round": .15}
who("sol", {**HARD, "nose-hump-incr": .3, "head-rectangular": .3}, gender=1, age=.52, muscle=.80, weight=.48, height=.60, skin="young_caucasian_male", light=.85)
who("sol2", {**HARD, "chin-width-incr": .5, "nose-scale-horiz-incr": .4, "head-square": .4}, gender=1, age=.62, muscle=.90, weight=.62, height=.62, skin="middleage_caucasian_male", light=.72)
who("sol3", {**MAN, "nose-point-up": .3, "head-oval": .4}, gender=1, age=.50, muscle=.70, weight=.40, height=.70, skin="young_caucasian_male2", light=.95)
who("capt", {**MAN, "head-round": .4, "nose-volume-incr": .6, "nose-scale-horiz-incr": .35, "neck-scale-horiz-incr": .5, "head-fat-incr": .2, **lr("eye-bag-incr", .4)}, gender=1, age=.74, muscle=.80, weight=.78, height=.55, skin="middleage_caucasian_male", light=.78)
who("man1", {**MAN, "nose-hump-incr": .3}, gender=1, age=.55, muscle=.62, weight=.45, height=.52, skin="young_caucasian_male", light=.85)
who("man2", {**MAN, "head-fat-incr": .5, "neck-double-incr": .4, "nose-volume-incr": .5}, gender=1, age=.80, muscle=.45, weight=.88, height=.46, skin="old_caucasian_male", light=.85)
who("man3", {**MAN, "head-rectangular": .5, "nose-scale-vert-incr": .3}, gender=1, age=.66, muscle=.68, weight=.42, height=.64, skin="middleage_caucasian_male", light=.95)
who("man4", {**MAN, "head-triangular": .3}, gender=1, age=.48, muscle=.55, weight=.38, height=.55, skin="young_caucasian_male2", light=.8)
who("wom1", FEM, gender=0, age=.52, muscle=.45, weight=.46, height=.50, skin="young_caucasian_female", light=.85)
who("wom2", {**FEM, "head-round": .3, "nose-volume-incr": .3}, gender=0, age=.72, muscle=.45, weight=.62, height=.44, skin="middleage_caucasian_female", light=.9)
who("wom3", {**FEM, "head-diamond": .3}, gender=0, age=.50, muscle=.45, weight=.40, height=.56, skin="young_caucasian_female2", light=.8)
who("kid1", KID, gender=1, age=.19, muscle=.5, weight=.48, height=.5, skin="young_caucasian_male2", light=.95, eye=.35, mood={"mouth-corner-puller": .5})
who("kid2", KID, gender=0, age=.17, muscle=.5, weight=.48, height=.5, skin="young_caucasian_female", light=.95, eye=.35, mood={"mouth-corner-puller": .5})
who("kid3", KID, gender=1, age=.15, muscle=.5, weight=.50, height=.5, skin="young_caucasian_male", light=.92, eye=.35, mood={"mouth-corner-puller": .5})
who("kid4", KID, gender=0, age=.18, muscle=.5, weight=.46, height=.5, skin="young_caucasian_female2", light=.95, eye=.35, mood={"mouth-corner-puller": .5})
SKM, SKF, SKK = dict(tint=(.98, .88, .80), creases=1., rough=.47), dict(tint=(1., .92, .86), creases=.6, rough=.44, lids=.5), dict(tint=(1., .94, .89), creases=.25, rough=.42, lids=.8, flush=1.4)
DK, BN, GR, AU, HN = ("#0d0a08", "#2f251e"), ("#1a0f09", "#4a3020"), ("#6b655e", "#b9b2a6"), ("#3a1608", "#8a4420"), ("#4a3218", "#a07c44")
BM, BF, BK = dict(thick=.10, L=.36, z=.56, n=460), dict(thick=.072, L=.28, z=.66, arch=.15, n=460, r=.008), dict(thick=.070, L=.27, z=.66, arch=.12, n=380, r=.0075)
SHORT_, CROP = (.62, .3, .05, 1.), (.85, .5, .10, 2.)
LOOK.update({
    "sol": dict(skin=SKM, eye=("#2a1a0e", "#7a4c24"), hair=DK, line=dict(hi=2.4), short=SHORT_, beard=dict(L=.28, curl=.02, turns=1., lift=.10), brow=dict(BM, tilt=.15)),
    "sol2": dict(skin=SKM, eye=("#1f140c", "#5a3a1c"), hair=BN, line=dict(hi=2.5), short=SHORT_, beard=dict(L=.62, curl=.06, turns=2., lift=.18), brow=dict(BM, thick=.12, tilt=.12)),
    "sol3": dict(skin=SKM, eye=("#1e3a30", "#6a9a7a"), hair=AU, line=dict(hi=2.4), short=SHORT_, brow=BM),
    "capt": dict(skin=dict(SKM, creases=1.35), eye=("#16303c", "#5f9ab4"), hair=AU, line=dict(hi=2.8), short=(1.0, .5, .10, 2.), beard=dict(L=1.7, curl=.13, turns=2.6, lift=.38), brow=dict(BM, thick=.13, L=.46)),
    "man1": dict(skin=SKM, eye=("#2a1a0e", "#7a4c24"), hair=BN, line=dict(hi=2.35), short=(1.1, .5, .13, 2.), beard=dict(L=.40, curl=.04, turns=1.5, lift=.13), brow=BM),
    "man2": dict(skin=dict(SKM, creases=1.3), eye=("#20180e", "#6a5030"), hair=GR, line=dict(hi=3.6), short=(.8, .5, .08, 2.), beard=dict(L=1.3, curl=.12, turns=2.2, lift=.32), brow=BM),
    "man3": dict(skin=SKM, eye=("#1b2a30", "#6f8f9a"), hair=("#1c1815", "#6a6058"), line=dict(hi=2.7), short=CROP, beard=dict(L=.75, curl=.06, turns=1.8, lift=.2), brow=BM),
    "man4": dict(skin=SKM, eye=("#2a1a0e", "#8a5a2a"), hair=DK, line=dict(hi=2.3), short=(1.4, .5, .12, 1.6), brow=BM),
    "wom1": dict(skin=SKF, eye=("#2a1608", "#8a5a2a"), hair=BN, line=dict(hi=2.4, side=.4), long=dict(L=7.5, curl=.20, turns=3., lift=.30), brow=BF),
    "wom2": dict(skin=dict(SKF, creases=1.1), eye=("#1c2a22", "#6f8a6a"), hair=("#3a332d", "#8f877c"), line=dict(hi=2.45, side=.4), long=dict(L=5.5, curl=.14, turns=2.4, lift=.28), brow=BF),
    "wom3": dict(skin=SKF, eye=("#1d0f07", "#5a3418"), hair=DK, line=dict(hi=2.35, side=.4), long=dict(L=9., curl=.22, turns=3.4, lift=.32), brow=BF),
    "kid1": dict(skin=SKK, eye=("#2a1408", "#8a5528"), hair=BN, line=dict(hi=2.15), short=(1.5, .55, .16, 2.2), brow=BK),
    "kid2": dict(skin=SKK, eye=("#143a2c", "#5f9f80"), hair=AU, line=dict(hi=2.2, side=.4), long=dict(L=6., curl=.12, turns=2.2, lift=.26), brow=BK),
    "kid3": dict(skin=SKK, eye=("#1c120a", "#6a4422"), hair=DK, line=dict(hi=2.1), short=(1.3, .7, .06, 1.), brow=BK),
    "kid4": dict(skin=SKK, eye=("#22303a", "#7f9fb4"), hair=HN, line=dict(hi=2.2, side=.4), long=dict(L=4.6, curl=.22, turns=2.6, lift=.30), brow=BK)})
SOLW = dict(cut=cut_arm, wear=wear_soldier, plume="#2456a8", ph=.62, hairtop=1.2, sun=0, cape="#1f56ae", capeL=.86, cloth="#e4e9f0")
WEAR.update({"sol": SOLW, "sol2": SOLW, "sol3": SOLW,
    "capt": dict(cut=cut_tunic, wear=wear_tunic, c="#2f7d86", trim="#f4ead0", hem=.56, over=shawl6("#e6d3a6", "#2f7d86", -1)),
    "man1": dict(cut=cut_tunic, wear=wear_tunic, c="#e8d9b4", trim="#2f7d86", over=shawl6("#d0873c")), "man2": dict(cut=cut_robe, wear=wear_robe, c="#c9a26a", trim="#7a4a20", over=shawl6("#5f7a56", "#e9dcb8"), belt=lea6), "man3": dict(cut=cut_tunic, wear=wear_tunic, c="#7a8f5a", trim="#f1e3c0"), "man4": dict(cut=cut_tunic, wear=wear_tunic, c="#d9b25a", trim="#7a4a20"),
    "wom1": dict(cut=cut_robe, wear=wear_robe, c="#d9785a", trim="#fff0cc", sl=.9, sr=.11, neck=.02, over=shawl6("#f2e4c4")), "wom2": dict(cut=cut_robe, wear=wear_robe, c="#6f8fa0", trim="#f1e3c0", sl=1.4, sr=.12, neck=.015, over=shawl6("#e2c27a", "#7a4a20", -1)), "wom3": dict(cut=cut_robe, wear=wear_robe, c="#58a8a4", trim="#fff0cc", sl=.8, sr=.11, neck=.02),
    "kid1": dict(cut=cut_tunic, wear=wear_tunic, c="#e0a63a", trim="#fff3d6", k=.74), "kid2": dict(cut=cut_tunic, wear=wear_tunic, c="#58a8a4", trim="#fff3d6", k=.72, hem=.28), "kid3": dict(cut=cut_tunic, wear=wear_tunic, c="#d98a78", trim="#fff3d6", k=.68), "kid4": dict(cut=cut_tunic, wear=wear_tunic, c="#b9a0cf", trim="#fff3d6", k=.72, hem=.28)})
