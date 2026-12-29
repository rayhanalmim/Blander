# Draws film 3 with Blender, one picture for each moment in a folder made by cine/dump.js. Stops and continues: finished pictures are kept.
#   python shadow/film.py dump_folder out_folder width height samples [part/parts] [GPU: OPTIX or CUDA, - for none] [only these times]
#   needs: HIC_MODELS (Poly Haven models), HIC_MPFB (mpfb.zip), HIC_SKY
import sys, os, re, json, time, math, glob; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from stage import *; import stage as st, post, world as wd; from bl import _m; from sets import *; from sets import drop
import importlib; PLACES = importlib.import_module(os.environ.get("FILM_PLACES", "places3")).PLACES   # film 4 brings its own places
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1:]; SRC, OUT, W, H, SM = A[0], A[1], int(A[2]), int(A[3]), int(A[4]); PART = [int(x) for x in (A[5] if len(A) > 5 else "0/1").split("/")]; GPU = A[6] if len(A) > 6 and A[6] != "-" else None; ONLY = [float(x) for x in A[7:]]; os.makedirs(OUT, exist_ok=True)
clear(); settings(SM, gpu=GPU); sc = bpy.context.scene; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.compression = 0; sc.render.resolution_percentage = int(os.environ.get("CINE_SIZE", 100)); sc.cycles.transparent_max_bounces = 64; pp.start(os.environ["HIC_MPFB"]); fm = Film(SRC); TAB = {}; NOW = dict(key=None, keep=set()); NOWSHOT = [None]
sc.cycles.debug_use_compact_bvh = True; sc.cycles.debug_use_hair_bvh = False   # less memory on a computer without a graphics card
if os.environ.get("CINE_TEX"): sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 6; sc.cycles.texture_limit_render = os.environ["CINE_TEX"]   # pictures on the things not bigger than this: saves memory
if os.environ.get("HIC_THREADS"): sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ["HIC_THREADS"])
for f in glob.glob(SRC + "/x/cams-*.json"):
    for t, sh, m, fov in json.load(open(f)): TAB.setdefault(sh, []).append((t, m, fov))
def mem(): return "%.1f GB" % (int(open("/proc/self/statm").read().split()[1]) * 4096 / 1e9) if os.path.exists("/proc/self/statm") else "?"
def tidy():
    try: import ctypes; ctypes.CDLL("libc.so.6").malloc_trim(0)
    except Exception: pass
def folks(): return {o for P in pp.ALL.values() for o in P["all"]}
def wipe(keep):
    p = folks(); drop([o for o in bpy.data.objects if o not in keep and o not in p])
    old = [x for L in (bpy.data.materials, bpy.data.meshes, bpy.data.worlds, bpy.data.images, bpy.data.lights, bpy.data.cameras, bpy.data.hair_curves) for x in L if x.users == 0 and x.name not in ("Render Result", "Viewer Node")]; old and bpy.data.batch_remove(old)   # all at once: one by one took minutes in a big world
def stat():   # what is heavy in this picture (FILM_STAT=1)
    dg = bpy.context.evaluated_depsgraph_get(); G, I = {}, {}
    for q in dg.object_instances:
        o = q.object
        if o.hide_render or o.type not in ("MESH", "CURVES"): continue
        k = (o.type, o.data.name, o.original.name if o.original else o.name); I[k] = I.get(k, 0) + 1
        if k not in G: G[k] = (len(o.data.polygons), len(o.data.vertices)) if o.type == "MESH" else (len(o.data.curves), len(o.data.points))
    D = {}
    for k in G: e = D.setdefault((k[0], k[1]), [0, G[k], 0]); e[0] += 1; e[2] += I[k]
    fam = {}
    for (ty, nm), e in D.items(): f = fam.setdefault((ty, re.sub(r"[._]?[0-9.]+$", "", nm)), [0, 0, 0]); f[0] += e[1][1]; f[1] += 1; f[2] += e[2]
    print("STAT", len(D), "different things", sum(I.values()), "copies", round(sum(e[1][1] for e in D.values()) / 1e6, 1), "million points"); [print("STAT", k, "%.2f M points in %d things, %d copies" % (f[0] / 1e6, f[1], f[2])) for k, f in sorted(fam.items(), key=lambda q: -q[1][0])[:40]]
    PK = []; bpy.app.handlers.render_stats.append(lambda s_, *a: PK.append(str(s_))); bpy.app.handlers.render_post.append(lambda *a: print("STAT", len(PK), [q for q in PK if "Mem" in q or "Peak" in q][-3:], PK[-2:], flush=True))
    im = sorted(((i.size[0] * i.size[1] * 4 * (4 if i.is_float else 1) / 1e6, i.name, tuple(i.size), i.users) for i in bpy.data.images if i.users), reverse=True); print("STAT pictures", sum(i[0] for i in im), "MB"); [print("STAT", i) for i in im[:3]]; sys.stdout.flush()
def clocks(t):
    for v in list(TIMES):
        try: v.outputs[0].default_value = t
        except ReferenceError: TIMES.remove(v)
def build(d):   # a new place
    p = d["post"]; pl = p["place"]; P_ = PLACES[pl]; key = (pl, json.dumps(p.get("v"))) if not P_.get("shot") else (pl, d["shot"])
    if key == NOW["key"]: return
    NOW["key"] = None; wipe(set()); [pp.show(P, False) for P in pp.ALL.values()]; sc.view_settings.look = "AgX - " + P_.get("look", "Medium High Contrast"); P_["make"](d); [pp.show(P, False) for P in pp.ALL.values()]; bpy.context.view_layer.update(); NOW["keep"] = set(bpy.data.objects); NOW["key"] = key   # only now: a set that broke half way is built again, never used
def land_(P, y):   # the lowest point of the body touches the ground, also when somebody kneels
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); lo = 1e9
    for o in P["all"]:
        if o.type != "MESH" or o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); m = np.array(e.matrix_world); lo = min(lo, float((v.reshape(-1, 3) @ m[2, :3]).min() + m[2, 3])) if n else lo; e.to_mesh_clear()
    if lo < 1e8: P["rig"].location.z += y - lo
def cast(p, t):   # everybody but Wexby: who is in the picture, where, and how
    on = set()
    for id, x, z, rz, ps, k, md, y in p.get("cast", []): on.add(id); md = st.LIVE[0].face(md, id, t) if st.LIVE[0] else md; P = wd.folk(id, (x, -z, y), rz, None, wd.POSE[ps], md.pop("size", 1.), k, **md); st.LIVE[0] and st.LIVE[0].body(P, id, t); land_(P, y)
    for id, P in pp.ALL.items():
        if id not in on and P["on"]: pp.show(P, False)
    bpy.context.view_layer.update(); return [((lambda r: r.matrix_world @ r.pose.bones["head"].head)(pp.ALL[i]["rig"]) + Vector((0, 0, .13)), i) for i in on]
def frame(i):
    t = fm.ts[i]; dict.clear(fm.geo); d = fm.frame(i); d["t"] = t; p = d["post"]; pl = p["place"]; P_ = PLACES[pl]; NOWSHOT[0] = d["shot"]; d["last"] = sorted(TAB[d["shot"]], key=lambda e: e[0])[-1]
    ids = {s["id"] for s in p.get("shades", [])}; sd = dict(head=[h for h in d["head"] if h["id"] in ids], obj=[o for o in d["obj"] if (o.get("act") or {}).get("id") in ids]); d["head"] = [h for h in d["head"] if h["look"] == "wexby" and h["id"] not in ids]; d["obj"] = [o for o in d["obj"] if (o.get("act") or {}).get("id") not in ids]
    build(d); wipe(NOW["keep"]); KEYS.clear(); HELD["lit"] = []; heads = cast(p, t); C = UP @ mat4(d["cam"]["m"]); ci = C.inverted(); tn = math.tan(math.radians(d["cam"]["fov"]) / 2)
    if d["head"]: heads.append(((UP @ mat4(d["head"][0]["m"])).translation, "wexby"))
    best = None
    for q, id in heads:
        v = ci @ q
        if v.z < -.2 and abs(v.x / -v.z) < tn * W / H and abs(v.y / -v.z) < tn * 1.15: s_ = -v.z * (1 + 1.2 * abs(v.x / v.z)) * (1 if id == p.get("star", "wexby") else 1.6); best = min(best or (1e9, None), (s_, q), key=lambda e: e[0])
    hd = best[1] if best else None; 
    if p.get("focus"): hd2 = Vector(p["focus"])
    else: hd2 = hd
    dist = (hd2 - C.translation).length if hd2 is not None else 9.; cam = camera(d, W, H, (p.get("f") or (3.4 if dist < 5 else 6.)) if hd2 is not None and p.get("f") != 0 else None, hd2); cam.data.clip_end = 60000; cam.data.clip_start = .03
    if d["head"]:
        band = [o for o in d["obj"] if o.get("act") and o["mat"].get("c") in ("#49e0ff", "#10181f")]; d["obj"] = [o for o in d["obj"] if o not in band]; b0 = set(bpy.data.objects); wd.wexby(fm, d, cam, t); [(setattr(q.inputs["IOR"], "default_value", 1.30), setattr(q.inputs["Coat"], "default_value", 0.), setattr(q.inputs["Color"], "default_value", (.0006, .0007, .0012, 1))) for k_, m in _m.items() if str(k_).startswith("hair(0.012") for q in m.node_tree.nodes if q.type == "BSDF_HAIR_PRINCIPLED"]; [(setattr(q.inputs["Sheen Weight"], "default_value", 0.), setattr(q.inputs["Specular IOR Level"], "default_value", .15)) for q in (_m["suit"].node_tree.nodes if _m.get("suit") else ()) if q.type == "BSDF_PRINCIPLED"]; p.get("old") and [setattr(q, "material", m_weave("#8a6a45", 40.)) for o in bpy.data.objects if o not in b0 for q in o.material_slots if q.material and q.material == _m.get("suit")]; p.get("noshadow") and [setattr(o, "visible_shadow", False) for o in bpy.data.objects if o not in b0]; off = p.get("off", 0)
        for o in band: P, I = fm.shape(o); c = o["mat"]["c"]; mesh("band", P, tri=I.reshape(-1, 3), M=UP @ mat4(o["m"]), smooth=True, sharp=40, mat=m_glow(p.get("bandc", "#49e0ff"), 3.2 if not off else .05) if c == "#49e0ff" else plain_("#10181f", .25, .6, .5))
        d["wex"] = set(bpy.data.objects) - b0
    for s in p.get("shades", []):
        q = dict(head=sd["head"], obj=sd["obj"]); li = s["light"]; li = ("dir", li[1:]) if li[0] == "dir" else tuple(li); li = li if isinstance(li[0], str) else Vector(li); st.shade(fm, q, s["id"], li, s["wall"], s["box"], s["crown"], s["px"], s["soft"], s["wob"], t, op=s["op"], long=s.get("long"))
    P_.get("move", lambda *a: None)(p, t, d, C, hd)
    if p.get("king"): import king6; king6.make(p, C, t, tn, W / H)   # only for the picture on YouTube
    clocks(t); sc.view_settings.exposure = P_.get("ev", .15) + p.get("ev", 0.); sc.render.use_motion_blur = False; sc.cycles.seed = i; sc.frame_set(10); return t, d
def lids(a, k):   # we look with his eyes: two lids open
    if k >= .999: return a
    H_, W_ = a.shape[:2]; yy, xx = np.mgrid[0:H_, 0:W_]; x = (xx / W_ - .5) * 2; y = (yy / H_ - .52) * 2; h = 1.35 * k; e = h * np.sqrt(np.clip(1 - (x * .80) ** 2, 0, 1)); m = np.clip((e - np.abs(y)) / (.05 + .16 * k), 0, 1); m = m * m * (3 - 2 * m); b = np.stack([ndimage.gaussian_filter(a[..., c], 9 * (1 - k)) for c in range(3)], -1) if k < .9 else a; return b * m[..., None] + (1 - m[..., None]) * np.array([.012, .006, .006], np.float32)
def memory(a, k, t):   # a picture that comes back: gold, soft at the edge, a little torn
    H_, W_ = a.shape[:2]; g = a @ np.array([.3, .59, .11], np.float32); c = np.stack([g * 1.10 + .03, g * .86 + .01, g * .58], -1); a = a * (1 - .62 * k) + c * .62 * k; yy, xx = np.mgrid[0:H_, 0:W_]; r = np.hypot((xx - W_ / 2) / (W_ * .60), (yy - H_ / 2) / (H_ * .60)); n = .018 * np.sin(np.arctan2(yy - H_ / 2, xx - W_ / 2) * 9 + t * 2.) + .010 * np.sin(np.arctan2(yy - H_ / 2, xx - W_ / 2) * 23 - t * 3.); m = np.clip((1.02 + n - r) / .30, 0, 1); m = m * m * (3 - 2 * m); return a * (m[..., None] * k + 1 - k) + (1 - m[..., None]) * k * np.array([.05, .02, .01], np.float32)
def last(raw, fn, d, i):   # the last touch, then the words on top: they stay sharp
    p = d["post"]; P_ = PLACES[p["place"]]; a = np.asarray(Image.open(raw).convert("RGB").resize((W, H), Image.LANCZOS), np.float32) / 255; a = post.finish(a, **{**dict(bloom=.55, vig=.30, grain=.004), **P_.get("post", {}), **({"sat": p["sat"]} if "sat" in p else {})}, seed=i)
    if p.get("mem"): a = memory(a, p["mem"], d["t"])
    if "lids" in p: a = lids(a, p["lids"])
    if p.get("white"): a = a + (np.array([1., .985, .94], np.float32) - a) * p["white"]
    if p.get("black"): a = a * (1 - p["black"])
    for o in d["obj"]:
        m = o["mat"]
        if m.get("ov") and "png" in m and os.path.exists(m["png"]): b = np.asarray(Image.open(m["png"]).convert("RGBA").resize((W, H), Image.LANCZOS), np.float32) / 255; a = np.clip(a, 0, 1) * (1 - b[..., 3:]) + b[..., :3] * b[..., 3:]
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(fn + ".tmp.jpg", quality=95); os.replace(fn + ".tmp.jpg", fn); os.remove(raw)
if __name__ == "__main__" and os.environ.get("FILM_FEET"): sys.path.insert(0, os.path.join(HERE, "..", "tools")); import feet; feet.run(globals()); os._exit(0)   # only measures the feet
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor; pool = ThreadPoolExecutor(1); jobs = []; made = 0; more = int(os.environ.get("CINE_MORE", 0))
    todo = [i for i in range(len(fm.ts)) if i % PART[1] == PART[0] and not (ONLY and min(abs(fm.ts[i] - x) for x in ONLY) > .021)]
    if os.environ.get("HIC_SORT"): pk = {i: (lambda p: str(p["place"]) + json.dumps(p.get("v")))(fm.frame(i)["post"]) for i in todo}; todo.sort(key=lambda i: (pk[i], i))
    for i in todo:
        fn = f"{OUT}/{round(fm.ts[i] * 24):06d}.jpg"
        if os.path.exists(fn): continue
        if os.environ.get("HIC_SHARE"):
            try: os.close(os.open(fn + ".take", os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
        if more and made >= more: made = -1; break
        made += 1; a = time.time()
        try: t, d = frame(i)
        except Exception as e:
            import traceback; print("FAILED", fm.ts[i], traceback.format_exc()[-900:], flush=True); continue
        os.environ.get("FILM_STAT") and stat(); b = time.time(); raw = f"{OUT}/raw{os.getpid()}_{made}.png"; sc.render.filepath = raw; bpy.ops.render.render(write_still=True); tidy(); jobs.append(pool.submit(last, raw, fn, d, i)); len(jobs) > 2 and jobs.pop(0).result(); print(f"{t:.2f} shot {d['shot']} {d['post']['place']} set {b - a:.1f}s, light {time.time() - b:.1f}s, memory {mem()}", flush=True)
    [j.result() for j in jobs]
    if made < 0: sys.exit(75)
