# stills of the new places: python hiccup/look2.py DUMP TIME PLACE OUT W H SAMPLES
import sys, os, time; t0 = time.time(); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); SRC, T_, PLACE, OUT, W, H, SM = sys.argv[1:8]; T_, W, H, SM = float(T_), int(W), int(H), int(SM)
from world import *; import world as wd, post
clear(); settings(SM, look="AgX - Medium High Contrast", ev=.15); sc = bpy.context.scene; pp.start(os.environ["HIC_MPFB"]); sc.render.image_settings.file_format = "PNG"; fm = Film(SRC); i = min(range(len(fm.ts)), key=lambda j: abs(fm.ts[j] - T_)); d = fm.frame(i)
W_ = {h["id"] for h in d["head"] if h["look"] == "wexby"}; d["head"] = [h for h in d["head"] if h["id"] in W_]; d["obj"] = [o for o in d["obj"] if not o.get("act") or o["act"]["id"] in W_]; ex = getattr(wd, PLACE)(); hd = next((UP @ mat4(h["m"])).translation for h in d["head"] if h["look"] == "wexby"); cam = camera(d, W, H, 3.2, hd); KEYS.clear(); HELD["lit"] = []; actor(fm, d)
for o in d["obj"]:
    if o.get("act") or o["mat"]["k"] != "toon" or o["mat"].get("c") != "#e0a01c": continue
    P, I = fm.shape(o); q = mesh("chair", P, tri=I.reshape(-1, 3), mat=m_paint("#e0a01c", .38, .30), M=UP @ mat4(o["m"]), smooth=True, sharp=30); b = q.modifiers.new("b", "BEVEL"); b.width = .009; b.segments = 3; b.limit_method = "ANGLE"
if PLACE == "cafe": june_()
beauty(cam, hd, key=(1, .86, .68), rim=(1, .86, .62), W=2.0, side=-1); print("set", round(time.time() - t0, 1), flush=True); sc.render.filepath = OUT + ".png"; bpy.ops.render.render(write_still=True); a = np.asarray(Image.open(OUT + ".png").convert("RGB"), np.float32) / 255; Image.fromarray((post.finish(a, bloom=.5, vig=.35, grain=.004) * 255 + .5).astype(np.uint8)).save(OUT + ".jpg", quality=94); print("done", round(time.time() - t0, 1))
