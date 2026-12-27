"""The head of the boy: our own soft clay, with big eyes, small ears, wild tufts and the plait of a royal child. All made here.
Size 1 = half the width of his head. He looks to -y, z is up, the middle of the head is 0."""
from giza import *; from clay import *; import clay
from cat import cord, colour
from mathutils.bvhtree import BVHTree
HR = .188; S = {}; EYE = ((-.385, -.715, -.07), (.385, -.715, -.07)); ER = (.255, .19, .315)
def f_head(p):
    x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(p, (0, 0, .06), (1., .95, .97)); d = sm(d, egg(x, (.46, -.42, -.40), (.46, .42, .38)), .22); d = sm(d, egg(p, (0, -.40, -.66), (.40, .40, .26)), .25)
    d = sm(d, egg(p, (0, -.955, -.225), (.105, .10, .085)), .09); d = sm(d, egg(x, (1.0, .06, -.10), (.09, .19, .25), rotm(0, 8, 0)), .06); return cut(d, egg(x, (1.10, -.02, -.09), (.05, .11, .16)), .05)
def f_hair(p):   # a soft cap with a clean front line, and thick tufts that fall over it
    x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(p, (0, .05, .12), (1.055, .985, 1.02)); d = cut(d, egg(p, (0, -.80, -.30), (.95, .82, 1.02)), .06); d = cut(d, egg(p, (0, -.1, -1.25), (1.6, 1.5, .95)), .10); d = cut(d, egg(x, (1.12, -.10, -.30), (.30, .36, .42)), .05)
    for (a, m, b, r) in TUFTS: d = sm(d, limb(p, a, m, r, r * .85), .10); d = sm(d, limb(p, m, b, r * .85, .018), .05)
    return d
TUFTS = [((-.10, -.44, .96), (-.30, -.76, .80), (-.44, -.88, .60), .13), ((.08, -.46, .97), (.02, -.82, .84), (-.12, -.95, .66), .13), ((.30, -.40, .92), (.36, -.74, .80), (.28, -.90, .63), .13), ((.52, -.30, .78), (.64, -.60, .66), (.68, -.74, .46), .12), ((-.42, -.28, .86), (-.66, -.56, .68), (-.76, -.68, .46), .11),
         ((.05, .05, 1.05), (.12, -.02, 1.26), (.26, -.10, 1.36), .11), ((-.12, .15, 1.04), (-.20, .16, 1.20), (-.34, .10, 1.28), .10), ((.62, .45, .60), (.92, .60, .66), (1.10, .62, .56), .11), ((-.55, .62, .50), (-.80, .84, .50), (-.98, .90, .38), .11), ((.15, .85, .55), (.22, 1.08, .52), (.36, 1.18, .40), .12)]
def parts():
    if S: return S
    P, F = clay.skin(f_head, (-1.25, -1.2, -1.1), (1.25, 1.1, 1.15), 150); x = np.abs(P[:, 0]); b = np.exp(-((x - .58) ** 2 / .034 + (P[:, 2] + .36) ** 2 / .022)) * (P[:, 1] < -.3); n = np.exp(-(P[:, 0] ** 2 / .016 + (P[:, 2] + .22) ** 2 / .012)) * (P[:, 1] < -.85); e = np.clip((x - .95) / .12, 0, 1); k = np.clip(.60 * b + .30 * n + .35 * e, 0, 1)[:, None]
    S["head"] = (P, F, A((.565, .320, .185)) * (1 - k) + A((.62, .155, .085)) * k); S["bvh"] = BVHTree.FromPolygons([tuple(v) for v in P], [tuple(int(i) for i in f) for f in F]); S["hair"] = clay.skin(f_hair, (-1.3, -1.25, -1.1), (1.35, 1.35, 1.5), 170); return S
def m_kid():
    def f(): n = N("kidskin"); c = n("Attribute", {"attribute_name": "c"}).outputs["Color"]; a = n("TexNoise", Vector=n.scale(n.obj(), 9.), Scale=1., Detail=4.).outputs[0]; return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=n.math("ADD", .40, n.math("MULTIPLY", a, .10)), Subsurface_Weight=.30, Subsurface_Radius=(1., .35, .18), Subsurface_Scale=.012, Coat_Weight=.12, Coat_Roughness=.35))
    return once("kidskin", f)
def m_kid0(): return once("lidskin0", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.525, .285, .160, 1), Roughness=.45, Subsurface_Weight=.2, Subsurface_Scale=.01)))(N("lidskin0")))
def m_kidhair():
    def f(): n = N("kidhair"); p = n.obj(); x, y, z = n.xyz(p); a = n.math("ARCTAN2", x, n.math("ADD", y, .0)); s = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", a, 16.), Y=n.math("MULTIPLY", z, 1.6), Z=0.), Scale=1., Detail=3.).outputs[0]; return n.end(n("BsdfPrincipled", Base_Color=n.mix(s, lin("#17100d"), lin("#33221a")), Roughness=.36, Sheen_Weight=.15, Coat_Weight=.25, Coat_Roughness=.25, Normal=n("Bump", Strength=.35, Distance=.03, Height=s)))
    return once("kidhair", f)
def m_eye():   # white, a warm brown ring, a black middle. The ball is turned, so he can look around
    def f():
        n = N("kideye"); p = n.obj(); x, y, z = n.xyz(p); r = n("VectorMath", {"operation": "LENGTH"}, i0=n("CombineXYZ", X=x, Y=n.math("MULTIPLY", z, .92))).outputs[1]; fr = n.math("LESS_THAN", y, 0.); lo = n.rng(z, .35, -.55)
        ir = n.mix(lo, lin("#3a1c0c"), lin("#a85a22")); c = n.mix(n.rng(r, .70, .66), lin("#fbf6ee"), lin("#1c0d06")); c = n.mix(n.rng(r, .62, .57), c, ir); c = n.mix(n.rng(r, .36, .32), c, (.004, .003, .003, 1)); c = n.mix(fr, lin("#fbf6ee"), c); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.12, Coat_Weight=1., Coat_Roughness=.03, Emission_Color=c, Emission_Strength=.10))
    return once("kideye", f)
def onskin(u, v, up=.012):   # a point of the face, seen from the front
    h = S["bvh"].ray_cast(Vector((u, -2., v)), Vector((0, 1, 0)))[0]; return (u, (h.y if h is not None else -.8) - up, v)
def flat(M, L0, L1, mat, up, name):   # a piece of colour on the face between two lines
    n = len(L0); k = 6; P = [onskin(*(np.array(L0[i]) * (1 - j / k) + np.array(L1[i]) * j / k), up) for j in range(k + 1) for i in range(n)]; return mesh(name, P, F=[(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k) for i in range(n - 1)], mat=mat, M=M, smooth=True)
def lid(M, c, turn_, e0, e1, mat, lash, s):   # skin over the eye, from the angle e0 to e1 (degrees, 0 = middle of the eye)
    n, m = 25, 9; T = Matrix.Translation(c) @ turn_ @ Matrix.Diagonal((ER[0] * 1.07, ER[1] * 1.10, ER[2] * 1.05, 1)); P = []
    for j in range(m):
        e = math.radians(e0 + (e1 - e0) * j / (m - 1))
        for i in range(n): a = math.radians(-100 + 200 * i / (n - 1)); P.append((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
    mesh("lid", P, F=[(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)], mat=mat, M=M @ T, smooth=True)
    if lash: cord([tuple(M @ T @ (Vector(P[i]) * 1.03)) for i in range(2, n - 2)], .030 * s, plain_("#120b08", .4), "lash")
def head(M, md, t, look=(0., 0.), face=True):   # M: middle of the head. md: the face, the same words as for the other people
    s = M.to_scale()[0]; D = parts(); g = lambda *k: sum(md.get(q, 0.) for q in k) / len(k); o = mesh("kidhead", D["head"][0], F=D["head"][1], M=M, mat=m_kid(), smooth=True); colour(o, D["head"][2]); mesh("kidhair", D["hair"][0], F=D["hair"][1], M=M, mat=m_kidhair(), smooth=True)
    if not face: return
    sk = once("lidskin", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.525, .285, .160, 1), Roughness=.45, Subsurface_Weight=.2, Subsurface_Scale=.01)))(N("lidskin"))); smile = g("mouth_corner_puller"); op = g("mouth_open"); inn = g("eyebrows_left_inner_up", "eyebrows_right_inner_up"); up = g("eyebrows_left_up", "eyebrows_right_up"); slit = g("eye_left_slit", "eye_right_slit"); wide = g("eye_left_opened_up", "eye_right_opened_up")
    b = (t * .37 + .15) % 1; b += (t * .37 // 1) % 3 == 1 and -.03 or 0; bl = math.exp(-((b - .5) / .022) ** 2); e_up = (44 + 16 * wide + 8 * up - 9 * inn * (1 - smile) - 26 * max(0, smile - .6)) * (1 - max(bl, slit)) - 14 * max(bl, slit); e_dn = -52 + 20 * max(0, smile - .3) + 34 * max(bl, slit)
    for q, c in zip((-1, 1), EYE):
        R = Matrix.Rotation(q * math.radians(24), 4, "Z") @ Matrix.Rotation(math.radians(-4), 4, "X"); E = M @ Matrix.Translation(c) @ R; e = ball("kideye", (0, 0, 0), 1., m_eye(), 40); e.matrix_world = E @ Matrix.Diagonal((*ER, 1)) @ Matrix.Rotation(math.radians(look[0] - q * 15), 4, "Z") @ Matrix.Rotation(math.radians(-look[1]), 4, "X")
        lid(M, c, R, 92, max(e_up, -13), sk, True, s); lid(M, c, R, -92, min(e_dn, e_up - 1), sk, False, s)
        for (u, v, r) in ((-.30, .36, .085), (.26, -.22, .040)):   # two lights in the eye
            z = v * ER[2] * .9; x = u * ER[0]; y = -ER[1] * math.sqrt(max(0, 1 - (x / ER[0]) ** 2 - (z / ER[2]) ** 2)) * 1.03; w = ball("spark", (0, 0, 0), 1., m_glow("#ffffff", 2.2), 14); w.matrix_world = E @ Matrix.Translation((x, y, z)) @ Matrix.Diagonal((r * .55, .012, r * .65, 1)); w.hide_render = math.degrees(math.asin(min(1, v + .2))) > e_up
        zb = .385 + .10 * up + .06 * wide - .03 * slit; cord([tuple(M @ Vector(onskin(q * (.17 + .42 * k), zb + .13 * inn * (1 - k) - .02 * inn * k + .075 * math.sin(math.pi * (.15 + .7 * k)) - .05 * k, .02))) for k in np.linspace(0, 1, 14)], .042 * s, once("kidbrow", lambda: m_hair((.010, .007, .005, 1), .45)), "brow", 10)
    w = .175 + .085 * smile - .05 * min(1, op * 2.2) * (1 - smile); cv = .075 * smile - .055 * inn * (1 - smile) + .012; U = np.linspace(-1, 1, 19); zm = -.505; top = [(w * u, zm + cv * (u * u - .35)) for u in U]
    if op > .03:
        h = min(.27, .05 + op * .50); bot = [(w * u * .98, z - h * (1 - u * u) ** .6) for u, (_, z) in zip(U, top)]; flat(M, top, bot, plain_("#3a0c0a", .5), .010, "mouth"); flat(M, [(x * .60, z0 * .42 + z1 * .58) for (x, z0), (_, z1) in zip(top, bot)], [(x * .60, z0 * .03 + z1 * .97) for (x, z0), (_, z1) in zip(top, bot)], plain_("#c9564c", .4), .016, "tongue"); h > .10 and flat(M, [(x * .74, z - .004) for x, z in top], [(x * .72, min(z - .006, max(z, zm - cv * .35) - min(.042, h * .28))) for x, z in top], plain_("#fff8ec", .25), .017, "teeth")
        cord([tuple(M @ Vector(onskin(x, z, .012))) for x, z in bot], .014 * s, plain_("#7c3324", .45), "lip")
    cord([tuple(M @ Vector(onskin(x, z, .010))) for x, z in top], (.021 if op <= .03 else .015) * s, plain_("#5a2116", .45), "lip")
def plait(M):   # one thin plait at the side of his head, with golden rings
    s = M.to_scale()[0]; dk = m_kidhair(); L = [M @ Vector((-1.02 - .10 * math.sin(u * 3.), .20 + .06 * u, .30 - 1.45 * u)) for u in np.linspace(0, 1, 30)]; R = M.to_3x3().normalized()
    for q in range(3): cord([tuple(p + (R @ Vector((math.cos(i * .95 + q * 2.09), math.sin(i * .95 + q * 2.09), 0))) * .052 * s) for i, p in enumerate(L)], .066 * s, plain_("#1d130f", .4, 0., .3), "plait", 8)
    for i in (3, 25): cord([tuple(L[i] + (R @ Vector((math.cos(a), math.sin(a), 0))) * .115 * s) for a in np.linspace(0, TAU, 18)], .036 * s, m_gold(.15), "ring", 8)
