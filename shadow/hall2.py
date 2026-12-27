"""What fills the great hall: power towers with copper rings, control desks with live screens and chairs that were left in a hurry, lit rooms behind the windows of the gallery,
a round bridge under the dome with cables, and lines of light in the floor. All made here."""
from stage import *
import halls
R = 20.; POWER = []
def power(k):   # how bright the screens are
    for v in list(POWER):
        try: v.outputs[0].default_value = k
        except ReferenceError: POWER.remove(v)
def scr(k):   # k: any number, eight different ones. One of the screens with moving lines (drawn by dark4)
    import dark4; k %= 8
    def f():
        n = N("hscr"); im = dark4.scr_im(k); u = n("TexCoord").outputs["UV"]; v = n("Value"); v.outputs[0].default_value = 1.25; POWER.append(v); return n.end(n("Emission", Color=n("TexImage", {"image": im}, Vector=u).outputs[0], Strength=v.outputs[0]))
    return once(("hscr", k), f)
def ring_(z, r, w, m, seg=48): spin((0, 0, z), [(r - w, -w), (r, -w * 1.1), (r + w, -w * .6), (r + w * 1.1, 0), (r + w, w * .6), (r, w * 1.1), (r - w, w)], m, seg)
def plate(P, x0, x1, mat):   # a flat shape (y, z) that is as thick as x0 .. x1
    n = len(P); F = [(0, i, i + 1) for i in range(1, n - 1)] + [(n, n + i + 1, n + i) for i in range(1, n - 1)] + [f for i in range(n) for f in ((i, i + n, (i + 1) % n + n), (i, (i + 1) % n + n, (i + 1) % n))]; o = mesh("plate", [(x, y, z) for x in (x0, x1) for y, z in P], F=F, mat=mat, smooth=False); return o
def tower():   # a power tower, 8.6 high. Its front looks to -y
    wt = m_white("#b4bdc9"); gy = m_white("#6f7a89", .36); dk = m_metal("#39424f", .34); cu = m_metal("#c07a45", .24); li = m_glow("#7fd0ff", 3.2); am = m_glow("#ffb155", 5.); yl = plain_("#e3a51d", .45); bk = plain_("#15181e", .5)
    box_((-1.25, -1.05, 0), (1.25, 1.05, .34), dk, .06); box_((-1.05, -.9, .34), (1.05, .9, 1.25), gy, .08); [box_((-1.24 + i * .31, -1.066, .06), (-1.24 + i * .31 + .155, -1.04, .28), yl, 0) for i in range(8)]
    box_((-.55, -.95, .52), (.55, -.88, 1.08), bk, .02); [box_((-.45 + i * .19, -.96, .58), (-.45 + i * .19 + .12, -.945, .64 + .08 * ((i * 5) % 5)), am if i % 3 == 0 else li, 0) for i in range(5)]
    cyl((0, 0, 1.2), (0, 0, 7.2), .30, li, seg=32); spin((0, 0, 1.25), [(.95, 0), (.95, .12), (.70, .30), (.52, .34), (.52, .0)], dk, 48)
    for i in range(9): z = 1.95 + i * .56; ring_(z, .56, .13, cu); (i < 8) and ring_(z + .28, .44, .05, dk, 32)
    for a in (35, 145, 215, 325):   # four white ribs hold the rings
        b = math.radians(a); x, y = .84 * math.cos(b), .84 * math.sin(b); cyl((x, y, 1.2), (x, y, 7.1), .085, wt, seg=14); [cyl((x * .8, y * .8, z), (x * 1.06, y * 1.06, z), .06, dk, seg=8) for z in np.arange(1.95, 6.6, 1.12)]
    for s in (-1, 1): plate([(-.55, 1.2), (.75, 1.2), (.62, 6.6), (-.05, 7.0), (-.40, 5.6)], *sorted((s * .98, s * 1.14)), wt); box_((s * 1.15 - .012, -.30, 1.7), (s * 1.15 + .012, -.22, 5.4), li, 0)
    spin((0, 0, 7.0), [(0, 0), (.62, 0), (1.05, .30), (1.05, .62), (.80, .86), (.42, .95), (.30, 1.6), (0, 1.6)], dk, 56); spin((0, 0, 7.36), [(1.06, 0), (1.09, .07), (1.06, .14)], li, 56); [cyl((x, -.86, 7.78), (x, -.86, 7.98), .07, am, seg=12) for x in (-.3, .3)]
    for i, (x, r, m) in enumerate(((-.62, .13, wt), (-.28, .09, cu), (.10, .13, wt), (.46, .07, dk))): cyl((x, .8, .7), (x, 3.6, .7), r, m, seg=16); cyl((x, 3.6, .7), (x, 3.6, 4.6), r, m, seg=16)
    for x in (-.7, .7): rope((x, .2, 7.7), (x * 2.2, 2.6, 10.4), 1.3, .075, dk)
def rope(a, b, sag, r, m, n=12):   # a cable that hangs
    a, b = Vector(a), Vector(b); P = [a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u))) for u in np.linspace(0, 1, n + 1)]; [cyl(p, q, r, m, seg=8) for p, q in zip(P, P[1:])]
def chair(m, dk): spin((0, 0, .46), [(0, 0), (.25, 0), (.27, .04), (.24, .09), (0, .10)], m, 20); cyl((0, 0, .08), (0, 0, .46), .035, dk, seg=8); [cyl((0, 0, .10), (.28 * math.cos(a), .28 * math.sin(a), .04), .025, dk, seg=6) for a in np.arange(0, TAU, TAU / 5)]; box_((-.22, -.30, .66), (.22, -.24, 1.18), m, .03); cyl((0, -.22, .5), (0, -.29, .8), .025, dk, seg=6)
def desk(k):   # a control desk in front of three screens. It stands at the wall (y = 0), front to -y
    wt = m_white("#aab3c0"); dk = m_metal("#39424f", .34); gy = m_white("#59636f", .4); li = m_glow("#7fd0ff", 1.8); bk = plain_("#0c1118", .2, 0., .6); w = 2.35
    box_((-w, -.10, 1.25), (w, .02, 4.45), dk, .04); [(box_((x - .76, -.15, z0), (x + .76, -.09, z0 + h), bk, .02), board((x, -.158, z0 + h / 2), 1.44, h - .08, scr(q))) for x, z0, h, q in ((-1.55, 1.42, 1.32, k), (0, 1.42, 1.32, k + 1), (1.55, 1.42, 1.32, k + 2), (-1.55, 2.90, 1.32, k + 3), (0, 2.90, 1.32, k + 4), (1.55, 2.90, 1.32, k + 5))]
    P = [(-1.45, 0), (-1.45, .72), (-1.38, .80), (-.72, .98), (-.62, 1.10), (-.50, 1.10), (-.50, 0)]; plate(P, -w, w, wt); box_((-w, -1.47, .56), (w, -1.44, .62), li, 0); box_((-w + .1, -1.40, 0), (w - .1, -.6, .08), dk, 0)
    rg = np.random.default_rng(60 + k); cols = [m_glow(c, 2.2) for c in ("#7fd0ff", "#ffb155", "#ff5a3c", "#6fffb0")]
    for i in range(44): x = -w + .15 + (i % 22) * .205; y = -1.26 + (i // 22) * .22; z = .80 + (y + 1.38) * .273 + .012; box_((x, y, z - .02), (x + .13, y + .12, z + .02), cols[int(rg.integers(4))] if rg.random() < .42 else gy, 0)
    for j, x in enumerate((-1.5, .1, 1.6)):
        me = shape_("chair", lambda: chair(m_white("#2e3743", .5), dk)); o = copy(me, (x + rg.uniform(-.2, .2), -2.15 - .5 * rg.random(), 0), rg.uniform(-60, 60), name="chair")
        if (j + k) % 3 == 0: o.matrix_world = Matrix.Translation((x, -2.7, .26)) @ Matrix.Rotation(rg.uniform(0, 6), 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
    for j in range(5): board((rg.uniform(-2.2, 2.2), rg.uniform(-3.4, -1.7), .012 + j * .002), .21, .30, plain_("#dfe4ea", .7), (math.cos(j * 1.9), math.sin(j * 1.9), 0), (-math.sin(j * 1.9), math.cos(j * 1.9), 0))
def shape_(n, f): return halls.shape(n, f)
def room(k):   # a lit room behind the gallery window: 3 metres deep, seen from below
    w = 2.0; z0, z1 = 5.0, 7.7; wl = m_white(("#6d7f95", "#8d7a62", "#54687c")[k % 3], .6); dk = m_metal("#2c3440", .4); y1 = 3.2; lt = m_glow(("#bfe0ff", "#ffd9a0", "#8fd0ff")[k % 3], (3.4, 3.4, 1.6)[k % 3])
    box_((-w - .3, y1, z0 - .2), (w + .3, y1 + .1, z1 + .3), wl, 0); box_((-w - .3, .4, z0 - .3), (w + .3, y1, z0 - .2), dk, 0); box_((-w - .3, .4, z1 + .2), (w + .3, y1, z1 + .3), wl, 0); [box_((s * (w + .2), .4, z0 - .2), (s * (w + .3), y1, z1 + .3), wl, 0) for s in (-1, 1)]; [box_((-w + .3, y, z1 + .12), (w - .3, y + .16, z1 + .19), lt, 0) for y in (.9, 2.1)]
    if k % 3 == 0: [(box_((x - .60, y1 - .10, z), (x + .60, y1 - .03, z + .85), dk, .02), board((x, y1 - .11, z + .425), 1.12, .77, scr(k + i))) for i, (x, z) in enumerate([(x, z) for z in (5.75, 6.72) for x in (-1.3, 0, 1.3)])]
    if k % 3 == 1: [box_((x - .28, y1 - .7, z0), (x + .28, y1 - .05, 7.35), dk, .03) for x in np.linspace(-1.7, 1.7, 6)]; [box_((x - .2, y1 - .715, z), (x + .2, y1 - .70, z + .03), m_glow(("#7fd0ff", "#ffb155", "#6fffb0")[int(i + z * 7) % 3], 3.), 0) for i, x in enumerate(np.linspace(-1.7, 1.7, 6)) for z in np.arange(5.5, 7.2, .17)]
    if k % 3 == 2: [cyl((x, 2.2, z0), (x, 2.2, 7.5), .36, m_glow("#4fe0d0", 1.1), seg=24) for x in (-1.2, 0, 1.2)]; [spin((x, 2.2, z), [(.38, 0), (.46, .02), (.46, .2), (.38, .22)], dk, 24) for x in (-1.2, 0, 1.2) for z in (5.0, 6.2, 7.4)]
    [cyl((x, 1.0, z0), (x, 1.0, 6.05 + .1 * (i % 2)), .24, dk, .20, 14) for i, x in enumerate((-1.1, .7))] if k % 2 else None
def bridge():   # a round bridge under the dome with lamps and a crane arm
    dk = m_metal("#4a5464", .34); wt = m_white("#9aa4b2"); li = m_glow("#9fd0ff", 2.0); yl = plain_("#d99a1c", .4, 0., .3); n = 24
    for r, z in ((11.6, 11.2), (13.2, 11.2), (11.6, 12.1), (13.2, 12.1)): spin((0, 0, z), [(r - .07, -.07), (r + .07, -.07), (r + .07, .07), (r - .07, .07), (r - .07, -.07)], dk, 96)
    spin((0, 0, 11.24), [(11.7, 0), (13.1, 0), (13.1, .05), (11.7, .05), (11.7, 0)], m_metal("#39424f", .45), 96); spin((0, 0, 11.10), [(12.3, 0), (12.5, 0), (12.5, .04), (12.3, .04), (12.3, 0)], li, 96)
    for i in range(n * 2):
        a, b = TAU * i / (n * 2), TAU * (i + 1) / (n * 2); p = lambda r, z, a: (r * math.sin(a), r * math.cos(a), z); [cyl(p(r, 11.2, a), p(r, 12.1, b if i % 2 else a), .035, dk, seg=6) for r in (11.6, 13.2)]; [cyl(p(r, 11.2, a), p(r, 12.1, a), .03, dk, seg=6) for r in (11.6, 13.2)]
    for i in range(8): a = TAU * (i + .5) / 8; q = lambda r, z: (r * math.sin(a), r * math.cos(a), z); cyl(q(12.4, 12.1), q(13.6, 14.6), .07, dk, seg=8); cyl(q(12.4, 11.1), q(12.1, 10.5), .10, dk, seg=8); spin(q(12.1, 10.0), [(.42, 0), (.44, .06), (.26, .40), (.12, .5), (0, .5)], wt, 24)
def lines():   # light in the floor: eight channels from the middle to the towers, and rings
    dk = m_metal("#2e3743", .4); li = m_glow("#7fd0ff", 1.5); yl = plain_("#d99a1c", .5); bk = plain_("#1a1f27", .5)
    for i in (2, 4, 8, 10, 14, 16, 20, 22):
        a = TAU * i / 24; M = Matrix.Rotation(-a, 4, "Z")
        for o in (box_((-.26, 3.0, .001), (.26, 14.6, .010), dk, 0), box_((-.022, 3.0, .008), (.022, 14.6, .016), li, 0)): o.matrix_world = M @ o.matrix_world
    spin((0, 0, 0), [(3.0, .002), (3.0, .012), (3.22, .012), (3.22, .002)], dk, 128); spin((0, 0, 0), [(14.2, .002), (14.2, .010), (14.55, .010), (14.55, .002)], bk, 160)
    for i in range(72): a = TAU * i / 72; b = a + TAU / 150; c = a + .012; mesh("h", [(r * math.sin(x), r * math.cos(x), .013) for r, x in ((14.22, a), (14.22, b), (14.53, b + .012), (14.53, c))], F=[(3, 2, 1, 0)], mat=yl, smooth=False)
def fill():
    kb = halls.kitbash; at = lambda i, r: ((r * math.sin(TAU * i / 24), r * math.cos(TAU * i / 24), 0), -360 * i / 24)
    tw = kb(tower, "ptower"); [copy(tw, *at(i, 16.3), name="tower") for i in (2, 4, 8, 10, 14, 16, 20, 22)]
    for j, i in enumerate((0, 6, 12, 18)): copy(shape_(f"desk{j}", (lambda q: lambda: desk(q))(j)), *at(i, R - .10), name="desk"); [copy(shape_(f"desk{(j + 2) % 4}", (lambda q: lambda: desk(q))((j + 2) % 4)), *at(i + s, R - .10), name="desk") for s in (-1, 1)]
    for i in range(24): copy(shape_(f"room{(i * 5) % 6}", (lambda q: lambda: room(q))((i * 5) % 6)), *at(i, R), name="room")
    copy(kb(bridge, "bridge5"), (0, 0, 0), 0, name="bridge"); copy(kb(lines, "lines5"), (0, 0, 0), 0, name="lines")
    for q in list(bpy.data.materials):   # small lamps are only looked at, they do not have to be searched for as light
        if q.name.split(".")[0] in ("glow", "hscr"): q.cycles.emission_sampling = "NONE"
