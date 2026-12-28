"""The city of Troy in film 5, all our own: lime-white houses with golden roofs, wall, towers, gate with the balcony of the king,
palace, the old leaning tower, windmills, market. One unit is one metre. Houses are built once and used many times."""
from mathutils import noise as mn_
from land5 import *
from world import Kit, tiles
from PIL import Image, ImageDraw
AIR = dict(night=0.)   # how much light is in the windows: 0 day .. 1 night
LAMPV = []
PRISM = [(0, 1, 2), (3, 5, 4), (0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (2, 0, 3), (2, 3, 5)]   # the triangle at the end of a roof
def uvc(n): return n("UVMap", {"uv_map": "u"}).outputs[0]
def m_lime(k=0):   # white lime on old walls: every house a little different, rain has left soft lines, the foot is darker
    def f():
        n = N("lime"); p = n.obj(); x, y, z = n.xyz(p); r = n("ObjectInfo").outputs["Random"]; q = n("VectorMath", {"operation": "ADD"}, i0=p, i1=n("CombineXYZ", X=n.math("MULTIPLY", r, 40.), Y=n.math("MULTIPLY", r, 17.))).outputs[0]
        c = n.ramp(r, [(0, lin("#f7f2e6")), (.34, lin("#f6ecd8")), (.52, lin("#f3ddc0")), (.64, lin("#f8f6f0")), (.80, lin("#efd9c4")), (.90, lin("#e4ebe8")), (1, lin("#faf4ea"))], "CONSTANT"); big = n("TexNoise", Vector=n.scale(q, .55), Scale=1., Detail=7., Roughness=.65).outputs[0]; run = n("TexNoise", Vector=n.scale(q, (2.6, 2.6, .22)), Scale=1., Detail=5., Roughness=.6).outputs[0]; fine = n("TexNoise", Vector=n.scale(q, 7.), Scale=1., Detail=6., Roughness=.6).outputs[0]
        c = n.mix(n.math("MULTIPLY", n.rng(big, .48, .72), .42), c, lin("#d9bd92")); c = n.mix(n.math("MULTIPLY", n.rng(run, .52, .74), .34), c, lin("#a98f6c")); c = n.mix(n.math("MULTIPLY", n.rng(n.math("ADD", z, n.math("MULTIPLY", big, 1.2)), 1.5, .3), .55), c, lin("#b89a70"))
        chip = n.rng(n("TexNoise", Vector=n.scale(q, .8), Scale=1., Detail=9., Roughness=.7).outputs[0], .665, .69); st = n("HueSaturation", Color=n.tex(ph("yellow_stone_wall"), q, .28), Saturation=.8, Value=1.25).outputs[0]; c = n.mix(chip, c, st); h = n.math("ADD", n.math("ADD", n.math("MULTIPLY", fine, .30), n.math("MULTIPLY", big, .8)), n.math("MULTIPLY", chip, -.7))
        return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=.88, Normal=n("Bump", Strength=.55, Distance=.05, Height=h)), .5)
    return once("lime5", f)
def m_ash(tex="white_sandstone_bricks_03", k=.22, col="#ffffff", val=1.15, sat=.9, uv=False, moss=.0, name=""):   # walls of cut stone, warm and old
    def f():
        n = N("ash"); p = uvc(n) if uv else n.pos(); b = 0 if uv else .2; T = lambda kind: n.tex(ph(tex, kind), p, k, kind != "Diffuse", b); big = n("TexNoise", Vector=n.scale(n.pos(), .12), Scale=1., Detail=7., Roughness=.62).outputs[0]; run = n("TexNoise", Vector=n.scale(n.pos(), (.9, .9, .07)), Scale=1., Detail=6., Roughness=.65).outputs[0]
        c = n.mix(1., n("HueSaturation", Color=T("Diffuse"), Saturation=sat, Value=val).outputs[0], lin(col), "MULTIPLY"); c = n.mix(n.math("MULTIPLY", n.rng(big, .40, .70), .35), c, n.mix(1., c, lin("#d8b07a"), "MULTIPLY")); c = n.mix(n.math("MULTIPLY", n.rng(run, .53, .75), .45), c, n.scale(c, (.50, .45, .38)))
        if moss: c = n.mix(n.math("MULTIPLY", n.rng(n("TexNoise", Vector=n.scale(n.pos(), .5), Scale=1., Detail=9., Roughness=.72).outputs[0], .56, .66), moss), c, lin("#6f7f3a"))
        return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=n.math("ADD", .35, n.math("MULTIPLY", T("Rough"), .6)), Normal=n("Bump", Strength=.8, Distance=.12, Height=T("Displacement"))), .5)
    return once(("ash", tex, k, col, val, uv, moss), f)
def m_mar(col="#f4ede0"):   # polished pale marble
    return once(("mar", col), lambda: (lambda n: fin(n, n("BsdfPrincipled", Base_Color=n.mix(.55, lin(col), n.mix(1., n("HueSaturation", Color=n.tex(ph("marble_01"), n.pos(), .30), Saturation=.5, Value=1.5).outputs[0], lin(col), "MULTIPLY")), Roughness=.28, Coat_Weight=.25, Coat_Roughness=.15, Normal=n("Bump", Strength=.12, Distance=.02, Height=n("TexNoise", Vector=n.scale(n.pos(), 3.), Scale=1., Detail=6.).outputs[0])), .5))(N("mar")))
def m_tile5(col=0):   # golden clay tiles, each house a little different
    def f():
        n = N("tile5"); p = n.obj(); r = n("ObjectInfo").outputs["Random"]; c = n.ramp(r, [(0, lin("#e2a03a")), (.30, lin("#d88f34")), (.55, lin("#e9b04c")), (.75, lin("#cf7f38")), (1, lin("#e6a848"))]) if not col else n.mix(0., lin(col), lin(col)); v = n("TexVoronoi", {"feature": "F1"}, Vector=n.scale(p, (4.5, 3.2, 3.2)), Scale=1.).outputs["Color"]; q = n("SeparateColor", i0=v).outputs[0]; a = n("TexNoise", Vector=n.scale(p, 1.3), Scale=1., Detail=8., Roughness=.7).outputs[0]; c = n.mix(n.math("MULTIPLY", q, .45), c, n.scale(c, (.62, .50, .42))); c = n.mix(n.math("MULTIPLY", n.rng(a, .55, .72), .5), c, lin("#8d7a4a"))
        return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=.62, Coat_Weight=.15, Coat_Roughness=.35, Normal=n("Bump", Strength=.35, Distance=.03, Height=a)), .5)
    return once(("tile5", col), f)
def m_pane():   # what is behind a window: dark by day, a warm lamp in most houses in the evening
    def f():
        n = N("pane5"); v = n("Value"); v.label = "night"; v.outputs[0].default_value = AIR["night"]; LAMPV.append(v); r = n("ObjectInfo").outputs["Random"]; p = n.pos(); q = n("TexWhiteNoise", {"noise_dimensions": "3D"}, Vector=n("VectorMath", {"operation": "FLOOR"}, i0=n.scale(p, .42)).outputs[0]).outputs[0]; on = n.math("GREATER_THAN", q, .30); g = n("TexNoise", Vector=n.scale(p, 1.7), Scale=1., Detail=3.).outputs[0]
        return n.end(n("AddShader", i0=n("BsdfPrincipled", Base_Color=(.020, .017, .016, 1), Roughness=.7), i1=n("Emission", Color=n.mix(g, lin("#ff6a18"), lin("#ffa040")), Strength=n.math("MULTIPLY", n.math("MULTIPLY", on, v.outputs[0]), n.math("ADD", .5, n.math("MULTIPLY", g, 1.6))))))
    return once("pane5", f)
def wood5(col, k=.6): return m_wood(col, "weathered_brown_planks", k, .82, .62, .5)
def m_awn(c1, c2="#f8efdc", w=.55):   # striped cloth for sun roofs: light shines through
    def f():
        n = N("awn"); u, v, _ = n.xyz(uvc(n)); s = n.rng(n.math("PINGPONG", n.math("DIVIDE", u, w), 1.), .47, .53); c = n.mix(s, lin(c1), lin(c2)); d = n("TexNoise", Vector=n.scale(n.obj(), 2.), Scale=1., Detail=6.).outputs[0]; c = n.mix(n.math("MULTIPLY", n.rng(d, .45, .75), .35), c, n.scale(c, .62)); w_ = n.math("SINE", n.math("MULTIPLY", u, 700.)); b = n("Bump", Strength=.25, Distance=.01, Height=n.math("ADD", w_, n.math("MULTIPLY", d, 6.)))
        return fin(n, n("MixShader", i0=.32, i1=n("BsdfPrincipled", Base_Color=c, Roughness=.85, Sheen_Weight=.3, Normal=b), i2=n("BsdfTranslucent", Color=c)), .5)
    return once(("awn", c1, c2, w), f)
AWN = [("#1f9aa0", "#f8efdc"), ("#e9a62c", "#fbf1da"), ("#e8705a", "#fbeee0"), ("#2f62b0", "#f6ecd8"), ("#7a9a3c", "#f8f0dc")]
def awn(a, b, dr, out, mat, sag=.12, poles=True, n=13):   # from the line a-b on a wall it goes out and down
    a, b, o = A(a), A(b), A(out); L = np.linalg.norm(b - a); P, U = [], []; m = 7
    for j in range(m):
        v = j / (m - 1)
        for i in range(n): u = i / (n - 1); q = a + (b - a) * u + o * v - A((0, 0, dr * v + sag * math.sin(math.pi * v) + sag * .5 * math.sin(math.pi * u) * v)); P.append(tuple(q)); U.append((u * L, v))
    for i in range(n): u = i / (n - 1); q = a + (b - a) * u + o * 1.005 - A((0, 0, dr + .20 + .06 * abs(math.sin(u * L / .55 * math.pi / 2)) + sag * .5 * math.sin(math.pi * u))); P.append(tuple(q)); U.append((u * L, 1.1))
    mesh("awn", P, F=[(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m) for i in range(n - 1)], mat=mat, uv=U, smooth=True)
    if poles: [tube([tuple(q + o * .97 - A((0, 0, dr))), (q[0] + o[0] * .97, q[1] + o[1] * .97, -.1)], .045, wood5("#7a5230"), 8, "pole") for q in (a, b)]
def amph(at, s=1., col="#c77a45"):   # a big clay jar with two ears
    m = once(("amph", col), lambda: (lambda n: (lambda z: fin(n, n("BsdfPrincipled", Base_Color=n.mix(n.math("GREATER_THAN", n.math("PINGPONG", n.math("MULTIPLY", z, 7.), 1.), .72), n.mix(n("TexNoise", Vector=n.scale(n.obj(), 6.), Scale=1., Detail=5.).outputs[0], lin(col), n.scale(lin(col)[:3], .6)), lin("#33201a")), Roughness=.6)))(n.xyz(n.obj())[2]))(N("amph"))); x, y, z = at
    spin((x, y, z), [(r * s, h * s) for r, h in ((.02, 0), (.10, .02), (.20, .22), (.27, .48), (.25, .70), (.12, .86), (.085, .95), (.13, 1.02), (.12, 1.04), (.07, 1.0))], m, 20); [tube(cv([(x + q * .10 * s, y, z + .97 * s), (x + q * .27 * s, y, z + .90 * s), (x + q * .24 * s, y, z + .72 * s)], 8), .022 * s, m, 6, "ear") for q in (-1, 1)]
def potplant(at, s=1., seed=0, col=None):   # a clay pot with leaves and flowers
    rg = rgf(seed + 900); x, y, z = at; spin((x, y, z), [(.02 * s, 0), (.17 * s, 0), (.25 * s, .34 * s), (.27 * s, .36 * s), (.22 * s, .36 * s), (.20 * s, .30 * s), (0, .30 * s)], plain_("#b9643a", .8), 16); P, Q = puffs([((x, y, z + .62 * s), (.36 * s, .36 * s, .34 * s))], 320, rg); cards5(P, Q, .10 * s, m_leaf5("#2f5a20", "#8ab04a"), seed); f = col or ("#e0457a", "#f0a030", "#f4efe2", "#c05ad0")[seed % 4]; k = rg.choice(len(P), 90); cards5(P[k] + Q[k] * .03, Q[k], .09 * s, m_leaf5(f, f), seed + 1, .8)
def climb(pts, r, n, seed, flower="#d8357e"):   # a plant that climbs on a wall and flowers
    rg = rgf(seed + 700); P, Q = puffs([(p, (r * rg.uniform(.6, 1.2), r * .45, r * rg.uniform(.6, 1.2))) for p in pts], n, rg); cards5(P, Q, .12, m_leaf5("#35601f", "#8fb548"), seed); k = rg.random(len(P)) < .55; cards5(P[k] + (Q[k] * .05), Q[k], .13, m_leaf5(flower, flower), seed + 1, .8)
SHC = ["#1f8f98", "#2c5fa8", "#d8902a", "#c8553c", "#5a8a3a", "#2a7f78"]
def side5(M, w, z0, z1, ops, wall, trim, sh, shut, rg, th=.34):   # one floor of one wall with real openings. ops: (middle, half width, bottom, top, kind)
    k = Kit(M); pn = m_pane(); wd_ = wood5("#7a5230"); xs = 0.
    for (u, hw, zb, zt, kind) in sorted(ops):
        k.box((xs, -th, z0), (u - hw, 0, z1), wall); k.box((u - hw, -th, zt), (u + hw, 0, z1), wall); zb > z0 + .01 and k.box((u - hw, -th, z0), (u + hw, 0, zb), wall); xs = u + hw; k.box((u - hw, -th + .02, zb), (u + hw, -th + .05, zt), pn)
        if kind == "win":
            k.box((u - hw - .14, -.03, zt), (u + hw + .14, .07, zt + .17), wd_); k.box((u - hw - .10, -.05, zb - .09), (u + hw + .10, .12, zb), trim)
            for s_ in (-1, 1):
                an = 1.5 if shut else 165 + rg.uniform(-22, 6); c = (u + s_ * hw, .03, 0); x0, x1 = (u + s_ * hw, u + s_ * .012)
                R_ = (np.array(c), "Z", -s_ * an); k.box((x0, .015, zb + .02), (x1, .055, zt - .02), sh, R_); [k.box((x0 - s_ * .05, .055, z), (x1 + s_ * .05, .075, z + .08), sh, R_) for z in (zb + .15, (zb + zt) / 2 - .04, zt - .25)]
        elif kind == "door":
            k.box((u - hw, -.20, zb), (u + hw, -.14, zt), sh); [k.box((u - hw + .06 + i * (2 * hw - .12) / 4, -.14, zb + .05), (u - hw + .03 + (i + 1) * (2 * hw - .12) / 4, -.115, zt - .05), sh) for i in range(4)]; [k.box((u - hw, -.115, z), (u + hw, -.095, z + .10), wd_) for z in (zb + .35, zt - .55)]
            [k.box((u + s_ * hw, -.05, zb), (u + s_ * (hw + .20), .07, zt), trim) for s_ in (-1, 1)]; k.box((u - hw - .28, -.05, zt), (u + hw + .28, .12, zt + .26), trim); k.box((u - hw - .3, 0, zb - .18), (u + hw + .3, .6, zb), trim)
    k.box((xs, -th, z0), (w, 0, z1), wall); k.end(.02)
def rail(a, b, z, wall, h=.75, th=.26): k = Kit(Matrix()); k.box((min(a[0], b[0]) - th / 2, min(a[1], b[1]) - th / 2, z), (max(a[0], b[0]) + th / 2, max(a[1], b[1]) + th / 2, z + h), wall); k.end(.05)
def block5(x0, y0, x1, y1, z0, fl, seed, shut, wall, trim, sh, door=True, H=2.95, back=True):   # one box of a house with windows on all sides
    rg = rgf(seed); w, d = x1 - x0, y1 - y0
    for f in range(fl):
        a, b = z0 + f * H, z0 + (f + 1) * H
        for i, (M, l) in enumerate(((Matrix.Translation((x1, y0, 0)) @ Matrix.Rotation(math.pi, 4, "Z"), w), (Matrix.Translation((x1, y1, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Scale(1, 4), d), (Matrix.Translation((x0, y1, 0)), w), (Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), d))):
            n = max(1, round(l / 2.7)); c = l / n; ops = []
            for j in range(n):
                u = c * (j + .5) + rg.uniform(-.25, .25)
                if i == 0 and f == 0 and door and j == seed % n: ops.append((u, .55, a, a + 2.15, "door"))
                elif rg.random() < (.82 if i == 0 else .60): hw = rg.uniform(.38, .50); zb = a + rg.uniform(.92, 1.05); ops.append((u, hw, zb, zb + rg.uniform(1.0, 1.30), "win"))
            side5(M, l, a, b, ops, wall, trim, sh, shut, rg)
        k = Kit(Matrix()); k.box((x0 + .3, y0 + .3, b - .12), (x1 - .3, y1 - .3, b), wall); k.end(0)
        if rg.random() < .8:   # ends of the ceiling beams stick out of the wall
            k = Kit(Matrix()); w_ = wood5("#6e4a2a"); [k.box((x - .07, y0 - .26, b - .32), (x + .07, y0 + .1, b - .18), w_) for x in np.arange(x0 + .5, x1 - .3, .85)]; k.end(.01)
    return z0 + fl * H
def roof5(x0, y0, x1, y1, z, rise=.40, ov=.42):   # two slopes of round tiles, the ridge runs along x
    w = x1 - x0 + 2 * ov; h = (y1 - y0) / 2; l = (h + ov) / math.cos(rise); t = m_tile5(); wl = m_lime(); zr = z + h * math.tan(rise)
    tiles(Matrix.Translation((x0 - ov, y0 - ov, z - ov * math.tan(rise) + .10)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((-w, 0, 0)), w, l, t, rise); tiles(Matrix.Translation((x0 - ov, y1 + ov, z - ov * math.tan(rise) + .10)), w, l, t, rise)
    tube([(x0 - ov, (y0 + y1) / 2, zr + .13), (x1 + ov, (y0 + y1) / 2, zr + .13)], .16, t, 10, "ridge"); ym = (y0 + y1) / 2; [mesh("gab", [(x, y0, z), (x, y1, z), (x, ym, zr)] + [(x + .3 * (1 if x == x0 else -1), a, b) for a, b in ((y0, z), (y1, z), (ym, zr))], tri=PRISM, mat=wl, smooth=False) for x in (x0, x1)]
    k = Kit(Matrix()); w_ = wood5("#6e4a2a"); [k.box((x - .06, y, z - ov * math.tan(rise) - .02), (x + .06, y + ov + .1, z - ov * math.tan(rise) + .09), w_) for x in np.arange(x0, x1 + .1, .7) for y in (y0 - ov, y1 - .1)]; k.end(.01)
def flat5(x0, y0, x1, y1, z, seed, wall, busy=True):   # a flat roof one can live on: low wall, sun roof, jars, washing
    rg = rgf(seed + 30); [rail(a, b, z - .05, wall) for a, b in (((x0 + .13, y0 + .13), (x1 - .13, y0 + .13)), ((x0 + .13, y1 - .13), (x1 - .13, y1 - .13)), ((x0 + .13, y0 + .13), (x0 + .13, y1 - .13)), ((x1 - .13, y0 + .13), (x1 - .13, y1 - .13)))]
    if not busy: return
    c = AWN[seed % 5]; k = seed % 3; w_ = wood5("#7a5230")
    if k == 0:   # sun roof on four poles
        a, b, c0, d = x0 + .6, x1 - .6, y0 + .8, y1 - .8; [tube([(x, y, z), (x, y, z + 2.3)], .06, w_, 8, "pole") for x in (a, b) for y in (c0, d)]; P, U = [], []; m = 11
        for j in range(m):
            for i in range(m): u, v = i / (m - 1), j / (m - 1); P.append((a + (b - a) * u, c0 + (d - c0) * v, z + 2.32 - .38 * math.sin(math.pi * u) * math.sin(math.pi * v))); U.append((u * (b - a), v * .7))
        mesh("sunroof", P, F=[(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(m - 1) for i in range(m - 1)], mat=m_awn(*c), uv=U, smooth=True)
    elif k == 1:   # a line with washing
        a, b = (x0 + .5, (y0 + y1) / 2, z + 1.8), (x1 - .5, (y0 + y1) / 2 + .4, z + 1.8); [tube([(q[0], q[1], z), q], .05, w_, 8, "pole") for q in (a, b)]; tube([a, b], .012, plain_("#d8c8a8", .8), 5, "line")
        for i in range(5): u = .12 + i * .17; x = a[0] + (b[0] - a[0]) * u; h = rg.uniform(.7, 1.2); W = .55; y = a[1] + .4 * u; mesh("wash", [(x + W * q, y + .05 * math.sin(q * 9 + e * 3), z + 1.8 - h * e) for e in np.linspace(0, 1, 6) for q in np.linspace(0, 1, 7)], F=[(j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7) for j in range(5) for i in range(6)], mat=m_cloth5(("#f4ede0", "#e9a62c", "#e8705a", "#3a78b8", "#f4ede0")[(i + seed) % 5]), uv=[(q, e * .7) for e in np.linspace(0, 1, 6) for q in np.linspace(0, 1, 7)], smooth=True)
    [amph((rg.uniform(x0 + .6, x1 - .6), y1 - .7 - .5 * rg.random(), z), rg.uniform(.7, 1.1)) for _ in range(2)]; potplant((x0 + .65, y0 + .65, z), 1.1, seed); potplant((x1 - .65, y0 + .65, z), .9, seed + 1)
def stairs5(x, y, z, n, dx, w, wall):   # steps on the outside of a house
    k = Kit(Matrix()); [k.box((min(x + dx * i, x + dx * (i + 1)), y - w, -3.), (max(x + dx * i, x + dx * (i + 1)), y, z / n * (i + 1)), wall) for i in range(n)]; k.end(.02)
def house5(i, shut=False):   # one of the houses; its door looks to -y, the middle is at 0
    rg = rgf(i * 7 + 5); wall = m_lime(); trim = m_ash("white_sandstone_blocks_02", .45, "#f4e6cc", 1.2); sh = m_paint(SHC[i % 6], .55, .5); w = rg.uniform(6.2, 8.8); d = rg.uniform(5.6, 7.4); fl = (2, 1, 2, 3, 2, 1, 2, 3, 2, 2, 1, 2, 3, 2)[i % 14]; x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2
    k = Kit(Matrix()); k.box((x0 - .15, y0 - .15, -5.), (x1 + .15, y1 + .15, .35), trim); k.end(.06); z = block5(x0, y0, x1, y1, 0, fl, i * 3 + 1, shut, wall, trim, sh); kind = i % 4
    if kind in (0, 3): roof5(x0, y0, x1, y1, z)
    elif kind == 1: flat5(x0, y0, x1, y1, z, i, wall)
    else:   # a smaller room on top of a part of the roof, with its own golden roof
        xm = x0 + w * .52; z2 = block5(x0, y0 + .8, xm, y1, z, 1, i * 3 + 2, shut, wall, trim, sh, door=False, H=2.6); roof5(x0, y0 + .8, xm, y1, z2, .36, .3); flat5(xm, y0, x1, y1, z, i + 1, wall)
    if fl > 1 and i % 3 == 0: stairs5(x1 + .1, y0 + 1.5, 2.95, 13, .0, 0, wall) if False else (lambda k: ([k.box((x1, y1 - .28 * (j + 1), -3.), (x1 + 1.15, y1 - .28 * j, 2.95 * (1 - j / 12)), wall) for j in range(12)], k.end(.02)))(Kit(Matrix()))
    if i % 2 == 0: a = x0 + .3 if i % 4 else x0 + w * .45; b = a + w * .48; awn((a, y0 - .02, 2.55), (b, y0 - .02, 2.55), .55, (0, -1.75, 0), m_awn(*AWN[(i // 2) % 5]))
    if fl > 1 and i % 4 in (1, 2):   # a small wooden balcony
        u = x0 + w * .30; w_ = wood5("#7a5230"); k = Kit(Matrix()); k.box((u - 1.2, y0 - 1.05, 2.95), (u + 1.2, y0, 3.07), w_); k.box((u - 1.2, y0 - 1.05, 3.92), (u + 1.2, y0 - .97, 4.0), w_); [k.box((x - .03, y0 - 1.03, 3.05), (x + .03, y0 - .97, 3.94), w_) for x in np.arange(u - 1.17, u + 1.2, .26)]; [k.box((u + q - .04, y0 - 1.0, 2.35), (u + q + .04, y0, 2.45), w_) for q in (-1., 0, 1.)]; k.end(.01); [potplant((u + q, y0 - .7, 3.07), .75, i + 5) for q in (-.8, .8)]
    potplant((x0 + .5, y0 - .55, -.05), 1.2, i); amph((x1 - .5, y0 - .5, -.05), 1.05); i % 3 == 1 and amph((x1 - 1.1, y0 - .45, -.05), .8, "#a85c34"); i % 3 == 2 and climb([(x0 - .1 + .12 * math.sin(q), y0 - .12, q) for q in np.arange(.4, 2.9 * min(fl, 2) + .6, .55)] + [(x0 + q, y0 - .15, 2.9 * min(fl, 2) + .3) for q in np.arange(.3, 2.6, .55)], .48, 1500, i, ("#d8357e", "#f0a63a", "#8a5ad0")[i % 3])
NH = 14
def houseshape(i, shut): return shape(f"house5_{i}_{int(shut)}", lambda: house5(i, shut))
TOWER = (-62., -50.)   # the old tower stands here
def lots(seed=8):   # where every house stands: rings that follow the wall, small streets between them
    rg = rgf(seed); L = []; n = 0
    for q, r0 in enumerate((80.5, 69.5, 58.5, 47.5, 36.5)):
        a = .13 * q; end_ = a + TAU
        while a < end_ - 6.0 / r0:
            r = r0 * float(wallr(a)) / CR + rg.uniform(-.7, .7); x, y = r * math.cos(a), r * math.sin(a); step = rg.uniform(8.9, 10.2) + (3.4 if rg.random() < .16 else 0); a += step / r0; n += 1
            if ((x - AG[0]) / (AG[2] + 6.5)) ** 2 + ((y - AG[1]) / (AG[3] + 6.)) ** 2 < 1 or (abs(x + 2 * (y > -39)) < 10.5 and y < 9) or math.hypot(x - TOWER[0], y - TOWER[1]) < 12.5 or ((x + 2) / 31) ** 2 + ((y - 27) / 23) ** 2 < 1: continue
            face = math.degrees(math.atan2(y, x)) + 90 + (180 if rg.random() < .18 else 0) + rg.uniform(-6, 6); L.append((x, y, face, n * 5 % NH, rg.random()))
    P = [(a[0], a[1]) for a in L]   # small houses fill the gaps
    for _ in range(5000):
        a, r = rg.uniform(0, TAU), 85 * math.sqrt(rg.random()); x, y = r * math.cos(a), r * math.sin(a)
        if r > float(wallr(a)) - 8.5 or min(math.hypot(x - q[0], y - q[1]) for q in P) < 8.6 or ((x - AG[0]) / (AG[2] + 5.)) ** 2 + ((y - AG[1]) / (AG[3] + 4.8)) ** 2 < 1 or (abs(x + 2 * (y > -39)) < 10.5 and y < 9) or math.hypot(x - TOWER[0], y - TOWER[1]) < 11 or ((x + 2) / 30) ** 2 + ((y - 27) / 22.) ** 2 < 1: continue
        P.append((x, y)); n += 1; L.append((x, y, math.degrees(a) + 90 * rg.integers(0, 4) + rg.uniform(-8, 8), n * 5 % NH, rg.random()))
    return L
def houses(shut=-1., order=None):   # shut: 0 all windows open .. 1 all closed, one after the other
    for j, (x, y, a, i, r) in enumerate(lots()): o = copy(houseshape(i, r < shut), (x, y, float(gz5(x, y)) + .1), a, 1. + .10 * math.sin(j * 7.7), "house"); o["hi"] = i; o["hr"] = r
def shutnow(k):   # the same houses, but this many of the windows are closed now (0 .. 1)
    for o in bpy.context.scene.objects:
        if "hr" in o: me = houseshape(o["hi"], o["hr"] < k); o.data = me if o.data != me else o.data
# ---------- the wall
def ringmesh(name, prof, mat, a0=-math.pi, a1=math.pi, n=360, uvk=1.):   # a profile (r, z) that runs along the line of the wall
    a = np.linspace(a0, a1, n); R_ = wallr(a); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(R_ * np.cos(a)), np.diff(R_ * np.sin(a))))]); P, U, h = [], [], np.concatenate([[0], np.cumsum([math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]) for i in range(len(prof) - 1)])]); m = len(prof)
    for t, r, q in zip(a, R_, s): P += [((r + p[0]) * math.cos(t), (r + p[0]) * math.sin(t), p[1]) for p in prof]; U += [(q * uvk, v * uvk) for v in h]
    return mesh(name, P, F=[(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)], mat=mat, uv=U, smooth=False)
WH = 13.3; GA = -math.pi / 2; GW = .092   # height of the wall, where the gate is, half its angle
def merlon(): m = m_ash("white_sandstone_blocks_02", .30, "#f7e7c8", 1.2); box_((-.70, -.42, 0), (.70, .42, 1.35), m, .06); spin((0, 0, 0), [(0, 0)], m) if False else None; box_((-.82, -.52, 1.35), (.82, .52, 1.55), m_tile5("#dc9a3c"), .05)
def banner5(c="#2450a0", g="#e8b040", w=1.7, h=5.2, t=0., k=0):   # a long blue flag with a golden sun, it moves a little
    P, U = [], []; m, n = 9, 22
    for j in range(n):
        v = j / (n - 1); b = .16 * v * math.sin(v * 7 - t * 3 + k)
        for i in range(m): u = i / (m - 1); e = v * h + (.55 * (1 - abs(2 * u - 1)) if j == n - 1 else 0); P.append(((u - .5) * w, b + .10 * v * math.sin(u * 6 + k + t), -e)); U.append((u, v))
    mesh("banner5", P, F=[(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(n - 1) for i in range(m - 1)], mat=m_banner(c, g), uv=U, smooth=True); tube([(-w * .62, 0, .02), (w * .62, 0, .02)], .05, m_bronze5("#e8b040", .2, .4), 8, "rod")
def m_banner(c, g):
    def f():
        s = 512; im = Image.new("RGB", (s, s * 3), c); d = ImageDraw.Draw(im); q = s; [d.rectangle((e, e, s - e - 1, s * 3), outline=g, width=9) for e in (22, 48)]; X, Y = s // 2, int(s * .95)
        for i in range(16): a = TAU * i / 16; r = 200 if i % 2 == 0 else 165; d.polygon([(X + 118 * math.cos(a - .13), Y + 118 * math.sin(a - .13)), (X + r * math.cos(a), Y + r * math.sin(a)), (X + 118 * math.cos(a + .13), Y + 118 * math.sin(a + .13))], fill=g)
        d.ellipse((X - 105, Y - 105, X + 105, Y + 105), fill=g); d.ellipse((X - 78, Y - 78, X + 78, Y + 78), outline=c, width=8)
        for j in range(3): y = int(s * (1.72 + j * .36)); [d.polygon([(x, y), (x + 40, y - 40), (x + 80, y), (x + 40, y + 40)], outline=g, width=8) for x in range(70, s - 120, 97)]
        n = N("banner5"); t = n("TexImage"); im = im.transpose(Image.FLIP_TOP_BOTTOM); p = os.path.join(CACHE, f"ban{c[1:]}.png"); im.save(p); t.image = bpy.data.images.load(p); n.set(t.inputs[0], n("CombineXYZ", X=n.xyz(uvc(n))[0], Y=n.math("SUBTRACT", 1., n.xyz(uvc(n))[1]))); u, v, _ = n.xyz(uvc(n)); w_ = n("Bump", Strength=.3, Distance=.01, Height=n.math("SINE", n.math("MULTIPLY", u, 900.)))
        return n.end(n("MixShader", i0=.22, i1=n("BsdfPrincipled", Base_Color=t.outputs[0], Roughness=.75, Sheen_Weight=.4, Normal=w_), i2=n("BsdfTranslucent", Color=t.outputs[0])))
    return once(("banner5", c), f)
def m_wall(): return m_ash("white_sandstone_bricks_03", .16, "#fff3dc", 1.75, .72, True)
def cone5(at, r, h, n=26, mat=None):   # a round pointed roof of tiles
    mat = mat or m_tile5("#e0a040"); x, y, z = at; P, U = [], []; nu = 12 * n; nv = max(8, int(h / .38))
    for j in range(nv):
        for v, e in ((j / nv, .05), ((j + 1.1) / nv, 0.)): P += [(x + (r * max(0, 1 - v) * (1 + .035 * abs(math.sin(n * a / 2))) + e) * math.cos(a), y + (r * max(0, 1 - v) * (1 + .035 * abs(math.sin(n * a / 2))) + e) * math.sin(a), z + min(v, 1) * h + .10 * r * (1 - v) ** 3 + e * .5) for a in np.linspace(0, TAU, nu, endpoint=False)]
    F_ = [(j * 2 * nu + i, j * 2 * nu + (i + 1) % nu, (2 * j + 1) * nu + (i + 1) % nu, (2 * j + 1) * nu + i) for j in range(nv) for i in range(nu)]; mesh("cone5", P, F=F_, mat=mat, smooth=True, sharp=50); ball("knob", (x, y, z + h + .12), .22, m_bronze5("#f2bc4a", .16, .3), 18); tube([(x, y, z + h), (x, y, z + h + 1.5)], .045, m_bronze5("#f2bc4a", .16, .3), 8, "tip")
def turn5(at, prof, mat, seg=48, uvr=None):   # a turned body with a stone picture that is not stretched
    x, y, z = at; P, U = [], []; h = np.concatenate([[0], np.cumsum([math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]) for i in range(len(prof) - 1)])]); r0 = uvr or max(p[0] for p in prof); m = len(prof)
    for a in np.linspace(0, TAU, seg + 1): P += [(x + r * math.cos(a), y + r * math.sin(a), z + q) for r, q in prof]; U += [(a * r0, v) for v in h]
    return mesh("turn5", P, F=[(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(seg) for j in range(m - 1)], mat=mat, uv=U, smooth=True, sharp=35)
def walltower(k=0):   # a round tower of the wall with a pointed golden roof (k = 0) or with teeth and a big fire bowl
    w = m_wall(); H = 17.4; turn5((0, 0, -4), [(5.0, 0), (4.35, 5), (4.1, H + 1.), (4.15, H + 1.1), (4.75, H + 2.0), (4.75, H + 2.9), (4.2, H + 2.9), (4.2, H + 2.3), (0, H + 2.3)], w); z = H - 1.1
    [box_((x - .28, -.5, 0), (x + .28, .5, 1), w) for x in ()]; bl_ = m_pane(); tr = m_ash("white_sandstone_blocks_02", .30, "#f7e7c8", 1.2)
    for a in np.arange(0, 360, 45):
        for q in (5.5, 11.): o = box_((-.30, -4.32, q), (.30, -3.9, q + 1.7), bl_, .02); o.matrix_world = Matrix.Rotation(math.radians(a + (22 if q > 6 else 0)), 4, "Z") @ o.matrix_world; o = box_((-.52, -4.42, q + 1.7), (.52, -3.9, q + 2.0), tr, .03); o.matrix_world = Matrix.Rotation(math.radians(a + (22 if q > 6 else 0)), 4, "Z") @ o.matrix_world
    if k == 0: [cyl((4.2 * math.cos(a), 4.2 * math.sin(a), z), (4.2 * math.cos(a), 4.2 * math.sin(a), z + 2.7), .22, tr, None, 14) for a in np.arange(8) * TAU / 8]; turn5((0, 0, z + 2.7), [(0, 0), (4.9, 0), (4.9, .35), (0, .35)], tr); cone5((0, 0, z + 3.0), 5.3, 5.4)
    else:
        for a in np.arange(0, 360, 30): o = box_((-.62, -4.75, z - .1), (.62, -4.0, z + 1.35), tr, .06); o.matrix_world = Matrix.Rotation(math.radians(a), 4, "Z") @ o.matrix_world
        spin((0, 0, z - .4), [(0, 0), (.9, 0), (.35, .5), (.35, 1.5), (1.5, 2.2), (1.6, 2.4), (1.35, 2.35), (0, 2.1)], m_bronze5("#d89a3c", .25, .8), 32)
def citywall(t=0.):   # the whole wall round the city, with towers, teeth, walk and flags
    n = [(3.6, -4), (2.9, 2.), (2.3, WH - .9), (2.75, WH - .5), (2.75, WH + .55), (2.15, WH + .55), (2.15, WH), (-2.2, WH), (-2.2, WH + .7), (-2.6, WH + .7), (-2.6, -4)]; ringmesh("wall5", n, m_wall(), GA + GW, GA - GW + TAU, 380); me = shape("merlon", merlon)
    ringmesh("band5", [(2.62, WH - 2.9), (2.70, WH - 2.9), (2.60, WH - 1.75), (2.50, WH - 1.75)], m_frieze(), GA + GW, GA - GW + TAU, 380)
    for a in np.arange(GA + GW + .02, GA - GW + TAU, .0262): r = float(wallr(a)); copy(me, ((r + 2.45) * math.cos(a), (r + 2.45) * math.sin(a), WH + .5), math.degrees(a) + 90, 1., "merlon")
    for i in range(18):
        a = GA + (i + 1) * TAU / 19; r = float(wallr(a)) + .6; copy(shape(f"wtower{i % 2}", lambda i=i: walltower(i % 2)), (r * math.cos(a), r * math.sin(a), 0), math.degrees(a) + 90, 1., "wtower"); b = a + TAU / 38; r = float(wallr(b)) + 3.0; copy(shape(f"ban{i % 3}", lambda i=i: banner5(("#2450a0", "#1f8f98", "#2450a0")[i % 3], k=i)), (r * math.cos(b), r * math.sin(b), WH - .6), math.degrees(b) + 90, 1., "ban")
def frieze_im():   # a band for the wall: ships, suns, waves, birds and leaves in blue and gold on white
    s = 384; W = s * 8; im = Image.new("RGB", (W, s), "#f3e6c8"); d = ImageDraw.Draw(im); B, G, T, C_ = "#24509a", "#dc9a30", "#1f8f98", "#d8694e"
    for y in (0, s - 34): d.rectangle((0, y, W, y + 34), fill=B); [d.rectangle((x, y + 10, x + 22, y + 24), fill=G) for x in range(0, W, 48)]
    for i in range(8):
        x = i * s + s // 2; y = s // 2
        if i % 4 == 0:   # sun
            [d.polygon([(x + 62 * math.cos(a - .12), y + 62 * math.sin(a - .12)), (x + 112 * math.cos(a), y + 112 * math.sin(a)), (x + 62 * math.cos(a + .12), y + 62 * math.sin(a + .12))], fill=G) for a in np.arange(16) * TAU / 16]; d.ellipse((x - 56, y - 56, x + 56, y + 56), fill=G, outline=C_, width=7)
        elif i % 4 == 1:   # ship on waves
            d.polygon([(x - 120, y + 20), (x + 120, y + 20), (x + 84, y + 66), (x - 92, y + 66)], fill=C_); d.polygon([(x - 8, y - 100), (x - 8, y + 10), (x - 92, y + 4)], fill=T); d.polygon([(x + 8, y - 100), (x + 8, y + 10), (x + 80, y + 4)], fill=B); [d.arc((x - 150 + j * 50, y + 60, x - 100 + j * 50, y + 110), 180, 360, fill=B, width=9) for j in range(6)]
        elif i % 4 == 2:   # tree
            d.line((x, y + 110, x, y - 90), fill=B, width=12); [d.ellipse((x + q * 40 - 26 + q * j * 5, y - 90 + j * 38, x + q * 40 + 26 + q * j * 5, y - 60 + j * 38), fill=T if (j + q) % 2 else G) for j in range(4) for q in (-1, 1)]
        else:   # bird
            d.ellipse((x - 70, y - 30, x + 60, y + 50), fill=B); d.ellipse((x + 40, y - 70, x + 96, y - 14), fill=B); d.polygon([(x + 92, y - 48), (x + 132, y - 38), (x + 90, y - 30)], fill=G); d.polygon([(x - 60, y), (x - 130, y - 50), (x - 120, y + 24)], fill=T); d.ellipse((x + 62, y - 54, x + 76, y - 40), fill="#f3e6c8"); [d.line((x + q, y + 46, x + q, y + 100), fill=G, width=8) for q in (-14, 16)]
    return im
def m_frieze(k=1 / 1.15):
    def f(): p = os.path.join(CACHE, "frieze5.png"); frieze_im().transpose(Image.FLIP_TOP_BOTTOM).save(p); n = N("frieze5"); u, v, _ = n.xyz(uvc(n)); t = n("TexImage"); t.image = bpy.data.images.load(p); n.set(t.inputs[0], n("CombineXYZ", X=n.math("DIVIDE", u, 1.15 * 8), Y=n.math("DIVIDE", n.math("SUBTRACT", v, .08), 1.15))); a = n("TexNoise", Vector=n.scale(n.pos(), 1.6), Scale=1., Detail=9., Roughness=.72).outputs[0]; return fin(n, n("BsdfPrincipled", Base_Color=n.mix(n.rng(a, .60, .68), t.outputs[0], lin("#e9d2a4")), Roughness=.7, Normal=n("Bump", Strength=.3, Distance=.02, Height=a)), .3)
    return once("frieze5", f)
# ---------- the gate and the balcony of the king
GY = -96.   # the front of the gate
BAL = (0., -101.4, 13.7)   # here the king stands
def arch5(w, h, y0, y1, mat, x0, x1, H, seg=28, z0=0.):   # a wall from x0 to x1 with a round arch in it
    r = w / 2; zc = h - r; A_ = [(-r, z0)] + [(-r * math.cos(b), zc + r * math.sin(b)) for b in np.linspace(0, math.pi, seg)] + [(r, z0)]; O = [(x0, z0)] + [(x0 + (x1 - x0) * u, H) for u in np.linspace(0, 1, seg)] + [(x1, z0)]; n = len(A_); P = [(x, y0, z) for x, z in A_] + [(x, y0, z) for x, z in O] + [(x, y1, z) for x, z in A_] + [(x, y1, z) for x, z in O]; F_ = []
    for i in range(n - 1): F_ += [(i, i + 1, n + i + 1, n + i), (2 * n + i + 1, 2 * n + i, 3 * n + i, 3 * n + i + 1), (i + 1, i, 2 * n + i, 2 * n + i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
    mesh("arch5", P, F=F_, mat=mat, smooth=False)
def baluster(): spin((0, 0, 0), [(.14, 0), (.14, .10), (.07, .16), (.12, .40), (.06, .70), (.13, .80), (.13, .88)], m_mar(), 20)
def col5(h, r, mat=None, gold=True):   # a column with grooves, a rolled foot and a golden head
    mat = mat or m_mar(); a = np.linspace(0, TAU, 97); P = []; Z = np.linspace(.06, .90, 10)
    for z in Z: q = r * (1.02 - .16 * z + .05 * math.sin(math.pi * z)); P += [(q * (1 - .055 * abs(math.sin(10 * b))) * math.cos(b), q * (1 - .055 * abs(math.sin(10 * b))) * math.sin(b), z * h) for b in a]
    mesh("shaft5", P, F=[(j * 97 + i, j * 97 + i + 1, (j + 1) * 97 + i + 1, (j + 1) * 97 + i) for j in range(9) for i in range(96)], mat=mat, smooth=True); spin((0, 0, 0), [(r * 1.55, 0), (r * 1.55, h * .018), (r * 1.4, h * .02), (r * 1.45, h * .035), (r * 1.2, h * .045), (r * 1.25, h * .058), (r * 1.0, h * .062)], mat, 40); g = m_bronze5("#efb648", .18, .5) if gold else mat
    spin((0, 0, h * .90), [(r * .88, 0), (r * 1.0, h * .006), (r * .88, h * .012), (r * 1.05, h * .03), (r * 1.45, h * .065), (r * 1.5, h * .072), (0, h * .072)], g, 40); [tube([(r * 1.32 * math.cos(b), r * 1.32 * math.sin(b), h * .935 + r * .16 * math.sin(c)) if False else (r * (.92 + .5 * u ** 2) * math.cos(b), r * (.92 + .5 * u ** 2) * math.sin(b), h * (.905 + .062 * u)) for u in np.linspace(0, 1, 6)], np.linspace(.10, .05, 6) * r, g, 6, "leafg") for b in np.arange(16) * TAU / 16 for c in (0,)]; box_((-r * 1.55, -r * 1.55, h * .972), (r * 1.55, r * 1.55, h), mat, .02)
def gatedoors(open_=0.):   # doors of blue wood with bronze bands. open_: 0 shut .. 1 wide open
    def leaf(s_):
        gd = m_bronze5("#efb648", .18, .5); bw = m_paint("#1f4f96", .5, .45); k = Kit(Matrix.Translation((-s_ * 4.6, 0, 0))); zt = lambda x: 6.2 + math.sqrt(max(.01, 4.6 ** 2 - x * x)); [k.box((s_ * (i * .57 + .02), 0, .05), (s_ * (i * .57 + .55), .24, zt(i * .57 + .56) - .06), bw) for i in range(8)]; k.end(.02); k = Kit(Matrix.Translation((-s_ * 4.6, 0, 0))); [k.box((s_ * .03, -.06, z), (s_ * 4.52, 0, z + .42), gd) for z in (.5, 3.1, 5.7)]; k.end(.02)
        for z in (.71, 3.31, 5.91): [ball("stud", (s_ * (.32 + i * .56) - s_ * 4.6, -.07, z), .10, gd, 10) for i in range(8)]
        o = ball("sunknob", (0, 0, 0), 1., gd, 28); o.matrix_world = Matrix.Translation((s_ * 2.3 - s_ * 4.6, -.05, 4.6)) @ Matrix.Diagonal((.75, .16, .75, 1))
    for s_ in (-1, 1): copy(shape(f"gdoor{s_}", lambda s_=s_: leaf(s_)), (s_ * 4.6, GY + .6, 0), -s_ * 92 * open_, 1., "gdoor")
def gate(open_=0., t=0.):   # two strong towers, the arch, bronze doors, and above it the balcony where the king stands at the height of the giant's knee
    w = m_ash("white_sandstone_bricks_03", .16, "#fff3dc", 1.75, .72); tr = m_ash("white_sandstone_blocks_02", .30, "#fbeccc", 1.25); gd = m_bronze5("#efb648", .18, .5); mar = m_mar()
    arch5(9.2, 10.8, GY - 1.6, GY + 6.5, w, -6.4, 6.4, 13.3); box_((-6.4, GY - 1.6, 13.2), (6.4, GY + 6.5, 13.7), tr, .05)
    for i in range(23):   # stones of the arch
        b = math.pi * (i + .5) / 23; o = box_((-.30, GY - 2.05, 4.62), (.30, GY - 1.4, 5.62 if i != 11 else 6.2), tr if i % 2 else mar, .04); o.matrix_world = Matrix.Translation((0, 0, 6.2)) @ Matrix.Rotation(b - math.pi / 2, 4, "Y") @ o.matrix_world
    for s_ in (-1, 1):
        x0, x1 = (6.2, 14.2) if s_ > 0 else (-14.2, -6.2); k = Kit(Matrix()); k.box((x0 - .5, GY - 5.0, -4), (x1 + .5, GY + 7.5, 1.6), tr); k.box((x0, GY - 4.4, 1.6), (x1, GY + 7., 21.), w); k.box((x0 - .35, GY - 4.75, 21.), (x1 + .35, GY + 7.35, 21.9), tr); k.box((x0 - .12, GY - 4.55, 12.6), (x1 + .12, GY + 7.1, 13.1), tr); k.end(.06); me = shape("merlon", merlon)
        [copy(me, (x, y, 21.8), 0, 1., "merlon") for x in np.arange(x0 + .5, x1, 1.9) for y in (GY - 4.3, GY + 6.9)]; [copy(me, (x, y, 21.8), 90, 1., "merlon") for y in np.arange(GY - 2.4, GY + 6.5, 1.9) for x in (x0 + .1, x1 - .1)]; xm = (x0 + x1) / 2; copy(shape("bigban", lambda: banner5(w=3.4, h=9.4, k=2)), (xm, GY - 4.75, 12.3), 0, 1., "ban")
        for x in (xm - 2, xm + 2): box_((x - .55, GY - 4.48, 15.2), (x + .55, GY - 4.2, 18.2), m_pane(), .02); [tube([(x + q * .275, GY - 4.53, 15.2), (x + q * .275, GY - 4.53, 18.2)], .028, m_bronze5("#8a5a2c", .4), 8, "bar") for q in (-1, 0, 1)]; [tube([(x - .55, GY - 4.53, 15.2 + q * .6), (x + .55, GY - 4.53, 15.2 + q * .6)], .024, m_bronze5("#8a5a2c", .4), 8, "bar") for q in range(1, 5)]; [box_((x + q - .14, GY - 4.62, 15.0), (x + q + .14, GY - 4.3, 18.4), mar, .03) for q in (-.68, .68)]; box_((x - .95, GY - 4.68, 18.3), (x + .95, GY - 4.3, 18.75), mar, .03)
        for z in (3.2, 4.4): pass
    open_ is None or gatedoors(open_)
    x0, x1, yb = -7.6, 7.6, GY - 7.4   # the balcony
    k = Kit(Matrix()); k.box((x0, yb, 12.95), (x1, GY - 1.2, 13.7), mar); k.box((x0 - .2, yb - .2, 13.45), (x1 + .2, GY - 1.2, 13.62), gd); k.box((x0, yb, 14.55), (x1, yb + .45, 14.80), mar); [k.box((q, yb, 14.55), (q + (.45 if q < 0 else -.45), GY - 4.4, 14.80), mar) for q in (x0, x1)]; k.end(.04); [copy(shape("baluster", baluster), (x, yb + .22, 13.68), 0, 1., "bal") for x in np.arange(x0 + .4, x1, .52)]; [copy(shape("baluster", baluster), (x, y, 13.68), 0, 1., "bal") for x in (x0 + .22, x1 - .22) for y in np.arange(yb + .7, GY - 4.5, .52)]
    for x in (x0 + .7, x0 + 1.9, x1 - 1.9, x1 - .7): tube(cv([(x, GY - 1.6, 9.6), (x, GY - 3.0, 11.4), (x, yb + 1.3, 12.9)], 10), np.linspace(.42, .30, 10), mar, 12, "console"); ball("cg", (x, yb + 1.0, 12.82), .28, gd, 16)
    board((0, yb - .012, 13.2), 0, 0, mar) if False else None; P = [(x, yb - .02, z) for z in (12.98, 13.42) for x in (x0, x1)]; mesh("bfr", P, F=[(0, 1, 3, 2)], mat=m_frieze(), uv=[(x * 2.6, v) for v in (.1, 1.2) for x in (x0, x1)], smooth=False)
    pu = m_awn("#5b2a86", "#e8b040", 1.1); [tube([(x, y, 13.7), (x, y, 18.6)], .11, gd, 12, "gp") for x in (-3.6, 3.6) for y in (yb + .8, GY - 2.0)]; P, U = [], []; m = 15   # purple roof on golden poles
    for j in range(m):
        for i in range(m): u, v = i / (m - 1), j / (m - 1); P.append((-3.9 + 7.8 * u, yb + .5 + (GY - 1.8 - yb - .5) * v, 18.7 + 1.35 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** .8 - .15 * abs(math.sin(u * 4 * math.pi)) * (1 if j in (0, m - 1) else 0))); U.append((u * 7.7, v))
    mesh("king roof", P, F=[(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(m - 1) for i in range(m - 1)], mat=pu, uv=U, smooth=True); [ball("kn", (x, y, 18.75), .2, gd, 16) for x in (-3.6, 3.6) for y in (yb + .8, GY - 2.0)]
    [tube([(-3.9 + 7.8 * i / 26, yb + .5, 18.68), (-3.9 + 7.8 * i / 26, yb + .5, 18.68 - .5 - .1 * (i % 2))], [.05, .02], gd, 6, "fringe") for i in range(27)]
def throne5(at=(0, GY - 2.9, 13.7)):   # a golden chair with a purple cushion, its back is a sun
    x, y, z = at; gd = m_bronze5("#f0b848", .17, .4); pu = m_cloth5("#5b2a86", None, sheen=.6); k = Kit(Matrix.Translation(at)); k.box((-1.1, -1.2, 0), (1.1, 1.0, .22), m_mar()); k.box((-.62, -.55, .22), (.62, .55, .72), gd); k.box((-.58, .40, .72), (.58, .58, 2.0), gd); [k.box((q - .09, -.55, .72), (q + .09, .5, 1.12), gd) for q in (-.58, .58)]; k.end(.04); o = ball("cush", (0, 0, 0), 1., pu, 24); o.matrix_world = Matrix.Translation((x, y - .05, z + .76)) @ Matrix.Diagonal((.50, .48, .12, 1)); o = ball("cb", (0, 0, 0), 1., pu, 24); o.matrix_world = Matrix.Translation((x, y + .36, z + 1.40)) @ Matrix.Diagonal((.44, .09, .50, 1))
    [tube([(x + .45 * math.cos(a), y + .5, z + 2.0 + .45 * math.sin(a)), (x + (1.05 if i % 2 else .80) * math.cos(a), y + .5, z + 2.0 + (1.05 if i % 2 else .80) * math.sin(a))], [.07, .015], gd, 8, "ray") for i, a in enumerate(np.linspace(-.1, math.pi + .1, 13))]; o = ball("sund", (0, 0, 0), 1., gd, 24); o.matrix_world = Matrix.Translation((x, y + .5, z + 2.05)) @ Matrix.Diagonal((.48, .10, .48, 1)); [ball("lh", (x + q * .58, y - .58, z + 1.12), .13, gd, 16) for q in (-1, 1)]
# ---------- the palace on the hill
def palace():
    g = 27.0; mar = m_mar(); gd = m_bronze5("#efb648", .18, .5); w = m_lime(); tr = m_ash("white_sandstone_blocks_02", .26, "#fbeccc", 1.25); X, Y = -2., 26.
    for i in range(3): box_((X - 25 + i * 1.3, Y - 17 + i * 1.3, g - 9 + i * 0), (X + 25 - i * 1.3, Y + 17 - i * 1.3, g + .55 * (i + 1)), tr if i < 2 else mar, .05)
    z0 = g + 1.65; box_((X - 17, Y - 8, z0), (X + 17, Y + 11, z0 + 9.2), w, .05); C = shape("pcol", lambda: col5(9.2, .62))
    for x in np.linspace(X - 20, X + 20, 12): copy(C, (x, Y - 12.6, z0), 0, 1., "pcol"); copy(C, (x, Y + 13.2, z0), 0, 1., "pcol")
    for y in np.linspace(Y - 9.0, Y + 9.6, 6): copy(C, (X - 20, y, z0), 0, 1., "pcol"); copy(C, (X + 20, y, z0), 0, 1., "pcol")
    z1 = z0 + 9.2; k = Kit(Matrix()); k.box((X - 21.2, Y - 13.8, z1), (X + 21.2, Y + 14.4, z1 + .8), mar); k.box((X - 21.5, Y - 14.1, z1 + 2.0), (X + 21.5, Y + 14.7, z1 + 2.5), gd); k.box((X - 21., Y - 13.6, z1 + .8), (X + 21., Y + 14.2, z1 + 2.), mar); k.end(.05)
    mesh("pfr", [(X - 21.02, Y - 13.63, z1 + .82), (X + 21.02, Y - 13.63, z1 + .82), (X + 21.02, Y - 13.63, z1 + 1.98), (X - 21.02, Y - 13.63, z1 + 1.98)], F=[(0, 1, 2, 3)], mat=m_frieze(), uv=[(0, .08), (42, .08), (42, 1.23), (0, 1.23)], smooth=False); z2 = z1 + 2.5; h = 14.4; rs = .34; W = 43.6; l = (h + .3) / math.cos(rs); t = m_tile5("#eaaa3e"); ym = Y + .3
    tiles(Matrix.Translation((X - W / 2, ym - h - .3, z2)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((-W, 0, 0)), W, l, t, rs); tiles(Matrix.Translation((X - W / 2, ym + h + .3, z2)), W, l, t, rs); zr = z2 + h * math.tan(rs); tube([(X - W / 2, ym, zr + .3), (X + W / 2, ym, zr + .3)], .35, gd, 12, "ridge")
    for s_ in (-1, 1): x = X + s_ * (W / 2 - .7); mesh("ped", [(x, ym - h, z2), (x, ym + h, z2), (x, ym, zr), (x - s_ * .5, ym - h, z2), (x - s_ * .5, ym + h, z2), (x - s_ * .5, ym, zr)], tri=PRISM, mat=mar, smooth=False); o = ball("psun", (0, 0, 0), 1., gd, 32); o.matrix_world = Matrix.Translation((x + s_ * .1, ym, z2 + 1.9)) @ Matrix.Diagonal((.25, 1.4, 1.4, 1)); [ball("ak", (x, ym + q * h, z2 + .6 + (zr - z2) * (1 - abs(q))), .5, gd, 16) for q in (-1, 0, 1)]
    for i in range(5): x = X - 13.6 + i * 6.8; box_((x - 1.1, Y - 8.12, z0), (x + 1.1, Y - 7.9, z0 + 4.8), m_paint("#1f4f96", .5, .3), .03); [box_((x + q - .2, Y - 8.4, z0), (x + q + .2, Y - 7.9, z0 + 5.0), mar, .03) for q in (-1.3, 1.3)]; box_((x - 1.8, Y - 8.5, z0 + 5.), (x + 1.8, Y - 7.9, z0 + 5.6), gd, .04)
    sz_ = lambda y: max(float(gz5(X, y)), float(gz5(X + 5, y)), float(gz5(X - 5, y))) + .45; k = Kit(Matrix()); n = 60; ya, yb_ = AG[1] + AG[3] + 2, Y - 17; [k.box((X - 5.4, yb_ - (yb_ - ya) * (i + 1) / n, -2), (X + 5.4, yb_ - (yb_ - ya) * i / n + .1, sz_(yb_ - (yb_ - ya) * (i + .3) / n)), tr if i % 6 else mar) for i in range(n)]; k.end(.03)   # the great stairs
    for q in (-1, 1): [(lambda f: (box_((X + q * 6.6 - .7, y - .7, -2), (X + q * 6.6 + .7, y + .7, f + 2.0), tr, .06), copy(tree("cypress", int(abs(y)) % 3) if j % 2 else shape("pbowl", lambda: spin((0, 0, 0), [(0, 0), (.6, 0), (.2, .3), (.2, .9), (1.0, 1.4), (1.1, 1.55), (.9, 1.5), (0, 1.3)], gd, 32)), (X + q * 6.6, y, f + 2.0), 0, .62 if j % 2 else 1., "pst")))(sz_(y)) for j, y in enumerate(np.linspace(yb_ - 1.5, ya + 2, 7))]
    for q in (-1, 1): [copy(tree(k, j % 3), (X + q * (9.2 + .8 * (j % 2)), y, float(gz5(X + q * 9.2, y)) - .1), j * 50, sz, "garden") for j, (y, k, sz) in enumerate([(-34 + 3.3 * i, ("bush", "olive", "bush", "cypress")[i % 4], (1.5, .55, 1.4, .6)[i % 4]) for i in range(13)])]
    for q in (-1, 1): copy(shape("wtower0", lambda: walltower(0)), (X + q * 24, Y + 13, g - 9.5), 0, .95, "ptower"); copy(shape("bigban", lambda: banner5(w=3.4, h=9.4, k=2)), (X + q * 17.4, Y - 13.95, z1 - .2), 0, .62, "ban")
# ---------- the old leaning tower
def stone_(a, b, mat, rg, name="stone"):   # one old stone: round edges, bumps, broken corners
    a, b = np.array(a, float), np.array(b, float); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=13, use_grid_fill=True); c, h = (a + b) / 2, (b - a) / 2; sd = Vector(rg.uniform(-50, 50, 3)); r = .065 / h
    for v in bm.verts:
        q = np.array(v.co); e = np.maximum(np.abs(q) - (1 - r), 0) / r; L = np.linalg.norm(e); q = np.where(e > 0, np.sign(q) * ((1 - r) + r * e / max(L, 1.)), q); p = Vector(c + q * h); k = mn_.fractal((p + sd) * 1.7, 1., 2., 4); p += Vector(q).normalized() * (.055 * k - .06 * max(0., k - .35) * 2 + .022 * mn_.fractal((p + sd) * 6.5, 1., 2., 3)); v.co = p
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); [setattr(f, "use_smooth", True) for f in me.polygons]; o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def oldtower():   # stands at 0. Older than everything: grey-gold stone, cracks, plants, a broken crown and wooden props
    w = m_ash("old_stone_wall", .20, "#ffe9c6", 1.5, .8, True, .55); tr = m_ash("castle_brick_02_white", .22, "#f2dcb4", 1.1, .9, True, .3); H = 33.; prof = [(5.9, -4), (5.5, 1.2), (5.0, 1.5), (4.75, 12), (4.95, 12.1), (4.95, 12.9), (4.6, 13.), (4.35, 23), (4.6, 23.1), (4.6, 23.9), (4.3, 24.), (4.2, 30.4), (5.2, 31.8), (5.2, 33.), (4.5, 33.), (4.5, 32.), (0, 32.)]
    turn5((0, 0, 0), prof, w, 64); bk = plain_("#100d0b", .95); rg = rgf(77)
    for i in range(17):   # small windows go up in a spiral
        a = i * 51; z = 3.5 + i * 1.62; r = 4.95 - .022 * z; M = Matrix.Rotation(math.radians(a), 4, "Z"); o = box_((-.34, -r - .10, z), (.34, -r + .6, z + 1.35), bk, .02); o.matrix_world = M @ o.matrix_world; [setattr(o, "matrix_world", M @ o.matrix_world) for o in (box_((-.62, -r - .22, z + 1.35), (.62, -r + .4, z + 1.66), tr, .05), box_((-.55, -r - .24, z - .22), (.55, -r + .4, z), tr, .05))]
    for i in range(16):
        if i in (3, 4, 9): continue
        R_ = Matrix.Rotation(TAU * i / 16, 4, "Z") @ Matrix.Rotation(rg.uniform(-.03, .03), 4, "Y"); z = 32.95; C_ = rg.uniform(.42, .58, 4 if i % 5 else 2)   # each tooth is built of old stones, no two are the same
        for j, h in enumerate(C_):
            w_ = .70 - .05 * j; cut = rg.uniform(-.25, .25) if j % 2 == 0 else 9; X_ = [(-w_, cut - .015), (cut + .015, w_)] if abs(cut) < 1 else [(-w_, w_)]
            for x0, x1 in X_:
                if j == len(C_) - 1 and rg.random() < .25: continue
                o = stone_((x0, -5.27 + rg.uniform(0, .07), z), (x1, -4.43 - rg.uniform(0, .07), z + h - .012), w, rg); o.matrix_world = R_ @ o.matrix_world
            z += h
    for a0, z0, n in ((1.2, 5, 16), (3.4, 15, 14), (5.1, 24, 10)):   # cracks
        L = []; a, z = a0, z0
        for _ in range(n): L.append(((4.93 - .0215 * z + .05) * math.cos(a), (4.93 - .0215 * z + .05) * math.sin(a), z)); a += rg.uniform(-.09, .09); z += .55
        tube(L, np.concatenate([np.linspace(.02, .085, n // 2), np.linspace(.085, .02, n - n // 2)]), bk, 6, "crack")
    P = []; [P.append(((4.95 - .022 * z + .12) * math.cos(b), (4.95 - .022 * z + .12) * math.sin(b), z)) for b0, zt in ((-1.9, 17), (-1.0, 9), (.3, 12), (2.4, 20)) for z in np.arange(0, zt, .75) for b in (b0 + rg.normal(0, .10) + .012 * z,)]; Q, Nn = puffs([(p, (.75, .75, .75)) for p in P], 15000, rg); k = np.hypot(Q[:, 0], Q[:, 1]) > 4.95 - .022 * Q[:, 2]; cards5(Q[k], Nn[k], .26, m_leaf5("#2f5a20", "#7fa83e"), 5)
    wd_ = wood5("#7a5230"); [tube([(4.6 * math.cos(b) * 2.1, 4.6 * math.sin(b) * 2.1, -1.5), (4.9 * math.cos(b), 4.9 * math.sin(b), 10.5)], .24, wd_, 10, "prop") for b in (2.55, 2.95, 3.35)]
TBASE = 3.0
def tower(lean=6., az=115., drop=0.):   # lean: how far it leans (degrees), az: to where. It turns over the edge of its foot
    me = shape("oldtower", oldtower); d = Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0)); piv = Vector((*TOWER, float(gz5(*TOWER)))) + d * 4.4; ax = Vector((0, 0, 1)).cross(d); o = bpy.data.objects.new("oldtower", me); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(lean), 4, ax) @ Matrix.Translation(-d * 4.4 + Vector((0, 0, -drop))); return o
# ---------- windmills
def millbody():
    w = m_lime(); turn5((0, 0, -2), [(3.3, 0), (3.0, 3), (2.55, 9.5), (2.7, 9.6), (2.7, 9.9), (0, 9.9)], w, 48); th = once("thatch", lambda: (lambda n: fin(n, n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.scale(n.obj(), (9, 9, 1.2)), Scale=1., Detail=6.).outputs[0], lin("#8a6a34"), lin("#e6c878")), Roughness=.95, Normal=n("Bump", Strength=1., Distance=.08, Height=n("TexNoise", Vector=n.scale(n.obj(), (14, 14, 1.)), Scale=1., Detail=5.).outputs[0])), .5))(N("thatch"))); spin((0, 0, 7.8), [(3.3, -.25), (3.35, 0), (2.4, 1.2), (1.2, 2.5), (.15, 3.3), (0, 3.35)], th, 48)
    wd_ = m_paint("#1f8f98", .5, .5); box_((-.6, -3.25, 0), (.6, -2.7, 2.1), wd_, .04); box_((-.8, -3.2, 2.1), (.8, -2.6, 2.4), m_mar(), .03); [box_((q * 1.6 - .35, -2.95, 4.6), (q * 1.6 + .35, -2.2, 5.6), plain_("#14100d", .9), .02) for q in (0,)]; tube([(0, 1.0, 7.4), (0, -4.0, 7.4)], .16, wood5("#6e4a2a"), 12, "axle"); amph((2.4, -3.0, 0), 1.2); potplant((-2.2, -3.2, 0), 1.4, 3)
def millwheel():   # eight sails of white cloth on a wheel of poles; it turns round y
    wd_ = wood5("#7a5230"); cl = m_awn("#f6ecd8", "#f2e2c0", .9); L = 5.4
    for i in range(8):
        a = TAU * i / 8; R_ = Matrix.Rotation(a, 3, "Y"); e = lambda x, y, z: tuple(R_ @ Vector((x, y, z))); tube([(0, 0, 0), e(0, 0, L)], .07, wd_, 8, "spar"); P, U = [], []; m = 8
        for j in range(m):
            v = .18 + .78 * j / (m - 1)
            for q in range(m): u = q / (m - 1); P.append(e(.05 + 2.5 * (v - .12) * u * (1.1 - .15 * v), -.10 - .42 * math.sin(math.pi * u) * v, L * v - .5 * u * v)); U.append((u * 2, v))
        mesh("sail", P, F=[(j * m + q, j * m + q + 1, (j + 1) * m + q + 1, (j + 1) * m + q) for j in range(m - 1) for q in range(m - 1)], mat=cl, uv=U, smooth=True); b = TAU * (i + 1) / 8; tube([e(0, 0, L), tuple(Matrix.Rotation(b, 3, "Y") @ Vector((0, 0, L)))], .018, plain_("#cbb48a", .8), 5, "rope")
    ball("hub", (0, -.1, 0), .38, wd_, 16)
MILLS = [(96 + i * 27., -66 + 11 * math.sin(i * 1.7) - 5 * i, 14 + 7 * math.sin(i * 2.3)) for i in range(1, 7)]   # on the green ridge east of the city
def mills(t=0., speed=.35):
    for i, (x, y, a) in enumerate(MILLS): z = float(gz5(x, y)); copy(shape("millbody", millbody), (x, y, z), a, 1.25, "mill"); o = copy(shape("millwheel", millwheel), (0, 0, 0), 0, 1., "millwheel"); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(1.25, 4) @ Matrix.Translation((0, -3.7, 7.4)) @ Matrix.Rotation(t * speed * (1 + .13 * math.sin(i * 5)) + i * .3, 4, "Y")
# ---------- the great square
def m_mosaic():   # the floor of the square: a golden sun, waves and rings of small stones
    def f():
        n = N("mosaic5"); p = n("VectorMath", {"operation": "ADD"}, i0=n.pos(), i1=(-AG[0], -AG[1], 0)).outputs[0]; x, y, _ = n.xyz(p); r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y))); a = n.math("ARCTAN2", y, x); ray = n.math("MULTIPLY", n.math("PINGPONG", n.math("DIVIDE", a, TAU / 32), 1.), 3.2); G, B, T, W = lin("#d99a34"), lin("#2a5698"), lin("#2b9a9c"), lin("#efe2c4"); st = lambda v, e: n.rng(v, e - .03, e + .03)
        c = n.mix(st(r, 3.2), G, B); c = n.mix(st(r, 3.5), c, n.mix(st(n.math("ADD", r, ray), 7.2), G, W)); c = n.mix(st(r, 7.4), c, B); c = n.mix(st(r, 7.8), c, n.mix(st(n.math("ADD", r, n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", a, 40.)), .22)), 8.6), T, W)); c = n.mix(st(r, 9.4), c, G); c = n.mix(st(r, 9.7), c, n.mix(n.math("GREATER_THAN", n.math("PINGPONG", n.math("ADD", n.math("MULTIPLY", x, .35), n.math("MULTIPLY", y, .35)), 1.), .5), W, lin("#e0c89c")))
        v = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n.scale(p, 5.5), Scale=1., Randomness=.55).outputs["Distance"]; j = n.rng(v, .02, .06); vc = n("SeparateColor", i0=n("TexVoronoi", Vector=n.scale(p, 5.5), Scale=1., Randomness=.55).outputs["Color"]).outputs[0]; c = n.mix(n.math("MULTIPLY", vc, .35), c, n.scale(c, .55)); c = n.mix(j, lin("#8a7352"), c); w = n("TexNoise", Vector=n.scale(p, .35), Scale=1., Detail=7.).outputs[0]; c = n.mix(n.math("MULTIPLY", n.rng(w, .45, .75), .30), c, lin("#c8ac7c"))
        # hundreds of years of feet: dust, worn colours, lost stones, moss in the joints, wet traces
        o = n.pos(); big = n("TexNoise", Vector=n.scale(o, .16), Scale=1., Detail=8., Roughness=.7).outputs[0]; mid = n("TexNoise", Vector=n.scale(o, 1.3), Scale=1., Detail=8., Roughness=.7).outputs[0]; fine = n("TexNoise", Vector=n.scale(o, 40.), Scale=1., Detail=5.).outputs[0]; wear = n.math("ADD", n.math("MULTIPLY", big, .6), n.math("MULTIPLY", mid, .4)); c = n.mix(n.math("MULTIPLY", n.rng(wear, .40, .62), .55), c, n.mix(vc, lin("#cdb48a"), lin("#e6d6b4"))); lost = n.math("MULTIPLY", n.math("GREATER_THAN", vc, .80), n.rng(wear, .50, .56)); c = n.mix(lost, c, n.mix(fine, lin("#7d6646"), lin("#b2946a"))); c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1., j), n.rng(mid, .50, .62)), c, lin("#5f7034")); c = n.mix(n.math("MULTIPLY", n.rng(mid, .56, .78), .45), c, lin("#a98a5e")); h = n.math("ADD", n.math("MULTIPLY", j, n.math("SUBTRACT", 1., n.math("MULTIPLY", lost, .9))), n.math("ADD", n.math("MULTIPLY", vc, .5), n.math("MULTIPLY", n.math("ADD", fine, n.math("MULTIPLY", mid, 3.)), .22)))
        return fin(n, n("BsdfPrincipled", Base_Color=c, Roughness=n.math("ADD", .56, n.math("MULTIPLY", mid, .42)), Normal=n("Bump", Strength=.75, Distance=.035, Height=h)), .5)
    return once("mosaic5", f)
FRUIT = ["#f08a24", "#d83a2c", "#8aa83a", "#f0c53a", "#7a3a8a", "#e8b070"]
REALFRUIT = None   # city6 puts scanned fruit here
def stall(i):   # a market stall with a striped roof and boxes of fruit, bread, cloth or jars
    rg = rgf(i + 60); w_ = wood5("#8a5f38"); awn((-1.5, .8, 2.65), (1.5, .8, 2.65), .45, (0, -2.1, 0), m_awn(*AWN[i % 5]), .10, False); [tube([(x, y, 0), (x, y, 2.65 if y > 0 else 2.2)], .05, w_, 8, "pole") for x in (-1.45, 1.45) for y in (.8, -1.2)]; k = Kit(Matrix()); k.box((-1.45, -1.0, .75), (1.45, .4, .85), w_); k.box((-1.4, -1.0, .0), (1.4, -.94, .75), w_); k.end(.01)
    for j in range(4):
        x = -1.05 + j * .70; k = Kit(Matrix()); [k.box(a, b, w_) for a, b in (((x - .31, -.95, .85), (x + .31, -.92, 1.02)), ((x - .31, -.25, .85), (x + .31, -.22, 1.10)), ((x - .31, -.95, .85), (x - .28, -.22, 1.05)), ((x + .28, -.95, .85), (x + .31, -.22, 1.05)))]; k.end(.005); c = plain_(FRUIT[(i + j) % 6], .4, 0., .2); REALFRUIT and REALFRUIT(i + j, x, rg) or [ball("fr", (x - .22 + .11 * (q % 5) + rg.uniform(-.02, .02), -.86 + .11 * (q // 5) + rg.uniform(-.02, .02), .95 + .02 * (q // 5) + rg.uniform(0, .05)), rg.uniform(.055, .07), c, 10) for q in range(30)]
    amph((1.75, -.6, 0), .9); amph((-1.8, -.4, 0), 1.0, "#a85c34")
def fountain():
    m = m_mar(); wa = once("wat5", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.03, .22, .25, 1), Roughness=.06, Normal=n("Bump", Strength=.4, Distance=.05, Height=n("TexNoise", Vector=n.scale(n.pos(), 3.), Scale=1., Detail=3.).outputs[0]))))(N("wat5"))); spin((0, 0, 0), [(3.0, 0), (3.0, .25), (2.75, .3), (2.75, .85), (2.95, .9), (2.95, 1.0), (2.55, 1.0), (2.5, .3), (0, .3)], m, 56); spin((0, 0, 0), [(2.52, .82), (0, .82)], wa, 48); spin((0, 0, .3), [(.5, 0), (.28, .3), (.28, 1.5), (1.3, 1.95), (1.35, 2.05), (1.2, 2.02), (0, 1.8)], m, 40); spin((0, 0, 0), [(1.18, 2.28), (0, 2.28)], wa, 40); spin((0, 0, 2.2), [(.2, 0), (.14, .2), (.14, .8), (.6, 1.05), (.62, 1.1), (0, 1.0)], m, 32); ball("fg", (0, 0, 3.42), .22, m_bronze5("#efb648", .18, .5), 18)
def kerb5(z):   # two old stone steps round the square, made of single blocks
    rg = rgf(77); m = m_ash("rock_face_03", .5, "#f4e6c8", 1.6, .6, name="kerb")
    for lv, (r0, r1, zt) in enumerate(((-.10, .42, z + .015), (.30, .86, z - .17), (.76, 1.30, z - .35))):
        n = 104 + lv * 3; V, F = [], []
        for i in range(n):
            a, b = (i + .02) * TAU / n, (i + .98) * TAU / n; d = rg.uniform(-.014, .014); e = rg.uniform(-.02, .02); k = len(V)
            for zz in (zt - .32, zt + d):
                for r, q in ((r0, a), (r1 + e, a), (r1 + e, b), (r0, b)): V.append((AG[0] + (24.6 + r) * math.cos(q), AG[1] + (16.6 + r) * math.sin(q), zz))
            F += [(k + 4, k + 5, k + 6, k + 7), (k + 1, k + 2, k + 6, k + 5), (k, k + 1, k + 5, k + 4), (k + 2, k + 3, k + 7, k + 6)]
        o = mesh("kerb", V, F=F, mat=m, smooth=False); q = o.modifiers.new("b", "BEVEL"); q.width = .022; q.segments = 2
def square(stalls=True):
    z = 2.2 + .6 + .03; P = []; n = 72
    for r in (0, .5, 1.): P += [(AG[0] + 24.6 * r * math.cos(a), AG[1] + 16.6 * r * math.sin(a), z) for a in np.arange(n) * TAU / n]
    mesh("square5", P, F=[(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(2) for i in range(n)], mat=m_mosaic(), smooth=False); kerb5(z); copy(shape("fountain", fountain), (15.5, AG[1] + 7.5, z), 0, .9, "fountain")
    if stalls:
        for i in range(16):
            a = -.25 + i * TAU / 16
            if abs(math.cos(a)) < .30: continue
            copy(shape(f"stall{i % 5}", lambda i=i: stall(i % 5)), (AG[0] + 22.6 * math.cos(a), AG[1] + 14.8 * math.sin(a), z), math.degrees(a) - 90, 1.1, "stall")
    for x, y in ((-10, 13.5), (10, 13.5), (-19, 9), (-12.5, -13), (12.5, -13)): copy(tree("round" if abs(x) > 11 else "olive", int(abs(x)) % 3), (AG[0] + x, AG[1] + y, z - .1), x * 9, .8, "sqtree")
def cityplants(seed=5):   # cypresses, small trees and bushes between the houses
    rg = rgf(seed); L = lots(); C_ = np.array([(a[0], a[1]) for a in L]); n = 0
    for _ in range(2600):
        a, r = rg.uniform(0, TAU), 84 * math.sqrt(rg.random()); x, y = r * math.cos(a), r * math.sin(a)
        if np.min(np.hypot(C_[:, 0] - x, C_[:, 1] - y)) < 5.7 or ((x - AG[0]) / 26.5) ** 2 + ((y - AG[1]) / 18.5) ** 2 < 1 or math.hypot(x - TOWER[0], y - TOWER[1]) < 8 or ((x + 2) / 27) ** 2 + ((y - 26) / 19) ** 2 < 1 or (abs(x) < 9 and y < 10): continue
        k = rg.choice(["cypress", "bush", "olive", "bush", "round"]); copy(tree(k, n % 3), (x, y, float(gz5(x, y))), rg.uniform(0, 360), {"cypress": .72, "bush": 1.3, "olive": .8, "round": .62}[k] * rg.uniform(.8, 1.15), "ctree"); n += 1
        if n > 150: break
def city(t=0., shut=-1., gate_=0., stalls=True): houses(shut); citywall(t); gate(gate_, t); palace(); square(stalls); cityplants()
