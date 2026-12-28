"""Yesterday: a snake made of all the sand of all the days that ended. Very big, very calm, very polite. All our own.
snake(path, r, ...): path is the middle line from the head to the tail, in Blender space."""
from stage import *; from stage import _m; from clay import *
from sets import clock; import clay
from cat import cord
HS = {}
def head_g(op):   # a horned viper: flat wedge, heavy brows, two horns, big cheeks, a long calm mouth that turns up at the ends
    a = op * .42; J = clay.rotm(math.degrees(a))
    def g(p):
        ab = lambda q: np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1); x = ab(p); d = egg(x, (0, .20, .10), (.86, 1.02, .50)); d = sm(d, egg(x, (.66, .42, -.12), (.52, .66, .40)), .22); d = sm(d, egg(x, (0, -.95, .02), (.56, .80, .31)), .30); d = sm(d, egg(x, (0, -1.52, .05), (.36, .26, .22)), .16)
        d = sm(d, limb(x, (.34, -1.02, .30), (.84, -.10, .50), .11, .17), .10); d = sm(d, limb(x, (.84, -.10, .50), (.90, .45, .30), .17, .10), .12); d = sm(d, limb(x, (.60, -.36, .52), (.74, -.10, .98), .15, .07), .10); d = sm(d, limb(x, (.74, -.10, .98), (.72, .22, 1.24), .075, .018), .05); d = sm(d, limb(x, (.0, -1.3, .28), (.0, .5, .56), .05, .10), .16); d = sm(d, limb(p, (0, .55, .0), (0, 1.9, -.10), .66, .80), .5)
        d = cut(d, egg(x, (.66, -.62, .20), (.30, .34, .23)), .08); d = cut(d, egg(x, (.19, -1.74, .13), (.06, .10, .045)), .04)
        q = p - A((0, .35, -.22)); q = q @ J + A((0, .35, -.22)); qx = ab(q); jaw = sm(egg(qx, (0, -.85, -.32), (.50, .82, .17)), egg(qx, (.50, .12, -.36), (.42, .66, .22)), .22)
        if op > .04: d = cut(d, egg(x, (0, -.75, -.30 - .14 * op), (.62, 1.0, .06 + .24 * op)), .07); jaw = cut(jaw, egg(qx, (0, -.72, -.20), (.44, .74, .13)), .06); return sm(d, jaw, .05)
        d = sm(d, jaw, .05); zm = -.205 + .035 * np.sin((p[..., 1] + 1.7) * 3.2) + .16 * np.clip((p[..., 1] + .75) / 1.0, 0, 1) ** 2; on = np.clip((.42 - p[..., 1]) / .2, 0, 1); return d + .060 * on * np.exp(-((p[..., 2] - zm) / .030) ** 2) - .022 * on * np.exp(-((np.abs(p[..., 2] - zm) - .085) / .035) ** 2)
    return g
def m_scale(flow=1., head=False):   # dark sand laid in fine scales; pale sand lies on top of it and runs down; old gold shines in a few cracks
    def f():
        n = N("yesterday"); p = n.pos(); uv = n("UVMap", {"uv_map": "u"}).outputs[0]; co = n.scale(n.obj(), 7.5) if head else n.scale(uv, (3., 3., 1.)); lo = n.scale(co, .35) if head else uv
        wob = n("VectorMath", {"operation": "SUBTRACT"}, i0=n("TexNoise", Vector=co, Scale=.35, Detail=3.).outputs[1], i1=(.5, .5, .5)).outputs[0]; q = n("VectorMath", {"operation": "ADD"}, i0=co, i1=n.scale(wob, .5)).outputs[0]; v = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=q, Scale=1., Randomness=.55).outputs["Distance"]; ce = n("TexVoronoi", Vector=q, Scale=1., Randomness=.55); hue = n.xyz(ce.outputs[1])[0]
        gr = n("TexNoise", Vector=n.scale(p, 26.), Scale=1., Detail=5., Roughness=.8).outputs[0]; big_ = n("TexNoise", Vector=lo, Scale=.22, Detail=5., Roughness=.6).outputs[0]; x, y, z = n.xyz(lo); c = clock(n); st = n("CombineXYZ", X=n.math("MULTIPLY", x, 1.1), Y=n.math("ADD", n.math("MULTIPLY", y, .20), n.math("MULTIPLY", c, -.40 * flow)), Z=z); fl = n("TexNoise", Vector=st, Scale=1.5, Detail=8., Roughness=.68, Distortion=.6).outputs[0]; up = n.xyz(n("NewGeometry").outputs["Normal"])[2]
        col = n.mix(n.rng(big_, .30, .70), lin("#1a100b"), lin("#4a2c17")); col = n.mix(n.math("MULTIPLY", n.rng(hue, .1, .95), .45), col, lin("#7a4d26")); dust = n.math("MULTIPLY", n.rng(n.math("ADD", n.math("MULTIPLY", up, .32), n.math("ADD", n.math("MULTIPLY", fl, .9), n.math("MULTIPLY", gr, .16))), .60, .80), .88); col = n.mix(dust, col, n.mix(gr, lin("#c08a4c"), lin("#e3b679"))); edge = n.rng(v, .14, .02); clean = n.math("SUBTRACT", 1., dust)
        hot = n.math("MULTIPLY", n.math("MULTIPLY", n.rng(v, .06, .0), n.rng(n("TexNoise", Vector=lo, Scale=.55, Detail=3.).outputs[0], .54, .68)), clean); h = n.math("ADD", n.math("MULTIPLY", n.math("MULTIPLY", n.rng(v, 0., .30), clean), .55), n.math("ADD", n.math("MULTIPLY", gr, .16), n.math("MULTIPLY", fl, .9)))
        return n.end(n("BsdfPrincipled", Base_Color=n.mix(n.math("MULTIPLY", n.math("MULTIPLY", edge, clean), .85), col, lin("#080403")), Roughness=n.math("ADD", .46, n.math("MULTIPLY", dust, .45)), Emission_Color=(1., .40, .05, 1), Emission_Strength=n.math("MULTIPLY", hot, 3.2), Normal=n("Bump", Strength=.85, Distance=.30, Height=h)))
    return once(f"yest{flow}{head}", f)
def m_goldeye(k=.5, slit=.16):   # two calm golden eyes
    def f():
        n = N("goldeye"); x, y, z = n.xyz(n.obj()); r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", z, z))); a = n.math("ARCTAN2", x, z); ray = n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", n.math("SINE", a), 9.), Y=n.math("MULTIPLY", n.math("COSINE", a), 9.), Z=n.math("MULTIPLY", r, 1.5)), Scale=1.5, Detail=6., Roughness=.7).outputs[0]; c = n.ramp(n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", ray, .5), .7)), [(0, (1, .56, .04)), (.35, (.95, .36, .008)), (.62, (.55, .11, .002)), (.86, (.08, .008, .0))]); e = n.math("SQRT", n.math("ADD", n.math("POWER", n.math("DIVIDE", x, slit), 2.), n.math("POWER", n.math("DIVIDE", z, .84), 2.))); m = n.rng(e, .82, 1.06); c = n.mix(m, (.001, .001, .001, 1), c); s = n("BsdfPrincipled", Base_Color=c, Roughness=.05, Coat_Weight=1., Coat_Roughness=.01, Emission_Color=c, Emission_Strength=k); return n.end(s)
    return once(f"goldeye{k}{slit}", f)
def smoothway(L, n):   # a soft line through points
    L = np.asarray(L, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); from scipy.interpolate import CubicSpline; q = np.linspace(0, s[-1], n); return CubicSpline(s, L, axis=0)(q), q
def snake(path, r, look=None, hood=0., op=0., lid=.80, t=0., taper=True, k=.34, flow=1., seg=72, n=None, roll=0., falls=1., head=True, size=1.12, ax=None, fangs=0.):
    C, q = smoothway(path, n or 260); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; up = np.array([0, 0, 1.]); S_ = np.cross(np.broadcast_to(up, T.shape), T); l = np.linalg.norm(S_, axis=1)
    for i in range(len(S_)):   # where the body goes straight up, the side comes from its neighbour
        if l[i] < .35: S_[i] = S_[i - 1] if i else (np.array(ax, float) if ax is not None else S_[np.argmax(l > .35)])
        S_[i] -= T[i] * (S_[i] @ T[i]); S_[i] /= np.linalg.norm(S_[i])
        if i and S_[i] @ S_[i - 1] < 0: S_[i] *= -1
    for _ in range(14): S_[1:-1] = (S_[:-2] + S_[1:-1] * 2 + S_[2:]) / 4
    S_ /= np.linalg.norm(S_, axis=1)[:, None]; U_ = np.cross(T, S_); u = q / r; R = r * (.80 + .26 * np.clip(u / 9, 0, 1)) * (np.clip((q[-1] - q) / (q[-1] * .45), 0, 1) ** .7 if taper else 1); R = np.maximum(R, r * .02); hd = hood * np.exp(-((u - 4.2) / 2.3) ** 2); a = np.linspace(0, TAU, seg + 1); wv = 1 + .035 * np.sin(u[:, None] * 1.7 + 2 * np.sin(a)[None] + t * .9) + .02 * np.sin(u[:, None] * 4.1 - 3 * a[None] + t * 1.3); X = R[:, None] * wv * np.cos(a) * (1 + 1.75 * hd[:, None]); Y = R[:, None] * wv * np.sin(a) * (1 - .42 * hd[:, None]) + hd[:, None] * r * -.55 * np.abs(np.cos(a)) ** 2.
    P = C[:, None] + S_[:, None] * X[..., None] + U_[:, None] * Y[..., None]; m = seg + 1; uv = np.stack([np.broadcast_to(a / TAU * 14, (len(C), m)), np.broadcast_to(u[:, None] * 2.0, (len(C), m))], -1); F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(len(C) - 1) for j in range(seg)]; mesh("yesterday", P.reshape(-1, 3), F=F, mat=m_scale(flow), uv=uv.reshape(-1, 2), smooth=True); HM = None
    if head:
        f = Vector(-T[0]) if look is None else (Vector(look) - Vector(C[0])).normalized(); z = Vector((0, 0, 1)); z = z if abs(f.z) < .93 else Vector(-U_[0]); s_ = f.cross(z).normalized(); z = s_.cross(f); HM = Matrix(((-s_.x, -f.x, z.x, 0), (-s_.y, -f.y, z.y, 0), (-s_.z, -f.z, z.z, 0), (0, 0, 0, 1))); HM = Matrix.Translation(Vector(C[0]) + f * r * .7) @ HM @ Matrix.Rotation(math.radians(roll), 4, "Y") @ Matrix.Scale(r * size, 4); op = round(op * 10) / 10
        if op not in HS: g = head_g(op); P, F = clay.skin(g, (-1.35, -1.95, -1.35), (1.35, 1.55, 1.32), 190); HS[op] = (P, F)
        P, F = HS[op]; mesh("yhead", P, F=F, mat=m_scale(flow, True), M=HM, uv=np.stack([np.arctan2(P[:, 0], P[:, 2] + .3) / TAU * 17, P[:, 1] * 3.1], -1), smooth=True)
        for sd in (-1, 1):
            E = HM @ Matrix.Translation((sd * .60, -.56, .20)) @ Matrix.Rotation(math.radians(sd * 27), 4, "Z") @ Matrix.Rotation(math.radians(-4), 4, "X"); b = ball("yeye", (0, 0, 0), 1., m_goldeye(k), 48); b.matrix_world = E @ Matrix.Scale(.285, 4)
            for upq in (1, -1):
                th = np.linspace(-1.5, 1.5, 36); e0 = (-.12 + .92 * lid) if upq > 0 else (.05 - .75 * lid); el = np.linspace(e0, 1.6 * upq, 12); Q = [(1.09 * math.sin(h) * math.cos(v - (.18 * h * h * upq + sd * -.10 * h * (upq > 0)) * (1 - i / 11)), -1.09 * math.cos(h) * math.cos(v - .18 * h * h * upq * (1 - i / 11)), 1.09 * math.sin(v - (.18 * h * h * upq + sd * -.10 * h * (upq > 0)) * (1 - i / 11))) for i, v in enumerate(el) for h in th]; o = mesh("ylid", Q, F=[(i * 36 + j, i * 36 + j + 1, (i + 1) * 36 + j + 1, (i + 1) * 36 + j) for i in range(11) for j in range(35)], M=E @ Matrix.Scale(.285, 4), mat=m_scale(flow, True), uv=np.asarray(Q)[:, [0, 2]] * 1.3, smooth=True); w = o.modifiers.new("s", "SOLIDIFY"); w.thickness = .10; w.offset = 1
        if op <= .04:
            pass   # the mouth is part of the head
        else: v = ball("ymaw", (0, 0, 0), 1., m_glow("#ff7a18", 1.2), 32); v.matrix_world = HM @ Matrix.Translation((0, -.25, -.32)) @ Matrix.Diagonal((.40, .30, .05 + .16 * op, 1)); v.visible_diffuse = False
        if fangs:   # only in the picture for YouTube: two long teeth of old gold, small ones between them, a split tongue
            iv = once("fang", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.86, .66, .36, 1), Roughness=.28, Subsurface_Weight=.2, Subsurface_Scale=.05, Coat_Weight=.6)))(N("fang")))
            for sd in (-1, 1):
                L = [((sd * (.30 - .05 * (i / 13) ** 2), -1.22 + .30 * (i / 13) ** 1.6, -.16 - .62 * fangs * i / 13), .088 * (1 - i / 13) ** .75 + .003) for i in range(14)]; [tooth(HM, L, iv)]
                for j in range(5): [tooth(HM, [((sd * (.42 + .035 * j), -1.0 + .20 * j, -.20 - .15 * i / 6), .036 * (1 - i / 6) + .002) for i in range(7)], iv)]
        if fangs:
            import cat as ct_; tg = plain_("#b3121c", .25, 0., .8); W = lambda *p: tuple(HM @ Vector(p)); z0 = -.42; L = [(0, -.5 - .16 * i, z0 + .10 * math.sin(i * .7) - .012 * i * i) for i in range(9)]; e = L[-1]; ct_.cord([W(*p) for p in L], .075 * r * size, tg, "tongue", 10); [ct_.cord([W(e[0] + s_ * .05 * i, e[1] - .10 * i, e[2] - .03 * i + .022 * i * i) for i in range(6)], .045 * r * size, tg, "tongue", 8) for s_ in (-1, 1)]
    if falls: grains(C, R, t, falls)
    return HM
def tooth(M, L, m):   # a long round tooth. L: [(point, thickness)]
    a = np.linspace(0, TAU, 17)[:16]; P = [(p[0] + r * math.cos(h), p[1] + r * math.sin(h), p[2]) for p, r in L for h in a]; n = 16
    return mesh("tooth", P, F=[(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(L) - 1) for j in range(n)], mat=m, M=M, smooth=True)
def grains(C, R, t, k=1., n=9000, seed=2):   # sand runs down from its body all the time
    rg = np.random.default_rng(seed); n = int(n * k); i = rg.integers(0, len(C), n); a = rg.uniform(0, TAU, n); life = rg.uniform(.5, 1.2, n); u = ((t + rg.random(n) * 9) / life) % 1; f = (u * life) ** 2 * 4.9 * np.maximum(1, R[i].max() ** .5); D = np.stack([np.cos(a), np.sin(a), np.zeros(n)], 1); P = C[i] + D * R[i][:, None] * (1.0 + .12 * u[:, None]); P[:, 2] -= f + R[i] * .5; ok = P[:, 2] > .02; s = R.max() * .006 * rg.uniform(.5, 2.2, n) ** 1.3; dots(P[ok], s[ok], once("grain", lambda: (lambda n_: n_.end(n_("BsdfPrincipled", Base_Color=lin("#a8753c"), Roughness=.8)))(N("grain"))), 3.)
def dots(P, s, mat, long=1., name="dots", D=None):   # many small grains in one shape. long: stretched the way they fall
    ic = A([(0, 0, 1), (.9, 0, -.4), (-.45, .78, -.4), (-.45, -.78, -.4)]); F = np.array([(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)]); s = np.broadcast_to(np.asarray(s, float), (len(P),)); V_ = ic[None] * np.stack([s, s, s * long], 1)[:, None]; return mesh(name, (np.asarray(P)[:, None] + V_).reshape(-1, 3), tri=(F[None] + 4 * np.arange(len(P))[:, None, None]).reshape(-1, 3), mat=mat, smooth=False) if len(P) else None
