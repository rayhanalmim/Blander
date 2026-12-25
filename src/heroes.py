# Three hero designs, built only from code (no downloaded models).
#   python src/heroes.py  quirk|lidd|orbo  scene|sheet  OUT.png  [WxH] [cycles|eevee] [samples]
# The hero faces -Y, stands on z = 0 and is about 1.55 units tall.
import bpy, math, sys, time
from mathutils import Vector as V, Matrix, Euler

R = .42                              # head radius
HEAD_Z = 1.13                        # head centre height
SQ = V((1.05, 1.0, .96))             # the ball is very slightly wide


# ---------- small helpers ----------
def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


_mats = {}
def mat(col, rough=.5, sss=.0, coat=.0, emit=0.0):
    k = (col, rough, sss, coat, emit)
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new(col); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; c = lin(col)
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = rough
    b.inputs['Subsurface Weight'].default_value = sss
    b.inputs['Subsurface Radius'].default_value = (.12, .06, .04)
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = .15
    if emit:
        b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    _mats[k] = m
    return m


def mesh(name, verts, faces, m, parent=None, smooth=True, fm=None):
    d = bpy.data.meshes.new(name); d.from_pydata([tuple(v) for v in verts], [], faces); d.validate(); d.update()
    for x in (m if isinstance(m, list) else [m]): d.materials.append(x)
    for i, p in enumerate(d.polygons):
        p.use_smooth = smooth
        if fm: p.material_index = fm[i]
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.parent = parent
    return o


def ball(m, parent=None, loc=(0, 0, 0), r=(1, 1, 1), rot=None, keep=None, seg=48, name='ball', flip=False):
    """An ellipsoid. keep(p) -> bool cuts it (p is a point on the unit ball)."""
    n = seg // 2; vs = []; fs = []
    for i in range(n + 1):
        a = math.pi * i / n
        for j in range(seg):
            b = 2 * math.pi * j / seg; vs.append(V((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))))
    for i in range(n):
        for j in range(seg):
            f = [i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg]
            if keep is None or all(keep(vs[k]) for k in f): fs.append(f[::-1] if flip else f)
    r = V((r, r, r)) if isinstance(r, (int, float)) else V(r)
    o = mesh(name, [V((v.x * r.x, v.y * r.y, v.z * r.z)) for v in vs], fs, m, parent)
    o.location = loc
    if rot is not None: o.rotation_euler = rot if isinstance(rot, Euler) else Euler([math.radians(a) for a in rot])
    return o


def tube(pts, rad, m, parent=None, name='tube', res=12):
    """A smooth tube through points. rad: one number or one per point."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 6; c.use_fill_caps = True; c.resolution_u = res
    s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1); s.radius_interpolation = 'CARDINAL'
    rs = rad if isinstance(rad, (list, tuple)) else [rad] * len(pts)
    for b, p, r in zip(s.bezier_points, pts, rs):
        b.co = p; b.radius = r; b.handle_left_type = b.handle_right_type = 'AUTO'
    c.materials.append(m)
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); o.parent = parent
    for p, r in ((pts[0], rs[0]), (pts[-1], rs[-1])): ball(m, parent, p, r, seg=20, name=name + '_cap')
    return o


def lathe(profile, mats, band=None, parent=None, seg=64, name='body', sy=.86):
    """Spin a (radius, z) outline round the up axis. The outline is smoothed first."""
    P = [V((a, b, 0)) for a, b in profile]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(8):
            t = k / 8; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-1]); vs = []; fs = []; fm = []
    for p in out:
        for j in range(seg):
            q = 2 * math.pi * j / seg; vs.append((max(p.x, .0005) * math.cos(q), max(p.x, .0005) * math.sin(q) * sy, p.y))
    for i in range(len(out) - 1):
        for j in range(seg):
            fs.append([i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j])
            fm.append(band((out[i].y + out[i + 1].y) / 2) if band else 0)
    return mesh(name, vs, fs, mats, parent, fm=fm)


# ---------- the face: everything is laid on the ball, u = sideways, v = up (radians) ----------
def on(u, v, off=0.0):
    d = V((math.sin(u) * math.cos(v), -math.cos(u) * math.cos(v), math.sin(v)))
    return V((d.x * SQ.x, d.y * SQ.y, d.z * SQ.z)) * R + d * off


def patch(lo, hi, w, off, m, head, cu=0, n=40, k=14):
    vs = []; fs = []
    for i in range(n + 1):
        x = -math.cos(math.pi * i / n)          # closer together at the corners
        a, b = lo(x), hi(x); b = max(a, b)
        for j in range(k + 1): vs.append(on(cu + x * w, a + (b - a) * j / k, off))
    for i in range(n):
        for j in range(k): fs.append([i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1])
    return mesh('patch', vs, fs, m, head)


def mouth(kind, head, line, cv=-.36):
    dark, teeth, tong = mat('#5a1428', .6), mat('#fff8ea', .3), mat('#f0707c', .45)
    if kind in ('smile', 'frown', 'wobble', 'smirk'):
        w = dict(smile=.30, frown=.20, wobble=.24, smirk=.22)[kind]; P = []
        for i in range(13):
            x = -1 + i / 6
            y = dict(smile=.13 * (x * x - 1) + .05, frown=-.09 * (x * x) + .04, wobble=.028 * math.sin(x * 8), smirk=.09 * (x + .3) ** 2 - .06)[kind]
            P.append(on(x * w, cv + y, .004))
        tube(P, [.008] + [.0125] * 11 + [.008], line, head, 'mouth', 4)
        return
    w, top, bot, th, tg = {
        'grin': (.38, lambda x: .075 * x * x + .01, lambda x: .085 - .37 * math.sqrt(max(0, 1 - x * x)) ** 1.15, .085, .15),
        'oh':   (.17, lambda x: .19 * math.sqrt(max(0, 1 - x * x)), lambda x: -.25 * math.sqrt(max(0, 1 - x * x)), 0, .13),
        'yell': (.34, lambda x: .17 * math.sqrt(max(0, 1 - x ** 4)), lambda x: -.26 * math.sqrt(max(0, 1 - x ** 4)) - .03 * math.cos(x * 6), .075, .14),
    }[kind]
    lo, hi = (lambda x: cv + min(bot(x), top(x))), (lambda x: cv + top(x))
    patch(lo, hi, w, .004, dark, head)
    if th: patch(lambda x: max(lo(x), hi(x) - th), hi, w * .97, .008, teeth, head)
    if tg: patch(lo, lambda x: max(lo(x), min(hi(x) - th * 1.05, lo(0) + tg * math.sqrt(max(0, 1 - (x / .72) ** 2)) if abs(x) < .72 else lo(x))), w * .97, .007, tong, head)
    n = 28; ring = [on(-math.cos(math.pi * i / n) * w, hi(-math.cos(math.pi * i / n)), .004) for i in range(n + 1)] + [on(math.cos(math.pi * i / n) * w, lo(math.cos(math.pi * i / n)), .004) for i in range(1, n)]
    c = tube(ring, .0085, line, head, 'lip', 2); c.data.splines[0].use_cyclic_u = True


EXPR = dict(   # mouth, eye size, pupil size, look (x, z), upper lid 0-1, lid tilt, brow lift, brow tilt, lower lid
    happy=dict(m='grin', eye=1.0, pup=1.05, look=(.05, .05), lid=.0, tilt=0, bl=.05, bt=-4, low=.12),
    calm=dict(m='smile', eye=1.0, pup=1.0, look=(.0, .05), lid=.10, tilt=0, bl=.0, bt=0, low=0),
    shock=dict(m='yell', eye=1.20, pup=.55, look=(0, 0), lid=0, tilt=0, bl=.13, bt=8, low=0),
    sad=dict(m='wobble', eye=1.02, pup=1.12, look=(.0, -.30), lid=.26, tilt=-16, bl=.03, bt=24, low=.05),
    think=dict(m='smirk', eye=1.0, pup=.95, look=(.45, .42), lid=.22, tilt=8, bl=.0, bt=-10, low=.0),
    wow=dict(m='oh', eye=1.15, pup=.95, look=(.0, .25), lid=0, tilt=0, bl=.12, bt=4, low=0))


def face(head, e, skin, line, browm, eyes=(.33, .13), er=(.118, .055, .150)):
    E = EXPR[e]; mouth(E['m'], head, line, dict(yell=-.50, oh=-.46).get(E['m'], -.38))
    white, black = mat('#fffdf6', .18, coat=.6), mat('#17121f', .12, coat=1.0)
    for s in (-1, 1):
        u, v = eyes[0] * s, eyes[1]; p = on(u, v, -.012)
        q = empty('eye', p, parent=head); q.rotation_euler = Euler((-v * .8, 0, u * .75))
        r = V(er) * E['eye']; ball(white, q, r=r, name='white')
        lx, lz = E['look']; pr = .068 * E['pup']
        px, pz = lx * (r.x - pr * .8), lz * (r.z - pr * .8)
        py = -r.y * math.sqrt(max(.05, 1 - (px / r.x) ** 2 - (pz / r.z) ** 2))
        n = V((px / r.x ** 2, py / r.y ** 2, pz / r.z ** 2)).normalized(); rot = n.to_track_quat('-Y', 'Z').to_euler()
        ball(black, q, V((px, py, pz)) + n * -.004, (pr, .014, pr * 1.12), rot, name='pupil')
        g = V((px, py, pz)) + n * .009; ball(mat('#ffffff', .2, emit=1.2), q, g + V((-.024, 0, .030)) * E['pup'], (.019 * E['pup'], .005, .019 * E['pup']), rot, seg=20)
        ball(mat('#ffffff', .2, emit=.8), q, g + V((.022, 0, -.026)) * E['pup'], (.009 * E['pup'],.004, .009 * E['pup']), rot, seg=16)
        for amt, sg in ((E['lid'], 1), (E['low'], -1)):
            if amt > 0:
                cut = 1 - 2 * amt; a = -math.radians(E['tilt']) * s * sg; ca, sa = math.cos(a), math.sin(a)
                ball(skin, q, r=r * 1.07 + V((0, .010, 0)), keep=lambda k: sg * (k.z * ca + k.x * sa) > cut, seg=96, name='lid')
        bv = v + er[2] * E['eye'] / R + .13 + E['bl']; a = math.radians(E['bt']) * -s
        extra = .07 if (e == 'think' and s > 0) else 0
        tube([on(u + x * .20 * math.cos(a), bv + extra + x * .20 * math.sin(a) + .035 * (1 - x * x), .018) for x in (-1, -.5, 0, .5, 1)], [.010, .019, .022, .019, .010], browm, head, 'brow', 6)


# ---------- body parts ----------
def hand(at, d, m, parent, side, spread=1.0, thumb=1):
    """Mitten hand with three fingers and a thumb. d = where the fingers point."""
    d = V(d).normalized(); q = empty('hand', at, parent=parent)
    q.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    ball(m, q, (0, 0, .035), (.052, .034, .056), seg=24)
    for i in (-1, 0, 1):
        x = i * .030; t = V((x * (1 + .9 * spread), 0, .125 + (.012 if i == 0 else 0)))
        tube([V((x, 0, .055)), t], .0185, m, q, 'finger', 2)
    tube([V((-side * thumb * .030, -.006, .02)), V((-side * thumb * .082, -.016, .066))], .0185, m, q, 'thumb', 2)


def limbs(root, skin, arms, legs, shoe, sole, shoulder=(.155, .735), hip=.085, ar=.0235, lr=.029, sock=None):
    for s, (h, d, bend) in zip((-1, 1), arms):
        a = V((shoulder[0] * s, 0, shoulder[1])); h = V(h); mid = (a + h) / 2 + V(bend)
        tube([a, mid, h], ar, skin, root, 'arm', 16); hand(h, d, skin, root, s)
    for s, (x, y, lift, turn) in zip((-1, 1), legs):
        f = V((x, y, .085 + lift)); a = V((hip * s, 0, .44)); tube([a, (a + f) / 2 + V((.012 * s, -.012, 0)), f + V((0, .015, .02))], lr, skin, root, 'leg', 12)
        if sock: tube([f + V((0, .012, .04)), f + V((0, .012, .085))], lr * 1.5, sock, root, 'sock', 2)
        q = empty('foot', (x, y, lift), (0, 0, turn), root)
        ball(shoe, q, (0, -.035, .024), (.076, .118, .078), keep=lambda k: k.z > -.02, name='shoe')
        ball(sole, q, (0, -.035, .022), (.084, .127, .022), name='sole')


def sleeves(root, arms, m, cuff=None, x=.155, z=.735, end=.92, r=(.050, .045, .046)):
    for s, (h, d, b) in zip((-1, 1), arms):
        a = V((x * s, 0, z)); k = (a + V(h)) / 2 + V(b); e = a.lerp(k, end); tube([a, a.lerp(k, .5) + V((0, 0, .012)), e], list(r), m, root, 'sleeve', 8)
        if cuff: tube([a.lerp(k, end - .05), e + (k - a).normalized() * .012], r[2] * 1.14, cuff, root, 'cuff', 2)


# Arm = (hand place, finger direction, elbow push). Leg = (x, y, lift, turn).
POSE = dict(
    hello=dict(arms=(((-.40, -.10, .50), (-.5, -.35, -.9), (-.07, .06, .0)), ((.62, -.10, 1.10), (.32, -.05, 1), (.13, 0, -.12))), legs=((-.125, 0, 0, -16), (.125, 0, 0, 16)), head=(0, 6, 4)),
    calm=dict(arms=(((-.33, -.05, .42), (-.15, -.15, -1), (-.07, .03, .02)), ((.33, -.05, .42), (.15, -.15, -1), (.07, .03, .02))), legs=((-.115, 0, 0, -14), (.115, 0, 0, 14)), head=(0, 0, 0)),
    shock=dict(arms=(((-.61, -.16, .98), (-.45, -.1, 1), (-.10, 0, -.10)), ((.61, -.16, .98), (.45, -.1, 1), (.10, 0, -.10))), legs=((-.19, 0, 0, -22), (.19, 0, 0, 22)), head=(-4, 0, 0)),
    sad=dict(arms=(((-.24, -.10, .38), (.05, -.1, -1), (-.05, .02, .03)), ((.24, -.10, .38), (-.05, -.1, -1), (.05, .02, .03))), legs=((-.085, 0, 0, 10), (.085, 0, 0, -10)), head=(11, -5, 0)),
    think=dict(arms=(((-.27, -.20, .52), (.9, -.3, .1), (-.13, .02, -.04)), ((.40, -.40, .72), (-.40, -.05, .8), (.13, .03, -.14))), legs=((-.115, 0, 0, -14), (.115, 0, 0, 14)), head=(-3, -7, 8)))


# ---------- hero 1: QUIRK. The curl of hair and the round head together make a "?" ----------
def quirk(root, e, pose, hair):
    skin, line = mat('#4fc9bd', .48, .12, .15), mat('#17615f', .5); ink = mat('#3a2470', .38, coat=.4)
    coat, trim, boot, sole = mat('#ffb320', .42, coat=.3), mat('#fff0cf', .5), mat('#f2542d', .32, coat=.6), mat('#fff0cf', .6)
    P = POSE[pose]
    lathe([(.0, .335), (.20, .335), (.268, .345), (.262, .385), (.235, .50), (.195, .64), (.165, .735), (.12, .785), (.0, .80)], [coat, trim], lambda z: 1 if z < .372 else 0, root)
    c = lathe([(.10, .735), (.185, .735), (.205, .765), (.175, .795), (.10, .80)], coat, parent=root, name='collar')
    for z, y in ((.66, -.163), (.545, -.190), (.43, -.212)): ball(trim, root, (0, y, z), (.024, .012, .024), (-14, 0, 0), seg=24, name='button')
    limbs(root, skin, P['arms'], P['legs'], boot, sole, sock=boot); sleeves(root, P['arms'], coat, trim)
    for x in (-1, 1): ball(mat('#ef9d10', .45, coat=.3), root, (.125 * x, -.178, .475), (.052, .016, .040), (-12, 0, 24 * x), seg=32, name='pocket')
    h = empty('head', (0, 0, HEAD_Z), P['head'], root); ball(skin, h, r=SQ * R, seg=96, name='head'); face(h, e, skin, line, ink)
    k = {'?': ([(0, .37), (-.005, .50), (.045, .595), (.150, .690), (.170, .815), (.075, .910), (-.065, .905), (-.150, .810), (-.150, .745)], [.036, .040, .048, .056, .060, .060, .058, .054, .044]),
         '!': ([(0, .37), (0, .50), (0, .66), (0, .84), (0, .95)], [.030, .038, .055, .074, .062]),
         'droop': ([(0, .37), (.01, .47), (.09, .555), (.215, .555), (.320, .465), (.352, .355), (.310, .290)], [.036, .042, .050, .056, .056, .052, .040])}[hair]
    tube([V((x, -.02 if hair != 'droop' else -.12 * min(1, i / 3), z)) for i, (x, z) in enumerate(k[0])], k[1], ink, h, 'curl', 24)
    ball(ink, h, (0, 0, .385), (.085, .080, .035), seg=32, name='curl_root')


# ---------- hero 2: LIDD. A pottery jar head. The lid jumps when an idea is too big ----------
def lidd(root, e, pose, lift):
    skin, line = mat('#ea5540', .25, 0, .7), mat('#8a2b22', .5); cream, navy = mat('#ffe6bd', .3, coat=.6), mat('#27407f', .6); gold = mat('#ffc53d', .35, coat=.5)
    P = POSE[pose]
    lathe([(.0, .33), (.13, .335), (.215, .38), (.245, .48), (.225, .60), (.175, .71), (.12, .775), (.0, .79)], [navy, cream], lambda z: 1 if .455 < z < .505 else 0, root)
    limbs(root, skin, P['arms'], P['legs'], cream, navy, shoulder=(.165, .70))
    for s in (-1, 1): ball(gold, root, (.075 * s, -.180, .755), (.075, .032, .050), (0, 20 * s, 0), seg=28, name='bow')
    ball(gold, root, (0, -.205, .755), (.028, .026, .032), seg=20)
    h = empty('head', (0, 0, HEAD_Z), P['head'], root); cut = .74
    ball(skin, h, r=SQ * R, keep=lambda k: k.z < cut, seg=128, name='jar'); ball(mat('#ffd061', .6, emit=2.2 if lift > .05 else 0), h, r=SQ * R * .95, keep=lambda k: k.z < cut, seg=96, name='inside', flip=True)
    rr = math.sqrt(1 - cut * cut); zc = cut * R * SQ.z
    def ring(par, z, rad, t, m):
        n = 40; o = tube([V((rad * SQ.x * math.cos(2 * math.pi * i / n), rad * math.sin(2 * math.pi * i / n), z)) for i in range(n)], t, m, par, 'ring', 3); o.data.splines[0].use_cyclic_u = True
    ring(h, zc, R * rr * .985, .022, cream)
    l = empty('lid', (.07 * lift * 3, 0, zc + .036 + lift), (0, 62 * lift, 0), h)
    ball(skin, l, (0, 0, -.004), (R * rr * 1.10 * SQ.x, R * rr * 1.10, .120), keep=lambda k: k.z > -.02, seg=96, name='lid'); ball(cream, l, r=(R * rr * 1.10 * SQ.x, R * rr * 1.10, .012), name='lid_under')
    ring(l, 0, R * rr * 1.10, .017, cream); tube([(0, 0, .10), (0, 0, .15)], .026, cream, l, 'neck', 2); ball(gold, l, (0, 0, .180), .052, name='knob')
    if lift > .05:      # what jumps out: ideas (stars, dots)
        for i, (x, y, z, r, c) in enumerate(((-.19, -.03, .56, .046, '#ffc53d'), (-.05, -.10, .47, .040, '#5fd0ff'), (-.32, 0, .45, .026, '#ffffff'), (.12, -.10, .42, .036, '#8be36b'), (-.12, -.05, .68, .026, '#ff8ad0'), (-.30, -.02, .66, .020, '#ffc53d'))):
            (star if i in (0, 2) else ball)(mat(c, .4, emit=.5), h, (x, y, z), r)
    face(h, e, skin, line, line, eyes=(.33, .02), er=(.112, .055, .130)); [ball(mat('#ff9d80', .5), h, on(.72 * s, -.22, -.006), (.050, .012, .034), Euler((.2, 0, .72 * s)), seg=24) for s in (-1, 1)]


def star(m, parent, loc, r, rot=(0, 0, 0)):
    vs = [(0, -.45 * r, 0), (0, .45 * r, 0)]; n = 10
    for i in range(n): a = math.pi / 2 + 2 * math.pi * i / n; q = r * (1.45 if i % 2 == 0 else .68); vs.append((q * math.cos(a), 0, q * math.sin(a)))
    fs = [[0, 2 + i, 2 + (i + 1) % n] for i in range(n)] + [[1, 2 + (i + 1) % n, 2 + i] for i in range(n)]
    o = mesh('star', vs, fs, m, parent, smooth=False); o.location = loc
    return o


# ---------- hero 3: ORBO. A tiny moon always circles the head. It is also the friend who reacts ----------
def orbo(root, e, pose, moon):
    skin, line = mat('#8f7bea', .5, .12, .1), mat('#3d2c8c', .5); spot = mat('#7762d6', .6)
    knit, knit2, shoe, sole = mat('#ff8a5c', .8), mat('#fff0d6', .8), mat('#2fb6a8', .4, coat=.3), mat('#fff0d6', .6)
    P = POSE[pose]
    lathe([(.0, .345), (.15, .345), (.205, .365), (.215, .45), (.205, .58), (.180, .70), (.135, .775), (.0, .79)], [knit, knit2], lambda z: 1 if (.43 < z < .49 or .56 < z < .62 or .69 < z < .74) else 0, root)
    lathe([(.10, .74), (.165, .74), (.178, .775), (.155, .81), (.09, .81)], knit, parent=root, name='collar')
    limbs(root, skin, P['arms'], P['legs'], shoe, sole, sock=knit2)
    sleeves(root, P['arms'], knit)
    h = empty('head', (0, 0, HEAD_Z), P['head'], root); ball(skin, h, r=SQ * R, seg=96, name='head'); face(h, e, skin, line, line)
    for u, v, r in ((-.62, .74, .050), (-.25, .98, .034), (.72, -.30, .034), (.86, -.12, .020)):     # craters like freckles
        p = on(u, v, -.010); ball(spot, h, p, (r * 1.25, r * .28 + .006, r * 1.25), p.to_track_quat('-Y', 'Z').to_euler(), seg=32, name='crater')
    a, rad, z, mood, tr = moon; mm = mat('#ffd23f', .55, emit=.12); dk = mat('#4a3a14', .4)
    def at(q): return V((rad * math.sin(q), -rad * .80 * math.cos(q), HEAD_Z + z + .16 * math.sin(q)))
    m0 = at(a); q = empty('moon', m0, parent=root); q.rotation_euler = Euler((0, 0, math.sin(a) * .35)); mr = .125; ball(mm, q, r=mr, name='moon')
    for x, zz, r in ((.055, .055, .020), (-.062, -.030, .014), (.01, .080, .012)): d = V((x, -math.sqrt(max(0, mr ** 2 - x * x - zz * zz)), zz)); ball(mat('#ecc455', .7), q, d * .97, (r, .006, r), d.to_track_quat('-Y', 'Z').to_euler(), seg=20)
    for s in (-1, 1): d = V((.040 * s, -.1175, .014)); ball(dk, q, d, (.0155, .007, .023 if mood != 'sleepy' else .004), seg=16)
    M = dict(smile=[(-.034, -.028), (0, -.046), (.034, -.028)], sad=[(-.028, -.050), (0, -.034), (.028, -.050)], sleepy=[(-.016, -.030), (0, -.032), (.016, -.030)])
    if mood == 'oh': ball(dk, q, (0, -.116, -.044), (.018, .007, .023), seg=16)
    else: tube([V((x, -math.sqrt(mr ** 2 - x * x - zz * zz) - .001, zz)) for x, zz in M[mood]], .0060, dk, q, 'mm', 6)
    if tr: tube([at(a - .20 - tr * i / 12) for i in range(13)], [.045 * (1 - i / 12.5) for i in range(13)], mat('#ffe48a', .5, emit=.5), root, 'trail', 6)


HERO = dict(
    quirk=(quirk, dict(hello='?', shock='!', sad='droop', think='?', calm='?')),
    lidd=(lidd, dict(hello=.0, shock=.30, sad=.0, think=.045, calm=0)),
    orbo=(orbo, dict(hello=(-1.0, .60, .44, 'smile', 1.1), shock=(-.95, .66, .40, 'oh', 4.4), sad=(.95, .56, -1.14, 'sad', 0), think=(-1.0, .66, .36, 'smile', .9), calm=(-1.0, .58, .44, 'smile', .9))))


def make(name, e, pose, loc=(0, 0, 0), turn=0):
    r = empty(name, loc, (0, 0, turn)); f, ex = HERO[name]; f(r, e, pose, ex[pose]); return r


# ---------- light, camera, places ----------
def light(kind, loc, power, col, size, at=(0, 0, .9)):
    d = bpy.data.lights.new(kind, kind); d.energy = power; d.color = lin(col)[:3]
    if kind == 'AREA': d.size = size; d.shape = 'DISK'
    if kind == 'SUN': d.angle = size
    o = bpy.data.objects.new(kind, d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def camera(loc, at, lens, dof=None):
    d = bpy.data.cameras.new('cam'); d.lens = lens; d.sensor_fit = 'VERTICAL'; d.sensor_height = 24
    o = bpy.data.objects.new('cam', d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o
    if dof: d.dof.use_dof = True; d.dof.focus_distance = dof; d.dof.aperture_fstop = 1.0


def world(col, s):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    b = w.node_tree.nodes['Background']; b.inputs[0].default_value = lin(col); b.inputs[1].default_value = s


def meadow():
    """The same simple hill for all three heroes, so only the hero is different."""
    world('#5fb8f2', .95); g = mat('#79c457', .9)
    ball(g, None, (0, 0, -30), 30, seg=256, name='hill'); ball(mat('#5fae58', .9), None, (-9, 22, -8), (13, 9, 11), name='hill2'); ball(mat('#6fbb70', .9), None, (9, 28, -9), (14, 9, 11.4), name='hill3')
    for x, y, h, r, c in ((-1.9, 5.5, .75, .50, '#2f9150'), (1.55, 7.0, .85, .58, '#48a544'), (-2.0, 11, .9, .75, '#48a544'), (2.9, 12, 1.0, .8, '#2f9150'), (.3, 14, .7, .6, '#3a9a4c')):
        tube([V((x, y, -.4)), V((x + .04, y, h))], .10, mat('#8b5a3a', .8), None, 'trunk', 4); ball(mat(c, .85), None, (x, y, h + r * .55), (r, r, r * 1.05), name='tree')
    for x, y, z, s in ((-3.6, 20, 9.2, 1.1), (3.4, 24, 11.6, 1.3), (1.6, 20, 6.4, .7)):
        for dx, dz, r in ((-1.1, 0, .7), (0, .28, 1.0), (1.05, .02, .75), (.45, -.12, .8)): ball(mat('#ffffff', 1, emit=.25), None, (x + dx * s, y, z + dz * s), (r * s, r * s * .7, r * s * .72), name='cloud')
    for i in range(90):      # small flowers and grass
        x = ((i * .618) % 1 - .5) * 3.6; y = -1.5 + ((i * .381 + .13) % 1) * 5.0
        if abs(x) < .42 and abs(y) < .5: continue
        z = math.sqrt(max(0, 900 - x * x - y * y)) - 30
        if i % 4 == 0: tube([V((x, y, z - .01)), V((x, y, z + .07))], .007, mat('#4b9a3f', .8), None, 'stem', 2); ball(mat(('#ffffff', '#ffd23e', '#ff8fb0')[i // 4 % 3], .7), None, (x, y, z + .08), (.030, .030, .018), seg=16)
        else: [tube([V((x + d * .012, y, z - .01)), V((x + d * .035, y, z + .06 + .02 * (d == 0)))], [.009, .003], mat('#5fae45', .9), None, 'grass', 2) for d in (-1, 0, 1)]
    light('SUN', (3, -4, 6), 3.6, '#fff0d2', .10, (0, 0, 0)); light('AREA', (-2.4, -3.6, 1.9), 120, '#fff3e2', 2.4); light('AREA', (-1.2, 2.4, 2.6), 90, '#fff2d8', 1.0, (0, 0, 1.1))


def studio(col):
    world(col, .75); m = mat(col, .95); n = 24; P = [(-6, 0)] + [(3 + 3 * math.sin(math.pi / 2 * i / n), 3 - 3 * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)] + [(6, 12)]
    mesh('cyc', [V((x, y, z)) for y, z in P for x in (-14, 14)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(P) - 1)], m)
    light('AREA', (3.2, -4.6, 4.6), 330, '#fff1da', 2.2); light('AREA', (-4.2, -3.6, 2.6), 110, '#d6e6ff', 3.2); light('AREA', (0, 2.6, 4.2), 190, '#ffffff', 2.6, (0, 0, 1.0))


if __name__ == '__main__':
    who, kind, out = sys.argv[1:4]; W, H = map(int, (sys.argv[4] if len(sys.argv) > 4 else '720x1280').split('x'))
    eng = sys.argv[5] if len(sys.argv) > 5 else 'eevee'; smp = int(sys.argv[6]) if len(sys.argv) > 6 else 32
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene
    if kind == 'scene': meadow(); make(who, 'happy', 'hello', turn=10); camera((-.25, -5.6, 1.02), (.04, 0, .98), 50, 5.6)
    else:
        studio(dict(quirk='#ffd9cf', lidd='#bfe6e0', orbo='#ffe6a8')[who])
        for i, (e, p) in enumerate((('calm', 'calm'), ('think', 'think'), ('shock', 'shock'), ('sad', 'sad'))): make(who, e, p, ((i - 1.5) * 1.42, 0, 0), (i - 1.5) * -3)
        camera((0, -9.5, 1.25), (0, 0, .97), 71)
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.image_settings.file_format = 'PNG'; r.filepath = out
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = -.05 if kind == 'scene' else -.35
    if eng == 'cycles': r.engine = 'CYCLES'; s.cycles.samples = smp; s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    else: r.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = smp; s.eevee.use_raytracing = True
    t = time.time(); bpy.ops.render.render(write_still=True); print(who, kind, eng, round(time.time() - t, 1), 's')
