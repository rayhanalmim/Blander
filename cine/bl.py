# Film look in Blender: reads one moment of the film (cine/dump.js) and gives it real materials, hair and light.
import bpy, numpy as np, json, base64, io, os, sys, math, urllib.request
from mathutils import Matrix, Vector, Quaternion
from PIL import Image
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(HERE, "assets"); os.makedirs(AS, exist_ok=True)
UP = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # three.js has y up, Blender has z up
def B(p): return Vector((p[0], -p[2], p[1]))
def mat4(e): return Matrix([[e[c * 4 + r] for c in range(4)] for r in range(4)])
def f32(s): return np.frombuffer(base64.b64decode(s), np.float32)
def u32(s): return np.frombuffer(base64.b64decode(s), np.uint32)
def lin(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v) + (1,)
# ---------- free CC0 files from polyhaven.com, fetched once
def ph(name, kind="Diffuse", res="2k", ext="jpg"):
    f = os.path.join(AS, f"{name}_{kind}_{res}.{ext}")
    if not os.path.exists(f):
        d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{name}", headers={"User-Agent": "film-tool"}))); u = d["hdri"][res][ext]["url"] if kind == "hdri" else d[kind][res][ext]["url"]
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "film-tool"})) as r, open(f + f".{os.getpid()}", "wb") as o: o.write(r.read())
        os.replace(f + f".{os.getpid()}", f)
    return f
def img(path, data=False):
    i = bpy.data.images.load(path, check_existing=True); i.colorspace_settings.name = "Non-Color" if data else i.colorspace_settings.name; return i
# ---------- small helper to write materials as text
class N:
    def __init__(s, name, world=None):
        if world: s.o = world
        else: s.o = bpy.data.materials.new(name)
        s.o.use_nodes = True; s.t = s.o.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new("ShaderNodeOutputWorld" if world else "ShaderNodeOutputMaterial")
    def __call__(s, kind, _p=None, **k):
        n = s.t.nodes.new("ShaderNode" + kind)
        for a, v in (_p or {}).items(): setattr(n, a, v)
        for a, v in k.items():
            i = int(a[1:]) if a[0] == "i" and a[1:].isdigit() else a.replace("_", " "); s.set(n.inputs[i], v)
        return n
    def set(s, sock, v):
        if hasattr(v, "is_output"): s.t.links.new(v, sock)
        elif hasattr(v, "outputs"): s.t.links.new(v.outputs[0], sock)
        else: sock.default_value = v
    def math(s, op, a, b=None, c=None, clamp=False):
        n = s.t.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is not None: s.set(n.inputs[i], v)
        return n.outputs[0]
    def mix(s, f, a, b, mode="MIX"):
        n = s.t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = mode; s.set(n.inputs[0], f); s.set(n.inputs[6], a); s.set(n.inputs[7], b); return n.outputs[2]
    def ramp(s, f, stops, ip="LINEAR"):
        n = s.t.nodes.new("ShaderNodeValToRGB"); n.color_ramp.interpolation = ip; e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = c if len(c) == 4 else (*c, 1)
        s.set(n.inputs[0], f); return n.outputs[0]
    def rng(s, v, a, b, c=0, d=1, smooth=True):
        n = s.t.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
        for i, x in enumerate((v, a, b, c, d)): s.set(n.inputs[i], x)
        return n.outputs[0]
    def xyz(s, v): return s("SeparateXYZ", i0=v).outputs
    def obj(s): return s("TexCoord").outputs["Object"]
    def pos(s): return s("NewGeometry").outputs["Position"]
    def scale(s, v, k): return s("VectorMath", {"operation": "MULTIPLY"}, i0=v, i1=k if hasattr(k, "__len__") else (k, k, k)).outputs[0]
    def tex(s, path, co, k=1, data=False, box=.25):
        n = s.t.nodes.new("ShaderNodeTexImage"); n.image = img(path, data); n.projection = "BOX" if box else "FLAT"; n.projection_blend = box or 0; s.set(n.inputs[0], s.scale(co, k) if k != 1 else co); return n.outputs[0]
    def end(s, surf=None, vol=None, disp=None):
        for k, v in (("Surface", surf), ("Volume", vol), ("Displacement", disp)):
            if v is not None: s.set(s.out.inputs[k], v)
        if hasattr(s.o, "cycles") and hasattr(s.o.cycles, "emission_sampling"): s.o.cycles.emission_sampling = "NONE"   # glowing skins light the scene by bounce only: twice as fast
        return s.o
_m = {}
def once(k, f):
    if k not in _m:
        _m[k] = f()
        if hasattr(_m[k], "use_fake_user"): _m[k].use_fake_user = True   # stays when nothing uses it for a moment
    return _m[k]
# ---------- shapes
def mesh(name, P, F=None, tri=None, mat=None, M=None, smooth=True, uv=None, sharp=None, proj=False):
    me = bpy.data.meshes.new(name); P = np.asarray(P, np.float32).reshape(-1, 3); I = np.asarray(tri if tri is not None else F, np.int32); k = I.shape[1] if I.ndim == 2 else 3; I = I.reshape(-1)
    me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel()); me.loops.add(len(I)); me.loops.foreach_set("vertex_index", I); n = len(I) // k; me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(n) * k)
    if uv is not None: u = me.uv_layers.new(name="u"); u.data.foreach_set("uv", np.asarray(uv, np.float32)[I].ravel())
    if proj is not False: u = me.uv_layers.new(name="u"); u.data.foreach_set("uv", lay(P, I.reshape(-1, k), M if proj is True else proj).ravel())
    me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.full(n, smooth)); sharp and me.set_sharp_from_angle(angle=math.radians(sharp)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if M is not None: o.matrix_world = M
    return o
def lay(P, F, M=None):   # lays a picture on every face: level on walls, down the slope on roofs. One unit is one metre
    if M is not None: m = np.array(M); P = P @ m[:3, :3].T + m[:3, 3]
    a = P[F]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; h = np.cross([0, 0, 1.], n); l = np.linalg.norm(h, axis=1); flat = l < .30; h[flat] = (1, 0, 0); h /= np.linalg.norm(h, axis=1)[:, None]; v = np.cross(n, h); v[flat] = (0, 1, 0); return np.stack([(a * h[:, None]).sum(-1), (a * v[:, None]).sum(-1)], -1).astype(np.float32).reshape(-1, 2)
def weld(P, I, e=1e-5):
    q = np.round(P / e).astype(np.int64); _, a, b = np.unique(q, axis=0, return_index=True, return_inverse=True); T = b.reshape(-1)[I.reshape(-1, 3)]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; return P[a], T
def relax(P, T, n=2, k=.5):   # takes the small steps out of a grown shape, keeps its size
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); d = np.bincount(E[:, 0], minlength=len(P))[:, None] + 1e-9
    for i in range(n * 2):
        A = np.stack([np.bincount(E[:, 0], P[E[:, 1], j], len(P)) for j in range(3)], 1) / d; P = P + (A - P) * (k if i % 2 == 0 else -k * 1.02)
    return P.astype(np.float32)
def normals(P, T):
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N_ = np.stack([sum(np.bincount(T[:, i], n[:, j], len(P)) for i in range(3)) for j in range(3)], 1); return N_ / (np.linalg.norm(N_, axis=1)[:, None] + 1e-12)
def curves(name, S, R, mat, M=None):   # S: strands x points x 3, R: strands x points
    n, m = S.shape[:2]; h = bpy.data.hair_curves.new(name); h.add_curves([m] * n); h.attributes["position"].data.foreach_set("vector", S.astype(np.float32).ravel()); (h.attributes.get("radius") or h.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", R.astype(np.float32).ravel()); h.materials.append(mat); o = bpy.data.objects.new(name, h); bpy.context.scene.collection.objects.link(o)
    if M is not None: o.matrix_world = M
    return o
# ---------- the hero
def m_skin(col="#fbf7f4"):
    def f():
        n = N("skin"); b = n("BsdfPrincipled", Base_Color=lin(col), Roughness=.42, Subsurface_Weight=.35, Subsurface_Radius=(1, .35, .25), Subsurface_Scale=.02, Coat_Weight=.12, Coat_Roughness=.25); bp = n("Bump", Strength=.12, Distance=.0008, Height=n("TexNoise", Vector=n.obj(), Scale=420.)); n.set(b.inputs["Normal"], bp); return n.end(b)
    return once("skin" + col, f)
def m_wool(col="#12131b", sheen=.55, k=1.):
    def f():
        n = N("wool"); co = n.obj(); x = n.xyz(n.scale(co, 1)); tw = n("TexWave", {"wave_type": "BANDS", "bands_direction": "DIAGONAL"}, Vector=co, Scale=260. * k, Distortion=1.2, Detail=1.); fz = n("TexNoise", Vector=co, Scale=700., Detail=2.); big = n("TexNoise", Vector=n.scale(co, (1, 1, .55)), Scale=9., Detail=3., Roughness=.45, Distortion=1.4)
        c = n.mix(n.math("MULTIPLY", tw.outputs[1], .35), lin(col), tuple(min(1, v * 2.1 + .006) for v in lin(col)[:3]) + (1,)); b1 = n("Bump", Strength=.9, Distance=.040, Height=big.outputs[0]); b2 = n("Bump", Strength=.35, Distance=.0009, Height=n.math("ADD", tw.outputs[1], fz.outputs[0]), Normal=b1)
        return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.82, Sheen_Weight=sheen, Sheen_Roughness=.35, Sheen_Tint=(.75, .82, 1, 1), Specular_IOR_Level=.3, Normal=b2))
    return once("wool" + col, f)
def m_cotton(col="#ffffff"):
    def f():
        n = N("cotton"); co = n.obj(); h = n("TexNoise", Vector=co, Scale=600., Detail=2.); g = n("TexNoise", Vector=co, Scale=16., Detail=2., Distortion=1.); b1 = n("Bump", Strength=.25, Distance=.010, Height=g); return n.end(n("BsdfPrincipled", Base_Color=lin(col), Roughness=.75, Subsurface_Weight=.15, Subsurface_Radius=(1, .8, .7), Subsurface_Scale=.01, Sheen_Weight=.25, Normal=n("Bump", Strength=.25, Distance=.0008, Height=h, Normal=b1)))
    return once("cot" + col, f)
def m_silk(col="#d3101f"):
    def f():
        n = N("silk"); co = n.obj(); w = n("TexWave", {"bands_direction": "DIAGONAL"}, Vector=co, Scale=170., Distortion=.4); g = n("TexNoise", Vector=co, Scale=11., Detail=2., Distortion=.6); b1 = n("Bump", Strength=.25, Distance=.012, Height=g)
        return n.end(n("BsdfPrincipled", Base_Color=lin(col), Roughness=.34, Anisotropic=.6, Sheen_Weight=.5, Sheen_Tint=(1, .55, .45, 1), Coat_Weight=.25, Coat_Roughness=.25, Subsurface_Weight=.12, Subsurface_Radius=(1, .1, .05), Subsurface_Scale=.01, Normal=n("Bump", Strength=.22, Distance=.0007, Height=w.outputs[1], Normal=b1)))
    return once("silk" + col, f)
def m_leather(col="#0b0b10"):
    return once("lea" + col, lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin(col), Roughness=.28, Coat_Weight=.6, Coat_Roughness=.12, Normal=n("Bump", Strength=.25, Distance=.0012, Height=n("TexVoronoi", Vector=n.obj(), Scale=260.)))))(N("leather")))
def m_hair(col=(.012, .013, .020, 1), r=.24):
    return once("hair" + str(col), lambda: (lambda n: n.end(n("BsdfHairPrincipled", {"parametrization": "COLOR"}, Color=col, Roughness=r, Radial_Roughness=.32, Coat=.15, Random_Roughness=.25)))(N("hair")))
def m_steel(col="#8d96ad", worn=1.):
    def f():
        n = N("steel"); co = n.obj(); a = n("TexNoise", Vector=co, Scale=38., Detail=8., Roughness=.7); s = n("TexNoise", Vector=n.scale(co, (1, 14, 1)), Scale=60., Detail=4.); e = n.rng(n("NewGeometry").outputs["Pointiness"], .50, .56); c = n.mix(n.rng(a, .42, .64), lin(col), lin("#4b4a55")); c = n.mix(n.math("MULTIPLY", e, .7), c, lin("#e9edf5")); ru = n.rng(n("TexNoise", Vector=co, Scale=22., Detail=6.), .60, .72)
        c = n.mix(n.math("MULTIPLY", ru, .55), c, lin("#7a3d22")); return n.end(n("BsdfPrincipled", Base_Color=c, Metallic=n.math("SUBTRACT", 1., n.math("MULTIPLY", ru, .6)), Roughness=n.rng(a, .3, .7, .22, .52), Normal=n("Bump", Strength=.35, Distance=.0022, Height=n.math("ADD", a, n.math("MULTIPLY", s, .4)))))
    return once("steel" + col, f)
def m_wood(col="#b9763f", tex="weathered_brown_planks", k=.6, tint=.75, gloss=.55, disp=.35):   # real boards, coloured
    def f():
        n = N("wood"); co = n.obj(); d = n.tex(ph(tex), co, k); g = n("RGBToBW", i0=d); base = n.mix(1., n.ramp(g, [(.05, (.12, .09, .08)), (.35, (.75, .7, .68)), (.8, (1.5, 1.45, 1.4))]), lin(col), "MULTIPLY"); c = n.mix(tint, d, base); r = n.tex(ph(tex, "Rough"), co, k, True); nh = n.tex(ph(tex, "Displacement"), co, k, True)
        return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=n.math("MULTIPLY", r, gloss / .6), Coat_Weight=.08, Coat_Roughness=.3, Normal=n("Bump", Strength=.8, Distance=.02 * disp, Height=nh)))
    return once(f"wood{col}{tex}{k}{tint}", f)
def m_paint(col, rough=.45, wear=.35):   # painted thing with small worn spots
    def f():
        n = N("paint"); co = n.obj(); a = n("TexNoise", Vector=co, Scale=14., Detail=8., Roughness=.65); w = n.math("MULTIPLY", n.rng(a, .60, .64), wear * 2, clamp=True); c = n.mix(n.rng(n("TexNoise", Vector=co, Scale=3., Detail=3.), .3, .7, 0, .25), lin(col), tuple(v * .55 for v in lin(col)[:3]) + (1,)); c = n.mix(w, c, lin("#7c5a40")); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=n.math("ADD", n.math("MULTIPLY", w, .3), rough), Coat_Weight=.15, Coat_Roughness=.2, Normal=n("Bump", Strength=.3, Distance=.003, Height=n.math("SUBTRACT", n("TexNoise", Vector=co, Scale=60., Detail=4.), n.math("MULTIPLY", w, .8)))))
    return once("paint" + col + str(wear), f)
def m_cloth(col): return once("cl" + col, lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin(col), Roughness=.8, Sheen_Weight=.4, Subsurface_Weight=.2, Subsurface_Radius=(1, 1, 1), Subsurface_Scale=.05, Normal=n("Bump", Strength=.4, Distance=.004, Height=n("TexNoise", Vector=n.obj(), Scale=26., Detail=5.)))))(N("cloth")))
def m_glow(col, k): return once(f"glow{col}{k}", lambda: (lambda n: n.end(n("Emission", Color=lin(col), Strength=k)))(N("glow")))
_MP = {}
def _map(f):   # the painted face: kept while it stays the same
    if f not in _MP:
        if len(_MP) > 5: _MP.clear()
        MK = np.asarray(Image.open(f).convert("RGB"), np.float32)[::-1] / 255; _MP[f] = MK, ndimage.gaussian_filter(MK[::2, ::2, 1], 5.5, truncate=3.), ndimage.gaussian_filter(MK[::2, ::2, 2], 3.5, truncate=3.)
    return _MP[f]
def head(h, M, R=.212, bc=None):
    fp = h["face"]; g = lambda k, d: fp.get(k) if fp.get(k) is not None else d; fn = h["maps"]
    MK, br, mo = _map(fn[1]); S = MK.shape[0]; smp = lambda A, u, v: ndimage.map_coordinates(A, [(v * .5 + .5) * len(A), (u * .5 + .5) * len(A)], order=1, mode="nearest")
    nr, ns = 420, 720; a = (np.linspace(0, 1, nr + 1)[1:] ** 1.0) * math.pi; b = np.arange(ns) / ns * 2 * math.pi; A_, B_ = np.meshgrid(a, b, indexing="ij"); D = np.stack([np.sin(A_) * np.cos(B_), np.sin(A_) * np.sin(B_), np.cos(A_)], -1).reshape(-1, 3); D = np.concatenate([[[0, 0, 1]], D]); u, v, z = D.T; F = (z > 0) * np.clip(z * 4, 0, 1); H = .040 * smp(br, u, v) - .055 * smp(mo, u, v)
    lx, ly = g("look", [0, 0]); W, Hh = g("ew", .118), g("eh", .195)
    for s in (-1, 1):
        x, y = s * .285 + lx, ly; lid = y + Hh * g("lid", .55); sl = s * g("slant", .30); r2 = ((u - x) / W) ** 2 + ((v - y) / Hh) ** 2; over = v - (lid + (u - x) * sl); eye = .052 * np.sqrt(np.clip(1 - r2 / 1.10, 0, 1)); q = ((u - x) / (W * 1.42)) ** 2 + ((v - y - .012) / (Hh * 1.26)) ** 2; ld = .092 * np.clip(1 - q, 0, 1) ** .55; k = np.clip(over / .014 + .5, 0, 1); k = k * k * (3 - 2 * k); H = np.maximum(H, 0) * 0 + H + np.where(r2 < 1.10, eye, 0) * (1 - k) + ld * k * (q < 1); lo = .020 * np.exp(-((r2 ** .5 - 1.12) / .10) ** 2) * (v < y) * (1 - k); H += lo
    P = D * (R * (1 + H * F))[:, None]; i0 = 1 + np.arange((nr - 1) * ns).reshape(nr - 1, ns); j = np.roll(i0, -1, 1); quads = np.stack([i0, i0 + ns, j + ns, j], -1).reshape(-1, 4); T = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]], np.stack([np.zeros(ns, int), 1 + np.arange(ns), 1 + (np.arange(ns) + 1) % ns], 1)]); uv = np.stack([u * .5 + .5, v * .5 + .5], 1); uv[z <= .02] = (.002, .002)
    n = N("face"); U = n("UVMap", {"uv_map": "u"}); c = n.tex(fn[0], U.outputs[0], 1, False, 0); mk = n("SeparateColor", i0=n.tex(fn[1], U.outputs[0], 1, True, 0)).outputs; e, b_, m_ = mk[0], mk[1], mk[2]; nz = n("Bump", Strength=.10, Distance=.0008, Height=n("TexNoise", Vector=n.obj(), Scale=420.)); inv = n.math("SUBTRACT", 1., n.math("MAXIMUM", e, n.math("MAXIMUM", b_, m_)))
    bs = n("BsdfPrincipled", Base_Color=c, Roughness=n.math("ADD", .05, n.math("MULTIPLY", n.math("SUBTRACT", 1., e), .36)), Subsurface_Weight=n.math("MULTIPLY", inv, .35), Subsurface_Radius=(1, .35, .25), Subsurface_Scale=.02, Coat_Weight=n.math("ADD", .12, n.math("MULTIPLY", e, .88)), Coat_Roughness=n.math("MULTIPLY", n.math("SUBTRACT", 1., e), .25), Normal=nz); n.end(bs)
    o = mesh("head", P, tri=T, mat=n.o, M=M, uv=uv)
    # brows: short real hairs
    rg = np.random.default_rng(4); ys, xs = np.nonzero(MK[..., 1] > .5); sel = rg.integers(0, len(xs), 1500); ux, vy = xs[sel] / S * 2 - 1, ys[sel] / S * 2 - 1; zz = np.sqrt(np.clip(1 - ux ** 2 - vy ** 2, .01, 1)); n0 = np.stack([ux, vy, zz], 1); sd = np.sign(ux - lx); f = np.stack([sd * .9, np.full_like(ux, (.32 + .25 * g("angle", .38)) if not g("worry", 0) else .05 - .28 * g("worry", 0)), np.zeros_like(ux)], 1); f -= n0 * (f * n0).sum(1)[:, None]; f /= np.linalg.norm(f, axis=1)[:, None]; L = (.010 + .008 * rg.random(len(ux)))[:, None]; t = np.linspace(0, 1, 5)[None, :, None]
    base = n0 * (R * (1 + .040 * smp(br, ux, vy)))[:, None]; Sx = base[:, None] + f[:, None] * L[:, None] * t + n0[:, None] * (.0045 * np.sin(t * 2.2) + .0005) + rg.normal(0, .0006, (len(ux), 1, 3)) * t; curves("brows", Sx, np.broadcast_to(.00075 * (1 - .8 * np.linspace(0, 1, 5)), Sx.shape[:2]).copy(), m_hair(*([bc] if bc else [])), M); return o
LOCKS = [[(-.10, .17, .10), (.0, .285, .13), (.17, .330, .07), .055], [(-.04, .19, .04), (.08, .300, .02), (.27, .315, -.06), .062], [(.08, .16, .08), (.17, .225, .05), (.275, .225, -.02), .048], [(.10, .13, -.06), (.21, .175, -.12), (.32, .150, -.20), .056], [(-.13, .13, .07), (-.15, .215, .09), (-.07, .270, .11), .042]]
def hair(M, n=2600, ncap=15000, thick=1.):
    rg = np.random.default_rng(7); m = 14; t = np.linspace(0, 1, m); ALL, RR = [], []
    def bez(a, b, c, t): a, b, c = map(np.array, (a, b, c)); q = 2 * b - (a + c) / 2; t = t[..., None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * q + t * t * c, 2 * (1 - t) * (q - a) + 2 * t * (c - q)
    for a, b, c, r in LOCKS:
        k = int(n * (r / .055) ** 2); t0 = rg.random(k) * .30; t1 = .72 + .30 * rg.random(k) ** .6; T = t0[:, None] + (t1 - t0)[:, None] * t; P, D = bez(a, b, c, T); D /= np.linalg.norm(D, axis=-1, keepdims=True); up = np.array([.2, .3, 1.]); X = np.cross(D, up); X /= np.linalg.norm(X, axis=-1, keepdims=True); Y = np.cross(D, X); cl = rg.integers(0, 26, k); ca = cl * 2.399; cr = np.sqrt((cl + .5) / 26); an = rg.random(k) * 6.283; ra = np.sqrt(rg.random(k)); ox = cr * np.cos(ca) + .24 * ra * np.cos(an); oy = cr * np.sin(ca) + .24 * ra * np.sin(an)   # small clumps
        w = r * 1.10 * np.where(T < .5, 1 - .5 * T, .75 * (1 - ((np.clip(T, .5, 1.02) - .5) / .5) ** 1.35) + .02); tw = .5 * T; ex, ey = ox[:, None] * np.cos(tw) - oy[:, None] * np.sin(tw), ox[:, None] * np.sin(tw) + oy[:, None] * np.cos(tw); ex = ex + .03 * np.sin(T * 9 + cl[:, None]); ALL.append(P + X * (ex * w)[..., None] + Y * (ey * w)[..., None]); RR.append(np.broadcast_to(.00062 * thick * (1 - .75 * t ** 2), T.shape))
    ce, ra = np.array([0, .070, -.030]), np.array([.206, .160, .196]) * 1.03; d = rg.normal(size=(ncap * 3, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = ce + d * ra; line = .118 + 1.05 * np.minimum(0, p[:, 2] - .02) + .10 * np.maximum(0, p[:, 2]) - .55 * np.maximum(0, np.abs(p[:, 0]) - .125); d = d[p[:, 1] > line - .004][:ncap]; k = len(d); L = .075 + .075 * rg.random(k); fl = np.array([.42, .34, -.72]) + rg.normal(0, .10, (k, 3)); fl += .22 * np.stack([np.sin(d[:, 0] * 14 + d[:, 1] * 9), np.cos(d[:, 2] * 12), np.zeros(k)], 1); S = [ce + d * ra]; q = d.copy()
    for i in range(m - 1):
        nn = q / ra; nn /= np.linalg.norm(nn, axis=1)[:, None]; f = fl - nn * (fl * nn).sum(1)[:, None]; f /= np.linalg.norm(f, axis=1)[:, None] + 1e-6; pt = q * ra + f * (L / m)[:, None]; q = pt / ra; q /= np.linalg.norm(q, axis=1)[:, None]; S.append(ce + q * (ra + .020 * math.sin((i + 1) / m * 2.4) + .004 * rg.random((k, 1))))
    ALL.append(np.stack(S, 1)); RR.append(np.broadcast_to(.00062 * thick * (1 - .7 * t ** 2), (k, m))); return curves("hair", np.concatenate(ALL), np.concatenate(RR), m_hair(), M)
def shrink(P, T, k): return P - normals(P, T) * k
# ---------- one moment of the film: characters and simple things. env(o) may take over a set piece by returning True
class Geo(dict):   # shapes are read from disk when they are needed
    def __init__(s, dir): s.dir = dir
    def __missing__(s, k):
        e = json.load(open(os.path.join(s.dir, "x", k + ".json"))); s[k] = v = (f32(e["p"]).reshape(-1, 3), u32(e["i"]) if "i" in e else None, f32(e["uv"]).reshape(-1, 2) if "uv" in e else None); return v
class Film:
    def __init__(s, dir): s.dir = dir; s.geo = Geo(dir); n = sorted((f for f in os.listdir(dir) if f.endswith(".json")), key=lambda f: float(f[:-5])); s.names = n; s.ts = [float(f[:-5]) for f in n]
    def frame(s, i):
        d = json.load(open(os.path.join(s.dir, s.names[i])))
        for h in d["head"]: h["maps"] = [os.path.join(s.dir, "x", m) for m in h["maps"]]
        for o in d["obj"]:
            if "map" in o["mat"]: o["mat"]["png"] = os.path.join(s.dir, "x", o["mat"]["map"] + ".png")
        return d
    def shape(s, o): P, I, uv = s.geo[o["g"]]; I = I if I is not None else np.arange(len(P)); return P, I.astype(np.int64)
KEYS = []   # (object, shape id) of the stiff parts, for motion blur
def camera(d, W, H, f=None, focus=None):
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(o); c.sensor_fit = "VERTICAL"; c.angle = math.radians(d["cam"]["fov"]); o.matrix_world = UP @ mat4(d["cam"]["m"]); c.clip_start = .02; c.clip_end = 6000; s = bpy.context.scene; s.camera = o; s.render.resolution_x, s.render.resolution_y = W, H
    if f: c.dof.use_dof = True; c.dof.aperture_fstop = f; c.dof.focus_distance = (Vector(focus) - o.matrix_world.translation).length; c.dof.aperture_blades = 7
    return o
def fuzz(P, T, M, col, n, L, r, seed=5, curl=0.):   # short hair that grows on a drawn hair shape and falls down
    rg = np.random.default_rng(seed); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; nn = np.cross(b - a, c - a); A = np.linalg.norm(nn, axis=1); i = rg.choice(len(T), n, p=A / A.sum()); u, v = rg.random(n), rg.random(n); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; q = a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None]; k = nn[i] / (A[i][:, None] + 1e-12)
    d = np.stack([.35 * np.sin(q[:, 1] * 30), np.full(n, -1.), .25 * np.cos(q[:, 0] * 25) - .35], 1) + rg.normal(0, .16, (n, 3)); d -= k * (d * k).sum(1)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6; s = np.cross(k, d); m = 7; t = np.linspace(0, 1, m)[None, :, None]; ln = (L * (.6 + .7 * rg.random(n)))[:, None, None]; ph_ = rg.random(n)[:, None, None] * 6.283
    S = q[:, None] + d[:, None] * ln * t + k[:, None] * (.10 * L * np.sin(t * 3.0) + .0012) + curl * (s[:, None] * np.sin(t * 9 + ph_) + k[:, None] * (1 + np.cos(t * 9 + ph_)) * .7) * t; return curves("hair", S, np.broadcast_to(r * (1 - .7 * t[..., 0] ** 2), (n, m)), m_hair(col), M)
def m_weave(col, k=420., rough=.85):   # cotton or linen clothes in one colour
    return once(f"weave{col}{k}", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n.math("MULTIPLY", n("TexNoise", Vector=n.obj(), Scale=9., Detail=5.).outputs[0], .35), lin(col), tuple(v * .55 for v in lin(col)[:3]) + (1,)), Roughness=rough, Sheen_Weight=.35, Sheen_Roughness=.4, Normal=n("Bump", Strength=.28, Distance=.0012, Height=n("TexWave", {"bands_direction": "DIAGONAL"}, Vector=n.obj(), Scale=k, Distortion=1.).outputs[1], Normal=n("Bump", Strength=.45, Distance=.012, Height=n("TexNoise", Vector=n.obj(), Scale=7., Detail=4., Distortion=.8).outputs[0])))))(N("weave")))
HELD = {}   # filled by sets.py: how to paint pictures and flames in a hand
def held(fm, d):   # papers, cups with a face, the burning match
    HELD["lit"] = []
    for o in d["obj"]:
        m = o["mat"]
        if not o.get("act") or m["k"] != "flat" or m.get("nd"): continue
        mt = HELD["mat"](m)
        if mt is None: continue
        P, I = fm.shape(o); M = UP @ mat4(o["m"]); q = mesh("held", P, tri=I.reshape(-1, 3), mat=mt, M=M, uv=fm.geo[o["g"]][2] if m.get("map") else None, smooth=not m.get("map")); KEYS.append((q, o["g"]))
        if not m.get("map"): q.visible_shadow = False; HELD["lit"].append((m["c"], q.matrix_world @ Vector(P.mean(0).tolist())))
def person(fm, d, skip):   # June and the people of the town
    for h in d["head"]:
        if h["id"] in skip: continue
        L = [o for o in d["obj"] if (o.get("act") or {}).get("id") == h["id"] and o["mat"]["k"] == "toon"]; f = next((i for i, o in enumerate(L) if o["mat"].get("face")), None)
        if f is None: continue
        sk = L[f]["mat"]["c"]; hc = None; june = h["look"] == "june"
        for i, o in enumerate(L):
            if i == f: continue
            c = o["mat"]["c"]; P, I = fm.shape(o); P, T = weld(P, I); M = UP @ mat4(o["m"])
            if i == f + 1 and len(P) > 2000:
                hc = lin(c); col = (*[max(.004, v * .55) for v in hc[:3]], 1); hc = col; P = relax(P, T, 3); ob = mesh("a", shrink(P, T, .006), tri=T, mat=once("scalp" + c, lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=col, Roughness=.6)))(N("scalp"))), M=M); KEYS.append((ob, o["g"])); q = fuzz(P, T, M, col, 26000 if june else 11000, .045, .0007 if june else .0010, curl=.006 if june or h["look"] == "folk1" else 0.); KEYS.append((q, o["g"])); continue
            if c == sk: mt = m_skin(c); P = relax(P, T, 2)
            elif i < 5 or len(P) < 700: mt = m_weave(c); P = relax(P, T, 4) if len(P) > 4000 else P
            elif c == "#fffaf0": mt = m_leather("#d8d2c4")
            else: mt = m_leather(c)
            KEYS.append((mesh("a", P, tri=T, mat=mt, M=M), o["g"]))
        n0 = set(bpy.data.objects); head(h, UP @ mat4(h["m"]), bc=hc); KEYS.extend((q, "head" + h["id"]) for q in set(bpy.data.objects) - n0)
def actor(fm, d):
    KEYS.clear(); W_ = {h["id"] for h in d["head"] if h["look"] == "wexby"}; person(fm, d, W_); held(fm, d)
    for o in d["obj"]:
        a = o.get("act"); m = o["mat"]
        if not a or a["id"] not in W_: continue
        if m["k"] != "toon" or m.get("face"): continue
        P, I = fm.shape(o); P, T = weld(P, I); M = UP @ mat4(o["m"]); c = m["c"]; big = len(P) > 1500
        if c == "#2a2c3d":
            isHair = abs(o["m"][13] - next(h for h in d["head"] if h["id"] == a["id"])["m"][13]) < 1e-3 and o["m"][13] > .5; P = relax(P, T, 5 if not isHair else 3)
            if isHair: P = shrink(P, T, .007); mt = once("scalp", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.008, .008, .012, 1), Roughness=.6)))(N("scalp")))
            else: mt = m_wool()
        elif c == "#fbf7f4": mt = m_skin(c); P = relax(P, T, 2)
        elif c == "#ffffff": mt = m_cotton(); P = relax(P, T, 2) if big else P
        elif c == "#41455f": mt = once("satin", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin("#1b1c28"), Roughness=.32, Sheen_Weight=.6, Coat_Weight=.2, Coat_Roughness=.3, Normal=n("Bump", Strength=.2, Distance=.0006, Height=n("TexWave", {"bands_direction": "DIAGONAL"}, Vector=n.obj(), Scale=240.).outputs[1]))))(N("satin")))
        elif c == "#ee2f3c": mt = m_silk() if len(P) > 700 else m_leather("#9a1420")
        elif c == "#1f2030": mt = m_leather(); P = relax(P, T, 2)
        elif c == "#6b3a2a": mt = m_leather("#4a2014"); P = relax(P, T, 2)
        elif c == "#c98a4b": mt = m_wood("#a9673a", "oak_wood_planks", 2.2, .6, .5, .1)
        elif c in ("#7f8bb3", "#e4e9f7"): mt = m_steel("#7d8597" if c[1] == "7" else "#c4cad8")
        elif c == "#8d92b8": mt = m_leather("#15151c")
        else: mt = m_paint(c)
        hard = c in ("#7f8bb3", "#e4e9f7"); ob = mesh("a", P, tri=T, mat=mt, M=M, smooth=True, sharp=30 if hard else None)
        KEYS.append((ob, o["g"]))
        if hard: b = ob.modifiers.new("b", "BEVEL"); b.width = .0035; b.segments = 3; b.limit_method = "ANGLE"
        if c == "#41455f": q = ob.modifiers.new("s", "SOLIDIFY"); q.thickness = .004; q.offset = 1
    for h in [h for h in d["head"] if h["id"] in W_]: M = UP @ mat4(h["m"]); n0 = set(bpy.data.objects); head(h, M); h["look"] in ("wexby",) and hair(M); KEYS.extend((q, "head" + h["id"]) for q in set(bpy.data.objects) - n0)
def area(name, at, to, size, col, W, spread=None, shape="DISK"):
    l = bpy.data.lights.new(name, "AREA"); l.shape = shape; l.size = size; l.color = col; l.energy = W; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    if spread: l.spread = spread
    o.visible_camera = False; return o
def world(hdri, rot=0, light=1., show=1., res="2k", tint=(1, 1, 1, 1), sat=1.):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; n = N("", w); mp = n("Mapping", Vector=n("TexCoord").outputs["Generated"], Rotation=(0, 0, rot)); e = n("TexEnvironment", {"image": img(ph(hdri, "hdri", res, "hdr"))}, Vector=mp); c = n("HueSaturation", Saturation=sat, Color=n.mix(1., e.outputs[0], tint, "MULTIPLY")); lp = n("LightPath").outputs["Is Camera Ray"]; n.end(n("Background", Color=c, Strength=n.math("ADD", light, n.math("MULTIPLY", lp, show - light)))); return n
def settings(samples=64, threads=0, look="AgX - Medium High Contrast", ev=0., bloom=.5, gpu=None):
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 3; c.volume_bounces = 0; c.transparent_max_bounces = 10; c.sample_clamp_indirect = 8; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 1.; s.view_settings.view_transform = "AgX"; s.view_settings.look = look; s.view_settings.exposure = ev; s.render.use_persistent_data = True
    if threads: s.render.threads_mode = "FIXED"; s.render.threads = threads
    if gpu:
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = gpu; p.get_devices()
        if not any(x.type == gpu for x in p.devices): raise SystemExit(f"NO GPU: Blender finds no {gpu} card on this computer")
        [setattr(x, "use", x.type != "CPU") for x in p.devices]; c.device = "GPU"; c.denoising_use_gpu = True   # the better cleaner, on the card: needed when there are few samples
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()
