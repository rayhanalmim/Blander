"""Do the feet stand on the real ground? Compares the list of tools/feet.js with the finished 3D world, no picture is drawn.
   FILM_FEET=LIST.json [FEET_PART=0/2] python shadow/film.py EMPTY_FOLDER OUT 64 36 1 0/1 -     (film 4: FILM_PLACES=places4 PYTHONPATH=pyramid, film 5: places5, troy:pyramid)
Good: between -2 cm and +2 cm for people, the same share of his size for the giant. Every other foot is written down with its second."""
import os, json, math, time, collections, bpy
from mathutils import Vector
SOFT = ("dry", "grass", "meadow", "poppy", "reed", "flower", "leaf", "spark", "ember", "dust", "p6", "man6", "herd", "army", "smoke", "wheat", "hair", "sun", "sky", "cloud", "cone", "beam", "haze", "fog")
LOOK = ("tod", "grass", "ng", "clear", "stalls", "hills", "mount", "people", "trees", "free", "ladders")   # film 5: these change the picture, not the height of the ground
GIANT = "places5" in os.environ.get("FILM_PLACES", "")
def run(g):
    f = os.environ["FILM_FEET"]; L = [q for p in f.split(",") for q in json.load(open(p)) if not q.get("bad")]; a, b = map(int, os.environ.get("FEET_PART", "0/1").split("/")); W = collections.OrderedDict()
    for q in L: W.setdefault((q["place"], json.dumps([e for e in q["v"] or [] if e[0] not in LOOK] if GIANT else q["v"])), []).append(q)
    giant = GIANT; K = 28.57 if giant else 1.; bad = []; n = 0; only = os.environ.get("FEET_PLACE")
    for wi, ((pl, vs), Q) in enumerate(W.items()):
        if wi % b != a or (only and pl != only): continue
        t0 = time.time(); q = Q[0]; I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 2, 8, 1]; d = dict(post=dict(place=pl, v=(json.loads(vs) + [["people", 0], ["trees", 0], ["hills", 0], ["mount", 0]]) if giant else q["v"]), t=q["t"], shot=q["shot"], cam=dict(m=I, fov=40), obj=[], head=[], last=(q["t"], I, 40))
        try: g["build"](d)
        except Exception as e: import traceback; print("WORLD", pl, vs, traceback.format_exc()[-500:], flush=True); continue
        keep = g["NOW"]["keep"]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
        def under(x, y, z, up, down=60.):   # the first hard thing under a point that is a little higher than the foot
            o = Vector((x, y, z + up))
            for _ in range(24):
                h, p, nm, _i, ob, _m = sc.ray_cast(dg, o, Vector((0, 0, -1)), distance=down + up)
                if not h: return None
                k = (ob.original.name if ob.original else ob.name).lower()
                if not any(s in k for s in SOFT) and abs(nm.z) > .2: return p.z, k
                o = Vector((x, y, p.z - .004))
            return None
        def test(who, q, x, y, z, up, tol):
            nonlocal n; n += 1; r = under(x, y, z, up)
            if r is None: bad.append((round(q["t"], 2), pl, who, "nothing under it", "")); return
            e = z - r[0]
            if abs(e) > tol: bad.append((round(q["t"], 2), pl, who, round(e * 100), r[1]))
        for q in Q:
            for i, (x, y, z, air, lift) in enumerate(q["feet"]): air or test(f"Wexby foot {i} (lift {lift * 100:.0f})", q, x * K, -z * K, (y - max(0, lift)) * K, .30 * K if giant else .25, .022 * K if giant else .022)
            for c in q["cast"]: test(c[0], q, c[1], -c[2], c[7] if len(c) > 7 else 0., .5, .03)
            if giant:   # who is much higher than the ground stands on a hand, a wall or a horse: look at the pictures for these
                gz = g["PLACES"]["troy"]["make"].__globals__["stand5"]
                for c in q["folk"]: c[5] or (c[4] is not None and c[4] > gz(c[2], c[3]) + 1.5) or test(c[0], q, c[2], c[3], float(gz(c[2], c[3])) if c[4] is None else c[4], .6, .05)
                for c in q["crowd"]: test("crowd", q, c[0], c[1], float(gz(c[0], c[1])), .6, .06)
                for c in q["army"]: c[1] == "fly" or (c[4] or 0) > 20 or (c[5] is not None and c[5] < -.5) or test("army", q, c[2], c[3], c[5] if c[5] is not None else float(gz(c[2], c[3])), .6, .06)
            else:
                dn = g["PLACES"]["giza"]["make"].__globals__["dune"]
                for c in q["herd"]: test("herd", q, c[2], c[3], float(dn(c[2], c[3])), .5, .05)
        print("WORLD", pl, vs[:80], len(Q), "moments", f"{time.time() - t0:.0f}s", flush=True)
    print("CHECKED", n, "feet and people,", len(bad), "not on the ground")
    G = collections.OrderedDict()
    for t, pl, who, e, k in bad: G.setdefault((pl, who.split(" (")[0], k), []).append((t, e))
    for k, v in G.items(): c = collections.Counter(int(t) for t, _ in v); print("BAD", k, len(v), v[:7], "seconds:", dict(c.most_common(12)))
