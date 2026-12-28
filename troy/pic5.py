"""Extras for the YouTube picture of film 5: light for Medusa, burning green eyes, green sparks. The film itself does not use it."""
from giants5 import *; from far import cards, blob; import snake as sn
def pic(q, t, d, C):
    W = C.to_quaternion().to_matrix(); F0 = C.translation; rt, up, fw = W.col[0].normalized(), W.col[1].normalized(), -W.col[2].normalized(); T = math.tan(math.radians(d["cam"]["fov"]) / 2); view = lambda x, y, z: F0 + (fw + rt * x * T * 16 / 9 + up * y * T) * z
    for at, to, size, col, w in q.get("lights", ()): area("piclight", tuple(view(*at)), tuple(view(*to)), size, tuple(col), w)
    G = (.10, 1., .26)
    if q.get("beast"):   # the horse itself, close to us. head: where its forehead is in the picture
        import horse6 as h6; b = dict(q["beast"]); M = Matrix.Translation(view(*b["head"])) @ Matrix.Rotation(math.radians(b["rz"]), 4, "Z") @ Matrix.Rotation(math.radians(b["rx"]), 4, "X") @ Matrix.Rotation(math.radians(b.get("ry", 0)), 4, "Y") @ Matrix.Scale(b.get("s", 1.), 4) @ Matrix.Translation((0, 3.6, -8.0)); h6.horse(M, 1., pull=False, lit=b.get("lit", 2.)); warhorse(M, Matrix.Translation(F0) @ W.to_4x4(), b.get("burn", 1.))
    from props5 import m_fire7; mf = m_fire7()
    for k in mf.node_tree.nodes:   # deeper colour than a camp fire: these flames are as high as houses
        if k.type == "EMISSION" and q.get("fires"):
            u = k.inputs["Strength"].links[0].from_node; u.inputs[1].default_value = q.get("fire", 1.5)
    for i, (x, y, z, r) in enumerate(q.get("fires", ())):   # Troy burns
        o = ball("fire5", (0, 0, 0), 1., mf, 16); o.matrix_world = Matrix.Translation((x, y, z + 1.45 * r)) @ Matrix.Rotation(i * 1.3, 4, "Z") @ Matrix.Diagonal((r, r, 1.7 * r, 1)); l = bpy.data.lights.new("fire5l", "POINT"); l.color = (1., .42, .12); l.energy = q.get('firel', 220) * r * r; l.shadow_soft_size = .6 * r; o = bpy.data.objects.new("fire5l", l); bpy.context.scene.collection.objects.link(o); o.location = (x, y - r, z + 2. * r)
    if q.get("sun"): sun(tuple(q["sun"][:3]), q["sun"][3], (1., .60, .30), 1.)   # evening light on the city, the horse and the faces
    for m in bpy.data.materials:   # her eyes burn: more light in the iris, a green shine and a long flare in front of them
        if not m.use_nodes: continue
        e = {n.label: Vector([k.default_value for k in n.inputs]) for n in m.node_tree.nodes if n.type == "COMBXYZ" and n.label in ("cl", "cr")}
        if len(e) < 2 or (e["cl"] - F0).length > 8: continue
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); f = b.inputs["Emission Strength"]
        if not m.get("pic"):
            m["pic"] = 1; nt = m.node_tree; B_ = b.inputs["Base Color"]; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.; nt.links.new(B_.links[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = (.05, 1.15, .16, 1); nt.links.new(mx.outputs[2], B_); nt.links.new(mx.outputs[2], b.inputs["Emission Color"]); [nt.links.remove(l) for l in list(f.links)]; f.default_value = q.get("burn", 1.5)   # all of the eye is green, with its dark slit
        for k, c in e.items(): p = c + (F0 - c).normalized() * .06; r = q.get("shine", .045); cards("eyeglow" + k, blob(2.4), [(p, rt * r, up * r, G)], q.get("glow", .30)); cards("eyeflare" + k, blob(3.), [(p + (F0 - c).normalized() * .004, rt * r * 2.6, up * r * .09, G)], q.get("glow", .30) * 2.6); o = bpy.data.lights.new("eyel", "POINT"); o.energy = q.get("eyew", .05); o.color = G; o.shadow_soft_size = .01; l = bpy.data.objects.new("eyel", o); bpy.context.scene.collection.objects.link(l); l.location = p
    rg = np.random.default_rng(3); n = int(q.get("sparks", 0))
    if n:   # glowing sparks that fly up: soft little streaks, none on a face
        L = []
        for _ in range(n):
            x, y, z = rg.uniform(-1.05, 1.05), rg.uniform(-1, 1), rg.uniform(2., 12); a = rg.normal(.5, .45); l = z * .0034 * rg.uniform(.4, 1.) ** 1.5 * 1.7; c = rg.uniform(.16, .34)
            if any(abs(x - X) < w_ and abs(y - Y) < h_ for X, Y, w_, h_ in q.get("nospark", ())): continue
            u = rt * math.sin(a) + up * math.cos(a); v = rt * math.cos(a) - up * math.sin(a); L.append((view(x, y, z), v * l * .42, u * l * rg.uniform(.6, 1.9), int(c > .25)))
        for g, c in ((0, "#ff4a08"), (1, "#ff8a14")):   # solid embers: a light that adds itself to the bright sky would turn white
            Q_ = [k for k in L if k[3] == g]; Q_ and mesh("ember5", [tuple(p + v * math.cos(TAU * m / 10) + u * math.sin(TAU * m / 10)) for p, v, u, _ in Q_ for m in range(10)], F=[tuple(range(10 * i, 10 * i + 10)) for i in range(len(Q_))], mat=m_glow(c, q.get("sparkk", 1.5)), smooth=False)
def warhorse(M, C, burn=1., smoke=1.):   # what makes the wooden horse a monster: burning eyes under golden brows, a golden plate on its face, spikes in the mane, hot smoke
    import horse6 as h6; F0 = C.translation; W = C.to_quaternion().to_matrix(); rt, up = W.col[0].normalized(), W.col[1].normalized(); s = M.to_scale()[0]; dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); I = M.inverted()
    def skin(sd, y, z, off=0.):
        o, d_ = M @ Vector((sd * 4, y, z)), (M.to_3x3() @ Vector((-sd, 0, 0))).normalized(); r = bpy.context.scene.ray_cast(dg, o, d_); return I @ r[1] + Vector((sd * off, 0, 0)) if r[0] else None
    def top(x, y, off=0.): r = bpy.context.scene.ray_cast(dg, M @ Vector((x, y, 12)), (M.to_3x3() @ Vector((0, 0, -1))).normalized()); return I @ r[1] + Vector((0, 0, off)) if r[0] else None
    gd = m_bronze5("#d99a34", .22); dk = plain_("#120a06", .5); em = m_glow("#38ff5c", 7. * burn); G = (.10, 1., .26)
    EY = {sd: skin(sd, -3.64, 8.50) for sd in (-1, 1)}; BR = {sd: [q for y, z in ((-4.16, 8.36), (-3.98, 8.52), (-3.74, 8.68), (-3.50, 8.77), (-3.28, 8.82)) if (q := skin(sd, y, z, .05)) is not None] for sd in (-1, 1)}
    w = lambda y: .10 + .17 * np.clip((y + 4.75) / .7, 0, 1); R_ = [[top(x, y, .03) for x in np.linspace(-w(y), w(y), 9)] for y in np.linspace(-4.70, -3.86, 13)]; R_ = [r for r in R_ if all(q is not None for q in r)]   # all places are looked up while the horse is still bare
    for sd in (-1, 1):
        e = EY[sd]
        if e is None: continue
        b = ball("heye", (0, 0, 0), 1., dk, 28); b.matrix_world = M @ Matrix.Translation(e) @ Matrix.Rotation(math.radians(26), 4, "X") @ Matrix.Diagonal((.10, .34, .20, 1)); b = ball("heyeg", (0, 0, 0), 1., em, 28); b.matrix_world = M @ Matrix.Translation(e + Vector((sd * .035, 0, 0))) @ Matrix.Rotation(math.radians(26), 4, "X") @ Matrix.Diagonal((.10, .285, .145, 1)); b = ball("heyep", (0, 0, 0), 1., plain_("#021005", .2), 20); b.matrix_world = M @ Matrix.Translation(e + Vector((sd * .09, 0, 0))) @ Matrix.Rotation(math.radians(26), 4, "X") @ Matrix.Diagonal((.055, .036, .135, 1))
        L = BR[sd]
        if len(L) > 3: tube([M @ Vector(p) for p in cv(L, 24)], [s * (.03 + .105 * math.sin(math.pi * min(1, (i + 2) / 26)) ** .7) for i in range(24)], gd, 14, "hbrow")
        p = M @ (e + Vector((sd * .16, 0, 0)))
        if (p - F0).length and (M.to_3x3() @ Vector((sd, -.7, 0))).dot(F0 - p) > 0: cards(f"hglow{sd}", blob(2.3), [(p + (F0 - p).normalized() * .15 * s, rt * .85 * s, up * .85 * s, G)], .55 * burn); cards(f"hflare{sd}", blob(3.), [(p + (F0 - p).normalized() * .17 * s, rt * 2.3 * s, up * .055 * s, G)], 1.0 * burn)
        l = bpy.data.lights.new("heyel", "POINT"); l.energy = 26 * s * s * burn; l.color = G; l.shadow_soft_size = .1 * s; o = bpy.data.objects.new("heyel", l); bpy.context.scene.collection.objects.link(o); o.location = M @ (e + Vector((sd * .35, -.1, .0)))
    if len(R_) > 5: P = [q for r in R_ for q in r]; n = 9; o = mesh("hplate", [tuple(q) for q in P], F=[(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(R_) - 1) for j in range(n - 1)], mat=gd, M=M, smooth=True); u = o.modifiers.new("s", "SOLIDIFY"); u.thickness = .07; u.offset = 1; [ball("hrivet", tuple(M @ (r[k] + Vector((0, 0, .05)))), .035 * s, gd, 10) for r in R_[::2] for k in (0, 8)]; c = R_[-2][4]; c_ = R_[len(R_) * 2 // 3][4]; g = ball("hgem", (0, 0, 0), 1., em, 24); g.matrix_world = M @ Matrix.Translation(c + Vector((0, 0, .06))) @ Matrix.Diagonal((.09, .15, .07, 1))
