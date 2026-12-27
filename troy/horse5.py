"""The wooden horse of film 5: about nine metres high, made of old boards that follow the body, on four wheels. All our own.
It looks to -y. The belly is made of the blue boards of a small boat, one can still read WEXB. In the left flank (+x) is a small door."""
from troy5 import *
BC = 4.75   # height of the middle of the body
PY = [-3.25, -3.05, -2.7, -2.0, -1.0, .2, 1.3, 2.1, 2.7, 3.05, 3.25]; RX = [.10, .55, .98, 1.32, 1.44, 1.38, 1.46, 1.44, 1.12, .62, .12]; RZ = [.10, .58, 1.02, 1.42, 1.50, 1.36, 1.44, 1.46, 1.15, .65, .12]; CZ = [.45, .40, .30, .12, .02, -.03, .02, .10, .20, .28, .32]
def prof(y):
    from scipy.interpolate import PchipInterpolator as PI
    if "f" not in _P: _P["f"] = [PI(PY, q) for q in (RX, RZ, CZ)]
    return [f(y) for f in _P["f"]]
_P = {}
DOOR = (-.82, .82, 4.02, 5.92)   # y from, y to, z from, z to
class Boards:   # many boards in one shape. Every board has its own colour and its own piece of wood
    def __init__(s, seed=1): s.P, s.F, s.C, s.U = [], [], [], []; s.rg = rgf(seed)
    def strip(s, L, w, th, blue=0., uv=None, dark=None):   # L: (middle, across, out) along the board; w: width at every point
        n = len(L); b = len(s.P); c = (dark if dark is not None else s.rg.random(), blue, s.rg.random()); w = np.broadcast_to(w, n); d = 0.; o = s.rg.uniform(0, 9)
        for i, (p, a, e) in enumerate(L):
            p, a, e = A(p), A(a), A(e); d += 0 if i == 0 else float(np.linalg.norm(p - A(L[i - 1][0]))); h = w[i] / 2; r = min(.018, th * .3)
            for u, v in ((-h, 0), (-h, th - r), (-h + r, th), (h - r, th), (h, th - r), (h, 0)): s.P.append(tuple(p + a * u + e * v)); s.C.append(c); s.U.append((uv(p, u) if uv else (d + o * 3, u + o)))
        m = 6; s.F += [(b + i * m + j, b + i * m + (j + 1) % m, b + (i + 1) * m + (j + 1) % m, b + (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
        for k in (0, n - 1): q = b + k * m; s.F += [(q, q + 1, q + 4, q + 5), (q + 1, q + 2, q + 3, q + 4)]
    def end(s, name, mat, M=None): o = mesh(name, s.P, F=s.F, mat=mat, uv=s.U, smooth=False, M=M); color(o, s.C); return o
def m_board():   # old wood, every board another tone; blue paint of the boat with white letters where c.y is 1
    def f():
        n = N("board5"); c = n("SeparateColor", i0=n("Attribute", {"attribute_name": "c"}).outputs["Color"]).outputs; r, bl_, r2 = c[0], c[1], c[2]; uv = uvc(n); u, v, _ = n.xyz(uv); gv = n("CombineXYZ", X=n.math("ADD", v, n.math("MULTIPLY", r2, 7.)), Y=u).outputs[0]; T = lambda k: n.tex(ph("weathered_brown_planks", k), n("CombineXYZ", X=n.math("MULTIPLY", u, .35), Y=n.math("ADD", n.math("MULTIPLY", v, .33), n.math("MULTIPLY", r2, 3.))).outputs[0], 1., k != "Diffuse", 0)
        p = n("CombineXYZ", X=n.math("MULTIPLY", u, .9), Y=n.math("MULTIPLY", v, 16.), Z=n.math("MULTIPLY", r2, 50.)).outputs[0]; g = n("TexNoise", Vector=p, Scale=1., Detail=9., Roughness=.68, Distortion=.6).outputs[0]; tone = n.ramp(r, [(0, lin("#8a5a30")), (.22, lin("#b07c48")), (.40, lin("#c99a62")), (.55, lin("#7a5236")), (.70, lin("#a8855c")), (.86, lin("#d2aa74")), (1, lin("#94663a"))], "CONSTANT")
        w = n.mix(n.math("MULTIPLY", n.rng(g, .42, .66), .72), tone, n.scale(tone, (.34, .30, .26))); w = n.mix(.42, w, n.mix(1., n.scale(T("Diffuse"), 2.8), tone, "MULTIPLY")); big = n("TexNoise", Vector=n.scale(n.obj(), 1.1), Scale=1., Detail=8., Roughness=.7).outputs[0]; w = n.mix(n.math("MULTIPLY", n.rng(big, .52, .72), .35), w, lin("#b9ab94"))
        im = Image.new("L", (2048, 512), 0); d = ImageDraw.Draw(im); from world import font; ft = font(470); tw = d.textlength("WEXB", font=ft); d.text(((2048 - tw) / 2, -28), "WEXB", fill=255, font=ft); pt = os.path.join(CACHE, "wexb.png"); im.transpose(Image.FLIP_TOP_BOTTOM).save(pt); t = n("TexImage", {"extension": "CLIP"}); t.image = bpy.data.images.load(pt); t.image.colorspace_settings.name = "Non-Color"; n.set(t.inputs[0], uv)
        ch = n.rng(n("TexNoise", Vector=n("CombineXYZ", X=n.math("MULTIPLY", n.xyz(n.obj())[1], 2.2), Y=n.math("MULTIPLY", n.xyz(n.obj())[2], 7.), Z=n.xyz(n.obj())[0]).outputs[0], Scale=1., Detail=10., Roughness=.74).outputs[0], .60, .56); pb = n.mix(n.math("MULTIPLY", g, .5), lin("#2f78b4"), lin("#1f5688")); pb = n.mix(t.outputs[0], pb, lin("#f4efe2")); c = n.mix(n.math("MULTIPLY", bl_, ch), w, pb); hgt = n.math("ADD", n.math("MULTIPLY", g, -.6), n.math("MULTIPLY", n.math("MULTIPLY", bl_, ch), .25))
        return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=n.math("SUBTRACT", .72, n.math("MULTIPLY", n.math("MULTIPLY", bl_, ch), .28)), Specular_IOR_Level=.35, Normal=n("Bump", Strength=.8, Distance=.03, Height=hgt)), .5)
    return once("board5", f)
def ring(y, a, off=0.):   # a point on the body: a = 0 is his left side (+x), 90 the back
    rx, rz, cz = prof(y); return A((rx * math.cos(a) * 1. + off * math.cos(a), y, BC + cz + rz * math.sin(a) + off * math.sin(a)))
def frame_(y, a):
    e = .02; t = ring(min(3.24, y + e), a) - ring(max(-3.24, y - e), a); t /= np.linalg.norm(t); c = ring(y, a + .02) - ring(y, a - .02); c /= np.linalg.norm(c); n = np.cross(c, t); n /= np.linalg.norm(n); q = ring(y, a) - A((0, y * .72, BC + float(prof(y)[2]))); return ring(y, a), c, n if n @ q > 0 else -n
def indoor(y, a): p = ring(y, a); return p[0] > .3 and DOOR[0] < y < DOOR[1] and DOOR[2] < p[2] < DOOR[3]
def belly_uv(p, u): return ((p[1] + 1.9) / 3.8, .5 + 0 * u)
def bodyboards(part="body"):
    B_ = Boards(4 if part == "body" else 5); K = 34; Y = np.linspace(-3.2, 3.2, 81); rg = rgf(12)
    for k in range(K):
        a = TAU * (k + .5) / K; da = TAU / K; deg = math.degrees(a) % 360; blue = 1. if 214 < deg < 346 else 0.
        cuts = sorted([-3.2, 3.2] + [c for c in (rg.uniform(-2.2, -.95), rg.uniform(.95, 2.3)) if rg.random() < .8]); lines = []
        for c0, c1 in zip(cuts[:-1], cuts[1:]):
            run = []
            for y in Y:
                if y < c0 - .001 or y > c1 + .001: continue
                if indoor(y, a) != (part == "door"):
                    if len(run) > 1: lines.append(run)
                    run = []; continue
                run.append(y)
            if len(run) > 1: lines.append(run)
        for run in lines:
            L = [frame_(y, a) for y in run]; w = [max(.02, float(np.linalg.norm(ring(y, a + da / 2) - ring(y, a - da / 2))) - .005) for y in run]; th = .075 + rg.uniform(-.012, .014)
            kv = lambda p, u, a=a: ((p[1] + 1.95) / 3.8, ((math.degrees(a + u / 1.45) % 360) - 291) / 36) if p[0] > 0 else (9., 9.)
            B_.strip([(p + n * rg.uniform(-.004, .004), c, n) for p, c, n in L], w, th, blue, kv if blue else None)
    return B_
def along(L, R, K, seed, a0=0., th=.06, flat=1., skip=()):   # boards round a bent limb. L: way, R: (half width, half height)
    B_ = Boards(seed); L = [A(p) for p in cv(L, 22)]; R = np.array([np.interp(np.linspace(0, 1, 22), np.linspace(0, 1, len(R)), [r[i] for r in R]) for i in (0, 1)]).T; T = np.gradient(np.array(L), axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    for k in range(K):
        if k in skip: continue
        a = a0 + TAU * (k + .5) / K; Q = []; W = []
        for p, t, (rx, rz) in zip(L, T, R):
            x = A((1., 0, 0)); u = np.cross(t, x); u = u / np.linalg.norm(u); u = u if u[2] > 0 or abs(u[2]) < 1e-6 else -u; f = lambda b: x * rx * np.sign(math.cos(b)) * abs(math.cos(b)) ** flat + u * rz * np.sign(math.sin(b)) * abs(math.sin(b)) ** flat; c = f(a + .05) - f(a - .05); c /= np.linalg.norm(c) + 1e-9; n = np.cross(c, t); n /= np.linalg.norm(n) + 1e-9; n = n if n @ f(a) > 0 else -n; Q.append((p + f(a), c, n)); W.append(max(.02, float(np.linalg.norm(f(a + math.pi / K) - f(a - math.pi / K))) - .008))
        B_.strip(Q, W, th + B_.rg.uniform(-.008, .01))
    return B_
def wheel5():   # a heavy wheel of boards with a bronze tyre; it turns round x
    B_ = Boards(9); R = .92
    for i in range(7): z = (i - 3) * .262; h = math.sqrt(max(.02, R * R - (abs(z) + .06) ** 2)); B_.strip([((-.09, y, z), (0, 0, 1), (1, 0, 0)) for y in (-h, 0, h)], .252, .18)
    B_.end("wheelb", m_board()); br = m_bronze5("#a8743a", .35, 1.2); n = 48; P = []
    for a in np.linspace(0, TAU, n, endpoint=False): P += [(x, r * math.cos(a), r * math.sin(a)) for x, r in ((-.15, .86), (-.15, .97), (.15, .97), (.15, .86))]
    mesh("tyre", P, F=[(i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + j) for i in range(n) for j in range(4)], mat=br, smooth=False); cyl((-.24, 0, 0), (.24, 0, 0), .20, br, None, 20); [ball("rivet", (q * .15, .915 * math.cos(a), .915 * math.sin(a)), .035, br, 8) for a in np.arange(12) * TAU / 12 for q in (-1, 1)]; [box_((q * .13 - .03, -.62, z - .07), (q * .13 + .03, .62, z + .07), wood5("#5e4028"), .01) for q in (-1, 1) for z in (-.42, .42)]
def nails(P, r=.028): m = m_bronze5("#b9813f", .35, .8); me = shape("nail5", lambda: ball("nail", (0, 0, 0), .028, m, 8)); return P
def horsebody():
    mb = m_board(); br = m_bronze5("#c08a42", .30, 1.1); gd = m_bronze5("#e8b048", .20, .6); rope = rope5(); bodyboards().end("hbody", mb)
    along([(0, -1.75, 5.55), (0, -2.75, 6.5), (0, -3.45, 7.55), (0, -3.75, 8.35)], [(1.02, 1.22), (.80, .98), (.60, .74), (.50, .56)], 18, 21, .1).end("hneck", mb)   # neck
    along([(0, -3.30, 8.42), (0, -4.0, 8.20), (0, -4.75, 7.62), (0, -5.42, 7.02)], [(.46, .56), (.52, .62), (.37, .45), (.33, .36)], 14, 22, .0, .06, .72).end("hhead", mb); B_ = Boards(23)   # head, and boards that close its front and its back
    for i in range(5): x = (i - 2) * .125; B_.strip([((x, -5.42, 7.03) + A((0, -.28, -.25)) * 0 + A((0, .24, -.27)) * q, (1, 0, 0), (0, -.75, -.66)) for q in (-1., 0, 1.)], .12, .07)
    for i in range(6): x = (i - 2.5) * .15; B_.strip([((x, -3.28 + .10 * q * q, 8.42 + .50 * q), (1, 0, 0), (0, 1, .1)) for q in (-1., 0, 1.)], .145, .07)
    B_.end("hcaps", mb); dk = plain_("#1a100a", .95); tube(cv([(0, -3.35, 8.42), (0, -4.0, 8.20), (0, -4.75, 7.62), (0, -5.36, 7.08)], 12), np.array([.40, .46, .46, .44, .42, .39, .37, .35, .33, .32, .31, .28]), dk, 14, "core")
    for s_ in (-1, 1):   # ears, eyes, nostrils, bridle
        mesh("ear5", [(s_ * .06, -3.60, 8.86), (s_ * .50, -3.66, 8.70), (s_ * .36, -3.78, 9.55), (s_ * .10, -3.36, 8.86), (s_ * .50, -3.42, 8.70), (s_ * .34, -3.62, 9.55)], tri=[(0, 1, 2), (3, 5, 4), (0, 2, 5), (0, 5, 3), (1, 4, 5), (1, 5, 2), (0, 3, 4), (0, 4, 1)], mat=wood5("#8a5a30"), smooth=False); E = Matrix.Translation((s_ * .535, -4.05, 8.36)) @ Matrix.Rotation(s_ * math.radians(8), 4, "Z")
        for r, c, d in ((.27, br, .00), (.215, plain_("#f2ead6", .4, 0., .4), .05), (.125, plain_("#1f8f98", .3, 0., .6), .085), (.070, plain_("#0e0b0a", .2, 0., .8), .105)): o = ball("heye", (0, 0, 0), 1., c, 28); o.matrix_world = E @ Matrix.Translation((s_ * d, 0, 0)) @ Matrix.Diagonal((.06, r, r * .82, 1))
        o = ball("nose", (0, 0, 0), 1., plain_("#17100b", .9), 18); o.matrix_world = Matrix.Translation((s_ * .325, -5.28, 7.10)) @ Matrix.Rotation(math.radians(40), 4, "X") @ Matrix.Diagonal((.06, .11, .07, 1)); tube([(s_ * .60, -3.72, 8.05), (s_ * .54, -4.30, 7.72), (s_ * .44, -4.95, 7.35)], .035, rope, 8, "bridle"); ball("bsun", (s_ * .60, -3.72, 8.05), .13, gd, 16)
    Y = [(-4.95, 7.35 + .13, .44, .47), (-3.98, 8.02, .57, .68)]
    for y, z, a, b in Y: tube([(a * 1.02 * math.cos(q), y - .50 * b * math.sin(q) * .9, z + b * math.sin(q) * .80) for q in np.linspace(0, TAU, 30)], .040, rope, 8, "bridle")
    o = ball("brow", (0, 0, 0), 1., gd, 24); o.matrix_world = Matrix.Translation((0, -4.42, 8.44)) @ Matrix.Rotation(math.radians(38), 4, "X") @ Matrix.Diagonal((.17, .17, .05, 1)); rg = rgf(31)
    for i in range(23):   # the mane: thick tufts of rope that fall to both sides
        u = i / 22; p = A(cv([(0, -3.35, 9.0), (0, -2.95, 8.55), (0, -2.35, 7.75), (0, -1.55, 6.75)], 23)[i])
        for s_ in (-1, 1):
            for k in range(3): L_ = rg.uniform(.75, 1.15); a = rg.uniform(-.15, .15); tube(cv([p + (0, a, -.05), p + (s_ * .22, a + .10, .20), p + (s_ * (.55 + .28 * u), a + .10, -.10), p + (s_ * (.66 + .34 * u) + rg.uniform(-.08, .08), a + .05, -L_)], 12), np.linspace(.062, .028, 12), rope, 7, "mane")
    for i in range(26): a = rg.uniform(0, TAU); r = .10 * math.sqrt(rg.random()); d = (r * math.cos(a), r * math.sin(a)); tube(cv([(d[0], 3.0, 5.25 + d[1]), (d[0] * 1.6, 3.55, 5.35 + d[1]), (d[0] * 3 + rg.normal(0, .05), 3.95 + d[1] * 2, 4.5), (d[0] * 4 + rg.normal(0, .07), 3.85 + d[1] * 3, 3.1 + rg.uniform(-.3, .3))], 16), np.linspace(.05, .03, 16), rope, 7, "tail")
    tube([(.17 * math.cos(q), 3.60 + .05 * math.sin(q), 5.18 + .17 * math.sin(q)) for q in np.linspace(0, TAU, 16)], .05, gd, 8, "tring")
    for s_ in (-1, 1):   # four legs, with bronze at the knees and the feet
        for j, y in enumerate((-2.05, 2.05)):
            k = -1 if j == 0 else 1; G = [(s_ * .86, y, 4.55), (s_ * .92, y + k * .02, 3.6), (s_ * .90, y + (.10 if j == 0 else .22), 2.65), (s_ * .90, y - (0 if j == 0 else .02), 1.55)]; along(G, [(.44, .62), (.38, .50), (.23, .28), (.27, .33)], 10, 40 + j * 3 + s_, .2, .055).end("hleg", mb)
            ps = cv(G, 22)
            for q, r in ((12, (.31, .37)), (21, (.35, .41))): p = ps[q]; tube([(p[0] + r[0] * math.cos(a), p[1] + r[1] * math.sin(a), p[2]) for a in np.linspace(0, TAU, 26)], .055, br, 8, "band")
            box_((s_ * .90 - .36, y - .42, 1.36), (s_ * .90 + .36, y + .42, 1.60), wood5("#5e4028"), .05)
    F = Boards(50); [F.strip([((x, i * .29 - 3.05, 1.17), (0, 1, 0), (0, 0, 1)) for x in (-1.62, 0, 1.62)], .275, .10) for i in range(22)]; F.end("hfloor", mb); w_ = wood5("#6a4628"); k = Kit(Matrix()); [k.box((q * 1.25 - .14, -3.35, .86), (q * 1.25 + .14, 3.5, 1.17), w_) for q in (-1, 1)]; [k.box((-1.7, y - .13, .78), (1.7, y + .13, .96), w_) for y in (-2.35, 2.35)]; k.end(.03)
    for y in (-2.35, 2.35): cyl((-1.95, y, .97), (1.95, y, .97), .085, br, None, 16)
    for s_ in (-1, 1): tube(cv([(s_ * 1.25, -3.35, 1.0), (s_ * 1.0, -4.1, .6), (s_ * .5, -5.0, .10), (s_ * .4, -6.4, .05)], 20), .055, rope, 8, "pull"); tube([(s_ * 1.25 + .16 * math.cos(a), -3.38, 1.0 + .16 * math.sin(a)) for a in np.linspace(0, TAU, 16)], .035, br, 8, "eyelet")
    for y in (-2.3, -1.52, 1.52, 2.2):   # ropes and bronze nails hold the body together
        rx, rz, cz = prof(y); off = .10
        if y in (-1.52, 1.52): [tube([(ring(y + d, a, off)) for a in np.linspace(0, TAU, 48)], .045, rope, 8, "hoop") for d in (-.06, .03, .12)]
        else: tube([tuple(ring(y, a, .085)) for a in np.linspace(0, TAU, 48)], .05, br, 6, "hoopb", True, 1.); me = [ball("hn", tuple(ring(y, a, .15)), .045, gd, 8) for a in np.arange(24) * TAU / 24]
    o = ball("chest", (0, 0, 0), 1., gd, 32); o.matrix_world = Matrix.Translation((0, -3.18, 5.25)) @ Matrix.Diagonal((.42, .10, .42, 1)); [tube([(.44 * math.cos(a), -3.20, 5.25 + .44 * math.sin(a)), (.72 * math.cos(a), -3.10, 5.25 + .72 * math.sin(a))], [.06, .012], gd, 6, "cray") for a in np.arange(12) * TAU / 12]
    y0, y1, z0, z1 = DOOR; w = wood5("#5e4028"); xs = lambda z: float(prof(0.)[0]) * math.sqrt(max(0, 1 - ((z - BC - prof(0.)[2]) / prof(0.)[1]) ** 2)); Z = np.linspace(z0, z1, 12); [tube([(xs(z) + .06, y, z) for z in Z], .07, w, 8, "jamb") for y in (y0, y1)]; [tube([(xs(z) + .06, y, z) for y in np.linspace(y0, y1, 8)], .07, w, 8, "jamb") for z in (z0, z1)]
def rope5(): return once("rope5", lambda: (lambda n: (lambda p: fin(n, n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(p, 6.), Scale=1., Detail=6.).outputs[0], lin("#8a6638"), lin("#e8cf96")), Roughness=.9, Normal=n("Bump", Strength=.9, Distance=.03, Height=n("TexWave", {"bands_direction": "DIAGONAL"}, Vector=p, Scale=7., Distortion=1.).outputs[0]))))(n.obj()))(N("rope5")))
def doorboards():
    bodyboards("door").end("hdoor", m_board()); br = m_bronze5("#c08a42", .30, 1.1); y0, y1, z0, z1 = DOOR
    for z in (z0 + .35, z1 - .40): a = math.asin((z - BC - float(prof(0.)[2])) / float(prof(0.)[1])); tube([tuple(ring(y, a, .10)) for y in np.linspace(y0 + .08, y1, 10)], .045, br, 8, "hinge")
    z = (z0 + z1) / 2; tube([(ring(y0 + .22, 0., .14 + .05 * math.sin(q))[0], y0 + .22, z + .14 * math.cos(q)) for q in np.linspace(0, math.pi, 10)], .022, br, 8, "grip")
def inner():   # what is behind the door: ribs, straw, a blanket, a small lamp
    w = wood5("#5e4028"); [tube([tuple(ring(y, a, -.08)) for a in np.linspace(-2.9, 2.9 + .6, 40) if not indoor(y, a)], .06, w, 6, "rib") for y in (-2.4, -1.6, 1.6, 2.4)]; F = Boards(60); [F.strip([((x, y, 3.82), (0, 1, 0), (0, 0, 1)) for x in (-1.0, 0, 1.0)], .24, .06) for y in np.arange(-2.4, 2.4, .25)]; F.end("hin", m_board()); rg = rgf(8); C_ = np.stack([rg.uniform(-.9, .9, 900), rg.uniform(-2., 2., 900), 3.90 + rg.uniform(0, .10, 900)], 1); cards5(C_, rg.normal(size=(900, 3)) * (.4, .4, 1), .10, m_leaf5("#c9a04a", "#f0d890"), 4, 2.4)
def horse(M, door=0., roll=0., lit=0., col=(.25, 1., .45), name="horse"):   # door: 0 shut .. 1 wide open. roll: metres it has rolled. lit: light inside
    L = []; put_ = lambda me, m, nm: L.append(o := bpy.data.objects.new(nm, me)) or (bpy.context.scene.collection.objects.link(o), setattr(o, "matrix_world", M @ m)); put_(shape("horsebody", horsebody), Matrix(), name); [put_(shape("wheel5", wheel5), Matrix.Translation((s_ * 1.72, y, .97)) @ Matrix.Rotation(roll / .97, 4, "X"), "hwheel") for s_ in (-1, 1) for y in (-2.35, 2.35)]
    h = A((float(prof(DOOR[1])[0]) * .93 + .06, DOOR[1], 0)); put_(shape("horsedoor", doorboards), Matrix.Translation(h) @ Matrix.Rotation(math.radians(118 * door), 4, "Z") @ Matrix.Translation(-h), "hdoor"); put_(shape("horsein", inner), Matrix(), "hin")
    if lit > 0: l = bpy.data.lights.new("hlamp", "POINT"); l.color = col; l.energy = 260 * lit * M.to_scale()[0] ** 2; l.shadow_soft_size = .15 * M.to_scale()[0]; o = bpy.data.objects.new("hlamp", l); bpy.context.scene.collection.objects.link(o); o.location = M @ Vector((-.5, -.2, 5.2)); L.append(o)
    return L
