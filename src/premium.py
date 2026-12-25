# Film-style heroes: sculpted heads, real eyes and lids, cloth, wax, fur. All from code.
#   python src/premium.py  odd|wick|drizzle  happy|shock|sad  OUT.png  [WxH] [samples] [full|face]
import bpy, math, sys, time, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heroes as H
from heroes import V, lin, empty, lathe, light, camera, Euler
from mathutils.bvhtree import BVHTree
from mathutils import noise
R = .42; HZ = 1.215


# ---------- materials ----------
def material(name, col, rough=.5, sss=0, rad=(.10, .05, .03), coat=0, sheen=0, metal=0, bump=None, vary=0, emit=0):
    """bump = (kind, scale, strength); kinds: noise, knit, strands, cord"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; k = m.node_tree.links.new; b = n['Principled BSDF']; c = lin(col)
    def s(a, v): b.inputs[a].default_value = v
    s('Base Color', c); s('Roughness', rough); s('Subsurface Weight', sss); s('Subsurface Radius', rad); s('Subsurface Scale', 1.0); s('Coat Weight', coat); s('Coat Roughness', .08); s('Sheen Weight', sheen); s('Sheen Roughness', .4); s('Metallic', metal)
    if emit: s('Emission Color', c); s('Emission Strength', emit)
    tc = n.new('ShaderNodeTexCoord')
    if vary:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 5; k(tc.outputs['Object'], t.inputs['Vector']); x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs['A'].default_value = tuple(q * (1 - vary) for q in c[:3]) + (1,); x.inputs['B'].default_value = tuple(min(1, q * (1 + vary)) for q in c[:3]) + (1,); k(t.outputs[0], x.inputs['Factor']); k(x.outputs['Result'], b.inputs['Base Color'])
    if bump:
        kind, sc, st = bump; bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = st; bp.inputs['Distance'].default_value = .004
        if kind == 'noise': t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; t.inputs['Detail'].default_value = 4; k(tc.outputs['Object'], t.inputs['Vector']); out = t.outputs[0]
        else:
            t = n.new('ShaderNodeTexWave'); t.wave_type = 'BANDS'; t.bands_direction = {'knit': 'Z', 'cord': 'X', 'strands': 'X'}[kind]; t.inputs['Scale'].default_value = sc; t.inputs['Distortion'].default_value = {'knit': 1.2, 'cord': .3, 'strands': 2.5}[kind]; t.inputs['Detail Scale'].default_value = 3; k(tc.outputs['Object'], t.inputs['Vector']); out = t.outputs[1]
            if kind == 'knit':
                t2 = n.new('ShaderNodeTexWave'); t2.bands_direction = 'X'; t2.inputs['Scale'].default_value = sc * .8; t2.inputs['Distortion'].default_value = 1.2; k(tc.outputs['Object'], t2.inputs['Vector']); a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; k(out, a.inputs[0]); k(t2.outputs[1], a.inputs[1]); out = a.outputs[0]
        k(out, bp.inputs['Height']); k(bp.outputs[0], b.inputs['Normal'])
    return m


def blush(m, spots, col, amount=.55):
    """Soft colour on cheeks / nose, painted by distance from points (head space)."""
    t = m.node_tree; n, k = t.nodes, t.links.new; b = n['Principled BSDF']; tc = n.new('ShaderNodeTexCoord'); src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    for p, r in spots:
        d = n.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = p; k(tc.outputs['Object'], d.inputs[0]); mr = n.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'; mr.inputs['From Min'].default_value = r; mr.inputs['From Max'].default_value = r * .15; mr.inputs['To Max'].default_value = amount; k(d.outputs['Value'], mr.inputs['Value'])
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs['B'].default_value = lin(col); k(mr.outputs[0], x.inputs['Factor'])
        if src: k(src, x.inputs['A'])
        else: x.inputs['A'].default_value = b.inputs['Base Color'].default_value
        src = x.outputs['Result']
    k(src, b.inputs['Base Color'])


def eye_material(iris):
    m = bpy.data.materials.new('eye'); m.use_nodes = True; n = m.node_tree.nodes; k = m.node_tree.links.new; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .08; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02
    tc = n.new('ShaderNodeTexCoord'); nr = n.new('ShaderNodeVectorMath'); nr.operation = 'NORMALIZE'; k(tc.outputs['Object'], nr.inputs[0]); sp = n.new('ShaderNodeSeparateXYZ'); k(nr.outputs[0], sp.inputs[0]); ac = n.new('ShaderNodeMath'); ac.operation = 'ARCCOSINE'; mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = -1; k(sp.outputs['Y'], mu.inputs[0]); k(mu.outputs[0], ac.inputs[0])
    r = n.new('ShaderNodeValToRGB'); k(ac.outputs[0], r.inputs[0]); e = r.color_ramp.elements; c = lin(iris); dk = tuple(q * .16 for q in c[:3]) + (1,); lt = tuple(min(1, q * 1.7 + .03) for q in c[:3]) + (1,)
    e[0].position = 0; e[0].color = (.003, .003, .005, 1); e[1].position = 1; e[1].color = (.86, .83, .80, 1)
    for p, q in ((.340, (.003, .003, .005, 1)), (.362, c), (.50, lt), (.570, c), (.610, dk), (.632, (.90, .88, .86, 1))): e.new(p).color = q
    k(r.outputs[0], b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value = .0; return m


# ---------- shape tools ----------
def link(name, me, m=None, parent=None):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.parent = parent
    if m: me.materials.clear(); [me.materials.append(x) for x in (m if isinstance(m, list) else [m])]
    return o


def baked(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o


_ico = None
def blob(parts, m, parent=None, voxel=.010, smooth=8, name='blob', cut=(), fold=0):
    """Clay: many balls (centre, radius or radii, rotation) melted into one clean skin. cut = objects carved out."""
    global _ico
    if _ico is None:
        o = H.ball(H.mat('#ffffff'), seg=32); _ico = (np.array([v.co for v in o.data.vertices]), [list(f.vertices) for f in o.data.polygons]); bpy.data.objects.remove(o)
    vs = []; fs = []; b, F = _ico
    for p in parts:
        c, r = p[0], p[1]; r = (r, r, r) if isinstance(r, (int, float)) else r; q = b * np.array(r)
        if len(p) > 2: q = q @ np.array(Euler([math.radians(a) for a in p[2]]).to_matrix()).T
        n = sum(len(v) for v in vs); vs.append(q + np.array(c)); fs += [[i + n for i in f] for f in F]
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(vs).tolist(), [], fs); me.validate(); o = link(name, me)
    def rem(v): d = o.modifiers.new('r', 'REMESH'); d.mode = 'VOXEL'; d.voxel_size = v; d.use_smooth_shade = True
    def smo(i, f=.6): d = o.modifiers.new('s', 'SMOOTH'); d.iterations = i; d.factor = f
    rem(voxel); smo(smooth); baked(o)
    if cut:
        for c in cut: d = o.modifiers.new('b', 'BOOLEAN'); d.object = c; d.operation = 'DIFFERENCE'; d.solver = 'EXACT'
        rem(voxel * .62); smo(5, .5); baked(o)
        for c in cut: bpy.data.objects.remove(c)
    if fold:      # soft cloth folds
        for v in o.data.vertices: v.co += v.normal * fold * noise.noise(V((v.co.x * 9, v.co.y * 9, v.co.z * 16)))
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    o.parent = parent; return o


def chain(pts, rs, n=26):
    """Balls along a smooth curve: arms, fingers, drips."""
    P = [V(p) for p in pts]; out = []; rs = rs if isinstance(rs, (list, tuple)) else [rs] * len(P)
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; k = max(3, int(n / (len(P) - 1)))
        for j in range(k + (i == len(P) - 2)): t = j / k; out.append((tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)), rs[i] + (rs[i + 1] - rs[i]) * t))
    return out


def dirv(u, v): return V((math.sin(u) * math.cos(v), -math.cos(u) * math.cos(v), math.sin(v)))


class Skin:
    """Find the real head surface under a direction (u sideways, v up)."""
    def __init__(s, o): s.t = BVHTree.FromPolygons([v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])
    def at(s, u, v, off=0.0): d = dirv(u, v); h = s.t.ray_cast(d * 1.2, -d); return (h[0] if h[0] else d * R) + d * off


def prism(lo, hi, w, r0, r1, cu=0, n=36, k=8):
    """Solid mouth-shaped wedge between two distances from the head centre."""
    vs = []; fs = []; L = (n + 1) * (k + 1)
    for r in (r1, r0):
        for i in range(n + 1):
            x = -math.cos(math.pi * i / n); a, b = lo(x), hi(x); b = max(b, a + .012)
            for j in range(k + 1): vs.append(dirv(cu + x * w, a + (b - a) * j / k) * r)
    I = lambda s, i, j: s * L + i * (k + 1) + j
    for i in range(n):
        for j in range(k): fs += [[I(0, i, j), I(0, i + 1, j), I(0, i + 1, j + 1), I(0, i, j + 1)], [I(1, i, j + 1), I(1, i + 1, j + 1), I(1, i + 1, j), I(1, i, j)]]
        fs += [[I(1, i, 0), I(1, i + 1, 0), I(0, i + 1, 0), I(0, i, 0)], [I(0, i, k), I(0, i + 1, k), I(1, i + 1, k), I(1, i, k)]]
    for j in range(k): fs += [[I(0, 0, j), I(0, 0, j + 1), I(1, 0, j + 1), I(1, 0, j)], [I(1, n, j), I(1, n, j + 1), I(0, n, j + 1), I(0, n, j)]]
    me = bpy.data.meshes.new('prism'); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); [setattr(p, 'use_smooth', True) for p in me.polygons]; return link('prism', me)


def fur(o, skinf, n, length, col, m, parent, seed=1, droop=.25, keep=None, rad=.0016, comb=False, sweep=(.95, -.55, .10), lift=.42):
    """Short real hair on a mesh: n strands of 4 points."""
    rng = np.random.default_rng(seed); me = o.data; me.calc_loop_triangles(); T = np.array([t.vertices for t in me.loop_triangles]); P = np.array([v.co for v in me.vertices]); N = np.array([v.normal for v in me.vertices])
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); q = rng.choice(len(T), n, p=ar / ar.sum()); x = rng.random((n, 2)); f = x.sum(1) > 1; x[f] = 1 - x[f]; w = np.stack([1 - x.sum(1), x[:, 0], x[:, 1]], 1)
    p = (P[T[q]] * w[..., None]).sum(1); nn = (N[T[q]] * w[..., None]).sum(1); nn /= np.linalg.norm(nn, axis=1)[:, None]; L = np.full(n, length) * rng.uniform(.65, 1.15, n)
    if keep is not None: g = keep(p); L *= g; ok = g > .12; p, nn, L = p[ok], nn[ok], L[ok]
    n = len(p); d = nn + rng.normal(0, .22, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; pts = np.stack([p + d * (L * t)[:, None] + np.array([0, 0, -droop]) * (L * t * t)[:, None] for t in (-.05, .35, .7, 1)], 1)
    if comb:
        c = p[rng.choice(n, 170, replace=False)]; near = np.concatenate([((q[:, None] - c[None]) ** 2).sum(-1).argmin(1) for q in np.array_split(p, 40)]); cn = c / np.linalg.norm(c, axis=1)[:, None]; side = np.stack([np.full(len(c), sweep[0]), sweep[1] + .5 * (c[:, 1] > .1) * (sweep[1] < 0), np.full(len(c), sweep[2])], 1) + rng.normal(0, .30, (len(c), 3)); side -= cn * (side * cn).sum(1)[:, None]; cl = rng.uniform(.75, 1.2, len(c)); tip = c + (cn * lift + side * .85) * (length * cl)[:, None]
        t1 = p + nn * (L * .42)[:, None] + side[near] * (L * .18)[:, None]; end = p * .30 + (tip[near]) * .70 + (cn[near] * .0) + rng.normal(0, .005, (n, 3)) + side[near] * (L * .12)[:, None]; g = L[:, None] / length; end = p + (end - p) * np.clip(g, .2, 1); t2 = t1 * .45 + end * .55 + nn * (L * .20)[:, None]; pts = np.stack([p - nn * .004, t1, t2, end], 1)
    h = bpy.data.hair_curves.new('fur'); h.add_curves([4] * n); h.attributes['position'].data.foreach_set('vector', pts.reshape(-1).astype(np.float32)); r = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); r.data.foreach_set('value', np.tile(np.array([1, .9, .6, .12], np.float32) * rad, n)); h.materials.append(m)
    ob = bpy.data.objects.new('fur', h); bpy.context.collection.objects.link(ob); ob.parent = parent; return ob


# ---------- the face ----------
MOOD = dict(     # upper lid open, lower lid open (degrees), lid tilt, brow lift, brow tilt, look (x, z degrees), iris
    happy=dict(m='grin', up=66, lo=44, tilt=0, bl=.05, bt=-3, look=(-4, 2)), shock=dict(m='yell', up=88, lo=66, tilt=0, bl=.17, bt=10, look=(0, 0)), sad=dict(m='sad', up=30, lo=44, tilt=17, bl=.05, bt=24, look=(4, -14)), cool=dict(m='smirk', up=24, lo=38, tilt=-5, bl=-.01, bt=-9, look=(10, 3)))


def mouth_shape(kind):
    c = lambda x: math.sqrt(max(0, 1 - x * x))
    return dict(grin=(.46, lambda x: -.30 + .15 * x * x - .30 * c(x), lambda x: -.30 + .15 * x * x + .03 * c(x)), yell=(.27, lambda x: -.43 - .30 * c(x), lambda x: -.43 + .17 * c(x)))[kind]


def eyes(h, mood, em, skin, at=((-.155, .06, .130), (.155, .06, .130)), depth=.335):
    M = MOOD[mood]
    for s, (x, z, r) in zip((-1, 1), at):
        y = -math.sqrt(max(.01, depth ** 2 - x * x - z * z)); q = empty('eye', (x, y, z), (0, 0, x * 40), h); q.scale = (1, .96, 1.10)
        e = H.ball(em, q, r=r, seg=96, name='eyeball'); e.rotation_euler = Euler((math.radians(-M['look'][1]), 0, math.radians(M['look'][0] - x * 34)))
        if mood == 'shock': e.scale = (1.06,) * 3
        for up in (1, -1):
            a = M['up'] if up > 0 else M['lo']; l = H.ball(skin, q, r=r * (1.045 if up > 0 else 1.03), keep=lambda k: k.z * up > -.02, seg=96, name='lid')
            sm = l.modifiers.new('t', 'SOLIDIFY'); sm.thickness = .011; sm.offset = 1; bv = l.modifiers.new('b', 'BEVEL'); bv.width = .005; bv.segments = 4; bv.limit_method = 'ANGLE'; l.rotation_euler = Euler((math.radians(-a * up), math.radians(M['tilt'] * s * (1 if up > 0 else .3)), 0), 'XYZ')


def brows(h, sk, mood, m, us=(-.40, .40), v=.50, w=.20, r=.030):
    M = MOOD[mood]
    for s, u in zip((-1, 1), us):
        a = math.radians(M['bt']) * -s; ex = .07 if mood == 'cool' and s > 0 else 0
        blob(chain([sk.at(u + x * w * math.cos(a), v + M['bl'] + ex + x * w * math.sin(a) + .05 * (1 - x * x), .010) for x in (-1, -.5, 0, .5, 1)], [r * .45, r * .9, r * 1.05, r * .85, r * .35] if s > 0 else [r * .35, r * .85, r * 1.05, r * .9, r * .45], 40), m, h, .006, 4, 'brow')


def sculpt_head(h, mood, skin, extra=(), nose=(.046, .040, .040), ears=True, puff=1.0):
    k = MOOD[mood]['m']; up = .035 if k in ('grin', 'smirk') else -.01
    P = [((0, 0, 0), (R * 1.03, R * .98, R * .95))] + [((s * .205, -.225, -.135 + up), (.150 * puff, .135 * puff, .130 * puff)) for s in (-1, 1)] + [((0, -.21, -.24), (.17, .16, .13)), ((0, -.415, -.035), nose)]
    if ears: P += [((s * .428, .02, -.01), (.040, .070, .085), (0, 0, s * 18)) for s in (-1, 1)]
    P += list(extra); cut = []
    cut += [H.ball(H.mat('#ffffff'), None, (s * .155, -.35, .06), (.105, .09, .112), seg=48) for s in (-1, 1)]
    inner = material('mouth', '#6d1420', .5, .2)
    if k in ('grin', 'yell'):
        w, lo, hi = mouth_shape(k); cut.append(prism(lo, hi, w, .24, .60))
    else:
        f = dict(sad=lambda x: -.40 - .10 * x * x + .012 * math.sin(7 * x), smirk=lambda x: -.40 + .085 * (x + .35) ** 2)[k]; w = dict(sad=.24, smirk=.28)[k]
        c = H.tube([dirv(x * w, f(x)) * .432 for x in [-1 + i / 6 for i in range(13)]], [.006] + [.015] * 11 + [.006], H.mat('#ffffff')); baked_c = bpy.data.objects.new('groove', bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get()))); bpy.context.collection.objects.link(baked_c); bpy.data.objects.remove(c); cut.append(baked_c)
    bpy.context.view_layer.update(); hd = blob(P, skin, h, .0125, 9, 'head', cut); hd.data.materials.append(inner); sk = Skin(hd)
    if k in ('grin', 'yell'):
        for p in hd.data.polygons:
            c = p.center; v = math.asin(max(-1, min(1, c.z / c.length))); u = math.atan2(c.x, -c.y)
            if abs(u) < w and c.length < .378 and lo(u / w) - .08 < v < hi(u / w) + .08: p.material_index = 1
        th = .115 if k == 'grin' else .085
        t = prism(lambda x: max(lo(x), hi(x) - th * (1 - .25 * x * x)), lambda x: hi(x) + .05, w * .93, .318, .372 if k == 'grin' else .365); t.parent = h; t.data.materials.append(material('teeth', '#fff6e8', .18, .15, coat=.5)); b = t.modifiers.new('b', 'BEVEL'); b.width = .010; b.segments = 3; b.limit_method = 'ANGLE'
        vb = lo(0); q = dirv(0, vb + .05) * .315; blob([((x, q.y, q.z + .012 * (1 - abs(x) / .06)), (.062, .070, .036)) for x in (-.034, .034)], material('tongue', '#e8566a', .35, .3, coat=.3), h, .008, 6, 'tongue')
    else: H.tube([sk.at(x * w, f(x), .001) for x in [-1 + i / 6 for i in range(13)]], [.003] + [.0065] * 11 + [.003], material('lipline', '#5a1a22', .6), h, 'lipline', 6)
    return hd, sk


# ---------- body ----------
def hand(root, at, d, side, m, curl=0):
    d = V(d).normalized(); q = empty('hand', at, parent=root); yy = (V((0, 1, 0)) - d * d.y).normalized(); xx = yy.cross(d); q.rotation_euler = H.Matrix((xx, yy, d)).transposed().to_euler(); side = side if d.z > 0 else -side; P = [((0, 0, .050), (.056, .036, .060)), ((0, 0, .005), .030)]
    for i, (x, L) in enumerate(((-.036, .080), (0, .094), (.036, .078))): P += chain([(x, 0, .075), (x * 1.55, -.004 - curl * .01, .075 + L * .55), (x * 1.85, -.006 - curl * .03, .075 + L)], [.0205, .0205, .0190], 10)
    P += chain([(-side * .030, -.008, .028), (-side * .078, -.018, .060), (-side * .098, -.022, .092)], [.023, .0215, .0195], 10); return blob(P, m, q, .0062, 5, 'hand')


ARMS = dict(happy=(((-.36, -.12, .52), (-.35, -.45, -.8), (-.10, .05, .02)), ((.60, -.14, 1.10), (.25, -.10, 1), (.15, .02, -.14))), shock=(((-.58, -.20, 1.02), (-.35, -.15, 1), (-.13, .02, -.10)), ((.58, -.20, 1.02), (.35, -.15, 1), (.13, .02, -.10))), sad=(((-.25, -.08, .40), (0, -.12, -1), (-.06, .03, .03)), ((.25, -.08, .40), (0, -.12, -1), (.06, .03, .03))))
ARMS['cool'] = ARMS['happy']; LEGS = dict(happy=((-.12, -.01, -14), (.12, .0, 16)), shock=((-.18, 0, -20), (.18, 0, 20)), sad=((-.09, 0, 6), (.09, 0, -6)), cool=((-.12, 0, -14), (.12, 0, 16))); TILT = dict(happy=(0, 5, 5), shock=(-4, 0, 0), sad=(10, -5, 0), cool=(0, -4, 6))


def body(root, mood, top, skin, cuff, trouser, long=.86, bell=0):
    A = ARMS[mood]; P = [((0, 0, .60), (.185 + bell, .150 + bell * .7, .125)), ((0, 0, .70), (.168 + bell * .3, .138, .13)), ((0, .005, .82), (.128, .108, .085))]
    for s, (h, d, b) in zip((-1, 1), A):
        a = V((s * .115, 0, .845)); h = V(h); mid = (a + h) / 2 + V(b); e = h - V(d).normalized() * .012; c = chain([a, mid, e], [.058, .048, .044], 34); P += c[:int(len(c) * long)]
        x0, x1 = V(c[int(len(c) * long) - 2][0]), V(c[min(len(c) - 1, int(len(c) * long) + 1)][0]); blob(chain([x0, x1], [.0535, .0535], 5), cuff, root, .008, 3, 'cuff'); hand(root, h, d, s, skin)
        if long < .8: blob(chain([a, mid, e], [.034, .030, .028], 30), skin, root, .007, 4, 'arm')
    t = blob(P, top, root, .0095, 6, 'top', fold=.011)
    for s, (x, y, _) in zip((-1, 1), LEGS[mood]): blob(chain([(s * .075, 0, .56), (s * .10 + x * .1, -.012, .34), (x, y + .015, .10)], [.062, .046, .042], 26), trouser, root, .009, 5, 'leg', fold=.007)
    return t


def sneakers(root, mood, m, white, lace):
    for x, y, r in LEGS[mood]:
        q = empty('shoe', (x, y, 0), (0, 0, r), root); blob([((0, .015, .075), (.062, .070, .060)), ((0, -.060, .062), (.066, .085, .046)), ((0, -.110, .055), (.064, .060, .038)), ((0, .02, .115), (.055, .056, .03))], m, q, .008, 6, 'shoe')
        blob([((0, y1, .022), (.073 + dx, .055, .023)) for y1, dx in ((.045, -.005), (0, 0), (-.05, .002), (-.095, .002), (-.135, -.006))], white, q, .008, 5, 'sole'); blob([((0, -.140, .056), (.054, .042, .034))], white, q, .008, 4, 'toe')
        for i in range(3): H.tube([V((-.036, -.030 - i * .026, .112 - i * .009)), V((0, -.034 - i * .026, .121 - i * .010)), V((.036, -.030 - i * .026, .112 - i * .009))], .0065, lace, q, 'lace', 6)


def boots(root, mood, m, dark):
    for x, y, r in LEGS[mood]:
        q = empty('boot', (x, y, 0), (0, 0, r), root); blob([((0, .015, .08), (.066, .072, .070)), ((0, -.065, .066), (.074, .090, .056)), ((0, .015, .17), (.066, .068, .05)), ((0, .015, .22), (.070, .072, .03))], m, q, .008, 7, 'boot'); blob([((0, y1, .020), (.080, .055, .021)) for y1 in (.04, 0, -.05, -.10, -.125)], dark, q, .008, 5, 'sole'); o = H.tube([V((.069 * math.cos(a), .015 + .071 * math.sin(a), .247)) for a in [2 * math.pi * i / 20 for i in range(20)]], .013, m, q, 'rim', 4); o.data.splines[0].use_cyclic_u = True


def ring(root, z, rx, ry, t, m, name='ring', bump=0):
    n = 40; o = H.tube([V(((rx + bump * math.sin(i * 2.1)) * math.cos(2 * math.pi * i / n), (ry + bump * math.sin(i * 1.7)) * math.sin(2 * math.pi * i / n), z + bump * math.sin(i * 1.3))) for i in range(n)], t, m, root, name, 5); o.data.splines[0].use_cyclic_u = True; return o


# ---------- three heroes ----------
def odd(root, mood):
    skin = material('skin', '#f3b48c', .46, .28, (.10, .045, .025), bump=('noise', 90, .10)); blush(skin, [((-.25, -.31, -.10), .17), ((.25, -.31, -.10), .17), ((0, -.44, -.03), .085)], '#ee6a55', .55)
    knit, rib, red = material('hoodie', '#2f8f5b', .85, sheen=.5, bump=('noise', 160, .5), vary=.10), material('rib', '#257549', .9, sheen=.5, bump=('cord', 60, .9)), material('scarf', '#d92f3d', .9, sheen=.8, bump=('knit', 38, 1)); jean = material('jean', '#34507f', .85, bump=('noise', 200, .5), vary=.15); hair = material('hair', '#7a3a17', .38, .05, sheen=.2, vary=.25); cream = material('cream', '#fbf0dc', .5)
    body(root, mood, knit, skin, rib, jean); ring(root, .512, .160, .130, .021, rib); blob([((0, -.118, .60), (.098, .050, .058))], knit, root, .008, 5, 'pocket'); blob([((s * .02, .135, .86), (.10, .07, .075)) for s in (-3, 0, 3)], knit, root, .010, 8, 'hood', fold=.01); sneakers(root, mood, material('shoe', '#e8b93a', .6, bump=('noise', 150, .4)), cream, cream)
    for i, (z, r) in enumerate(((.862, .142), (.895, .130))): ring(root, z, r, r * .9, .034, red, 'scarf', .006)
    T = {'shock': .16, 'happy': .05}.get(mood, -.14); pts = [(.10, -.07, .86), (.20, .06, .86 + T * .3), (.33, .13, .84 + T), (.46, .14, .85 + T * 1.3)]; tail = blob([(p, (.018, .030, r * 1.15), (0, 0, 60)) for p, r in chain(pts, [.036, .044, .048, .050], 40)], red, root, .008, 5, 'tail')
    e = V(pts[-1]); [H.tube([e + V((0, 0, z)), e + V((.035, .004, z - .006)), e + V((.066, .002, z - .016))], [.008, .0075, .005], red, root, 'fringe', 6) for z in (-.040, -.02, 0, .02, .040)]
    h = empty('head', (0, 0, HZ), TILT[mood], root); hd, sk = sculpt_head(h, mood, skin, nose=(.060, .055, .052)); eyes(h, mood, eye_material('#3f8fc4'), skin, ((-.165, .075, .158), (.170, .050, .108)), .325); brows(h, sk, mood, hair, (-.43, .43), .56, .22, .034)
    dome = np.array([0, .035, .02])                               # real groomed hair, swept to one side in messy locks
    def scalp(p):
        L = np.linalg.norm(p, axis=1); v = np.arcsin(p[:, 2] / L); u = np.arctan2(p[:, 0], -p[:, 1]); line = np.where(np.abs(u) < 1.05, .84 - .10 * np.cos(u * 3), np.interp(np.abs(u), [1.05, 1.35, 1.9, 3.2], [.84, .30, -.10, -.45])); return np.clip((v - line) / .10, 0, 1)
    fur(hd, None, 62000, .165, '#6b3416', hair, h, seed=4, keep=scalp, rad=.0021, comb=True); cap = H.ball(material('cap', '#3d1c0b', .8), h, r=(R * 1.035, R * .99, R * .958), keep=lambda k: k.z > .80 + .10 * max(0, -k.y) or (k.y > .35 and k.z > -.25), seg=96, name='cap')


def wick(root, mood):
    wax = material('wax', '#ffc98c', .34, .7, (.22, .10, .045), coat=.25, bump=('noise', 12, .15)); blush(wax, [((-.25, -.31, -.10), .16), ((.25, -.31, -.10), .16)], '#ff7f5c', .5)
    b = wax.node_tree.nodes['Principled BSDF']; n = wax.node_tree.nodes; k = wax.node_tree.links.new; tc = n.new('ShaderNodeTexCoord'); d = n.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = (0, 0, .42); k(tc.outputs['Object'], d.inputs[0]); mr = n.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'; mr.inputs['From Min'].default_value = .50; mr.inputs['From Max'].default_value = .02
    lit = dict(shock=1.1, sad=.10).get(mood, .75); mr.inputs['To Max'].default_value = lit; k(d.outputs['Value'], mr.inputs['Value']); k(mr.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = lin('#ff9a3c' if mood != 'shock' else '#8fc4ff')      # the wax glows from inside
    skin2 = material('wax2', '#ffc98c', .36, .5, (.18, .08, .04), coat=.25); vest = material('vest', '#5b2f8f', .8, sheen=.7, bump=('cord', 34, .8)); shirt = material('shirt', '#f3e7d2', .8, sheen=.3, bump=('noise', 180, .4)); brass = material('brass', '#d9a441', .22, metal=1, bump=('noise', 20, .06)); dark = material('trouser', '#2c2f4a', .85, bump=('noise', 180, .4), vary=.1); leather = material('leather', '#6b3a22', .35, coat=.4, bump=('noise', 60, .3))
    body(root, mood, shirt, skin2, shirt, dark); blob([((0, .002, .60), (.196, .160, .115)), ((0, .002, .70), (.180, .150, .12)), ((0, .006, .80), (.142, .120, .07))], vest, root, .0095, 6, 'vest', [H.ball(H.mat('#ffffff'), None, (0, -.20, .86), (.075, .16, .13), (0, 0, 0))], fold=.006)
    for z, y in ((.70, -.158), (.64, -.166), (.58, -.163)): H.ball(brass, root, (0, y, z), (.016, .009, .016), seg=24)
    lathe([(.0, .885), (.10, .885), (.20, .888), (.275, .905), (.300, .935), (.308, .945), (.296, .944), (.268, .918), (.19, .902), (.0, .900)], brass, parent=root, sy=1, seg=96, name='dish'); o = H.tube([V((.335 + .055 * math.cos(a), .06, .925 + .055 * math.sin(a))) for a in [2 * math.pi * i / 16 for i in range(16)]], .0135, brass, root, 'handle', 6); o.data.splines[0].use_cyclic_u = True
    sneakers(root, mood, leather, material('sole', '#2b1a12', .6), brass)
    h = empty('head', (0, 0, HZ + .045), TILT[mood], root); drips = []
    for u, v, L, r in ((-.95, .95, .55, .036), (-.52, 1.0, .30, .030), (.02, 1.05, .28, .032), (.55, 1.0, .42, .034), (1.0, .95, .75, .038), (1.6, .9, .5, .036), (2.3, .9, .7, .038), (3.1, .9, .5, .036), (-1.6, .9, .8, .038), (-2.4, .9, .55, .036)): drips += chain([tuple(dirv(u, v) * R * .97), tuple(dirv(u, v - L * .5) * R * 1.0), tuple(dirv(u, v - L) * R * 1.005)], [r * .8, r * .85, r * 1.2], 18)
    pool = [((.21 * math.cos(a), .20 * math.sin(a), .345), (.075, .075, .045)) for a in [2 * math.pi * i / 14 for i in range(14)]]
    hd, sk = sculpt_head(h, mood, wax, drips + pool, nose=(.034, .030, .030), ears=False); eyes(h, mood, eye_material('#2f7f86'), wax, ((-.152, .03, .142), (.152, .03, .142))); brows(h, sk, mood, material('brow', '#7a3a1c', .5, bump=('strands', 40, .8)), v=.50, w=.15, r=.024)
    H.tube([V((0, 0, .36)), V((.004, 0, .42)), V((.012, 0, .455))], [.013, .012, .010], material('wick', '#1c1512', .9), h, 'wick', 8); K, w = dict(shock=(.52, .115), sad=(.12, .040)).get(mood, (.34, .100)); hot, edge = ('#dff1ff', '#3f8cff') if mood == 'shock' else ('#fff0b0', '#ff7a18')
    fm = bpy.data.materials.new('flame'); fm.use_nodes = True; n = fm.node_tree.nodes; k = fm.node_tree.links.new; n.clear(); out = n.new('ShaderNodeOutputMaterial'); em = n.new('ShaderNodeEmission'); lw = n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .42; r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = lin(hot); r.color_ramp.elements[1].color = lin(edge); r.color_ramp.elements[1].position = .62; tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); fr = n.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = .55; fr.inputs['From Max'].default_value = 1.0; k(lw.outputs['Facing'], r.inputs[0]); k(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = 2.4; k(lw.outputs['Facing'], fr.inputs[0]); k(fr.outputs[0], mx.inputs[0]); k(em.outputs[0], mx.inputs[1]); k(tr.outputs[0], mx.inputs[2]); k(mx.outputs[0], out.inputs[0])
    f = lathe([(.0, 0), (w * .70, K * .10), (w, K * .30), (w * .66, K * .60), (w * .22, K * .88), (.0, K)], fm, parent=h, sy=1, name='flame'); f.location = (.010, 0, .432)
    for v in f.data.vertices: v.co.x += .10 * (v.co.z / K) ** 2 * w * 2
    f.visible_shadow = False; p = light('POINT', (0, 0, 0), dict(shock=16, sad=1.2).get(mood, 11), edge if mood == 'shock' else '#ff9a45', .06); p.data.shadow_soft_size = .08; p.parent = h; p.location = (.01, -.02, .60 if mood != 'sad' else .50)


def drizzle(root, mood):
    col = '#35b8b0'; under = material('under', '#2a9d98', .8, .15); fz = material('fuzz', col, .55, sheen=.4, vary=.12); coat = material('coat', '#ff4420', .24, .05, coat=.8, bump=('noise', 14, .10)); trim = material('trim', '#fff0d8', .5); boot = material('boot', '#ffae00', .16, coat=1); dark = material('sole', '#3a2b20', .7); paw = material('paw', '#2fa9a3', .7, .15, sheen=.6, bump=('noise', 120, .6))
    t = body(root, mood, coat, paw, trim, under, bell=.030); ring(root, .512, .188, .152, .013, trim); blob([((s * .07, -.02, .885), (.085, .100, .040), (0, s * 14, 0)) for s in (-1, 1)], coat, root, .009, 6, 'collar'); [H.ball(boot, root, (0, y, z), (.020, .010, .020), seg=28) for z, y in ((.79, -.128), (.71, -.158), (.62, -.176))]; [blob([((s * .098, -.142, .60), (.046, .026, .010), (-10, 0, s * 25))], trim, root, .006, 3, 'flap') for s in (-1, 1)]; boots(root, mood, boot, dark)
    h = empty('head', (0, 0, HZ), TILT[mood], root); hd, sk = sculpt_head(h, mood, under, ears=False, nose=(.02, .02, .02)); E = ((-.155, .055, .138), (.155, .055, .138)); eyes(h, mood, eye_material('#8a4f22'), material('lid', '#2fa9a3', .6, .2), E); H.ball(material('nose', '#ff8f6b', .3, .4, coat=.6), h, (0, -.440, -.045), (.050, .036, .038), seg=48)
    MK = MOOD[mood]['m']; w, lo, hi = mouth_shape(MK) if MK in ('grin', 'yell') else (.26, lambda x: -.46, lambda x: -.36)
    def keep(p):                        # no hair over the eyes, inside the mouth or on the nose
        g = np.ones(len(p))
        for x, z, r in E: y = -math.sqrt(.335 ** 2 - x * x - z * z); g *= np.clip((np.linalg.norm((p - np.array([x, y, z])) / np.array([1, .96, 1.1]), axis=1) - r * 1.05) / .035, 0, 1)
        L = np.linalg.norm(p, axis=1); v = np.arcsin(p[:, 2] / L); u = np.arctan2(p[:, 0], -p[:, 1]); x = np.clip(u / w, -1, 1); a = np.array([lo(q) for q in x]); b = np.array([hi(q) for q in x]); d = np.maximum(np.maximum(a - v, v - b), (np.abs(u) - w)); g *= np.where(np.abs(u) < 1.2, np.clip((d - .004) / .07, 0, 1), 1); return g * np.where((L < .37) & (np.abs(u) < w), 0, 1)
    fur(hd, None, 80000, .046, col, fz, h, keep=keep); [blob(chain([(x * .2, 0, .37), (x * .6, -.01, .47), (x, -.02, .52)], [.030, .022, .003], 16), fz, h, .008, 4, 'tuft') for x in (-.09, 0, .10)]; brows(h, sk, mood, material('brow', '#14585c', .7, bump=('strands', 40, .8)), v=.52, w=.17, r=.028)
    c = {'shock': '#59607f', 'sad': '#8c99b5'}.get(mood, '#ffffff'); z = HZ + (.74 if mood != 'sad' else .64); cm = material('cloud', c, .9, .3, (.2, .2, .22), emit={'shock': .06, 'sad': .16}.get(mood, .42)); q = empty('cloud', (.02, 0, z), parent=root)
    cl = blob([((-.24, 0, .0), .095), ((-.12, -.02, .055), .135), ((.05, .01, .095), .165), ((.20, 0, .03), .120), ((.31, .01, -.015), .075), ((-.05, -.05, -.01), (.20, .11, .075)), ((.12, -.05, -.02), (.17, .11, .07)), ((0, .06, .02), .13)], cm, q, .011, 5, 'cloud', fold=.016); fur(cl, None, 26000, .034, c, cm, q, seed=3, droop=0, rad=.0013)
    if mood == 'shock':
        y = material('bolt', '#ffd92e', .3, emit=7); [blob(chain([(x, -.03, -.07), (x + .035, -.03, -.15), (x - .015, -.03, -.165), (x + .012, -.03, -.27)], [.020, .017, .015, .003], 36), y, q, .006, 1, 'bolt') for x in (-.15, .17)]
    elif mood == 'sad':
        wt = material('drop', '#6fc3ff', .03, coat=1); wt.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = .7
        for i in range(12): x = -.40 + i * .073; blob(chain([(x, -.36 if abs(x) < .36 else -.10, -.16 - (i * .37 % 1) * (.14 if abs(x) < .36 else .55)), (x, -.36 if abs(x) < .36 else -.10, -.205 - (i * .37 % 1) * (.14 if abs(x) < .36 else .55))], [.003, .013], 8), wt, q, .004, 2, 'drop')
    else:
        sun = material('sun', '#ffc02e', .4, .2, emit=1.1); H.ball(sun, q, (.24, .14, .16), .105, seg=64); [blob(chain([(.24 + .145 * math.cos(a), .14, .16 + .145 * math.sin(a)), (.24 + .195 * math.cos(a), .14, .16 + .195 * math.sin(a))], [.015, .011], 6), sun, q, .006, 2, 'ray') for a in [math.radians(-45 + i * 27) for i in range(8)]]


HERO = dict(odd=(odd, '#7fb6d6', '#ffe7c8'), wick=(wick, '#2c3a78', '#ffc890'), drizzle=(drizzle, '#f0a94a', '#fff0dc'))


def stage(col, warm, dark=False):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = lin(col); b.inputs[1].default_value = .14 if dark else .38
    m = material('back', col, .95); n = 24; P = [(-6, 0)] + [(2.2 + 3 * math.sin(math.pi / 2 * i / n), 3 - 3 * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)] + [(5.2, 12)]; H.mesh('cyc', [V((x, y, z)) for y, z in P for x in (-14, 14)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(P) - 1)], m); g = .62 if dark else 1
    light('AREA', (-2.1, -2.9, 2.9), 150 * g, warm, 1.3, (0, 0, 1.0)); light('AREA', (2.9, -2.6, 1.5), 34 * g, '#bcd4ff', 2.2, (0, 0, .9)); light('AREA', (1.9, 2.0, 2.6), 190 * (g + .25 * dark), '#fff2e0' if not dark else '#7f9cff', .9, (0, 0, 1.1)); light('AREA', (-2.2, 1.8, 1.9), 80 * (g + .3 * dark), '#d8e6ff' if not dark else '#9a7bff', .9, (0, 0, 1.0)); light('AREA', (0, 1.2, 4.6), 170 * g, warm, 2.0, (0, 3.6, 1.4))


if __name__ == '__main__':
    who, mood, out = sys.argv[1:4]; W, Hh = map(int, (sys.argv[4] if len(sys.argv) > 4 else '900x1200').split('x')); smp = int(sys.argv[5]) if len(sys.argv) > 5 else 48; view = sys.argv[6] if len(sys.argv) > 6 else 'full'
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    t = time.time(); s = bpy.context.scene; f, col, warm = HERO[who]; stage(col, warm, who == 'wick'); root = empty(who, (0, 0, 0), (0, 0, 14 if mood in ('happy', 'cool') else 0)); f(root, mood); tb = time.time() - t
    tall = dict(wick=.10, drizzle=.14).get(who, 0)
    if view == 'full': camera((-.25, -7.2, 1.25), (.03, 0, .90 + tall), 74 - tall * 90, 6.8)
    else: camera((-.2, -6, 1.35), (.0, 0, 1.24 + tall * .6), 108 - tall * 120, 5.6)
    s.camera.data.dof.aperture_fstop = 2.0
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, Hh, 100; r.image_settings.file_format = 'PNG'; r.filepath = out; r.engine = 'CYCLES'; s.cycles.samples = smp; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .25
    bpy.ops.render.render(write_still=True); print(who, mood, 'build', round(tb, 1), 'total', round(time.time() - t, 1), 's')
