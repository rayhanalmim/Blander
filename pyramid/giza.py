"""The white desert of film 4: sand, the pyramid of 20,000 blocks, the giant door, the hut, palms, the old city, the sky at every hour.
Blender space: he works around (0, 0). The door stands at y = 52, the pyramid behind it. The front looks to -y."""
from stage import *; from stage import _m; from clay import A; from halls import shape, kitbash
from sets import clock; import far; from far import cards, blob, hidden
from snake import dots; from cat import cord, colour
from PIL import ImageDraw
PB, PH, PY = 125., 158., 190.   # half base, height, middle of the pyramid
def dune(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y); s = lambda a, b: np.clip((r - a) / (b - a), 0, 1) ** 2; px = np.maximum(np.abs(x) - PB - 25, np.abs(y - PY) - PB - 25); fl = np.clip(px / 90, 0, 1); near = .16 * np.sin(x * .33 + .8 * np.sin(y * .17)) * np.cos(y * .27 + .5) * s(9, 26)
    ph_ = x * .021 + y * .012 + 1.1 * np.sin(y * .009 + 1) + .5 * np.sin(x * .013 - y * .006); saw = (ph_ / TAU * 2.2) % 1; sh = np.where(saw < .72, saw / .72, (1 - saw) / .28); sh = sh * sh * (3 - 2 * sh); return near + fl * s(70, 260) * (sh * (9 + 5 * np.sin(x * .004 + y * .003)) + 5 * np.sin(x * .007) * np.cos(y * .006)) + 60 * np.clip((r - 900) / 1500, 0, 1) ** 1.3 * (1 + .5 * np.sin(x * .0032 + 2) * np.cos(y * .0027))
def m_sandw(c1="#c9a878", c2="#f0dcb4"):   # white sand with wind ripples and glitter
    def f():
        n = N("sandw"); p = n.pos(); t_ = ph("coast_sand_01"); g = n.tex(t_, p, .35); big_ = n("TexNoise", Vector=n.scale(p, .02), Scale=1., Detail=8., Roughness=.6).outputs[0]; mid = n("TexNoise", Vector=n.scale(p, .35), Scale=1., Detail=8., Roughness=.65).outputs[0]; c = n.mix(n.rng(big_, .32, .68), lin(c1), lin(c2)); c = n.mix(n.rng(mid, .5, .8, 0, .35), c, lin("#a57d4e")); c = n.mix(.45, c, g, "OVERLAY")
        w = n("TexWave", {"bands_direction": "Y"}, Vector=n.scale(p, (.7, 1.9, .5)), Scale=1.25, Distortion=6., Detail=3., Detail_Scale=.6).outputs[1]; w2 = n("TexWave", {"bands_direction": "DIAGONAL"}, Vector=n.scale(p, .05), Scale=1.6, Distortion=9., Detail=4.).outputs[1]; sp = n.rng(n("TexNoise", Vector=n.scale(p, 90.), Scale=1., Detail=1.).outputs[0], .74, .78)
        return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=n.math("SUBTRACT", .90, n.math("MULTIPLY", sp, .6)), Normal=n("Bump", Strength=.5, Distance=.06, Height=n.math("ADD", n.math("MULTIPLY", w, .75), n.math("MULTIPLY", mid, 1.3)), Normal=n("Bump", Strength=.45, Distance=.9, Height=w2)).outputs[0]))
    return once("sandw" + c1, f)
def land(nx=340, ny=400):
    u = np.linspace(-1, 1, nx); x = np.sign(u) * np.abs(u) ** 2.2 * 2600; a = np.linspace(-(900 ** (1 / 2.2)), 3600 ** (1 / 2.2), ny); y = np.sign(a) * np.abs(a) ** 2.2; X, Y = np.meshgrid(x, y); i0 = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); return mesh("land", np.stack([X, Y, dune(X, Y)], -1).reshape(-1, 3), F=np.stack([i0, i0 + 1, i0 + nx + 1, i0 + nx], 1), mat=m_sandw(), smooth=True)
def m_block(tex="sandstone_cracks", k=.30, bump=.7):   # cut stone; every block has its own colour (attribute c)
    def f():
        n = N("block"); p = n.pos(); t_ = n.tex(ph(tex), p, k); h = n.tex(ph(tex, "Displacement"), p, k, True); c = n.mix(.62, n("Attribute", {"attribute_name": "c"}).outputs["Color"], t_, "OVERLAY"); big_ = n("TexNoise", Vector=n.scale(p, .05), Scale=1., Detail=7., Roughness=.65).outputs[0]; c = n.mix(n.rng(big_, .45, .75, 0, .35), c, lin("#8a6a48")); up = n.xyz(n("NewGeometry").outputs["Normal"])[2]; c = n.mix(n.rng(up, .5, .95, 0, .75), c, lin("#ecd6ac")); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.86, Normal=n("Bump", Strength=bump, Distance=.08, Height=n.math("ADD", h, n("TexNoise", Vector=n.scale(p, 1.6), Scale=1., Detail=7.).outputs[0])).outputs[0]))
    return once(f"block{tex}{k}", f)
BF = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def bricks(C, H_, col, mat, R=None, name="bricks", bev=0.):   # many stones in one shape. C: middles, H_: half sizes, col: colours, R: turned by these degrees round z
    C, H_ = np.asarray(C, float).reshape(-1, 3), np.broadcast_to(np.asarray(H_, float), (len(C), 3)); q = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float); V_ = q[None] * H_[:, None]
    if R is not None: a = np.radians(np.broadcast_to(R, (len(C),))); c, s = np.cos(a)[:, None], np.sin(a)[:, None]; V_ = np.stack([V_[..., 0] * c - V_[..., 1] * s, V_[..., 0] * s + V_[..., 1] * c, V_[..., 2]], -1)
    o = mesh(name, (C[:, None] + V_).reshape(-1, 3), F=(BF[None] + 8 * np.arange(len(C))[:, None, None]).reshape(-1, 4), mat=mat, smooth=False); colour(o, np.repeat(np.broadcast_to(col, (len(C), 3)), 8, 0))
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2; b.limit_method = "ANGLE"
    return o
LIME, WARM = A((.74, .64, .47)), A((.52, .39, .235))
def pyramid(k=1., at=(0, PY), B=PB, H_=PH, n=96, seed=1, bl=3.1, cap=True, white=.12, hole=None, base=0.):   # k: how much of it stands. Every course is made of single stones
    rg = np.random.default_rng(seed); h = H_ / n; m = max(1, int(round(n * k))); C, S_, K = [], [], []; dep = min(3.4, B / n * 2.6)
    for i in range(m):
        b = B * (1 - i / n); z = base + h * (i + .5)
        for s in range(4):
            L = 2 * b; q = max(1, int(L / bl)); e = np.sort(rg.uniform(-.28, .28, q - 1) + np.arange(1, q)) / q if q > 1 else np.array([]); e = np.concatenate([[0], e, [1]]) * L - b; mid = (e[1:] + e[:-1]) / 2; hw = np.maximum((e[1:] - e[:-1]) / 2 - .035, .02); d = -b + dep / 2 + rg.normal(0, .10, q) - .22 * (rg.random(q) < .06) * -1; ok = np.ones(q, bool)
            if i == m - 1 and k < .995: ok = rg.random(q) < .7
            if s == 0 and hole and z < hole[1]: ok &= np.abs(mid) - hw > hole[0]
            x, y = mid[ok], d[ok]; hx, hy = hw[ok], np.full(ok.sum(), dep / 2); (x, y, hx, hy) = [(x, y, hx, hy), (-y, x, hy, hx), (-x, -y, hx, hy), (y, -x, hy, hx)][s]; C.append(np.stack([x + at[0], y + at[1], np.full(len(x), z)], 1)); S_.append(np.stack([hx, hy, np.full(len(x), h / 2 - .02)], 1)); g = rg.random(len(x))[:, None]; K.append((LIME * g + WARM * (1 - g)) * rg.uniform(.82, 1.12, (len(x), 1)))
    bricks(np.concatenate(C), np.concatenate(S_), np.clip(np.concatenate(K), 0, 1), m_block(), name="pyramid"); a = B - dep * .8; z1 = base + h * m - .3; r1 = max(.05, a * (1 - z1 / H_)); mesh("core", [(at[0] - a, at[1] - a, base - 1), (at[0] + a, at[1] - a, base - 1), (at[0] + a, at[1] + a, base - 1), (at[0] - a, at[1] + a, base - 1), (at[0] - r1, at[1] - r1, z1), (at[0] + r1, at[1] - r1, z1), (at[0] + r1, at[1] + r1, z1), (at[0] - r1, at[1] + r1, z1)], F=[(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat=plain_("#8a6b45", .9), smooth=False)
    if k > .995 and white:   # smooth white stone at the top, and a point of gold
        z0 = base + H_ * (1 - white); w = B * white + .25; gp = .36; w1 = w * gp; z1 = base + H_ * (1 - white * gp); P = lambda w_, z: [(at[0] - w_, at[1] - w_, z), (at[0] + w_, at[1] - w_, z), (at[0] + w_, at[1] + w_, z), (at[0] - w_, at[1] + w_, z)]; mesh("casing", P(w, z0) + P(w1, z1), F=[(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], mat=m_white_(), smooth=False); q = P(w1 * 1.02, z1) + [(at[0], at[1], base + H_ + .6)]; mesh("goldtop", q, F=[(0, 1, 4, 4), (1, 2, 4, 4), (2, 3, 4, 4), (3, 0, 4, 4)] and None, tri=[(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (2, 1, 0), (3, 2, 0)], mat=m_gold(), smooth=False)
def m_white_(k=.5): return pbr("white_rough_plaster", k, "#f3e6cc", .6, 1.25, (.35, .75), .35, .02)
def m_gold(rough=.22, col="#e2a431"):
    def f(): n = N("gold"); co = n.pos(); a = n("TexNoise", Vector=n.scale(co, 1.7), Scale=1., Detail=8., Roughness=.7).outputs[0]; b = n("TexNoise", Vector=n.scale(co, 24.), Scale=1., Detail=4.).outputs[0]; return n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(a, .42, .75), lin(col), lin("#9a5f16")), Metallic=1., Roughness=n.math("ADD", rough, n.math("MULTIPLY", a, .22)), Normal=n("Bump", Strength=.12, Distance=.02, Height=b)))
    return once(f"goldm{rough}{col}", f)
def m_blue(col="#1b8f95"): return once("turq" + col, lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(n.pos(), 3.), Scale=1., Detail=6.).outputs[0], lin(col), lin("#0d4f63")), Roughness=.25, Coat_Weight=.8, Coat_Roughness=.1)))(N("turq")))
# ---- pictures cut in stone: our own signs, all of them tell the story (sun, stone, cat, sand clock, snake, star, note, hand)
def sign(d, k, x, y, s, c):
    w = max(2, int(s * .09)); L = lambda *q, w=w: d.line([(x + a * s, y + b * s) for a, b in q], fill=c, width=w, joint="curve"); E = lambda a, b, r, r2=None, f=None: d.ellipse([x + (a - r) * s, y + (b - (r2 or r)) * s, x + (a + r) * s, y + (b + (r2 or r)) * s], outline=c, width=w, fill=f)
    if k == 0: E(.5, .5, .22); [L((.5 + .30 * math.cos(q), .5 + .30 * math.sin(q)), (.5 + .43 * math.cos(q), .5 + .43 * math.sin(q))) for q in np.arange(8) * TAU / 8]
    if k == 1: L((.15, .82), (.5, .18), (.85, .82), (.15, .82)); L((.32, .52), (.68, .52))
    if k == 2: L((.2, .9), (.2, .45), (.25, .2), (.38, .36), (.52, .36), (.62, .2), (.66, .48), (.8, .7), (.8, .9), (.2, .9)); E(.36, .5, .025, f=c); E(.53, .5, .025, f=c)
    if k == 3: L((.2, .1), (.8, .1), (.5, .5), (.8, .9), (.2, .9), (.5, .5), (.2, .1)); L((.38, .78), (.62, .78))
    if k == 4: L(*[(.08 + .84 * u, .5 + .20 * math.sin(u * 12.6)) for u in np.linspace(0, 1, 24)]); E(.92, .46, .06, f=c)
    if k == 5: L(*[(.5 + (.42 if i % 2 == 0 else .17) * math.sin(i * TAU / 10), .5 - (.42 if i % 2 == 0 else .17) * math.cos(i * TAU / 10)) for i in range(11)])
    if k == 6: d.rectangle([x + .2 * s, y + .12 * s, x + .8 * s, y + .88 * s], outline=c, width=w); [L((.32, q), (.68, q)) for q in (.32, .48, .64)]
    if k == 7: [L((.1 + .16 * i, .9), (.1 + .16 * i, .3 + .1 * abs(i - 2.5))) for i in range(6)]; L((.08, .9), (.92, .9))
def glyphs(w, h, seed, px=1024, cols=4):   # white on black, as a height
    rg = np.random.default_rng(seed); W_, H_ = px, int(px * h / w); im = Image.new("L", (W_, H_), 0); d = ImageDraw.Draw(im); s = W_ / cols; rows = max(1, int(H_ / s))
    for i in range(cols): i and d.line([(i * s, 0), (i * s, H_)], fill=140, width=max(2, int(s * .03)))
    for j in range(rows):
        for i in range(cols): sign(d, int(rg.integers(0, 8)), i * s + s * .14, j * (H_ / rows) + s * .14, s * .72, 255)
    p = os.path.join(TMP, f"gl_{w:.1f}_{h:.1f}_{seed}_{cols}.png"); im.save(p); return p
import tempfile; TMP = tempfile.mkdtemp()
def m_relief(path, base="stone", glow_=0.):   # a wall with cut signs; the signs still have some old paint
    def f():
        n = N("relief"); uv = n("UVMap", {"uv_map": "u"}).outputs[0]; i = n("TexImage", {"image": img(path, True), "extension": "REPEAT"}, Vector=uv).outputs[0]; p = n.pos(); no = n("TexNoise", Vector=n.scale(p, .9), Scale=1., Detail=8., Roughness=.65).outputs[0]
        if base == "gold": c = n.mix(i, n.mix(n.rng(no, .4, .75), lin("#e2a431"), lin("#8d5514")), lin("#3c1f08")); s = n("BsdfPrincipled", Base_Color=c, Metallic=1., Roughness=n.math("ADD", .20, n.math("MULTIPLY", no, .25)), Normal=n("Bump", Strength=1., Distance=-.05, Height=i), Emission_Color=(1., .55, .12, 1), Emission_Strength=n.math("MULTIPLY", i, glow_))
        else: t_ = n.tex(ph("sandstone_cracks"), p, .3); c = n.mix(.5, lin("#e3c593" if base != "dark" else "#5d4a3a"), t_, "OVERLAY"); c = n.mix(n.math("MULTIPLY", i, n.rng(no, .35, .6, .15, .85)), c, lin("#1f7f86")); s = n("BsdfPrincipled", Base_Color=c, Roughness=.85, Normal=n("Bump", Strength=1., Distance=-.07, Height=i, Normal=n("Bump", Strength=.6, Distance=.06, Height=no)), Emission_Color=(1., .55, .12, 1), Emission_Strength=n.math("MULTIPLY", i, glow_))
        return n.end(s)
    return once(("relief", path, base, glow_), f)
def panel(P4, mat, name="panel", rep=(1, 1)): return mesh(name, P4, F=[(0, 1, 2, 3)], mat=mat, uv=[(0, 0), (rep[0], 0), (rep[0], rep[1]), (0, rep[1])], smooth=False)
# ---- the giant door. Bottom middle at DY; opened by op (0 shut .. 1)
DY, DW, DH = 52., 5.2, 14.5
def pylon():   # the gate house round the door
    y = DY
    for s in (-1, 1):   # two leaning towers
        x0, x1, h = s * 6.0, s * 17.5, 23.; a = [(x0, y - 3, 0), (x1, y - 3, 0), (x1, y + 14, 0), (x0, y + 14, 0)]; b = [(s * 6.6, y - 1.6, h), (s * 16.2, y - 1.6, h), (s * 16.2, y + 12.6, h), (s * 6.6, y + 12.6, h)]; f = [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)] if s > 0 else [(1, 0, 4, 5), (2, 1, 5, 6), (0, 3, 7, 4), (7, 6, 5, 4)]; g = m_relief(glyphs(10, 21, 3 + s, cols=5)); q = lambda i: a[i] if i < 4 else b[i - 4]; V_ = [q(i) for F_ in f for i in F_]; mesh("pylon", V_, F=[(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(4)], mat=g, uv=[(0, 0), (1, 0), (1, 1), (0, 1)] * 4, smooth=False); st_ = m_white_(); box_((min(s * 6.0, s * 16.8), y - 2.4, h), (max(s * 6.0, s * 16.8), y + 13.4, h + .9), st_, .12); box_((min(s * 5.7, s * 17.1), y - 2.8, h + .9), (max(s * 5.7, s * 17.1), y + 13.8, h + 1.5), m_gold(.3), .1); box_((min(s * 5.4, s * 18), y - 3.6, -.5), (max(s * 5.4, s * 18), y + 14.5, 1.1), st_, .15)
        for j in range(5): x = s * (7.6 + 2.0 * j); cyl((x, y - 3.0 + .062 * 6, 6.), (x, y - 2.4, 9.), .05, m_gold(), seg=8)
        cyl((s * 18.6, y - 3.2, 0), (s * 18.6, y - 3.2, 27), .22, pbr("weathered_brown_planks", .5, "#a87b50", .8, 1., (.5, .9), .4, .01), .12, 14); ball("tip", (s * 18.6, y - 3.2, 27.2), .42, m_gold(), 24)
    st_ = m_white_(); box_((-6.6, y - 2.2, DH), (6.6, y + 12, 19.), m_relief(glyphs(13, 4, 9, cols=9)) if False else st_, .15); panel([(-6.4, y - 2.23, DH + .5), (6.4, y - 2.23, DH + .5), (6.4, y - 2.23, 18.6), (-6.4, y - 2.23, 18.6)], m_relief(glyphs(12.8, 4.1, 9, cols=9))); box_((-7.0, y - 2.7, 19.), (7.0, y + 12, 19.9), m_gold(.3), .1); [box_((s * 6.1 - .85, y - 2., 0), (s * 6.1 + .85, y + 11, DH), st_, .12) for s in (-1, 1)]; box_((-7, y - 4.6, -.6), (7, y + 12, .12), m_white_(.3), .06)
    ball("sun", (0, y - 2.6, 16.6), 1.15, m_gold(.12, "#f0b23c"), 40)   # a golden sun with wings
    for s in (-1, 1): [box_((min(s * (1.3 + .1 * j), s * (5.6 - .55 * j)), y - 2.5 + .03 * j, 17.3 - .42 * j), (max(s * (1.3 + .1 * j), s * (5.6 - .55 * j)), y - 2.25, 17.6 - .42 * j), m_gold(.25) if j % 2 == 0 else m_blue(), .04) for j in range(5)]
def leaf(s):   # one wing of the door, hinge at x = 0, closed it lies from 0 to -s * DW. s: which side
    x0, x1 = sorted((0, -s * DW)); gd = m_gold(.28); br = m_metal("#7d5630", .38); box_((x0, -.45, .05), (x1, .45, DH - .05), pbr("weathered_brown_planks", .35, "#8a5a35", .9, .9, (.45, .85), .6, .02), .05); g = m_relief(glyphs(4, 12.6, 21 + s, cols=3), "gold"); panel([(x0 + .55, -.50, .9), (x1 - .55, -.50, .9), (x1 - .55, -.50, DH - .9), (x0 + .55, -.50, DH - .9)], g); [box_((x0 + .1, -.60, z - .28), (x1 - .1, -.40, z + .28), br, .05) for z in (.6, 5., 9.7, DH - .6)]; [box_((x - .22, -.58, .1), (x + .22, -.40, DH - .1), br, .05) for x in (x0 + .3, x1 - .3)]
    for z in (.6, 5., 9.7, DH - .6): [ball("bolt", (x, -.62, z), .13, gd, 16) for x in np.linspace(x0 + .5, x1 - .5, 6)]
def door(op=0., lock=0.):   # lock: 0 shut .. 1 the bar is turned away
    a = math.radians(op * 82)
    for s in (-1, 1): me = shape(f"dleaf{s}", lambda: leaf(s)); o = copy(me, (0, 0, 0), name="leaf"); o.matrix_world = Matrix.Translation((s * DW, DY, .1)) @ Matrix.Rotation(-s * a, 4, "Z")
    if op < .02:   # the lock is on HIS side: a great wheel and a bar
        gd = m_gold(.2); br = m_metal("#8f6433", .3); y = DY - .95; R = Matrix.Translation((0, y, 6.6)) @ Matrix.Rotation(lock * math.pi / 2, 4, "Y"); wh = copy(shape("lockw", lambda: (spin((0, 0, 0), [(1.5, -.12), (1.75, -.12), (1.75, .12), (1.5, .12), (1.5, -.12)], gd, 48), spin((0, 0, 0), [(0, -.3), (.5, -.25), (.42, .3), (0, .34)], gd, 32), [cyl((.3 * math.cos(q), .3 * math.sin(q), 0), (1.6 * math.cos(q), 1.6 * math.sin(q), 0), .10, br, seg=12) for q in np.arange(6) * TAU / 6], [ball("kn", (1.63 * math.cos(q), 1.63 * math.sin(q), 0), .19, gd, 18) for q in np.arange(6) * TAU / 6])), (0, 0, 0), name="lock"); wh.matrix_world = R @ Matrix.Rotation(math.pi / 2, 4, "X"); b = copy(shape("lockbar", lambda: (box_((-3.4, -.22, -.34), (3.4, .22, .34), br, .06), [box_((q - .16, -.3, -.42), (q + .16, .3, .42), gd, .05) for q in (-2.9, -1.9, 1.9, 2.9)])), (0, 0, 0), name="bar"); b.matrix_world = R @ Matrix.Translation((0, .5, 0))
def notehole(on=0.):   # a small dark hole next to the door, with a lip of gold. Notes come out here
    x, y, z = 6.05, DY - 2.02, 1.75; gd = m_gold(.25); box_((x - .42, y - .04, z - .24), (x + .42, y + .04, z + .24), gd, .03); box_((x - .33, y - .06, z - .13), (x + .33, y, z + .13), plain_("#070403", .9), .01); box_((x - .45, y - .30, z - .27), (x + .45, y, z - .22), gd, .02); on and area("hole", (x, y - .1, z), (x, y - 1.2, z - .6), .25, (1, .62, .22), 26 * on)
def palm(i=0):   # a palm tree: ringed trunk and long feathers
    rg = np.random.default_rng(40 + i); h = rg.uniform(8.5, 12.); bx, by = rg.uniform(-1.6, 1.6, 2); pt = lambda u: Vector((bx * u * u, by * u * u, h * u)); tr = once("ptrunk", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(n.obj(), (4, 4, 14)), Scale=1., Detail=6.).outputs[0], lin("#4c3722"), lin("#a07c54")), Roughness=.9, Normal=n("Bump", Strength=1., Distance=.08, Height=n("TexNoise", Vector=n.scale(n.obj(), (5, 5, 20)), Scale=1., Detail=4.).outputs[0]))))(N("ptr"))); P = []; k = 14; m = 46
    for j in range(m + 1): u = j / m; c = pt(u); r = (.30 - .12 * u + .16 * math.exp(-u * 14)) * (1 + .16 * (j % 2)); P += [(c.x + r * math.cos(a), c.y + r * math.sin(a), c.z - .2) for a in np.linspace(0, TAU, k, endpoint=False)]
    mesh("trunk", P, F=[(j * k + a, j * k + (a + 1) % k, (j + 1) * k + (a + 1) % k, (j + 1) * k + a) for j in range(m) for a in range(k)], mat=tr, smooth=True); top = pt(1); lf = once("pleaf", lambda: (lambda n: n.end(n("MixShader", i0=.35, i1=n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(n.obj(), 1.5), Scale=1., Detail=3.).outputs[0], lin("#2f5a24"), lin("#8fa045")), Roughness=.45), i2=n("BsdfTranslucent", Color=lin("#a5bf4a")))))(N("pl"))); P, F = [], []
    for q in range(26):
        a = q * 2.399 + rg.uniform(-.2, .2); e = 1.15 - 1.75 * (q / 26) + rg.uniform(-.1, .1); L = rg.uniform(3.4, 4.4); d = np.array([math.cos(a), math.sin(a)]); s_ = np.array([-d[1], d[0], 0]); pts = [np.array([*(d * L * u * math.cos(e * (1 - u * .8)) * (1 - .12 * u)), L * (u * math.sin(e) - .62 * u * u * (1.1 - .3 * e))]) + np.array(top) for u in np.linspace(0, 1, 34)]
        for j, c in enumerate(pts):
            u = j / 33; w = 1.05 * math.sin(math.pi * min(1, .10 + .92 * u)) ** .6; fw = (pts[min(j + 1, 33)] - pts[max(j - 1, 0)]); fw = fw / np.linalg.norm(fw)
            for s in (-1, 1): b = len(P); t_ = c + s * s_ * w * .80 + fw * w * .55 + np.array([0, 0, -w * (.22 + .25 * rg.random())]); P += [tuple(c - fw * .05), tuple(c + fw * .05), tuple((c + t_) / 2 + fw * .045 + np.array([0, 0, .05])), tuple(t_), tuple((c + t_) / 2 - fw * .045 + np.array([0, 0, .05]))]; F += [(b, b + 1, b + 2), (b, b + 2, b + 4), (b + 4, b + 2, b + 3)]
    mesh("fronds", P, tri=F, mat=lf, smooth=False); [ball("date", tuple(top + Vector((.35 * math.cos(q * 1.1), .35 * math.sin(q * 1.1), -.35 - .06 * (q % 5)))), .10, plain_("#7a3a14", .4), 10) for q in range(14)]
def jar(at, fill=.6, s=1., lid_=True):   # HIS jar, with one golden grain for every day
    x, y, z = at; gl = glass("#dff3ee", .03); r = .20 * s; pr = [(.0, .0), (r * .8, .0), (r, .05 * s), (r * 1.05, .20 * s), (r * .95, .34 * s), (r * .62, .43 * s), (r * .62, .47 * s), (r * .72, .49 * s)]; spin((x, y, z), pr, gl, 48); f = max(.03, fill) * .34 * s; q = [(.0, .012), (r * .76, .012), (r * .95, .05 * s)] + ([(r * .98, f)] if f > .06 * s else []) + [(r * .55, f + .02 * s), (0, f + .035 * s)]; spin((x, y, z), q, m_days(), 40); lid_ and spin((x, y, z + .475 * s), [(0, 0), (r * .60, 0), (r * .60, .02 * s), (r * .86, .025 * s), (r * .90, .05 * s), (r * .84, .07 * s), (0, .075 * s)], pbr("oak_wood_planks", 1.2, "#b98a5c", 1., 1.1, (.4, .8), .5, .006), 40); cord([(x + r * .64 * math.cos(a), y + r * .64 * math.sin(a), z + .445 * s) for a in np.linspace(0, TAU, 30)], .012 * s, pbr("weathered_brown_planks", 2., "#a87b50", .8, 1., (.5, .9), .4, .01), "rope"); l = bpy.data.lights.new("jar", "POINT"); l.energy = 9 * s * s * fill + 1; l.color = (1, .66, .22); l.shadow_soft_size = .1 * s; o = bpy.data.objects.new("jar", l); bpy.context.scene.collection.objects.link(o); o.location = (x, y - .02, z + f + .12 * s)
def m_days(k=1.6):   # golden sand: every grain is a day
    def f(): n = N("days"); v = n("TexVoronoi", Vector=n.scale(n.pos(), 95.), Scale=1.); h = n.xyz(v.outputs[1])[0]; return n.end(n("BsdfPrincipled", Base_Color=lin("#e9a92c"), Metallic=.85, Roughness=.28, Emission_Color=(1., .50, .08, 1), Emission_Strength=n.math("MULTIPLY", n.math("POWER", h, 3.), k * 2.2), Normal=n("Bump", Strength=.8, Distance=.004, Height=v.outputs[0])))
    return once(f"days{k}", f)
def hut(big=True):   # his house: mud bricks, a roof of palm leaves, a door with a cloth, a bench. The front looks to -y
    rg = np.random.default_rng(3); C, S_, K = [], [], []; w, d, h = 2.3, 1.9, 2.55; br = lambda x, y, z, hx, hy: (C.append((x, y, z)), S_.append((hx, hy, .095)), K.append((A((.50, .35, .21)) * rg.uniform(.8, 1.15))))
    for j in range(int(h / .2)):
        z = .1 + j * .2; o = .2 * (j % 2)
        for x in np.arange(-w + o, w + .01, .42): (br(x, -d, z, .205, .16) if not (abs(x) < .62 and z < 2.05) and not (1.05 < x < 1.8 and 1.2 < z < 1.8) else None, br(x, d, z, .205, .16))
        for y in np.arange(-d + .2 + o, d, .42): br(-w, y, z, .16, .205); br(w, y, z, .16, .205)
    bricks(C, S_, K, m_block("sandstone_cracks", .8, .5), name="hut", bev=.03); pl = pbr("clay_plaster", .45, "#d2a878", .75, 1.05, (.7, .95), .9, .05); [box_(a, b, pl, .05) for a, b in (((-w - .19, -d - .19, 0), (-.64, -d + .1, h - .35)), ((.64, -d - .19, 0), (1.03, -d + .1, h - .2)), ((1.03, -d - .19, 0), (w - .25, -d + .1, 1.16)), ((-.64, -d - .19, 2.07), (w + .19, -d + .1, h)), ((1.82, -d - .19, .9), (w + .19, -d + .1, h)), ((-w - .19, -d - .1, .5), (-w + .1, d + .19, h)), ((w - .1, -d - .1, 0), (w + .19, d + .19, h - .5)))]; wd_ = pbr("weathered_brown_planks", .8, "#8a6440", .8, .9, (.5, .9), .5, .008); [cyl((x, -d - .6, h + .06), (x, d + .3, h + .06), .07, wd_, seg=10) for x in np.linspace(-w, w, 7)]; box_((-w - .2, -d - .3, h + .12), (w + .2, d + .3, h + .24), pbr("clay_plaster", .5, "#c79a68", .9, 1., (.6, .95), .5, .02), .05); rf = once("reed", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(n.obj(), (30, 2, 30)), Scale=1., Detail=3.).outputs[0], lin("#7d6233"), lin("#d3b26a")), Roughness=.8)))(N("reed")))
    L = [((x + rg.uniform(-.1, .1), -d - 2.0 + rg.uniform(-.3, .3), h - .32 + rg.uniform(-.03, .03)), (x + rg.uniform(-.1, .1), -d + .1, h + .22)) for x in np.linspace(-w - .2, w + .2, 90)]; [cyl(a, b, .022, rf, .03, 5) for a, b in L]; [cyl((s * (w + .05), -d - 1.7, 0), (s * (w + .05), -d - 1.7, h - .25), .055, wd_, seg=10) for s in (-1, 1)]; cyl((-w - .2, -d - 1.7, h - .28), (w + .2, -d - 1.7, h - .28), .05, wd_, seg=10); box_((-.62, -d - .1, .0), (.62, -d + .1, .05), wd_, .01); box_((-w + .2, -d - .75, .40), (-.8, -d - .25, .47), wd_, .015); [box_((x - .05, -d - .7, 0), (x + .05, -d - .3, .4), wd_, .01) for x in (-w + .35, -.95)]; cl = m_cloth("#1f8a90"); P = [(x, -d - .17 - .035 * math.sin(x * 26), z) for z in np.linspace(.12, 2.05, 6) for x in np.linspace(-.60, .15, 40)]; mesh("cloth", P, F=[(i * 40 + j, i * 40 + j + 1, (i + 1) * 40 + j + 1, (i + 1) * 40 + j) for i in range(5) for j in range(39)], mat=cl, smooth=True); box_((-w + .1, -d + .2, .02), (w - .1, d - .2, h), plain_("#1a0f08", .95), 0)
def pots(at, n=4, seed=1):
    rg = np.random.default_rng(seed); 
    for i in range(n): r = rg.uniform(.16, .30); x, y = at[0] + rg.uniform(-.9, .9), at[1] + rg.uniform(-.5, .5); spin((x, y, at[2] if len(at) > 2 else float(dune(x, y))), [(0, 0), (r * .5, 0), (r, r * .9), (r * .95, r * 1.5), (r * .45, r * 2.1), (r * .45, r * 2.3), (r * .6, r * 2.45), (r * .4, r * 2.4), (r * .3, r * 1.8)], pbr("clay_plaster", 1.2, ("#b8683c", "#d29a62", "#8c4a2c")[i % 3], 1., 1., (.5, .8), .4, .01), 32)
def city(seed=5):   # the old city: white and gold, palms and flags, a wall with a gate. It stands left of the way
    rg = np.random.default_rng(seed); W_ = m_white_(.18); C, S_, K = [], [], []; gold = m_gold(.3); win = plain_("#2b2118", .8); blue_ = m_blue()
    def one(i):
        r = np.random.default_rng(100 + i); w, d, h = r.uniform(4, 8), r.uniform(4, 7), r.uniform(4, 11); box_((-w, -d, -3), (w, d, h), W_, .12); box_((-w - .25, -d - .25, h), (w + .25, d + .25, h + .5), gold if i % 3 == 0 else W_, .08); [box_((x - .5, -d - .06, z), (x + .5, -d + .1, z + 1.3), win, .02) for z in np.arange(1.8, h - 1.6, 3.) for x in np.linspace(-w + 1.5, w - 1.5, 3)]; box_((-w - .04, -d - .1, h - .9), (w + .04, d + .1, h - .55), blue_, .02)
        if i % 2: a = w * .55; box_((-a, -d * .5, h), (a, d * .6, h + 3.4), W_, .1); box_((-a - .2, -d * .5 - .2, h + 3.4), (a + .2, d * .6 + .2, h + 3.8), gold, .06)
        if i % 4 == 2: ball("dome", (0, 0, h + .3), min(w, d) * .62, gold, 40)
    S = [shape(f"chouse{i}", lambda i=i: one(i)) for i in range(8)]
    for j in range(150):
        x, y = -rg.uniform(95, 560), rg.uniform(60, 640)
        if abs(x) < PB + 45 and abs(y - PY) < PB + 45: x -= 170
        copy(S[j % 8], (x, y, float(dune(x, y))), rg.choice([0, 90, 180, 270]) + rg.uniform(-6, 6), rg.uniform(.9, 1.7), "chouse")
def sky(tod, C, t=0., k=1.):   # the hour of the day
    if tod == "morn": heaven("#2f78b8", "#a9cfe0", "#ffd9a0", (-.86, -.34, .30), .62 * k, "#ffc070"); sun((.86, .34, -.40), 5.4 * k, (1, .80, .54), .5); fog(C, [(150, .04), (400, .10), (900, .22), (1700, .45)], (.95, .78, .58)); return (1., .84, .62), (1., .72, .42), .32
    if tod == "day": heaven("#1f6fc0", "#86c3ea", "#e8ead8", (-.45, -.55, .75), .85 * k, "#fff2d8"); sun((.45, .55, -.75), 5.2 * k, (1, .93, .80), .5); fog(C, [(300, .06), (800, .15), (1700, .34)], (.84, .86, .84)); return (1., .95, .86), (1., .9, .75), .34
    if tod == "eve": heaven("#1c3f86", "#8f83b8", "#ffab62", (-.80, -.32, .16), .50 * k, "#ffb35c", .7); sun((.80, .32, -.20), 4.6 * k, (1, .60, .30), .6); fog(C, [(200, .06), (600, .16), (1500, .38)], (.86, .56, .42)); return (1., .82, .62), (1., .60, .34), .30
    if tod == "red": heaven("#1a2550", "#7a3f6a", "#ff7a3c", (.72, -.52, .14), .42 * k, "#ff9a4a", .95); sun((-.72, .52, -.22), 4.6 * k, (1, .52, .26), .7); fog(C, [(150, .05), (500, .16), (1500, .42)], (.70, .34, .28)); return (1., .78, .58), (1., .48, .26), .30
    if tod == "night": world("qwantani_night_puresky", rot=1.0, light=.30 * k, show=.55, sat=1.15, tint=(.40, .62, 1.45, 1)); sun((-.62, .42, -.58), 1.05 * k, (.30, .55, 1.), 1.5); stars_(C, t); fog(C, [(300, .10), (900, .25), (1700, .42)], (.012, .022, .055)); return (1., .72, .42), (.40, .58, 1.), .14
    if tod == "dark": world("qwantani_night_puresky", rot=1.0, light=.07 * k, show=.12, sat=.9, tint=(.8, .6, .5, 1)); sun((-.4, .7, -.6), .30 * k, (.9, .55, .30), 3.); return (1., .70, .40), (1., .50, .20), .12
def heaven(top, mid, low, to, light, glow_="#ffd9a0", clouds=.55):   # our own sky: from deep blue down to warm air, thin clouds, a glow round the sun
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; n = N("", w); g = n("TexCoord").outputs["Generated"]; x, y, z = n.xyz(g); h = n.rng(z, -.02, .75, smooth=False); c = n.ramp(h, [(0, lin(low)), (.10, tuple((a + b) / 2 for a, b in zip(lin(low), lin(mid)))), (.30, lin(mid)), (1, lin(top))]); d = n("VectorMath", {"operation": "DOT_PRODUCT"}, i0=g, i1=tuple(Vector(to).normalized())).outputs["Value"]; gl = n.math("POWER", n.math("MAXIMUM", d, 0.), 7.); c = n.mix(n.math("MULTIPLY", gl, .75), c, lin(glow_)); zz = n.math("ADD", n.math("MAXIMUM", z, .02), .10); v = n("CombineXYZ", X=n.math("DIVIDE", x, zz), Y=n.math("DIVIDE", y, zz)); a = n("TexNoise", Vector=n.scale(v.outputs[0], (.55, 1.25, 1)), Scale=.8, Detail=9., Roughness=.62, Distortion=.5).outputs[0]; cl = n.math("MULTIPLY", n.math("MULTIPLY", n.rng(a, .50, .78), clouds), n.rng(z, .02, .20)); c = n.mix(cl, c, n.mix(gl, (1., .97, .92, 1), lin(glow_))); lp = n("LightPath").outputs["Is Camera Ray"]; n.end(n("Background", Color=c, Strength=n.math("ADD", light, n.math("MULTIPLY", lp, 1.0 - light)))); return n
def stars_(C, t, n=900, k=1.):   # many stars and a soft river of light
    rg = np.random.default_rng(8); L = []; at = C.translation; far_ = 3000.
    for i in range(n): a, e = rg.uniform(0, TAU), math.asin(rg.uniform(.03, 1.)); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); X = d.cross(Vector((0, 0, 1))).normalized(); Y = X.cross(d); r = far_ * rg.uniform(.0007, .0016) * (1 + 2.2 * (rg.random() < .05)); w = rg.random(); b = rg.uniform(.5, 3.) * (.8 + .2 * math.sin(t * 3 + i)); L.append((at + d * far_, X * r * 2.2, Y * r * 2.2, (b * (.8 + .2 * w), b * .9, b * (1.15 - .25 * w))))
    cards("stars", blob(3.), L, 1.4 * k)
NX, NY_, NB, NH, NN = 27., -10., 9.5, 13.5, 9   # the new pyramid: small, white, smooth, without a door
def newpyr(k, seed=2, lift=None, col="#f4ead6"):   # k: how much of it stands: 0 .. 1 (1: also the stone at the top). lift: [number of a stone, height] one stone comes down now
    rg = np.random.default_rng(seed); h = NH / NN; P, F, tot, L = [], [], 0, []
    for i in range(NN - 1):
        b0, b1 = NB * (1 - i / NN), NB * (1 - (i + 1) / NN); q = max(1, round(2 * b0 / 2.9))
        for s in range(4):
            for j in range(q): L.append((i, s, j, q, b0, b1))
    n = int(round(len(L) * min(1., k)))
    for w, (i, s, j, q, b0, b1) in enumerate(L[:n]):
        u0, u1 = j / q * 2 - 1, (j + 1) / q * 2 - 1; g = .012; z0, z1 = i * h, (i + 1) * h - .015; th = min(1.5, b0 * .8); dz = lift[1] if lift and w == n - 1 else 0.; o = lambda u, b, y: (u * b + (g if u == u0 else -g), y); V_ = [(*o(u0, b0, -b0), z0), (*o(u1, b0, -b0), z0), (*o(u1, max(.1, b0 - th), -max(.1, b0 - th)), z0), (*o(u0, max(.1, b0 - th), -max(.1, b0 - th)), z0), (*o(u0, b1, -b1), z1), (*o(u1, b1, -b1), z1), (*o(u1, max(.1, b1 - th), -max(.1, b1 - th)), z1), (*o(u0, max(.1, b1 - th), -max(.1, b1 - th)), z1)]; c, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][s]; F += [[8 * w + e for e in f] for f in BF]; P += [(x * c - y * s_ + NX, x * s_ + y * c + NY_, z + dz) for x, y, z in V_]
    m = once("newp", lambda: (lambda n_: (lambda p, a: n_.end(n_("BsdfPrincipled", Base_Color=n_.mix(n_.rng(a, .35, .7), lin(col), lin("#d9c39c")), Roughness=n_.math("ADD", .28, n_.math("MULTIPLY", a, .3)), Coat_Weight=.35, Coat_Roughness=.2, Subsurface_Weight=.1, Subsurface_Scale=.1, Normal=n_("Bump", Strength=.25, Distance=.02, Height=a))))(n_.pos(), n_("TexNoise", Vector=n_.scale(n_.pos(), .7), Scale=1., Detail=9., Roughness=.68).outputs[0]))(N("newp")))
    if P: o = mesh("newpyr", P, F=F, mat=m, smooth=False); b = o.modifiers.new("b", "BEVEL"); b.width = .035; b.segments = 2; b.limit_method = "ANGLE"
    if k >= 1: topstone((NX, NY_, h * (NN - 1)), m)
def topstone(at, m=None, rz=0., rx=0.):   # the last stone
    b = NB / NN; h = NH / NN; P = [(-b, -b, 0), (b, -b, 0), (b, b, 0), (-b, b, 0), (0, 0, h)]; o = mesh("topstone", P, tri=[(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (2, 1, 0), (3, 2, 0)], mat=m or m_gold(.12, "#f0b23c"), smooth=False); o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(rx, 4, "X"); return o
