# Stickman-family heroes: flat colours, thick ink outline, thin ink limbs, inside a lit 3D world. All from code.
#   python src/stick.py  quirk|odd|lidd  scene|sheet  OUT.png  [WxH] [samples]
import bpy, math, sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heroes as H
from heroes import V, R, SQ, lin, mat, ball, tube, lathe, empty, on, patch, star, light, camera, world, EXPR, POSE
INK = '#17131f'; HZ = 1.24; UP = .09          # head height; how much higher the hands are than in heroes.py


def flat(col, glow=.42):
    """Nearly flat colour: a little of it shines by itself, so shadows stay soft like a drawing."""
    m = mat(col, 1.0, emit=glow); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = 0; return m


def ink(): return mat(INK, .8)


def outline(objs, t=.013):
    """Thick ink line: a copy pushed outward and turned inside out, seen only from its inner side."""
    m = bpy.data.materials.get('outline')
    if not m:
        m = bpy.data.materials.new('outline'); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); k = m.node_tree.links.new
        o, x, e, tr, g = (n.new('ShaderNode' + q) for q in ('OutputMaterial', 'MixShader', 'Emission', 'BsdfTransparent', 'NewGeometry'))
        e.inputs[0].default_value = lin(INK); k(g.outputs['Backfacing'], x.inputs[0]); k(e.outputs[0], x.inputs[1]); k(tr.outputs[0], x.inputs[2]); k(x.outputs[0], o.inputs[0])
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    for o in objs:
        d = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); W = o.matrix_world; N = W.to_3x3().inverted().transposed()
        P = [W @ v.co + (N @ v.normal).normalized() * t for v in d.vertices]
        c = bpy.data.meshes.new('ink'); c.from_pydata([tuple(p) for p in P], [], [list(f.vertices)[::-1] for f in d.polygons]); c.materials.append(m)
        q = bpy.data.objects.new('ink', c); bpy.context.collection.objects.link(q)
        for a in ('visible_shadow', 'visible_diffuse', 'visible_glossy'): setattr(q, a, False)


def eye(h, u, v, w, t, e, skin, s):
    E = EXPR[e]; w *= E['eye']; t *= E['eye']; c = lambda x: math.sqrt(max(0, 1 - x * x))
    patch(lambda x: v - t * c(x), lambda x: v + t * c(x), w, .004, flat('#ffffff', .6), h, cu=u)
    p = .062 * (.72 if e == 'shock' else 1); lx, lz = E['look']; pu, pv = u + lx * (w - p), v + lz * (t - p)
    patch(lambda x: pv - p * 1.15 * c(x), lambda x: pv + p * 1.15 * c(x), p, .008, ink(), h, cu=pu)
    n = 32; o = tube([on(u + w * math.cos(2 * math.pi * i / n), v + t * math.sin(2 * math.pi * i / n), .006) for i in range(n)], .0100, ink(), h, 'ring', 2); o.data.splines[0].use_cyclic_u = True
    lid = {'calm': .36, 'happy': .0, 'think': .36, 'sad': .34}.get(e, 0)          # sleepy, unimpressed eyes are the default mood
    if lid:
        k = math.tan(math.radians({'sad': -20, 'think': 8}.get(e, 0))) * -s; f = lambda x: v + t * (1 - 2 * lid) - k * x * w
        patch(lambda x: min(v + t * c(x), max(v - t * c(x), f(x))), lambda x: v + t * c(x), w * .985, .012, skin, h, cu=u)
        a = [x / 10 for x in range(-10, 11) if abs(f(x / 10) - v) <= t * c(x / 10) + .012]
        if len(a) > 2: tube([on(u + x * w, f(x), .013) for x in a], .0100, ink(), h, 'lidline', 2)


def brow(h, u, v, e, s, w=.17, r=.019):
    E = EXPR[e]; a = math.radians(E['bt'] * 1.1) * -s; bv = v + .24 * E['eye'] + .05 + E['bl'] * .8 + (.09 if e == 'think' and s > 0 else 0)
    tube([on(u + x * w * math.cos(a), bv + x * w * math.sin(a) + .02 * (1 - x * x), .012) for x in (-1, -.5, 0, .5, 1)], [r * .6, r, r * 1.1, r, r * .6], ink(), h, 'brow', 6)


def bodyparts(root, pose, shoe, body, skin, sh=(.115, .845)):
    P = POSE[pose]; out = []
    for s, (h, d, b) in zip((-1, 1), P['arms']):
        a = V((sh[0] * s, 0, sh[1])); h = V(h) + V((0, -.02, UP)); tube([a, (a + h) / 2 + V(b), h], .021, ink(), root, 'arm', 16); old = set(bpy.data.objects); H.hand(h, d, skin, root, s); out += [o for o in bpy.data.objects if o not in old and o.type != 'EMPTY' and 'cap' not in o.name]
    for s, (x, y, l, turn) in zip((-1, 1), P['legs']):
        f = V((x, y, .08 + l)); a = V((.075 * s, 0, .56)); tube([a, (a + f) / 2 + V((.012 * s, -.015, 0)), f], .023, ink(), root, 'leg', 12)
        q = empty('foot', (x, y, l), (0, 0, turn), root); out.append(ball(shoe, q, (0, -.035, .016), (.070, .112, .070), keep=lambda k: k.z > -.02, name='shoe')); ball(ink(), q, (0, -.035, .016), (.082, .124, .016), name='sole')
    return out + body


def head(root, pose, skin):
    h = empty('head', (0, 0, HZ), POSE[pose]['head'], root); return h, ball(skin, h, r=SQ * R, seg=96, name='head')


def quirk(root, e, pose):
    skin = flat('#a9e6d3'); coat, trim = flat('#ffb81f'), flat('#fff1cf')
    b = [lathe([(.0, .50), (.17, .50), (.215, .512), (.205, .56), (.178, .68), (.140, .80), (.10, .87), (.0, .88)], [coat, trim], lambda z: 1 if z < .535 else 0, root)]
    for z, y in ((.79, -.128), (.70, -.150), (.61, -.170)): ball(ink(), root, (0, y, z), (.016, .010, .016), seg=16)
    h, hd = head(root, pose, skin); ol = bodyparts(root, pose, flat('#f0502c'), b, skin)
    for s in (-1, 1): eye(h, .255 * s, .06, .155, .205, e, skin, s); brow(h, .255 * s, .06, e, s)
    H.mouth(EXPR[e]['m'], h, ink(), {'yell': -.50, 'oh': -.46}.get(EXPR[e]['m'], -.40))
    k = {'shock': ([(0, .37), (0, .50), (0, .66), (0, .84), (0, .93)], [.024, .032, .046, .064, .054]), 'sad': ([(0, .37), (.01, .47), (.09, .555), (.215, .555), (.32, .465), (.352, .355), (.31, .29)], [.028, .032, .036, .040, .040, .036, .028])}.get(pose, ([(0, .37), (-.005, .49), (.045, .585), (.140, .670), (.158, .785), (.070, .870), (-.060, .865), (-.138, .775), (-.138, .715)], [.028, .032, .037, .042, .044, .044, .042, .038, .030]))
    tube([V((x, -.02 if pose != 'sad' else -.12 * min(1, i / 3), z)) for i, (x, z) in enumerate(k[0])], k[1], ink(), h, 'curl', 24)
    return ol + [hd]


def odd(root, e, pose):
    skin = flat('#ffc9a0'); hood, scarf = flat('#3f9b63'), flat('#e8344a')
    b = [lathe([(.0, .50), (.13, .50), (.185, .54), (.190, .64), (.165, .76), (.12, .86), (.0, .88)], hood, parent=root)]
    pk = ball(flat('#2f7f4e'), root, (0, -.135, .625), (.105, .040, .055), seg=32); b.append(pk)
    n = 24; sc = tube([V((.135 * math.cos(2 * math.pi * i / n), .12 * math.sin(2 * math.pi * i / n), .865)) for i in range(n)], .046, scarf, root, 'scarf', 3); sc.data.splines[0].use_cyclic_u = True
    up = {'shock': .30, 'hello': .12}.get(pose, -.16)
    tail = tube([V((.10, .05, .86)), V((.24, .12, .87 + up * .3)), V((.38, .14, .84 + up)), V((.52, .13, .86 + up * 1.2))], [.040, .046, .050, .040], scarf, root, 'tail', 12); b += [sc, tail]
    h, hd = head(root, pose, skin); ol = bodyparts(root, pose, flat('#fff1cf'), b, skin)
    eye(h, -.27, .08, .20, .255, e, skin, -1); eye(h, .30, .02, .105, .135, e, skin, 1)        # one big eye, one small eye
    E = EXPR[e]; y = .43 + E['bl'] * .5 + .03 * (E['eye'] - 1) * 10; t = math.radians(E['bt'])        # and one long eyebrow
    tube([on(-.03 + .43 * x, y - .10 * max(0, x) + (.07 if e == 'think' else 0) * x - abs(x) * math.sin(t) * .22 + .02 * math.sin(3 * x), .014) for x in (-1, -.6, -.2, .2, .6, 1)], [.012, .024, .026, .026, .024, .012], ink(), h, 'onebrow', 8)
    H.mouth(E['m'], h, ink(), {'yell': -.50, 'oh': -.46}.get(E['m'], -.40))
    for a in (-.10, 0, .10): tube([V((a * .4, 0, .39)), V((a * 1.3, 0, .50 - abs(a) * .5))], [.012, .007], ink(), h, 'hair', 2)
    return ol + [hd]


def lidd(root, e, pose):
    skin = flat('#c9b8ff'); vest, trim, gold = flat('#2d55b8'), flat('#fff1cf'), flat('#ffc53d'); lift = {'shock': .28, 'think': .04}.get(pose, 0); cut = .72
    b = [lathe([(.0, .50), (.12, .50), (.190, .555), (.195, .65), (.160, .77), (.11, .86), (.0, .88)], [vest, trim], lambda z: 1 if .60 < z < .645 else 0, root)]
    for s in (-1, 1): b.append(ball(gold, root, (.066 * s, -.115, .845), (.064, .028, .042), (0, 20 * s, 0), seg=28))
    h = empty('head', (0, 0, HZ), POSE[pose]['head'], root); jar = ball(skin, h, r=SQ * R, keep=lambda k: k.z < cut, seg=128, name='jar')
    ball(flat('#ffd061', 1.2), h, r=SQ * R * .97, keep=lambda k: k.z < cut - .02, seg=96, flip=True)
    rr = R * math.sqrt(1 - cut * cut); zc = cut * R * SQ.z
    l = empty('lid', (.2 * lift, 0, zc + .012 + lift), (0, 60 * lift, 0), h); top = ball(trim, l, (0, 0, 0), (rr * 1.12, rr * 1.10, .125), keep=lambda k: k.z > -.02, seg=96); un = ball(trim, l, r=(rr * 1.12, rr * 1.10, .016)); kn = ball(gold, l, (0, 0, .165), .050)
    ol = bodyparts(root, pose, gold, b, skin) + [jar, top, un, kn]
    if lift > .1:
        for i, (x, y, z, r, c) in enumerate(((-.19, -.03, .56, .050, '#ffc53d'), (-.05, -.10, .46, .040, '#5fd0ff'), (-.32, 0, .45, .030, '#ff8ad0'), (.12, -.10, .42, .036, '#8be36b'))): ol.append((star if i in (0, 2) else ball)(flat(c), h, (x, y, z), r))
    for s in (-1, 1): eye(h, .255 * s, -.02, .150, .190, e, skin, s); brow(h, .255 * s, -.02, e, s)
    H.mouth(EXPR[e]['m'], h, ink(), {'yell': -.55, 'oh': -.50}.get(EXPR[e]['m'], -.45))
    return ol


def box(c, s, m, rot=0):
    x, y, z = (V(s) / 2); vs = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    o = H.mesh('box', vs, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], m, smooth=False); o.location = c; o.rotation_euler = (0, 0, math.radians(rot)); return o


def rooftop():
    """Night roof with a moon that is much too close. Shows how flat heroes sit in a rich 3D world."""
    world('#34509f', .85); brick, tile, dark = mat('#b0563f', .9), mat('#6b6f8f', .9), mat('#4a4d70', .9)
    box((0, 1.2, -.5), (9, 6.4, 1), tile)
    for i in range(-6, 7): box((i * .7, 1.2, .001), (.022, 6.4, .006), dark)
    for j in range(-3, 7): box((0, j * .7 - .3, .001), (9, .022, .006), dark)
    box((0, 3.24, .37), (9, .26, .74), mat('#6e3426', .9))
    for j in range(4):
        for i in range(-7, 8): box((i * .52 + (.26 if j % 2 else 0), 3.2, .09 + j * .17), (.49, .30, .15), mat(('#b0563f', '#c0654b', '#a04c38')[(i * 7 + j * 3) % 3], .9))
    box((0, 3.2, .76), (9, .42, .09), mat('#d9c7b4', .8))
    box((-1.35, 2.4, .55), (.62, .62, 1.1), brick); box((-1.35, 2.4, 1.14), (.76, .76, .12), mat('#d9c7b4', .8)); tube([V((-1.35, 2.4, 1.2)), V((-1.35, 2.4, 1.5))], .12, mat('#c98a5a', .7), None, 'pot', 2)
    for i in range(26):       # the city
        x = ((i * .618) % 1 - .5) * 26; y = 14 + (i * .37 % 1) * 9; h = 2.2 + (i * .713 % 1) * 3.4; w = 1.5 + (i * .29 % 1); box((x, y, h / 2 - 3), (w, w, h + 3), mat(('#4a5aa8', '#5768ba', '#3d4c96')[i % 3], .9))
        for a in range(3):
            for c in range(6):
                if (i * 5 + a * 3 + c * 7) % 4: continue
                box((x + (a - 1) * w * .28, y - w / 2 - .02, h - 1.9 - c * .55), (.24, .04, .30), mat('#ffd27a', .5, emit=2.5))
    mc = V((-1.6, 34, 10.6)); mr = 5.6; ball(mat('#fff0c2', 1, emit=.95), None, mc, mr, seg=128, name='moon')       # the giant moon
    for a, b, r in ((-.35, .25, .20), (.30, .42, .13), (.12, -.10, .25), (-.50, -.25, .12), (.55, -.05, .10), (-.10, .62, .10), (-.12, -.48, .15), (.42, -.45, .13)):
        d = V((a, -math.sqrt(max(0, 1 - a * a - b * b)), b)); ball(mat('#f0d594', 1, emit=.8), None, mc + d * mr * .992, (r * mr, .10, r * mr), d.to_track_quat('-Y', 'Z').to_euler(), name='crater')
    for i in range(40): ball(mat('#ffffff', 1, emit=3), None, (((i * .618) % 1 - .5) * 44, 44, 6 + (i * .381 % 1) * 24), .05 + .05 * (i % 3), seg=8)
    light('SUN', (1.2, 6, 5), 1.6, '#ffe6b0', .15, (0, 0, 0)); light('AREA', (2.6, -3.6, 3.2), 150, '#ffe9c8', 1.8, (0, 0, 1)); light('AREA', (-3, -2.6, 2.0), 60, '#8fa8ff', 2.2, (0, 0, 1)); light('AREA', (0, 1.6, 3.4), 60, '#ffe2a0', 1.4, (-1, 3, .6))


HERO = dict(quirk=quirk, odd=odd, lidd=lidd)
def make(n, e, pose, loc=(0, 0, 0), turn=0):
    r = empty(n, loc, (0, 0, turn)); bpy.context.view_layer.update(); o = HERO[n](r, e, pose); bpy.context.view_layer.update(); outline(o); return r


if __name__ == '__main__':
    who, kind, out = sys.argv[1:4]; W, Hh = map(int, (sys.argv[4] if len(sys.argv) > 4 else '720x1280').split('x')); smp = int(sys.argv[5]) if len(sys.argv) > 5 else 16
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene
    if kind == 'scene': rooftop(); make(who, 'calm', 'hello', turn=8); camera((-.2, -5.9, 1.05), (.05, 0, 1.08), 49, 6.0)
    else:
        H.studio(dict(quirk='#ffb3a1', odd='#9fd4f2', lidd='#ffe09a')[who])
        for i, (e, p) in enumerate((('calm', 'calm'), ('think', 'think'), ('shock', 'shock'), ('sad', 'sad'))): make(who, e, p, ((i - 1.5) * 1.42, 0, 0), (i - 1.5) * -3)
        camera((0, -9.5, 1.3), (0, 0, 1.03), 69)
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, Hh, 100; r.image_settings.file_format = 'PNG'; r.filepath = out
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = .25 if kind == 'scene' else -.35
    r.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = smp
    t = time.time(); bpy.ops.render.render(write_still=True); print(who, kind, round(time.time() - t, 1), 's')
