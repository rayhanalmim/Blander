"""Every place of film 4: how it is made once (make) and what changes in every picture (move). film.py finds them here."""
from giza import *; import giza, snake as sn, cat as ct, around as ar
def beauty(C, hd, p, key, rim, W):   # soft film light on the face
    if hd is None or p.get("nokey"): return
    rt = Vector(C.col[0][:3]); up = Vector((0, 0, 1)); fw = -Vector(C.col[2][:3]); k = p.get("key", 1.); s = p.get("ks", -1); area("key", hd + rt * 1.5 * s + up * .9 - fw * 1.8, hd, 1.1, p.get("keyc", key), 60 * W * k); area("rimk", hd - rt * 1.2 * s + up * .8 + fw * 1.5, hd, .7, p.get("rimc", rim), 120 * W * k)
def giza_make(d):
    v = dict(d["post"].get("v") or {}); land(); k = v.get("k", 1.); k > .004 and pyramid(k, hole=(17.2, 20)); pylon(); notehole()
    now = v.get("now", 0); ar.front(v); ar.cliffs()
    if v.get("city"): city()
    if v.get("hut", 1): o = copy(shape("hut", hut), (-7.5, 11, float(dune(-7.5, 11)) - .02), -14)
    for i, (x, y) in enumerate(((-13, 15), (-11.5, 19), (14, 24), (17, 21), (-24, 30), (26, 33), (-30, 26), (31, 28))): copy(shape(f"palm{i % 3}", lambda i=i: palm(i % 3)), (x, y, float(dune(x, y)) - .1), i * 77, .8 + .1 * (i % 3), "palm")
    ar.river(); ar.ground_(); v.get("home", 1) and v.get("hut", 1) and ar.home(); (ar.today(v), ar.ruins()) if now else ar.work()
    pots((-10.6, 8.2), 5); pots((-4.6, 8.4), 3, 4); rg = np.random.default_rng(6)
    for i in range(60): a, r = rg.uniform(0, TAU), rg.uniform(14, 90); x, y = r * math.cos(a), r * math.sin(a) + 12; abs(x) > 6 and y < DY - 5 and put(("rock_07", "boulder_01", "moon_rock_03")[i % 3], (x, y, float(dune(x, y)) - .1), rg.uniform(0, 360), rg.uniform(.15, .7))
def giza_move(p, t, d, C, hd):
    from inside import flame, passage
    key, rim, W = sky(p.get("tod", "morn"), C, t, p.get("amb", 1.)); v = dict(p.get("v") or {}); v.get("bowls", 1) and p.get("tod") in ("eve", "red", "night", "dark") and [flame((s * 6.3, y, float(dune(s * 6.3, y)) + 2.35), t, 1.5, .9, int(y) + s) for s in (-1, 1) for y in ar.BOWLY]; door(p.get("door", 0.), p.get("lock", 0.)); p.get("door", 0.) > .02 and passage(t); p.get("np") is not None and newpyr(p["np"], lift=p.get("lift")); p.get("top") and topstone(*p["top"]); things(p, t, C); beauty(C, hd, p, key, rim, W)
def things(p, t, C):   # everything that can be in any place: cats, the snake, jars, stones, notes
    for c in p.get("cats", []):
        ct.cat(**c)
        if c.get("s", 1) > 15:   # light for a giant: warm from the front, cool or red at the edge
            h = Vector(c["at"]) + Vector((0, 0, c["s"] * .62)); v = (C.translation - h).normalized(); r = v.cross(Vector((0, 0, 1))).normalized(); q = c["s"]; tod = p.get("tod", "morn"); w, e, k1, k2 = {"night": ((1., .66, .36), (.45, .65, 1.), 26., 120.), "red": ((1., .80, .62), (1., .45, .20), 26., 60.), "eve": ((1., .82, .62), (1., .6, .35), 14., 40.)}.get(tod, ((1., .9, .75), (1., .9, .75), 0., 0.))
            if k1: area("catkey", tuple(h + v * q * .9 - r * q * .9 - Vector((0, 0, q * .35))), tuple(h), q * .35, w, k1 * q * q); area("catrim", tuple(h - v * q * .8 + r * q * .8 + Vector((0, 0, q * .5))), tuple(h), q * .3, e, k2 * q * q)
    for s in p.get("snakes", []):
        sn.snake(**{"t": t, **s}); r = s.get("r", 1)
        if r > 1.2:   # light for its face, and a cold edge
            h = Vector(s["path"][0]); v = (C.translation - h).normalized(); q = v.cross(Vector((0, 0, 1))).normalized(); area("snkey", tuple(h + v * r * 5 + q * r * 3 + Vector((0, 0, r * 1.2))), tuple(h), r * 1.6, (1., .80, .55), 330 * r * r); area("snrim", tuple(h - v * r * 3 - q * r * 4 + Vector((0, 0, r * 4))), tuple(h), r * 1.5, (.50, .62, 1.), 900 * r * r)
    for j in p.get("jars", []): jar(*j)
    for s in p.get("stones", []): x, y, z, h, rz = s[:5]; rg = np.random.default_rng(int(s[5]) if len(s) > 5 else 1); bricks([(x, y, z + h)], [(h, h * .92, h)], [LIME * .55 + WARM * .45], more.newm() if len(s) > 6 and s[6] else m_block("sandstone_cracks", .55, .9), rz, "stone", h * .06)
PLACES = {"giza": dict(make=giza_make, move=giza_move, look="High Contrast", ev=.1)}
import inside
PLACES["hall"] = dict(make=inside.hall_make, move=inside.hall_move, look="High Contrast", ev=-.12)
PLACES["clock"] = dict(make=inside.clock_make, move=inside.clock_move, look="High Contrast", ev=.02)
import king as K, people as pp, more
NEWBOY = os.environ.get("BOY6", "1") != "0"   # BOY6=0: the old, simple boy
if NEWBOY: import boy6; K.kidhead = boy6.kidhead; K.drape = boy6.drape; K.BOYBELT = True   # the boy with a real face
from mathutils import Vector as Vec
def note_at(q): z = Vec(q["n"]); y = Vec(q["up"]); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); return Matrix(((x.x, y.x, z.x, q["at"][0]), (x.y, y.y, z.y, q["at"][1]), (x.z, y.z, z.z, q["at"][2]), (0, 0, 0, 1)))
_things = things
def things(p, t, C):   # also the notes, and what the people wear
    _things(p, t, C); more.cast(p, t, C)
    for q in p.get("notes", []): inside.note(note_at(q), q["txt"], q["seed"], q["w"], q["bend"])
    for g in p.get("great", []): import pharaoh; pharaoh.great(**g)
    p.get("fall") and sandfall(t, p["fall"]); p.get("dust") and dustcloud(C, t, p["dust"])
    for id, P in pp.ALL.items():
        if P["on"] and id in ("boy", "eg1", "eg2", "eg4"): id == "boy" and K.headM(P); K.collar(P, .86 if id == "boy" else 1., belt=id != "boy" or p.get("mask") != 1)
        if P["on"] and id == "boy":
            m = p.get("mask", 0); K.robe(P); md = next((q[6] for q in p.get("cast", []) if q[0] == "boy"), {}); K.kidhead(P, md, t, m != 1, p.get("boylook", (0., 0.))); m == 1 and K.on_head(P, p.get("maskup", 0.))
            if m != 1 and p["place"] != "giza": h = K.headM(P).translation; v = (C.translation - h).normalized(); r = v.cross(Vec((0, 0, 1))).normalized(); area("boykey", tuple(h + v * 1.3 + r * .7 + Vec((0, 0, .5))), tuple(h), .7, (1., .84, .64) if not NEWBOY else (1., .95, .88), 20 if not NEWBOY else 40)
            if m != 1 and NEWBOY: h, d = K.headM(P).translation, K.headM(P).to_3x3().normalized() @ Vec((0, -1, 0)); v = (C.translation - h).normalized(); d.dot(v) > .2 and area("boyfill", tuple(h + d * .75 + v * .45 - Vec((0, 0, .05))), tuple(h), .45, (1., .93, .86), 7.5 if p["place"] != "giza" else 3.5)   # a soft light that goes with his face
            if m != 1 and NEWBOY: h = K.headM(P).translation; v = C.translation - h; v.z = 0; v.normalize(); area("boylow", tuple(h + v * .95 - Vec((0, 0, .85))), tuple(h - Vec((0, 0, .38))), .6, (1., .92, .82), 7 if p["place"] != "giza" else 3)   # and one from below, for the undersides of his sleeves
            if m == 2:   # he holds it with both hands in front of him
                bpy.context.view_layer.update(); r = P["rig"]; h = [r.matrix_world @ r.pose.bones[f"finger3-1.{s}"].head for s in "LR"]; f = r.matrix_world.to_3x3().normalized() @ Vec((0, -1, 0)); K.mask(Matrix.Translation((h[0] + h[1]) / 2 + f * .09 + Vec((0, 0, -.10))) @ Matrix.Rotation(r.rotation_euler.z, 4, "Z") @ Matrix.Rotation(math.radians(-28), 4, "X") @ Matrix.Scale(.150 * r.scale[0], 4))
def _pic(f): return lambda *a: getattr(__import__("pic4"), f)(*a)
PLACES["pic"] = dict(make=_pic("make"), move=_pic("move"), look="High Contrast", ev=.05)   # only the picture on YouTube
