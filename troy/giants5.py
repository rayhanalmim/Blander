"""The seven hills of film 5. They are giants of rock and grass who sit so still that everybody takes them for hills.
k = 0: a hill with trees. k = 1: he stands. All shapes are our own. One giant has size 1 = his height when he stands; he looks to -y."""
from horse5 import *
v3 = lambda *a: A(a)
SIT = dict(pel=v3(0, .10, .10), che=v3(0, .02, .25), hea=v3(0, -.02, .135), sl=v3(.13, -.02, .28), el=v3(.21, -.10, .13), hl=v3(.12, -.22, .07), kl=v3(.12, -.16, .19), fl=v3(.12, -.13, .03))
UP = dict(pel=v3(0, .01, .41), che=v3(0, .0, .655), hea=v3(0, -.05, .880), sl=v3(.215, .0, .745), el=v3(.300, -.01, .545), hl=v3(.305, -.06, .355), kl=v3(.115, -.03, .20), fl=v3(.125, -.02, .035))
def bones(k, pz=None):   # between sitting and standing: first the back goes up, then the legs
    J = {}; pz = pz or {}; e = lambda a, b: float(ease_(np.array((k - a) / (b - a))))
    w = dict(che=e(0, .75), hea=e(.10, .85), sl=e(0, .75), el=e(.1, .9), hl=e(.15, 1), pel=e(.18, .95), kl=e(.2, 1), fl=e(.1, .6))
    for n in SIT: p = SIT[n] * (1 - w[n]) + UP[n] * w[n]; J[n] = p; J[n[0] + "r"] = p * (-1, 1, 1) if n[1:] == "l" else None
    J = {a: b for a, b in J.items() if b is not None}
    for n, d in pz.items(): J[n] = J[n] + (A(d) - J[n]) * w["hl"]   # another place for a hand, an elbow, the head
    return J
_PL = {}
def planes(seed):   # the flat sides of one broken rock
    if seed not in _PL: rg = rgf(seed + 9000); n = rg.normal(size=(11, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; _PL[seed] = (n, rg.uniform(.60, .92, 11))
    return _PL[seed]
def rock(p, c, r, R, seed, d, k):   # adds one rock with flat sides to the shape d. c: middle, r: three sizes, R: how it is turned
    q = p - c; m = max(r); w = np.linalg.norm(q, axis=-1); near = w < m * 1.35 + k; out = np.where(near, 0., w - m); a = (q[near] @ R) / A(r); n, h = planes(seed); e = np.linalg.norm(a, axis=1) - 1.
    for v, b in zip(n, h): e = sm(e, 0 * e - 9, .01) if False else np.maximum(e, a @ v - b)
    out[near] = e * min(r); return sm(d, out, k)
def turnto(v, up=(0, -1, 0)):   # a turn whose z goes along v
    z = A(v) / (np.linalg.norm(v) + 1e-9); x = np.cross(A(up), z); x /= np.linalg.norm(x) + 1e-9; return np.stack([x, np.cross(z, x), z], 1)
def dome5(p, dome, i):
    if i == 2 and dome > 0:   # this hill looks a little like a hand: four fingers and a thumb under the grass
        m = egg(p, (0, .10, -.02), (.30, .25, .22))
        for j in range(4): b = (j - 1.5) * .135; m = sm(m, limb(p, (b * .85, .02, .17), (b * 1.15, -.30, .05), .075, .060), .045); m = sm(m, egg(p, (b * .98, -.12, .16), (.066, .07, .055)), .03)
        return sm(m, limb(p, (.24, .12, .10), (.44, -.10, .04), .080, .062), .05) + .10 * (1 - dome)
    R_ = np.array((.33, .36, .31)) * (.55 + .45 * dome); return egg(p, (0, .02, -.02), tuple(R_)) + .06 * (1 - dome)
def giant_f(k, J, i, kid):   # a mountain that is alive: big rocks for the chest, the arms and the legs, a face with a heavy brow
    big = 1.62 if kid else 1.34; I = np.eye(3); fat = (1.0, 1.14, .94, 1.2, 1.06, 1.0, 1.12)[i % 7]; s0 = i * 97; x = J; mel = .016 + .05 * max(0, 1 - k * 2)
    L = [(x["pel"] + (0, .01, .0), (.150 * fat, .125 * fat, .105), I), (x["pel"] * .5 + x["che"] * .5 + (0, -.015, .0), (.165 * fat, .135 * fat, .125), I), (x["che"] + (.085, -.02, .015), (.150 * fat, .135 * fat, .125), I), (x["che"] + (-.085, -.015, .02), (.150 * fat, .135 * fat, .130), I), (x["che"] + (0, .06, .055), (.215 * fat, .115, .105), I)]
    for s, q in (("l", 1), ("r", -1)):
        a, e, h, kn, ft, hip = x["s" + s], x["e" + s], x["h" + s], x["k" + s], x["f" + s], x["pel"] + (q * .085, 0, -.03); R1, R2, R3, R4 = turnto(e - a), turnto(h - e), turnto(kn - hip), turnto(ft + (0, .01, .02) - kn); l1, l2, l3, l4 = (np.linalg.norm(v) for v in (e - a, h - e, kn - hip, ft - kn))
        L += [(a + (0, 0, .012), (.098 * fat, .092, .088), R1), (a * .45 + e * .55, (.068, .068, l1 * .50), R1), (e, (.066, .064, .060), R2), (e * .55 + h * .45, (.076, .070, l2 * .52), R2), (e * .12 + h * .88, (.068, .060, .055), R2), (hip * .60 + kn * .40, (.098 * fat, .092, l3 * .62 + .02), R3), (kn + (0, -.012, 0), (.076, .078, .064), R4), (kn * .45 + ft * .55, (.084, .084, l4 * .55), R4), (ft + (0, -.035, .002), (.085, .128, .052), I), (ft + (q * .012, -.12, -.008), (.066, .050, .036), I)]
    hc = x["hea"]
    def hill(p):   # quiet: only a hill
        m = dome5(p, 1., i); n1 = noise3(p * 5.5 + i * 7.); n2 = noise3(p * 15. + i * 3., 1); return m + .021 * n1 + .009 * n2
    if k < .015: return hill
    def f(p):
        d = np.full(p.shape[:-1], 9.)
        for j, (c, r, R) in enumerate(L): d = rock(p, c, r, R, s0 + j, d, mel)
        d = sm(d, limb(p, tuple(x["pel"]), tuple(x["che"]), .11, .13), .03)
        for s, q in (("l", 1), ("r", -1)):   # hands with thick fingers
            h = x["h" + s]; e = h - x["e" + s]; e = e / (np.linalg.norm(e) + 1e-9); R = turnto(e); d = rock(p, h + e * .035, (.050, .058, .062), R, s0 + 60 + (q > 0), d, .012)
            for j in range(4): a = (j - 1.5) * .029; b = h + e * .085 + A((q * .010, a, 0)); c = b + e * .048 + A((-q * .010, 0, 0)); g = c + e * .040 + A((-q * .024, 0, 0)); d = sm(d, limb(p, tuple(b), tuple(c), .0185, .0170), .006); d = sm(d, limb(p, tuple(c), tuple(g), .0175, .0140), .005)
            b = h + e * .03 + A((-q * .03, -.045, 0)); c = b + e * .045 + A((-q * .018, -.03, 0)); d = sm(d, limb(p, tuple(b), tuple(c), .023, .0185), .008)
        d = sm(d, limb(p, tuple(x["che"] + (0, 0, .07)), tuple(hc + (0, .03, -.05)), .085, .075), .03); q = (p - hc) / big; a = np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1)
        hd = rock(q, A((0, .012, .012)), (.092, .092, .098), I, s0 + 70, np.full(q.shape[:-1], 9.), .01); hd = rock(q, A((0, -.022, -.052)), (.080, .066, .050), I, s0 + 71, hd, .014); hd = sm(hd, limb(a, (.010, -.094, .029), (.076, -.064, .034), .021, .018), .008); hd = sm(hd, limb(q, (0, -.084, .026), (0, -.118, -.012), .015, .027), .010); hd = sm(hd, egg(a, (.060, -.066, -.022), (.030, .022, .022)), .014); hd = sm(hd, egg(a, (.098, .008, -.002), (.016, .026, .036)), .010); hd = cut(hd, egg(a, (.038, -.098, .009), (.024, .034, .015)), .008); u = q[..., 0]
        hd = cut(hd, np.sqrt((np.clip(np.abs(q[..., 1] + .085) - .030, 0, 1)) ** 2 + (q[..., 2] + .056 - 7. * u ** 2) ** 2) - .0062 + np.clip(np.abs(u) - .046, 0, 1), .004)
        for j in range(9): b = (j - 4) * .017; hd = sm(hd, limb(q, (b * .95, -.066 + 4.5 * b * b, -.078 + 3. * b * b), (b * .80, -.074 + 6. * b * b, -.112 - .040 * math.cos(b * 22) - .007 * (j % 2)), .0145, .0050), .012)   # a beard of moss
        d = sm(d, hd * big, .018 + .03 * (1 - k)); dome = max(0., 1 - k * 2.6)
        if dome > 0:
            m = dome5(p, dome, i)
            d = sm(d, m, .02 + .10 * dome)
        w = k * .7 + .3; n1 = noise3(p * 5.5 + i * 7.); n2 = noise3(p * 15. + i * 3., 1); n3 = noise3(p * 38. + i, 2); z = p[..., 2] * 30. + 1.2 * n1; led = np.abs((z % 1.) - .5) * 2; return d + .013 * n1 * (1.6 - .6 * k) + .0075 * n2 + .0032 * n3 * w - .0042 * led ** 3 * w
    return f
_G3 = {}
def noise3(p, seed=0):
    if seed not in _G3: _G3[seed] = ndimage.gaussian_filter(rgf(seed + 300).normal(size=(48, 48, 48)), 1.1, mode="wrap") * 4.4
    return ndimage.map_coordinates(_G3[seed], [np.mod(p[..., j], 48).ravel() for j in range(3)], order=1, mode="grid-wrap").reshape(p.shape[:-1])
def m_giant():   # living rock in layers, and a thick coat of grass on everything that looks up
    def f():
        n = N("giant5"); p = n.obj(); g = n("NewGeometry"); nz = n.xyz(g.outputs["Normal"])[2]; T = lambda t, k, kind="Diffuse": n.tex(ph(t, kind), p, k, kind != "Diffuse", .3); a = n("TexNoise", Vector=n.scale(p, 9.), Scale=1., Detail=9., Roughness=.68).outputs[0]; b = n("TexNoise", Vector=n.scale(p, 40.), Scale=1., Detail=8., Roughness=.7).outputs[0]; k = n("Attribute", {"attribute_name": "c"}); kk = n("SeparateColor", i0=k.outputs["Color"]).outputs
        rk = n("HueSaturation", Color=n.mix(.5, T("cliff_side", 3.2), T("rock_face_03", 5.)), Saturation=.75, Value=1.35).outputs[0]; rk = n.mix(n.math("MULTIPLY", n.rng(a, .35, .7), .5), rk, n.mix(1., rk, lin("#c9a878"), "MULTIPLY")); gr = n.mix(n.rng(a, .32, .68), lin("#3f6420"), lin("#8a8f42")); gr = n.mix(n.math("MULTIPLY", n.rng(b, .40, .70), .65), gr, n.scale(lin("#35571c")[:3], .9)); gr = n.mix(n.math("MULTIPLY", n.rng(b, .60, .70), .30), gr, lin("#d9c860"))
        up = n.rng(n.math("ADD", n.math("ADD", nz, n.math("MULTIPLY", n.math("SUBTRACT", a, .5), 1.1)), kk[0]), .10, .30); c = n.mix(up, rk, gr); c = n.mix(n.math("MULTIPLY", kk[1], .85), c, (.012, .010, .010, 1)); h = n.mix(up, n("CombineXYZ", X=n.math("ADD", T("cliff_side", 3.2, "Displacement"), n.math("MULTIPLY", b, .5))).outputs[0], n("CombineXYZ", X=n.math("MULTIPLY", b, 1.4)).outputs[0])
        return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=.92, Sheen_Weight=n.math("MULTIPLY", up, .35), Specular_IOR_Level=.25, Normal=n("Bump", Strength=.9, Distance=.010, Height=h)), .3)
    return once("giant5", f)
def fastskin(f, lo, hi, n, st=4):   # the same skin as clay.skin, but the shape is only calculated near its surface (about ten times faster)
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); h = float((hi - lo).max()) / n; m = np.ceil((hi - lo) / h).astype(int) + 1; c = np.ceil(m / st).astype(int) + 1; cx = [lo[i] + h * st * (np.arange(c[i]) + .5) for i in range(3)]; C = np.concatenate([f(np.stack(np.meshgrid(cx[0][i:i + 12], cx[1], cx[2], indexing="ij"), -1)) for i in range(0, c[0], 12)], 0); near = np.abs(C) < h * st * 1.25; D = np.repeat(np.repeat(np.repeat(C.astype(np.float32), st, 0), st, 1), st, 2); B = np.argwhere(near) * st; o = np.stack(np.meshgrid(*[np.arange(st)] * 3, indexing="ij"), -1).reshape(-1, 3)
    for i in range(0, len(B), 3000): q = (B[i:i + 3000, None] + o[None]).reshape(-1, 3); D[q[:, 0], q[:, 1], q[:, 2]] = f(lo + h * q)
    return clay.skin(lambda p: D[tuple(np.rint((p[..., j] - lo[j]) / h).astype(int) for j in range(3))], tuple(lo), tuple(hi), n)
def giantmesh(i, k, pz=None, res=150, kid=False):
    J = bones(k, pz); f = giant_f(k, J, i, kid); L = np.array(list(J.values())); lo = L.min(0) - (.36 * max(0, 1 - k * 2.2) + .20, .30 * max(0, 1 - k * 2.2) + .30, .10); hi = L.max(0) + (.36 * max(0, 1 - k * 2.2) + .20, .32 * max(0, 1 - k * 2.2) + .18, .24); lo[2] = -.06; return f, J, fastskin(f, lo, hi, res)
def treepts(i, n=150): rg = rgf(i + 400); a, r = rg.uniform(0, TAU, n), np.sqrt(rg.random(n)); return r * np.cos(a) * .30, r * np.sin(a) * .31 + .03, rg.uniform(.75, 1.3, n), rg.integers(0, 5, n), rg.uniform(.05, .55, n)
def giant(i, k=0., pz=None, H=None, t=0., res=None, look=None, smile=0., eye=None, at=None, rz=None, trees=True):   # one of the seven. H: his height when he stands
    X, Y, a, b, h = HILLS[i]; H = H or h * 2.55; at = at or (X, Y); gz_ = 1.6; rz = math.degrees(math.atan2(-at[1], -at[0])) + 90 if rz is None else rz; kid = i == 5; H = H * (.72 if kid and k > 0 else 1.); M = Matrix.Translation((*at, gz_ - .01 * H)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(H, 4); res = res or (120 if bpy.context.scene.render.resolution_x < 1000 else 210)
    f, J, (P, F) = giantmesh(i, k, pz, res, kid); hd = J["hea"]; o = mesh("giant5", P, F=F, mat=m_giant(), M=M, smooth=True); q = np.asarray(P) - hd; big = 1.62 if kid else 1.34; q = q / big; mo = np.exp(-((q[:, 2] + .056 - 7. * q[:, 0] ** 2) / .0052) ** 2) * (np.abs(q[:, 0]) < .050) * (q[:, 1] < -.03) * min(1., k * 4); ey = np.exp(-(((np.abs(q[:, 0]) - .038) / .021) ** 2 + ((q[:, 1] + .080) / .022) ** 2 + ((q[:, 2] - .006) / .016) ** 2)) * min(1., k * 4); face_ = np.exp(-((q[:, 0] / .07) ** 2 + ((q[:, 1] + .09) / .05) ** 2 + ((q[:, 2] + .01) / .07) ** 2)) * min(1, k * 3); beard = np.clip((-.076 + 3. * q[:, 0] ** 2 - q[:, 2]) / .008, 0, 1) * (np.abs(q[:, 0]) < .085) * (q[:, 1] < -.055) * (q[:, 2] > -.17) * min(1, k * 3); color(o, np.stack([-.55 * face_ + .25 * (1 - k) + .9 * beard, np.maximum(ey, mo), ey * 0], 1))
    e = (.55 + .45 * k if k > .04 else 0.) if eye is None else eye
    if e > .02:   # old, friendly eyes: amber light deep in the stone
        lk = look or (0, 0); hM = M @ Matrix.Translation(hd) @ Matrix.Scale(big, 4)
        for s in (-1, 1):
            E = hM @ Matrix.Translation((s * .038, -.071, .008)); w = ball("geye", (0, 0, 0), 1., plain_("#efe2c0", .25, 0., .8), 28); w.matrix_world = E @ Matrix.Diagonal((.0150, .0125, .0135 * min(1, e), 1)); g = Matrix.Rotation(math.radians(lk[0]), 4, "Z") @ Matrix.Rotation(math.radians(-lk[1]), 4, "X"); w = ball("gir", (0, 0, 0), 1., once("gir5", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin("#c9801c"), Roughness=.12, Coat_Weight=1., Emission_Color=lin("#e08a1c"), Emission_Strength=.55)))(N("gir5"))), 24); w.matrix_world = E @ g @ Matrix.Translation((0, -.0092, 0)) @ Matrix.Diagonal((.0088, .0042, .0088 * min(1, e), 1)); w = ball("gpu", (0, 0, 0), 1., plain_("#0c0805", .1, 0., 1.), 20); w.matrix_world = E @ g @ Matrix.Translation((0, -.0118, 0)) @ Matrix.Diagonal((.0046, .0026, .0046 * min(1, e), 1))
    if trees:   # the trees of the hill: some stay on his head and his shoulders, the others slide off when he gets up
        bv = BVHTree.FromPolygons([tuple(map(float, p)) for p in P], [tuple(map(int, c)) for c in F]); tx, ty, ts, tk, tf = treepts(i)
        for j in range(len(tx)):
            x, y = float(tx[j]), float(ty[j]); drop = max(0., (k - tf[j] * .55) / .30); w = .72 if k > .5 else 1.; hit = bv.ray_cast(Vector((x * (1 - .25 * k), y * (1 - .55 * k), 1.6)), Vector((0, 0, -1)))
            if hit[0] is None or (k < .02 and hit[1].z < .62): continue
            keep = hit[1].z > .62 and (hit[0].z > hd[2] - .20 or k < .02)
            if not keep and drop > 1.: continue
            p = hit[0].copy(); tilt = 0.
            if not keep: d = Vector((x, y, 0)).normalized(); p = Vector((x, y, 0)) + d * (.10 + .22 * drop); hz = .30 * (1 - drop ** 2); p.z = max(.0, hz); tilt = 150 * drop
            elif hit[1].z < .45: continue
            o = copy(tree(("round", "pine", "round", "cypress", "bush")[tk[j]], j % 3), (0, 0, 0), 0, 1., "gtree"); o.matrix_world = Matrix.Translation(M @ p - Vector((0, 0, .5))) @ Matrix.Rotation(math.radians(tilt), 4, ("X", "Y")[j % 2]) @ Matrix.Rotation(j * 1.3, 4, "Z") @ Matrix.Scale(float(ts[j]) * (1.15 if i != 5 else .9), 4)
    return M, J
def json_(p): return str(sorted((a, tuple(np.round(b, 4))) for a, b in p.items())) if p else ""
def hills(ks=0., t=0., skip=(), **k): return [giant(i, ks[i] if hasattr(ks, "__len__") else ks, t=t, **k) if i not in skip else None for i in range(7)]
def hillshapes():   # seven quiet hills: calculated once and kept
    for i in range(7): giant(i, 0.)
