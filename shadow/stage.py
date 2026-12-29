"""Tools of film 3: many people at once, the living shadow, the small sun, the sign with three points, light beams. Blender space: x right, y away, z up."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, HERE + "/../" + p) for p in ("cine", "hiccup")]; sys.path.insert(0, HERE)
from far import *; import far; from world import *; import world as wd; from bl import _m
HERE = os.path.dirname(os.path.abspath(__file__)); TAU = 2 * math.pi
G_ = dict(race=(0, .2, .8), brows="eyebrow012", skin="young_caucasian_male", hair="short02"); SUIT = ["male_worksuit01", "matcreator_mc-scifi-armor_jupiter7", "shoes03", "culturalibre_motorcycle_helmet"]
FEM = dict(gender=0, brows="eyebrow002", race=(0, .1, .9)); ROBE = ["mindfront_kimono", "shoes02"]
pp.CAST.update({
    "guard": dict(G_, gender=1, age=.5, muscle=.75, weight=.5, height=.58, clothes=SUIT, paint={"worksuit": (.60, .75, .42), "jupiter7": (.58, .35, .80), "helmet": (None, 0., 1.5)}, head=1.22),
    "guard2": dict(G_, gender=0, age=.5, muscle=.6, weight=.42, height=.55, clothes=SUIT, paint={"worksuit": (.60, .75, .42), "jupiter7": (.58, .35, .80), "helmet": (None, 0., 1.5)}, head=1.22),
    "vega": dict(FEM, age=.66, muscle=.5, weight=.42, height=.60, skin="middleage_caucasian_female", hair="toigo_curled_under_bob", eyes=.30, clothes=["male_elegantsuit01", "shoes03"], paint={"elegantsuit": (.60, .9, .62), "under_bob": (None, 0., 2.0)}, mood={"mouth-corner-puller": .1}),
    "girl": dict(FEM, age=.19, muscle=.4, weight=.45, height=.40, skin="young_caucasian_female", hair="braid01", eyes=.42, clothes=["toigo_camisole_dress_with_full_skirt", "toigo_ballet_flats"], paint={"camisole": (.03, 1.8, 1.7), "braid": (.05, 1.3, 1.6)}),
    "desk1": dict(G_, gender=1, age=.5, muscle=.5, weight=.5, height=.55, hair="short04", clothes=["male_elegantsuit01", "shoes03"], paint={"elegantsuit": (.60, .5, .8)}), "desk2": dict(FEM, age=.5, muscle=.4, weight=.45, height=.52, skin="young_caucasian_female", hair="toigo_curled_under_bob", clothes=["male_elegantsuit01", "shoes03"], paint={"elegantsuit": (.60, .3, 1.1), "bob": (.06, 1.2, .5)}),
    "mother": dict(FEM, age=.55, muscle=.4, weight=.45, height=.50, skin="young_caucasian_female2", hair="long01", clothes=ROBE, paint={"kimono": (.52, 1.6, 1.76)}),
    "man1": dict(G_, gender=1, age=.5, muscle=.5, weight=.45, height=.55, clothes=ROBE, paint={"kimono": (.62, 1.7, 1.6)}), "man2": dict(G_, gender=1, age=.6, muscle=.5, weight=.6, height=.5, clothes=ROBE, paint={"kimono": (.08, 1.6, 2.4)}, hair="short04"),
    "wom1": dict(FEM, age=.5, muscle=.4, weight=.45, height=.5, skin="young_caucasian_female", hair="toigo_curled_under_bob", clothes=ROBE, paint={"kimono": (.93, 1.5, 2.56), "bob": (.06, 1.2, .5)}), "wom2": dict(FEM, age=.5, muscle=.4, weight=.42, height=.55, skin="young_caucasian_female2", hair="rehmanpolanski_hair_bun_brown", clothes=ROBE, paint={"kimono": (.45, 1.5, 1.92)}),
    "old1": dict(G_, gender=1, age=.55, muscle=.45, weight=.45, height=.5, hair="short04", clothes=["rehmanpolanski_viking_tunic", "rehmanpolanski_viking_pants", "rehmanpolanski_viking_boots"], paint={"tunic": (.08, .9, 3.2)}), "old2": dict(FEM, age=.5, muscle=.4, weight=.45, height=.5, skin="young_caucasian_female", hair="long01", clothes=ROBE, paint={"kimono": (.09, 0.9, 1.76)}),
    "gold": dict(G_, gender=1, age=.8, muscle=.4, weight=.7, height=.5, skin="old_caucasian_male", hair="short04", clothes=ROBE, paint={"kimono": (.12, 1.8, 1.1), "short04": (None, 0., 2.6)}), "king2": dict(G_, gender=1, age=.7, muscle=.4, weight=.5, height=.6, skin="middleage_caucasian_male", hair="short02", clothes=ROBE, paint={"kimono": (.98, 1.9, 2.56)}),
    "giant": dict(G_, gender=1, age=.55, muscle=1., weight=.75, height=.9, skin="middleage_caucasian_male", hair="short02", clothes=["rehmanpolanski_viking_tunic", "matcreator_mc-scifi-armor_jupiter7", "rehmanpolanski_viking_pants", "rehmanpolanski_viking_boots", "culturalibre_warrior_helmet"], paint={"jupiter7": (.09, 1.2, .9), "warrior_helmet": (.09, 1.2, 1.2)}, head=1.2)})
# ---- poses
def p_kneel(P, k):   # on the right knee, head low. k: 0 kneeling .. 1 standing
    a = lambda p, q: tuple(x + (y - x) * k for x, y in zip(p, q)); pp.leg(P, "L", a((.16, -1, .02), (.05, -.02, -1)), a((.0, .10, -1), (.02, .05, -1))); pp.leg(P, "R", a((-.10, .10, -1), (-.05, -.02, -1)), a((-.04, 1, -.02), (-.02, .05, -1))); pp.aim(P, "foot.L", (.06, -1, -.25)); pp.aim(P, "foot.R", a((-.02, .9, -.45), (-.06, -1, -.25)))
    pp.turn(P, "spine03", 16 * (1 - k), 0, 0); pp.turn(P, "head", 22 * (1 - k) - 6 * k, 0, 0); pp.arm(P, "R", a((-.16, -.16, -1), (-.26, .02, -1)), a((.02, -.10, -1), (-.12, -.22, -1)), None, 70); pp.arm(P, "L", a((.24, -.42, -.9), (.26, .02, -1)), a((-.10, -1, -.18), (.12, -.22, -1)), None, 60)
def p_run(P, k):
    w = math.sin(k * TAU); a = [max(0, -math.cos(k * TAU)), max(0, math.cos(k * TAU))]; pp.turn(P, "spine03", 14, 0, 6 * w)
    for (sd, q), s_, b in zip((("L", 1), ("R", -1)), (w, -w), a): pp.leg(P, sd, (.04 * q, -.75 * s_ - .30 * b, -1), (.02 * q, .55 + 1.7 * b - .30 * s_, -1)); pp.arm(P, sd, (.25 * q, .85 * s_, -1), (-.10 * q, -1, .15 + .35 * s_), None, 65)
def p_dance(P, k):
    a, b = math.sin(k * TAU), math.cos(k * TAU); pp.turn(P, "spine03", 3, 10 * a, 9 * b); pp.turn(P, "head", 0, 8 * b, 10 * a); pp.leg(P, "L", (.12, -.10 - .30 * max(0, a), -1), (.0, .10 + .5 * max(0, a), -1)); pp.leg(P, "R", (-.12, -.10 - .30 * max(0, -a), -1), (.0, .10 + .5 * max(0, -a), -1))
    pp.arm(P, "L", (.75, -.25, -.1 + .7 * a), (.25, -.35, .9), (.2, -.2, 1), 12); pp.arm(P, "R", (-.75, -.25, -.1 - .7 * a), (-.25, -.35, .9), (-.2, -.2, 1), 12)
def p_point(P, k): legs(P, .07); pp.arm(P, "L", (.28, .02, -1), (.12, -.25, -1), None, 25); pp.arm(P, "R", mixv((-.28, .02, -1), (-.30, -.62, -.75), k), mixv((-.12, -.22, -1), (.0, -.75, -.72), k), mixv((-.05, -.2, -1), (0, -.7, -.75), k), 55); pp.turn(P, "head", 22 * k, 0, 0); [setattr(P["rig"].pose.bones[f"finger2-{j}.R"], "rotation_euler", (0, 0, 0)) for j in (1, 2, 3)] if k > .5 else None
def p_radio(P, k): legs(P, .08); pp.arm(P, "L", (.28, .02, -1), (.12, -.25, -1), None, 25); pp.arm(P, "R", (-.45, -.45, -.80), (.42, -.45, .85), (.3, -.2, 1), 60); pp.turn(P, "head", 4, 0, 0)
def p_look(P, k): legs(P, .06); two(P, (.24, .04, -1), (.08, -.25, -1), (.02, -.2, -1), 28); pp.turn(P, "head", -14 * k, 0, 0)
def p_mask(P, k): legs(P, .05); two(P, mixv((.26, .02, -1), (.50, -.60, -.55), k), mixv((.12, -.22, -1), (-.55, -.45, .95), k), mixv((.05, -.15, -1), (-.2, -.2, 1), k), 25)   # both hands at the mask
def p_cower(P, k): legs(P, .08); pp.turn(P, "spine03", 18, 0, 0); pp.turn(P, "head", 18, 0, 0); two(P, (.50, -.55, -.6), (-.5, -.5, .9), (-.2, -.1, 1), 30)
def p_wave(P, k): legs(P, .06); pp.arm(P, "L", (.28, .02, -1), (.12, -.25, -1), None, 25); pp.arm(P, "R", (-.72, -.22, .25), (-.25 + .3 * math.sin(k * 7), -.15, 1), (-.1, -.1, 1), 5); pp.turn(P, "head", -4, 0, 5)
def p_shy(P, k): legs(P, .05); two(P, (.26, -.10, -1), (-.42, -.65, -.70), (-.5, -.6, -.6), 40); pp.turn(P, "head", 24, 14, 0)   # looks at his own shoes
def p_step(P, k): pp.leg(P, "L", (.10, -.25 * (1 - k), -1), (.02, .1, -1)); pp.leg(P, "R", (-.10, .30 * k, -1), (-.02, .25 * k, -1)); two(P, (.34, .05, -1), (.05, -.45, -1), None, 50); pp.turn(P, "spine03", -6 * k, 0, 0)
def p_hold(P, k): legs(P, .05); pp.arm(P, "L", (.55, -.30, .15), (.10, -.45, .85), (.1, -.3, .9), 60); pp.arm(P, "R", (-.26, .02, -1), (-.12, -.22, -1), None, 25); pp.turn(P, "head", -24, 0, 0)   # a child that holds a sleeve and looks up
wd.POSE.update({n[2:]: f for n, f in list(globals().items()) if n.startswith("p_")})
LIVE = [None]   # film 4 and later: a function (person, t, id) that lets a posed person live
# ---- many people: one person is dressed, posed and pressed into one shape, then only copies are placed
HERD = {}
def press(id, ps, k=0., mask=None, sub=True, **mood):   # returns a shape with all paints
    key = (id, ps, round(k, 3), mask)
    if key in HERD: return HERD[key]
    P = wd.folk(id, (0, 0, 0), 0, None, wd.POSE[ps], 1., k, **mood); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []; uvn = "UVMap"
    armour(P); dg = bpy.context.evaluated_depsgraph_get()
    for o in P["all"]:
        if o.type != "MESH" or o.hide_render: continue
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world); base = len(mats); mats += [m for m in me.materials] or [None]
        if me.uv_layers: me.uv_layers[0].name = uvn
        for p in me.polygons: p.material_index += base
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    if mask: me = mask_on(P); me2 = me.data.copy(); me2.transform(me.matrix_world); base = len(mats); mats += list(me2.materials); [setattr(p, "material_index", base) for p in me2.polygons]; me2.uv_layers[0].name = uvn; bm.from_mesh(me2); bpy.data.meshes.remove(me2); bpy.data.objects.remove(me)
    out = bpy.data.meshes.new(f"herd_{id}_{ps}"); bm.to_mesh(out); bm.free(); [out.materials.append(m) for m in mats]; out.use_fake_user = True; [setattr(p, "use_smooth", True) for p in out.polygons]
    z = min(v.co.z for v in out.vertices); out.transform(Matrix.Translation((0, 0, -z))); r = P["rig"]; h = (r.matrix_world @ r.pose.bones["head"].matrix).copy(); h.translation.z -= z; pp.show(P, False); HERD[key] = (out, h); return HERD[key]
def mask_me():   # a white mask with his face
    if "mask" in HERD: return HERD["mask"]
    na, nb = 40, 64; P = []; U = []; F = []
    for i in range(na + 1):
        for j in range(nb): a = i / na * 1.28; b = TAU * j / nb; x, y, z = math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a); P.append((x, y * 1.06, z)); U.append((x * .5 + .5, y * .5 + .5))
    F = [(i * nb + j, i * nb + (j + 1) % nb, (i + 1) * nb + (j + 1) % nb, (i + 1) * nb + j) for i in range(na) for j in range(nb)]; n = N("mask"); im = bpy.data.images.load(HERE + "/art/mask.png", check_existing=True); im.use_fake_user = True; c = n("TexImage", {"image": im}, Vector=n("TexCoord").outputs["UV"]).outputs[0]; mt = n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.28, Coat_Weight=.5, Coat_Roughness=.1)); mt.use_fake_user = True
    o = mesh("mask", P, F=F, mat=mt, uv=U, smooth=True); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .05; q.offset = -1; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.use_fake_user = True; [setattr(p, "use_smooth", True) for p in me.polygons]; HERD["mask"] = me; return me
def mask_on(P, up=0., r=.150):   # up: 0 in front of the face .. 1 pushed up on the head
    dg = bpy.context.evaluated_depsgraph_get(); e = next(o for o in P["all"] if "high-poly" in o.name or "eyes" in o.name.lower()); q = e.evaluated_get(dg); me = q.to_mesh(); v = np.array([tuple(q.matrix_world @ x.co) for x in me.vertices]); q.to_mesh_clear(); c = Vector(v.mean(0)); rg_ = P["rig"]; b = rg_.pose.bones["head"]; R = (b.matrix.to_3x3().normalized() @ rg_.data.bones["head"].matrix_local.to_3x3().normalized().inverted()); R = rg_.matrix_world.to_3x3().normalized() @ R; s = rg_.scale[0] * P["c"].get("head", 1.42) / 1.42 * (.86 if P["c"]["age"] < .3 else 1.)
    ctr = c + R @ Vector((0, .098, -.022)) * s; X = R @ Vector((1, 0, 0)); Rt = Matrix.Rotation(-up * 1.17, 3, "X"); B_ = R @ Rt @ Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); o = bpy.data.objects.new("mask", mask_me()); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(ctr + R @ Vector((0, .014 * up, .053 * up)) * s) @ B_.to_4x4() @ Matrix.Scale(r * s * (1 + .16 * up), 4); return o
def copy(me, at, rz=0., s=1., name="crowd"): o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(s, 4); return o
def armour(P):   # the plates lie on the clothes, not in them; and a warm line of light in the helmet
    if P.get("armour"): return
    P["armour"] = True
    for o in list(P["all"]):
        if "jupiter7" in o.name: q = o.modifiers.new("out", "DISPLACE"); q.strength = .007; q.mid_level = 0.; q = o.modifiers.new("thick", "SOLIDIFY"); q.thickness = .006; q.offset = 1
        if "motorcycle" in o.name:
            b = P["rig"].pose.bones["head"]; keep = b.matrix_basis.copy(); v = np.array([x.co for x in o.data.vertices]); lo, hi = v.min(0), v.max(0); c, r = (lo + hi) / 2, (hi - lo) / 2; z = c[2] + r[2] * .10; q = []
            for h in (-.020, .020): q += [(c[0] + r[0] * 1.035 * math.sin(a), c[1] - r[1] * 1.045 * math.cos(a), z + h) for a in np.linspace(-1.15, 1.15, 28)]
            m = mesh("visor", q, F=[(i, i + 1, 28 + i + 1, 28 + i) for i in range(27)], mat=m_glow("#ffb347", 5.), smooth=True); g = m.vertex_groups.new(name="head"); g.add(list(range(56)), 1., "REPLACE"); m.parent = o.parent; m.matrix_parent_inverse = o.matrix_parent_inverse.copy(); m.matrix_basis = o.matrix_basis.copy(); ar = m.modifiers.new("a", "ARMATURE"); ar.object = P["rig"]; q_ = m.modifiers.new("s", "SOLIDIFY"); q_.thickness = .008; P["all"].append(m)
    bpy.context.view_layer.update()
# ---- paints
def m_white(col="#dfe3ea", rough=.32, coat=.35):   # white painted steel, a little used
    def f():
        n = N("whitewall"); p = n.pos(); a = n("TexNoise", Vector=p, Scale=1.1, Detail=8., Roughness=.62).outputs[0]; s = n("TexNoise", Vector=n.scale(p, (3., 3., .35)), Scale=5., Detail=9., Roughness=.7).outputs[0]; d = n.math("MULTIPLY", n.rng(s, .54, .72), .35); c = n.mix(n.rng(a, .35, .7, 0, .22), lin(col), lin("#a9b2bf")); c = n.mix(d, c, lin("#7d8592")); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=n.math("ADD", rough, n.math("MULTIPLY", a, .16)), Coat_Weight=coat, Coat_Roughness=.10, Normal=n("Bump", Strength=.12, Distance=.004, Height=s)))
    return once(("white", col, rough), f)
def m_metal(col="#8b95a5", rough=.30): 
    def f():
        n = N("metal"); p = n.pos(); a = n("TexNoise", Vector=p, Scale=3.2, Detail=9., Roughness=.68).outputs[0]; b = n("TexNoise", Vector=n.scale(p, (1, 1, 22)), Scale=6., Detail=5.).outputs[0]; c = n.mix(n.rng(a, .40, .70), lin(col), tuple(v * .45 for v in lin(col)[:3]) + (1,)); return n.end(n("BsdfPrincipled", Base_Color=c, Metallic=.92, Roughness=n.math("ADD", rough, n.math("MULTIPLY", n.math("ADD", a, b), .14)), Normal=n("Bump", Strength=.16, Distance=.003, Height=n.math("ADD", a, n.math("MULTIPLY", b, .5)))))
    return once(("metal", col, rough), f)
def m_floor():   # polished white floor with fine joints: mirrors the lights
    def f():
        n = N("floor"); p = n.pos(); x, y, z = n.xyz(p); r = n("VectorMath", {"operation": "LENGTH"}, i0=p).outputs[1]; an = n.math("ARCTAN2", y, x); cr = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", r, 1 / 2.4)), .5)); ca = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", an, 24 / TAU)), .5)); j = n.math("MAXIMUM", n.rng(cr, .493, .497), n.rng(n.math("MULTIPLY", n.math("SUBTRACT", .5, ca), r), .04, .02))
        a = n("TexNoise", Vector=p, Scale=.8, Detail=9., Roughness=.65).outputs[0]; ring = n.math("MULTIPLY", n.rng(r, 4.62, 4.66), n.rng(r, 5.0, 4.96)); c = n.mix(n.rng(a, .35, .7, 0, .5), lin("#8d97a6"), lin("#6a7686")); c = n.mix(ring, c, lin("#1b2430")); c = n.mix(j, c, lin("#3c4653")); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=n.math("ADD", .09, n.math("MULTIPLY", n.rng(a, .4, .75), .30)), Coat_Weight=.5, Coat_Roughness=.04, Normal=n("Bump", Strength=.4, Distance=.004, Height=n.math("SUBTRACT", 1., j))))
    return once("floor", f)
def sign_im(sz=512, fg=(20, 26, 36), bg=None, ring=True):   # the sign with three points: nobody knows yet that it is a crown
    im = Im.new("RGBA", (sz * 2, sz * 2), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = sz * 2; c = fg + (255,)
    if ring: d.ellipse((q * .04, q * .04, q * .96, q * .96), outline=c, width=int(q * .045))
    for x, h, w in ((.29, .36, .085), (.5, .50, .10), (.71, .36, .085)): d.polygon([(q * (x - w), q * .70), (q * (x + w), q * .70), (q * (x if x == .5 else x + (.035 if x > .5 else -.035)), q * (.70 - h))], fill=c)
    return im.resize((sz, sz), Im.LANCZOS)
def m_sign(fg="#10151d", glow_=0., rough=.4):   # only the drawn part is there, the rest is clear
    def f():
        im = sign_im(); a = np.asarray(im, np.float32)[::-1] / 255; i = bpy.data.images.new("sign", im.width, im.height, alpha=True); i.pixels.foreach_set(a.ravel()); i.pack(); n = N("sign"); t = n("TexImage", {"image": i}, Vector=n("TexCoord").outputs["UV"]).outputs["Alpha"]; return n.end(n("MixShader", i0=t, i1=n("BsdfTransparent"), i2=n("BsdfPrincipled", Base_Color=lin(fg), Roughness=rough, Emission_Color=lin(fg), Emission_Strength=glow_)))
    return once(("sign", fg, glow_), f)
def shaft(at, r0, r1, h, col=(.75, .86, 1), k=.10, seg=64):   # a beam of light in dusty air, going down from at
    def f():
        n = N("shaft"); z = n.xyz(n.obj())[2]; e = n.math("SUBTRACT", 1., n("LayerWeight", Blend=.5).outputs["Facing"]); f_ = n.math("MULTIPLY", n.math("POWER", e, 2.2), n.rng(z, -h, -h * .15, .10, 1.)); w = n("TexNoise", Vector=n.scale(n.obj(), (1.4, 1.4, .10)), Scale=2., Detail=3.).outputs[0]; return n.end(n("AddShader", i0=n("BsdfTransparent"), i1=n("Emission", Color=(*col, 1), Strength=n.math("MULTIPLY", n.math("MULTIPLY", f_, n.rng(w, .3, .7, .55, 1.2)), k))))
    P = []; F = []; m = 12
    for j in range(m + 1): z = -h * j / m; r = r0 + (r1 - r0) * j / m; P += [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, TAU, seg, endpoint=False)]
    for j in range(m): F += [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
    o = mesh("shaft", P, F=F, mat=once(("shaft", col, k, h), f), smooth=True); o.location = at; return hidden(o)
# ---- the living shadow: Wexby's second body, laid flat on a wall or on the ground. It may do what he does not do
def crowned(P, T, M, k):   # the three points on its head; k: how tall
    if k <= .01: return []
    h = M.translation; out = []; R = Matrix.Rotation(0, 4, "Z")
    for x, z, w in ((-.155, .27, .06), (0, .40, .07), (.155, .27, .06)): p = [Vector((x - w, 0, .12)), Vector((x + w, 0, .12)), Vector((x * 1.25, 0, .12 + z * k))]; out.append(np.array([tuple(h + q) for q in p]))
    return out
def shade(fm, d, id, light, plane, box2, crown=0., px=1100, soft=2.2, wob=0., t=0., dark=(.004, .004, .010), op=.97, name="shade", lift=None, grid=(2, 2), long=None):
    """light: Vector (a lamp) or ("dir", Vector). plane: (point, x-axis, y-axis) the wall. box2: x0, x1, y0, y1 on the wall. lift(x, y): height of the ground"""
    O, X, Y = (Vector(v) for v in plane); Nn = X.cross(Y).normalized(); x0, x1, y0, y1 = box2; W_ = px; H_ = max(8, int(px * (y1 - y0) / (x1 - x0))); im = Im.new("L", (W_, H_)); dr = ImageDraw.Draw(im)
    def flat(P):   # to the wall
        P = np.asarray(P, np.float64); n_ = np.array(Nn); o = np.array(O)
        if isinstance(light, tuple): v = np.broadcast_to(np.array(light[1]), P.shape); s0 = P
        else: s0 = np.broadcast_to(np.array(light), P.shape); v = P - s0
        u = ((o - s0) @ n_) / (v @ n_ + 1e-9); q = s0 + v * u[:, None] - o; a, b = q @ np.array(X), q @ np.array(Y)
        if wob: a = a + wob * np.sin(b * 5.1 + t * 2.3) * .5 + wob * np.sin(b * 11. - t * 3.7) * .3; b = b + wob * np.sin(a * 6.3 + t * 1.9) * .4
        return np.stack([(a - x0) / (x1 - x0) * W_, (y1 - b) / (y1 - y0) * H_], 1)
    hm = next(h for h in d["head"] if h["id"] == id); M = UP @ mat4(hm["m"])
    for o in d["obj"]:
        if (o.get("act") or {}).get("id") != id or o["mat"]["k"] != "toon": continue
        P, I = fm.shape(o); T = I.reshape(-1, 3); m = np.array(UP @ mat4(o["m"])); Q = flat(P @ m[:3, :3].T + m[:3, 3]); q = Q[T]; a = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])); [dr.polygon([tuple(c) for c in tri], fill=255, outline=255) for tri in q[a > .02]]
    a_ = np.linspace(0, TAU, 40); hd = M.translation; fw = (M.to_3x3() @ Vector((1, 0, 0))).normalized(); up = (M.to_3x3() @ Vector((0, 1, 0))).normalized(); tw = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    if isinstance(light, tuple): e1 = X; 
    for e1 in (fw, tw): dr.polygon([tuple(c) for c in flat([tuple(hd + e1 * .212 * math.cos(b) + up * .212 * math.sin(b)) for b in a_])], fill=255)
    if crown > .01:
        side = max((fw, tw), key=lambda e: abs(e.dot(X)))
        for x, z, w in ((-.150, .26, .075), (0, .38, .085), (.150, .26, .075)): dr.polygon([tuple(c) for c in flat([tuple(hd + side * (x - w) + up * .13), tuple(hd + side * (x + w) + up * .13), tuple(hd + side * x * 1.35 + up * (.13 + z * crown))])], fill=255)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(soft)), np.float32) / 255; i = bpy.data.images.new(name, W_, H_, float_buffer=False); p = np.ones((H_, W_, 4), np.float32); p[..., :3] = a[::-1, :, None]; i.colorspace_settings.name = "Non-Color"; i.pixels.foreach_set(p.ravel()); i.update(); i.pack()
    if long: import desert; return desert.longshade(i, long, box2, dark, op)
    return shade_card(i, plane, box2, dark, op, name, lift, grid)
def shade_card(i, plane, box2, dark=(.004, .004, .010), op=.97, name="shade", lift=None, grid=(2, 2)):
    O, X, Y = (Vector(v) for v in plane); Nn = X.cross(Y).normalized(); x0, x1, y0, y1 = box2; n = N(name); k = n("TexImage", {"image": i, "extension": "CLIP"}, Vector=n("TexCoord").outputs["UV"]).outputs[0]; k = n.math("MULTIPLY", n("RGBToBW", i0=k).outputs[0] if hasattr(n("RGBToBW", i0=k), "outputs") else k, op); mt = n.end(n("MixShader", i0=k, i1=n("BsdfTransparent"), i2=n("BsdfDiffuse", Color=(*dark, 1)))); gx, gy = grid; P = []; U = []
    for v in np.linspace(0, 1, gy):
        for u in np.linspace(0, 1, gx): q = O + X * (x0 + (x1 - x0) * u) + Y * (y0 + (y1 - y0) * v) + Nn * .006; q = q if lift is None else Vector((q.x, q.y, lift(q.x, q.y) + .02 + .0006 * abs(q.y))); P.append(tuple(q)); U.append((u, v))
    F = [(j * gx + i_, j * gx + i_ + 1, (j + 1) * gx + i_ + 1, (j + 1) * gx + i_) for j in range(gy - 1) for i_ in range(gx - 1)]; o = mesh(name, P, F=F, mat=mt, uv=U, smooth=True); o.visible_shadow = o.visible_diffuse = False; return o
# ---- the small sun
def tiny(at, face, k=1., r=.062, lid=1., mouth="o", sad=0., t=0., lamp=True, asleep=False, look=(0, 0), shine=1.):   # at: middle, face: where it looks. k: how bright, 0 nearly out .. 1
    at = Vector(at); f = Vector(face).normalized(); R = f.to_track_quat("Y", "Z").to_matrix().to_4x4(); wv = .5 + .5 * math.sin(t * 5.1) * math.sin(t * 3.3)
    def skin(): n = N("tiny"); o = n.obj(); a = n("TexNoise", Vector=o, Scale=16., Detail=6., Distortion=1.).outputs[0]; fa = n("LayerWeight", Blend=.4).outputs["Facing"]; c = n.mix(n.rng(a, .35, .7), (1., .62, .13, 1), (1., .34, .03, 1)); c = n.mix(n.math("MULTIPLY", fa, .8), c, (1., .22, .02, 1)); return n.end(n("Emission", Color=c, Strength=.35 + 1.75 * k))
    s = ball("tiny", at, r, skin(), 96); s.visible_shadow = False
    def fl(): n = N("tinyflame"); x = n("TexCoord").outputs["UV"]; v = n.xyz(x)[1]; return n.end(n("MixShader", i0=n.rng(v, .15, 1.), i1=n("Emission", Color=(1, .42, .05, 1), Strength=.5 + 1.9 * k), i2=n("BsdfTransparent")))
    m = 15; P = []; F = []; U = []; X, Y = R.col[0].to_3d(), R.col[2].to_3d()
    for i in range(m):   # small flames around it, they move
        a = TAU * i / m + .12 * math.sin(t * 1.7 + i * 2.1); L = r * (.42 + .16 * math.sin(t * 6. + i * 1.9)) * (.35 + .65 * k); w = TAU / m * .52; c, s_ = math.cos(a), math.sin(a); e = X * c + Y * s_; q = X * -s_ + Y * c; b = at + e * r * .93 - f * .004; j = len(P); P += [tuple(b - q * r * w), tuple(b + q * r * w), tuple(b + e * L * .55 + q * r * w * .55 + q * .2 * L * math.sin(t * 5 + i)), tuple(b + e * L + q * .35 * L * math.sin(t * 5 + i)), tuple(b + e * L * .55 - q * r * w * .55 + q * .2 * L * math.sin(t * 5 + i))]; F += [(j, j + 1, j + 2), (j, j + 2, j + 4), (j + 4, j + 2, j + 3)]; U += [(0, 0), (1, 0), (.8, .5), (.5, 1), (.2, .5)]
    hidden(mesh("tinyflames", P, tri=F, mat=fl(), uv=U, smooth=False)); bl_ = plain_("#1c0a05", .08, 0., 1.); wh = m_glow("#fff6e0", 1.6); put_ = lambda u, v, d=1.: at + (R @ Vector((u * r, math.sqrt(max(.02, 1 - u * u - v * v)) * r * d, v * r)))
    lx, lz = look
    for s_ in (-1, 1):
        u, v = s_ * .36 + lx * .25, .10 + lz * .2
        if asleep or lid < .15: q = [put_(u + .17 * math.cos(b), v - .02 - .09 * math.sin(b), 1.01) for b in np.linspace(0, math.pi, 9)]; [cyl(q[i], q[i + 1], r * .035, bl_, seg=8) for i in range(8)]
        else:
            e = ball("tinyeye", put_(u, v, .95), r * .185, bl_, 32); e.matrix_world = Matrix.Translation(put_(u, v, .94)) @ R @ Matrix.Diagonal((1., .45, 1.25 * lid, 1)); g_ = ball("tinyshine", put_(u - .05, v + .09 * lid, 1.10), r * .055, wh, 16)
            if sad: b0, b1 = put_(u - s_ * .16, v + .30 + .12 * sad, 1.02), put_(u + s_ * .16, v + .30 - .05 * sad, 1.02); cyl(b0, b1, r * .035, bl_, seg=8)
    if mouth == "smile": q = [put_(.20 * math.cos(b), -.26 - .13 * math.sin(b), 1.01) for b in np.linspace(0, math.pi, 9)]
    elif mouth == "frown": q = [put_(.15 * math.cos(b), -.40 + .09 * math.sin(b), 1.01) for b in np.linspace(0, math.pi, 9)]
    else: q = None; w = .10 if mouth == "o" else .20 if mouth == "yawn" else .15; e = ball("tinymouth", put_(0, -.32, .97), r * w, bl_, 24); e.matrix_world = Matrix.Translation(put_(0, -.32, .97)) @ R @ Matrix.Diagonal((1., .35, 1.2, 1))
    if q: [cyl(q[i], q[i + 1], r * .035, bl_, seg=8) for i in range(8)]
    hidden(cards("tinyglow", blob(2.6), [(at - f * r * .2, X * r * 5.5, Y * r * 5.5, (1., .48, .12))], .55 * k * shine))
    if lamp: l = bpy.data.lights.new("tinylamp", "POINT"); l.energy = 14 * k * shine * (.93 + .07 * wv); l.color = (1, .56, .22); l.shadow_soft_size = r; o = bpy.data.objects.new("tinylamp", l); bpy.context.scene.collection.objects.link(o); o.location = at; return o
def glowtube(q, r, col, k=1.1):   # soft light around a line: one tube, bright in its middle, nothing at its edge
    P = np.array([tuple(p) for p in q], float); m = 14
    w_ = min(41, len(P) // 3 * 2 - 1)
    if w_ >= 5: e = w_ // 2; Pp = np.concatenate([2 * P[:1] - P[1:e + 1][::-1], P, 2 * P[-1:] - P[-e - 1:-1][::-1]]); h = np.hanning(w_ + 2)[1:-1]; h /= h.sum(); P = np.stack([np.convolve(Pp[:, i], h, "valid") for i in range(3)], 1)[::6]
    if len(P) < 3: return
    T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; A = np.cross(T, (.13, .21, .97)); A /= np.maximum(np.linalg.norm(A, axis=1), 1e-6)[:, None]; B = np.cross(T, A); w = r * np.minimum(1, np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 6 + .02)[:, None, None]
    c = np.linspace(0, TAU, m, endpoint=False); Q = P[:, None] + w * (A[:, None] * np.cos(c)[None, :, None] + B[:, None] * np.sin(c)[None, :, None])
    mt = once("glowtube" + col, lambda: (lambda n: n.end(n("AddShader", i0=n("BsdfTransparent"), i1=n("Emission", Color=lin(col), Strength=n.math("MULTIPLY", n.math("MULTIPLY", n.math("POWER", n.math("SUBTRACT", 1., n("LayerWeight", Blend=.5).outputs["Facing"]), 3.), n.math("SUBTRACT", 1., n("NewGeometry").outputs["Backfacing"])), k)))))(N("glowtube" + col)))
    hidden(mesh("glowtube", Q.reshape(-1, 3), F=[(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(len(P) - 1) for i in range(m)], mat=mt, smooth=True))
def thread(pts, k, r=.006, t=0., name="thread", glow_=None):   # the thin black line that nobody talks about. pts: way, k: how much of it is there
    pts = [Vector(p) for p in pts]; L = [0.]; [L.append(L[-1] + (b - a).length) for a, b in zip(pts, pts[1:])]; n = max(12, int(L[-1] / .02)); q = []
    for s in np.linspace(0, L[-1] * k, max(4, int(n * k))): i = min(len(L) - 2, max(0, int(np.searchsorted(L, s)) - 1)); a = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); p = pts[i].lerp(pts[i + 1], a); w = min(1, s * 6) * r * 1.6; q.append(p + Vector((math.sin(s * 31 + t * 5) * w, math.cos(s * 27 + t * 4) * w, math.sin(s * 23 - t * 6) * w * .5)))
    if len(q) < 4: return
    S = np.array([[tuple(p) for p in q]]); glow_ and glowtube(q, r * 6.5, glow_); c = curves(name, S, np.full(S.shape[:2], r), once("ink", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=(.001, .001, .003, 1), Roughness=.62, Coat_Weight=.04)))(N("ink")))); return c
def tricrown(h=1., r=.5, band=.30, seg=192, tilt=.10, thick=.10):   # the crown with three empty points: a ring with three long horns. Seen from above its points make a triangle
    P = []; F = []; a = np.linspace(0, TAU, seg, endpoint=False) + math.pi / 2; d = np.abs((a - math.pi / 2 + TAU / 6) % (TAU / 3) - TAU / 6) / (TAU / 6); top = band + (1 - band) * np.clip(1 - d * 1.15, 0, 1) ** 1.9
    for z_, o_ in ((0, 0), (1, 0), (1, 1), (0, 1)):
        z = top * h * z_; R = r * (1 + tilt * z / h) - o_ * thick * r * (1 - .75 * z_ * np.clip((top - band) / (1 - band), 0, 1)); P += [tuple(v) for v in np.stack([R * np.cos(a), R * np.sin(a), z], 1)]
    for j in range(4): F += [(j * seg + i, j * seg + (i + 1) % seg, ((j + 1) % 4) * seg + (i + 1) % seg, ((j + 1) % 4) * seg + i) for i in range(seg)]
    return P, F
def fog(C, L, col, tn=1.2, clear_=.35):   # air between near and far. L: [distance, how much]. Only the camera sees it
    F0 = C.translation; fw = -Vector(C.col[2][:3]); rt = Vector(C.col[0][:3]); up = Vector(C.col[1][:3])
    for i, (z, k) in enumerate(L):
        n = N("fog"); w = n("TexNoise", Vector=n.scale(n.pos(), 3.2 / z), Scale=1., Detail=5.).outputs[0]; m = n.end(n("MixShader", i0=n.math("MULTIPLY", n.rng(w, .25, .75, clear_, 1.), k), i1=n("BsdfTransparent"), i2=n("Emission", Color=(*col, 1), Strength=1.))); c = F0 + fw * z; hidden(mesh("fog", [tuple(c - rt * z * tn * 1.9 - up * z * tn), tuple(c + rt * z * tn * 1.9 - up * z * tn), tuple(c + rt * z * tn * 1.9 + up * z * tn), tuple(c - rt * z * tn * 1.9 + up * z * tn)], F=[(0, 1, 2, 3)], mat=m, smooth=False))
