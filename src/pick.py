# Six heroes to choose from, in stickman style.  python src/pick.py  all|1..6  OUT.png  [WxH] [samples]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stick as K
from stick import *


def base(root, e, pose, skin, top, shoe, trim=None, ev=.06, brows=True, eyes=(-1, 1)):
    """Shared stick body: bean shirt, head, eyes, brows, mouth."""
    b = [lathe([(.0, .50), (.13, .50), (.188, .545), (.192, .645), (.162, .765), (.115, .86), (.0, .88)], [top, trim or top], lambda z: 1 if trim and (.575 < z < .615 or .665 < z < .705) else 0, root)]
    h, hd = head(root, pose, skin); ol = bodyparts(root, pose, shoe, b, skin) + [hd]
    for s in eyes: eye(h, .255 * s, ev, .155, .205, e, skin, s)
    if brows: [brow(h, .255 * s, ev, e, s) for s in (-1, 1)]
    m = EXPR[e]['m']; H.mouth(m, h, ink(), {'yell': -.50, 'oh': -.46}.get(m, -.40)); return h, ol


def lidd2(root, e, pose):
    old = K.flat; swap = {'#c9b8ff': '#ff9a62', '#2d55b8': '#1f8f8a', '#ffc53d': '#e8344a'}
    K.flat = lambda c, g=.42: old(swap.get(c, c), g)
    try: return K.lidd(root, e, pose)
    finally: K.flat = old


def wick(root, e, pose):        # a candle: the flame shows the mood
    h, ol = base(root, e, pose, flat('#ffe3b8'), flat('#7a3fb0'), flat('#7a3fb0'), flat('#ffe3b8'))
    wax = flat('#ff6f6a'); ol.append(ball(wax, h, r=SQ * R * 1.035, keep=lambda k: k.z > .80, seg=128, name='wax'))
    for u, v0, v1 in ((-.62, .86, .52), (.10, .92, .66), (.70, .86, .40)): ol.append(tube([on(u, v0, .012), on(u, (v0 + v1) / 2, .016), on(u, v1, .014)], [.030, .032, .040], wax, h, 'drip', 6))
    tube([V((0, 0, .39)), V((.006, 0, .47))], .014, ink(), h, 'wick', 2)
    k, w, out, inn = dict(shock=(.46, .118, '#4fb4ff', '#d8f3ff'), sad=(.10, .040, '#ff9b2e', '#ffe27a')).get(pose, (.27, .100, '#ff8a1f', '#ffe05a'))
    f = lambda s, z0: [(.0, z0), (w * .75 * s, z0 + k * .10 * s), (w * s, z0 + k * .30 * s), (w * .62 * s, z0 + k * .62 * s), (w * .18 * s, z0 + k * .90 * s), (.0, z0 + k * s)]
    ol.append(lathe(f(1, .455), flat(out, 1.1), parent=h, name='flame')); q = lathe(f(.62, .465), flat(inn, 1.6), parent=h, name='flame_in'); q.location.y = -w * .62
    if pose == 'sad':
        for i in range(3): ol.append(ball(flat('#b9bcc8'), h, (.03 + .045 * i, 0, .63 + .085 * i), .024 + .013 * i, seg=24))
    return ol


def button(root, e, pose):      # a rag doll with one button eye
    skin = flat('#e2b77e'); h, ol = base(root, e, pose, skin, flat('#d9483b'), flat('#3a5a9c'), flat('#ffe9c9'), brows=False, eyes=(-1,)); u, v = .27, .06
    q = empty('btn', on(u, v, .010), parent=h); q.rotation_euler = on(u, v).to_track_quat('-Y', 'Z').to_euler(); g = 1.18 if e == 'shock' else 1
    ol.append(ball(flat('#2fa8c9'), q, r=(.078 * g, .020, .078 * g), seg=48))
    for x in (-1, 1):
        for z in (-1, 1): ball(ink(), q, (x * .021, -.019, z * .021), (.0105, .006, .0105), seg=16)
    a = V((-.021, -.024, -.021)); tube([a, -a + V((0, -.048, 0))], .005, flat('#ffe9c9'), q, 'x', 2); tube([V((.021, -.024, -.021)), V((-.021, -.024, .021))], .005, flat('#ffe9c9'), q, 'x', 2)
    brow(h, -.255, v, e, -1)
    patch(lambda x: .60, lambda x: .84, .17, .004, flat('#6fae5c'), h, cu=.42)
    P = [on(.42 + .17 * x, .72 + .12 * z, .008) for x, z in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))]
    for i in range(8): tube([P[i], P[(i + 1) % 8]], .0075, ink(), h, 'seam', 3)
    for i in range(5): u0 = -.60 + i * .115; w0 = .80 - i * .012; tube([on(u0, w0 - .05, .005), on(u0 + .015, w0 + .05, .005)], .0075, ink(), h, 'st', 2)
    tube([on(-.66 + .14 * i, .80 - .014 * i, .004) for i in range(5)], .0075, ink(), h, 'cut', 4)
    for x in (-.09, -.03, .03, .09): tube([V((x, 0, .39)), V((x * 1.9, -.01, .47 if pose != 'sad' else .42)), V((x * 3.0, -.02, .50 if pose != 'sad' else .37))], [.020, .018, .012], flat('#8a3b24'), h, 'yarn', 6)
    return ol


def drizzle(root, e, pose):     # a small private cloud: sun, storm or rain
    h, ol = base(root, e, pose, flat('#8fd3ff'), flat('#ef4a3c'), flat('#ffd23f'), None)
    c = {'shock': '#6f7596', 'sad': '#9aa6bf'}.get(pose, '#ffffff'); z = HZ + (.80 if pose != 'sad' else .66); cl = flat(c, .55); B = ((-.20, 0, .105), (-.06, .07, .145), (.11, .055, .130), (.235, -.005, .095), (.02, -.035, .115))
    outline([ball(cl, root, (x, -.02, z + dz), (r, r * .8, r), seg=40, name='cloud') for x, dz, r in B]); [ball(cl, root, (x, -.14, z + dz), (r * .985, .03, r * .985), seg=40) for x, dz, r in B]      # front copies hide the inner lines
    if pose == 'shock':
        for x0, s in ((-.17, 1), (.19, -1)):
            pts = [(0, -.09), (.055, -.09), (.030, -.175), (.070, -.175), (-.020, -.32), (.002, -.215), (-.035, -.215)]; n = 7; vs = [(x0 + s * a, y, z + b) for y in (-.13, -.10) for a, b in pts]
            ol.append(H.mesh('bolt', vs, [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], flat('#ffd92e', 1.2), root, smooth=False))
    elif pose == 'sad':
        for i in range(9): x = -.36 + i * .09; zz = z - .17 - (i * .37 % 1) * (.16 if abs(x) < .3 else .55); y = -.32 if abs(x) < .33 else -.16; tube([V((x, y, zz)), V((x - .012, y, zz - .075))], [.007, .015], flat('#2f7fe0', .8), root, 'rain', 2)
    else:
        sx, sz = .27, z + .15; ol.append(ball(flat('#ffc928', 1.0), root, (sx, .16, sz), .115, seg=48))
        for i in range(9): a = math.radians(-50 + i * 25); tube([V((sx + .155 * math.cos(a), .16, sz + .155 * math.sin(a))), V((sx + .20 * math.cos(a), .16, sz + .20 * math.sin(a)))], .013, flat('#ffc928', 1.0), root, 'ray', 2)
    return ol


def nestor(root, e, pose):      # messy nest hair with a tiny bird living in it
    h, ol = base(root, e, pose, flat('#a8d86e'), flat('#f58a2c'), flat('#6b4a2f'), None); br, bl = flat('#a9743f'), flat('#7d5229'); W = 9
    for i in range(3 * W):
        a = 2 * math.pi * i / W * 1.31; k = i % 3; r = .235 - .012 * k; zz = .335 + .050 * k; o = tube([V((r * math.cos(a + t), r * math.sin(a + t) * .95, zz + .024 * math.sin(3 * t + i))) for t in (-.55, -.2, .2, .55)] + [V(((r + .07) * math.cos(a + .8), (r + .07) * math.sin(a + .8), zz + .05 * math.sin(i * 2.1)))], [.024, .032, .032, .026, .010], (br, bl)[i % 2], h, 'twig', 5); ol.append(o)
    up = {'shock': .30, 'sad': -.045}.get(pose, 0); q = empty('bird', (.03, -.06, .50 + up), (0, 0, 10), h); rd = flat('#ffd84a')
    ol += [ball(rd, q, r=(.092, .088, .092), seg=48), H.lathe([(.0, 0), (.024, .0), (.012, .030), (.0, .052)], flat('#ff7a2c'), parent=q, seg=24, sy=1)]; ol[-1].location = (0, -.082, .0); ol[-1].rotation_euler = (math.radians(100 if pose != 'sad' else 125), 0, 0)
    for s in (-1, 1):
        ball(flat('#ffffff', .7), q, (.036 * s, -.078, .030), (.023, .010, .026 if pose != 'sad' else .013), seg=20); ball(ink(), q, (.036 * s, -.088, .030), (.010, .005, .012 if pose != 'sad' else .009), seg=14)
        ol.append(ball(rd, q, (.098 * s, 0, .035 if pose == 'shock' else -.015), (.058, .026, .032), (0, (-48 if pose == 'shock' else 55) * s, 0), seg=28))
    for t in (-.4, 0, .4): tube([V((0, 0, .085)), V((t * .09, 0, .125))], [.011, .006], rd, q, 'tuft', 2)
    return ol


ALL = [('ODD', K.odd, '#9fd4f2'), ('LIDD', lidd2, '#a9e3d2'), ('WICK', wick, '#8fb7ff'), ('BUTTON', button, '#bfe0a8'), ('DRIZZLE', drizzle, '#ffd58a'), ('NESTOR', nestor, '#f7b7c8')]


def put(f, e, pose, x, turn=0):
    r = empty('hero', (x, 0, 0), (0, 0, turn)); bpy.context.view_layer.update(); o = f(r, e, pose); bpy.context.view_layer.update(); outline(o)


if __name__ == '__main__':
    who, out = sys.argv[1:3]; W, Hh = map(int, (sys.argv[3] if len(sys.argv) > 3 else '1200x675').split('x')); smp = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene
    if who == 'all':
        H.studio('#bcd6ea'); [put(f, 'calm', 'calm', (i - 2.5) * 1.16, (i - 2.5) * -2) for i, (_, f, _) in enumerate(ALL)]; camera((0, -11, 1.35), (0, 0, 1.12), 66)
    else:
        n, f, bg = ALL[int(who) - 1]; H.studio(bg); [put(f, e, e, (i - 1) * 1.55, (i - 1) * -3) for i, e in enumerate(('calm', 'shock', 'sad'))]; camera((0, -9.5, 1.35), (0, 0, 1.13), 76)
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, Hh, 100; r.image_settings.file_format = 'PNG'; r.filepath = out
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = -.35; r.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = smp
    t = time.time(); bpy.ops.render.render(write_still=True); print(who, round(time.time() - t, 1), 's')
