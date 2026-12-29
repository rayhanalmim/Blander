"""The small king of film 4 with a real face: a boy of nine with real skin, eyes and hair (MakeHuman, CC0; hair, eyes and paint are ours).
kidhead() has the same words as the one in king.py. Nobody real is copied."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../troy"))
import people as pp
from real5 import *
import cast6 as c6
from giza import m_gold
from cat import cord
TINT = (1., .93, .87); LIGHT = 1.0   # his skin: light, a little warm from the sun
def flat_robe(P):   # the linen falls straight down over his chest
    for o in P["all"]:
        if "kimono" in o.name and "flat6" not in o:
            o["flat6"] = 1; z = [v.co.z for v in o.data.vertices]; z0, z1 = min(z), max(z); h = z1 - z0; f = [v for v in o.data.vertices if v.co.y < 0 and abs(v.co.x) < .11]; hi = [v.co.y for v in f if .66 < (v.co.z - z0) / h < .74]; lo = sorted(hi)[len(hi) // 5] if hi else None
            for v in o.data.vertices:
                k = (v.co.z - z0) / h
                if lo is not None and .52 < k < .92 and v.co.y < lo * .86 and abs(v.co.x) < .17: v.co.y = lo * .86 + (v.co.y - lo * .86) * .25
def setup():   # a real child's head: brows on the middle line, large round eyes, a small compact lower face
    c = pp.CAST["boy"]; c.pop("own", None); c.update(age=.180, race=(0, .10, .90), weight=.42, skin="young_caucasian_male2", light=LIGHT, eye=.30, eyes=.22, eyer=.14, nose=.0, skull=.5, head=1.32, hair="short02", brows="eyebrow012", mood={"mouth-corner-puller": .3}, shape={**ZERO, "torso-scale-depth-decr": .5, "head-oval": .3, "chin-width-decr": .15, "nose-scale-horiz-decr": .15, "nose-scale-vert-decr": .15, "mouth-angles-up": .55, "mouth-scale-horiz-incr": .1}); c["paint"].pop("messy", None)
    if os.environ.get("KID"): d = eval(os.environ["KID"]); c["shape"].update(d.pop("shape", {})); c.update(d)
setup()
LOOK = dict(skin=dict(tint=TINT, creases=0., pores=.35, rough=.46, lids=1., flush=.5, young=.34), eye=("#1c0d05", "#7a4418"), hair=("#0e0806", "#33201a"), line=dict(hi=1.80, side=.15), brow=dict(thick=.095, L=.24, z=.66, arch=.07, n=420, r=.0062, inn=.44, out=1.42, tilt=.15, taper=.35))
def posed(b):   # where every point of the skin is now, also the hidden ones
    L = [m for m in b.modifiers if m.type in ("MASK", "SUBSURF") and m.show_viewport]; [setattr(m, "show_viewport", False) for m in L]; bpy.context.view_layer.update(); X, _ = evald(b); [setattr(m, "show_viewport", True) for m in L]; bpy.context.view_layer.update(); return X
def blush(P):   # soft red on the cheeks, the nose and the ears, and the lips of a child (kept on the skin, so it follows every face)
    c6.scalemask(P, False); b = P["body"]; a = b.data.color_attributes.get("scale"); n = len(b.data.vertices); M = headframe(P); q = tohead(posed(b), M); g = lambda c, r: np.exp(-(((np.abs(q[:, 0]) - c[0]) / r[0]) ** 2 + ((q[:, 2] - c[1]) / r[1]) ** 2)) * (q[:, 1] < 2.2); v = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get("color", v); v = v.reshape(-1, 4)
    if len(v) != len(q): print("blush: sizes", len(v), len(q)); return
    z0 = LIP[0]; w = np.clip(1 - np.abs(q[:, 0]) / LIP[1], 0, 1); hh = LIP[2] * w ** .55 + 1e-4; v[:, 0] = np.clip(g((1.35, -1.05), (.72, .55)) + .25 * g((0, -.95), (.30, .28)), 0, 1); v[:, 2] = np.clip((1.12 - np.abs(q[:, 2] - z0) / hh) / .35, 0, 1) * (w > 0) * (q[:, 1] < .6); v[:, 1] = np.exp(-((np.abs(q[:, 0]) - 1.) / .62) ** 2 - ((q[:, 2] - .12) / .42) ** 2) * (q[:, 1] < 1.6); a.data.foreach_set("color", v.ravel())
LIP = (-1.98, .60, .20)
def fringe(L=1.12):   # a short boy's cut: close at the sides, a little longer and wild on top, brushed up and to one side
    def f(G, N_, rg):
        n = len(G); x, y, z = G.T; top = np.clip((z - 1.2) / 1.5, 0, 1); fr = np.clip((1.9 - y) / 1.3, 0, 1); D = N_ * (.20 + .12 * top)[:, None] + np.stack([.75 * top + .10 * np.sign(x) * (1 - top), .55 * (1 - fr) - .55 * fr * top, .10 * top - .85 * (1 - top)], 1) + rg.normal(0, .10, (n, 3)); l = L * (.26 + .86 * top) * rg.uniform(.85, 1.12, n); return D, l, .35 + .35 * (1 - top), np.full(n, .05), rg.uniform(.6, 1.4, n), .07 + .20 * top * rg.uniform(.5, 1.3, n)
    return f
def kidhead(P, md, t, face=True, look=(0., 0.)):
    r = P["rig"]
    for o in P["all"]:
        if any(k in o.name for k in ("short02", "eyebrow")): o.hide_render = True; o.scale = (0, 0, 0)
        if "eyelash" in o.name:   # fine, light lashes of a boy: never like make-up
            o.scale = (1, 1, 1); o.hide_render = not face
            if "thin6" not in o:
                o["thin6"] = 1
                for m in o.data.materials:
                    if not m: continue
                    nt = m.node_tree; u = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); a = u.inputs[0].links[0].from_socket; mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .30; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(a, mx.inputs[2]); nt.links.new(mx.outputs[0], u.inputs[0])
    flat_robe(P)
    if "hair6" not in P:
        keep = [b.matrix_basis.copy() for b in r.pose.bones]; W = r.matrix_world.copy(); pp.mood(P, {}); bpy.context.view_layer.update(); X, T = evald(P["body"]); M = headframe(P); q = tohead(X, M); near = (np.abs(q) < 6).all(1); T = T[near[T].all(1)]; P["hair6"] = keptS("boyhair10", lambda: grow(q, T, scalp(q, **LOOK["line"]), fringe(), 46000, 1300, 14, 4, clump=.72, wild=.05)); skin5(P, **LOOK["skin"]); eyes5(P, *LOOK["eye"]); blush(P)
    k = {a.replace("_", "-"): v for a, v in md.items()}; import life; bl = 1 - life.lid(t, 5); e = life.eyes(t, 5); look = (look[0] + 9 * e[0], look[1] + 6 * e[1]); k["eyebrows-left-up"] = min(1.1, k.get("eyebrows-left-up", 0) + .30 * k.get("mouth-open", 0) + .14 * max(0, e[1])); k["eyebrows-right-up"] = min(1.1, k.get("eyebrows-right-up", 0) + .24 * k.get("mouth-open", 0) + .14 * max(0, e[1]))
    if bl > .05: k["eye-left-closure"] = k["eye-right-closure"] = max(bl, k.get("eye-left-closure", 0))
    pp.mood(P, k); bpy.context.view_layer.update(); M = headframe(P); m = m_strand(*LOOK["hair"]); lay_hair(P, P["hair6"], m, .0095, "hair6", M); X, T = evald(P["body"]); q = tohead(X, M); near = (np.abs(q) < 6).all(1); T = T[near[T].all(1)]; face and brows(q, T, m, M, **LOOK["brow"]); gaze(P, look, M); face and plait(M, m)
def plait(M, m):   # the thin plait of a royal child, of real hair, with golden rings and a loose end
    s = M.to_scale()[0]; U = np.linspace(0, 1, 60); W = lambda u: .150 * (1 - .35 * u) if u < .90 else .10 + .9 * (u - .90); C_ = [Vector((-2.38 - .42 * math.sin(min(1, u * 2.2) * math.pi / 2) + .22 * u * u, 2.15 - .35 * u, 1.25 - 4.7 * u)) for u in U]; rg = np.random.default_rng(2); S = []
    for q in range(3):
        for i in range(420):
            a, r = rg.uniform(0, TAU), math.sqrt(rg.random()); ph = q * TAU / 3; S.append([tuple(p + Vector((W(u) * (1.15 * math.cos(j * .62 + ph) + .85 * r * math.cos(a)), W(u) * (.62 * math.sin(2 * (j * .62 + ph)) + .85 * r * math.sin(a)), 0))) for j, (u, p) in enumerate(zip(U, C_))])
    S = np.array(S, np.float32); curves("plait", S, np.full(S.shape[:2], .0095), m, M); R = M.to_3x3().normalized()
    for i in (3, 53): p = M @ C_[i]; cord([tuple(p + (R @ Vector((math.cos(a), math.sin(a), 0))) * (.31 if i < 9 else .23) * s) for a in np.linspace(0, TAU, 24)], .06 * s, m_gold(.15), "ring", 10)
def drape(P):   # the clothes and the body without the head, to lay the collar on them
    from mathutils.bvhtree import BVHTree; V_, F_ = [], []; M = headframe(P) if P["c"].get("age", 1) < .3 else None
    for o in P["all"]:
        if o.type != "MESH" or any(k in o.name for k in ("hair", "short0", "bob", "long0", "eye", "teeth", "tongue", "shoes", "brow")): continue
        X, T = evald(o)
        if M is not None and o == P["body"]: q = tohead(X, M); T = T[~(q[T][:, :, 2] > -4.1).any(1)]
        n = len(V_); V_ += [tuple(map(float, v)) for v in X]; F_ += [tuple(int(i) + n for i in t) for t in T]
    return BVHTree.FromPolygons(V_, F_)
