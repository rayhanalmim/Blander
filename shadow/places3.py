"""Every place of film 3: how it is made once (make) and what changes in every picture (move)."""
from stage import *; import halls
def hall_move(p, t, d, C, hd):
    halls.halllight(p, t); halls.guards(p, t); halls.falling(p, t); p.get("break") and halls.lampsparks(p, t); p.get("sirens") and halls.sirens(t, (-9, 9), 30., 9.)
    if hd is not None and d["head"] and not p.get("nokey"): beauty_(C, hd, p)
def beauty_(C, hd, p, key=(.86, .92, 1.), rim=(.55, .75, 1.), W=.55):   # soft film light on the face, from the side of the camera
    rt = Vector(C.col[0][:3]); up = Vector((0, 0, 1)); fw = -Vector(C.col[2][:3]); k = p.get("key", 1.); dist = (hd - C.translation).length; s = p.get("ks", -1); area("key", hd + rt * 1.5 * s + up * .9 - fw * 1.8, hd, 1.1, p.get("keyc", key), 60 * W * k); area("rimk", hd - rt * 1.2 * s + up * .8 + fw * 1.5, hd, .7, p.get("rimc", rim), 110 * W * k)
def seaface(col=("#04121c", "#0d3a44"), k=1.): return m_sea(*col, k)
def ocean(size=400., n=220, amp=.35, z=0., t=0., mat=None, hole=None, flip=False, fine=1.):   # real waves: many sines that run in all directions
    x = np.linspace(-1, 1, n); x = np.sign(x) * np.abs(x) ** 1.7 * size; X, Y = np.meshgrid(x, x); Z = np.zeros_like(X); rg = np.random.default_rng(4)
    for i in range(26): L = 26. / fine * .82 ** i; a = rg.uniform(-.9, .9) + .6; k = TAU / L; w = math.sqrt(9.8 * k); ph = rg.uniform(0, 6); q = k * (X * math.cos(a) + Y * math.sin(a)) + w * t * .8 + ph; Z += amp * (L / 26. * fine) ** .92 * np.sin(q + .5 * np.sin(q)) * np.clip(1.6 - np.hypot(X, Y) / (L * 22), 0, 1)
    if hole: Z += hole(X, Y)
    P = np.stack([X, Y, (-Z if flip else Z) + z], -1).reshape(-1, 3); i0 = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); F = np.stack([i0, i0 + 1, i0 + n + 1, i0 + n], 1); F = F[:, ::-1] if flip else F; return mesh("ocean", P, F=F, mat=mat or seaface(), smooth=True)
def memsea(d):   # what he remembers: a small boat and a black triangle that opens in the sea
    world("belfast_sunset_puresky", rot=2.4, light=.55, show=.75, sat=.7, tint=(.62, .72, 1, 1)); sun((-.3, .8, -.22), 2.2, (1, .72, .48), 1.)
def memsea_move(p, t, d, C, hd):
    k = p.get("open", 0.); c = np.array((0., 34.)); R_ = 17.
    def hole(X, Y):   # the water falls away inside the triangle
        x, y = X - c[0], Y - c[1]; dd = np.full(X.shape, -1e9)
        for a in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 + 2 * TAU / 3): dd = np.maximum(dd, -(x * math.cos(a) + y * math.sin(a)))
        r = R_ * .5 * k + .01; u = dd - r; return np.where(u < 0, np.maximum(-26. * k, u * 3.2 * k), 1.1 * k * np.exp(-np.maximum(u, 0) * .35))
    ocean(320., 420 if W_() > 1000 else 300, .45, 0., t, seaface(("#03141f", "#0b3a47")), hole if k > .01 else None)
    if k > .05:   # the three black points
        m = once("horn", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.004, .004, .008, 1), Roughness=.22, Coat_Weight=.5, Normal=n("Bump", Strength=.5, Distance=.3, Height=n("TexNoise", Vector=n.pos(), Scale=.7, Detail=9.).outputs[0]).outputs[0])))(N("horn")))
        P, F = tricrown(20., R_ * .92, .16, 384, .12, .16); o = mesh("crown", P, F=F, mat=m, smooth=True, sharp=50); o.location = (c[0], c[1], -19.5 + 14.5 * k); o.rotation_euler = (0, 0, math.pi / 3)
        cards("deep", blob(1.8), [(Vector((c[0], c[1], -3)), Vector((R_ * .8, 0, 0)), Vector((0, R_ * .8, 0)), (.10, .02, .16))], .8 * k)
    boat(t, d)
def W_(): return bpy.context.scene.render.resolution_x
def boat_():
    wd_ = pbr("weathered_brown_planks", .8, "#b98a5c", .9, 1.1, (.4, .8), .5, .006); dk = pbr("weathered_brown_planks", .8, "#6a4630", .9, .9, (.4, .8), .5, .006); n, m = 40, 9; P = []; F = []
    for i in range(n + 1):
        u = i / n * 2 - 1; w = .72 * max(0., 1 - abs(u) ** 2.6) ** .62 + .02; hh = .52 + .22 * abs(u) ** 2.2
        for j in range(m): a = (j / (m - 1) - .5) * math.pi; P.append((w * math.sin(a), u * 1.9, hh - hh * math.cos(a) ** .6 if abs(a) < math.pi / 2 - .01 else hh))
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(m - 1)]; o = mesh("hull", P, F=F, mat=wd_, smooth=True); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .045
    for s in (0, m - 1): pts = [P[i * m + s] for i in range(n + 1)]; [cyl(a, b, .035, dk, seg=8) for a, b in zip(pts[::2], pts[2::2])]
    for y in (-.75, .15, 1.0): box_((-.58, y - .13, .34), (.58, y + .13, .385), dk, .01)
    cyl((-.9, -.9, .62), (-.35, 1.2, .40), .022, dk, seg=8); cyl((.9, -.9, .62), (.35, 1.2, .40), .022, dk, seg=8)
def boat(t, d, at=(0, 0, 0)):   # a small old wooden boat, he sits in it
    me = halls.shape("boat", boat_)
    o = copy(me, at); o.matrix_world = Matrix.Translation(Vector(at) + Vector((0, 0, -.16 + .06 * math.sin(t * 1.3)))) @ Matrix.Rotation(.05 * math.sin(t * 1.1), 4, "Y") @ Matrix.Rotation(.04 * math.sin(t * .9 + 1), 4, "X"); return o
PLACES = {"hall": dict(make=lambda d: halls.hall(), move=hall_move, ev=.1)}
PLACES["memsea"] = dict(make=memsea, move=memsea_move, look="High Contrast", ev=.2)

def light0(col=(.62, .74, 1), k=.04): w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; n = N("", w); n.end(n("Background", Color=(*col, 1), Strength=k)); return n
def gate_move(p, t, d, C, hd):
    light0((.35, .45, .8), .10); halls.falling(p, t); halls.sirens(t, (-14, -9, -4, 2, 7), 7.8, 1.5); [area("top", (0, y, 5.2), (0, y, 0), 2.2, (.62, .80, 1.), 190) for y in (-13.5, -7, 0, 7)]
    if hd is not None: beauty_(C, hd, p, W=.62, key=(1., .84, .72), rim=(1., .30, .18))
PLACES["gate"] = dict(make=lambda d: (halls.corridor(-6, 5, 7.8, 5.4), halls.roundend(19.5)), move=gate_move, ev=.1)
import deep
PLACES["seahall"] = dict(make=deep.seahall, move=deep.seahall_move, look="High Contrast", ev=.25)
def corr_move(p, t, d, C, hd):
    light0((.35, .45, .8), .07); halls.lampover(0, 3.3, p.get("lamp", 1.)); halls.sirens(t, (-18, -10, 11, 19), 5.4, 1.1); [area("top", (0, y, 4.1), (0, y, 0), 1.6, (.55, .76, 1.), 45) for y in (-17, -11.5, 11.5, 17)]
    import dark4; dark4.sunny(p, t)
    if hd is not None: beauty_(C, hd, p, W=.36)
PLACES["corridor"] = dict(make=lambda d: (halls.corridor(-6, 6, doors=((-1, -14), (1, 10)), milk=True), halls.roundend(24, 1.9)), move=corr_move, ev=.15)
import oldcity
PLACES["throne"] = dict(make=oldcity.make, move=oldcity.throne_move, look="High Contrast", ev=.0)
import lantern
PLACES["lstreet"] = dict(make=lantern.street_make, move=lantern.street_move, look="High Contrast", ev=.25)
PLACES["lcity"] = dict(make=lantern.city_make, move=lantern.city_move, look="High Contrast", ev=.25)
import desert
PLACES["desert"] = dict(make=desert.make, move=desert.move, look="High Contrast", ev=.1)
import dark4
PLACES["darkroom"] = dict(make=dark4.darkroom_make, move=dark4.darkroom_move, look="High Contrast", ev=.35)
PLACES["noonroom"] = dict(make=lambda d: halls.corridor(-4, 4, doors=((-1, 3.5),)), move=dark4.noonroom_move, look="High Contrast", ev=.1)
PLACES["comms"] = dict(make=dark4.comms_make, move=dark4.comms_move, look="High Contrast", ev=.2)
PLACES["holes"] = dict(make=dark4.holes_make, move=dark4.holes_move, look="High Contrast", ev=0.)
PLACES["crowns"] = dict(make=dark4.crowns_make, move=dark4.crowns_move, look="High Contrast", ev=.2)
PLACES["last"] = dict(make=dark4.last_make, move=dark4.last_move, ev=.1)
PLACES["vegaroom"] = dict(make=dark4.vega_make, move=dark4.vega_move, look="High Contrast", ev=.3)
import sea3
PLACES["triangle"] = dict(make=sea3.tri_make, move=sea3.tri_move, look="High Contrast", ev=.1)
PLACES["coast"] = dict(make=sea3.coast_make, move=sea3.coast_move, look="High Contrast", ev=.1)
PLACES["space"] = dict(make=sea3.space_make, move=sea3.space_move, look="High Contrast", ev=.1)
PLACES["clouds"] = dict(make=sea3.clouds_make, move=sea3.clouds_move, look="High Contrast", ev=.2)
