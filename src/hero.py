# Heroic designs: strong jaw, wide shoulders, power pose, film light. Built on the tools in premium.py.
#   python src/hero.py  seer|ember|vela  OUT.png  [WxH] [samples] [full|face]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import premium as P
from premium import *
HS = .60; HC = 1.815            # head size and height; the head itself is modelled in the same space as in premium.py


def head_mesh(h, skin, line, fem=0, lip=None):
    """The head is drawn by its outline at each height, then nose, brow, sockets, lips and chin are pushed in or out softly."""
    Z = [.455, .435, .39, .30, .18, .05, -.08, -.20, -.30, -.375, -.425, -.455]; wx = [0, .115, .215, .305, .362, .376, .362, .328 - .02 * fem, .268 - .045 * fem, .178 - .045 * fem, .100 - .02 * fem, 0]; yf = [0, .10, .19, .285, .345, .358, .352, .350, .348, .338, .270, .16]; yb = [0, .15, .27, .375, .425, .425, .385, .285, .150, .03, -.06, -.15]
    nz, na = 230, 260; zz = .455 * np.cos(np.linspace(0, math.pi, nz)); I = lambda q: np.interp(-zz, [-z for z in Z], q)
    def sm(q): k = np.exp(-np.linspace(-2, 2, 23) ** 2); k /= k.sum(); return np.convolve(np.pad(q, 11, mode='reflect', reflect_type='odd'), k, 'valid')
    W, F, B = (np.maximum(sm(I(q)), .0) if q is not yb else sm(I(q)) for q in (wx, yf, yb)); W[[0, -1]] = 0; a = np.linspace(0, 2 * math.pi, na, endpoint=False); e = 2 / 2.25; cx = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e; cy = -np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e
    X = W[:, None] * cx[None]; mid = ((B - F) / 2)[:, None]; hy = ((B + F) / 2)[:, None] * np.clip(W / .02, 0, 1)[:, None]; Y = mid + hy * cy[None]; Q = np.repeat(zz[:, None], na, 1)
    G = lambda x0, z0, sx, sz: np.exp(-((X - x0) / sx) ** 2 / 2 - ((Q - z0) / sz) ** 2 / 2); w = np.clip((-Y - .02) / .16, 0, 1); D = 0 * X; n_ = 1 - .22 * fem
    ridge = np.interp(Q, [-.135, -.115, -.085, -.03, .05, .12, .17], [0, .050, .098, .072, .036, .014, 0]) * n_; D += ridge * np.exp(-(X / np.interp(Q, [-.10, .05], [.034, .024])) ** 2 / 2)
    for q in (-1, 1): D += .034 * n_ * G(q * .040, -.098, .017, .018) - .060 * G(q * .142, .022, .070, .046) + (.026 - .018 * fem) * G(q * .145, .118, .085, .026) + .020 * G(q * .225, -.085, .060, .045) - .012 * G(q * .19, -.215, .05, .05)
    D += .016 * G(0, -.232, .10, .05) + (.026 - .008 * fem) * G(0, -.375, .062, .036) - (.006 * (1 - fem)) * G(0, -.378, .008, .024) - .012 * G(0, -.302, .075, .014); mw = .098 - .008 * fem; cur = lambda x: -.236 + .95 * x * x + .17 * x; dz = Q - cur(X); ed = np.clip(1.15 - (X / mw) ** 2, 0, 1)
    full = 1 + .7 * fem; D += ed * (.010 * full * np.exp(-((dz - .017) / .011) ** 2 / 2) + .015 * full * np.exp(-((dz + .021) / .014) ** 2 / 2) - .020 * np.exp(-(dz / .0055) ** 2 / 2)); Y -= D * w
    vs = np.stack([X, Y, Q], -1).reshape(-1, 3); fs = [[k * na + m, (k + 1) * na + m, (k + 1) * na + (m + 1) % na, k * na + (m + 1) % na] for k in range(nz - 1) for m in range(na)]
    me = bpy.data.meshes.new('head'); me.from_pydata(vs.tolist(), [], fs); me.update(); [setattr(q, 'use_smooth', True) for q in me.polygons]; hd = link('head', me, skin, h); hd.modifiers.new('s', 'SMOOTH').iterations = 2; bpy.context.view_layer.update(); baked(hd)
    if lip:
        hd.data.materials.append(lip)
        for q in hd.data.polygons:
            x, y, z = q.center; d = z - (-.236 + .95 * x * x + .17 * x)
            if y < -.2 and abs(x) < mw * .97 and -.040 * math.sqrt(max(0, 1 - (x / mw) ** 2)) < d < .029 * math.sqrt(max(0, 1 - (x / mw) ** 2)): q.material_index = 1
    b = BVHTree.FromPolygons([v.co for v in hd.data.vertices], [list(q.vertices) for q in hd.data.polygons]); L = []
    for k in range(17): x = mw * 1.02 * (-1 + k / 8); c = b.ray_cast(V((x, -1, -.236 + .95 * x * x + .17 * x)), V((0, 1, 0)))[0]; L.append(c + V((0, .001, 0)))
    H.tube(L, [.0015] + [.0048] * 15 + [.0015], line, h, 'lipline', 4)
    for q in (-1, 1): blob([((q * .378, .055, -.02), (.024, .056, .086), (-8, 0, q * 16)), ((q * .372, .04, -.085), (.022, .034, .034)), ((q * .394, .075, .02), (.018, .044, .058), (-8, 0, q * 26))], skin, h, .007, 6, 'ear')
    return hd, Skin(hd)


def eyes2(h, mats, lid, lash, up=26, lo=30, tilt=7):
    for s, em in zip((-1, 1), mats):
        q = empty('eye', (s * .142, -.262, .022), (0, 0, s * 9), h); q.scale = (1.14, 1, .96); r = .105; e = H.ball(em, q, r=r, seg=96, name='eyeball'); e.rotation_euler = Euler((math.radians(1), 0, math.radians(-s * 8 - 3)))
        for d in (1, -1):
            l = H.ball(lid, q, r=r * (1.035 if d > 0 else 1.008), keep=lambda k: k.z * d > -.02, seg=96, name='lid'); sm = l.modifiers.new('t', 'SOLIDIFY'); sm.thickness = .011 if d > 0 else .004; sm.offset = 1; l.rotation_euler = Euler((math.radians(-(up if d > 0 else lo) * d), math.radians(tilt * s * (1 if d > 0 else .5)), 0))
            n = 20; k = 1.075; H.tube([V((r * k * math.sin(a), -r * k * math.cos(a), -.002)) for a in [math.radians(-78 + 156 * i / n) for i in range(n + 1)]], [(.0095 if d > 0 else .0035) * (.45 + .55 * math.sin(math.pi * i / n)) for i in range(n + 1)], lash, l, 'lash', 3)


def brows2(h, sk, m, r=.026):
    for s in (-1, 1): blob(chain([sk.at(s * a, v, .006) for a, v in ((.14, .275), (.27, .335), (.45, .400), (.62, .420), (.78, .370))], [r * .95, r * 1.12, r, r * .7, r * .2], 44), m, h, .006, 3, 'brow')


def fist(root, at, d, palm, side, m, mode='fist', size=1.12):
    d = V(d).normalized(); y = -V(palm); y = (y - d * d.dot(y)).normalized(); x = y.cross(d); q = empty('hand', at, parent=root); q.rotation_euler = H.Matrix((x, y, d)).transposed().to_euler(); q.scale = (size,) * 3; t = -side if d.z < 0 else side; A = [((0, 0, .055), (.054, .034, .055)), ((0, 0, .0), (.038, .034, .04))]
    for i, X in enumerate((-.042, -.014, .014, .042)):
        if mode == 'fist': A += chain([(X, .004, .085), (X, -.036, .108), (X, -.066, .080), (X, -.046, .044)], .0195, 14)
        else: c = .5 if mode == 'cup' else .22; A += chain([(X, 0, .09), (X * 1.45, -.020 * c, .135), (X * 1.75, -.075 * c, .175)], [.0195, .018, .0155], 14)
    A += chain([(-t * .046, -.008, .030), (-t * .060, -.048, .058), (-t * .016, -.082, .066)] if mode == 'fist' else [(-t * .042, -.006, .025), (-t * .082, -.030, .062), (-t * .096, -.052, .100)], [.023, .021, .0185], 14); blob(A, m, q, .0062, 4, 'hand'); return q


POSES = dict(      # elbow, wrist, hand direction, palm direction, hand mode; right hand of the picture is +x
    seer=((((-.40, .11, 1.20), (-.245, -.09, 1.045), (.62, -.45, -.25), (.2, .9, -.2), 'fist'), ((.385, .05, 1.17), (.43, -.10, .935), (.10, -.25, -1), (-1, 0, 0), 'fist'))), ember=((((-.385, .06, 1.17), (-.44, -.08, .935), (-.10, -.25, -1), (1, 0, 0), 'fist'), ((.41, -.02, 1.19), (.47, -.30, 1.335), (.15, -.55, .55), (-.1, -.3, 1), 'cup'))), vela=((((-.365, -.02, 1.20), (-.42, -.27, 1.34), (-.15, -.55, .55), (.1, -.3, 1), 'cup'), ((.355, .10, 1.21), (.215, -.07, 1.06), (-.62, -.45, -.25), (-.2, .9, -.2), 'fist'))))


def body2(root, who, suit, sleeve, glove, trouser, boot, sole, trim, fold=.004, fem=0):
    T = [((0, 0, 1.00), (.148, .115, .10)), ((0, 0, 1.13), (.130, .098, .11)), ((0, -.002, 1.27), (.188, .128, .13)), ((0, .030, 1.385), (.225, .115, .105)), ((0, .01, 1.52), (.076, .074, .10))]
    for s in (-1, 1):
        T += [((s * .090, -.058, 1.362), (.112, .082, .080)), ((s * .115, .015, 1.475), (.105, .066, .050)), ((s * .155, .02, 1.27), (.065, .10, .13))]; T += [((s * .038, -.092, z), (.036, .022, .030)) for z in (1.10, 1.165, 1.23)]
    if fem: T = [((0, 0, 1.00), (.150, .112, .10)), ((0, 0, 1.13), (.108, .086, .11)), ((0, -.002, 1.27), (.148, .108, .12)), ((0, .022, 1.385), (.185, .098, .095)), ((0, -.045, 1.345), (.140, .078, .070)), ((0, .008, 1.52), (.056, .056, .11))] + [((s * .095, .012, 1.455), (.090, .056, .046)) for s in (-1, 1)]
    k_ = .78 if fem else 1; t = blob(T, suit, root, .0088, 4, 'torso', fold=fold); hands = []
    for s, (e, w, d, pm, mode) in zip((-1, 1), POSES[who]):
        a, e, w = V((s * (.262 - .040 * fem), .008, 1.425)), V(e), V(w); blob(chain([a, a.lerp(e, .45), e], [.092 * k_, .080 * k_, .060 * k_], 24) + chain([e, e.lerp(w, .35), w], [.060 * k_, .066 * k_, .046 * k_], 24), sleeve, root, .0088, 4, 'arm', fold=fold * 1.6)
        blob(chain([e.lerp(w, .32), e.lerp(w, .6), w], [.077 * k_, .073 * k_, .058 * k_], 20), glove, root, .008, 4, 'gauntlet'); [blob([(tuple(e.lerp(w, k)), rr)], trim, root, .007, 2, 'band') for k, rr in ()]
        dirn = (w - e).normalized()
        for k, rr in ((.34, .076 * k_), (.95, .060 * k_)):
            c = e.lerp(w, k); q = empty('band', c, parent=root); q.rotation_euler = dirn.to_track_quat('Z', 'Y').to_euler(); o = H.tube([V((rr * math.cos(2 * math.pi * i / 20), rr * math.sin(2 * math.pi * i / 20), 0)) for i in range(20)], .0105, trim, q, 'band', 4); o.data.splines[0].use_cyclic_u = True
        hands.append(fist(root, w, d, pm, s, glove, mode, 1.12 - .16 * fem))
    for s, fx, fy, turn in ((-1, -.185, -.02, -24), (1, .185, .02, 24)):
        hip, kn, an = V((s * .082, 0, .965)), V((s * .142, -.035, .55)), V((fx, fy + .02, .13)); blob(chain([hip, hip.lerp(kn, .4), kn], [.108 - .008 * fem, .104 - .012 * fem, .074 - .012 * fem], 56) + chain([kn, kn.lerp(an, .3), an], [.074 - .012 * fem, .078 - .012 * fem, .052], 50), trouser, root, .009, 9, 'leg', fold=.003)
        blob(chain([kn.lerp(an, .22), kn.lerp(an, .45), an], [.090, .086, .068], 26), boot, root, .008, 4, 'shaft', fold=.003); q = empty('foot', (fx, fy, 0), (0, 0, turn), root)
        blob([((0, .025, .10), (.066, .074, .075)), ((0, -.055, .075), (.068, .090, .055)), ((0, -.120, .058), (.066, .070, .043))], boot, q, .008, 5, 'boot'); blob([((0, y, .020), (.076, .05, .022)) for y in (.065, .02, -.04, -.10, -.145)], sole, q, .008, 4, 'sole'); H.tube([V((-.066, .015, .125)), V((0, -.060, .150)), V((.066, .015, .125))], .012, trim, q, 'strap', 8)
        c = kn.lerp(an, .20); o = H.tube([c + V((.089 * math.cos(2 * math.pi * i / 24), .089 * math.sin(2 * math.pi * i / 24), 0)) for i in range(24)], .013, trim, root, 'top', 4); o.data.splines[0].use_cyclic_u = True
    lathe([(.158, 1.012), (.168, 1.016), (.168, 1.056), (.156, 1.060)], glove, parent=root, sy=.79, name='belt'); blob([((0, -.136, 1.036), (.040, .012, .030))], trim, root, .006, 2, 'buckle'); [blob([((s * .098, -.112, 1.012), (.032, .026, .040))], glove, root, .006, 3, 'pouch') for s in (-1, 1)]
    return t, hands


def project(o, root, pts, r, m, off=.002, name='line'):
    """Lay a line on the chest or back: pts are (x, z), seen from the front."""
    b = BVHTree.FromPolygons([v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons]); out = []
    for x, z in pts:
        h = b.ray_cast(V((x, -1, z)), V((0, 1, 0)))
        if h[0]: out.append(h[0] + V((0, -off, 0)))
    if len(out) > 1: H.tube(out, r, m, root, name, 5)


def sheet(f, nu, nv, m, root, th=.009, name='cloth'):
    vs = [f(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]; fs = [[i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1] for i in range(nu) for j in range(nv)]
    o = H.mesh(name, vs, fs, m, root); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = th; s.offset = 0; s.material_offset = 1 if isinstance(m, list) else 0; return o


def coat_tail(root, outer, inner, wind=.17):
    def f(u, t):
        a = math.radians(21 + 318 * u); k = .5 + .5 * math.cos(a - math.pi); r = .175 + .17 * t + (.030 * t) * math.sin(a * 8 + 2 * t); return V((r * math.sin(a) + wind * t ** 1.7 * (.4 + k), -r * .80 * math.cos(a) + .13 * k * t ** 1.3, 1.055 - .60 * t + .05 * t * t * math.sin(a * 3)))
    sheet(f, 120, 34, [outer, inner], root)


def cape(root, outer, inner, L=1.18):
    def f(u, t): u = 2 * u - 1; return V((.255 * u * (1 + .95 * t) + .25 * t ** 1.6, .085 + .055 * (1 - u * u) + .40 * t ** 1.25 + .050 * min(1, t * 2.5) * math.sin(u * 11 + 1.5 * t), 1.495 - .055 * u * u - L * t + .16 * t * t + .03 * t * math.sin(u * 6)))
    sheet(f, 130, 60, [outer, inner], root)


def glow(col, s): return material('glow', col, .4, emit=s)


def seer(root):
    """One eye is normal. The other one glows: it can see every 'what if'."""
    skin = material('skin', '#c98258', .45, .22, (.10, .04, .02), bump=('noise', 90, .08)); blush(skin, [((-.25, -.25, -.10), .15), ((.25, -.25, -.10), .15), ((0, -.46, -.08), .07)], '#b4553c', .35); hair = material('hair', '#5a2614', .36, sheen=.2, vary=.3); lash = material('lash', '#140c0a', .6)
    coat, lining = material('coat', '#1f5a4c', .62, sheen=.35, bump=('noise', 170, .35), vary=.12), material('lining', '#d98a1e', .55, sheen=.5); suit = material('suit', '#23262e', .6, bump=('noise', 200, .4)); lea = material('leather', '#5a3220', .38, coat=.35, bump=('noise', 60, .35), vary=.2); gold = material('gold', '#d8a03a', .24, metal=1); red = material('scarf', '#e8862a', .85, sheen=.8, bump=('knit', 40, .8)); g = glow('#ffb52e', 6)
    t, hd_ = body2(root, 'seer', suit, coat, lea, suit, lea, material('sole', '#1a1310', .7), gold)
    A = [((0, .012, 1.12), (.150, .108, .10)), ((0, .010, 1.27), (.205, .138, .13)), ((0, .040, 1.39), (.238, .118, .105))] + [((s * .10, -.052, 1.365), (.116, .088, .083)) for s in (-1, 1)] + [((s * .13, .015, 1.475), (.108, .070, .050)) for s in (-1, 1)]; blob(A, coat, root, .0088, 4, 'jacket', [H.ball(H.mat('#ffffff'), None, (0, -.20, 1.40), (.075, .17, .34), seg=48)], fold=.005); coat_tail(root, lining, coat)
    for s in (-1, 1): blob(chain([(s * .085, -.118, 1.49), (s * .105, -.146, 1.40), (s * .085, -.158, 1.28), (s * .070, -.142, 1.16)], [.026, .024, .020, .010], 34), coat, root, .007, 3, 'lapel')
    project(t, root, [(-.05 + .1 * i / 8, 1.40 - .30 * i / 8) for i in range(9)], .011, lea)
    blob([((s * .262, .008, 1.462), (.100, .098, .060), (0, s * 24, 0)) for s in (1,)], lea, root, .007, 3, 'pad'); blob([((.285, .005, 1.425), (.098, .096, .040), (0, 34, 0))], lea, root, .007, 3, 'pad2'); o = [H.ball(gold, root, (.262 + .07 * math.cos(a), -.085 + .02 * math.sin(a), 1.46 + .035 * math.sin(a)), .009, seg=16) for a in (.4, 1.5, 2.6)]
    for i, (z, r) in enumerate(((1.522, .118), (1.555, .108))): ring(root, z, r, r * .95, .032, red, 'scarf', .006)
    for dy, dz, L in ((0, 0, 1.0), (.05, -.10, .80)): blob([(p, (.016, .030, r * 1.2), (0, 0, 40)) for p, r in chain([(.07, .10 + dy, 1.53), (.24 * L, .20 + dy, 1.55 + dz * .4), (.44 * L, .26 + dy, 1.50 + dz), (.66 * L, .27 + dy, 1.56 + dz)], [.036, .048, .054, .050], 54)], red, root, .008, 4, 'tail')
    h = empty('head', (0, -.01, HC), (-3, 0, -6), root); h.scale = (HS,) * 3; hd, sk = head_mesh(h, skin, material('line', '#4a1d16', .6)); eyes2(h, (eye_material('#5b3a22'), glow_eye('#ffb01f')), skin, lash); brows2(h, sk, hair)
    scar = material('scar', '#e8a888', .5, .2); H.tube([sk.at(.42, v, .001) for v in (.62, .52, .42, .34)], [.002, .007, .007, .003], scar, h, 'scar', 5); H.tube([sk.at(.40, v, .001) for v in (-.16, -.24, -.33)], [.003, .007, .002], scar, h, 'scar', 5); groom(h, hd, hair, '#5a2614', (.42, .95, .30), .60, .190)


def glow_eye(col):
    m = eye_material(col); n = m.node_tree.nodes; k = m.node_tree.links.new; b = n['Principled BSDF']; r = [x for x in n if x.type == 'VALTORGB'][0]; ac = [x for x in n if x.type == 'MATH' and x.operation == 'ARCCOSINE'][0]
    e = n.new('ShaderNodeValToRGB'); k(ac.outputs[0], e.inputs[0]); E = e.color_ramp.elements; E[0].color = (0, 0, 0, 1); E[1].color = (0, 0, 0, 1); [setattr(E.new(p), 'color', c) for p, c in ((.20, (0, 0, 0, 1)), (.24, lin(col)), (.55, lin(col)), (.62, (0, 0, 0, 1)))]; k(e.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.5; return m


def groom(h, hd, m, cap_col, sweep, lift, length, n=70000):
    def scalp(p):
        L = np.linalg.norm(p, axis=1); v = np.arcsin(p[:, 2] / L); u = np.abs(np.arctan2(p[:, 0], -p[:, 1])); line = np.interp(u, [0, .35, .85, 1.12, 1.32, 1.42, 1.75, 1.95, 3.2], [.74, .80, .72, .40, -.02, .05, .30, -.10, -.55]); side = np.interp(u, [.9, 1.3], [1, .42]) + .5 * np.clip((v - .75) / .3, 0, 1); return np.clip((v - line) / .09, 0, 1) * np.clip(side, .35, 1)
    fur(hd, None, n, length, cap_col, m, h, seed=7, keep=scalp, rad=.0021, comb=True, sweep=sweep, lift=lift); me = hd.data; c = material('cap', cap_col, .8); me.materials.append(c); i = len(me.materials) - 1; pts = np.array([q.center for q in me.polygons]); ok = scalp(pts) > .30
    for q, y in zip(me.polygons, ok):
        if y: q.material_index = i


def flame_mat(name, z0, z1, s=3.0, cols=('#fff3b8', '#ffb01e', '#ff5a0c', '#c81e08')):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; k = m.node_tree.links.new; n.clear(); o = n.new('ShaderNodeOutputMaterial'); e = n.new('ShaderNodeEmission'); g = n.new('ShaderNodeNewGeometry'); sp = n.new('ShaderNodeSeparateXYZ'); k(g.outputs['Position'], sp.inputs[0]); mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = z0; mr.inputs['From Max'].default_value = z1; k(sp.outputs['Z'], mr.inputs[0]); lw = n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .55; k(lw.outputs['Facing'], ad.inputs[0]); k(mr.outputs[0], ad.inputs[2])
    r = n.new('ShaderNodeValToRGB'); k(ad.outputs[0], r.inputs[0]); E = r.color_ramp.elements; E[0].color = lin(cols[0]); E[1].color = lin(cols[3]); E[1].position = 1; E.new(.30).color = lin(cols[1]); E.new(.66).color = lin(cols[2]); k(r.outputs[0], e.inputs[0]); e.inputs[1].default_value = s; k(e.outputs[0], o.inputs[0]); return m


def ember(root):
    """His hair is a living fire. When it goes out, so does his power."""
    skin = material('skin', '#8a4a30', .42, .2, (.10, .04, .02), bump=('noise', 90, .08)); lash = material('lash', '#140c0a', .6); suit = material('suit', '#1c1d24', .5, bump=('noise', 200, .4)); arm = material('armour', '#33363f', .34, metal=.75, bump=('noise', 26, .25), vary=.2); dark = material('dark', '#17181d', .5, bump=('noise', 90, .4)); cop = material('copper', '#c9672e', .28, metal=1); g = glow('#ff5a08', 2.6)
    t, hands = body2(root, 'ember', suit, suit, arm, suit, arm, dark, cop)
    pl = blob([((s * .092, -.066, 1.365), (.122, .088, .088)) for s in (-1, 1)] + [((0, -.03, 1.29), (.186, .118, .07)), ((0, .045, 1.38), (.235, .115, .11))], arm, root, .008, 3, 'plate', [H.ball(H.mat('#ffffff'), None, (0, -.05, 1.56), (.13, .20, .11), seg=48)])
    for s in (-1, 1):
        for k, (dx, z, rr) in enumerate(((0, 1.462, .108), (.030, 1.415, .098), (.050, 1.370, .086))): blob([((s * (.262 + dx), .006, z), (rr, rr * .98, .046), (0, s * (22 + 12 * k), 0))], arm, root, .007, 3, 'pauldron')
        project(pl, root, [(s * x, z) for x, z in ((.055, 1.385), (.110, 1.412), (.165, 1.430))], .0055, g); project(pl, root, [(s * x, z) for x, z in ((.012, 1.310), (.016, 1.280), (.030, 1.255))], .0055, g); project(t, root, [(s * x, z) for x, z in ((.070, 1.20), (.062, 1.14), (.074, 1.08))], .0050, g)
    H.ball(cop, root, (0, -.150, 1.362), (.042, .020, .042), seg=48); H.ball(glow('#ff9a20', 3), root, (0, -.165, 1.362), (.027, .014, .027), seg=48); lathe([(.092, 1.485), (.118, 1.49), (.128, 1.535), (.114, 1.555), (.100, 1.55)], arm, parent=root, sy=.95, name='collar')
    h = empty('head', (0, -.01, HC), (-2, 0, 5), root); h.scale = (HS,) * 3; hd, sk = head_mesh(h, skin, material('line', '#32120c', .6)); eyes2(h, (glow_eye('#ff8a1c'), glow_eye('#ff8a1c')), skin, lash); brows2(h, sk, flame_mat('browfire', 1.70, 2.3, 1.4)); rng = np.random.default_rng(11); F = []
    for i in range(54):
        u = rng.uniform(-math.pi, math.pi); au = abs(u); base = np.interp(au, [0, .8, 1.2, 1.5, 3.2], [.70, .66, .42, .40, -.25]); v = min(1.5, base + rng.random() ** 1.3 * (1.5 - base)); a = sk.at(u, v, -.035); L = (.20 + .27 * max(0, math.sin(v))) * rng.uniform(.7, 1.15); d = (dirv(u, v) * .45 + V((.16, .34, .95))).normalized(); w = V((rng.normal(0, .05), rng.normal(0, .04), 0)); F += chain([a, a + d * L * .4 + w, a + d * L * .75 - w * .5 + V((.02, .02, .05)), a + d * L + V((.04, .06, .14))], [.062, .058, .032, .002], 26)
    F += [((0, .06, .13), (.375, .375, .345))]; cutter = H.ball(H.mat('#ffffff'), None, (0, -.36, -.10), (.50, .36, .45), seg=64); fl = blob(F, flame_mat('hairfire', 1.93, 2.38, 1.35), h, .0105, 3, 'firehair', [cutter]); fl.visible_shadow = False
    L = light('POINT', (0, 0, 0), 9, '#ff8a30', .12); L.parent = root; L.location = (0, .02, 2.28); w = V(POSES['ember'][1][1]) + V((.015, -.075, .115)); B = []
    for i in range(12): a = i * 2.4; r0 = .045 * math.sqrt(i / 12); hgt = .27 * (1 - .55 * i / 12); B += chain([w + V((r0 * math.cos(a), r0 * math.sin(a), 0)), w + V((r0 * 1.7 * math.cos(a), r0 * 1.7 * math.sin(a), hgt * .4)), w + V((r0 * .8 * math.cos(a + .6) + .01, r0 * .8 * math.sin(a + .6), hgt * .8)), w + V((.022, .01, hgt))], [.026, .034, .018, .0015], 22)
    b = blob(B, flame_mat('handfire', w.z, w.z + .27, 1.5), root, .0075, 3, 'handfire'); b.visible_shadow = False; p = light('POINT', (0, 0, 0), 9, '#ff8a30', .08); p.parent = root; p.location = w + V((0, -.02, .12)); [H.ball(glow('#ff8a20', 5), root, (rng.uniform(-.75, .75), rng.uniform(-.4, .4), rng.uniform(.9, 2.6)), rng.uniform(.003, .008), seg=8) for _ in range(46)]


def galaxy(name, base='#120a3a', em=.9, stars=90):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; k = m.node_tree.links.new; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .42; b.inputs['Sheen Weight'].default_value = .3; tc = n.new('ShaderNodeTexCoord'); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 3.2; t.inputs['Detail'].default_value = 5; t.inputs['Distortion'].default_value = 1.1; k(tc.outputs['Object'], t.inputs['Vector']); r = n.new('ShaderNodeValToRGB'); k(t.outputs[0], r.inputs[0]); E = r.color_ramp.elements; E[0].position = .30; E[0].color = lin(base); E[1].position = .80; E[1].color = lin('#43d6ff')
    for p, c in ((.46, '#2a1a8a'), (.58, '#8a2bd0'), (.68, '#ff4fa8')): E.new(p).color = lin(c)
    vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = stars; k(tc.outputs['Object'], vo.inputs['Vector']); st = n.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = .16; st.inputs['From Max'].default_value = .08; k(vo.outputs['Distance'], st.inputs[0]); mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['B'].default_value = (5, 5, 5.5, 1); k(st.outputs[0], mx.inputs['Factor']); k(r.outputs[0], mx.inputs['A']); k(r.outputs[0], b.inputs['Base Color']); k(mx.outputs['Result'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = em; return m


def vela(root):
    """The night sky lives in her hair and cape. She can hold a whole world in one hand."""
    skin = material('skin', '#a5623f', .42, .2, (.10, .04, .02), bump=('noise', 90, .06)); blush(skin, [((-.24, -.27, -.09), .14), ((.24, -.27, -.09), .14)], '#c0503f', .30); lash = material('lash', '#0d0a14', .6); suit = material('suit', '#e7e9f2', .42, sheen=.2, bump=('noise', 200, .3)); dark = material('navy', '#1d1f4d', .45, coat=.3, bump=('noise', 90, .3)); gold = material('gold', '#e0ae4c', .22, metal=1); sky = galaxy('sky', em=.55); g = glow('#58d8ff', 2.4)
    t, hands = body2(root, 'vela', suit, suit, dark, suit, dark, material('sole', '#12132e', .7), gold, fold=.002, fem=1); cape(root, material('cape', '#1a1c48', .55, sheen=.5), sky)
    v = blob([((0, -.004, 1.27), (.156, .114, .10)), ((0, .024, 1.38), (.186, .102, .095)), ((0, -.047, 1.342), (.146, .083, .072))], dark, root, .008, 4, 'vest', [H.ball(H.mat('#ffffff'), None, (0, -.12, 1.50), (.12, .20, .12), seg=48)])
    lathe([(.066, 1.485), (.086, 1.49), (.092, 1.555), (.080, 1.585), (.068, 1.58)], dark, parent=root, sy=1, name='collar')
    for s in (-1, 1): blob([((s * .215, .006, 1.462), (.082, .080, .040), (0, s * 24, 0))], gold, root, .006, 3, 'pad'); project(v, root, [(s * x, z) for x, z in ((.020, 1.30), (.070, 1.325), (.120, 1.375))], .0050, g); project(t, root, [(s * x, z) for x, z in ((.075, 1.17), (.055, 1.12), (.066, 1.06))], .0045, g)
    q = star(gold, root); h = empty('head', (0, -.01, HC - .01), (-3, 0, 4), root); h.scale = (HS * .95,) * 3; hd, sk = head_mesh(h, skin, material('line', '#4a1a1c', .6), 1, material('lips', '#a03a44', .35, .2, coat=.3)); eyes2(h, (eye_material('#1fa8d8'), eye_material('#1fa8d8')), skin, lash, 30, 30, 8); hair = material('hair', '#1b1140', .34, sheen=.3, vary=.3); brows2(h, sk, hair, .017)
    groom(h, hd, hair, '#1b1140', (.10, .95, .35), .12, .20, 60000); hx = galaxy('hairsky', em=.8, stars=34); rng = np.random.default_rng(3); C = [((0, .36, .34), (.12, .11, .12))]; A = V((0, .37, .36))
    for i in range(24):
        a = 2 * math.pi * i / 24 * 2.4; o = V((.075 * math.cos(a), .05 * math.sin(a), .075 * math.sin(a))); L = rng.uniform(.8, 1.12); f = V((rng.normal(0, .05), rng.normal(0, .04), rng.normal(0, .07))); C += chain([A + o * .7, A + o * 1.7 + V((.14, .20, .16)) * L + f * .3, A + o * 2.6 + V((.44, .33, .10)) * L + f, A + o * 2.3 + V((.78, .34, -.10)) * L + f * 1.6, A + o * 1.0 + V((1.12, .30, .06)) * L + f * 2.2], [.050, .070, .066, .046, .003], 52)
    blob(C, hx, h, .0125, 3, 'tail'); o = H.tube([A + V((.115 * math.cos(b), -.01 + .02 * math.sin(b), .115 * math.sin(b))) for b in [2 * math.pi * i / 20 for i in range(20)]], .022, gold, h, 'tie', 4); o.data.splines[0].use_cyclic_u = True
    w = V(POSES['vela'][0][1]) + V((-.035, -.09, .235)); sea = material('planet', '#1c7fd0', .3, coat=.6, emit=.12); H.ball(sea, root, w, .082, seg=64); land = material('land', '#4fb04a', .8, emit=.08); [blob([(tuple(w + dirv(u, v_) * .077), (a_, a_, a_))], land, root, .005, 2, 'land') for u, v_, a_ in ((-.3, .3, .026), (.0, .15, .020), (.5, -.3, .026), (-.7, -.4, .022), (.9, .5, .024), (.35, .75, .020), (-.15, -.8, .022))]
    for rr, tt in ((.128, .0042), (.142, .0026)): o = H.tube([w + H.Matrix.Rotation(math.radians(24), 3, 'Y') @ V((rr * math.cos(b), rr * math.sin(b), 0)) for b in [2 * math.pi * i / 36 for i in range(36)]], tt, glow('#ffd98a', 1.6), root, 'orbit', 4); o.data.splines[0].use_cyclic_u = True
    p = light('POINT', (0, 0, 0), 5, '#6fd0ff', .08); p.parent = root; p.location = w + V((.03, -.12, -.04))


def star(m, root):
    o = H.star(m, root, (0, -.150, 1.352), .030); return o


SET = dict(seer=(seer, '#5a6f8f', '#ffd9a8', '#ffb45e', '#7fb0ff'), ember=(ember, '#3a2a3c', '#ffd0a0', '#ff7a30', '#6f8cff'), vela=(vela, '#4a3f86', '#ffe9d8', '#ff8fc8', '#6fc8ff'))


def stage2(col, key, r1, r2):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = lin(col); b.inputs[1].default_value = .30; m = material('back', col, .85, bump=('noise', 4, .2)); n = 24
    Q = [(-7, 0)] + [(3.0 + 3 * math.sin(math.pi / 2 * i / n), 3 - 3 * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)] + [(6.0, 14)]; H.mesh('cyc', [V((x, y, z)) for y, z in Q for x in (-16, 16)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(Q) - 1)], m)
    light('AREA', (-1.7, -3.5, 2.7), 330, key, 1.2, (0, 0, 1.45)); light('AREA', (2.8, -3.2, 1.6), 38, '#c8d8ff', 2.4, (0, 0, 1.3)); light('AREA', (2.2, 1.7, 2.9), 330, r1, .8, (0, 0, 1.4)); light('AREA', (-2.3, 1.7, 2.3), 260, r2, .8, (0, 0, 1.3)); light('AREA', (0, 2.2, .7), 120, r1, 1.6, (0, 5.5, 2.6))


if __name__ == '__main__':
    who, out = sys.argv[1:3]; W, Hh = map(int, (sys.argv[3] if len(sys.argv) > 3 else '900x1200').split('x')); smp = int(sys.argv[4]) if len(sys.argv) > 4 else 48; view = sys.argv[5] if len(sys.argv) > 5 else 'full'
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    t = time.time(); s = bpy.context.scene; f, *c = SET[who]; stage2(*c); root = empty(who, (0, 0, 0), (0, 0, dict(seer=16, ember=-10, vela=10)[who])); f(root); tb = time.time() - t
    if view == 'full': camera((-.15, -7.4, .80), (.06, 0, 1.19), 62, 7.2)
    else: camera((-.25, -5.2, 1.70), (.03, 0, 1.80), 118, 4.9)
    s.camera.data.dof.aperture_fstop = 1.6; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, Hh, 100; r.image_settings.file_format = 'PNG'; r.filepath = out; r.engine = 'CYCLES'; s.cycles.samples = smp; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = -.15
    bpy.ops.render.render(write_still=True); print(who, 'build', round(tb, 1), 'total', round(time.time() - t, 1), 's')
