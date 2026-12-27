"""Poses, clothes and armour for the real people of film 5. Everything is cut from the shape of the body itself, so it fits in every pose. Metres."""
from real5 import *
import cast5 as c5, bmesh
from cast5 import BR, GD, IR, m_strip, crest, feather, shield, m_mirror, sz
# ---------- poses: the bones are calculated once, parents first
RATIO = 1.27; TS, TH = (.150, .0, 1.035), .60   # the poses are written for a small figure: its shoulder and hip
def hand_frame(d, p): d = Vector(d).normalized(); p = Vector(p); p = (p - d * p.dot(d)).normalized(); x = d.cross(p); return Matrix(((x.x, -p.x, d.x), (x.y, -p.y, d.y), (x.z, -p.z, d.z)))
def pose6(P, pz):
    r = P["rig"]; B = r.data.bones; g = pz.get; L = {b.name: b.matrix_local.copy() for b in B}; hd = lambda k: L[k].translation.copy(); G = {}; out = P["J"] = {}; order = []
    def walk(b): order.append(b); [walk(c) for c in b.children]
    [walk(b) for b in B if b.parent is None]; hip = Vector(g("hip", (0, 0, 0))) * 1.5; rad = math.radians; Rz = lambda a: Matrix.Rotation(rad(a), 3, "Z"); Rx = lambda a: Matrix.Rotation(rad(a), 3, "X"); Ry = lambda a: Matrix.Rotation(rad(a), 3, "Y")
    def spin(m, R, at=None): c = m.translation.copy() if at is None else at; return Matrix.Translation(c) @ R.to_4x4() @ Matrix.Translation(-c) @ m
    ch = Rz(g("twist", 0.)) @ Rx(g("lean", 0.)) @ Ry(g("side", 0.)); q2 = ch.to_quaternion(); half = Quaternion().slerp(q2, .5).to_matrix(); hdR = Rz(g("turn", 0.)) @ Rx(g("nod", 0.)) @ Ry(g("tilt", 0.)); qh = hdR.to_quaternion(); cur = {}
    head_ = pz.get("headscale", P["c"].get("head", 1.1))
    for b in order:
        k = b.name; m = G[b.parent.name] @ L[b.parent.name].inverted() @ L[k] if b.parent else L[k].copy(); s = "L" if k.endswith(".L") else "R"; sd = 1 if s == "L" else -1; a = g("hl" if sd > 0 else "hr")
        if k == "root": m = Matrix.Translation(hip) @ m; m = spin(m, Rz(g("hipt", 0.)))
        elif k in ("spine05", "spine04"): R = half if k == "spine05" else half.inverted() @ ch; m = spin(m, R)
        elif k == "spine02": br = g("breath", 0.); m = spin(m, Rx(-br * 1.5))
        elif k in ("neck01", "neck02", "head"): f = {"neck01": .22, "neck02": .23, "head": .55}[k]; C = G["spine01"].to_3x3() @ L["spine01"].to_3x3().inverted(); R = C @ Quaternion().slerp(qh, f).to_matrix() @ C.inverted(); m = spin(m, R)
        elif k[:-2] == "clavicle" and a: C = G["spine01"].to_3x3() @ L["spine01"].to_3x3().inverted(); up = max(0, a["at"][2] - TS[2] + .05); m = spin(m, C @ Ry(-sd * min(28, up * 70)) @ C.inverted())
        elif k[:-2] == "upperarm01":
            D = G["spine01"] @ L["spine01"].inverted(); S = m.translation.copy(); rs = hd(k); R0 = m @ L[k].inverted(); e0, w0 = R0 @ hd(f"lowerarm01.{s}"), R0 @ hd(f"wrist.{s}"); ua, la = (e0 - S).length, (w0 - e0).length; rat = (ua + la) / .40
            if a is None: a = dict(at=(.232 * sd, -.03, .655), dir=(0, -.12, -1), palm=(-sd, .15, 0), curl=.42, pole=(sd * .5, .85, -.2))
            t = Vector(a["at"]); f = lambda v: Vector((v[0] * abs(rs.x) / TS[0] * (1. if abs(v[0]) < TS[0] else 1) if abs(v[0]) <= TS[0] else math.copysign(abs(rs.x) + (abs(v[0]) - TS[0]) * rat, v[0]), rs.y + (v[1] - TS[1]) * rat, rs.z + (v[2] - TS[2]) * rat)); w_ = D @ f(t) if a.get("ch", 1) else f(t) + hip; C = D.to_3x3(); e, w_ = bend(S, w_, ua, la, C @ Vector(a.get("pole", (sd * .6, .75, -.35)))); q = (e0 - S).rotation_difference(e - S).to_matrix(); m = spin(m, q); cur[s] = (S, e, w_, a, C); out[k] = S
        elif k[:-2] == "lowerarm01": S, e, w_, a, C = cur[s]; R0 = m @ L[k].inverted(); q = (R0 @ hd(f"wrist.{s}") - m.translation).rotation_difference(w_ - e).to_matrix(); m = spin(m, q)
        elif k[:-2] in ("lowerarm02", "wrist"):
            S, e, w_, a, C = cur[s]; d = Vector(a.get("dir", tuple(C.inverted() @ (w_ - e)))); p = Vector(a.get("palm", (0, -1, 0)))
            if a.get("ch", 1): d, p = C @ d, C @ p
            R0 = m.to_3x3() @ L[k].to_3x3().inverted(); f2, f3, f5 = hd(f"finger2-1.{s}"), hd(f"finger3-1.{s}"), hd(f"finger5-1.{s}"); w0 = hd(f"wrist.{s}"); d0 = (f3 - w0).normalized(); p0 = (f5 - f2).cross(d0) * sd; now = R0 @ hand_frame(d0, p0); want = hand_frame(d, p); R = want @ now.inverted()
            if k[:-2] == "lowerarm02": ax = (w_ - e).normalized(); q = R.to_quaternion(); tw = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(ax), q.w); tw = (tw + math.pi) % TAU - math.pi; m = spin(m, Matrix.Rotation(tw * .55, 3, ax))
            else: m = spin(m, R); out[f"H{s}"] = Matrix.Translation(m.translation) @ want.to_4x4()
        elif k.startswith("finger"):
            a = a or dict(curl=.42); n, j = int(k[6]), int(k[8]); c = a.get("curl", .3); c = (.05 if n == 2 else 1.) if a.get("point") else c; W = G[f"wrist.{s}"].to_3x3() @ L[f"wrist.{s}"].to_3x3().inverted()
            f2, f3, f5 = hd(f"finger2-1.{s}"), hd(f"finger3-1.{s}"), hd(f"finger5-1.{s}"); w0 = hd(f"wrist.{s}"); d0 = (f3 - w0).normalized(); ax = (f5 - f2).normalized()
            Q = G[b.parent.name].to_3x3() @ L[b.parent.name].to_3x3().inverted()
            if n > 1: m = spin(m, Matrix.Rotation(-sd * rad((c * (62 if j == 1 else 84 if j == 2 else 50)) - (12 if j == 1 else 14)), 3, (Q @ ax).normalized()))
            elif j > 1: m = spin(m, Matrix.Rotation(-sd * rad(c * 42), 3, (Q @ (d0 * .8 - ax * .5)).normalized()))
        elif k[:-2] == "upperleg01":
            H = m.translation.copy(); R0 = m @ L[k].inverted(); k0, a0 = R0 @ hd(f"lowerleg01.{s}"), R0 @ hd(f"foot.{s}"); ul, ll = (k0 - H).length, (a0 - k0).length; ft = g("fl" if sd > 0 else "fr") or (.070 * sd, 0, 0); an = Vector((ft[0] * 1.5, ft[1] * 1.5 + hd(f"foot.{s}").y, ft[2] * 1.5 + hd(f"foot.{s}").z)); po = g("kl" if sd > 0 else "kr", (sd * .14, -1, 0)); kn, an = bend(H, an, ul, ll, Vector(po)); m = spin(m, (k0 - H).rotation_difference(kn - H).to_matrix()); cur["l" + s] = (H, kn, an)
        elif k[:-2] == "lowerleg01": H, kn, an = cur["l" + s]; R0 = m @ L[k].inverted(); m = spin(m, (R0 @ hd(f"foot.{s}") - m.translation).rotation_difference(an - kn).to_matrix())
        elif k[:-2] == "foot": m = Matrix.Translation(m.translation) @ (Rz(g("tl" if sd > 0 else "tr", 0.)) @ Rx(g("pl_" if sd > 0 else "pr_", 0.)) @ L[k].to_3x3()).to_4x4()
        if k == "head": m = m @ Matrix.Scale(head_, 4)
        G[k] = m
    for b in order: q = L[b.parent.name].inverted() @ L[b.name] if b.parent else L[b.name]; r.pose.bones[b.name].matrix_basis = ((G[b.parent.name] if b.parent else Matrix.Identity(4)) @ q).inverted() @ G[b.name]
    out.update({k: G[k] @ L[k].inverted() for k in ("root", "spine05", "spine03", "spine02", "spine01", "head", "neck01")}); out["arm"] = {(1 if s == "L" else -1): cur[s][:3] for s in "LR"}; out["leg"] = {(1 if s == "L" else -1): cur["l" + s] for s in "LR"}; bpy.context.view_layer.update(); return out
# ---------- clothes cut from the body
def restX(P):   # the body with its shape, standing in rest
    o = P["body"]; n = len(o.data.vertices); q = np.empty(n * 3, np.float32); K = o.data.shape_keys
    if not K: o.data.vertices.foreach_get("co", q); return q.reshape(-1, 3)
    K.key_blocks[0].data.foreach_get("co", q); B = q.reshape(-1, 3).copy(); X = B.copy(); U = P["units"] if "units" in P else set()
    for k in K.key_blocks[1:]:
        if k.name in U: continue
        k.data.foreach_get("co", q); X += (q.reshape(-1, 3) - B) * k.value
    return X
def shell(P, name, mat, planes=(), off=.006, part="helper-tights", keep=None, cuts=1, smooth=4, fold=None, thick=.004, sub=1, swell=None):   # planes: (point, normal): what lies on the side of the normal goes away
    src = P["body"]; X = restX(P); o = bpy.data.objects.new(name, src.data.copy()); bpy.context.scene.collection.objects.link(o); [o.vertex_groups.new(name=g.name) for g in src.vertex_groups]
    if o.data.shape_keys: o.shape_key_clear()
    gi = src.vertex_groups[part].index; ok = np.zeros(len(X), bool)
    for v in src.data.vertices:
        for g in v.groups:
            if g.group == gi: ok[v.index] = True
    b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); [setattr(v, "co", X[v.index]) for v in b.verts]; bmesh.ops.delete(b, geom=[f for f in b.faces if not all(ok[v.index] for v in f.verts) or (keep and not keep(f.calc_center_median()))], context="FACES"); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    cuts and bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=cuts, use_grid_fill=True, smooth=.6)
    for p, n in planes: bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p, plane_no=n, clear_outer=True, dist=1e-5)
    b.verts.ensure_lookup_table(); b.normal_update()
    for _ in range(smooth): bmesh.ops.smooth_vert(b, verts=[v for v in b.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    b.normal_update(); N_ = [v.normal.copy() for v in b.verts]
    for v, n in zip(b.verts, N_): c = v.co.copy(); v.co = c + n * (off + (fold(c, n) if fold else 0.)) + (Vector(swell(c, n)) if swell else Vector())
    uv = b.loops.layers.uv.get("u") or b.loops.layers.uv.new("u"); zs = [v.co.z for v in b.verts]; z0, z1 = min(zs), max(zs)
    for f in b.faces:
        f.smooth = True; f.material_index = 0
        a = [math.atan2(l.vert.co.x, -l.vert.co.y) for l in f.loops]; wrap = max(a) - min(a) > 3
        for l, a_ in zip(f.loops, a): l[uv].uv = ((a_ + (TAU if wrap and a_ < 0 else 0)) / TAU + .5, .72 * (z1 - l.vert.co.z) / max(1e-4, z1 - z0))
    b.to_mesh(o.data); b.free(); o.data.materials.clear(); o.data.materials.append(mat); o.parent = P["rig"]; m = o.modifiers.new("arm", "ARMATURE"); m.object = P["rig"]
    if sub: m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = sub
    if thick: m = o.modifiers.new("thick", "SOLIDIFY"); m.thickness = thick; m.offset = 1
    P["all"].append(o); P.setdefault("wear", {})[name] = o; return o
def loops(o):   # the open edges of a piece of clothes, after the pose
    md = [(m, m.show_viewport) for m in o.modifiers if m.type in ("SOLIDIFY", "SUBSURF")]; [setattr(m, "show_viewport", False) for m, _ in md]; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); b = bmesh.new(); b.from_mesh(me); M = o.matrix_world.copy(); E = {}
    for d in b.edges:
        if d.is_boundary: i, j = d.verts[0].index, d.verts[1].index; E.setdefault(i, []).append(j); E.setdefault(j, []).append(i)
    b.verts.ensure_lookup_table(); out, seen = [], set()
    for i in E:
        if i in seen: continue
        L, c = [i], i; seen.add(i)
        while True:
            n = [j for j in E[c] if j not in seen]
            if not n: break
            c = n[0]; seen.add(c); L.append(c)
        if len(L) > 6: out.append([M @ b.verts[j].co for j in L])
    b.free(); e.to_mesh_clear(); [setattr(m, "show_viewport", s) for m, s in md]; return out
def rim(P, o, r, mat, name="rim", only=None):   # a rolled edge
    for L in loops(o):
        if only and not only(sum(L, Vector()) / len(L)): continue
        L = np.array(L + L[:1]); 
        for _ in range(2): L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4
        tube([Vector(p) for p in L], r, mat, 10, name, cap=False)
class Person: pass
def around(bv, T, z, a, r1=.6):   # from outside to the middle: where is the cloth
    d = T.to_3x3() @ Vector((math.sin(a), -math.cos(a), 0)); c = T @ Vector((0, .01, z)); h = bv.ray_cast(c + d * r1, -d, r1); return (h[0] - c).length if h[0] is not None else .12
def bvh(*obs): V, F, n = [], [], 0; [None for _ in ()]; return BVHTree.FromPolygons(*(lambda L: (sum([[tuple(map(float, p)) for p in x] for x, _ in L], []), sum([[tuple(int(i) + k for i in t) for t in T] for k, T in zip(np.cumsum([0] + [len(x) for x, _ in L[:-1]]), [t for _, t in L])], [])))([evald(o) for o in obs]))
def skirtgrid(b, z0, z1, flare=.10, off=.012, t=0., wind=(0, 0), k=181, m=40, pleat=.014, n=26, seed=1., k_hip=.030):   # cloth from the belt to its hem, over both legs. World space is the space of the person
    J = b.J; pl = J["root"]; sz_ = b.zhip / .92; feet, kn, h0 = [J["leg"][s][2] for s in (1, -1)], [J["leg"][s][1] for s in (1, -1)], [J["leg"][s][0] for s in (1, -1)]; A_ = np.linspace(math.pi, 3 * math.pi, k); w0 = np.array([around(b.bv, pl, z0, a) for a in A_]); w0 = np.array([np.median(np.take(w0, range(i - 5, i + 6), mode="wrap")) for i in range(k)]); R_ = []
    for i in range(m):
        v = i / (m - 1); z = z0 + (z1 - z0) * v; c0 = pl @ Vector((0, .01, z)); pts = []
        for s in (0, 1): H_, K_, F_ = h0[s], kn[s], feet[s]; sg = (H_, K_) if c0.z > K_.z else (K_, F_); d = sg[1].z - sg[0].z; u = min(1, max(0, (c0.z - sg[0].z) / d)) if abs(d) > .02 else 1.; pts.append(sg[0].lerp(sg[1], u))
        cx, cy = c0.x * (1 - v) + (pts[0].x + pts[1].x) / 2 * v, c0.y * (1 - v) + (pts[0].y + pts[1].y) / 2 * v; hipb = k_hip * math.sin(math.pi * min(1, v * (z0 - z1) / (.34 * sz_))) ** .8 if z0 - z1 > .1 else 0; ring = []; drop = (z0 - z) / .9; fl = flare * drop ** 1.1; lr_ = np.interp(c0.z / sz_, [.1, .45, .55, .85], [.075, .085, .098, .118]) * sz_ + off
        for j, a in enumerate(A_):
            top_ = min(1., max(0., z0 - z) / .05); r = w0[j] + off * (.25 + .75 * top_) + hipb + fl; leg_ = sup([(p.x - cx, p.y - cy) for p in pts], a, (lr_, lr_)); kk = min(1., max(0., (z0 - z) / (.20 * sz_))); r = r + max(0., leg_ - r) * kk * kk * (3 - 2 * kk); p_ = pleat * (.10 + .20 * top_ + min(1., drop * 2.2) * top_); big = math.sin(a * n + 1.6 * math.sin(a * 3 + seed) + .5 * math.sin(v * 2.4 + a * 2)); r += p_ * (abs(big) ** .75 * math.copysign(1, big) + .40 * math.sin(a * (n * 2 + 3) + seed * 2 + v)) + .016 * v * math.sin(a * 5 + seed + t * 1.7)
            ring.append((cx + r * math.sin(a) + wind[0] * v * v * (.6 + .4 * math.sin(t * 5 + a)), cy - r * math.cos(a) + wind[1] * v * v * (.6 + .4 * math.sin(t * 5.6 + a)), c0.z + .012 * v * math.sin(a * n * .5 + 2)))
        R_.append(ring)
    return np.array(R_)
def skirt6(b, z0, z1, mat, name="skirt", thick=.004, **k): return loft(skirtgrid(b, z0, z1, **k), mat, name, M=b.M, thick=thick)
def strips6(b, z0, L, mat, n=20, rows=2, off=.030, name="strip"):   # leather strips that hang from the belt
    for row in range(rows):
        G_ = skirtgrid(b, z0, z0 - L * (1 - .22 * row), .09, off + .010 * (rows - row), b.t, pleat=0., k=n * 12 + 1, m=9, k_hip=.012); P_, F, U = [], [], []; K = n * 12
        for i in range(n):
            c = int((i + .5 * (row % 2)) * 12); q = len(P_)
            for v in range(9):
                for j in range(6): P_.append(tuple(G_[v][(c + 1 + j * 2) % K] * [1, 1, 1] + np.array([0, 0, -.018 * math.sin(math.pi * j / 5) if v == 8 else 0]))); U.append((j / 5, v / 8))
            F += [(q + 6 * v + j, q + 6 * v + j + 1, q + 6 * v + 7 + j, q + 6 * v + 6 + j) for v in range(8) for j in range(5)]
        o = mesh(name, P_, F=F, mat=mat, uv=U, M=b.M, smooth=True); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .005; s.offset = 1; s = o.modifiers.new("b", "BEVEL"); s.width = .0018; s.segments = 2
def belt6(b, z, h, mat, off=.012, name="belt", T=None):
    T = T or b.J["root"]; A_ = np.linspace(0, TAU, 120); w = np.array([around(b.bv, T, z, a) for a in A_]); w = np.array([np.max(np.take(w, range(i - 4, i + 5), mode="wrap")) for i in range(120)]); w[-1] = w[0]; R_ = [[tuple(T @ Vector(((r + o_) * math.sin(a), .01 - (r + o_) * math.cos(a), z + dz))) for a, r in zip(A_, w)] for dz, o_ in ((-h / 2, off * .2), (-h / 2, off), (-h * .2, off + .004), (h * .2, off + .004), (h / 2, off), (h / 2, off * .2))]; return loft(R_, mat, name, M=b.M)
def sleeve6(b, sd, mat, l=1.0, r0=.085, r1=.16, drop=1., n=44, name="sleeve"):   # l: 1 = to the elbow, 2 = to the hand. The cloth lies on the arm and falls flat in folds
    s, e, h = b.J["arm"][sd]; K = 145; T = b.J["spine01"].to_3x3(); lat = T @ Vector((sd, 0, 0)); s0 = s + T @ Vector((-sd * .052, .002, .010)); path = cv([s0, s + T @ Vector((-sd * .004, 0, .004)), s.lerp(e, .5), e, e.lerp(h, .5), h], 90); X = None; R_ = []; dn = Vector((0, 0, -1))
    for i in range(n):
        v = i / (n - 1); u = min(89, int(v * (.13 + .87 * min(1, l * .5)) * 89)); d = (Vector(path[min(89, u + 2)]) - Vector(path[max(0, u - 2)])).normalized(); p = Vector(path[u]); X = lat - d * lat.dot(d); X = X.normalized() if X.length > .25 else (T @ Vector((0, 0, 1))).cross(d).normalized(); Y = d.cross(X); fit = .054 + .010 * math.sin(min(1, v * 6) * 1.57); ra = fit + (r1 - fit) * max(0., (v - .10) / .90) ** 1.35; up = abs(d.z); ring = []
        for j in range(K):
            a = TAU * j / (K - 1); ca, sa = math.cos(a), math.sin(a); wide = ra * (1 - .50 * up * min(1., (ra - fit) / .06)); g = min(1., max(0., (ra - fit) / .05)); f = g * (.20 * abs(math.sin(a * 5.5 + sd * 1.3 + 1.2 * math.sin(v * 3 + a))) + .07 * math.sin(a * 17 + v * 4)) + .030 * math.sin(v * 34 + 2.5 * math.sin(a * 2 + v * 3)) * (1 - v * .6); q = p + X * ca * wide * (1 - .6 * f) + Y * sa * ra * (1 - f); q += dn * (ra - fit) * .95 * drop * (1 - up); q.z -= .022 * g * (.5 + .5 * math.sin(a * 5.5 + sd)); ring.append(tuple(q))
        R_.append(ring)
    return loft(R_, mat, name, M=b.M, thick=.003)
def cape6(b, mat, L=1.2, wid=.30, wind=(0, .10), t=0., low=.03, name="cape", pinmat=None, shoulder=.17):   # hangs from the shoulders, lies on the back, moves in the wind
    T = b.J["spine01"]; m, k = 46, 121; R_ = []; zt = b.zneck - .055
    for i in range(m):
        v = i / (m - 1); row = []
        for j in range(k):
            u = j / (k - 1) * 2 - 1; a = u * (1.95 - .25 * v); z = zt - .055 * abs(u) ** 2.2; x0, y0 = shoulder * math.sin(a), .035 + .105 * math.cos(a); p = T @ Vector((x0, y0, z)); q = Vector((x0 * (1 + (wid / .17 - 1) * v), .075 + (.12 + .13 * v) * math.cos(a * .9), 0)); c = T @ Vector((0, 0, z)); p2 = Vector((c.x * .4, c.y * .4, p.z)) + (T.to_3x3() @ Vector((q.x, q.y, 0))); w_ = min(1, v * 3.2); w_ = w_ * w_ * (3 - 2 * w_); p = p.lerp(p2, w_); p.z = (T @ Vector((x0, y0, z))).z - L * v; f = .026 * (.12 + v ** .8) * (math.sin(u * 17 + 1.6 * math.sin(v * 3 + t * 1.6)) + .4 * math.sin(u * 39 + 3 * v)); p.y += f; p.x += f * .5; am = v ** 1.4; p.x += wind[0] * am * (1 + .25 * math.sin(t * 5.2 - v * 5 + u * 2)); p.y += wind[1] * am * (1 + .30 * math.sin(t * 6.1 - v * 6 + u * 1.5)); p.z += (abs(wind[0]) + abs(wind[1])) * .5 * am * v; p.z = max(p.z, low + .012 * math.sin(u * 20)); row.append(tuple(p))
        R_.append(row)
    loft(R_, mat, name, M=b.M, thick=.005)
    for s in (-1, 1): a = s * 1.95; e = ball("pin", (0, 0, 0), 1., pinmat or GD(), 24); e.matrix_world = b.M @ T @ Matrix.Translation((shoulder * math.sin(a), .035 + .105 * math.cos(a) - .012, zt - .055)) @ Matrix.Diagonal((.026, .014, .026, 1))
def sash6(b, mat, side=1, w=.16, off=.012, name="sash", tail=.55, t=0.):   # a wide cloth over one shoulder, round the body, in folds
    T = b.J["spine02"]; K = 160; R_ = []; zs, zw = b.zneck - .055, b.zbelt + .01
    for i in range(22):
        v = i / 21; row = []; As = np.linspace(math.pi, 3 * math.pi, K); zz_ = [min(zw + (zs - zw) * (.5 + .5 * math.sin(a)) ** 1.05 + (v - .5) * w * (1 - .45 * (.5 + .5 * math.sin(a)) ** 3), b.zneck - .035) for a in As]; rr_ = np.array([around(b.bvt, T, z, a) for a, z in zip(As, zz_)]); rr_ = np.array([np.median(np.take(rr_, range(j - 9, j + 10), mode='wrap')) for j in range(K)]); rr_ = np.convolve(np.concatenate([rr_[-5:], rr_, rr_[:5]]), np.ones(11) / 11, 'valid')
        for a, r0_ in zip(As, rr_): u = .5 + .5 * math.sin(a); z = zw + (zs - zw) * u ** 1.05 + (v - .5) * w * (1 - .45 * u ** 3); z = min(z, b.zneck - .035); r = r0_ + off + .007 * abs(math.sin(v * 15 + a * 1.5 + 1.1 * math.sin(a * 3))) + .004 * math.sin(v * 31 + a * 4); row.append((r * math.sin(a) * side, .01 - r * math.cos(a), z + .012 * max(0, u - .85) / .15))
        R_.append(row)
    R_ = np.array(R_); S_ = R_.copy()
    for _ in range(3): R_[1:-1, 1:-1] = (R_[1:-1, 1:-1] * 2 + R_[:-2, 1:-1] + R_[2:, 1:-1] + R_[1:-1, :-2] + R_[1:-1, 2:]) / 6
    return loft([[tuple(T @ Vector(p)) for p in r] for r in R_], mat, name, M=b.M, thick=.005)
def section(X, T, co, no, keep=None):   # where a plane cuts the skin: closed lines
    d = (X - np.array(co)) @ np.array(no); S = {}; key = lambda i, j: (min(i, j), max(i, j)); pt = {}
    for t in T[(d[T].min(1) < 0) & (d[T].max(1) >= 0)]:
        e = [key(i, j) for i, j in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if (d[i] < 0) != (d[j] < 0)]
        if len(e) == 2:
            for k in e: pt.setdefault(k, X[k[0]] + (X[k[1]] - X[k[0]]) * (d[k[0]] / (d[k[0]] - d[k[1]])))
            S.setdefault(e[0], []).append(e[1]); S.setdefault(e[1], []).append(e[0])
    out, seen = [], set()
    for i in S:
        if i in seen: continue
        L, c = [i], i; seen.add(i)
        while True:
            n = [j for j in S[c] if j not in seen]
            if not n: break
            c = n[0]; seen.add(c); L.append(c)
        L = np.array([pt[j] for j in L])
        if len(L) > 5 and (keep is None or keep(L.mean(0))): out.append(L)
    return out
def sandals(b, P, mat, legs=3, gold=None):   # a sole under the real foot and flat straps round it
    X, T = evald(P["body"]); from scipy.spatial import ConvexHull
    for sd in (1, -1):
        H_, kn, an = b.J["leg"][sd]; r = P["rig"]; s = "L" if sd > 0 else "R"; pb = r.pose.bones[f"foot.{s}"]; D = pb.matrix @ r.data.bones[f"foot.{s}"].matrix_local.inverted(); Di = np.array(D.inverted()); q = X @ Di[:3, :3].T + Di[:3, 3]; near = (q[:, 2] < .20) & (q[:, 0] * sd > 0) & (np.abs(q[:, 1]) < .35) & (np.abs(q[:, 0] - r.data.bones[f"foot.{s}"].head_local.x) < .085); idx = near[T].all(1); Tn = T[idx]; f = q[near & (q[:, 2] < .035)]
        if len(f) < 9: continue
        h = f[ConvexHull(f[:, :2]).vertices, :2]; c = h.mean(0); h = np.concatenate([h, h[:1]]); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(h, axis=0), axis=1))]); u = np.linspace(0, l[-1], 60, endpoint=False); h = np.stack([np.interp(u, l, h[:, i]) for i in (0, 1)], 1)
        for _ in range(4): h = (np.roll(h, 1, 0) + 2 * h + np.roll(h, -1, 0)) / 4
        h = c + (h - c) * 1.07; z0 = f[:, 2].min(); R_ = [[tuple(D @ Vector((*(c + (p - c) * k), z))) for p in np.concatenate([h, h[:1]])] for z, k in ((z0 + .003, .02), (z0 + .003, .98), (z0 - .001, 1.), (z0 - .014, 1.), (z0 - .016, .97), (z0 - .016, .02))]; loft(R_, mat, "sole", M=b.M)
        toe, heel = f[:, 1].min(), f[:, 1].max(); an0 = r.data.bones[f"foot.{s}"].head_local; B_ = [((c[0], toe + .062, 0), (0, 1, .10)), ((c[0], toe + .105, 0), (0, 1, .32)), ((c[0], (toe + heel) / 2 + .015, 0), (0, 1, .55)), ((an0.x, an0.y, .098), (0, .10, 1))] + [((an0.x, an0.y, .125 + .045 * i), (.10 * (-1) ** i, .22 * (-1) ** i, 1)) for i in range(legs)]
        for co, no in B_:
            no = Vector(no).normalized()
            for L in section(q, Tn, co, no, lambda m: True):
                L = np.concatenate([L, L[:1]]); m = L.mean(0); g = L - m; L = m + g * (1 + .0055 / (np.linalg.norm(g, axis=1)[:, None] + 1e-6)); hh = Vector(no) * .0065; loft([[tuple(D @ (Vector(p) + hh * k)) for p in L] for k in (-1, 1)], mat, "strap", M=b.M, thick=.0025)
        if gold: e = ball("buckle", (0, 0, 0), 1., gold, 16); p = q[near & (np.abs(q[:, 0] - c[0]) < .012) & (np.abs(q[:, 1] - (toe + heel) / 2 - .0) < .02)]; p = p[np.argmax(p[:, 2])] if len(p) else (c[0], 0, .08); e.matrix_world = D @ Matrix.Translation(tuple(p)) @ Matrix.Diagonal((.011, .011, .005, 1))
def muscle(b, k=1.):   # the breast plate is hammered into the shape of a strong man
    H = b.zneck - b.zbelt; sg = lambda v: 1 / (1 + math.exp(-max(-40, min(40, v))))
    def f(c, n):
        x, h = abs(c.x), (c.z - b.zbelt) / H; e = lambda x0, h0, sx, sh: math.exp(-((x - x0) / sx) ** 2 - ((h - h0) / sh) ** 2)
        if n.y > .15: return k * (-.008 * math.exp(-(x / .014) ** 2) * sg((.86 - h) * 30) + .007 * e(.075, .72, .05, .14) + .005 * e(.045, .25, .03, .2))
        pec = .018 * e(.074, .66, .062, .155) * sg((h - .515 - .35 * max(0, x - .06)) / .016); ab = sum(.0085 * e(.034, h0, .026, .050) for h0 in (.43, .31, .185)); arch = -.006 * math.exp(-((h - (.52 - 2.1 * max(0, x - .02))) / .035) ** 2) * (x < .15); side = .005 * sum(e(.105 + .01 * i, .40 - .085 * i, .020, .030) for i in range(3)); return k * (pec + ab + arch + side - .0060 * math.exp(-(x / .0075) ** 2) * sg((.80 - h) * 25) - .004 * e(0, .12, .010, .028))
    return f
def shoes6(P, mat, high=.0):   # soft leather boots cut from the foot; high: up the leg
    X = restX(P); z = .115 + high; return shell(P, "boots", mat, [(Vector((0, 0, z)), Vector((0, 0, 1)))], .007, "body", lambda c: c.z < z + .06 and abs(c.x) < .5, 1, 14, None, .003, 1)
def helm6_f(p):   # open helmet of Troy: dome, long cheek plates, neck guard, a strong brow
    x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); dome = egg(p, (0, .04, .12), (1.17, 1.14, 1.16)); d = sm(dome, limb(x, (1.02, -.30, -.20), (.84, -.68, -1.02), .27, .12), .14); d = sm(d, limb(p, (0, .95, -.35), (0, 1.32, -.92), .34, .10) - .02, .30); ins = egg(p, (0, .04, .10), (1.085, 1.055, 1.08)); ins = sm(ins, limb(x, (.93, -.22, -.20), (.75, -.58, -1.04), .24, .118), .16); d = np.maximum(d, -ins); d = np.maximum(d, -1.22 - p[..., 2])
    fr = np.maximum(np.maximum(x[..., 0] - .80 - .06 * np.sin(np.clip(-p[..., 2], 0, 1.2) * 2.6), p[..., 2] - .44 + .16 * x[..., 0] ** 2), p[..., 1] + .10); d = cut(d, fr, .04); d = np.maximum(d, -np.maximum(-.50 - p[..., 2], np.maximum(p[..., 1] - .42, -p[..., 1] - .30)))
    rim_ = np.abs(np.maximum(x[..., 0] - .84 - .06 * np.sin(np.clip(-p[..., 2], 0, 1.2) * 2.6), p[..., 2] - .48 + .16 * x[..., 0] ** 2)) - .040; d = sm(d, np.maximum(np.maximum(rim_, np.abs(dome) - .055), np.maximum(p[..., 1] + .25, -.35 - p[..., 2])), .03)
    for zz, s in ((.62, 0), (.74, 1)): d = sm(d, np.maximum(np.abs(p[..., 2] + .10 * p[..., 1] - zz) - .016, np.abs(dome) - .022), .012)   # raised lines round the dome
    sw = np.abs(np.hypot(x[..., 0] - 1.02, 0) * 0 + np.hypot(p[..., 1] + .02, p[..., 2] - .02) - .20) - .022; return sm(d, np.maximum(np.maximum(sw, np.abs(dome) - .035), .7 - x[..., 0]), .015)
def helmet6(b, mat, col, h=.75, L=2.5, wind=.3, plume=True):
    P_, F = kept("helm6b", lambda: clay.skin(helm6_f, (-1.40, -1.3, -1.4), (1.40, 1.75, 1.4), 200)); M = b.head6; mesh("helmet", P_, F=F, M=M, mat=mat, smooth=True); crest(M, col, h, L, False, b.t, wind, 9000); s = M.to_scale()[0]
    a = np.linspace(-.80, .80, 24); tube([M @ Vector((v * 1.04, -(1.19 * math.sqrt(max(.0, 1 - (v * .86) ** 2))) + .02, .50 - .16 * v * v)) for v in a], .030 * s, GD(), 10, "brow"); return M
def headspace(b, M): return M @ Matrix.Translation((0, 2.52, .92)) @ Matrix.Diagonal((2.28, 2.86, 2.62, 1))   # 1 = half a skull

# ---------- snakes and the blindfold of Medusa, in head space (1 = half the distance between the eyes)
def m_snake(c1, c2, c3): 
    def f():
        n = N("snake6"); uv = n("UVMap", {"uv_map": "u"}).outputs[0]; x, y, _ = n.xyz(uv); K, L_ = 22., 92.; row = n.math("FLOOR", n.math("MULTIPLY", y, L_)); sh = n.math("MULTIPLY", n.math("MODULO", row, 2.), .5); a = n.math("SUBTRACT", n.math("FRACT", n.math("ADD", n.math("MULTIPLY", x, K), sh)), .5); c = n.math("FRACT", n.math("MULTIPLY", y, L_)); d = n.math("ADD", n.math("MULTIPLY", n.math("ABSOLUTE", a), 1.5), n.math("ABSOLUTE", n.math("SUBTRACT", c, .45))); h = n.rng(d, .85, .25); be = n.rng(n.math("COSINE", n.math("MULTIPLY", x, TAU)), .45, .75); pat = n("TexNoise", Vector=n.scale(uv, (3., 13., 1.)), Scale=1., Detail=1.5).outputs[0]; band = n.rng(n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", y, 75.)), .55), n.math("MULTIPLY", n.math("SUBTRACT", pat, .5), 5.)), -.7, .9); col = n.mix(band, lin(c1), lin(c2)); col = n.mix(be, col, lin(c3)); col = n.mix(n.rng(d, .62, .90, 0., .8), col, (.008, .014, .010, 1)); return fin(n, n("BsdfPrincipled", Base_Color=col, Roughness=.30, Coat_Weight=.35, Coat_Roughness=.22, Specular_IOR_Level=.5, Normal=n("Bump", Strength=.9, Distance=.0008, Height=h).outputs[0]))
    return once(("snake6", c1, c2, c3), f)
def snakehead_f(op=0.):   # looks to -y; length about 2
    def f(p):
        x = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = egg(p, (0, .05, .10), (.56, .80, .30)); d = sm(d, egg(p, (0, -.62, .04), (.33, .52, .22)), .18); d = sm(d, egg(x, (.36, .30, .02), (.30, .46, .26)), .16); d = sm(d, limb(p, (0, .55, .02), (0, 1.25, .0), .30, .34), .22); d = sm(d, limb(x, (.20, -.62, .24), (.42, -.02, .33), .055, .085), .06); d = cut(d, egg(x, (.37, -.32, .185), (.125, .150, .115)), .03); d = cut(d, egg(x, (.13, -1.06, .10), (.035, .05, .03)), .02)
        a = op * .55; y, z = p[..., 1] - .30, p[..., 2] + .10; q = np.stack([p[..., 0], y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)], -1); j = egg(q, (0, -.42, -.09), (.40, .92, .15)); up = np.maximum(d, -(p[..., 2] + .075 + .05 * np.cos(np.clip(p[..., 1] + .5, -1, 1) * 3))) if op else d; m = np.minimum(up, j) if op else cut(sm(up, j, .05), np.maximum(np.abs(p[..., 2] + .085 + .035 * np.cos((p[..., 1] + .4) * 4)) - .012, np.maximum(p[..., 1] - .28, .0 - np.abs(p[..., 1]) - 9)), .02); return sm(m, limb(p, (0, .75, .0), (0, 1.35, .0), .33, .35), .12)
    return f
def snake6(M, path, r, mat, hs=.78, fine=True,  look=None, op=0., eye=("#5a1c02", "#ffb02a"), tongue=0., up=(0, 0, 1)):   # path: points from the scalp to the neck of the snake
    C_ = cv([Vector(p) for p in path], 90); n = len(C_); K = 33 if fine else 21; X = None; R_ = []
    for i in range(n):
        v = i / (n - 1); d = (Vector(C_[min(n - 1, i + 1)]) - Vector(C_[max(0, i - 1)])).normalized(); X = Vector((0, 0, 1)).cross(d).normalized() if X is None else (X - d * X.dot(d)).normalized(); Y = d.cross(X); ra = r * (1.18 - .30 * v - .30 * max(0, v - .85) / .15 * .5) * (.8 + .2 * min(1, v * 8)); R_.append([tuple(Vector(C_[i]) + (X * math.sin(a) - Y * math.cos(a) * (.90 if math.cos(a) > 0 else 1.)) * ra) for a in np.linspace(0, TAU, K)])
    loft(R_, mat, "snake", M=M); e = Vector(C_[-1]); d = Vector(look).normalized() if look else (Vector(C_[-1]) - Vector(C_[-4])).normalized(); z = Vector(up); z = (z - d * z.dot(d)).normalized(); x = z.cross(-d).normalized() * 1; H_ = M @ Matrix.Translation(e + d * hs * .75) @ Matrix(((x.x, -d.x, z.x), (x.y, -d.y, z.y), (x.z, -d.z, z.z))).to_4x4() @ Matrix.Scale(hs, 4)
    P_, F = kept(f"snh4{round(op, 1), fine}", lambda: clay.skin(snakehead_f(op), (-.8, -1.35, -.95), (.8, 1.45, .6), 150 if fine else 84)); P_ = np.array(P_); o = mesh("snhead", P_, F=F, M=H_, mat=mat, uv=[(math.atan2(p[0], -p[2]) / TAU + .5 if abs(p[2]) + abs(p[0]) > 1e-6 else .5, p[1] * .085) for p in P_], smooth=True)
    for s in (-1, 1):
        q = N("sneye"); em = once(("sneye", eye), lambda: (lambda n_: (lambda P3: n_.end(n_("BsdfPrincipled", Base_Color=n_.mix(n_.math("LESS_THAN", n_.math("ABSOLUTE", n_.math("ADD", P3[1], .12)), n_.math("MULTIPLY", n_.math("SUBTRACT", .85, n_.math("ABSOLUTE", P3[2])), .20)), n_.mix(n_.rng(n_("VectorMath", {"operation": "LENGTH"}, i0=n_.obj()).outputs["Value"] if 0 else n_.math("ABSOLUTE", P3[2]), .1, .9), lin(eye[1]), lin(eye[0])), (.003, .003, .003, 1)), Roughness=.08, Coat_Weight=1., Emission_Color=lin(eye[1]), Emission_Strength=.12)))(n_.xyz(n_.obj())))(N("sneye"))); e = ball("sneye", (0, 0, 0), 1., em, 28); e.matrix_world = H_ @ Matrix.Translation((s * .335, -.32, .18)) @ Matrix.Diagonal((.125, .135, .120, 1))
    if tongue: L = [(0, -.95, -.09), (0, -1.25, -.10 + .05 * tongue), (0, -1.45, -.06)]; m = plain_("#8a1020", .3); tube([H_ @ Vector(p) for p in cv(L, 10)], .030 * hs * M.to_scale()[0], m, 8, "tongue", flat_=.5); [tube([H_ @ Vector(p) for p in ((0, -1.45, -.06), (s * .05, -1.58, -.02), (s * .13, -1.72, .06))], [.022 * hs * M.to_scale()[0]] * 3, m, 6, "tongue") for s in (-1, 1)]
    return H_
def blindfold6(b, mat, slip=0.):   # an old thin cloth round the head, with a loose knot. slip: 0 on the eyes .. 1 on the forehead
    M = b.hd; X, T = evald(b.P["body"]); q = tohead(X, M); near = (np.abs(q) < 8).all(1); bv = BVHTree.FromPolygons([tuple(map(float, p)) for p in q], [tuple(map(int, t)) for t in T[near[T].all(1)]]); R_ = []; A_ = np.linspace(0, TAU, 150); c = lambda z: Vector((0, 2.4, z))
    for i in range(15):
        v = i / 14 - .5; row = []
        for a in A_: back = max(0., -math.cos(a)); w = 1.30 * (1 - .62 * back ** 2); z = .08 + slip * 1.9 + v * w + .55 * back ** 1.5 + .05 * math.sin(a * 3); d = Vector((math.sin(a), -math.cos(a), 0)); h = bv.ray_cast(c(z) + d * 9, -d, 9)[0]; r = (h - c(z)).length if h is not None else 2.6; row.append(r)
        row = np.array(row); row = np.array([np.max(np.take(row, range(j - 6, j + 7), mode="wrap")) for j in range(150)]); row = np.convolve(np.concatenate([row[-9:], row, row[:9]]), np.ones(19) / 19, "valid"); hair = .16 + .34 * np.clip(-np.cos(A_ + 0) + .35, 0, 1); f = .035 * np.sin(v * 19 + A_ * 3 + 1.3 * np.sin(A_ * 4)) + .02 * np.sin(v * 37 - A_ * 5); R_.append([tuple(c(.08 + slip * 1.9 + v * 1.30 * (1 - .62 * max(0, -math.cos(a)) ** 2) + .55 * max(0, -math.cos(a)) ** 1.5 + .05 * math.sin(a * 3)) + Vector((math.sin(a), -math.cos(a), 0)) * (r + h_ + g)) for a, r, h_, g in zip(A_, row, hair, f)])
    loft(R_, mat, "blindfold", M=M, thick=.0012); k = Vector(R_[7][75]); e = ball("knot", (0, 0, 0), 1., mat, 20); e.matrix_world = M @ Matrix.Translation(k + Vector((0, .15, 0))) @ Matrix.Diagonal((.55, .34, .42, 1))
    for s in (-1, 1): L = cv([k, k + Vector((s * .8, .7, -.5)), k + Vector((s * 1.1, .8, -2.2)), k + Vector((s * (1.3 + .3 * math.sin(b.t * 2 + s)), 1.1, -4.2))], 26); loft([[tuple(Vector(p) + Vector((j * .16 + .06 * math.sin(i * .5 + j), .05 * math.sin(j * 2 + i * .4), 0))) for j in (-1.6, -.8, 0, .8, 1.6)] for i, p in enumerate(L)], mat, "tails", M=M, thick=.0012)

SNCOL = [("#12261b", "#33543a", "#8f9c74"), ("#0c2024", "#23504c", "#83a392"), ("#1c2310", "#5a5a26", "#a39a6c"), ("#0c1612", "#1f3a2a", "#6f8060"), ("#1a2016", "#474f2c", "#94906a"), ("#0a1a1c", "#1a3f42", "#7c9488")]
def snakes6(b, n=62, calm=0., angry=0., seed=7):   # a whole head of living snakes. Each one has its own way, its own time and its own look
    M = b.hd; t = b.t; rg = np.random.default_rng(seed); X, T = evald(b.P["body"]); q = tohead(X, M); near = (np.abs(q) < 8).all(1); bv = BVHTree.FromPolygons([tuple(map(float, p)) for p in q], [tuple(map(int, i)) for i in T[near[T].all(1)]]); c = Vector((0, 2.5, 1.1)); D_ = []; i = 0; ga = math.pi * (3 - math.sqrt(5))
    while len(D_) < n:
        z = 1 - (i + .5) / 74 * 1.42; a = i * ga; i += 1; d = Vector((math.sin(a) * math.sqrt(max(0, 1 - z * z)), -math.cos(a) * math.sqrt(max(0, 1 - z * z)), z))
        if i > 400: break
        if d.y < -.30 and d.z < .385: continue   # not on the face
        if d.z < -.38: continue
        D_.append(d)
    for i, d in enumerate(D_):
        h = bv.ray_cast(c + d * 9, -d, 9)[0]
        if h is None: continue
        rr = [rg.uniform() for _ in range(9)]; root = h - d * .30; out = Vector((d.x, d.y * .8, 0)); out = out.normalized() if out.length > .2 else Vector((math.copysign(1, rr[0] - .5), .3, 0)).normalized(); top = max(0., min(1., (d.z - .35) / .5)); L = 4.4 + 2.6 * rr[1] + (3.4 if top < .35 else 1.2 * (rr[0] > .5)); side = Vector((0, 0, 1)).cross(out).normalized(); P_ = [root]; m = 14; w = 1.1 + .9 * rr[2]; ph = TAU * rr[3]; amp = (.62 + .35 * rr[4]) * (1 - .5 * calm); p = root.copy(); g = (d * 1.2 + Vector((0, 0, .5 * top))).normalized()
        for j in range(1, m):
            v = j / (m - 1); fall = (1 - top * .55) * 2.7 * math.sin(min(1., v * 1.9) * 1.57) - 2.6 * max(0., v - .62) / .38 * (.35 + .8 * rr[0]); tgt = (out * (.72 + .5 * top) + Vector((0, 0, top * .9 * (1 - v) - fall))).normalized(); g = (g * .52 + tgt * .48).normalized(); p = p + g * (L / (m - 1)); k = min(1., v * 2.5); s1 = math.sin(v * 9.2 * (.8 + .3 * rr[5]) + ph + t * w); s2 = math.cos(v * 7.8 + ph * 1.7 + t * w * .8); y = p + (side * s1 + g.cross(side) * s2 * .75) * amp * k
            if y.y < 1.7: lim = 2.75 * min(1., max(0., (3.4 - y.z) / 1.4)) ** .6; sg_ = 1. if out.x >= 0 else -1.; y.x = sg_ * max(y.x * sg_, lim)   # her face stays free
            y.z = max(y.z, -7.6 + .6 * math.sin(ph + i)) if abs(y.x) < 5 else y.z
            e = bv.find_nearest(y); ds = (y - e[0]).dot(e[1]) if e[0] is not None else 9
            if ds < .50: y = y + e[1] * (.50 - ds)
            P_.append(y)
        fr = Vector((0, -1, 0)); lk = (out * .55 + fr * (.75 if d.y < .45 else .25) + Vector((.35 * math.sin(t * w * .7 + ph), 0, .22 * math.sin(t * w * .9 + ph * 2) - .10))).normalized(); r = .25 + .16 * rr[6] ** 1.5; op = angry * (.5 + .5 * math.sin(t * 2.2 + ph)) if angry else (.7 if rr[7] > .84 else 0.); snake6(M, P_, r, m_snake(*SNCOL[int(rr[8] * 5.99)]), r * 2.05, i % 1 == 0 and r > .30, tuple(lk), round(max(0., op) * 5) / 5, tongue=1. if math.sin(t * 2.3 + ph * 3) > .35 else 0.)

def scalpsnakes(b, n=30, seed=11):   # the lower layer: snakes that lie on her head like combed hair, so no bare skin is seen
    M = b.hd; t = b.t; rg = np.random.default_rng(seed); X, T = evald(b.P["body"]); q = tohead(X, M); near = (np.abs(q) < 8).all(1); bv = BVHTree.FromPolygons([tuple(map(float, p)) for p in q], [tuple(map(int, i)) for i in T[near[T].all(1)]]); c = Vector((0, 2.5, 1.0)); tilt = Matrix.Rotation(math.radians(-10), 3, "X")
    def at(th, az): d = tilt @ Vector((math.sin(th) * math.sin(az), -math.sin(th) * math.cos(az), math.cos(th))); h = bv.ray_cast(c + d * 9, -d, 9); return (h[0], h[1], d) if h[0] is not None else (c + d * 2.8, d, d)
    for i in range(n):
        az = TAU * (i + .5) / n + rg.uniform(-.06, .06); fr = math.cos(az); end = math.radians(66 if fr > .55 else 66 + (108 - 66) * min(1., (.55 - fr) / .9)); r = rg.uniform(.34, .42); ph = rg.uniform(0, TAU); th0 = math.radians(rg.uniform(2, 30) if i % 2 else rg.uniform(0, 8)); P_ = []; m = 13; up = .30 + (.16 if i % 2 else 0.)
        for j in range(m):
            v = j / (m - 1); th = th0 + (end - th0) * v; a = az + (.17 * math.sin(v * 9 + ph + .5 * math.sin(t * .8 + ph)) / max(.45, math.sin(th))) * min(1., v * 3); h, nn, d = at(th, a); P_.append(h + d * (up + .10 * math.sin(v * 8 + ph)))
        h, nn, d = at(end + .10, az); w = math.sin(t * 1.3 + ph); out = Vector((d.x, d.y, 0)).normalized(); P_.append(h + d * (up + .45) + Vector((.12 * w, 0, 0))); P_.append(h + d * (up + .95) + out * .35 + Vector((.22 * w, 0, .10 + .08 * math.sin(t * 1.1 + ph)))); lk = (out + Vector((.30 * w, 0, -.15 + .15 * math.sin(t + ph * 2)))).normalized(); snake6(M, P_, r, m_snake(*SNCOL[int(rg.uniform(0, 5.99))]), r * 2.0, False, tuple(lk), 0., tongue=1. if math.sin(t * 2.1 + ph * 5) > .5 else 0.)
