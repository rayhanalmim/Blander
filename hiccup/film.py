# Draws film 2 with Blender, one picture for each moment in a folder made by cine/dump.js. Stops and continues: finished pictures are kept.
#   python hiccup/film.py dump_folder out_folder width height samples [part/parts] [GPU: OPTIX or CUDA, - for none] [only these times]
#   needs: HIC_MODELS (Poly Haven models), HIC_MPFB (mpfb.zip), HIC_SKY (hole.npy, galaxy.npy)
import sys, os, json, time, math, glob; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, HERE + "/../cine")
from places import *; import places as pl_, world as wd, far, post; from far import *; from bl import _m
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1:]; SRC, OUT, W, H, SM = A[0], A[1], int(A[2]), int(A[3]), int(A[4]); PART = [int(x) for x in (A[5] if len(A) > 5 else "0/1").split("/")]; GPU = A[6] if len(A) > 6 and A[6] != "-" else None; ONLY = [float(x) for x in A[7:]]; os.makedirs(OUT, exist_ok=True)
clear(); settings(SM, gpu=GPU); sc = bpy.context.scene; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.compression = 0; sc.render.resolution_percentage = int(os.environ.get("CINE_SIZE", 100)); sc.cycles.blur_glossy = 1.; exec(os.environ.get("HIC_TRY", "")); pp.start(os.environ["HIC_MPFB"]); fm = Film(SRC); TAB = {}; NOW = dict(key=None, keep=set())
if os.environ.get("HIC_THREADS"): sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ["HIC_THREADS"])
for f in glob.glob(SRC + "/x/cams-*.json"):
    for t, sh, m, fov in json.load(open(f)): TAB.setdefault(sh, []).append((t, m, fov))
REAL = {"cafe": lambda d: (wd.cafe(), pl_.frontwall()), "street": lambda d: wd.street(), "field6": lambda d: pl_.fields(), "beach": pl_.coast, "sea": pl_.sea, "farm": lambda d: pl_.farm(), "dino": lambda d: pl_.cretaceous(), "dust": lambda d: pl_.young(), "grid": lambda d: pl_.studio(), "paper": lambda d: pl_.desk()}
SITTERS = dict(tom=(.4, 1.1), ella=(-.3, 1.4), rosa=(.2, .9), ben=(0., 1.2))
def mem(): return "%.1f GB" % (int(open("/proc/self/statm").read().split()[1]) * 4096 / 1e9) if os.path.exists("/proc/self/statm") else "?"
def tidy():   # gives memory that is not needed any more back to the computer (Linux; Windows does it alone)
    try: import ctypes; ctypes.CDLL("libc.so.6").malloc_trim(0)
    except Exception: pass
def count(): return {k: len(getattr(bpy.data, k)) for k in ("meshes", "materials", "images", "worlds", "lights", "cameras", "hair_curves", "curves", "objects", "textures", "node_groups", "actions")}
def folks(): return {o for P in pp.ALL.values() for o in P["all"]}
def wipe(keep):   # away with everything of the last picture, also its paints: the memory must not grow
    p = folks(); drop([o for o in bpy.data.objects if o not in keep and o not in p])
    for L in (bpy.data.materials, bpy.data.meshes, bpy.data.worlds, bpy.data.images): [L.remove(x) for x in list(L) if x.users == 0 and x.name not in ("Render Result", "Viewer Node")]
def clocks(t):
    for v in list(TIMES):
        try: v.outputs[0].default_value = t
        except ReferenceError: TIMES.remove(v)
def build(d, C, fov):   # a new place
    p = d["post"]; pl = p["place"]; key = pl if pl in REAL and pl != "sea" else (pl, d["shot"])
    if key == NOW["key"]: return
    wipe(set()); [pp.show(P, False) for P in pp.ALL.values()]; NOW["key"] = key; NOW["guests"] = []
    if pl in REAL: sc.view_settings.look = "AgX - Medium High Contrast" if pl != "dust" else "AgX - High Contrast"; sc.view_settings.exposure = .15; REAL[pl](d); NOW["guests"] = [i for i, P in pp.ALL.items() if P["on"]]; NOW["door"] = [o for o in bpy.data.objects if o.name.startswith("doorwall")]
    else: sc.view_settings.look = "AgX - High Contrast"; sc.view_settings.exposure = .35 if pl != "clouds" else -.1; backdrop(d, pl, C, math.tan(math.radians(fov) / 2), W / H)
    for x in NOW["guests"]: P = pp.ALL[x]; P["seat"] = (P["rig"].location.copy(), P["rig"].rotation_euler.copy())
    bpy.context.view_layer.update(); NOW["keep"] = set(bpy.data.objects)
def cast(p, t):   # everybody but Wexby: who is in the picture, where, and how
    on = set()
    for id, x, z, rz, ps, k, md, y in p.get("cast", []): on.add(id); wd.folk(id, (x, -z, y), rz, None, wd.POSE[ps], 1., k, **md)
    for id, P in pp.ALL.items():
        if id in NOW["guests"] and id not in on:   # guests breathe and look around a little
            if not P["on"]: pp.show(P, True)
            a, b = SITTERS.get(id, (0, 1)); pp.turn(P, "head", 6 + 4 * math.sin(t * b + a * 9), 14 * math.sin(t * b * .53 + a * 5), 4 * math.sin(t * b * .7)); pp.turn(P, "spine03", 1.5 * math.sin(t * 1.7 + a * 7), 0, 0)
        elif id not in on and P["on"]: pp.show(P, False)
    bpy.context.view_layer.update(); return [((lambda r: r.matrix_world @ r.pose.bones["head"].head)(pp.ALL[i]["rig"]) + Vector((0, 0, .13)), i) for i in on]
def others(d):   # arrows and drawings of the shot list
    for o in d["obj"]:
        m = o["mat"]
        if o.get("act") or m.get("ov") or m.get("c") == "#e0a01c" or m["k"] not in ("toon", "flat"): continue
        P, I = fm.shape(o); M = UP @ mat4(o["m"])
        if m.get("map"): mesh("drawn", P, tri=I.reshape(-1, 3), mat=m_picture(m), M=M, uv=fm.geo[o["g"]][2], smooth=False)
        else: c = m["c"]; q = mesh("arrow", P, tri=I.reshape(-1, 3), M=M, smooth=False, mat=plain_(c, .7) if c == "#efe6d0" else once("arr" + c, lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin(c), Roughness=.3, Coat_Weight=.6, Emission_Color=lin(c), Emission_Strength=.9)))(N("arrow")))); b = q.modifiers.new("b", "BEVEL"); b.width = .02; b.segments = 3; b.limit_method = "ANGLE"
def frame(i):
    t = fm.ts[i]; dict.clear(fm.geo); d = fm.frame(i); d["t"] = t; p = d["post"]; pl = p["place"]; L = sorted(TAB[d["shot"]], key=lambda e: e[0]); real = pl in REAL; d["head"] = [h for h in d["head"] if h["look"] == "wexby" and h["m"][12] > -50]; d["obj"] = [o for o in d["obj"] if o["m"][12] > -50]
    build(d, UP @ mat4(L[-1][1]), L[-1][2]); wipe(NOW["keep"]); KEYS.clear(); HELD["lit"] = []; heads = cast(p, t); C = UP @ mat4(d["cam"]["m"]); ci = C.inverted(); tn = math.tan(math.radians(d["cam"]["fov"]) / 2)
    if d["head"]: heads.append(((UP @ mat4(d["head"][0]["m"])).translation, "wexby"))
    best = None
    for q, id in heads:   # who is the picture about? The one near the middle and near to us
        v = ci @ q
        if v.z < -.2 and abs(v.x / -v.z) < tn * W / H and abs(v.y / -v.z) < tn * 1.15: s_ = -v.z * (1 + 1.2 * abs(v.x / v.z)) * (1 if id in ("wexby", "june") else 1.6); best = min(best or (1e9, None), (s_, q), key=lambda e: e[0])
    hd = best[1] if best else None; dist = (hd - C.translation).length if best else 9.; cam = camera(d, W, H, (3.4 if dist < 5 else 5.6) if hd is not None and pl not in ("edge", "grid", "paper") else None, hd); cam.data.clip_end = 40000; cam.data.clip_start = .05 if not real else .03
    if d["head"]:
        st = [o for o in d["obj"] if o["mat"].get("c") == "#eaf7ff"]; wd.wexby(fm, d, cam, t); wh = (UP @ mat4(d["head"][0]["m"])).translation; bpy.context.view_layer.update()
        ff = ((UP @ mat4(d["head"][0]["m"])).to_3x3() @ Vector((0, 0, 1))).normalized()
        if (wh - C.translation).length < .95 and ff.dot(-Vector(C.col[2][:3])) > .3:   # we look with his eyes: his own head must not be in the way
            cam.data.dof.use_dof = False; p["pov"] = 1
            for o in [o for o in bpy.data.objects if o not in NOW["keep"] and o not in folks() and o.type in ("MESH", "CURVES")]:
                q = o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8); m_ = o.data.materials[0].name if o.data.materials and o.data.materials[0] else ""
                if o.name.split(".")[0] in ("head", "brows", "hair") or ((q - wh).length < .33 and o.name.split(".")[0] == "a") or "silk" in m_: o.hide_render = True
    others(d); [pl_.prop(*q, t) for q in p.get("props", [])]
    if real:
        if pl == "cafe":
            if p.get("door"): a = p.get("swing"); pl_.swing(-.05 if a is None else -.05 - 1.15 * math.exp(-a * .9) * math.cos(a * 3.2) if a > .05 else -1.2)
            if p.get("pay"): pl_.pay(p["pay"], p.get("left"), cam, t)
            for id, x, z, rz, ps, *_ in p.get("cast", []):
                if id == "june" and ps in ("drink", "wide", "feet"): pl_.mug(pp.ALL["june"])
        if pl == "farm": k = p.get("tree", 1.); [setattr(o, "matrix_world", o.matrix_world @ Matrix.Scale(.75 * k, 4)) for o in put("island_tree_01", (5.6, 8.4, 0), 40, 1.)]
        if pl == "dino": r = p.get("rise", 0); pl_.dinosaur((-9.5, 12.5, -.35), -.32, .82, r, t); [setattr(o, "name", "far") for o in []]
        if hd is not None and pl not in ("paper", "grid"):
            j = best and any(id != "wexby" and (q - hd).length < 1e-6 for q, id in heads); beauty(cam, hd, key=(1, .87, .70), rim=(1, .86, .62), W=(.75 if j else .9) if dist < 3.2 else 1.35, side=-1)
        if pl == "grid": f = hd if hd is not None else Vector((0, 0, .9)); fw = -Vector(C.col[2][:3]); rt = Vector(C.col[0][:3]); up = Vector(C.col[1][:3]); [area(f"l{j}", f + rt * a + up * b - fw * c, f, sz, col, w) for j, ((a, b, c), col, w, sz) in enumerate(LIGHT["grid"])]
    else:
        fw = -Vector(C.col[2][:3]); rt = Vector(C.col[0][:3]); up = Vector(C.col[1][:3]); moving(p, UP @ mat4(d["cam"]["m"]), tn, W / H, t)
        f = hd if hd is not None else (heads[-1][0] if heads else Vector((.1, 0, 1.08))); side = -1 if pl == "hole" and p.get("hx", 1) < -.1 else 1
        for j, ((a, b, c), col, w, sz) in enumerate(LIGHT[pl]): area(f"l{j}", f + rt * a * side + up * b - fw * c, f - up * (.25 if j else 0), sz, col, w * (.38 if p.get("pov") and pl == "earth2" else 1.))
        if pl == "cover": [setattr(bpy.data.objects[k], "visible_glossy", False) for k in ("l0", "l3") if k in bpy.data.objects]; cam.data.dof.aperture_fstop = 22.   # no lamps in his eyes, and the Earth is sharp
        body = Vector((0 if p.get("nob") else f.x * .5, 0, .74)); b = p.get("bub") or [1.22, .8 if pl != "edge" else 3.]
        if (d["head"] or p.get("nob")) and pl != "clouds" and b[1] > .01: bubble(body if len(b) < 3 else Vector((f.x * .5, 0, b[2])), b[0], round(b[1], 1))
        if d["head"] and pl != "clouds" and b[1] > .01 and dist < 9:   # dust and crumbs of the cafe still hang in his air
            rg = np.random.default_rng(12); mt = once("mote", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.85, .62, .36, 1), Roughness=.7, Emission_Color=(1, .74, .42, 1), Emission_Strength=.35)))(N("mote"))); c_ = body if len(b) < 3 else Vector((f.x * .5, 0, b[2]))
            for j in range(54): v = Vector(rg.normal(size=3)).normalized() * b[0] * .94 * rg.random() ** .4; w = rg.uniform(.1, .5); v = v + Vector((math.sin(t * w + j), math.cos(t * w * .8 + 2 * j), math.sin(t * w * .6 + 3 * j))) * .05; ball("mote", c_ + v, (.0022, .0034, .0060)[j % 3 if j % 9 else 2], mt, 8)
        if pl == "edge": n = N("lamp"); hidden(ball("lamp", body, 1.2, n.end(n("AddShader", i0=n("BsdfTransparent"), i1=n("Emission", Color=(1, .66, .34, 1), Strength=n.math("MULTIPLY", n.math("POWER", n.math("SUBTRACT", 1., n("LayerWeight", Blend=.5).outputs["Facing"]), 3.), .06)))), 48))
        k = p.get("trail")
        if k:   # his way: straight behind the chair, every step double
            g = m_glow("#ffd23f", 3.); y, s_ = .55, .5; j = 0
            while y < 900 and j < 11: q = min(1., max(0., k * 11 - j)); q > .02 and hidden(box("trail", (-.035 * (1 + j * .35), y, .035), (.035 * (1 + j * .35), y + s_ * .82 * q, .04), g)); y += s_; s_ *= 2; j += 1
            if p.get("trailhome") and k > .9: cards("homelight", blob(3.), [(Vector((0, 60, 1.2)), rt * 5.0, up * 5.0, (1., .66, .26)), (Vector((0, 60, 1.2)), rt * 1.4, up * 1.4, (3., 2.4, 1.5))], 1.6 * (.9 + .1 * math.sin(t * 5)))
    k = p.get("drops")
    if k:   # coffee that is not in a cup any more
        rg = np.random.default_rng(6); a = t - (9.91 if t < 20 else 47.3 if t < 50 else 58.37); m = once("drops", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.16, .055, .015, 1), Roughness=.08, Coat_Weight=1.)))(N("coffee")))
        for j in range(16): v = rg.normal(size=3); r = .010 + .030 * rg.random() ** 2; q = Vector((-.05, -.40, .84)) + Vector(v) * (.05 + (.16 if k == 1 else .10) * (1 - math.exp(-a * 1.6)) + .02 * a) + Vector((0, 0, (.10 if k == 1 else .22) * a * rg.random())); o = ball("drop", q, r, m, 24); w = .22 * math.sin(a * (9 + 5 * rg.random()) + j); o.scale = (1 + w, 1 - w * .5, 1 - w * .5)
    for L in p.get("splash", []):   # only for the picture on YouTube: coffee flies out of the cup in one long wobbly string. Points as in the shot list: x, y, z, thick
        mb = bpy.data.metaballs.new("splash"); mb.resolution = mb.render_resolution = .006; mb.threshold = .35; o = bpy.data.objects.new("splash", mb); sc.collection.objects.link(o)
        for x, y, z, r in L: e = mb.elements.new(); e.co = (x, -z, y); e.radius = r * 1.75; e.stiffness = 2.
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.metaballs.remove(mb); me.materials.clear(); me.materials.append(once("coffeefly", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.105, .030, .007, 1), Roughness=.10, Coat_Weight=1., Subsurface_Weight=.15, Subsurface_Radius=(.9, .3, .1), Subsurface_Scale=.02)))(N("coffeefly")))); [setattr(f, "use_smooth", True) for f in me.polygons]; sc.collection.objects.link(bpy.data.objects.new("splash", me))
    clocks(t)
    sc.render.use_motion_blur = False; sc.cycles.seed = i; sc.frame_set(10); return t, d
def last(raw, fn, d, i):   # the last touch, then the words on top: they stay sharp
    p = d["post"]; a = np.asarray(Image.open(raw).convert("RGB").resize((W, H), Image.LANCZOS), np.float32) / 255; real = p["place"] in REAL; a = post.finish(a, **(dict(bloom=.5, vig=.30, grain=.004) if real else dict(bloom=.7, vig=.35, grain=.004)), seed=i); r = p.get("ring"); s_ = p.get("sepia", 0); sw = p.get("sweep", 0)
    if r and 0 <= r[2] < .7: a = warp(a, *r)
    if p.get("lens"): yy, xx = np.mgrid[0:H, 0:W]; q = np.hypot((xx - W / 2) / (W * .56), (yy - H / 2) / (H * .60)); a = a * np.clip((1.02 - q) / .16, 0, 1)[..., None] + (np.exp(-((q - .97) / .018) ** 2) * .55)[..., None] * np.array([1., .70, .34], np.float32)
    if sw and sw < 1: a = a * (.94 + .06 * math.sin(d["t"] * 8))   # slow and soft: never flash more than 3 times in a second
    if s_ > .01: a = old(a, s_, d["t"])
    for o in d["obj"]:
        m = o["mat"]
        if m.get("ov") and "png" in m and os.path.exists(m["png"]): b = np.asarray(Image.open(m["png"]).convert("RGBA").resize((W, H), Image.LANCZOS), np.float32) / 255; a = np.clip(a, 0, 1) * (1 - b[..., 3:]) + b[..., :3] * b[..., 3:]
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(fn + ".tmp.jpg", quality=95); os.replace(fn + ".tmp.jpg", fn); os.remove(raw)
if __name__ == "__main__":
    PR = None
    if os.environ.get("HIC_PROF"): import cProfile, pstats; PR = cProfile.Profile()
    from concurrent.futures import ThreadPoolExecutor; pool = ThreadPoolExecutor(1); jobs = []; made = 0; more = int(os.environ.get("CINE_MORE", 0)); FPS = 24
    todo = [i for i in range(len(fm.ts)) if i % PART[1] == PART[0] and not (ONLY and min(abs(fm.ts[i] - x) for x in ONLY) > .021)]
    if os.environ.get("HIC_SORT"): pk = {i: str(fm.frame(i)["post"]["place"]) for i in todo}; todo.sort(key=lambda i: (pk[i], i))
    for i in todo:
        fn = f"{OUT}/{round(fm.ts[i] * 24):06d}.jpg"
        if os.path.exists(fn): continue
        if os.environ.get("HIC_SHARE"):   # several workers on one list: the first one takes the picture
            try: os.close(os.open(fn + ".take", os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
        if more and made >= more: made = -1; break
        made += 1; a = time.time()
        try: t, d = PR.runcall(frame, i) if PR and made > 1 else frame(i)
        except Exception as e:
            import traceback; print("FAILED", fm.ts[i], traceback.format_exc()[-600:], flush=True); continue
        b = time.time(); raw = f"{OUT}/raw{os.getpid()}_{made}.png"; sc.render.filepath = raw; bpy.ops.render.render(write_still=True); tidy(); jobs.append(pool.submit(last, raw, fn, d, i)); len(jobs) > 2 and jobs.pop(0).result(); print(f"{t:.2f} shot {d['shot']} {d['post']['place']} set {b - a:.1f}s, light {time.time() - b:.1f}s, memory {mem()}" + (str(count()) if os.environ.get("HIC_COUNT") else ""), flush=True)
    [j.result() for j in jobs]
    if os.environ.get("HIC_COUNT"):
        for i in sorted(bpy.data.images, key=lambda i: -i.size[0] * i.size[1])[:25]: print(i.name, i.size[:], i.is_float, i.users)
        print("pixels", sum(i.size[0] * i.size[1] for i in bpy.data.images) / 1e6); dg = bpy.context.evaluated_depsgraph_get(); tr = {}
        for o in bpy.data.objects:
            if o.type == "MESH" and not o.hide_render: tr.setdefault(o.data.name, [0, 0]); tr[o.data.name][0] = len(o.evaluated_get(dg).data.loops); tr[o.data.name][1] += 1
        print(sorted(tr.items(), key=lambda e: -e[1][0])[:20], sum(a for a, b in tr.values()) / 1e6)
    if PR: pstats.Stats(PR).sort_stats("cumtime").print_stats(32)
    if made < 0: sys.exit(75)
