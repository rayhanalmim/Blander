"""Space scenes of film 2 in Blender. python hiccup/space.py DUMP_FOLDER SKY_FOLDER OUT_FOLDER W H SAMPLES [times]   (stills for the look)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../cine")); from sets import *; import post
SRC, SKY, OUT, W, H, SM = sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:7]); ONLY = [float(x) for x in sys.argv[7:]]; os.makedirs(OUT, exist_ok=True)
def picture(name):   # a calculated picture with real brightness
    a = np.load(f"{SKY}/{name}.npy").astype(np.float32); h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, float_buffer=True, alpha=False); im.colorspace_settings.name = "Non-Color"; q = np.ones((h, w, 4), np.float32); q[..., :3] = a[::-1]; im.pixels.foreach_set(q.ravel()); im.pack(); return im
def glowpic(im, k):   # adds its light, black is empty
    n = N("sky" + im.name); t = n("TexImage", {"image": im, "extension": "CLIP"}, Vector=n("TexCoord").outputs["UV"]); return n.end(n("AddShader", i0=n("Emission", Color=t.outputs[0], Strength=k), i1=n("BsdfTransparent")))
def card(name, im, at, X, Y, k): P = [at - X - Y, at + X - Y, at + X + Y, at - X + Y]; o = mesh(name, [tuple(p) for p in P], F=[[0, 1, 2, 3]], mat=glowpic(im, k), uv=[[0, 0], [1, 0], [1, 1], [0, 1]], smooth=False); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def stars(k, many=1., base=(0, 0, 0)):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; n = N("", w); d = n("TexCoord").outputs["Generated"]; c = None
    for s_, r_, p_ in ((130., .055, 6.), (62., .030, 3.)):
        v = n("TexVoronoi", {"feature": "F1"}, Vector=d, Scale=s_); b = n.math("POWER", n.xyz(v.outputs["Color"])[0], p_ / many); q = n.math("MULTIPLY", n.rng(v.outputs["Distance"], r_, 0., 0., 1.), b); q = n.math("MULTIPLY", q, 9. * k); e = n.mix(n.xyz(v.outputs["Color"])[1], (1., .72, .50, 1), (.62, .78, 1., 1)); e = n("VectorMath", {"operation": "SCALE"}, i0=e, Scale=q).outputs[0]; c = e if c is None else n("VectorMath", {"operation": "ADD"}, i0=c, i1=e).outputs[0]
    lp = n("LightPath").outputs["Is Camera Ray"]; n.end(n("Background", Color=n("VectorMath", {"operation": "ADD"}, i0=c, i1=base), Strength=lp))
def bubble(at, r, k=1.):   # the small ball of cafe air: only its edge can be seen
    n = N("bubble"); f = n.math("POWER", n("LayerWeight", Blend=.5).outputs["Facing"], 13.); f = n.math("MULTIPLY", f, n.math("ADD", .08, n.rng(n("TexNoise", Vector=n.obj(), Scale=1.1, Detail=4., Distortion=1.).outputs[0], .35, .68))); m = n.end(n("AddShader", i0=n("BsdfTransparent"), i1=n("Emission", Color=(1., .78, .50, 1), Strength=n.math("MULTIPLY", f, .42 * k))))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=r, location=at); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.visible_shadow = False
def seat(fm, d):   # everything that is not Wexby: the cafe chair
    for o in d["obj"]:
        if o.get("act") or o["mat"]["k"] != "toon": continue
        P, I = fm.shape(o); M = UP @ mat4(o["m"]); q = mesh("chair", P, tri=I.reshape(-1, 3), mat=m_paint("#e0a01c", .38, .30), M=M, smooth=True, sharp=30); b = q.modifiers.new("b", "BEVEL"); b.width = .009; b.segments = 3; b.limit_method = "ANGLE"
clear(); settings(SM, look="AgX - High Contrast", ev=.35); sc = bpy.context.scene; sc.render.image_settings.file_format = "PNG"; fm = Film(SRC)
for i, t in enumerate(fm.ts):
    d = fm.frame(i); place = d["post"].get("place")
    if not place or (ONLY and min(abs(t - x) for x in ONLY) > .02): continue
    clear(); settings(SM, look="AgX - High Contrast", ev=.35); sc = bpy.context.scene; sc.render.image_settings.file_format = "PNG"; hd = (UP @ mat4(d["head"][0]["m"])).translation; cam = camera(d, W, H, 4., hd); cm = cam.matrix_world.copy(); F = cm.translation; fw = -Vector((cm[0][2], cm[1][2], cm[2][2])); rt = Vector((cm[0][0], cm[1][0], cm[2][0])); up = Vector((cm[0][1], cm[1][1], cm[2][1])); tn = math.tan(cam.data.angle / 2)
    HELD["lit"] = []; actor(fm, d); seat(fm, d); body = Vector((hd.x, hd.y, .72)); view = lambda x, y, z: F + (fw + rt * x * tn * W / H + up * y * tn) * z   # a point by its place in the picture
    if place == "nowhere":
        stars(0.); g = picture("galaxy"); rg = np.random.default_rng(12)   # the last far galaxies on one side, on the other side nothing at all
        for j in range(150):
            x = 1.12 - 2.25 * (rg.random() ** 1.9); x = -x; u_ = rg.normal(size=3); u_ /= np.linalg.norm(u_); n_ = Vector(u_); X = (rt - n_ * rt.dot(n_)).normalized(); r = 200 * tn * (.008 + .085 * rg.random() ** 7); fade = max(0., min(1., (.75 - x) / 1.5)); card(f"g{j}", g, view(x, rg.uniform(-1.05, 1.05), 200 + j * .2), X * r, n_.cross(X) * r, .16 + 1.1 * fade * rg.random())
        area("key", hd - fw * 1.6 - rt * 2.2 + up * 1.7, hd, 1.4, (1, .78, .54), 120); area("rim", hd + fw * 1.6 + rt * 1.5 + up * 1.1, hd - up * .3, .8, (.38, .55, 1), 190); area("rim2", hd + fw * 1.5 - rt * 1.7 + up * .2, body, .9, (.50, .42, 1), 90); area("fill", hd - fw * 3 + rt * 2, body, 2.5, (.45, .55, 1), 14); bubble(body, 1.22)
    if place == "hole":
        stars(0.); X = rt * 200 * tn * W / H * 1.36; Y = X.length * 9 / 16 * up; card("hole", picture("hole"), view(.30, .06, 200), X, Y, 1.35); q = hd + rt * 2.6 + fw * 2.0 + up * .2; area("disk", q, hd - up * .25, 2.2, (1, .44, .12), 170); area("disk2", hd + rt * 2.6 - fw * .9 - up * .4, body, 1.6, (1, .55, .22), 48); area("fill", hd - fw * 2.6 - rt * 1.9 + up * .8, hd, 2., (.62, .66, 1), 75); area("rim", hd + fw * 1.2 - rt * 1.6 + up * .9, hd, .6, (.35, .50, 1), 80); bubble(body, 1.22, .8)
    if place == "galaxy":
        stars(.10, .5); n_ = (-fw * .42 + up * .90 + rt * .10).normalized(); X = (rt - n_ * rt.dot(n_)).normalized(); Y = n_.cross(X); r = 200 * tn * W / H * .93; card("gal", picture("galaxy"), view(.08, .20, 200), X * r, Y * r, 1.5); area("glow", hd + fw * 2.6 + rt * .4 + up * 1.2, hd - up * .2, 3., (.72, .80, 1), 330); area("warm", hd + fw * 1.2 + rt * 2.2 + up * .3, body, 1.2, (1, .74, .48), 90); area("key", hd - fw * 2.2 - rt * 1.4 + up * 1.2, hd, 2., (.78, .82, 1), 70); bubble(body, 1.22)
    f = f"{OUT}/{place}.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True);
    from PIL import Image as I_; a = np.asarray(I_.open(f).convert("RGB"), np.float32) / 255; I_.fromarray((post.finish(a, bloom=.7, vig=.35, grain=.004) * 255 + .5).astype(np.uint8)).save(f.replace(".png", ".jpg"), quality=95); print(place, flush=True)
