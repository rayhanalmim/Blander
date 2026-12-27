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
def setup():
    c = pp.CAST["boy"]; c.pop("own", None); c.update(age=.185, race=(0, 0, 1), skin="young_caucasian_male2", light=LIGHT, eye=.45, eyes=.14, eyer=.08, nose=.05, skull=1, head=1.34, hair="short02", brows="eyebrow012", mood={"mouth-corner-puller": .15}, shape={**ZERO, "head-round": .25, "nose-point-up": .3, "nose-scale-vert-decr": .2, "l-cheek-volume-incr": .3, "r-cheek-volume-incr": .3, "torso-scale-depth-decr": .45, "chin-width-incr": .2}); c["paint"].pop("messy", None)
setup()
LOOK = dict(skin=dict(tint=TINT, creases=.2, rough=.42, lids=1., flush=1.5), eye=("#2a1206", "#a5642a"), hair=("#120b08", "#3f281b"), line=dict(hi=1.95, side=.35), brow=dict(thick=.10, L=.32, z=.58, arch=.10, n=460, r=.0085))
def fringe(L=1.7):   # soft hair that falls over his forehead, wild on top
    def f(G, N_, rg):
        n = len(G); x, y, z = G.T; top = np.clip((z - 1.4) / 1.6, 0, 1); fr = np.clip((1.9 - y) / 1.6, 0, 1); D = N_ * .55 + np.stack([.35 * np.sign(x) * (1 - fr) + .30 * fr, -.95 * fr * top + .55 * (1 - fr), -.35 * (1 - top) + .10 * top], 1) + rg.normal(0, .13, (n, 3)); l = L * rg.uniform(.75, 1.15, n) * (1 - .25 * fr * (1 - top)) * (1 - .45 * (1 - fr) * (1 - top)); return D, l, np.full(n, .95), np.full(n, .05), rg.uniform(.6, 1.4, n), .16 + .22 * top * rg.uniform(.5, 1.3, n)
    return f
def kidhead(P, md, t, face=True, look=(0., 0.)):
    r = P["rig"]
    for o in P["all"]:
        if any(k in o.name for k in ("short02", "eyebrow")): o.hide_render = True; o.scale = (0, 0, 0)
        if "eyelash" in o.name: o.scale = (0, 0, 0); o.hide_render = True
    flat_robe(P)
    if "hair6" not in P:
        keep = [b.matrix_basis.copy() for b in r.pose.bones]; W = r.matrix_world.copy(); pp.mood(P, {}); bpy.context.view_layer.update(); X, T = evald(P["body"]); M = headframe(P); q = tohead(X, M); near = (np.abs(q) < 6).all(1); T = T[near[T].all(1)]; P["hair6"] = keptS("boyhair4", lambda: grow(q, T, scalp(q, **LOOK["line"]), fringe(), 46000, 1300, 14, 4, clump=.62, wild=.09)); skin5(P, **LOOK["skin"]); eyes5(P, *LOOK["eye"]); c6.scalemask(P, False)
    k = {a.replace("_", "-"): v for a, v in md.items()}; b = (t * .37 + .15) % 1; bl = math.exp(-((b - .5) / .022) ** 2)
    if bl > .05: k["eye-left-closure"] = k["eye-right-closure"] = max(bl, k.get("eye-left-closure", 0))
    pp.mood(P, k); bpy.context.view_layer.update(); M = headframe(P); m = m_strand(*LOOK["hair"]); lay_hair(P, P["hair6"], m, .0095, "hair6", M); X, T = evald(P["body"]); q = tohead(X, M); near = (np.abs(q) < 6).all(1); T = T[near[T].all(1)]; face and brows(q, T, m, M, **LOOK["brow"]); gaze(P, look, M); face and plait(M, m)
def plait(M, m):   # the thin plait of a royal child, of real hair, with golden rings
    s = M.to_scale()[0]; C_ = [Vector((-2.75 - .10 * math.sin(u * 3.), 2.3 + .3 * u, 1.1 - 4.3 * u)) for u in np.linspace(0, 1, 40)]; rg = np.random.default_rng(2); S = []
    for q in range(3):
        for i in range(420): a, r = rg.uniform(0, TAU), .17 * math.sqrt(rg.random()); S.append([tuple(p + Vector((math.cos(j * .95 + q * 2.09) * .17 + math.cos(a) * r, math.sin(j * .95 + q * 2.09) * .17 + math.sin(a) * r, 0))) for j, p in enumerate(C_)])
    S = np.array(S, np.float32); curves("plait", S, np.full(S.shape[:2], .0095), m, M); R = M.to_3x3().normalized()
    for i in (4, 34): p = M @ C_[i]; cord([tuple(p + (R @ Vector((math.cos(a), math.sin(a), 0))) * .38 * s) for a in np.linspace(0, TAU, 24)], .085 * s, m_gold(.15), "ring", 10)
def drape(P):   # the clothes and the body without the head, to lay the collar on them
    from mathutils.bvhtree import BVHTree; V_, F_ = [], []; M = headframe(P) if P["c"].get("age", 1) < .3 else None
    for o in P["all"]:
        if o.type != "MESH" or any(k in o.name for k in ("hair", "short0", "bob", "long0", "eye", "teeth", "tongue", "shoes", "brow")): continue
        X, T = evald(o)
        if M is not None and o == P["body"]: q = tohead(X, M); T = T[~(q[T][:, :, 2] > -4.1).any(1)]
        n = len(V_); V_ += [tuple(map(float, v)) for v in X]; F_ += [tuple(int(i) + n for i in t) for t in T]
    return BVHTree.FromPolygons(V_, F_)
