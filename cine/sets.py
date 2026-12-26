# The places of the film, in real materials.
from bl import *
def m_lava(scale=1., heat=1., k=3.4, tex=.35, wid=1., deep=.05, base=.5):   # dark volcanic rock, glowing inside the cracks
    def f():
        n = N("lava"); co = n.obj(); wob = n("TexNoise", Vector=co, Scale=2.2 * scale, Detail=5., Roughness=.6); v = n("VectorMath", {"operation": "ADD"}, i0=co, i1=n.scale(n("VectorMath", {"operation": "SUBTRACT"}, i0=wob.outputs[1], i1=(.5, .5, .5)).outputs[0], .34 / scale)).outputs[0]
        e1 = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=v, Scale=1.15 * scale).outputs[0]; e2 = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=v, Scale=3.6 * scale).outputs[0]; hot = n.rng(n("TexNoise", Vector=co, Scale=.7 * scale, Detail=2.), .36, .62); fine = n.rng(n("TexNoise", Vector=co, Scale=1.3 * scale, Detail=2.), .48, .66)
        w = n.math("MULTIPLY", n.math("ADD", .030 * wid, n.math("MULTIPLY", hot, .050 * wid)), 1.); a = n.math("SUBTRACT", 1., n.math("DIVIDE", e1, w), clamp=True); b = n.math("MULTIPLY", n.math("SUBTRACT", 1., n.math("DIVIDE", e2, .030 * wid), clamp=True), fine); g = n.math("MAXIMUM", a, n.math("MULTIPLY", b, .75)); g = n.math("MULTIPLY", g, n.math("ADD", .70, n.math("MULTIPLY", n("TexNoise", Vector=co, Scale=9. * scale, Detail=4.), .6)), clamp=True)
        halo = n.math("POWER", n.math("SUBTRACT", 1., n.math("DIVIDE", e1, .26 if scale > .3 else .12), clamp=True), 2.6); col = n.ramp(g, [(0, (.4, .010, .0)), (.25, (1, .045, .002)), (.55, (1, .15, .010)), (.85, (1, .34, .035)), (1, (1, .58, .14))]); em = n.math("MULTIPLY", n.math("POWER", g, 1.5), k * heat)
        d = n.tex(ph("dark_rock_02"), co, tex * scale); h = n.tex(ph("dark_rock_02", "Displacement"), co, tex * scale, True); r = n.tex(ph("dark_rock_02", "Rough"), co, tex * scale, True); c = n.mix(1., d, (1.9 * base, 1.55 * base, 1.65 * base, 1), "MULTIPLY"); c = n.mix(n.math("MULTIPLY", halo, .8), c, (.10, .018, .010, 1))
        cut = n.rng(e1, 0, .15); hh = n.math("ADD", n.math("MULTIPLY", h, .8), n.math("MULTIPLY", cut, .9)); hh = n.math("ADD", hh, n.math("MULTIPLY", n.rng(e2, 0, .10), .25)); bmp = n("Bump", Strength=.9, Distance=.05 / scale, Height=hh)
        if scale < .3:   # the giant rock: a second, small layer for the camera that comes close
            d2 = n.tex(ph("dark_rock_02"), co, .16); h2 = n.tex(ph("dark_rock_02", "Displacement"), co, .16, True); c = n.mix(.6, c, n.mix(1., d2, (2.6 * base, 2.1 * base, 2.2 * base, 1), "MULTIPLY")); c = n.mix(n.math("MULTIPLY", halo, .8), c, (.10, .018, .010, 1)); bmp = n("Bump", Strength=1., Distance=.5, Height=n.math("ADD", h2, n.math("MULTIPLY", n("TexNoise", Vector=co, Scale=.9, Detail=8., Roughness=.65), .5)), Normal=bmp); e3 = n("TexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=n("VectorMath", {"operation": "ADD"}, i0=co, i1=n.scale(wob.outputs[1], 5.)).outputs[0], Scale=.34).outputs[0]; em = n.math("ADD", em, n.math("MULTIPLY", n.math("MULTIPLY", n.math("SUBTRACT", 1., n.math("DIVIDE", e3, .020), clamp=True), n.rng(n("TexNoise", Vector=co, Scale=.11, Detail=3.), .50, .62)), k * heat * .5)); col = n.mix(n.math("GREATER_THAN", g, .02), (1, .13, .008, 1), col)
        sh = n("AddShader", i0=n("BsdfPrincipled", Base_Color=c, Roughness=n.math("MULTIPLY", r, .85), Normal=bmp), i1=n("Emission", Color=n.mix(n.math("MULTIPLY", halo, .5), col, (1, .06, .005, 1)), Strength=n.math("ADD", em, n.math("MULTIPLY", halo, (.28 if scale > .3 else .16) * heat)))); m = n.end(sh, disp=n("Displacement", Height=hh, Midlevel=1.75, Scale=deep / scale) if deep else None); m.displacement_method = "BOTH"; return m
    return once(f"lava{scale}{heat}{k}{wid}", f)
TIMES = []   # clocks inside the paints: fire that streams up, waves that roll
def clock(n): v = n("Value"); TIMES.append(v); return v.outputs[0]
def drift(n, p, x, y, z): c = clock(n); return n("VectorMath", {"operation": "ADD"}, i0=p, i1=n("CombineXYZ", X=n.math("MULTIPLY", c, x), Y=n.math("MULTIPLY", c, y), Z=n.math("MULTIPLY", c, z)).outputs[0]).outputs[0]
def m_sea(deep="#0d3f63", shal="#1f8fa0", k=1.):
    def f():
        n = N("sea"); p = drift(n, n.pos(), .5, .9, .22); a = n("TexNoise", Vector=n.scale(p, (.05, .11, 1)), Scale=1. * k, Detail=8., Roughness=.62); b = n("TexNoise", Vector=n.scale(p, (.4, .8, 1)), Scale=1. * k, Detail=6., Roughness=.6); foam = n.math("MULTIPLY", n.rng(n("TexNoise", Vector=n.scale(p, (.03, .09, 1)), Scale=1.4 * k, Detail=10., Roughness=.72), .60, .68), .55)
        return n.end(n("BsdfPrincipled", Base_Color=n.mix(foam, n.mix(n.rng(a, .35, .65), lin(deep), lin(shal)), (.85, .9, .95, 1)), Roughness=n.math("ADD", .09, n.math("MULTIPLY", foam, .5)), IOR=1.33, Normal=n("Bump", Strength=.55, Distance=.5, Height=b, Normal=n("Bump", Strength=.6, Distance=2.4, Height=a))))
    return once("sea" + deep, f)
def m_hill(haze=.4, air=(.62, .55, .72), k=.05, snow=0):   # far green mountains, half lost in the air
    def f():
        n = N("hill"); p = n.pos(); z = n.xyz(n("NewGeometry").outputs["Normal"])[2]; a = n("TexNoise", Vector=p, Scale=k * 3, Detail=10., Roughness=.7); rk = n.tex(ph("dark_rock_02"), p, k * .6); gr = n.mix(n.rng(a, .35, .65), lin("#1f4a22" if not snow else "#c8d8ee"), lin("#6c8a35" if not snow else "#ffffff")); c = n.mix(n.rng(n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", a, .5), 1.2)), .25, .55), n.mix(1., rk, (3, 2.6, 2.5, 1), "MULTIPLY"), gr); s = n("BsdfPrincipled", Base_Color=c, Roughness=.9, Normal=n("Bump", Strength=1., Distance=5., Height=n("TexNoise", Vector=p, Scale=k * 5, Detail=12., Roughness=.75)))
        return n.end(n("MixShader", i0=haze, i1=s, i2=n("Emission", Color=(*air, 1), Strength=.8)))
    return once(f"hill{haze:.2f}{k}{air}{snow}", f)
def m_smoke(col=(.55, .42, .52), dens=2.2, sc=.5, edge=.55, glow=0.):   # soft smoke or cloud that fills a shape
    def f():
        n = N("smoke"); co = n.obj(); a = n("TexNoise", Vector=co, Scale=sc, Detail=7., Roughness=.62, Distortion=.4); return n.end(vol=n("VolumePrincipled", Color=(*col, 1), Density=n.math("MULTIPLY", n.rng(a, edge - .10, edge + .10), dens), Anisotropy=.35, Emission_Strength=glow, Emission_Color=(1, .25, .06, 1)))
    return once(f"smoke{col}{dens}{sc}{edge}{glow}", f)
def m_fire(t=0., k=9., h=(-1.5, 3.5)):   # flames: noise that streams up, hot in the middle
    def f():
        n = N("fire"); co = n.obj(); p = n("VectorMath", {"operation": "ADD"}, i0=n.scale(co, (1, 1, .33)), i1=(0, 0, -t * 1.6)).outputs[0]; a = n("TexNoise", Vector=p, Scale=1.5, Detail=6., Roughness=.60, Distortion=1.3); q = n.xyz(n("TexCoord").outputs["Generated"]); r = n.math("SQRT", n.math("ADD", n.math("POWER", n.math("MULTIPLY", n.math("SUBTRACT", q[0], .5), 2.), 2.), n.math("POWER", n.math("MULTIPLY", n.math("SUBTRACT", q[1], .5), 2.), 2.))); f_ = n.math("SUBTRACT", n.math("ADD", a, .28), n.math("ADD", n.math("MULTIPLY", r, .30), n.math("MULTIPLY", q[2], .24))); d = n.rng(f_, .46, .74)
        return n.end(vol=n("Emission", Color=n.ramp(d, [(0, (1, .03, .0)), (.4, (1, .12, .006)), (.75, (1, .34, .04)), (1, (1, .70, .25))]), Strength=n.math("MULTIPLY", n.math("POWER", d, 1.6), k)))
    return once(f"fire{t}{k}", f)
def box(name, a, b, mat, M=None): x0, y0, z0 = a; x1, y1, z1 = b; return mesh(name, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat=mat, M=M, smooth=False)
def sparks(n, a, b, size=.003, seed=1, k=9, t=0):
    r = np.random.default_rng(seed); ic = np.array([(0, 0, 1), (.9, 0, -.3), (-.45, .78, -.3), (-.45, -.78, -.3)]); F = np.array([(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)]); P = np.array(a) + r.random((n, 3)) * (np.array(b) - np.array(a)); s = size * (.4 + 1.6 * r.random(n) ** 3); st = 1 + 5 * r.random(n) ** 2; V_ = (P[:, None] + ic[None] * np.stack([s, s, s * st], 1)[:, None]).reshape(-1, 3); T = (F[None] + 4 * np.arange(n)[:, None, None]).reshape(-1, 3); o = mesh("sparks", V_, tri=T, mat=m_glow("#ff5a10", k)); o.visible_diffuse = o.visible_glossy = False; return o
def toy(o):   # paint for a simple film object
    m = o["mat"]; c = m["c"]
    if m["k"] == "flat": return m_glow(c, 6.)
    p = m["pat"]
    if p == 3 or (p == 8 and brown(c)): return m_wood(c)
    if c in ("#c98a4b", "#7a4630", "#b9763f"): return m_wood(c)
    if c == "#3a3550": return m_steel("#3c3a45")
    return m_paint(c)
def rockset(fm, d, t, air=(.30, .22, .42)):
    for o in d["obj"]:
        m = o["mat"]
        if o.get("act") or m["k"] == "other": continue
        P, I = fm.shape(o); M = UP @ mat4(o["m"]); n = len(P)
        if m["k"] == "sea": mesh("sea", [(-3000, -3000, -30), (3000, -3000, -30), (3000, 3000, -30), (-3000, 3000, -30)], [(0, 1, 2, 3)], mat=m_sea()); continue
        if m["k"] == "rock":
            P, T = weld(P, I, 1e-4); big = n > 5000; ob = mesh("rock", P, tri=T, mat=m_lava(1.05 if big else 1.6, 1. if big else .6), M=M)
            if not big: ob.data.materials[0] = m_lava(1.6, .45, wid=.6, deep=.12); q = ob.modifiers.new("s", "SUBSURF"); q.render_levels = q.levels = 2
            continue
        if m["k"] == "flat" and n > 5000: continue                       # drawn flames
        if m["k"] == "toon" and m["haze"] > 0: P, T = weld(P, I, 1e-4); mesh("hill", P, tri=T, mat=m_hill(.25 + m["haze"] * .5, air), M=M); continue
        if n > 9000 and m["k"] == "toon": continue                       # drawn clouds
        P, T = weld(P, I, 1e-4); ob = mesh("s", P, tri=T, mat=toy(o), M=M, smooth=False)
        if m["k"] == "toon" and M.translation.length < 6: b = ob.modifiers.new("b", "BEVEL"); b.width = .006; b.segments = 2; b.limit_method = "ANGLE"

def flames(where, t, k=9.):
    for a, b in where: box("flame", a, b, m_fire(t, k))

# ---------- painted surfaces of the film -> real ones. The numbers are the "pat" numbers of toon/kit.js
def tint(n, tex, U, k, col, lo=.35, hi=1.35, keep=.12, res="2k"):   # a photo surface in the colour of the film
    d = n.tex(ph(tex, res=res), U, k, False, 0); g = n("RGBToBW", i0=d); m = float(np.mean((np.asarray(Image.open(ph(tex, res=res)).resize((64, 64)), np.float32) / 255) ** 2.2)); c = n.mix(1., n.ramp(n.math("DIVIDE", g, m * 2), [(0, (lo * .6,) * 3), (.5, (1, 1, 1)), (1, (hi,) * 3)]), lin(col), "MULTIPLY"); return n.mix(keep, c, d)
def UVn(n): return n("UVMap", {"uv_map": "u"}).outputs[0]
def m_plaster(col, brick="#c9694f"):
    def f():
        n = N("plaster"); U = UVn(n); p = n.pos(); z = n.xyz(p)[2]; a = tint(n, "white_rough_plaster", U, .32, col, .80, 1.08, .05); b = tint(n, "red_brick_03", U, .55, brick, .4, 1.5, .35); q = n("TexNoise", Vector=p, Scale=.55, Detail=7., Roughness=.62).outputs[0]; m = n.rng(q, .668, .680); ed = n.math("SUBTRACT", n.rng(q, .635, .668), m)
        dirt = n.math("MULTIPLY", n.math("SUBTRACT", 1., n.rng(z, 0., 1.6)), n.rng(n("TexNoise", Vector=n.scale(p, (1, 1, .25)), Scale=2.5, Detail=6.), .3, .7)); c = n.mix(m, n.mix(n.math("MULTIPLY", ed, .5), a, (.35, .30, .28, 1)), b); c = n.mix(n.math("MULTIPLY", dirt, .45), c, (.20, .15, .12, 1))
        h = n.mix(m, n.math("ADD", n.math("MULTIPLY", n.tex(ph("white_rough_plaster", "Displacement"), U, .32, True, 0), .25), 1.), n.math("MULTIPLY", n.tex(ph("red_brick_03", "Displacement"), U, .55, True, 0), .5)); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.85, Normal=n("Bump", Strength=.9, Distance=.035, Height=h)))
    return once("pl" + col, f)
def m_tile(col, tex, k, dist, rough=.7, lo=.35, hi=1.4, keep=.12, coat=0.):
    def f(): n = N(tex); U = UVn(n); return n.end(n("BsdfPrincipled", Base_Color=tint(n, tex, U, k, col, lo, hi, keep), Roughness=n.math("MULTIPLY", n.tex(ph(tex, "Rough"), U, k, True, 0), rough / .75), Coat_Weight=coat, Coat_Roughness=.25, Normal=n("Bump", Strength=1., Distance=dist, Height=n.tex(ph(tex, "Displacement"), U, k, True, 0))))
    return once(f"tile{col}{tex}{k}", f)
def m_glass(night=0.):
    def f(): n = N("glass"); U = UVn(n); room = n.mix(n.rng(n("TexNoise", Vector=n.scale(U, .8), Scale=1.), .35, .65), (.05, .08, .12, 1), (.30, .24, .18, 1)); return n.end(n("BsdfPrincipled", Base_Color=room, Roughness=.04, Specular_IOR_Level=1., Coat_Weight=1., Coat_Roughness=.02, Emission_Color=(1, .62, .25, 1), Emission_Strength=night, Normal=n("Bump", Strength=.06, Distance=.02, Height=n("TexNoise", Vector=U, Scale=1.6))))
    return once(f"glass{night}", f)
def m_core(): return once("core", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin("#123812"), Roughness=.9)))(N("core")))   # the dark inside of a bush
def m_leaf(c1, c2):
    def f():
        n = N("leaf"); rn = n("NewGeometry").outputs["Random Per Island"]; c = n.mix(rn, lin(c1), lin(c2)); c = n.mix(n.math("GREATER_THAN", rn, .93), c, lin("#c9b545")); b = n("BsdfPrincipled", Base_Color=c, Roughness=.42, Specular_IOR_Level=.45); return n.end(n("MixShader", i0=.35, i1=b, i2=n("BsdfTranslucent", Color=n.mix(1., c, (1.5, 1.7, .6, 1), "MULTIPLY"))))
    return once("leaf" + c1 + c2, f)
def m_blade(c1, c2):
    def f(): n = N("blade"); hi = n("HairInfo").outputs; c = n.mix(n.math("MULTIPLY", hi["Intercept"], .9), lin(c1), n.mix(hi["Random"], lin(c2), lin("#c8d060"))); return n.end(n("MixShader", i0=.4, i1=n("BsdfPrincipled", Base_Color=c, Roughness=.5), i2=n("BsdfTranslucent", Color=c)))
    return once("blade" + c1, f)
CAMS = []   # every camera place of the shot (matrix, half angle): plants grow the same in each picture of it
def seen(P, cam, pad=1.15, far=1e9):   # which points the camera can see at some time of the shot, and how near it comes
    s = bpy.context.scene.render; asp = s.resolution_x / s.resolution_y; ok = np.zeros(len(P), bool); D = np.full(len(P), 1e9)
    for M, a in CAMS or [(cam.matrix_world, cam.data.angle)]:
        m = np.array(M.inverted()); q = P @ m[:3, :3].T + m[:3, 3]; d = -q[:, 2]; th = math.tan(a / 2) * pad; k = (d > .02) & (d < far) & (np.abs(q[:, 1]) < d * th / (1 if CAMS else asp) + .4) & (np.abs(q[:, 0]) < d * th * (asp if CAMS else 1) + .4); ok |= k; D[k] = np.minimum(D[k], d[k])
    return ok, np.where(ok, D, 1e9)
def nearest(P, cam): return np.min([np.linalg.norm(P - np.array(M.translation), axis=1) for M, _ in CAMS or [(cam.matrix_world, 0)]], axis=0)
def sample(P, T, k, rg, w=None):
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; n = np.cross(b - a, c - a); A = np.linalg.norm(n, axis=1) / 2; q = A * (w if w is not None else 1); m = int(min(k, 1e7)); 
    if q.sum() <= 0: return np.zeros((0, 3)), np.zeros((0, 3))
    i = rg.choice(len(T), m, p=q / q.sum()); u, v = rg.random(m), rg.random(m); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; return a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None], n[i] / (np.linalg.norm(n[i], axis=1)[:, None] + 1e-12)
def leaves(P, T, cam, mat, size=.085, cap=260000, seed=2):   # covers a bush or a tree with real leaves, only where the camera looks
    rg = np.random.default_rng(seed); ce = P[T].mean(1); ok, d = seen(ce, cam); T = T[ok]; d = d[ok]
    if not len(T): return
    A = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2; sz = size * np.clip(d / 9, 1, 5); w = 1 / sz ** 2; n = min(cap, int((A * w).sum() * 1.9)); C_, nn = sample(P, T, n, rg, w); dd = nearest(C_, cam); s = size * np.clip(dd / 9, 1, 5) * (.65 + .7 * rg.random(n)); C_ = C_ + nn * (rg.random(n) * .9 - .35)[:, None] * s[:, None]
    up = nn * .75 + rg.normal(0, .55, (n, 3)); up /= np.linalg.norm(up, axis=1)[:, None]; f = np.cross(up, rg.normal(size=(n, 3))) + np.array([0, 0, -.35]); f -= up * (f * up).sum(1)[:, None]; f /= np.linalg.norm(f, axis=1)[:, None] + 1e-9; x = np.cross(up, f); s = s[:, None]
    V_ = np.stack([C_ - f * s * .55, C_ + x * s * .30 + up * s * .10 - f * s * .05, C_ + f * s * .62 - up * s * .12, C_ - x * s * .30 + up * s * .10 - f * s * .05], 1).reshape(-1, 3); q = 4 * np.arange(n)[:, None]; mesh("leaves", V_, tri=np.concatenate([q + [0, 1, 2], q + [0, 2, 3]], 1).reshape(-1, 3), mat=mat, smooth=False)
def grass(P, T, cam, far=30, cap=170000, h=.10, mat=None, seed=5, road=None):
    rg = np.random.default_rng(seed); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T[n[:, 2] > .3 * np.linalg.norm(n, axis=1)]
    for _ in range(9):   # small pieces, so near and far can be told apart
        a = P[T]; L = np.linalg.norm(a - np.roll(a, -1, 1), axis=2).max(1); b = L > 1.6
        if not b.any() or len(T) > 400000: break
        ok, d = seen(a.mean(1), cam, 1.3, far + 60); keep = ok | (L > 6); t = T[b & keep]; m = np.stack([(P[t[:, i]] + P[t[:, (i + 1) % 3]]) / 2 for i in range(3)], 1).reshape(-1, 3); k = len(P) + np.arange(len(m)).reshape(-1, 3); P = np.concatenate([P, m]); T = np.concatenate([T[~b & keep], np.stack([t[:, 0], k[:, 0], k[:, 2]], 1), np.stack([k[:, 0], t[:, 1], k[:, 1]], 1), np.stack([k[:, 2], k[:, 1], t[:, 2]], 1), k])
    ok, d = seen(P[T].mean(1), cam, 1.1, far); T = T[ok]; d = d[ok]
    if not len(T): return
    C_, nn = sample(P, T, cap, rg, 1 / np.clip(d, 2, 99) ** 1.7)
    if road is not None: C_ = C_[np.array([road.ray_cast(Vector(p) + Vector((0, 0, -.05)), Vector((0, 0, 1)), .5)[0] is None for p in C_])]
    dd = nearest(C_, cam); k = len(C_); l = h * (.5 + rg.random(k)) * np.clip(dd / 14, 1, 2); cl = np.sin(C_[:, 0] * 2.1) * np.cos(C_[:, 1] * 1.7); an = rg.random(k) * 6.283; bend = np.stack([np.cos(an), np.sin(an), 0 * an], 1) * (.35 + .3 * rg.random(k))[:, None]; t = np.linspace(0, 1, 4)[None, :, None]; l = (l * (1 + .35 * cl))[:, None, None]; Q = C_[:, None] + (np.array([0, 0, 1.]) * t + bend[:, None] * t ** 2) * l; curves("grass", Q, np.clip(dd / 9, .7, 5)[:, None] * .0024 * (1 - .85 * np.linspace(0, 1, 4))[None], mat or m_blade("#1d4a14", "#5fa02c"))
def m_picture(m):   # a drawn picture or a sign
    def f():
        fn = m["png"]; n = N("pic"); t = n("TexImage", {"image": img(fn)}, Vector=UVn(n)); b = n("BsdfPrincipled", Base_Color=n.mix(1., t.outputs[0], (.86, .86, .86, 1), "MULTIPLY"), Roughness=.6, Coat_Weight=.1); return n.end(n("MixShader", i0=n.math("MULTIPLY", t.outputs[1], round(m.get("o", 1), 2)), i1=n("BsdfTransparent"), i2=b))
    return once("pic" + m["map"] + str(round(m.get("o", 1), 2)), f)
def m_blaze(size=1., k=2.6, t=0., soft=1.):   # fire on a thin skin: torn by noise that streams up, soft at the edge. Looks deep, costs little
    def f():
        n = N("blaze"); p = drift(n, n.pos(), 0, 3 * size, -26 * size); a = n("TexNoise", Vector=n.scale(p, (.10 / size, .10 / size, .038 / size)), Scale=1., Detail=8., Roughness=.68, Distortion=1.2).outputs[0]; fc = n.math("SUBTRACT", 1., n("LayerWeight", Blend=.5).outputs["Facing"]); e = n.math("POWER", fc, 1.3 * soft); d = n.math("MULTIPLY", n.rng(a, .40, .64), n.math("MULTIPLY", e, 1.5), clamp=True); v = n("NewGeometry").outputs["Backfacing"]
        em = n("Emission", Color=n.ramp(d, [(0, (.8, .010, 0)), (.40, (1, .06, .002)), (.75, (1, .20, .012)), (1, (1, .46, .08))]), Strength=n.math("MULTIPLY", n.math("ADD", .25, d), k)); al = n.math("MULTIPLY", n.rng(d, .06, .70), n.math("SUBTRACT", 1., v)); return n.end(n("MixShader", i0=n.math("MULTIPLY", al, .92), i1=n("BsdfTransparent"), i2=em))
    return once(f"blaze{size}{k}{t}", f)
def m_soot(col="#4a3a4c", size=1., t=0., red=.5, soft=0.):   # smoke as a soft skin
    def f():
        n = N("soot"); p = n.pos(); a = n("TexNoise", Vector=n.scale(p, .06 / size), Scale=1., Detail=9., Roughness=.64, Distortion=.5).outputs[0]; z = n.xyz(n("NewGeometry").outputs["Normal"])[2]; fc = n.math("SUBTRACT", 1., n("LayerWeight", Blend=.5).outputs["Facing"]); al = n.math("MULTIPLY", n.rng(n.math("ADD", n.math("MULTIPLY", fc, .75), n.math("MULTIPLY", n.math("SUBTRACT", a, .5), 1.5)), .16 + soft, .62 + soft * 1.4), .96 - soft * .4); al = n.math("MULTIPLY", al, n.math("SUBTRACT", 1., n("NewGeometry").outputs["Backfacing"]))
        s_ = n("AddShader", i0=n("BsdfPrincipled", Base_Color=n.mix(n.rng(a, .35, .65), lin(col), lin("#8c7486")), Roughness=1., Specular_IOR_Level=0., Subsurface_Weight=.4, Subsurface_Radius=(1, .6, .5), Subsurface_Scale=6. * size, Normal=n("Bump", Strength=1., Distance=5. * size, Height=a)), i1=n("Emission", Color=(1, .09, .012, 1), Strength=n.math("MULTIPLY", n.rng(n.math("MULTIPLY", z, -1.), -.25, .9), red))); return n.end(n("MixShader", i0=al, i1=n("BsdfTransparent"), i2=s_))
    return once(f"soot{col}{size}{red}{soft}", f)
def m_puff(col=(.36, .26, .36), size=1., dens=.16, lit=(1, .16, .03), g=.012, lo=.42):   # thick smoke, lit red from the fire under it
    def f():
        n = N("puff"); p = n.pos(); a = n("TexNoise", Vector=n.scale(p, .085 / size), Scale=1., Detail=9., Roughness=.63, Distortion=.35).outputs[0]; d = n.math("MULTIPLY", n.rng(a, lo, lo + .10), dens / size); return n.end(vol=n("VolumePrincipled", Color=(*col, 1), Density=d, Anisotropy=.2, Emission_Color=(*lit, 1), Emission_Strength=n.math("MULTIPLY", d, g / dens)))
    return once(f"puff{col}{size}{dens}{g}", f)
def brown(c): import colorsys; h, s_, v = colorsys.rgb_to_hsv(*[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return .03 < h < .125 and s_ > .3 and v < .86
def paint(m, night=0.):   # material for a painted surface, and if it needs a laid picture
    c, p = m["c"], m.get("pat")
    if m["k"] == "flat" and min(lin(c)) > .5: return once("chalk" + c, lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=tuple(v * .62 for v in lin(c)[:3]) + (1,), Roughness=.95)))(N("chalk"))), 0
    if m["k"] == "flat": return m_glow(c, 7.), 0
    if p == 1: return (m_plaster(c), 1) if m["ps"] < 3 else (m_tile(c, "clay_plaster", 1.4, .004, .8, .6, 1.2), 1)
    if p == 2: return m_tile(c, "clay_roof_tiles_03", .42, .10, .62, .30, 1.5, .18, .12), 1
    if p == 3: return m_tile(c, "weathered_brown_planks", .5, .02, .6, .3, 1.5, .25, .08), 1
    if p == 4: return m_tile(c, "cobblestone_floor_04", .30, .07, .75, .25, 1.45, .30), 1
    if p == 9: return m_tile(c, "red_brick_03", .42, .03, .8, .45, 1.35, .10), 1
    if p == 10: return m_glass(night), 1
    if p == 11: return m_tile(c, "coast_sand_01", .25, .03, .9, .7, 1.2, .08), 1
    if (p == 8 and brown(c)) or c in ("#c98a4b", "#7a4630", "#b9763f"): return m_wood(c), 0
    if c == "#3a3550": return m_steel("#2c2b35"), 0
    if c == "#f5b428": return once("gold", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.95, .52, .10, 1), Metallic=1., Roughness=.28)))(N("gold"))), 0
    return m_paint(c, wear=.22), 0
FIRE = {"#ff5a24": 1.6, "#ff9a2b": 2.6, "#ffe06a": 4., "#ffb02e": 3.}; SMOKE = {"#5a4a80", "#8a5a86"}
LEAF = {"#4fae4a": ("#1f5a1c", "#6fae34"), "#2f8f5a": ("#154a2a", "#3f8f4a"), "#3fae5a": ("#1c5a22", "#6aa83a"), "#5fb84a": ("#2a6a1c", "#7ab83a")}
def _tree(L):
    from mathutils.bvhtree import BVHTree; k = 0; V_, F_ = [], []
    for W, T in L: V_.append(W); F_.append(T + k); k += len(W)
    return BVHTree.FromPolygons(np.concatenate(V_).tolist(), np.concatenate(F_).tolist()) if V_ else None
def m_matte(c, r=.7): return once(f"matte{c}{r}", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin(c), Roughness=r)))(N("matte")))
def m_wall(c, pc):   # wallpaper: soft stripes, small print, paper fibre
    def f(): n = N("wallpaper"); U = UVn(n); x = n("SeparateXYZ", i0=U).outputs[0]; y = n("SeparateXYZ", i0=U).outputs[1]; st = n.math("GREATER_THAN", n.math("SINE", n.math("MULTIPLY", x, 20.94)), 0.); e = n("TexVoronoi", Vector=n.scale(U, (6.667, 6.667, 1)), Scale=1., Randomness=0.).outputs[0]; fl = n.math("SUBTRACT", 1., n.rng(e, .10, .13)); q = lin(c); c2 = n.mix(n.math("MULTIPLY", st, .35), tuple(v * .82 for v in q[:3]) + (1,), lin(pc)); c3 = n.mix(n.math("MULTIPLY", fl, .30), c2, lin(pc)); return n.end(n("BsdfPrincipled", Base_Color=c3, Roughness=.78, Sheen_Weight=.1, Normal=n("Bump", Strength=.25, Distance=.002, Height=n("TexNoise", Vector=n.scale(U, (60, 200, 1)), Scale=1., Detail=4.))))
    return once(f"wall{c}{pc}", f)
def m_check(c, pc, k=5.):   # shiny kitchen tiles in two colours
    def f(): n = N("check"); U = UVn(n); s_ = n.scale(U, (k, k, 1)); ck = n("TexChecker", Vector=n.scale(U, (k, k, 0)), Scale=1.).outputs["Factor"]; br = n("TexBrick", {"offset": 0.}, Vector=s_, Scale=1., Mortar_Size=.018, Mortar_Smooth=.4, Brick_Width=1., Row_Height=1.); g = br.outputs["Factor"]; v = n("TexNoise", Vector=n.scale(U, (2, 2, 1)), Scale=1., Detail=3.).outputs[0]; a = n.mix(g, n.mix(ck, tuple(.86 * x for x in lin(c)[:3]) + (1,), tuple(.86 * x for x in lin(pc)[:3]) + (1,)), (.55, .52, .48, 1)); return n.end(n("BsdfPrincipled", Base_Color=a, Roughness=n.math("ADD", .10, n.math("ADD", n.math("MULTIPLY", g, .6), n.math("MULTIPLY", v, .12))), Coat_Weight=.4, Normal=n("Bump", Strength=.8, Distance=.004, Height=n.math("SUBTRACT", 1., g))))
    return once(f"check{c}{pc}{k}", f)
def m_view(night=0, warm=0.):   # what one sees through a window: the real sky, and the sea under it
    def f():
        n = N("view"); v = n("VectorMath", {"operation": "SCALE"}, i0=n("NewGeometry").outputs["Incoming"], Scale=-1.).outputs[0]; e = n("TexEnvironment", {"image": img(ph("kloofendal_48d_partly_cloudy_puresky" if not night else "qwantani_night_puresky", "hdri", "2k", "hdr"))}, Vector=n("Mapping", Vector=n("VectorMath", {"operation": "ADD"}, i0=v, i1=(0, 0, .10)).outputs[0], Rotation=(0, 0, 2.2))).outputs[0]; z = n.xyz(v)[2]; wv = n("TexNoise", Vector=n.scale(n("VectorMath", {"operation": "DIVIDE"}, i0=v, i1=n("CombineXYZ", X=n.math("ADD", n.math("ABSOLUTE", z), .02), Y=n.math("ADD", n.math("ABSOLUTE", z), .02), Z=1.).outputs[0]).outputs[0], (3, 9, 0)), Scale=1., Detail=5.).outputs[0]
        sea = n.mix(n.rng(wv, .35, .7), (.010, .16, .28, 1), (.10, .42, .52, 1)); c = n.mix(n.math("MULTIPLY", n.rng(z, -.075, -.070), 1.), sea, e); return n.end(n("Emission", Color=n.mix(1., c, (.10, .14, .34, 1) if night else (1, .97, .92, 1), "MULTIPLY"), Strength=.8 if night else 1.5))
    return once(f"view{night}", f)
def m_shine(c, k): return once(f"shine{c}{k}", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin(c), Roughness=.12, Transmission_Weight=.35, Coat_Weight=1., Emission_Color=lin(c), Emission_Strength=k)))(N("shine")))
def m_veil(c, o, k=1.): return once(f"veil{c}{round(o, 2)}{k}", lambda: (lambda n: n.end(n("MixShader", i0=round(o, 2), i1=n("BsdfTransparent"), i2=n("Emission", Color=lin(c), Strength=k))))(N("veil")))
GLOW = {"#ffe9a0": 7., "#ffd76a": 5., "#fff3b0": 9., "#ffb35a": 6., "#fff6c8": 9., "#ffd27a": 5., "#fff1a8": 2.2, "#ffb02e": 7., "#fff6d8": 2.5}; GEM = ("#5fe0e8", "#8a7cff", "#ff8ad0")
CLOUD = {"#6f6190", "#83719f", "#9a88ae"}
def m_brass(): return once("brass", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n.rng(n("TexNoise", Vector=n.obj(), Scale=2.4, Detail=8., Roughness=.7).outputs[0], .40, .72), (.78, .40, .10, 1), (.16, .10, .055, 1)), Metallic=1., Roughness=n.math("ADD", .20, n.math("MULTIPLY", n("TexNoise", Vector=n.obj(), Scale=6., Detail=6.).outputs[0], .30)), Normal=n("Bump", Strength=.25, Distance=.02, Height=n("TexNoise", Vector=n.obj(), Scale=18., Detail=4.).outputs[0]))))(N("brass")))
def m_rug(c, pc, ps):   # woven rug with rings, or stripes when it is not round
    def f(): n = N("rug"); p = n.obj(); x, y, z = n.xyz(p); r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", z, z))); q = n.math("FRACT", n.math("MULTIPLY", r, 2.6)); k = n.math("GREATER_THAN", q, .58); w = n("TexWave", {"bands_direction": "X"}, Vector=p, Scale=60., Distortion=.6).outputs[1]; return n.end(n("BsdfPrincipled", Base_Color=n.mix(n.math("MULTIPLY", w, .25), n.mix(k, lin(c), lin(pc)), (.05, .04, .05, 1)), Roughness=.95, Sheen_Weight=.5, Normal=n("Bump", Strength=.6, Distance=.006, Height=n.math("ADD", w, n("TexNoise", Vector=p, Scale=70., Detail=3.).outputs[0]))))
    return once(f"rug{c}{pc}", f)
def m_cavern(c):   # rock seen from the inside; from outside one looks through it
    def f(): n = N("cavern"); p = n.pos(); d = n.tex(ph("dark_rock_02"), p, .32); h = n.tex(ph("dark_rock_02", "Displacement"), p, .32, True); b = n("BsdfPrincipled", Base_Color=n.mix(.55, n.mix(1., d, (3.2, 2.2, 2.0, 1), "MULTIPLY"), lin(c)), Roughness=.85, Normal=n("Bump", Strength=1., Distance=.10, Height=n.math("ADD", h, n.math("MULTIPLY", n("TexNoise", Vector=p, Scale=1.5, Detail=9., Roughness=.65).outputs[0], 1.4)))); return n.end(n("MixShader", i0=n("NewGeometry").outputs["Backfacing"], i1=n("BsdfTransparent"), i2=b))
    return once("cavern" + c, f)
def m_stone(c):   # stones and floor of the cave
    def f(): n = N("stone"); p = n.pos(); return n.end(n("BsdfPrincipled", Base_Color=n.mix(.5, n.mix(1., n.tex(ph("dark_rock_02"), p, .5), (3.2, 2.2, 2.0, 1), "MULTIPLY"), lin(c)), Roughness=.8, Normal=n("Bump", Strength=1., Distance=.04, Height=n.tex(ph("dark_rock_02", "Displacement"), p, .5, True))))
    return once("stone" + c, f)
def local(M): s = Matrix(M).to_scale(); return UP @ Matrix.Diagonal((s.x, s.y, s.z, 1))
def parts(P, T):   # the separate pieces of one shape: number of the piece for every point
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]]); return cc(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P), len(P))), False)[1]
class Stage:   # everything in a shot that is not a person. Things stay from picture to picture, and only what changed is made again
    def __init__(s, fm): s.fm = fm; s.have = {}; s.mv = {}; s.grass = None
    def clear(s): s.have = {}; s.mv = {}; s.grass = None
    def key(s, o, st): m = o["mat"]; w = m["k"] == "toon" and (m.get("pat") == 5 or m.get("haze", 0) > 0 or m.get("back") or (st["name"] == "cave" and m.get("pat") == 4)); return (o["g"], m["k"], m.get("c"), m.get("pat"), m.get("map"), round(m.get("o", 1), 2), round(m.get("heat", 0), 2), round(m.get("wid", 0), 2), hash(o.get("inst")), tuple(round(x, 4) for x in o["m"]) if w else 0)
    def list(s, d, st):
        c = {}; out = []
        for o in d["obj"]:
            if o.get("act") or o["mat"]["k"] == "other" or o["mat"].get("ov"): continue
            k = s.key(o, st); c[k] = c.get(k, 0) + 1; out.append((k + (c[k],), o))
        return out
    def show(s, d, st, cam, t):
        L = s.list(d, st); now = {k for k, _ in L}
        for k in [k for k in s.have if k not in now]: drop(s.have.pop(k)[0]); 
        gr = False; s.lit = []; s.star = next((UP @ mat4(o["m"]) for _, o in L if STAR(o, st)), None)
        for k, o in L:
            M = UP @ mat4(o["m"])
            if k not in s.have:
                n0 = set(bpy.data.objects); w = s.make(o, M, st, cam, t); s.have[k] = [[q for q in bpy.data.objects if q not in n0], w, None]; gr |= w is not None
            else:
                for q in s.have[k][0]:
                    if s.have[k][1] is None and q.get("free") is None:
                        if q.animation_data: q.animation_data_clear()
                        q.matrix_world = M
            c = o["mat"].get("c")
            if o["mat"]["k"] == "flat" and (c in FIRE or c in GLOW) and not o["mat"].get("nd"): s.lit.append((c, M, k))
        if gr:
            if s.grass: drop(s.grass)
            n0 = set(bpy.data.objects); G = [v[1] for v in s.have.values() if v[1] and v[1][0] == "grass"]; rd = _tree([v[1][1:] for v in s.have.values() if v[1] and v[1][0] == "road"])
            if not st.get("camp"): [grass(W, T, cam, road=rd) for _, W, T in G]
            s.grass = [q for q in bpy.data.objects if q not in n0]
        return L
    def make(s, o, M, st, cam, t):
        fm = s.fm; m = o["mat"]; c = m.get("c"); camp, room = st.get("camp"), st.get("room"); P, I = fm.shape(o); n = len(P); pat = m.get("pat")
        if m.get("add") or (camp and m.get("nd")): return
        if m["k"] == "sea": y = -30. if camp else -1.; ob = mesh("sea", [(-4000, -4000, y), (4000, -4000, y), (4000, 4000, y), (-4000, 4000, y)], [(0, 1, 2, 3)], mat=st["sea"]()); ob["free"] = 1; return
        if STAR(o, st): return   # its light is made in film.py
        if m.get("map"):
            if o.get("tag") in ("win", "winN"): mesh("view", P, tri=I.reshape(-1, 3), mat=m_view(1 if o["tag"] == "winN" else 0), M=M, smooth=False).visible_shadow = False; return
            if "png" in m and fm.geo[o["g"]][2] is not None: mesh("pic", P, tri=I.reshape(-1, 3), mat=m_picture(m), uv=fm.geo[o["g"]][2], M=M, smooth=False)
            return
        if "inst" in o and c == "#7a5568":   # the burst: every piece is its own burning rock
            Q = f32(o["inst"]).reshape(-1, 4, 4); P0, T0 = weld(P, I, 1e-4); R0 = np.linalg.norm(P0 - P0.mean(0), axis=1).max(); b0 = mesh("piece", P0, tri=T0, mat=m_lava(.9 / R0, 1., wid=1.5, deep=.10, base=1.4))
            for i, q in enumerate(Q): b = b0 if not i else bpy.data.objects.new("piece", b0.data); i and bpy.context.scene.collection.objects.link(b); b.matrix_world = Matrix(np.array(M) @ q.T)
            return
        if "inst" in o: Q = f32(o["inst"]).reshape(-1, 4, 4); P0 = P; P = np.concatenate([P0 @ q[:3, :3] + q[3, :3] for q in Q]); I = np.concatenate([I + n * i for i in range(len(Q))])
        if "inst" in o and c in ("#5cbd45", "#a8e06a") : return
        P, T = weld(P, I, 1e-4)
        if not len(T): return
        if m["k"] == "rock":
            if not camp: mesh("rock", P, tri=T, mat=m_lava(m["s"], m["heat"] * st["lava"][1], wid=st["lava"][0], deep=st["lava"][2] if len(st["lava"]) > 2 else .10, base=2.), M=M); return
            big = n > 5000; ob = mesh("rock", P, tri=T, mat=m_lava(1.05, max(.02, min(1, m["heat"]))) if big else m_lava(1.6, .45, wid=.6, deep=.12), M=M)
            if not big: q = ob.modifiers.new("s", "SUBSURF"); q.render_levels = q.levels = 2
            return
        A = np.array(M); W = lambda: (P @ A[:3, :3].T + A[:3, 3]).astype(np.float64); big = n > 3000
        if (c in SMOKE and n > 9000) or (m["k"] == "flat" and c in FIRE and big):
            if camp and m["k"] == "flat": return
            if st.get("clear"):   # nothing burns in front of the camera
                w = W(); far = np.min([np.linalg.norm(w[T].mean(1) - np.array(q.translation), axis=1) for q, _ in CAMS or [(cam.matrix_world, 0)]], axis=0) > 42
                if c in SMOKE and not far.all(): return
                T = T[far]
                if not len(T): return
            if m["k"] == "flat": mesh("fire", P, tri=T, mat=m_blaze(1., FIRE[c]), M=M).visible_shadow = False
            else: mesh("smoke", P, tri=T, mat=m_soot(size=.25 if camp else 1.), M=M)
            return
        if n > 9000 and c in ("#ffffff", "#ffd9c8", "#c9b4ee") and pat in (0, 1) and m["k"] == "toon" and not st.get("snow") and np.ptp(W(), axis=0).max() > 10: return   # the real sky has its own clouds
        if m.get("haze", 0) > 0: mesh("hill", W(), tri=T, mat=m_hill((.25 if camp else .08) + m["haze"] * .55, st["air"], snow=st.get("snow", 0)))["free"] = 1; return
        if m["k"] == "flat":
            if m["o"] < .98: mt = m_veil(c, m["o"], 2. if c in GLOW else .8)
            elif c in GEM: mt = m_shine(c, 1.6)
            elif c in FIRE or c == "#ffd27a" or (st.get("snow") and c == "#ffffff" and n > 200): mt = m_blaze(.04 if st.get("snow") or not camp else .05, FIRE.get(c, 2.2))
            elif c in GLOW: mt = m_glow(c, GLOW[c] * st.get("lamp", 1.))
            elif st["name"] == "evening" and min(lin(c)) > .2: mt = m_glow("#ffd9a0", 6.)
            elif min(lin(c)) > .5 and st["name"] == "wall": mt = m_glow("#ffe9cf", .55)
            elif min(lin(c)) > .5: mt = paint(m)[0]
            else: mt = m_matte(c)
            mesh("f", P, tri=T, mat=mt, M=M, smooth=n > 40); return
        if room and st.get("shot") in (66, 67, 68) and pat == 5: mesh("s", P, tri=T, mat=m_paint(c, wear=.05), M=M); return   # the lands on the globe
        if room and pat == 0 and (st.get("shot"), c) in BEDS: mesh("bed", P, tri=T, mat=m_quilt(c), M=M); return
        if (pat == 5 or c == "#5fb84a") and c in LEAF:
            w = W(); g = parts(P, T); ce = np.stack([np.bincount(g, w[:, i]) / np.bincount(g) for i in range(3)], 1); r = np.sqrt(np.maximum.reduceat(((w - ce[g]) ** 2).sum(1)[np.argsort(g, kind="stable")], np.r_[0, np.cumsum(np.bincount(g))[:-1]])); bad = nearest(ce, cam) - r < st.get("trim", .35); T = T[~bad[g[T[:, 0]]]]   # no bush in the face of the camera
            if not len(T): return
            if c != "#3fae5a": leaves(w, T, cam, m_leaf(*LEAF[c])); w = w - normals(w, T) * .05; mesh("core", w, tri=T, mat=m_core())
            else: mesh("palm", w, tri=T, mat=m_leaf(*LEAF[c]))
            [q.__setitem__("free", 1) for q in bpy.data.objects if q.name.startswith(("leaves", "core", "palm"))]; return
        if pat == 5: mesh("ground", P, tri=T, mat=m_tile("#4f8a2c", "leafy_grass", .35, .04, .9, .4, 1.4, .25), proj=M, M=M); return ("grass", W(), T)
        if st.get("shot") == 0 and c == "#7a4630" and not camp: w = W(); g = parts(P, T); near_ = np.full(g.max() + 1, 1e9); np.minimum.at(near_, g, nearest(w, cam)); T = T[near_[g[T[:, 0]]] > 4.]   # the trunk of that tree too
        if room and pat == 6: mesh("s", P, tri=T, mat=m_wall(c, m["pc"]), M=M, sharp=38, proj=local(M)); return
        if room and pat == 7: mesh("s", P, tri=T, mat=m_check(c, m["pc"], 4.), M=M, sharp=38, proj=local(M)); return
        if pat == 12: mesh("s", P, tri=T, mat=m_rug(c, m["pc"], m["ps"]), M=M, sharp=38); return
        if m.get("back"): ob = mesh("shell", W(), tri=T, mat=m_cavern(c)); ob.visible_shadow = False; ob["free"] = 1; return
        if n > 9000 and c in CLOUD: return
        if c == "#fff1dc": mesh("dust", P, tri=T, mat=m_soot("#e6c8ac", .035, red=0., soft=.22), M=M).visible_shadow = False; return
        if m["k"] == "toon" and c in ("#f0b030", "#d9902a"): mesh("s", P, tri=T, mat=m_brass(), M=M, sharp=38); return
        if st["name"] == "cave" and pat == 4: mesh("stone", W(), tri=T, mat=m_stone(c), sharp=38)["free"] = 1; return
        if room and pat == 1: mt, pr = m_paint(c, wear=.05), 0
        elif camp and pat not in (1, 2, 4, 9, 10, 11): mt, pr = toy(o), 0
        else: mt, pr = paint(m, st.get("night", 0))
        g = parts(P, T); cnt = np.bincount(g); ce = np.stack([np.bincount(g, P[:, i]) for i in range(3)], 1) / np.maximum(cnt, 1)[:, None]; e = np.where(cnt[g] <= 30, (g % 7) * .0006, 0)[:, None]; D = P - ce[g]; P = ce[g] + np.sign(D) * np.maximum(np.abs(D) - e, np.abs(D) * .5)   # two blocks in the very same plane give black squares: each gets a hair smaller
        ob = mesh("s", P, tri=T, mat=mt, M=M, sharp=38, proj=local(M) if pr else False)
        if n < 25000 and not pr: b = ob.modifiers.new("b", "BEVEL"); b.width = .006 if camp or room else .012; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = .7
        return ("road", W(), T) if pat == 4 else None
BEDS = {(13, "#5a86e0"), (13, "#ee6b5b"), (13, "#7ac74f"), (24, "#7a3fb0")}
def m_quilt(c):   # a soft blanket: sewn squares, folds and threads
    def f():
        n = N("quilt"); p = n.obj(); x, y, z = n.xyz(p); k = 13.; s = n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", n.math("ADD", x, z), k))), n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", n.math("SUBTRACT", x, z), k)))); s = n.math("POWER", s, .35); w = n("TexNoise", Vector=p, Scale=3.2, Detail=5., Distortion=.8).outputs[0]
        col = n.mix(n.rng(s, .35, .8), tuple(v * .45 for v in lin(c)[:3]) + (1,), lin(c)); b = n("Bump", Strength=.9, Distance=.035, Height=n.math("ADD", s, n.math("MULTIPLY", w, .9))); b = n("Bump", Strength=.35, Distance=.003, Height=n("TexNoise", Vector=p, Scale=160., Detail=2.).outputs[0], Normal=b)
        return n.end(n("BsdfPrincipled", Base_Color=col, Roughness=.95, Sheen_Weight=.5, Sheen_Roughness=.5, Normal=b))
    return once("quilt" + c, f)
def _held(m):
    if m.get("map"): return m_picture(m) if "png" in m else None
    return m_glow(m["c"], 9.) if m["c"] in FIRE or m["c"] in GLOW else None
HELD["mat"] = _held
STAR = lambda o, st: st.get("camp") and st.get("shot", 0) >= 130 and o["mat"]["k"] == "flat" and o["mat"].get("c") == "#ffffff" and abs(o["m"][14] - .6) < .2   # the last crack, where all the light is
def drop(L):
    for o in L:
        d = o.data; ty = o.type; bpy.data.objects.remove(o)
        if d is not None and d.users == 0: {"MESH": bpy.data.meshes, "CURVES": bpy.data.hair_curves, "LIGHT": bpy.data.lights, "CAMERA": bpy.data.cameras, "FONT": bpy.data.curves, "CURVE": bpy.data.curves}[ty].remove(d)
def sun(to, W=4., col=(1, .90, .74), ang=2.): l = bpy.data.lights.new("sun", "SUN"); l.energy = W; l.color = col; l.angle = math.radians(ang); o = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = Vector(to).to_track_quat("-Z", "Y").to_euler(); return o

def beauty(cam, head, key=(1, .80, .62), rim=(.36, .50, 1), W=1., side=-1, fire=0., from_=None):   # film light on the hero: warm key, cool rim, soft fill. side: which side of the camera the key stands
    c = Vector(head); v = (cam.matrix_world.translation - c).normalized(); u = Vector((0, 0, 1)); r_ = u.cross(v).normalized(); u2 = v.cross(r_)
    area("key", c + v * 1.5 + r_ * side * 1.3 + u2 * .9, c, .8, key, 24 * W); area("fill", c + v * 1.4 - r_ * side * 1.6 - u2 * .1, c + u * -.2, 1.5, (.42, .48, 1), 6 * W); area("rim", c - v * 1.4 - r_ * side * 1.1 + u2 * 1.2, c - u * .15, .7, rim, 80 * W); area("top", c - v * .5 + u2 * 1.5, c, .7, (.75, .82, 1), 16 * W)
    if fire: area("fire", c + Vector(from_), c - u * .25, 1.1, (1, .27, .045), 75 * fire)

def ember(n, a, b, t, size=.004, k=9, seed=3, v=(.12, .05, .55)):   # sparks that float up for ever inside a box
    r = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float); p = r.random((n, 3)); sp = .4 + r.random(n); L = b - a; q = (p * L + np.array(v) * (t * sp)[:, None] + np.stack([np.sin(t * 2.1 + p[:, 0] * 40), np.cos(t * 1.7 + p[:, 1] * 40), 0 * sp], 1) * .06) % L + a; pts(q, np.array([0, 0, 1.])[None] + r.normal(0, .3, (n, 3)), size * (.3 + 1.2 * r.random(n) ** 3), 2.5 + 5 * r.random(n) ** 2, m_glow("#ff5a10", k))
def pts(P, D, s, st, mat):   # small glowing drops, long in the direction they fly
    n = len(P); D = D / np.linalg.norm(D, axis=1)[:, None]; X = np.cross(D, np.array([.3, .9, .1])); X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(D, X); s = np.asarray(s)[:, None]; st = np.asarray(st)[:, None]; V_ = np.stack([P + X * s, P - X * s * .5 + Y * s * .87, P - X * s * .5 - Y * s * .87, P + D * s * st, P - D * s * st], 1).reshape(-1, 3); F = np.array([(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)]); o = mesh("sparks", V_, tri=(F[None] + 5 * np.arange(n)[:, None, None]).reshape(-1, 3), mat=mat); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; return o
def impact(dt, at, n=420, seed=1, W=1.):   # the hammer hits: a flash, and a fan of sparks
    if dt < 0 or dt > .9: return
    at = np.array(at, float); r = np.random.default_rng(seed); d = r.normal(size=(n, 3)); d[:, 1] = np.abs(d[:, 1]) * 1.1; d /= np.linalg.norm(d, axis=1)[:, None]; sp = .5 + 5.5 * r.random(n) ** 2; q = max(dt, .012); drag = (1 - np.exp(-q * 5)) / 5; P = at + d * (sp * drag)[:, None]; P[:, 2] -= 3.2 * q * q; vel = d * (sp * math.exp(-q * 5))[:, None]; vel[:, 2] -= 6.4 * q; life = np.clip(1 - q / (.18 + .7 * r.random(n)), 0, 1); ok = life > 0; ln = np.linalg.norm(vel, axis=1); pts(P[ok], vel[ok] + 1e-6, (.0024 * life + .0006)[ok], np.clip(ln * 4., 4, 15)[ok], m_glow("#ff7a20", round(15 * math.exp(-q * 4) + 5, 1)))
    e = math.exp(-dt * 13); l = bpy.data.lights.new("hit", "POINT"); l.energy = 260 * e * W; l.color = (1, .50, .18); l.shadow_soft_size = .06; o = bpy.data.objects.new("hit", l); bpy.context.scene.collection.objects.link(o); o.location = at + np.array([0, .10, 0])
    if dt < .10: bpy.ops.mesh.primitive_uv_sphere_add(radius=.030 + .035 * e, location=at); b = bpy.context.object; b.data.materials.append(m_glow("#ffd9a0", round(60 * e, 1))); b.visible_shadow = b.visible_diffuse = False
