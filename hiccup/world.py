"""The places of film 2 with real, scanned models (Poly Haven, CC0) and our own building parts. Blender space: x right, y away, z up."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, HERE + "/../cine")
from sets import *; from bl import _m; import people as pp, bmesh
from PIL import Image as Im, ImageDraw, ImageFont, ImageFilter
PH = os.environ.get("HIC_MODELS", "ph"); TX = HERE + "/../cine/assets/"; HERE_ = os.path.dirname(os.path.abspath(__file__)); LIB = {}
def put(name, at=(0, 0, 0), rz=0., s=1., part=None, rx=0., ry=0.):   # one scanned model. The shapes are loaded once and used many times
    if name not in LIB:
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{PH}/{name}/{name}.gltf"); new = [o for o in bpy.data.objects if o not in b]; bpy.context.view_layer.update(); LIB[name] = [(o.name, o.data, o.matrix_world.copy()) for o in new if o.type == "MESH"]; [setattr(d, "use_fake_user", True) for _, d, _ in LIB[name]]; [bpy.data.objects.remove(o) for o in new]
    M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Scale(s, 4); out = []
    for n, d, m in LIB[name]:
        if part and not any(p in n for p in ([part] if isinstance(part, str) else part)): continue
        o = bpy.data.objects.new(n, d); bpy.context.scene.collection.objects.link(o); mm = m.copy(); 
        if part: mm.translation = Vector((0, 0, m.translation.z if part else 0))
        o.matrix_world = M @ mm; out.append(o)
    return out
def pbr(tex, k=.5, tint=None, sat=1., val=1., rough=(.35, .8), bump=.35, dist=.01, coat=0., rot=(0, 0, 0)):   # a scanned surface laid on from all sides
    def make():
        n = N(tex); v = n("Mapping", Vector=n("NewGeometry").outputs["Position"], Scale=(k, k, k), Rotation=rot).outputs[0]
        def im(kind, cs):
            if not os.path.exists(f"{TX}{tex}_{kind}_2k.jpg"): kind = "Displacement"
            i = bpy.data.images.load(f"{TX}{tex}_{kind}_2k.jpg", check_existing=True); i.colorspace_settings.name = cs; return n("TexImage", {"image": i, "projection": "BOX", "projection_blend": .15}, Vector=v).outputs[0]
        c = n("HueSaturation", Color=im("Diffuse", "sRGB"), Saturation=sat, Value=val).outputs[0]
        if tint: c = n.mix(1., c, lin(tint), "MULTIPLY")
        h = im("Displacement", "Non-Color"); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=n.rng(im("Rough", "Non-Color"), 0., 1., *rough), Normal=n("Bump", Strength=bump, Distance=dist, Height=h).outputs[0], Coat_Weight=coat, Coat_Roughness=.12))
    return once(("pbr", tex, k, tint, sat, val, rough, bump, coat, rot), make)
def plain_(col, rough=.5, metal=0., coat=0., name=None): return once(("pl", col, rough, metal, coat), lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin(col), Roughness=n.math("ADD", rough, n.math("MULTIPLY", n("TexNoise", Vector=n("NewGeometry").outputs["Position"], Scale=9., Detail=6.).outputs[0], .12)), Metallic=metal, Coat_Weight=coat)))(N("plain")))
def glass(tint="#ffffff", rough=.02): return once(("glass", tint, rough), lambda: (lambda n: n.end(n("MixShader", i0=n.math("MULTIPLY", n("LayerWeight", Blend=.25).outputs["Fresnel"], .85), i1=n("BsdfTransparent", Color=lin(tint)), i2=n("BsdfGlossy", Color=(1, 1, 1, 1), Roughness=rough))))(N("glass")))
def glow(col, k): return once(("gl", col, k), lambda: (lambda n: n.end(n("Emission", Color=lin(col), Strength=k)))(N("gl")))
def box_(a, b, mat, bev=.008, name="box"):   # from corner to corner, with soft edges
    a, b = np.minimum(a, b), np.maximum(a, b); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, "co", Vector([(p + .5) * (h - l) + l for p, l, h in zip(v.co, a, b)])) for v in bm.verts]
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(b - a) * .45), segments=2, affect="EDGES", profile=.6)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); return o
def cyl(a, b, r, mat, r2=None, seg=32, bev=0.):
    a, b = Vector(a), Vector(b); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length); me = bpy.data.meshes.new("cyl"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("cyl", me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o.matrix_world = Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4(); [setattr(p, "use_smooth", len(p.vertices) == 4) for p in me.polygons]
    if bev: m = o.modifiers.new("b", "BEVEL"); m.width = bev; m.segments = 3
    return o
def spin(at, prof, mat, seg=48):   # a turned shape from a profile [(radius, height)]
    P = []; F_ = []
    for r, z in prof: P += [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, seg, endpoint=False)]
    for j in range(len(prof) - 1): F_ += [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
    o = mesh("spin", P, F=F_, mat=mat, smooth=True); o.location = at; return o
def board(at, w, h, mat, X=(1, 0, 0), Z=(0, 0, 1)): at, X, Z = Vector(at), Vector(X) * w / 2, Vector(Z) * h / 2; o = mesh("board", [tuple(at - X - Z), tuple(at + X - Z), tuple(at + X + Z), tuple(at - X + Z)], F=[[0, 1, 2, 3]], mat=mat, uv=[[0, 0], [1, 0], [1, 1], [0, 1]], smooth=False); return o
def pic_mat(im, rough=.7, emit=0.):
    f = f"{tempfile.gettempdir()}/hic_{os.getpid()}_{len(bpy.data.images)}.png"; im.save(f); i = bpy.data.images.load(f); i.pack(); os.remove(f); n = N("pic"); t = n("TexImage", {"image": i}, Vector=n("TexCoord").outputs["UV"]).outputs[0]; return n.end(n("BsdfPrincipled", Base_Color=t, Roughness=rough, Emission_Color=t, Emission_Strength=emit))
def font(z, hand=False): return ImageFont.truetype(next(p for p in FONTS if ("Caveat" in p) == hand), z)
import glob as _g, tempfile; FONTS = sorted(_g.glob(os.path.dirname(os.path.abspath(__file__)) + "/art/*.ttf"))
def letters(txt, at, size, depth, mat, rz=0., rx=90.):
    c = bpy.data.curves.new("txt", "FONT"); c.body = txt; c.size = size; c.extrude = depth; c.bevel_depth = size * .012; c.bevel_resolution = 2; c.align_x = "CENTER"; c.align_y = "CENTER"
    f = [p for p in FONTS if "Caveat" not in p]; 
    if f: c.font = bpy.data.fonts.load(f[0], check_existing=True)
    o = bpy.data.objects.new("txt", c); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); c.materials.append(mat); return o
def folk(id, at, rz=0., sit=None, pose=None, s=1., k=0., **mood):   # a person: standing, or sitting on a chair of height sit
    P = pp.get(id); r = P["rig"]; pp.rest(P); r.location = (0, 0, 0); r.rotation_euler = (0, 0, 0); r.scale = (1, 1, 1)
    if sit is not None:
        for sd, q in (("L", 1), ("R", -1)): pp.leg(P, sd, (.16 * q, -1, -.04), (.02 * q, .05, -1)); pp.aim(P, f"foot.{sd}", (.10 * q, -1, -.28)); pp.arm(P, sd, (.22 * q, -.35, -1), (-.22 * q, -1, .12), (-.2 * q, -1, -.05), 25)
    if pose or sit is None: (pose or POSE["stand"])(P, k)
    bpy.context.view_layer.update(); z = 0. if sit is None else sit + .10 - (r.matrix_world @ r.pose.bones["upperleg01.L"].head).z; r.scale = (s, s, s); r.rotation_euler = (0, 0, math.radians(rz)); r.location = Vector(at) + Vector((0, 0, z)); pp.mood(P, mood); return P
def legs(P, a=.05, k=0.): [pp.leg(P, sd, (a * q, -.02 + k * q, -1), (.02 * q, .02 + abs(k) * .4, -1)) for sd, q in (("L", 1), ("R", -1))]
def two(P, up, low, hand, curl=20): [pp.arm(P, sd, (up[0] * q, *up[1:]), (low[0] * q, *low[1:]), (hand[0] * q, *hand[1:]) if hand else None, curl) for sd, q in (("L", 1), ("R", -1))]
def mixv(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def p_stand(P, k): two(P, (.26, .02, -1), (.12, -.22, -1), (.05, -.15, -1), 25); legs(P)
def p_lean(P, k): legs(P); two(P, (.42, -.45, -1), (.10, -1, -.18), (0, -1, -.35), 15); pp.turn(P, "head", 4 + 2 * math.sin(k * 1.3), 5 * math.sin(k * .7), 3 * math.sin(k * .9))
def p_write(P, k): legs(P); q = .05 * math.sin(k * 17); pp.arm(P, "L", (.42, -.45, -1), (-.10, -1, -.18), (-.2, -1, -.35), 15); pp.arm(P, "R", (-.38, -.55, -1), (.10 + q, -1, -.22 + q * .4), (.25 + q, -1, -.45), 55); pp.turn(P, "head", 20 + 2 * math.sin(k * 5), 4, 0)
def p_wow(P, k): legs(P); two(P, mixv((.26, .02, -1), (.45, -.55, -.75), k), mixv((.12, -.3, -1), (-.25, -.35, .95), k), mixv((.05, -.15, -1), (-.1, -.2, 1), k), 12)
def p_walk(P, k):
    w = math.sin(k * 6.283); a = [max(0, -math.cos(k * 6.283)), max(0, math.cos(k * 6.283))]
    for (sd, q), s_, b in zip((("L", 1), ("R", -1)), (w, -w), a): pp.leg(P, sd, (.04 * q, -.42 * s_ - .12 * b, -1), (.02 * q, .30 + .75 * b - .20 * s_, -1)); pp.arm(P, sd, (.2 * q, .40 * s_, -1), (.1 * q, -.30 + .35 * s_, -1), None, 35)
def p_shout(P, k): legs(P, .12, .05); two(P, (.55, -.80, -.42), (-.62, -.62, .72), (-.15, -.25, 1), 14); pp.turn(P, "spine03", 8 + 2 * math.sin(k * 13), 0, 0); pp.turn(P, "head", -10, 0, 0)
def p_boo(P, k): w = .05 * math.sin(k * 6); legs(P, .13, .10); two(P, (.80, -.55, .30 + w), (-.10, -.50, .95), (-.05, -.75, .60), 42); pp.turn(P, "spine03", 9 + 2 * math.sin(k * 3), 0, 4 * math.sin(k * 2.2)); pp.turn(P, "head", 2, 0, 5 * math.sin(k * 2.2))
def p_scream(P, k): w = .10 * math.sin(k * 31); legs(P, .20, .06); two(P, (.95, -.25, .30 + w), (.25, -.25, 1), (.2 + w, -.1, 1), 4); pp.turn(P, "spine03", -9, 0, 0); pp.turn(P, "head", -10, 0, 0)
def p_gasp(P, k): legs(P, .08); w = .04 * math.sin(k * 5); pp.arm(P, "R", (-.30, -.42, -.80), (.62, -.62, .42 + w), (.8, -.1, .25), 10); pp.arm(P, "L", (.30, .02, -1), (.12, -.30, -1), None, 20); pp.turn(P, "head", 6, 0, 0)
def p_hips(P, k): legs(P, .14, .05); two(P, (.72, .34, -.72), (-.72, -.42, -.46), (-.6, -.65, -.3), 40); pp.turn(P, "head", 4 + 3 * math.sin(k * 7), 6 * math.sin(k * 2.7), 5)
def p_drink(P, k): legs(P, .07); pp.arm(P, "L", (.30, .02, -1), (.12, -.30, -1), None, 25); pp.arm(P, "R", mixv((-.34, -.40, -1), (-.52, -.72, -.36), k), mixv((.18, -1, -.02), (.52, -.46, .74), k), mixv((.25, -1, .05), (.62, -.28, .52), k), 62); pp.turn(P, "head", 8 - 24 * max(0., k - .4), 0, 0)
def p_wide(P, k): legs(P, .24, .10); pp.arm(P, "R", (-.55, -.45, -.8), (-.10, -1, .22), (.1, -1, .2), 62); pp.arm(P, "L", (.95, -.2, -.25), (.75, -.6, .25), (.8, -.5, .4), 6); pp.turn(P, "head", -4, 0, 0)
def p_feet(P, k): legs(P, .20, .06); pp.arm(P, "R", (-.55, -.45, -.8), (-.10, -1, .10), (.1, -1, .1), 62); pp.arm(P, "L", (.75, -.1, -.6), (.50, -.6, -.4), None, 10); pp.turn(P, "head", 34, 0, 0); pp.turn(P, "spine03", 8, 0, 0)
def p_hand(P, k): legs(P, .07); pp.arm(P, "L", (.28, .02, -1), (.10, -.30, -1), None, 25); pp.arm(P, "R", mixv((-.28, .02, -1), (-.52, -.10, -.86), k), mixv((-.12, -.3, -1), (-.62, -.34, -.10), k), mixv((-.05, -.2, -1), (-.9, -.2, -.1), k), 30); pp.turn(P, "head", 6, -22 * k, 0)
def p_farmer(P, k):   # k: how strong the hiccup is now
    legs(P, .09); two(P, (.34, .05 - .2 * k, -1 + .35 * k), (.02, -.62, -1 + .5 * k), (0, -.6, -1), 45); pp.turn(P, "spine03", -9 * k, 0, 0); pp.turn(P, "head", 4 - 18 * k, 0, 0)
POSE = {n[2:]: f for n, f in list(globals().items()) if n.startswith("p_")}
# ------------------------------------------------------------ the cafe
def espresso(at, rz=0.):   # our own big Italian coffee machine
    b = set(bpy.data.objects); ch = plain_("#d9dde2", .10, 1.); red = plain_("#8c1f1a", .22, 0., 1.); dk = plain_("#17171a", .35); br = plain_("#c9963f", .2, 1.); wd = plain_("#5a3018", .4, 0., .5)
    box_((-.48, -.20, .06), (.48, .27, .14), ch, .02); box_((-.48, .02, .14), (.48, .27, .46), red, .05); box_((-.50, -.17, .44), (.50, .28, .56), ch, .045); box_((-.46, -.19, .135), (.46, .02, .145), dk, .003); [cyl((x, -.18, .15), (x, .01, .15), .004, ch, seg=8) for x in np.linspace(-.44, .44, 34)]
    for x in (-.24, .10): cyl((x, -.07, .33), (x, -.07, .44), .040, ch, seg=40, bev=.004); cyl((x, -.07, .295), (x, -.07, .335), .044, ch, .040, 40, .004); cyl((x, -.10, .315), (x, -.27, .29), .012, wd, .017, 20, .004); cyl((x - .012, -.075, .27), (x - .012, -.075, .30), .006, ch, seg=12); cyl((x + .012, -.075, .27), (x + .012, -.075, .30), .006, ch, seg=12); spin((x, -.075, .146), [(0, .003), (.024, .003), (.027, .012), (.038, .05), (.036, .05), (.025, .014), (0, .01)], plain_("#f6f1e6", .2, 0., 1.))
    for x in (-.44, .36): cyl((x, -.10, .42), (x - .02, -.16, .20), .007, ch, seg=12); cyl((x, -.12, .44), (x, -.20, .44), .018, dk, seg=20, bev=.003)
    g = cyl((.26, -.176, .50), (.26, -.186, .50), .038, br, seg=40); cyl((.26, -.184, .50), (.26, -.188, .50), .032, plain_("#f8f4e8", .4), seg=40); [cyl((x, -.18, .50), (x, -.19, .50), .012, glow("#ffb347", 3.) if i == 1 else dk, seg=20) for i, x in enumerate((-.30, -.24, -.18))]
    [cyl((x, y, .56), (x, y, .62), .005, ch, seg=8) for x in (-.46, .46) for y in (-.12, .24)]; cyl((-.46, -.12, .62), (.46, -.12, .62), .006, ch, seg=8); cyl((-.46, .24, .62), (.46, .24, .62), .006, ch, seg=8); cup = [(0, 0), (.026, 0), (.030, .01), (.041, .058), (.038, .058), (.027, .012), (0, .010)]
    for i, x in enumerate(np.linspace(-.40, .40, 9)):
        for y in (-.04, .06, .16): spin((x, y, .565), cup, plain_(("#f6f1e6", "#1f7f78", "#f6f1e6")[i % 3], .2, 0., 1.), 28)
    for f in ((-.42, -.15), (.42, -.15), (-.42, .22), (.42, .22)): cyl((*f, 0), (*f, .07), .022, dk, seg=16)
    new = [o for o in bpy.data.objects if o not in b]; bpy.context.view_layer.update(); M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(rz), 4, "Z")
    for o in new: o.matrix_world = M @ o.matrix_world
def menu():
    im = Im.new("RGB", (900, 1300), "#1d2422"); d = ImageDraw.Draw(im); rg = np.random.default_rng(3); a = np.asarray(im, np.float32); a += np.asarray(Im.fromarray((rg.random((82, 57)) * 255).astype(np.uint8)).resize((900, 1300), Im.BICUBIC), np.float32)[..., None] * .10; im = Im.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((450, 120), "Today", font=font(170, True), fill="#f4efe2", anchor="mm"); d.line([(170, 225), (730, 215)], fill="#e8b04a", width=8)
    for i, (a_, b_) in enumerate((("coffee", "2"), ("too hot coffee", "2"), ("cappuccino", "3"), ("croissant", "3"), ("berry cake", "4"), ("carrot cake", "4"), ("a glass of water", "free"))): d.text((90, 340 + i * 118), a_, font=font(98, True), fill="#f4efe2", anchor="lm"); d.text((810, 340 + i * 118), b_, font=font(98, True), fill="#e8b04a", anchor="rm")
    return im
def cafe(people=True):
    teal = pbr("oak_wood_planks", .55, "#2f9a90", .25, 1.6, (.30, .62), .30, .004); wood = pbr("oak_wood_planks", .42, "#b8875a", .9, 1., (.22, .5), .35, .004, .35); dark = pbr("oak_wood_planks", .5, "#6a432a", .9, .9, (.22, .5), .3, .004, .4); floor = pbr("oak_wood_planks", .30, "#e6cfae", .62, .95, (.12, .45), .35, .004, .25, (0, 0, math.pi / 2)); brick = pbr("red_brick_03", .42, "#ffe2cc", .8, 1.45, (.55, .95), .8, .02); plaster = pbr("clay_plaster", .35, "#fbeed2", .35, 1.5, (.6, .95), .25, .004); brass = plain_("#c9963f", .22, 1.); iron = plain_("#1c1d20", .45, .6); cream = plain_("#f3ead6", .45)
    X0, X1, Y0, Y1, Z1 = -4.6, 4.6, -7.4, 3.4, 3.7; box_((X0, Y0, -.1), (X1, Y1, 0), floor, 0); box_((X0 - .2, Y1, 0), (X1 + .2, Y1 + .2, Z1), brick, 0); box_((X1, Y0, 0), (X1 + .2, Y1, Z1), plaster, 0); box_((X0 - .2, Y0, Z1), (X1 + .2, Y1 + .2, Z1 + .1), pbr("white_rough_plaster", .5, "#d8c3a0"), 0)
    for y in np.arange(-6.6, 3.3, 1.35): box_((X0, y - .09, Z1 - .24), (X1, y + .09, Z1), dark, .01)
    # lower wall in painted boards
    for y in np.arange(Y0, Y1, .16): box_((X1 - .03, y + .003, .14), (X1, y + .157, 1.12), teal, .006)
    box_((X1 - .06, Y0, 0), (X1, Y1, .15), teal, .01); box_((X1 - .07, Y0, 1.12), (X1, Y1, 1.18), dark, .01)
    # window wall on the left: tall windows, sun comes through
    zs, ze = .62, 3.05; W_ = [(-6.6, -4.6), (-4.1, -2.1), (-1.6, .4), (.9, 2.9)]; e = [Y0] + [v for w in W_ for v in w] + [Y1]
    for a, b in zip(e[::2], e[1::2]): box_((X0 - .25, a, 0), (X0, b, Z1), brick, 0)
    for a, b in W_:
        box_((X0 - .25, a, 0), (X0, b, zs), brick, 0); box_((X0 - .25, a, ze), (X0, b, Z1), brick, 0); box_((X0 - .27, a - .06, zs - .06), (X0 + .16, b + .06, zs), wood, .012)
        for y in (a, (a + b) / 2, b): box_((X0 - .16, y - .035, zs), (X0 - .09, y + .035, ze), teal, .006)
        for z in (zs + .03, 2.25, ze - .03): box_((X0 - .15, a, z - .03), (X0 - .10, b, z + .03), teal, .006)
        for q in range(1, 4): y = a + (b - a) * q / 4; box_((X0 - .14, y - .012, 2.25), (X0 - .11, y + .012, ze), teal, .003)
        board((X0 - .125, (a + b) / 2, (zs + ze) / 2), b - a, ze - zs, glass(), (0, 1, 0)).visible_shadow = False
    for y, k in ((-1.0, 1.), (-.2, 1.25), (1.5, 1.1), (2.4, 1.3), (-3.4, 1.2)): put("potted_plant_04", (X0 + .06, y, zs), y * 90, k)
    # the counter
    cx0, cx1, cy0, cy1 = -2.0, 3.0, 1.0, 1.72
    for x in np.arange(cx0, cx1 - .01, .125): box_((x + .002, cy0, .12), (x + .123, cy0 + .03, .98), teal, .006)
    box_((cx0, cy0 + .02, 0), (cx1, cy1, .98), dark, .0); box_((cx0 - .02, cy0 - .03, 0), (cx1, cy0 + .03, .13), dark, .01); box_((cx0 - .10, cy0 - .14, .98), (cx1 + .02, cy1 + .06, 1.045), wood, .018); box_((cx0 - .03, cy0 - .03, .93), (cx1, cy0 + .02, .985), dark, .012)
    cyl((cx0, cy0 - .13, .20), (cx1, cy0 - .13, .20), .018, brass); [cyl((x, cy0 - .13, .20), (x, cy0, .20), .010, brass) for x in np.linspace(cx0 + .2, cx1 - .2, 6)]
    espresso((-1.35, 1.40, 1.045), 0); put("CashRegister_01", (.42, 1.45, 1.045), 8, .72)
    # glass case with cakes
    gx0, gx1, gy0, gy1 = 1.72, 2.92, 1.02, 1.60; z0 = 1.045; box_((gx0, gy0, z0), (gx1, gy1, z0 + .05), brass, .01); box_((gx0, gy0 + .02, z0 + .50), (gx1, gy1, z0 + .53), brass, .008)
    for x in (gx0 + .01, gx1 - .01): [cyl((x, y, z0), (x, y, z0 + .51), .008, brass, seg=12) for y in (gy0 + .02, gy1 - .02)]
    board(((gx0 + gx1) / 2, gy0 + .012, z0 + .27), gx1 - gx0, .46, glass()).visible_shadow = False; box_((gx0 + .02, gy0 + .10, z0 + .275), (gx1 - .02, gy1 - .03, z0 + .283), glass("#e6fff6"), 0); box_((gx0 + .05, gy0 + .05, z0 + .485), (gx1 - .05, gy0 + .08, z0 + .50), glow("#ffd9a0", 9.), 0)
    plate = [(0, .004), (.10, .004), (.135, .018), (.135, .022), (.10, .010), (0, .010)]; dish = plain_("#f6f1e6", .2, 0., 1.)
    for x, n_, k in ((1.92, "strawberry_chocolate_cake", 1.0), (2.28, "carrot_cake", 1.05), (2.66, "strawberry_chocolate_cake", .95)): spin((x, 1.30, z0 + .05), plate, dish); put(n_, (x, 1.30, z0 + .06), x * 300, k)
    for i in range(9): put("croissant", (1.86 + .115 * i, 1.26 + .10 * (i % 2), z0 + .285), 70 + 25 * (i % 3), 1.05)
    spin((-.28, 1.18, 1.045), [(0, 0), (.09, 0), (.09, .012), (.02, .02), (.02, .13), (.16, .14), (.165, .155), (0, .155)], wood); [put("croissant", (-.28 + .06 * math.cos(a), 1.18 + .06 * math.sin(a), 1.20 + .03 * (i > 3)), a * 57 + 90) for i, a in enumerate((0, 1.5, 3.1, 4.7, .8, 3.9))]
    put("ceramic_vase_01", (-.72, 1.46, 1.045), 0, .55); put("wicker_basket_01", (1.42, 1.45, 1.045), 12, .9); [put("food_apple_01", (1.42 + .08 * math.cos(a), 1.45 + .06 * math.sin(a), 1.09 + .05 * (i > 4)), a * 50) for i, a in enumerate((0, 1.2, 2.5, 3.8, 5., .6, 3.))]
    # shelves behind it, full of things
    for z in (1.55, 2.02, 2.49): box_((-2.0, 3.10, z), (1.35, 3.40, z + .045), wood, .01); [box_((x, 3.14, z - .13), (x + .03, 3.40, z), iron, .004) for x in (-1.8, -.4, 1.1)]
    rg = np.random.default_rng(5); things = ["mug", "mug", "bottle", "jug_01", "jar", "brass_pot_01", "mug", "potted_plant_04", "bottle", "ceramic_vase_01", "jar", "pot_enamel_01", "bottle", "mantel_clock_01"]; mugp = [(0, .003), (.036, .003), (.040, .012), (.042, .095), (.038, .095), (.036, .014), (0, .012)]; jarp = [(0, 0), (.055, 0), (.060, .01), (.060, .14), (.045, .16), (.045, .175), (.052, .176), (.052, .20), (0, .202)]
    for z in (1.595, 2.065, 2.535):
        x = -1.92
        while x < 1.28:
            t = things[rg.integers(len(things))]; y = 3.24 + rg.uniform(-.03, .03); w = .12
            if t == "mug":
                col = ("#f6f1e6", "#1f7f78", "#d9913a", "#c4452f", "#3d6fb0")[rg.integers(5)]
                for j in range(3): spin((x + j * .105, y, z), mugp, plain_(col, .2, 0., 1.), 28); cyl((x + j * .105 + .04, y - .02, z + .075), (x + j * .105 + .04, y - .02, z + .025), .006, plain_(col, .2, 0., 1.), seg=10)
                w = .33
            elif t == "bottle": put("wine_bottles_01", (x + .02, y, z), 0, .95, ("alsace", "bordeaux", "burgundy")[rg.integers(3)]); w = .11
            elif t == "jar": spin((x + .03, y, z), jarp, glass("#f3f7f2", .05), 32); cyl((x + .03, y, z + .005), (x + .03, y, z + .11), .052, plain_(("#3a1d0e", "#c98a3a", "#7a4a22")[rg.integers(3)], .8), seg=32); cyl((x + .03, y, z + .176), (x + .03, y, z + .205), .054, wood, seg=32, bev=.004); w = .15
            else: put(t, (x + .06, y, z), rg.uniform(-20, 20), {"brass_pot_01": .75, "potted_plant_04": 1.1, "ceramic_vase_01": .7}.get(t, 1.)); w = .24
            x += w + rg.uniform(.02, .07)
    box_((-2.0, 2.85, .0), (1.4, 3.4, .92), teal, .01); box_((-2.05, 2.80, .92), (1.45, 3.4, .97), wood, .012); put("vintage_cabinet_01", (3.05, 3.12, 0), 0, .98)
    box_((1.62, 3.36, 1.62), (2.0, 3.40, 1.64), iron, 0) if 0 else None
    # sign with light behind it, the board, lamps
    box_((-1.62, 3.26, 2.86), (1.02, 3.34, 3.36), dark, .02); letters("JUNE'S CAFE", (-.30, 3.235, 3.11), .36, .012, glow("#ffc56e", 5.)); im = pic_mat(menu(), .85); box_((-3.32, 3.30, 1.28), (-2.30, 3.395, 2.72), wood, .012); board((-2.81, 3.296, 2.0), .90, 1.32, im)
    for x in (-1.35, .35, 2.05): cyl((x, 1.30, 2.62), (x, 1.30, Z1), .006, iron, seg=8); spin((x, 1.30, 2.36), [(.20, 0), (.195, .012), (.15, .10), (.075, .19), (.045, .25), (.03, .27), (0, .27)], plain_("#1f6f68", .3, .2, 1.)); spin((x, 1.30, 2.358), [(.190, .004), (.14, .10), (.07, .18), (0, .20)], plain_("#fff1d6", .6)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.045, location=(x, 1.30, 2.44)); bpy.context.object.data.materials.append(glow("#ffcf8a", 22.)); area("lamp", (x, 1.30, 2.40), (x, 1.2, 0), .16, (1, .72, .42), 45, spread=2.4)
    # tables, chairs, guests
    put("round_wooden_table_02", (-1.06, -1.12, 0), 35, .92)   # his table
    for x, y, r in ((-2.95, -.35, 10), (3.05, -.75, -20), (-3.1, -3.3, 0)): put("round_wooden_table_02", (x, y, 0), r, 1.)
    seats = [("painted_wooden_chair_01", -3.55, .15, 128), ("painted_wooden_chair_01", -2.30, -.62, -65), ("dining_chair_02", 3.58, -.32, 215), ("dining_chair_02", 2.45, -1.05, 60)]; [put(n_, (x, y, 0), r + 180) for n_, x, y, r in seats]
    for x, y in ((-3.05, -.25), (-2.80, -.45), (2.95, -.65), (3.2, -.85)): spin((x, y, .75), [(0, 0), (.05, 0), (.075, .010), (.075, .014), (0, .008)], dish, 32); spin((x, y, .76), mugp[:1] + [(r * .95, z * .75) for r, z in mugp[1:]], plain_("#1f7f78", .2, 0., 1.), 28); cyl((x, y, .80), (x, y, .818), .034, plain_("#2a120a", .15), seg=28)
    spin((-2.92, -.10, .75), plate, dish); put("croissant", (-2.92, -.10, .765), 20); put("potted_plant_04", (3.12, -.62, .75), 0, .8); put("pachira_aquatica_01", (-4.05, 2.85, 0), 40, 1.15, ["bark_a", "leaves_a"]); put("planter_pot_clay", (-4.05, 2.85, 0), 0, 1.9); put("potted_plant_01", (4.1, .55, 0), 200, 1.15); put("potted_plant_02", (4.15, 1.3, 0), 100, 1.2)
    for i_, (n_, y, z, k) in enumerate((("hanging_picture_frame_02", -1.2, 2.05, 1.1), ("hanging_picture_frame_01", -.35, 2.05, .9), ("hanging_picture_frame_03", .35, 1.95, 1.), ("hanging_picture_frame_02", -2.4, 2.0, 1.2))):   # the pictures on the wall already show where he will go
        L = put(n_, (X1 - .005, y, z), 90 + 180, k); f = HERE_ + "/art/old-" + ("moon", "", "galaxy", "dino")[i_] + ".jpg"; bpy.context.view_layer.update(); q = [o.matrix_world @ Vector(c) for o in L for c in o.bound_box]; a, b = [Vector([g(v[j] for v in q) for j in range(3)]) for g in (min, max)]
        if os.path.isfile(f): board(((a.x + .012), (a.y + b.y) / 2, (a.z + b.z) / 2), (b.y - a.y) * .80, (b.z - a.z) * .72, once("wall" + f, lambda: pic_mat(Im.open(f).convert("RGB").crop((240, 90, 1040, 630)).resize((512, 346)), .5)), (0, 1, 0))
    put("vintage_telephone_wall_clock", (1.62, 3.38, 1.75), 0, 1.) 
    # light: low morning sun through the windows, soft sky, a little dust in the air
    world("kloofendal_48d_partly_cloudy_puresky", rot=2.2, light=.9, show=1.6, sat=1.1); s_ = sun((.80, .30, -.46), 26., (1, .80, .55), .8)
    for a, b in W_: area("win", (X0 + .05, (a + b) / 2, 1.9), (0, (a + b) / 2 - .2, 1.0), 1.9, (.86, .92, 1), 110)
    area("bounce", (0, -3.5, 3.3), (0, 0, .8), 3.2, (1, .88, .70), 170); area("june", (1.9, .6, 2.6), (1.0, 2.0, 1.4), .7, (1, .84, .70), 7); area("back", (-.3, 2.3, 3.4), (-.3, 3.4, 1.6), 1.6, (1, .80, .56), 60)
    v = box_((X0 + .02, Y0 + .02, .01), (X1 - .02, Y1 - .02, Z1 - .02), (lambda n: (n.t.links.new(n("VolumeScatter", Color=(1, .93, .82, 1), Density=.0025, Anisotropy=.55).outputs[0], n.out.inputs["Volume"]), n.o)[1])(N("dust")), 0); v.visible_shadow = False
    if people:
        folk("tom", (-3.50, .10, 0), 52, .47, mouth_corner_puller=.5); folk("ella", (-2.36, -.58, 0), -115, .47, mouth_corner_puller=.9); folk("rosa", (3.52, -.36, 0), -48, .48, mouth_corner_puller=.6); folk("ben", (2.52, -1.00, 0), 118, .48, mouth_corner_puller=.3)
# ------------------------------------------------------------ the city
class Kit:   # many boxes in one wall frame: u along the wall, d out of the wall, z up. One shape for each material
    def __init__(s, M): s.M = M; s.b = {}
    def box(s, a, b, mat, rot=None):
        P, F_ = s.b.setdefault(mat, ([], [])); a, b = np.minimum(a, b), np.maximum(a, b); n = len(P); q = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float); p = a + q * (np.array(b) - a)
        if rot: c, ax, an = rot; R = np.array(Matrix.Rotation(math.radians(an), 3, ax)); p = (p - c) @ R.T + c
        P += [tuple(v) for v in p]; F_ += [(n + i, n + j, n + k, n + l) for i, j, k, l in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    def end(s, bev=.012):
        for m, (P, F_) in s.b.items():
            o = mesh("wall", P, F=F_, mat=m, M=s.M, smooth=False); b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2; b.limit_method = "ANGLE"
def tiles(M, w, l, mat, rise):   # a roof of real round clay tiles: w along the wall, l up the slope
    nu = int(w / .22); nv = int(l / .34); U = np.linspace(0, nu * 2 * math.pi, nu * 10 + 1); P = []; F_ = []; m = len(U)
    for j in range(nv):
        for v, h in ((j / nv, .05), ((j + 1.12) / nv, .0)): P += [(u / U[-1] * w, -v * l * math.cos(rise), v * l * math.sin(rise) + .055 * (abs(math.sin(u / 2)) ** .8) + h) for u in U]
        n = j * 2 * m; F_ += [(n + i, n + i + 1, n + m + i + 1, n + m + i) for i in range(m - 1)]
    mesh("tiles", P, F=F_, mat=mat, M=M, smooth=True, sharp=50)
def house(M, w, floors, col, seed, shop=None, D_=6.):
    r = np.random.default_rng(seed); k = Kit(M); wall = pbr("clay_plaster", .30, col, .55, 1.75, (.7, .98), .45, .008); stone = pbr("white_rough_plaster", .8, "#e4d8c4", .5, 1.1, (.6, .9), .6, .01); sh = plain_(("#2f6f73", "#3f6b45", "#7a3b30", "#35557f", "#6d7f55")[seed % 5], .55); frame = plain_("#f1ebdc", .5); iron = plain_("#17181b", .45, .7); gl = once("winglass", lambda: (lambda n: n.end(n("MixShader", i0=.35, i1=n("Emission", Color=n.mix(n.rng(n("TexNoise", Vector=n("NewGeometry").outputs["Position"], Scale=.6).outputs[0], .45, .55), (.03, .04, .055, 1), (.62, .36, .15, 1)), Strength=1.), i2=n("BsdfGlossy", Color=(.9, .95, 1, 1), Roughness=.03))))(N("winglass")))
    H0, HF = 3.5, 3.0; n = max(2, round(w / 2.1)); cw = w / n; ww, T_ = 1.02, .30; H_ = H0 + HF * (floors - 1); pots = []
    for f in range(floors):
        z0 = 0 if f == 0 else H0 + HF * (f - 1); h = H0 if f == 0 else HF; top = h - .62
        for i in range(n):
            u = cw * (i + .5); door = f == 0 and (i == seed % n or shop); W2 = (1.15 if door and not shop else ww if not door else cw - .5) / 2; zb = 0. if door and not shop else .55 if door else .95; zb += z0; zt = z0 + top
            k.box((u - cw / 2, -T_, z0), (u - W2, 0, z0 + h), wall); k.box((u + W2, -T_, z0), (u + cw / 2, 0, z0 + h), wall); k.box((u - W2, -T_, zt), (u + W2, 0, z0 + h), wall)
            if zb > z0: k.box((u - W2, -T_, z0), (u + W2, 0, zb), wall if not shop else sh)
            for s_ in (-1, 1): k.box((u + s_ * W2, -.02, zb), (u + s_ * (W2 + .13), .045, zt + .13), stone)
            k.box((u - W2 - .13, -.02, zt), (u + W2 + .13, .05, zt + .15), stone); k.box((u - W2 - .20, -.02, zt + .15), (u + W2 + .20, .12, zt + .20), stone)
            if zb > z0 and not shop: k.box((u - W2 - .16, -.2, zb - .07), (u + W2 + .16, .13, zb), stone)
            d0 = -.20
            if door and not shop:
                for s_ in (-1, 1):
                    k.box((u, d0, zb), (u + s_ * W2, d0 + .05, zt - .45), sh)
                    for a, b in ((.15, .85), (1., 2.1)): k.box((u + s_ * .09, d0 + .05, a), (u + s_ * (W2 - .09), d0 + .075, b), sh)
                    k.box((u + s_ * .05, d0 + .05, 1.0), (u + s_ * .075, d0 + .10, 1.16), plain_("#c9963f", .2, 1.))
                k.box((u - W2, d0, zt - .45), (u + W2, d0 + .06, zt - .40), frame); k.box((u - W2, d0, zt - .40), (u + W2, d0 + .01, zt), gl); k.box((u - W2 - .25, 0, 0), (u + W2 + .25, .42, .14), stone)
            else:
                k.box((u - W2, d0 - .02, zb), (u + W2, d0, zt), gl); m_ = 2 if not shop else 3
                for q in np.linspace(-W2, W2, m_ + 1): k.box((u + q - .032, d0, zb), (u + q + .032, d0 + .05, zt), frame)
                for z in (zb + .03, zb + (zt - zb) * .66, zt - .03): k.box((u - W2, d0, z - .028), (u + W2, d0 + .045, z + .028), frame)
                if f and r.random() < .85:   # wooden shutters, open, each with its own angle
                    for s_ in (-1, 1):
                        an = r.uniform(4, 22); c = np.array((u + s_ * (W2 + .02), .05, 0)); R_ = (c, "Z", -s_ * an); x0, x1 = u + s_ * (W2 + .03), u + s_ * (W2 + .50); 
                        for x in (x0, x1 - s_ * .06): k.box((x, .05, zb), (x + s_ * .06, .09, zt), sh, R_)
                        for z in (zb, (zb + zt) / 2, zt - .07): k.box((x0, .05, z), (x1, .09, z + .07), sh, R_)
                        for z in np.arange(zb + .10, zt - .08, .075): k.box((x0, .055, z), (x1, .080, z + .055), sh, R_)
                if f and r.random() < .55 and not (f == 1 and shop): pots.append((u, zb))
            if f and floors > 2 and f == 1 and i == (seed + 1) % n:   # balcony
                a, b = u - cw * .55, u + cw * .55; k.box((a, 0, z0 + .10), (b, .95, z0 + .22), stone); k.box((a, .92, z0 + 1.12), (b, .96, z0 + 1.16), iron); [k.box((x, .93, z0 + .22), (x + .016, .95, z0 + 1.12), iron) for x in np.arange(a, b, .11)]
                for x in (a, b - .03): k.box((x, 0, z0 + 1.12), (x + .03, .96, z0 + 1.16), iron); [k.box((x, y, z0 + .22), (x + .016, y + .016, z0 + 1.12), iron) for y in np.arange(.05, .9, .11)]
                [pots.append((x, z0 + .30, .55)) for x in np.linspace(a + .3, b - .3, 3)]
        k.box((-.02, 0, z0 + h - .16), (w + .02, .09, z0 + h - .04), stone)
    k.box((0, 0, 0), (w, .06, .55), stone); k.box((0, -D_, 0), (w, -T_, H_), wall); k.box((-.1, -.1, H_), (w + .1, .34, H_ + .16), stone); cyl_ = [k.box((x, .36, H_ + .10), (x + .02, .48, H_ + .20), iron) for x in (0, w)]; k.box((-.1, .34, H_ + .10), (w + .1, .47, H_ + .19), iron); k.box((w - .16, .02, .1), (w - .06, .12, H_ + .1), iron); k.end()
    tiles(M @ Matrix.Translation((-.15, .52, H_ + .14)), w + .3, 4.2, pbr("clay_roof_tiles_03", .5, ("#ffd2b8", "#f0c0a0", "#ffc9a0")[seed % 3], 1., 1.35, (.55, .9), .3), .42)
    if r.random() < .7: c = M @ Vector((w * .7, -2.2, H_ + 1.0)); box_(np.array(c) - (.45, .45, .5), np.array(c) + (.45, .45, 1.5), pbr("red_brick_03", .5, None, .8, 1.3), .03); box_(np.array(c) + (-.55, -.55, 1.5), np.array(c) + (.55, .55, 1.62), stone, .02)
    for p in pots:   # flower boxes
        d = p[2] if len(p) > 2 else .20; W_ = M @ Vector((p[0], d, p[1])); a = math.degrees(M.to_euler().z); box = Kit(M); t = plain_("#a5502f", .8); box.box((p[0] - .48, d - .11, p[1]), (p[0] + .48, d + .13, p[1] + .19), t); box.end(.01); flowers(W_ + Vector((0, 0, .16)), .44, a, r)
def flowers(at, half, a, r, kind=None):   # leaves and blossoms made of small petals, hanging over the edge
    P = []; F_ = []; Q = []; G_ = []; c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); col = kind or ("#e0215c", "#ff5a3a", "#ff8fb8", "#ffffff", "#c22bd0")[r.integers(5)]
    for L, F2, n, sz, dz in ((P, F_, 150, .055, -.02), (Q, G_, 95, .040, .05)):
        for _ in range(n):
            u, d = r.uniform(-half, half), abs(r.normal(0, .12)) * 1.3 - .05; z = .17 * (1 - (d / .33) ** 2) + r.uniform(-.05, .05) + dz; o = np.array(at) + (u * c - d * -s_ * -1 * 1., u * s_ + d * c * 1., z); o = np.array(at) + np.array([u * c - d * s_, u * s_ + d * c, z]); e = r.normal(size=3); e /= np.linalg.norm(e); f = np.cross(e, r.normal(size=3)); f /= np.linalg.norm(f) + 1e-6; q = sz * r.uniform(.6, 1.2); i = len(L); L += [tuple(o - e * q * .5), tuple(o + f * q * .45 + (0, 0, q * .15)), tuple(o + e * q * .6), tuple(o - f * q * .45 + (0, 0, q * .15))]; F2.append((i, i + 1, i + 2, i + 3))
    leaf = lambda col: once(("leaf", col), lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("NewGeometry").outputs["Random Per Island"], lin(col), tuple(v * .45 for v in lin(col)[:3]) + (1,)), Roughness=.55, Subsurface_Weight=.0, Sheen_Weight=.2)))(N("leaf"))); mesh("leaves", P, F=F_, mat=leaf("#4f8a35"), smooth=False); mesh("petals", Q, F=G_, mat=leaf(col), smooth=False)
def lamp(at, rz=0.):
    iron = plain_("#17181b", .4, .7); x, y, z = at; spin(at, [(.20, 0), (.20, .08), (.13, .14), (.11, .45), (.075, .52), (.055, .60), (.045, 2.9), (.07, 2.95), (.07, 3.0), (.04, 3.05), (0, 3.06)], iron, 24); spin((x, y, z + 3.05), [(.05, 0), (.10, .05), (.17, .42), (.0, .43)], glass("#fff0d0", .1), 6); spin((x, y, z + 3.47), [(.22, 0), (.20, .03), (.06, .20), (.03, .26), (0, .30)], iron, 6); bpy.ops.mesh.primitive_uv_sphere_add(radius=.055, location=(x, y, z + 3.25)); bpy.context.object.data.materials.append(glow("#ffcf8a", 16.))
def bulbs(a, b, sag, n):   # a string of small lamps over the street
    a, b = Vector(a), Vector(b); f = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); c = plain_("#17181b", .6); [cyl(f(i / 16), f((i + 1) / 16), .008, c, seg=6) for i in range(16)]; g = glow("#ffd48a", 14.); [(cyl(f((i + .5) / n) - Vector((0, 0, .01)), f((i + .5) / n) - Vector((0, 0, .07)), .014, c, seg=8), bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.038, location=f((i + .5) / n) - Vector((0, 0, .10))), bpy.context.object.data.materials.append(g)) for i in range(n)]
def cobbles():   # old stone street, a little wet: it mirrors the houses
    def make():
        n = N("cobbles"); p = n("NewGeometry").outputs["Position"]; v = n("Mapping", Vector=p, Scale=(.30, .30, .30)).outputs[0]
        def im(kind, cs): i = bpy.data.images.load(f"{TX}cobblestone_floor_04_{kind}_2k.jpg", check_existing=True); i.colorspace_settings.name = cs; return n("TexImage", {"image": i}, Vector=v).outputs[0]
        h = im("Displacement", "Non-Color"); wet = n.math("MULTIPLY", n.rng(n("TexNoise", Vector=p, Scale=.45, Detail=5.).outputs[0], .50, .60), n.rng(h, .62, .40)); c = n("HueSaturation", Color=im("Diffuse", "sRGB"), Saturation=.95, Value=1.5).outputs[0]; c = n.mix(1., c, (1., .93, .84, 1), "MULTIPLY"); c = n.mix(wet, c, n.mix(1., c, (.35, .34, .36, 1), "MULTIPLY")); r = n.mix(wet, im("Rough", "Non-Color"), (.03, .03, .03, 1)); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=r, Normal=n("Bump", Strength=n.math("SUBTRACT", 1., n.math("MULTIPLY", wet, .92)), Distance=.05, Height=h).outputs[0]))
    return once("cobbles", make)
def street(people=True, z=.14):   # the cafe stands at the end; the street comes to the camera
    stone = pbr("white_rough_plaster", .8, "#cfc4b2", .4, 1., (.6, .9), .6, .01); g = mesh("ground", [(-60, -90, z), (60, -90, z), (60, 40, z), (-60, 40, z)], F=[(0, 1, 2, 3)], mat=cobbles()); cols = ["#f2c9a0", "#e79a78", "#f3dfb8", "#a9c6c4", "#e8b7a6", "#d9c27e", "#c9d3b0", "#e6a56c"]; i = 0
    for s_ in (-1, 1):
        y = -16.2
        while y > -58:
            w = (5.4, 6.4, 4.6)[(i * 2 + (s_ > 0)) % 3]; X = 5.0 * s_; M = Matrix.Translation((X, y - (w if s_ < 0 else 0), z)) @ Matrix.Rotation(-math.pi / 2 if s_ > 0 else math.pi / 2, 4, "Z")
            if s_ < 0: M = Matrix(((0, 1, 0, X), (1, 0, 0, y - w), (0, 0, 1, z), (0, 0, 0, 1)))   # u runs along the street, d into it
            else: M = Matrix(((0, -1, 0, X), (1, 0, 0, y - w), (0, 0, 1, z), (0, 0, 0, 1)))
            house(M, w, (3, 2, 3, 3)[i % 4], cols[(i * 3 + (s_ > 0)) % 8], i * 7 + (s_ > 0), "s" if i % 4 == 1 else None); y -= w + .02; i += 1
        box_((s_ * 5.0, -58, z), (s_ * 3.75, -13.4, z + .13), stone, .02); [box_((s_ * 3.75, q, z), (s_ * 3.62, q + .97, z + .15), stone, .02) for q in np.arange(-58, -13.6, 1.)]
        for q in (-19.4, -29.5, -39.5): lamp((s_ * 3.95, q, z + .13))
        for q, n_, k in ((-23.0, "shrub_03", 1.), (-33.5, "island_tree_01", .62), (-44.5, "island_tree_01", .7)):
            if "tree" in n_: put(n_, (s_ * 4.3, q + s_, z + .1), q * 9, k)
    for q in (-21.5, -27, -33, -39, -45): bulbs((-5, q, 5.6 + (q % 2) * .3), (5, q - .8, 5.8), .8, 15)
    front(z); world("kloofendal_48d_partly_cloudy_puresky", rot=2.2, light=2.6, show=1.25, sat=1.1); sun((.40, .80, -.62), 6.0, (1, .84, .62), .7)
    if people: folk("rosa", (-3.0, -26, z), 10, None, POSE["walk"], k=.12, mouth_corner_puller=.7)
def front(z):   # June's cafe from outside, between the houses
    M = Matrix(((1, 0, 0, -4.6), (0, -1, 0, -12.6), (0, 0, 1, z), (0, 0, 0, 1))); k = Kit(M); w = 9.2; teal = plain_("#1f6f68", .38, 0., .4); wall = pbr("clay_plaster", .30, "#f6e2c0", .5, 1.8, (.7, .98), .45, .008); brass = plain_("#c9963f", .22, 1.); stone = pbr("white_rough_plaster", .8, "#e4d8c4", .5, 1.1, (.6, .9), .6, .01); dark = pbr("oak_wood_planks", .5, "#6a432a", .9, .9)
    k.box((0, -.3, 3.55), (w, 0, 6.9), wall); k.box((0, -.3, 0), (.5, 0, 3.55), wall); k.box((w - .5, -.3, 0), (w, 0, 3.55), wall)
    for a, b in ((.5, 3.75), (5.45, 8.7)):   # the shop windows
        k.box((a, -.25, 0), (b, .06, .62), teal); [k.box((q + .10, .06, .12), (q + .95, .09, .52), teal) for q in np.linspace(a, b - 1.05, 3)]; k.box((a, -.2, .62), (b, .12, .68), dark); 
        for q in np.linspace(a, b, 4): k.box((q - .05, -.12, .62), (q + .05, .05, 2.75), teal)
        for h in (.70, 2.12, 2.72): k.box((a, -.10, h - .04), (b, .04, h + .04), teal)
    for q in (3.75, 5.45): k.box((q - .10, -.12, 0), (q + .10, .10, 2.8), teal)
    k.box((3.8, -.1, 2.35), (5.4, .04, 2.42), teal); k.box((.4, -.2, 2.75), (w - .4, .16, 3.42), teal); k.box((.3, -.2, 3.42), (w - .3, .30, 3.52), teal); k.box((.42, .16, 2.80), (w - .42, .175, 2.83), brass); k.box((.42, .16, 3.35), (w - .42, .175, 3.38), brass); k.box((3.5, 0, 0), (5.7, .5, .10), stone)
    for u in (1.7, 4.6, 7.5):   # upper windows
        for a, b, d0, d1, m in ((-.55, .55, -.32, .02, stone),): pass
        k.box((u - .72, .0, 4.05), (u + .72, .07, 6.05), stone); k.box((u - .55, .07, 4.2), (u + .55, .075, 5.9), once("winglass", lambda: glow("#223", .2))); [k.box((u + q - .03, .07, 4.2), (u + q + .03, .11, 5.9), plain_("#f1ebdc", .5)) for q in (-.52, 0, .52)]; [k.box((u - .55, .07, h - .03), (u + .55, .11, h + .03), plain_("#f1ebdc", .5)) for h in (4.23, 5.3, 5.87)]
        for s_ in (-1, 1): [k.box((u + s_ * .75, .02, h), (u + s_ * 1.22, .05, h + .055), teal) for h in np.arange(4.12, 5.95, .075)]; k.box((u + s_ * .75, .0, 4.08), (u + s_ * .81, .07, 6.0), teal); k.box((u + s_ * 1.16, .0, 4.08), (u + s_ * 1.22, .07, 6.0), teal)
        t = plain_("#a5502f", .8); k.box((u - .6, .05, 3.95), (u + .6, .32, 4.15), t); flowers(M @ Vector((u, .20, 4.13)), .55, 180, np.random.default_rng(int(u * 3)), "#e0215c")
    k.box((-.1, -.1, 6.9), (w + .1, .36, 7.1), stone); k.end(.012); tiles(M @ Matrix.Translation((-.15, .55, 7.05)), w + .3, 4.6, pbr("clay_roof_tiles_03", .5, "#ffd2b8", 1., 1.35, (.55, .9), .3), .45)
    letters("JUNE'S CAFE", (0, -12.6 - .20, z + 3.09), .52, .025, glow("#ffe2a8", 2.2))
    # the striped roof of cloth over the windows
    for a, b in ((-4.2, -.95), (.95, 4.2)):
        n = 13; q = np.linspace(a, b, n + 1); P = [[], []]; F2 = [[], []]
        for i in range(n):
            for (d0, h0), (d1, h1) in (((.16, 2.74), (1.35, 2.18)), ((1.35, 2.18), (1.36, 1.98))): L = P[i % 2]; j = len(L); L += [(q[i], -12.6 - d0, z + h0), (q[i + 1], -12.6 - d0, z + h0), (q[i + 1], -12.6 - d1, z + h1), (q[i], -12.6 - d1, z + h1)]; F2[i % 2].append((j, j + 1, j + 2, j + 3))
        for p, f, c in zip(P, F2, ("#c8322f", "#f6efe0")): m = once(("cloth", c), lambda: (lambda n: n.end(n("MixShader", i0=.35, i1=n("BsdfDiffuse", Color=lin(c)), i2=n("BsdfTranslucent", Color=lin(c)))))(N("cloth"))); o = mesh("awning", p, F=f, mat=m, smooth=False); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .006
    # inside: warm light, shelves, a counter
    box_((-4.2, -9.2, z), (4.2, -9.0, z + 3.4), pbr("red_brick_03", .42, "#ffe2cc", .8, 1.45), 0); box_((-4.2, -12.4, z - .02), (4.2, -9.0, z + .03), pbr("oak_wood_planks", .30, "#e6cfae", .62, .95), 0); box_((-4.4, -12.3, z + 3.4), (4.4, -9.0, z + 3.5), stone, 0); [box_((s_ * 4.1, -12.3, z), (s_ * 4.3, -9., z + 3.4), stone, 0) for s_ in (-1, 1)]; box_((-1.6, -10.6, z), (3.4, -10.0, z + 1.05), pbr("oak_wood_planks", .55, "#2f9a90", .25, 1.6), .01); [box_((-3, -9.4, z + h), (3, -9.2, z + h + .05), dark, .01) for h in (1.6, 2.1)]; [spin((x, -9.3, z + h + .05), [(0, 0), (.045, 0), (.05, .1), (.03, .14), (.02, .2), (0, .2)], plain_(("#f6f1e6", "#1f7f78", "#d9913a", "#c4452f")[(j * 3 + int(h)) % 4], .3), 16) for h in (1.6, 2.1) for j, x in enumerate(np.arange(-2.8, 2.9, .24))]
    [(area("in", (x, -11.2, z + 3.2), (x, -11.2, 0), 1.2, (1, .74, .45), 130), spin((x, -11.6, z + 2.35), [(.2, 0), (.14, .1), (.04, .25), (0, .26)], teal, 24), cyl((x, -11.6, z + 2.6), (x, -11.6, z + 3.4), .008, brass, seg=6)) for x in (-2.4, 0, 2.4)]
    for a, b in ((-4.1, -.85), (.85, 4.1)): board(((a + b) / 2, -12.52, z + 1.7), b - a, 2.1, glass()).visible_shadow = False
    door = box_((-.80, -12.62, z + .02), (-.74, -13.42, z + 2.34), teal, .01); bpy.context.view_layer.update()
    put("outdoor_table_chair_set_01", (-2.7, -14.2, z), 100); put("outdoor_table_chair_set_01", (3.1, -14.3, z), 70); put("standing_chalkboard_01", (1.55, -13.7, z), 12, .8)
    for x in (-1.25, 1.25): put("planter_pot_clay", (x, -13.05, z), 0, 2.2); flowers((x, -13.05, z + .50), .22, 0, np.random.default_rng(int(x * 9 + 40)), "#ff8fb8"); flowers((x, -13.05, z + .60), .16, 90, np.random.default_rng(int(x * 9 + 41)), "#ff8fb8")
    put("wine_barrel_01", (-3.95, -13.2, z), 0, 1.); put("wooden_crate_01", (-4.1, -13.9, z), 20, .9, None)
    for x, h, c in ((-10.5, 9.5, "#e8b7a6"), (9.8, 8.8, "#f3dfb8")): box_((x - 4.6, -12.4, z), (x + 4.6, -4, z + h), pbr("clay_plaster", .30, c, .55, 1.75, (.7, .98), .45, .008), .02)
    tower(z)
def tower(z):   # the old clock tower behind the roofs
    st = pbr("clay_plaster", .30, "#f3e3c6", .5, 1.7, (.7, .98), .45, .008); stone = pbr("white_rough_plaster", .8, "#d9cbb4", .5, 1.1, (.6, .9), .6, .01); x, y = 2.6, 3.; box_((x - 2, y - 2, z), (x + 2, y + 2, z + 17), st, .04); [box_((x - 2.25, y - 2.25, z + h), (x + 2.25, y + 2.25, z + h + .35), stone, .05) for h in (11.2, 16.8)]
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): box_((x + a * 1.9, y + b * 1.9, z + 17.1), (x + a * 1.35, y + b * 1.35, z + 20), stone, .03)
    box_((x - 2.1, y - 2.1, z + 20), (x + 2.1, y + 2.1, z + 20.4), stone, .05); cyl((x, y, z + 20.4), (x, y, z + 24), 2.7, pbr("clay_roof_tiles_03", .5, "#ffd2b8", 1., 1.3), .05, 4); cyl((x, y - 2.0, z + 14), (x, y - 2.15, z + 14), 1.5, plain_("#c9963f", .25, 1.), seg=64, bev=.03); cyl((x, y - 2.14, z + 14), (x, y - 2.18, z + 14), 1.32, plain_("#fbf5e6", .5), seg=64); ink = plain_("#1a1a20", .5)
    for i in range(12): a = i * math.pi / 6; o = box_((-.04, -.02, .98), (.04, .02, 1.2), ink, 0); o.matrix_world = Matrix.Translation((x, y - 2.19, z + 14)) @ Matrix.Rotation(a, 4, "Y")
    for a, l, w in ((5.31, .75, .07), (1.05, 1.05, .045)): o = box_((-w, -.02, -.15), (w, .02, l), ink, .01); o.matrix_world = Matrix.Translation((x, y - 2.21, z + 14)) @ Matrix.Rotation(a, 4, "Y")
# ------------------------------------------------------------ Wexby, dressed for this world
def suit():
    n = N("suit"); o = n.obj(); a = n("TexWave", {"bands_direction": "DIAGONAL"}, Vector=o, Scale=210., Distortion=.3).outputs[1]; b = n("TexWave", {"bands_direction": "DIAGONAL"}, Vector=n("Mapping", Vector=o, Scale=(-1, 1, 1)), Scale=210., Distortion=.3).outputs[1]; x = n.xyz(o)[0]; tw = n.mix(n.math("GREATER_THAN", n.math("SINE", n.math("MULTIPLY", x, 700.)), 0.), a, b); fold = n("TexNoise", Vector=n("Mapping", Vector=o, Scale=(1.6, 1.6, .7)), Scale=8., Detail=1.5, Distortion=.6).outputs[0]
    c = n.mix(n.math("MULTIPLY", tw, .5), lin("#0e0f15"), lin("#23252f")); return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=.72, Sheen_Weight=.30, Sheen_Roughness=.45, Sheen_Tint=(.70, .80, 1, 1), Specular_IOR_Level=.35, Normal=n("Bump", Strength=.25, Distance=.0008, Height=tw, Normal=n("Bump", Strength=.30, Distance=.014, Height=fold))))
def face_skin():
    n = N("skin"); return n.end(n("BsdfPrincipled", Base_Color=lin("#f3e9e2"), Roughness=.40, Subsurface_Weight=.55, Subsurface_Radius=(1, .42, .30), Subsurface_Scale=.03, Coat_Weight=.10, Coat_Roughness=.3, Specular_IOR_Level=.4, Normal=n("Bump", Strength=.10, Distance=.0006, Height=n("TexNoise", Vector=n.obj(), Scale=380.))))
def steam(at, cam, t, k=1.):   # soft real steam: thin veils that climb and turn
    n = N("steam"); uv = n("TexCoord").outputs["UV"]; x, y, _ = n.xyz(uv); v = n("Mapping", Vector=uv, Location=(0, -t * .55, t * .12), Scale=(2.4, 1.25, 1)).outputs[0]; a = n("TexNoise", Vector=v, Scale=1.6, Detail=4., Distortion=1.6).outputs[0]; w = n.math("POWER", n.math("SUBTRACT", 1., n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", a, .5)), 7.)), 2., clamp=True); g = n.math("MULTIPLY", n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", x, .5)), .48, .08), n.math("MULTIPLY", n.rng(y, 0., .12), n.rng(y, 1., .35))); al = n.math("MULTIPLY", n.math("MULTIPLY", w, g), .42 * k); m = n.end(n("MixShader", i0=al, i1=n("BsdfTransparent"), i2=n("Emission", Color=(1, .95, .88, 1), Strength=.95)))
    rt = cam.matrix_world.to_3x3() @ Vector((1, 0, 0)); o = board(Vector(at) + Vector((0, 0, .12)), .15, .26, m, tuple(rt)); o.visible_shadow = False
def shirt2():   # clean cool white cloth: it must never look like skin
    n = N("shirt2"); co = n.obj(); g = n("TexNoise", Vector=n.scale(co, (1., .5, 1.)), Scale=22., Detail=3., Distortion=1.2).outputs[0]; w = n("TexWave", {"bands_direction": "X"}, Vector=co, Scale=240.).outputs[1]; return n.end(n("BsdfPrincipled", Base_Color=(.80, .88, 1., 1), Roughness=.72, Sheen_Weight=.3, Emission_Color=(.70, .82, 1., 1), Emission_Strength=.035, Normal=n("Bump", Strength=.25, Distance=.0006, Height=w, Normal=n("Bump", Strength=.45, Distance=.014, Height=g))))
def wexby(fm, d, cam, t):
    _m["wool#12131b"] = once("suit", suit); _m["skin#fbf7f4"] = once("face_skin", face_skin); _m["cot#ffffff"] = once("shirt2", shirt2)
    st = [o for o in d["obj"] if o["mat"].get("c") == "#eaf7ff"]; d["obj"] = [o for o in d["obj"] if o["mat"].get("c") != "#eaf7ff"]; actor(fm, d); st and steam((UP @ mat4(st[0]["m"])).translation - Vector((0, 0, .03)), cam, t)
    ch = [o for o in d["obj"] if not o.get("act") and o["mat"].get("c") == "#e0a01c"]
    if ch:   # a real old chair, painted yellow
        q = put("painted_wooden_chair_01")[0]; q.matrix_world = UP @ mat4(ch[0]["m"]) @ UP.inverted()
        if "yellow" not in _m: me = q.data.copy(); me.materials[0] = m_paint("#e0a01c", .42, .45); me.use_fake_user = True; _m["yellow"] = me
        q.data = _m["yellow"]
