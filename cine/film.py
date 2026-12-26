# Draws the film with Blender, one picture for each moment in a folder made by cine/dump.js. Stops and continues: finished pictures are kept.
#   python cine/film.py dump_folder out_folder width height samples [part/parts] [GPU: OPTIX or CUDA, - for none] [only these times]
import sys, os, time, glob, hashlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from sets import *; import post
A = sys.argv[1:]; SRC, OUT, W, H, SM = A[0], A[1], int(A[2]), int(A[3]), int(A[4]); PART = [int(x) for x in (A[5] if len(A) > 5 else "0/1").split("/")]; GPU = A[6] if len(A) > 6 and A[6] != "-" else None; ONLY = [float(x) for x in A[7:]]; os.makedirs(OUT, exist_ok=True)
AIR = (.34, .22, .36)
SKIES = {   # by the colour of the drawn sky: which real sky, how it lights, the sun, the sea and the far air
    "#232a78": dict(name="storm", sky=dict(hdri="kloppenheim_06_puresky", rot=.35, light=.46, show=.46, sat=1.35, tint=(1, .66, .76, 1)), sun=((-.5, -.75, -.45), 1.7, (1, .55, .30)), air=AIR, ev=.35),
    "#1c2370": dict(name="camp", camp=1, lamp=.25, sky=dict(hdri="kloppenheim_06_puresky", rot=.35, light=.46, show=.46, sat=1.35, tint=(1, .66, .76, 1)), air=AIR, ev=.35),
    "#1f8fe8": dict(name="day", sky=dict(hdri="kloofendal_48d_partly_cloudy_puresky", rot=2.2, light=.85, show=.85, sat=1.25, tint=(1, .98, .95, 1)), sun=((.50, .62, -.72), 4.4, (1, .86, .64)), air=(.42, .60, .82), ev=-.18),
    "#3f8fe0": dict(name="snow", snow=1, sky=dict(hdri="kloofendal_43d_clear_puresky", rot=2.2, light=.6, show=.7, sat=1.2, tint=(1, 1, 1, 1)), sun=((.60, .55, -.55), 3.2, (1, .86, .70)), air=(.62, .74, .90), ev=-.15),
    "#0d1238": dict(name="night", night=2.2, sky=dict(hdri="qwantani_night_puresky", rot=1., light=.16, show=.10, sat=1.1, tint=(.55, .70, 1.35, 1)), sun=((.45, .55, -.60), .55, (.55, .68, 1)), air=(.035, .055, .13), ev=.45),
    "#2f3a9a": dict(name="dusk", sky=dict(hdri="belfast_sunset_puresky", rot=1.6, light=.8, show=.8, sat=1.25, tint=(1, .84, .92, 1)), sun=((-.45, -.75, -.28), 2.2, (1, .52, .26)), air=(.52, .30, .36), ev=.2),
    "#141a52": dict(name="evening", night=1.4, sky=dict(hdri="qwantani_dusk_2_puresky", rot=1.6, light=.26, show=.26, sat=1.35, tint=(.80, .78, 1.2, 1)), sun=((.45, .55, -.50), .7, (.62, .70, 1)), air=(.10, .12, .24), ev=.5),
}
def near(c): q = np.array(lin(c)[:3]); return min(SKIES, key=lambda k: np.abs(np.array(lin(k)[:3]) - q).sum())
FIX = {140: "#2f3a9a", 136: "#232a78"}   # shots whose sky changes while we look
def setting(d):
    sk = next((o["mat"]["u"] for o in d["obj"] if o["mat"]["k"] == "other" and "st" in o["mat"]["u"]), None); st = dict(lava=(.55, 1.), night=0., air=AIR, ev=0.)
    if sk: st.update(SKIES[FIX.get(d["shot"]) or near(sk["a"])]); st["sea"] = (lambda: m_sea("#0e5a86", "#25a3b0")) if not st.get("camp") and st["name"] in ("day", "storm") else (lambda: m_sea("#0b2d52", "#14506e")) if st["name"] in ("night", "evening") else m_sea; st["clear"] = st["name"] == "storm" and d["cam"]["m"][13] > 40; return st
    bg = d.get("bg") or "#000000"; st.update(name="cave" if bg == "#120b20" else "room" if bg != "#2b1f33" else "wall", room=1, bg=bg, sea=m_sea, ev=.0); 
    if st["name"] == "wall": st.pop("room"); st["lava"] = (.55, .7, 0); st["ev"] = .35
    return st
def V3(p): return (p[0], -p[2], p[1]) if not isinstance(p, dict) else (p["x"], -p["z"], p["y"])
def lum(c): r = lin(c); return .3 * r[0] + .59 * r[1] + .11 * r[2]
def plain(c, k):   # soft light from everywhere in one colour, for rooms
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; n = N("", w); n.end(n("Background", Color=(*c, 1), Strength=k))
clear(); fm = Film(SRC); sc = bpy.context.scene; stage = Stage(fm); NOW = {"shot": None}; TAB = {}
for f in glob.glob(SRC + "/x/cams-*.json"):
    for t, sh, m, fov in json.load(open(f)): TAB.setdefault(sh, []).append((t, m, fov))
def frame(i):
    t = fm.ts[i]; d = fm.frame(i); mood, pst = d["mood"], d["post"]; board = d["cam"].get("board"); solid = [o for o in d["obj"] if not o["mat"].get("ov")]
    if board or not solid: return t, d, None
    if d["shot"] != NOW["shot"]:   # a new shot: new set, new sky
        drop(list(bpy.data.objects)); stage.clear(); NOW["shot"] = d["shot"]; NOW["st"] = st = setting(d); L = sorted(TAB.get(d["shot"], []), key=lambda e: e[0]); L = L[::max(1, len(L) // 14)] + L[-1:]; CAMS[:] = [(UP @ mat4(m), math.radians(fov)) for _, m, fov in L]; st["shot"] = d["shot"]; st["trim"] = 5. if d["shot"] == 0 else .5
        if "sky" in st: world(**st["sky"])
        elif st["name"] == "wall": world(**SKIES["#232a78"]["sky"])
        sc.view_settings.exposure = st["ev"]
    st = NOW["st"]; keep = set(q for v in stage.have.values() for q in v[0]) | set(stage.grass or []); drop([o for o in bpy.data.objects if o not in keep]); cam = camera(d, W, H); stage.show(d, st, cam, t); drop([cam]); KEYS.clear()
    cm = UP @ mat4(d["cam"]["m"]); sc.cycles.seed = i; ci = cm.inverted(); best = None
    for h in d["head"]:
        p = (UP @ mat4(h["m"])).translation; q = ci @ p; k = math.tan(math.radians(d["cam"]["fov"]) / 2); 
        if q.z < 0 and abs(q.x / -q.z) < k * 2. and abs(q.y / -q.z) < k * 1.3: s_ = -q.z * (1 + .8 * abs(q.x / q.z)); best = min(best or (1e9, None), (s_, p), key=lambda e: e[0])
    dist = (best[1] - cm.translation).length if best else 1e9; hd = best[1] if best else None; hero = hd is not None and dist < 14; name = st["name"]
    cam = camera(d, W, H, ({"room": 4., "cave": 4., "day": 4.}.get(name, 2.8) if dist < 5 else 5.6) if hero else None, hd)
    HELD["lit"] = []
    if d["head"]: actor(fm, d)
    ti = max(.10, lum(mood["tint"])) if name not in ("cave", "night", "evening") else 1.; tc = lin(mood["tint"]); tc = tuple(v / max(tc[:3]) for v in tc[:3]); fk = mood["fireK"]; fd = Vector(V3(mood["fire"])); fc = lin(mood["fireC"])[:3]; fr = lambda k, w: tuple(v * w * q for v, q in zip(k, tc))
    if name == "camp":
        if d["shot"] >= 130 and stage.star: s0 = stage.star.translation; p2 = cm.inverted() @ s0; k2 = math.tan(math.radians(d["cam"]["fov"]) / 2); d["star"] = [p2.x / -p2.z / k2 * H / W, p2.y / -p2.z / k2, .10 / -p2.z / k2] if p2.z < 0 else None; q = s0 + (cm.translation - s0).normalized() * .30; l = bpy.data.lights.new("star", "POINT"); l.energy = 45; l.color = (1, .72, .36); l.shadow_soft_size = .1; o = bpy.data.objects.new("star", l); sc.collection.objects.link(o); o.location = q
        if hero:
            u = (cm.translation - hd).normalized(); r_ = Vector((0, 0, 1)).cross(u).normalized(); side = 1 if (fd.dot(r_) > 0) else -1; warm = max(.5, min(1.2, fk))
            if abs(u.y) < .75: area("fire", hd + Vector((.4, 1.3, -.6)), hd + Vector((0, 0, -.3)), 1.1, (1, .27, .045), 70 * warm)
            else: area("fire", hd + Vector((1.1, .9, -.4)), hd, 1.1, (1, .27, .045), 60 * warm)
            beauty(cam, hd, W=1., side=-1); ember(300, hd + Vector((-3, -3, -2)), hd + Vector((3, 3, 2.4)), t)
        else: sun((-.5, -.75, -.45), 1.7, (1, .55, .30))
        sh = pst.get("shock")
        if sh and -.02 <= sh[1] < .9: impact(sh[1], V3(sh[0]), seed=int(t - sh[1]) % 97)
    elif name in ("room", "cave"):
        rw, rh, rd = d.get("room") or (6., 3.2, 4.); q = lin(st["bg"])[:3]; F = cm.translation; fw = -Vector((cm[0][2], cm[1][2], cm[2][2])); 
        bpy.context.view_layer.update(); ok, pt, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), F + fw * .03, fw); far_ = (pt - F).length if ok else None
        if name == "room":
            aim = hd if hero else F + fw * min(3.2, far_ or 3.2); g = min(1, max(.25, (aim - F).length / 3)); plain(tuple((.55 + .45 * v / max(q)) * c for v, c in zip(q, tc)), .34 * ti); up = Vector((0, 0, 1)); r_ = fw.cross(up); r_ = r_.normalized() if r_.length > .2 else Vector((1, 0, 0)); u2 = r_.cross(fw)
            area("roomkey", aim - fw * 1.9 * g - r_ * 2.2 * g + u2 * 1.7 * g, aim, 1.5 * g, fr((1, .86, .68), 1), (135 if hero else 210) * ti * g * g); area("roomfill", aim - fw * 2.2 * g + r_ * 2.4 * g + u2 * .4 * g, aim, 2.4 * g, fr((.66, .78, 1), 1), (34 if hero else 60) * ti * g * g)
            if d.get("room"): area("ceiling", (0, 0, rh - .12), (0, 0, 0), min(rw, rd) * .5, fr((1, .90, .74), 1), 46 * ti)
            for o in d["obj"]:
                if o.get("tag") in ("win", "winN"): M = UP @ mat4(o["m"]); p = M.translation; dy = o["tag"] == "win"; area("window", p + Vector((0, -.32, .15)), p + Vector((.7, -2.2, -1.5)), 1., (1, .88, .66) if dy else (.35, .45, 1), (85 if dy else 26) * max(.45, ti), spread=1.9)
            if hero: v = (F - hd).normalized(); r2 = up.cross(v).normalized(); area("rim", hd - v * 1.1 + r2 * 1.1 + up * 1.0, hd - up * .1, .6, (.75, .85, 1), 42 * max(.5, ti)); area("rim2", hd - v * 1.0 - r2 * 1.2 + up * .7, hd - up * .2, .5, (1, .78, .5), 26 * max(.5, ti))
        else:
            plain((.20, .16, .42), .30); fl = [M.translation for c, M, k in stage.lit if c in FIRE or c == "#fff3b0"] + [p for _, p in HELD.get("lit", [])]; aim = hd if hero else F + fw * min(3.2, far_ or 2.4)
            if fl: p = sum(fl, Vector()) / len(fl); l = bpy.data.lights.new("match", "POINT"); l.energy = 42 * (1 + .06 * math.sin(t * 23) + .05 * math.sin(t * 37)); l.color = (1, .50, .17); l.shadow_soft_size = .07; o = bpy.data.objects.new("match", l); sc.collection.objects.link(o); o.location = p + (F - p).normalized() * .10 + Vector((0, 0, .08))
            area("cavekey", aim - fw * 1.6 - fw.cross(Vector((0, 0, 1))) * 1.6 + Vector((0, 0, 1.2)), aim, 1.1, (1, .60, .30), 70 if hero else 110); area("back", (0, 3.0, 2.7), (0, 4.2, 1.2), 1.4, (1, .50, .24), 60); area("cool", (2.2, 1.5, 2.6), aim, 1.2, (.32, .36, 1), 40)
            if hero: v = (F - hd).normalized(); area("rim", hd - v * 1.1 + Vector((0, 0, 1)).cross(v) * 1.1 + Vector((0, 0, .9)), hd, .6, (.40, .50, 1), 60)
        if fk > .05 and name == "room": area("fire", aim + fd * 1.7, aim, .9, fc, 90 * fk * (g ** 2))
    elif name == "wall": area("key", (hd or Vector()) + Vector((-3, -4, 3)), hd or (0, 0, 1), 3., (1, .6, .3), 700); hd and beauty(cam, hd, W=.8)
    else:
        a, b, c = st["sun"]; name == "storm" and sun(-Vector((cm[0][2], cm[1][2], cm[2][2])) + Vector((.35, 0, -.35)), .95, (.80, .72, 1.)); sun(a, b * (ti if name == "day" else 1), fr(c, 1) if name == "day" else c)
        if name == "day": sc.world.node_tree.nodes["Background"]; sc.view_settings.exposure = st["ev"] + math.log2(max(.12, ti)) * .55
        if hero:
            if name == "storm": beauty(cam, hd, W=1., side=-1); ember(260, hd + Vector((-3, -3, -2)), hd + Vector((3, 3, 2.4)), t, .0045); fk > .5 and dist < 7 and area("fire", hd + Vector((1.1, .9, .7)), hd, 1., (1, .25, .04), 60)
            elif name in ("day", "snow"): beauty(cam, hd, key=(1, .86, .68), rim=(1, .90, .74), W=1.6 * max(.35, ti), side=-1); fk > .05 and area("fire", hd + fd * 1.6, hd, 1., fc, 90 * fk)
            elif name == "dusk": beauty(cam, hd, key=(1, .74, .52), rim=(1, .55, .30), W=1., side=-1)
            else: beauty(cam, hd, key=(1, .74, .52), rim=(.45, .60, 1), W=.7, side=-1)
    # motion blur for the camera and everything stiff that moves
    nb = []
    for j in (i - 1, i + 1):
        e = fm.frame(j) if 0 <= j < len(fm.ts) and abs(fm.ts[j] - t) < .06 else None; nb.append(e if e and e["shot"] == d["shot"] else None)
    sc.render.use_motion_blur = any(nb) and True
    if any(nb):
        T_ = [{"cam": e["cam"]["m"], **{o["g"]: o["m"] for o in e["obj"] if o.get("act")}, **{"head" + h["id"]: h["m"] for h in e["head"]}, **{k: o["m"] for k, o in stage.list(e, st)}} if e else None for e in nb]; me = {k: o["m"] for k, o in stage.list(d, st)}
        MV = [(cam, "cam")] + KEYS + [(q, k) for k, v in stage.have.items() if v[1] is None for q in v[0] if q.get("free") is None and any(e and k in e and max(abs(a - b) for a, b in zip(e[k], me[k])) > 1e-4 for e in T_)]
        for ob, k in MV:
            M0 = ob.matrix_world.copy(); q0 = M0.to_quaternion(); ob.rotation_mode = "QUATERNION"
            for f, M in ((9, T_[0] and T_[0].get(k)), (10, 0), (11, T_[1] and T_[1].get(k))):
                if M is None: continue
                l, q, s_ = (M0 if M == 0 else UP @ mat4(M)).decompose(); ob.location = l; ob.rotation_quaternion = q if q.dot(q0) > 0 else -q; ob.scale = s_
                for p in ("location", "rotation_quaternion", "scale"): ob.keyframe_insert(p, frame=f)
        sc.render.motion_blur_shutter = .35
    for v in TIMES: v.outputs[0].default_value = t
    sc.frame_set(10); return t, d, st
def last(raw, fn, d, i, st):   # light effects, then the words on top: they stay sharp
    p = d["post"]; sh = p.get("shock"); e = math.exp(-sh[1] * 12) if st and st.get("camp") and sh and sh[1] >= 0 else 0
    a = np.asarray(Image.open(raw).convert("RGB").resize((W, H), Image.LANCZOS), np.float32) / 255 if raw else np.zeros((H, W, 3), np.float32)
    if d.get("star"):   # the last crack: a small white star with a wide warm glow
        x, y, r = d["star"]; yy, xx = np.mgrid[0:H, 0:W]; e2 = np.hypot((xx - (x * .5 + .5) * W), (yy - (.5 - y * .5) * H)) / (H * .5) / r; an = np.arctan2(yy - (.5 - y * .5) * H, xx - (x * .5 + .5) * W); ry = (np.cos(an * 2) ** 40 + .5 * np.cos(an * 2 + 1.571) ** 40) * np.exp(-e2 / 2.2) * .9; fl = 1 + .08 * math.sin(d["t"] * 19); g = (np.exp(-e2 ** 2 * 3)[..., None] * np.array([1.6, 1.5, 1.3]) + np.exp(-e2 / 1.3)[..., None] * np.array([.95, .62, .24]) + ry[..., None] * np.array([1, .8, .45]) + np.exp(-e2 / 5)[..., None] * np.array([.42, .20, .05])) * fl; a = 1 - (1 - np.clip(a, 0, 1)) * np.exp(-g * 1.3)
    if raw: a = post.finish(a, grain=.004, bloom=.55 + .5 * e, seed=i, vig=.25 + .30 * p.get("vig", .5)) + p.get("flash", 0)
    for o in d["obj"]:
        m = o["mat"]
        if (m.get("ov") or d["cam"].get("board")) and "png" in m and os.path.exists(m["png"]): b = np.asarray(Image.open(m["png"]).convert("RGBA").resize((W, H), Image.LANCZOS), np.float32) / 255; k = b[..., 3:] * m.get("o", 1); a = np.clip(a, 0, 1) * (1 - k) + b[..., :3] * k
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(fn + ".tmp.jpg", quality=95); os.replace(fn + ".tmp.jpg", fn); raw and os.remove(raw)
settings(SM, look="AgX - High Contrast", ev=.35, gpu=GPU); sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.compression = 0; sc.render.resolution_percentage = int(os.environ.get("CINE_SIZE", 100))   # smaller 3D picture, the words stay in full size
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor; pool = ThreadPoolExecutor(2); jobs = []   # the last touch is made while the card is already on the next picture
    made = 0; more = int(os.environ.get("CINE_MORE", 0))   # make.py starts this again after so many pictures: the memory stays small
    for i in range(len(fm.ts)):
        if i % PART[1] != PART[0]: continue
        if ONLY and min(abs(fm.ts[i] - x) for x in ONLY) > .021: continue
        fn = f"{OUT}/{round(fm.ts[i] * 24):06d}.jpg"
        if os.path.exists(fn): continue
        if more and made >= more: made = -1; break
        made += 1; a = time.time(); t, d, st = frame(i); b = time.time(); raw = None
        if st: raw = f"{OUT}/raw{os.getpid()}_{made}.png"; sc.render.filepath = raw; bpy.ops.render.render(write_still=True)
        c = time.time(); jobs.append(pool.submit(last, raw, fn, d, i, st)); len(jobs) > 3 and jobs.pop(0).result(); print(f"{t:.2f} shot {d['shot']} {st['name'] if st else 'flat'} set {b - a:.1f}s, light {c - b:.1f}s", flush=True)
    [j.result() for j in jobs]
    if made < 0: sys.exit(75)
