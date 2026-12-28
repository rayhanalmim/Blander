"""The king of film 4: a boy of nine with a mask that is much too big. The mask is our own shape; no real king."""
from giza import *; from clay import *; import clay
from cat import cord, colour
import people as pp, world as wd
pp.CAST.update({
    "boy": dict(own=1, gender=1, age=.158, muscle=.40, weight=.42, height=.42, race=(.30, .25, .60), skin="young_caucasian_male", light=.80, hair="cortu_short_messy_hair", brows="eyebrow008", eyes=.50, eye=1.0, head=1.62, clothes=["mindfront_kimono", "shoes02"], paint={"kimono": (.11, .22, 3.6), "messy": (None, .5, .42)}, shape={"head-round": .6, "nose-volume-decr": .8, "nose-scale-vert-decr": .7, "nose-scale-depth-decr": .5, "nose-point-up": .5, "chin-height-decr": .4, "chin-jaw-drop-decr": .3, "l-cheek-volume-incr": .45, "r-cheek-volume-incr": .45, "mouth-scale-horiz-decr": .25, "mouth-angles-up": .5, "eyebrows-trans-up": .9}, mood={"mouth-corner-puller": .3, "eyebrows-left-inner-up": .4, "eyebrows-right-inner-up": .4}),
    "eg1": dict(gender=1, age=.5, muscle=.5, weight=.45, height=.52, race=(.25, .25, .6), skin="young_caucasian_male", light=.66, hair="short04", brows="eyebrow012", eyes=.3, clothes=["mindfront_kimono", "shoes02"], paint={"kimono": (.11, .15, 3.8), "short04": (None, .4, .35)}),
    "eg2": dict(gender=0, age=.5, muscle=.4, weight=.45, height=.50, race=(.25, .25, .6), skin="young_caucasian_female", light=.68, hair="toigo_blunt_bob_with_bangs", brows="eyebrow002", eyes=.3, clothes=["mindfront_kimono", "shoes02"], paint={"kimono": (.50, 1.2, 1.7), "bob": (.06, .5, .25)}),
    "eg3": dict(gender=1, age=.72, muscle=.45, weight=.66, height=.48, race=(.25, .25, .6), skin="middleage_caucasian_male", light=.66, hair="short02", brows="eyebrow012", eyes=.3, clothes=["mindfront_kimono", "shoes02"], paint={"kimono": (.10, .9, 2.4), "short02": (None, .3, .4)}),
    "eg4": dict(gender=0, age=.45, muscle=.4, weight=.42, height=.52, race=(.25, .25, .6), skin="young_caucasian_female2", light=.68, hair="long01", brows="eyebrow002", eyes=.3, clothes=["mindfront_kimono", "shoes02"], paint={"kimono": (.09, 1.3, 2.6), "long01": (.06, .5, .3)}),
    "thief1": dict(gender=1, age=.55, muscle=.6, weight=.42, height=.56, race=(.2, .2, .7), skin="middleage_caucasian_male", light=.66, hair="short02", brows="eyebrow012", eyes=.2, clothes=["donitz_monk_robe", "donitz_monk_robe_hood", "shoes02"], paint={"monk": (.07, .5, .55)}),
    "thief2": dict(gender=1, age=.6, muscle=.75, weight=.8, height=.46, race=(.2, .2, .7), skin="middleage_caucasian_male", light=.66, hair="short04", brows="eyebrow012", eyes=.2, clothes=["donitz_monk_robe", "donitz_monk_robe_hood", "shoes02"], paint={"monk": (.02, .6, .5)}),
    "soldier": dict(gender=1, age=.5, muscle=.75, weight=.5, height=.58, race=(.2, .1, .8), skin="young_caucasian_male", light=.72, hair="short02", brows="eyebrow012", eyes=.25, clothes=["rehmanpolanski_viking_tunic", "rehmanpolanski_viking_pants", "culturalibre_warrior_helmet", "rehmanpolanski_viking_boots"], paint={"tunic": (.98, 1.6, 2.6), "warrior_helmet": (.10, 1.2, 1.4)})})
MK = {}; BOYBELT = False   # True: hands in front of him do not push the belt away
def mask_shape():   # size 1 is the half width of the face. It looks to -y
    if MK: return MK
    def cloth(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(p, (0, .18, .42), (1.06, 1.05, .98)); d = sm(d, egg(x, (.80, .22, -.10), (.50, .36, .85)), .30); d = sm(d, limb(x, (.95, .20, -.10), (1.32, .25, -.92), .20, .24), .30); d = sm(d, egg(p, (0, .62, -.35), (.95, .45, 1.0)), .25); d = cut(d, egg(p, (0, -.40, -.14), (.70, .95, .98)), .06); d = cut(d, egg(p, (0, .15, -.55), (.74, .78, 1.15)), .06); lap = limb(x * A((1, 1.7, 1)), (.98, -.35, -.75), (.72, -.78, -1.95), .22, .20) ; return np.minimum(d, lap * .75)
    def face(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(p, (0, -.30, -.06), (.76, .60, .92)); d = sm(d, egg(x, (.36, -.66, -.32), (.24, .20, .24)), .25); d = sm(d, limb(p, (0, -.88, .22), (0, -1.05, -.20), .075, .115), .10); d = sm(d, egg(x, (.09, -.98, -.22), (.075, .07, .06)), .05); d = sm(d, egg(p, (0, -.80, -.68), (.24, .16, .15)), .15); d = sm(d, limb(x, (.12, -.86, .30), (.52, -.70, .30), .055, .035), .07); d = cut(d, egg(x, (.31, -.90, .12), (.19, .13, .095)), .07); d = sm(d, limb(x, (0, -.905, -.415), (.17, -.835, -.395), .042, .015), .03); d = sm(d, limb(x, (0, -.90, -.49), (.13, -.845, -.475), .050, .018), .03); return cut(d, egg(p, (0, .05, -.15), (.68, .62, .95)), .03)
    P, F = clay.skin(cloth, (-1.75, -1.2, -2.3), (1.75, 1.3, 1.5), 170); a = np.arctan2(np.abs(P[:, 0]), P[:, 2] + .9); lapp = (P[:, 2] < -.70) & (P[:, 1] < -.1); u = np.where(lapp, P[:, 2] * 5.2, np.where(P[:, 2] > .55, np.hypot(P[:, 0], P[:, 1] * .8) * 4.4, np.abs(P[:, 0]) * 3.0 + P[:, 2] * -3.4)); st = (np.sin(u * TAU * .55) > -.05)[:, None]; MK["cloth"] = (P, F, np.where(st, A((.80, .47, .11)), A((.018, .075, .17)))); P, F = clay.skin(face, (-.95, -1.25, -1.2), (.95, .5, 1.0), 130); MK["face"] = (P, F, np.broadcast_to(A((.88, .53, .14)), P.shape)); return MK
def m_mask():   # gold and blue stone
    def f(): n = N("maskm"); c = n("Attribute", {"attribute_name": "c"}).outputs["Color"]; g = n.rng(n.xyz(c)[0], .1, .4); a = n("TexNoise", Vector=n.scale(n.obj(), 5.), Scale=1., Detail=7., Roughness=.7).outputs[0]; return n.end(n("BsdfPrincipled", Base_Color=c, Metallic=g, Roughness=n.math("ADD", .16, n.math("MULTIPLY", a, .26)), Coat_Weight=.5, Coat_Roughness=.08, Normal=n("Bump", Strength=.12, Distance=.02, Height=a)))
    return once("maskm", f)
def mask(M):   # M: where, how it is turned, how big
    S = mask_shape(); 
    for k in ("cloth", "face"): P, F, c = S[k]; o = mesh("mask" + k, P, F=F, M=M, mat=m_mask(), smooth=True); colour(o, c)
    w = lambda *q: tuple(M @ Vector(q)); s = M.to_scale()[0]; bl = m_blue("#123f7a"); gd = m_gold(.12, "#f0b23c")
    for q in (-1, 1):
        e = ball("meye", (0, 0, 0), 1., plain_("#f4ecd8", .15, 0., 1.), 32); e.matrix_world = M @ Matrix.Translation((q * .31, -.80, .12)) @ Matrix.Rotation(q * .42, 4, "Z") @ Matrix.Diagonal((.175, .085, .085, 1)); e = ball("mpup", (0, 0, 0), 1., plain_("#060505", .08, 0., 1.), 24); e.matrix_world = M @ Matrix.Translation((q * .305, -.855, .125)) @ Matrix.Diagonal((.072, .042, .076, 1)); up = [w(q * (.13 + .36 * u), -.905 + .13 * u + .10 * u * u, .125 + .10 * math.sin(math.pi * min(1, u * 1.05)) - .02 * u) for u in np.linspace(0, 1, 14)]; dn = [w(q * (.13 + .36 * u), -.905 + .13 * u + .10 * u * u, .125 - .085 * math.sin(math.pi * min(1, u * 1.05)) - .02 * u) for u in np.linspace(0, 1, 14)]; cord(up, .024 * s, bl, "kohl"); cord(dn, .020 * s, bl, "kohl"); cord([w(q * (.47 + .22 * u), -.70 + .16 * u, .10 - .03 * u) for u in np.linspace(0, 1, 6)], .024 * s, bl, "kohl"); cord([w(q * (.10 + .46 * u), -.965 + .10 * u + .15 * u * u, .30 + .06 * math.sin(2.6 * u)) for u in np.linspace(0, 1, 14)], .032 * s, bl, "brow")
    cord([w(.80 * math.sin(a), -.18 - .78 * math.cos(a) * .92, .62 - .05 * abs(math.sin(a))) for a in np.linspace(-1.45, 1.45, 30)], .075 * s, gd, "band"); b = ball("minisun", (0, 0, 0), 1., m_gold(.08, "#ffc04a"), 32); b.matrix_world = M @ Matrix.Translation((0, -1.02, .82)) @ Matrix.Diagonal((.17, .07, .17, 1)); [cord([w(.20 * math.sin(a), -1.0, .82 + .20 * math.cos(a)), w(.30 * math.sin(a), -.99, .82 + .30 * math.cos(a))], .030 * s, gd, "ray", 6) for a in np.arange(12) * TAU / 12]
    cord([w(.075 * math.sin(a), -1.095, .81 - .075 * math.cos(a)) for a in np.linspace(-1., 1., 9)], .012 * s, plain_("#5a2f08", .4), "smile", 6); [setattr(ball("se", w(q * .055, -1.09, .855), .015 * s, plain_("#5a2f08", .4), 10), "name", "se") for q in (-1, 1)]   # a small sun with a smile: the same as on every note
    cyl(w(0, -.83, -.80), w(0, -.92, -1.38), .085 * s, bl, .115 * s, 24); [cyl(w(0, -.83 - .09 * u, -.80 - .58 * u), w(0, -.83 - .09 * u - .008, -.80 - .58 * u - .05), (.092 + .030 * u) * s, gd, None, 24) for u in np.linspace(.0, .92, 6)]
def mask(M): import pharaoh; pharaoh.mask(M @ Matrix.Scale(1.18, 4))   # the better one
def headM0(P):   # the place and the turn of the head
    bpy.context.view_layer.update(); r = P["rig"]; b = r.pose.bones["head"]; R = r.matrix_world.to_3x3().normalized() @ (b.matrix.to_3x3().normalized() @ r.data.bones["head"].matrix_local.to_3x3().normalized().inverted()); e = next(o for o in P["all"] if "high-poly" in o.name); q = e.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = q.to_mesh(); c = Vector(np.array([tuple(q.matrix_world @ v.co) for v in me.vertices]).mean(0)); q.to_mesh_clear(); return Matrix.Translation(c) @ R.to_4x4()
def headM(P):   # the boy has our own head: his built-in one is made tiny and hides inside
    if P["c"].get("own") is None: return headM0(P)
    r = P["rig"]; b = r.pose.bones["head"]; bpy.context.view_layer.update()
    if "o0" not in P: M = headM0(P); P["o0"] = M.to_3x3().inverted() @ (M.translation - r.matrix_world @ b.head) / r.scale[0]; P["c"]["head"] = .02; b.scale = (.02,) * 3; bpy.context.view_layer.update()
    R = r.matrix_world.to_3x3().normalized() @ (b.matrix.to_3x3().normalized() @ r.data.bones["head"].matrix_local.to_3x3().normalized().inverted()); return Matrix.Translation(r.matrix_world @ b.head + R @ (P["o0"] * r.scale[0])) @ R.to_4x4()
def kidhead(P, md, t, face=True, look=(0., 0.)):   # his head, his neck and his plait
    import boy; H = headM(P); s = P["rig"].scale[0] * boy.HR; M = H @ Matrix.Translation((0, .135 * P["rig"].scale[0], .030 * P["rig"].scale[0])) @ Matrix.Scale(s, 4); boy.head(M, md, t, look, face); face and boy.plait(M); r = P["rig"]; n = r.matrix_world @ r.pose.bones["neck01"].head; cyl(tuple(n), tuple(M @ Vector((0, .10, -.55))), .052 * r.scale[0], boy.m_kid0(), .055 * r.scale[0], 20); return M
def on_head(P, up=0., s=.158):   # the mask on his head. up: 0 on .. it sits a little crooked, because it is too big
    H = headM(P); mask(H @ Matrix.Translation((0, .125 - .02 * up, -.005 + .35 * up)) @ Matrix.Rotation(math.radians(3 - 25 * up), 4, "X") @ Matrix.Rotation(math.radians(2.5), 4, "Y") @ Matrix.Scale(s * P["rig"].scale[0], 4))
def drape(P):   # what he wears, to lay things on it
    from mathutils.bvhtree import BVHTree; dg = bpy.context.evaluated_depsgraph_get(); V_, F_ = [], []
    for o in P["all"]:
        if o.type != "MESH" or any(k in o.name for k in ("hair", "short0", "bob", "long0", "eye", "teeth", "tongue", "shoes", "brow")): continue
        q = o.evaluated_get(dg); me = q.to_mesh(); n = len(V_); M = q.matrix_world; V_ += [M @ v.co for v in me.vertices]; F_ += [[n + i for i in f.vertices] for f in me.polygons]; q.to_mesh_clear()
    return BVHTree.FromPolygons(V_, F_)
def m_beads():   # rows of gold, turquoise, dark blue and red
    def f():
        n = N("beads"); uv = n("UVMap", {"uv_map": "u"}).outputs[0]; u, v, _ = n.xyz(uv); row = n.math("FRACT", n.math("MULTIPLY", v, 7.)); bd = n.math("FRACT", n.math("MULTIPLY", u, 64.)); k = n.math("FLOOR", n.math("MULTIPLY", v, 7.)); f_ = n.math("DIVIDE", n.math("ADD", k, .5), 7.); g, t_, b_, r_ = (.80, .47, .11), (.02, .30, .33), (.02, .06, .20), (.45, .05, .025); c = n.ramp(f_, [(0, g), (.143, t_), (.286, g), (.429, b_), (.571, r_), (.714, t_), (.857, g)], "CONSTANT"); e = n.math("MULTIPLY", n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", row, .5)), .48, .36), n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", bd, .5)), .48, .34)); return n.end(n("BsdfPrincipled", Base_Color=n.mix(e, (.25, .13, .03, 1), c), Metallic=.55, Roughness=.22, Coat_Weight=.7, Normal=n("Bump", Strength=.9, Distance=.006, Height=e)))
    return once("beads", f)
def collar(P, big=1., belt=True):   # a wide collar that lies on the shoulders, and a golden belt
    bpy.context.view_layer.update(); T_ = drape(P); r = P["rig"]; B_ = lambda b: r.matrix_world @ r.pose.bones[b].head; n = B_("neck01"); s = r.scale[0] * big * (.78 if P["c"]["age"] < .3 else 1.); R = r.matrix_world.to_3x3().normalized(); up = (B_("neck01") - B_("spine03")).normalized(); fw = R @ Vector((0, -1, 0)); fw = (fw - up * fw.dot(up)).normalized(); rt = up.cross(fw) * -1; m, k = 72, 11; Q, U = [], []
    D = np.full((k, m + 1), np.nan); C0 = {}
    for j in range(k):
        v = j / (k - 1); ra = (.070 + .118 * v) * s
        for i in range(m + 1):
            a = TAU * i / m; c = n + rt * (ra * 1.12 * math.sin(a)) + fw * (ra * .92 * math.cos(a) + .022 * s) - Vector((0, 0, 1)) * (.050 * s * (.5 + .5 * math.cos(a))); C0[j, i] = c; U.append((i / m, v)); hi_ = .09 if BOYBELT and P["c"]["age"] < .3 else 0.; h = T_.ray_cast(c + Vector((0, 0, .012 + .05 * v + hi_)) * s, Vector((0, 0, -1)), (.24 + hi_) * s)[0]
            if h is not None: D[j, i] = c.z - h.z
    if BOYBELT and P["c"]["age"] < .3:   # past the edge of his chest the collar hangs down, it never stands out like a plate
        for j in range(1, k): l = D[j - 1] + .024 * s; D[j] = np.where(np.isnan(D[j]) | (D[j] > l), np.where(np.isnan(D[j - 1]), D[j], l), D[j])
    for j in range(k): q = np.isnan(D[j]); D[j][q] = np.interp(np.flatnonzero(q), np.flatnonzero(~q), D[j][~q]) if (~q).any() else .05 * s
    E_ = D.copy()
    for _ in range(12): E_[:, 1:-1] = np.minimum(D[:, 1:-1] + .004 * s, (E_[:, :-2] + E_[:, 2:] + 2 * E_[:, 1:-1]) / 4); E_[:, 0] = E_[:, -1] = (E_[:, 1] + E_[:, -2]) / 2; E_[1:-1] = np.minimum(D[1:-1] + .004 * s, (E_[:-2] + E_[2:] + 2 * E_[1:-1]) / 4)
    Q = np.array([[tuple(C0[j, i] - Vector((0, 0, E_[j, i] - .009 * s))) for i in range(m + 1)] for j in range(k)])
    F = [(j * (m + 1) + i, (j + 1) * (m + 1) + i, (j + 1) * (m + 1) + i + 1, j * (m + 1) + i + 1) for j in range(k - 1) for i in range(m)]; o = mesh("collar", Q.reshape(-1, 3), F=F, mat=m_beads(), uv=U, smooth=True); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .007 * s; q.offset = -1; cord([tuple(v) for v in Q[-1]], .0065 * s, m_gold(.15), "edge"); cord([tuple(v) for v in Q[0]], .0065 * s, m_gold(.15), "edge")
    if belt and not (BOYBELT and P["c"]["age"] < .3):   # the new boy has a belt of linen
        c0 = B_("spine05") * .55 + B_("spine04") * .45; up2 = (B_("spine03") - B_("spine05")).normalized(); f2 = (fw - up2 * fw.dot(up2)).normalized(); r2 = up2.cross(f2) * -1; W_, U = [], []
        for j in range(5):
            for i in range(m + 1): U.append((i / m, j / 4))
        far_ = lambda d: (lambda h: (h - c0).dot(d) if h is not None else .12 * s)(T_.ray_cast(c0 + d * .5 * s, -d, .5 * s)[0]); w0, w1 = far_(f2), far_(-f2); w0, w1 = (min(w0, .195 * s), min(w1, .115 * s)) if BOYBELT else (w0, w1); mx = np.array([1 / math.sqrt((math.sin(TAU * i / m) / (max(w0, w1) * 1.36)) ** 2 + (math.cos(TAU * i / m) / (w0 if math.cos(TAU * i / m) > 0 else w1)) ** 2) for i in range(m + 1)]); Q = [tuple(c0 + up2 * ((j / 4 - .5) * .075 * s / .78) + (r2 * math.sin(TAU * i / m) + f2 * math.cos(TAU * i / m)) * (float(mx[i]) + .010 * s)) for j in range(5) for i in range(m + 1)]; o = mesh("belt", Q, F=[(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(4) for i in range(m)], mat=m_gold(.2), uv=U, smooth=True); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .010 * s
def m_boyrobe():   # white linen in thin folds
    def f(): n = N("brobe"); p = n.obj(); x, y, z = n.xyz(p); a = n.math("ARCTAN2", x, y); w = n("TexNoise", Vector=n.scale(p, (7., 7., 1.5)), Scale=1., Detail=4.).outputs[0]; s = n.math("SINE", n.math("ADD", n.math("MULTIPLY", a, 58.), n.math("MULTIPLY", w, 5.))); return n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(s, -1., .3), lin("#cbb68e"), lin("#fbf4e4")), Roughness=.75, Sheen_Weight=.3, Subsurface_Weight=.08, Subsurface_Scale=.01, Normal=n("Bump", Strength=.55, Distance=.006, Height=s)))
    return once("brobe", f)
def robe(P):   # white linen instead of the cloth of the kimono
    for o in P["all"]:
        if "eyelash" in o.name: o.scale = (0, 0, 0)
        if "kimono" in o.name and o.data.materials[0] != m_boyrobe(): o.data.materials.clear(); o.data.materials.append(m_boyrobe())
POSES = {}
def p_sit(P, k): two(P, (.30, -.55, -.72), (-.05, -1, .05), (0, -1, -.2), 30); pp.turn(P, "head", 2, 0, 0)
def p_jar(P, k): legs(P, .05); two(P, (.20, -.42, -.85), (-.52, -.95, .10), (-.5, -.6, .25), 25); pp.turn(P, "head", 16, 0, 0)   # both arms round something
def reach(P, sd, T, pole):   # both bones of an arm, so that the wrist comes to T (in the space of the person)
    B_ = P["rig"].pose.bones; bpy.context.view_layer.update(); S_, E_, W_ = (B_[f"{b}.{sd}"].head.copy() for b in ("upperarm01", "lowerarm01", "wrist")); a, b = (E_ - S_).length, (W_ - E_).length; d = Vector(T) - S_; L = min(d.length, (a + b) * .995); d.normalize(); c = (a * a + L * L - b * b) / (2 * a * L); h = Vector(pole); h = (h - d * h.dot(d)).normalized(); u = d * c + h * math.sqrt(max(0, 1 - c * c)); return u, (S_ + d * L - S_ - u * a).normalized()
def p_jug(P, k):   # he holds a jar (k 0) or the kitten (k 1) with a hand on each side
    legs(P, .05); pp.turn(P, "head", 16, 0, 0); q = P["rig"].scale[0]
    for sd, m in (("L", 1), ("R", -1)): u, l = reach(P, sd, (m * (.178 - .045 * k) / q, -(.185 + .055 * k) / q, (.655 + .02 * k) / q), (m * 1., .5, -.6)); pp.arm(P, sd, u, l, (-m * .18, -1, .12), 14)
def p_off(P, k): legs(P, .05); two(P, mixv((.45, -.60, -.10), (.24, -.35, -.95), k), mixv((-.25, -.55, .95), (-.20, -.80, -.42), k), mixv((-.2, .1, 1), (-.1, -1, .2), k), 25); pp.turn(P, "head", 4 + 8 * k, 0, 0)   # takes the mask off: k 0 hands at the mask .. 1 holds it in front of him
def p_happy(P, k): legs(P, .07); w = .06 * math.sin(k * 9); two(P, (.62, -.30, .10 + w), (.10, -.35, 1), (.1, -.1, 1), 8); pp.turn(P, "head", -8, 0, 0)
def p_sad(P, k): legs(P, .04); two(P, (.20, .02, -1), (.05, -.25, -1), (0, -.2, -1), 30); pp.turn(P, "head", 20, 0, 3); pp.turn(P, "spine03", 6, 0, 0)
def p_push(P, k): legs(P, .10, .18 * math.sin(k * 5)); two(P, (.26, -.95, -.10), (.0, -1, .12), (0, -.6, .9), 6); pp.turn(P, "spine03", 14, 0, 0)
def p_talk(P, k): legs(P, .05); pp.arm(P, "L", (.26, -.10, -1), (-.10, -.55, -.75), None, 25); pp.arm(P, "R", (-.30, -.35, -.85), (-.05, -.85, .25 + .12 * math.sin(k * 3)), (-.1, -.6, .4), 12); pp.turn(P, "head", -8, 0, 4 * math.sin(k * 1.1))
def mixv(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
two, legs = wd.two, wd.legs
wd.POSE.update(ksit=p_sit, jar=p_jar, jug=p_jug, off=p_off, happy=p_happy, sad=p_sad, push=p_push, talk=p_talk)
