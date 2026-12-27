"""Biscuit. One cat, every size: a kitten in a hand, or the biggest cat of all time. Shapes, fur and eyes are our own.
She looks to -y, z is up, her head is about 0.25 wide. cat(at, rz, s, pose, ...) puts her into the picture."""
from stage import *; from stage import _m; from clay import *
import clay
HZ = {}   # skins that are made already
HEAD = {"sphinx": (0, -.13, .47), "sit": (0, -.05, .56), "stand": (0, -.38, .50), "sleep": (.02, -.20, .185), "nap": (0, -.30, .235), "pounce": (0, -.50, .34), "arms": (0, -.05, .44)}
def body_f(pose, kid, ph_=0.):   # the shape of the body without the head
    f = 1. - .10 * kid   # a kitten is softer and rounder
    def tail(p, L, r=.034): return way(p, L, np.linspace(r * 1.15, r * .85, len(L)), .03)
    def g(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); H_ = HEAD[pose]
        if pose == "sphinx":
            d = egg(p, (0, .32, .17), (.150, .33, .155)); d = sm(d, egg(x, (.115, .50, .135), (.080, .16, .125)), .06); d = sm(d, egg(p, (0, .02, .23), (.118, .14, .18)), .10); d = sm(d, limb(p, (0, .0, .30), H_, .098, .088), .07); d = sm(d, limb(x, (.088, .06, .16), (.085, .02, .05), .062, .052), .05); d = sm(d, limb(x, (.085, .02, .048), (.082, -.40, .042), .048, .040), .03); d = sm(d, egg(x, (.082, -.43, .042), (.052, .062, .040)), .025); d = sm(d, egg(x, (.165, .30, .035), (.045, .10, .034)), .03); d = sm(d, tail(p, [(0, .62, .10), (.14, .74, .05), (.30, .66, .04), (.36, .46, .04), (.33, .28, .04)]), .05); paws = (.082, -.43)
        elif pose in ("sleep", "nap"):
            d = egg(p, (0, .28, .145), (.158, .33, .140)); d = sm(d, egg(x, (.115, .46, .115), (.075, .15, .105)), .06); d = sm(d, egg(p, (0, .0, .14), (.125, .15, .125)), .10); d = sm(d, limb(p, (0, .0, .16), H_, .10, .085), .08); d = sm(d, limb(x, (.085, .02, .045), (.070, -.30 if pose == "sleep" else -.40, .040), .045, .038), .03); d = sm(d, egg(x, (.070, -.33 if pose == "sleep" else -.43, .040), (.048, .055, .037)), .025); d = sm(d, tail(p, [(0, .58, .08), (.16, .66, .045), (.29, .52, .04), (.30, .30, .04), (.24, .08, .04), (.20, -.08, .04)]), .05); paws = (.070, -.35)
        elif pose in ("sit", "arms"):
            d = egg(p, (0, .19, .16), (.150, .17, .155)); d = sm(d, limb(p, (0, .16, .18), (0, .02, .36), .135, .100), .08); d = sm(d, egg(x, (.115, .10, .095), (.070, .13, .090)), .05); d = sm(d, limb(p, (0, .02, .36), H_, .095, .085), .06); d = sm(d, limb(x, (.066, -.02, .30), (.060, -.075, .05), .052, .038), .05); d = sm(d, egg(x, (.060, -.10, .036), (.044, .056, .036)), .025); d = sm(d, egg(x, (.130, -.02, .033), (.040, .085, .032)), .03); d = sm(d, tail(p, [(0, .33, .06), (.17, .33, .04), (.25, .18, .04), (.23, .0, .04), (.13, -.14, .045)]), .05); paws = (.060, -.12)
        else:   # stand, walk, pounce
            lo = .0 if pose == "stand" else -.09; w = lambda q: .13 * math.sin(ph_ + q); l = lambda q: .05 * max(0., math.cos(ph_ + q)); d = egg(p, (0, .10, .33 + lo), (.118, .32, .125)); d = sm(d, egg(p, (0, -.14, .34 + lo), (.112, .15, .135)), .09); d = sm(d, egg(p, (0, .32, .34 + lo), (.115, .14, .128)), .08); d = sm(d, limb(p, (0, -.20, .38 + lo), H_, .098, .085), .07)
            for s, q, y0, kn in ((1, 0, -.18, .02), (-1, math.pi, -.18, .02), (1, math.pi * .9, .33, .07), (-1, -.1 * math.pi, .33, .07)):
                y1 = y0 + w(q) - (.10 if pose == "pounce" and y0 < 0 else -.05 if pose == "pounce" else 0); z1 = l(q); d = sm(d, way(p, [(.070 * s, y0, .28 + lo), (.072 * s, (y0 + y1) / 2 + kn, .16 + lo * .5 + z1 * .6), (.068 * s, y1, .05 + z1)], (.070, .046, .036), .03), .05); d = sm(d, egg(p, (.068 * s, y1 - .025, .036 + z1), (.044, .056, .036)), .025)
            d = sm(d, tail(p, [(0, .42, .36 + lo), (.02, .58, .40 + lo), (.05 + .04 * math.sin(ph_), .72, .52), (.03 + .08 * math.sin(ph_), .80, .68)]), .05); paws = None
        if paws:   # toes
            for q in (-.018, .018): d = cut(d, limb(x, (paws[0] + q, paws[1] - .075, .055), (paws[0] + q, paws[1] - .015, .078), .004), .012)
        return d
    return g
def head_f(op):   # the head: middle at 0. op: how open the mouth is, 0 .. 1. Made for a size of 1, it is made smaller later
    a = op * .80; J = clay.rotm(math.degrees(a) * .9)   # the jaw turns down
    def g(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(x, (0, .05, .06), (1., .90, .86)); d = sm(d, egg(x, (.46, -.38, -.26), (.50, .44, .42)), .30); d = sm(d, egg(x, (.60, .02, .42), (.36, .34, .34)), .25); d = sm(d, limb(x, (0, -.58, .22), (0, -.95, -.10), .20, .17), .25); d = sm(d, egg(x, (.185, -.90, -.27), (.255, .25, .205)), .10)
        d = cut(d, egg(x, (.42, -.90, .10), (.295, .28, .31)), .10)   # where the eyes lie
        q = p - A((0, -.20, -.40)); q = q @ J; q = q + A((0, -.20, -.40)); qx = np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1); jaw = sm(egg(qx, (0, -.74, -.54), (.27, .27, .15)), egg(qx, (0, -.40, -.50), (.42, .42, .20)), .15)
        if op > .03: d = cut(d, egg(x, (0, -.72, -.46 - .12 * op), (.40, .50, .05 + .42 * op)), .08); jaw = cut(jaw, egg(qx, (0, -.66, -.40), (.22, .30, .11)), .06)
        return sm(d, jaw, .10 if op <= .03 else .05)
    return g
def skin_of(key, f, lo, hi, n):
    if key not in HZ:
        P, F = clay.skin(f, lo, hi, n); HZ[key] = (P, F, clay.grad(f, P)); len(HZ) > 14 and HZ.pop(next(iter(HZ)))
    return HZ[key]
SAND, DARK, CREAM = A((.62, .30, .095)), A((.17, .062, .018)), A((.92, .82, .66))
def coat(p, n, part, kid=0.):   # the colours of her fur. part: body | head
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; mixc = lambda c, d, k: c + (d - c) * np.clip(k, 0, 1)[:, None]; S = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1)); no = np.sin(x * 23 + 1.3) * np.sin(y * 19) * np.sin(z * 21 + .7); c = np.broadcast_to(SAND, p.shape).copy(); c *= (1 + .10 * no)[:, None]
    if part == "body":
        st = np.sin(y * 46 + 7 * z + 2.2 * np.sin(z * 11) + 1.2 * no); c = mixc(c, DARK * .8, S(st, .15, .60) * S(z, .04, .12) * S(np.abs(x) + y, .02, .12)); c = mixc(c, DARK * .85, S(np.sin(z * 58 + 3 * y + .8 * no), .25, .7) * S(z, .07, .12) * S(-z, -.42, -.34) * .85); c = mixc(c, CREAM, S(-n[:, 2], .15, .7)); c = mixc(c, CREAM, S(-n[:, 1], .55, .9) * S(z, .10, .2) * S(-np.abs(x), -.085, -.04) * S(-y, -.05, .05)); c = mixc(c, CREAM, S(-z, -.085, -.05) * S(-y, -.03, .05))
    else:
        ax = np.abs(x); fore = S(z, .30, .5) * S(-y, -.3, .2); st = np.sin(ax * 17 + 1.2 * z + .6); c = mixc(c, DARK, fore * S(st, .35, .8) * .85); ch = S(ax, .55, .8) * S(-z, -.25, .1) * S(np.sin(z * 13 + ax * 3), .4, .8); c = mixc(c, DARK, ch * .75); c = mixc(c, CREAM, S(-z, .08, .30) * S(-y, .1, .45)); c = mixc(c, CREAM * 1.05, S(-np.hypot((ax - .42) / .40, (z - .12) / .42), -1.02, -.80) * S(-y, .2, .5) * .75)
        c = mixc(c, A((1., .985, .96)), S(-np.hypot((x - .02) / .150, (z - .16) / .185), -1.12, -.78) * S(-y, .5, .7))   # the white spot on her nose
    return np.clip(c, 0, 1)
def m_fur(k=1.):
    def f(): n = N("fur"); c = n("Attribute", {"attribute_name": "c"}).outputs["Color"]; return n.end(n("BsdfHairPrincipled", {"parametrization": "COLOR"}, Color=c, Roughness=.34, Radial_Roughness=.42, Random_Roughness=.2, Coat=.05))
    return once(f"fur{k}", f)
def m_under():
    def f(): n = N("under"); c = n("Attribute", {"attribute_name": "c"}).outputs["Color"]; return n.end(n("BsdfPrincipled", Base_Color=n.mix(1., c, (.75, .70, .66, 1), "MULTIPLY"), Roughness=.85, Sheen_Weight=.4))
    return once("under", f)
def colour(o, c):
    a = o.data.attributes.new("c", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel())
def fur(P, F, G, part, M, n, L, r, seed, bald=None, kid=0., wind=0.):
    rg = np.random.default_rng(seed); T = clay.tris(F); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; A_ = np.linalg.norm(np.cross(b - a, c - a), axis=1); A_ = A_ * (1 if bald is None else 1 - bald((a + b + c) / 3)); i = rg.choice(len(T), n, p=A_ / A_.sum()); u, v = rg.random(n), rg.random(n); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; w = lambda X: X[T[i, 0]] + (X[T[i, 1]] - X[T[i, 0]]) * u[:, None] + (X[T[i, 2]] - X[T[i, 0]]) * v[:, None]; p, g = w(P), w(G); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9
    if part == "body": fl = np.stack([.25 * p[:, 0], np.full(n, .75), np.full(n, -.75)], 1); ln = L * (1 + .9 * np.clip((.12 - np.abs(p[:, 0])) / .1, 0, 1) * np.clip(-g[:, 1], 0, 1) * (p[:, 2] > .14)) * np.where(p[:, 2] < .09, .55, 1.)
    else: ax = np.abs(p[:, 0]); s = np.sign(p[:, 0]); front = np.clip((-p[:, 1] - .35) / .5, 0, 1); fl = np.stack([s * (.25 + 1.2 * ax * front), .9 - .7 * front, .55 * np.sign(p[:, 2] - .05) * front - .3 * (1 - front)], 1); ln = L * (.30 + .75 * np.clip(ax * 1.1 - .1, 0, 1)) * (1 - .45 * front) * np.where((ax > .62) & (p[:, 2] < .1), 1.55, 1.)
    cl = .5 * np.sin(p * (60 if part == "body" else 9) + 2.1)[:, [1, 2, 0]]; fl = fl + cl * .5 + rg.normal(0, .22, (n, 3)); fl -= g * (fl * g).sum(1)[:, None]; fl /= np.linalg.norm(fl, axis=1)[:, None] + 1e-6; m = 5; t = np.linspace(0, 1, m)[None, :, None]; ln = (ln * rg.uniform(.65, 1.2, n))[:, None, None]; S = p[:, None] + g[:, None] * ln * (.62 * t - .22 * t * t) + fl[:, None] * ln * (.25 * t + .60 * t * t) - g[:, None] * ln * .06; c = coat(p, g, part, kid) * rg.uniform(.80, 1.18, (n, 1)); o = curves("fur", S, np.broadcast_to(r * (1 - .80 * t[..., 0]), (n, m)), m_fur(), M); tip = (.72 + .42 * t); colour(o, np.clip(c[:, None] * tip, 0, 1).reshape(-1, 3)); return o
def m_eye(col=("#0b5f63", "#58e0c0"), slit=.35):   # her eyes: turquoise, like the sky over the river
    def f():
        n = N("cateye"); x, y, z = n.xyz(n.obj()); r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", z, z))); a = n.math("ARCTAN2", x, z); ray = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", n.math("SINE", a), 6.), Y=n.math("MULTIPLY", n.math("COSINE", a), 6.), Z=n.math("MULTIPLY", r, 2.)), Scale=1.6, Detail=4.).outputs[0]; c = n.mix(n.rng(n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", ray, .5), .5)), .35, .80), lin(col[1]), lin(col[0])); c = n.mix(n.rng(r, .74, .84), c, (.004, .010, .012, 1)); e = n.math("SQRT", n.math("ADD", n.math("POWER", n.math("DIVIDE", x, slit), 2.), n.math("POWER", n.math("DIVIDE", z, .56), 2.))); c = n.mix(n.rng(e, .92, 1.04), (.002, .002, .003, 1), c)
        s = n("BsdfPrincipled", Base_Color=c, Roughness=.06, Coat_Weight=1., Coat_Roughness=.01, IOR=1.45, Emission_Color=c, Emission_Strength=.22); return n.end(s)
    return once(f"cateye{col}{round(slit, 2)}", f)
def ear(s, M, back=0.):   # one ear, for the size of 1: a cup that opens to the front
    nu, nv = 22, 25; P = []; I = []
    for i in range(nu):
        u = i / (nu - 1); w = .46 * (1 - u) ** .62 * (1 + .35 * u)
        for j in range(nv): v = j / (nv - 1) * 2 - 1; P.append((s * (.55 + .26 * u) + v * w * .82, -.02 + .10 * u - .26 * (1 - v * v) * -1 * (1 - .55 * u) + .35 * back * u, .52 + .98 * u - .10 * abs(v) ** 2 * (1 - u) - .28 * back * u)); I.append((1 - abs(v)) * (1 - u) ** .5)
    F = np.array([(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]); P = A(P); G = np.zeros_like(P); a = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 0]]); [np.add.at(G, F[:, q], a) for q in range(4)]; G /= np.linalg.norm(G, axis=1)[:, None] + 1e-9; G = G if G[len(G) // 2, 1] > 0 else -G; return P, F, G, A(I)
def cat(at, rz=0., s=1., pose="sit", look=(0, 0), op=0., lid=1., kid=0., n=1., seed=1, back=0., walk=0., roll=0., M=None, eye=None, fine=1., size=None, slit=.42, dust=0.):
    """look: head turned (left-right, up-down) in degrees. op: mouth 0..1, lid: eyes 1 open .. 0 shut, kid: 1 kitten .. 0 grown, back: ears back, n: how much fur, fine: how fine it is (a giant has finer fur)"""
    M = M or Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(s, 4); wk = round(walk * 10) / 10 % 6.3; f = body_f(pose, kid, wk); P, F, G = skin_of((pose, wk), f, (-.42, -.62, -.01), (.42, .92, .80), 150); o = mesh("cat", P, F=F, mat=m_under(), M=M, smooth=True); colour(o, coat(P, G, "body", kid)); L = .040 / fine ** .55; fur(P, F, G, "body", M, int(90000 * n * fine), L * (1 + .25 * kid), .00042 / fine ** .5, seed, kid=kid)
    op = round(op * 12) / 12; HR = .135 * (1 + .30 * kid); h = Vector(HEAD[pose]) + Vector((0, -.02 * kid, .03 * kid)); R = Matrix.Rotation(math.radians(look[0]), 4, "Z") @ Matrix.Rotation(math.radians(-look[1]), 4, "X") @ Matrix.Rotation(math.radians(roll), 4, "Y"); HM = M @ Matrix.Translation(h) @ R @ Matrix.Scale(HR, 4); g = head_f(op); P, F, G = skin_of(("head", op), g, (-1.2, -1.35, -1.55), (1.2, 1.1, 1.1), 130); o = mesh("cathead", P, F=F, mat=m_under(), M=HM, smooth=True); colour(o, coat(P, G, "head", kid))
    bald = lambda q: ((np.hypot((np.abs(q[:, 0]) - .42) / .31, (q[:, 2] - .10) / .32) < 1) & (q[:, 1] < -.45)) | ((np.hypot(q[:, 0] / .13, (q[:, 2] + .13) / .10) < 1) & (q[:, 1] < -.95)) | ((np.abs(q[:, 0]) < .36) & (q[:, 1] < -.25) & (q[:, 1] > -.98) & (q[:, 2] < -.36) & (q[:, 2] > -.55 - .45 * op) & (op > .03)); fur(P, F, G, "head", HM, int(70000 * n * fine), L / .135, .0030 / fine ** .5, seed + 1, bald, kid)
    for q in (-1, 1):
        P, F, G, I = ear(q, HM, back); o = mesh("ear", P, F=F, M=HM, mat=once("earpink", lambda: (lambda n_: n_.end(n_("BsdfPrincipled", Base_Color=n_("Attribute", {"attribute_name": "c"}).outputs["Color"], Roughness=.7, Subsurface_Weight=.4, Subsurface_Radius=(1, .3, .2), Subsurface_Scale=.05)))(N("ear"))), smooth=True); colour(o, SAND * .8 + (A((.78, .36, .27)) - SAND * .8) * np.clip(I * 1.8 - .25, 0, 1)[:, None]); w = o.modifiers.new("s", "SOLIDIFY"); w.thickness = .035
        fur(P, F, G, "head", HM, int(6000 * n * fine), L / .135 * 1.0, .0030 / fine ** .5, seed + 3 + q); fur(P, F, -G, "head", HM, int(2200 * n * fine), L / .135 * 1.6, .0026 / fine ** .5, seed + 7 + q, bald=lambda p: np.clip(1.3 - np.abs(p[:, 0] - q * .60) * 2.6, 0, 1) * (p[:, 2] > .62))
        e = Vector((q * .415, -.655, .095)); er = .285 + .035 * kid; EM = HM @ Matrix.Translation(e) @ Matrix.Rotation(math.radians(q * 9), 4, "Z") @ Matrix.Rotation(math.radians(4), 4, "X"); b = ball("eye", (0, 0, 0), 1., eye or m_eye(slit=slit), 48); op_ = min(1., lid * 1.8); EM = EM @ Matrix.Translation((0, .10 * (1 - op_), 0)) @ Matrix.Diagonal((1, .45 + .55 * op_, 1, 1)); b.matrix_world = EM @ Matrix.Scale(er, 4)
        for up in (1, -1):   # the lids close over the ball
            th = np.linspace(-1.75, 1.75, 40); cl = (1 - lid); e0 = (.86 - 1.16 * cl) if up > 0 else (-.80 + .47 * cl); el = np.linspace(e0, 1.75 * up, 14); Pl = []; r = 1.075
            for v in el:
                for h_ in th: edge = v + (-.22 * h_ * h_ * up * (1 if up > 0 else .8)) * (1 - .8 * cl) * (1 if v == el[0] else max(0., 1 - abs(v - el[0]) * 1.5)); Pl.append((r * math.sin(h_) * math.cos(edge), -r * math.cos(h_) * math.cos(edge), r * math.sin(edge)))
            nF = [(i * 40 + j, i * 40 + j + 1, (i + 1) * 40 + j + 1, (i + 1) * 40 + j) for i in range(13) for j in range(39)]; Pl = A(Pl); LM = EM @ Matrix.Scale(er, 4); o = mesh("lid", Pl, F=nF, M=LM, mat=m_under(), smooth=True); colour(o, np.broadcast_to(CREAM * .80 if up < 0 else CREAM * .70, Pl.shape)); w = o.modifiers.new("s", "SOLIDIFY"); w.thickness = .05; w.offset = 1; rim = [LM @ Vector(tuple(Pl[j] * 1.02)) for j in range(1, 39)]; cord([tuple(v) for v in rim], .030 * er * HR * M.to_scale()[0], plain_("#120a07", .35, 0., .5), "rim")
    no = ball("nose", (0, 0, 0), 1., once("catnose", lambda: (lambda n_: n_.end(n_("BsdfPrincipled", Base_Color=lin("#b7574c"), Roughness=.38, Subsurface_Weight=.4, Subsurface_Radius=(1, .3, .2), Subsurface_Scale=.05, Coat_Weight=.4, Normal=n_("Bump", Strength=.4, Distance=.05, Height=n_("TexVoronoi", Vector=n_.obj(), Scale=11.)))))(N("cn"))), 32); no.matrix_world = HM @ Matrix.Translation((0, -1.115, -.115)) @ Matrix.Diagonal((.125, .075, .080, 1)); SC = HR * M.to_scale()[0]
    dk = plain_("#2a120c", .5); W3 = lambda *q: tuple(HM @ Vector(q))
    if op <= .03: cord([W3(0, -1.165, -.18), W3(0, -1.165, -.30)], .014 * SC, dk, "lip"); [cord([W3(q * .37 * u, -1.165 + .23 * u * u, -.30 - .10 * math.sin(u * 3.14) + .02 * u) for u in np.linspace(0, 1, 12)], .014 * SC, dk, "lip") for q in (-1, 1)]
    else:   # tongue, dark mouth, teeth
        J = Matrix.Translation((0, -.20, -.40)) @ Matrix.Rotation(op * .80 * .9, 4, "X") @ Matrix.Translation((0, .20, .40)); t = ball("tongue", (0, 0, 0), 1., once("tongue", lambda: (lambda n_: n_.end(n_("BsdfPrincipled", Base_Color=lin("#c4545a"), Roughness=.35, Subsurface_Weight=.4, Subsurface_Radius=(1, .2, .2), Subsurface_Scale=.05, Coat_Weight=.5)))(N("to"))), 32); t.matrix_world = HM @ J @ Matrix.Translation((0, -.62, -.44)) @ Matrix.Diagonal((.17, .34, .055, 1)); v = ball("maw", (0, 0, 0), 1., plain_("#3c0d0e", .5), 32); v.matrix_world = HM @ Matrix.Translation((0, -.30, -.45)) @ Matrix.Diagonal((.33, .12, .10 + .28 * op, 1)); iv = plain_("#f3ead6", .3, 0., .5)
        for q in (-1, 1): cyl(W3(q * .20, -1.00, -.40), W3(q * .205, -1.00, -.66), .045 * SC, iv, .004 * SC, 14); a, b = [HM @ (J @ Vector(v_)) for v_ in ((q * .16, -.90, -.46), (q * .165, -.93, -.28))]; cyl(tuple(a), tuple(b), .035 * SC, iv, .004 * SC, 14)
    rg = np.random.default_rng(5); S = []   # whiskers
    for q in (-1, 1):
        for i in range(7): a = A((q * (.26 + .03 * (i % 3)), -1.02 + .02 * (i % 2), -.24 - .045 * (i // 2.4))); d = A((q * 1., -.10 + .12 * rg.random(), .20 - .10 * i + .04 * rg.random())); u = np.linspace(0, 1, 9)[:, None]; S.append(a + d * u * (1.05 + .25 * rg.random()) + A((0, .10, -.28)) * u * u)
    curves("whisk", A(S), np.broadcast_to(.0075 * (1 - .85 * np.linspace(0, 1, 9)), (14, 9)), once("whisk", lambda: (lambda n_: n_.end(n_("BsdfPrincipled", Base_Color=(.95, .93, .88, 1), Roughness=.35)))(N("wh"))), HM); return HM
def cord(pts, r, mat, name="cord", seg=8):   # a thin round line through points
    P = A(pts); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; u = np.cross(T, A((.31, .52, .79))); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-12; v = np.cross(T, u); a = np.linspace(0, TAU, seg, endpoint=False); e = np.sin(np.linspace(0, math.pi, n)) ** .35 * .75 + .25; Q = P[:, None] + r * e[:, None, None] * (u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None]); return mesh(name, Q.reshape(-1, 3), F=[(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)], mat=mat, smooth=True)
