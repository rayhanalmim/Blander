# Draws the film with Blender, one picture for each moment in a folder made by cine/dump.js. Stops and continues: finished pictures are kept.
#   python cine/film.py dump_folder out_folder width height samples [part/parts] [GPU: OPTIX or CUDA] [only this time]
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from sets import *; import post
A = sys.argv[1:]; SRC, OUT, W, H, SM = A[0], A[1], int(A[2]), int(A[3]), int(A[4]); PART = [int(x) for x in (A[5] if len(A) > 5 else "0/1").split("/")]; GPU = A[6] if len(A) > 6 and A[6] != "-" else None; ONLY = [float(x) for x in A[7:]]; os.makedirs(OUT, exist_ok=True)
AIR = (.34, .22, .36); SKY = dict(hdri="kloppenheim_06_puresky", rot=.35, light=.46, show=.46, sat=1.35, tint=(1, .66, .76, 1))
def hits(t): return [h for h in HITS if -.02 <= t - h < .9]
HITS = [6.88, 7.56, 8.12]
def shot(t):   # which set, and its light
    if t < 4.60: return "rock"
    if t < 6.45: return "one"
    return "camp" if t < 8.42 else "marks"
clear(); fm = Film(SRC); sc = bpy.context.scene; KEEP = {"sig": None, "n": 0}
def drop(L):
    for o in L:
        d = o.data; bpy.data.objects.remove(o)
        if d is not None and d.users == 0: {"MESH": bpy.data.meshes, "CURVES": bpy.data.hair_curves}.get(getattr(d, "bl_rna", None) and ("CURVES" if d.bl_rna.identifier == "Curves" else "MESH" if d.bl_rna.identifier == "Mesh" else ""), None) and ({"Mesh": bpy.data.meshes, "Curves": bpy.data.hair_curves}[d.bl_rna.identifier]).remove(d)
def frame(i):
    t = fm.ts[i]; d = fm.frame(i); kind = shot(t); sig = (kind,) + tuple((o["g"], tuple(round(x, 3) for x in o["m"])) for o in d["obj"] if not o.get("act") and o["mat"]["k"] in ("toon", "sea", "flat") and not (o["mat"]["k"] == "flat" and kind == "camp"))
    if sig != KEEP["sig"]:
        drop(list(bpy.data.objects)); KEEP["sig"] = sig; cam = camera(d, W, H)
        if kind in ("camp",): rockset(fm, d, t, AIR)
        else: everything(fm, d, cam, air=AIR, t=0., clear_at=UPV((0, 62, -25)) if kind in ("rock", "one") else None, lava=(.55, .7, 0) if kind == "marks" else (.55, 1.))
        drop([cam]); KEEP["stay"] = set(bpy.data.objects)
    else: drop([o for o in bpy.data.objects if o not in KEEP["stay"]])
    R = {o["g"]: UP @ mat4(o["m"]) for o in d["obj"] if o["mat"]["k"] == "rock"}; seen_ = {}
    if kind != "camp":
        L = [o for o in d["obj"] if o["mat"]["k"] == "rock"]; B_ = [o for o in bpy.data.objects if o.name.startswith("rock")]
        for q, o in zip(B_, L): q.matrix_world = UP @ mat4(o["m"])
    hd = (UP @ mat4(d["head"][0]["m"])).translation if d["head"] else None; cm = UP @ mat4(d["cam"]["m"]); dist = (hd - cm.translation).length if hd else 1e9; inview = hd is not None and dist < 14
    cam = camera(d, W, H, {"rock": 5.6, "one": 3.2, "camp": 2.4}.get(kind, 4) if inview else None, hd)
    if hd is not None: actor(fm, d)
    # motion blur for the camera and all stiff parts
    nb = [fm.frame(j) if 0 <= j < len(fm.ts) and abs(fm.ts[j] - t) < .06 and shot(fm.ts[j]) == kind else None for j in (i - 1, i + 1)]
    if any(nb):
        def at(e, k): return {"cam": e["cam"]["m"], **{o["g"]: o["m"] for o in e["obj"] if o.get("act")}, **{"head" + h["look"]: h["m"] for h in e["head"]}}.get(k)
        E = [(at(e, "cam") and e) if e else None for e in nb]; T_ = [{"cam": e["cam"]["m"], **{o["g"]: o["m"] for o in e["obj"] if o.get("act")}, **{"head" + h["look"]: h["m"] for h in e["head"]}} if e else None for e in nb]
        for ob, k in [(cam, "cam")] + KEYS:
            M0 = ob.matrix_world.copy()
            for f, M in ((9, T_[0] and T_[0].get(k)), (10, 0), (11, T_[1] and T_[1].get(k))):
                if M is None: continue
                ob.matrix_world = M0 if M == 0 else UP @ mat4(M); ob.rotation_mode = "QUATERNION"; q = ob.matrix_world.to_quaternion(); q0 = M0.to_quaternion(); ob.rotation_quaternion = q if q.dot(q0) > 0 else -q
                for p in ("location", "rotation_quaternion"): ob.keyframe_insert(p, frame=f)
        sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .35
    sc.frame_set(10)
    if kind == "camp":
        area("fire", hd + Vector((.4, -1.3, -.6)), hd + Vector((0, 0, -.3)), 1.1, (1, .27, .045), 70); area("key", hd + Vector((-1.7, -.8, .9)), hd, .8, (1, .80, .62), 24); area("rim", hd + Vector((1.3, 1.3, 1.2)), hd + Vector((0, 0, -.1)), .7, (.36, .50, 1), 85); area("fill", hd + Vector((-1.6, 1.6, .2)), hd, 1.4, (.34, .42, 1), 8); area("top", hd + Vector((-.3, .6, 1.4)), hd, .7, (.75, .82, 1), 16); ember(300, (-1.4, -.9, -.6), (4.5, 3, 3.4), t)
        g = [o for o in bpy.data.objects if o.name.startswith("flame")]
    elif inview:
        beauty(cam, hd, W=1. if kind == "one" else .9, side=-1); ember(260, hd + Vector((-3, -3, -2)), hd + Vector((3, 3, 2.4)), t, .0045)
        if kind == "one": area("fire", hd + Vector((1.1, .9, -.5)), hd, 1., (1, .25, .04), 80)
    if kind != "camp": sun((-.5, -.75, -.45), 1.7, (1, .55, .30))
    for h in hits(t): impact(t - h, UPV((-.066, 1.50, .575)))
    return t
def UPV(p): return (p[0], -p[2], p[1])
world(**SKY); settings(SM, look="AgX - High Contrast", ev=.35, gpu=GPU); sc.render.image_settings.file_format = "PNG"
for i in range(len(fm.ts)):
    if i % PART[1] != PART[0]: continue
    if ONLY and min(abs(fm.ts[i] - x) for x in ONLY) > .021: continue
    fn = f"{OUT}/{round(fm.ts[i] * 24):06d}.jpg"
    if os.path.exists(fn): continue
    a = time.time(); t = frame(i); b = time.time(); raw = f"{OUT}/raw{PART[0]}.png"; sc.render.filepath = raw; bpy.ops.render.render(write_still=True); c = time.time(); e = max([math.exp(-(t - h) * 12) for h in hits(t) if t >= h] or [0]); post.file(raw, fn + ".tmp.jpg", grain=.004, bloom=.55 + .5 * e, seed=i); os.replace(fn + ".tmp.jpg", fn); print(f"{t:.2f} set {b - a:.0f}s, light {c - b:.0f}s", flush=True)
