"""The city at the end of the desert road: streets, shops, flats, towers, a building site, a park, an arena, a big wheel, houses at the edge.
Everything is made here from simple bodies. No real city and no real building is copied. Windows go out when the dark passes (desert.FRONT)."""
import math, numpy as np
from desert import *
from desert import FRONT, LAMP, gz, road
PX, PY, Y0, SW = 50., 48., 616., 6.5   # size of a block, first street, half width of a street
def gate(n):   # 1 where there is still electric light
    v = n("Value"); v.outputs[0].default_value = -1e4; FRONT.append(v); k = n("Value"); k.outputs[0].default_value = 1.; LAMP.append(k); return n.math("MULTIPLY", n.math("GREATER_THAN", n.xyz(n.pos())[1], v.outputs[0]), k.outputs[0])
def shaded(n, col, k=.36):   # the walls are darker where the great shadow has passed
    v = n("Value"); v.outputs[0].default_value = -1e4; FRONT.append(v); return n.mix(n.math("LESS_THAN", n.xyz(n.pos())[1], v.outputs[0]), col, n.scale(col, k))
def noise1(n, v, k=1.): return n("TexWhiteNoise", {"noise_dimensions": "3D"}, Vector=n.scale(v, k)).outputs[0]
def skin_(name, wall, pw=3.2, ph=3.6, fw=.36, fh=.32, gl="#18242f", dark=.55, k=1.5, shop=True, metal=0., R=0.):   # a wall with windows. pw, ph: one window; fw, fh: half of the glass; dark: part of the windows without light; R: a round house
    def f():
        n = N("w" + name); p = n.obj(); x, y, z = n.xyz(p); a_ = n.math("ADD", x, y) if not R else n.math("MULTIPLY", n.math("ARCTAN2", y, x), R); u = n.math("DIVIDE", a_, pw); v = n.math("DIVIDE", z, ph); home = n("ObjectInfo").outputs["Location"]
        cell = n("VectorMath", {"operation": "ADD"}, i0=n("CombineXYZ", X=n.math("FLOOR", u), Y=n.math("FLOOR", v), Z=len(name) + .5).outputs[0], i1=home).outputs[0]; r = noise1(n, cell); r2 = noise1(n, cell, 1.7); hs = noise1(n, home, .37)
        half = lambda q, w: n.rng(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", q), .5)), w + .02, w - .02); side = n.rng(n.math("ABSOLUTE", n.xyz(n("NewGeometry").outputs["Normal"])[2]), .5, .4); ins = n.math("MULTIPLY", n.math("MULTIPLY", half(u, fw), half(v, fh)), side); g = gate(n)
        lit = n.math("MULTIPLY", n.math("GREATER_THAN", r, dark), ins); warm = n.mix(r2, (1., .50, .17, 1), (1., .84, .58, 1)); st = n.math("MULTIPLY", lit, n.rng(r2, 0, 1, .35, 1.))
        dirt = n("TexNoise", Vector=n.scale(p, (.35, .35, .06)), Scale=1., Detail=7., Roughness=.65).outputs[0]; col = n("HueSaturation", Hue=n.rng(hs, 0, 1, .47, .53, False), Saturation=n.rng(hs, 0, 1, .7, 1.25), Value=n.rng(noise1(n, home, .73), 0, 1, .65, 1.12), Color=lin(wall)).outputs[0]
        col = n.mix(n.rng(dirt, .40, .75, 0, .5), col, n.scale(col, .45)); pane = n.mix(n.math("MULTIPLY", n.math("GREATER_THAN", r2, .62), .55), lin(gl), lin("#8d8576")); col = n.mix(ins, col, pane); ro = n.rng(ins, 0., 1., .75, .10)
        if shop:   # the street floor: wide windows, each shop has its own colour
            low = n.math("MULTIPLY", n.math("MULTIPLY", n.rng(z, 4.0, 3.9), n.rng(z, .5, .6)), side); us = n.math("DIVIDE", a_, 6.5); cs = n("VectorMath", {"operation": "ADD"}, i0=n("CombineXYZ", X=n.math("FLOOR", us)).outputs[0], i1=home).outputs[0]; win = n.math("MULTIPLY", low, half(us, .45)); hue = n("CombineColor", {"mode": "HSV"}, i0=noise1(n, cs, 3.1), i1=n.rng(noise1(n, cs, 1.3), 0, 1, .15, .75), i2=1.).outputs[0]
            col = n.mix(low, col, lin("#2b2622")); col = n.mix(win, col, lin("#1b2026")); warm = n.mix(low, warm, hue); st = n.mix(low, st, n.math("MULTIPLY", win, 1.5))
        col = shaded(n, col); return n.end(n("BsdfPrincipled", Base_Color=col, Roughness=ro, Metallic=n.math("MULTIPLY", n.math("SUBTRACT", 1., ins), metal), Coat_Weight=n.math("MULTIPLY", ins, .6), Emission_Color=warm, Emission_Strength=n.math("MULTIPLY", n.math("MULTIPLY", st, g), k)))
    return once("skin_" + name, f)
def lamp_(name, col, k):   # a light that goes out with the city
    return once("lamp_" + name, lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin(col), Roughness=.5, Emission_Color=lin(col), Emission_Strength=n.math("MULTIPLY", gate(n), k))))(N("lamp_" + name)))
def flat_(name, col, r=.8, metal=0.): return once("flat_" + name, lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=shaded(n, n.mix(n.rng(n("TexNoise", Vector=n.scale(n.obj(), .5), Scale=1., Detail=6.).outputs[0], .35, .7, 0, .6), lin(col), n.scale(n("CombineXYZ", X=lin(col)[0], Y=lin(col)[1], Z=lin(col)[2]).outputs[0], .5))), Roughness=r, Metallic=metal)))(N("flat_" + name)))
class Kit:   # many boxes in one mesh for each material
    def __init__(s): s.q = {}
    def box(s, m, a, b, rz=0.):
        a, b = np.minimum(a, b), np.maximum(a, b); P = np.array([(x, y, z) for z in (a[2], b[2]) for x, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))]); c, w = math.cos(rz), math.sin(rz); P[:, 0], P[:, 1] = P[:, 0] * c - P[:, 1] * w, P[:, 0] * w + P[:, 1] * c; s.q.setdefault(m.name, (m, []))[1].append(P)
    def done(s):
        for k, (m, L) in s.q.items(): P = np.concatenate(L); F = np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); mesh("kit", P, F=(F[None] + 8 * np.arange(len(L))[:, None, None]).reshape(-1, 4), mat=m, smooth=False)
def steel(): return flat_("steel", "#7d848a", .45, .7)
def roof(K, w, d, z, rg, tank=True):   # what stands on a roof: a wall around it, machines, pipes, a door, a water tank
    co, st_ = flat_("roofwall", "#7e766c"), steel()
    for s in (-1, 1): K.box(co, (-w / 2, s * d / 2 - .2, z), (w / 2, s * d / 2 + .2, z + 1.1)); K.box(co, (s * w / 2 - .2, -d / 2, z), (s * w / 2 + .2, d / 2, z + 1.1))
    K.box(flat_("roof", "#5a534c", .95), (-w / 2, -d / 2, z), (w / 2, d / 2, z + .12)); x, y = rg.uniform(-.2, .2, 2) * (w, d); K.box(co, (x - 2, y - 1.6, z), (x + 2, y + 1.6, z + 3.))
    for i in range(int(3 + w * d / 60)): x, y = rg.uniform(-.40, .40, 2) * (w, d); a, b, h = rg.uniform(.6, 1.7), rg.uniform(.6, 1.4), rg.uniform(.7, 1.6); K.box(st_, (x - a, y - b, z), (x + a, y + b, z + h)); K.box(flat_("dark", "#1b1d20"), (x - a * .7, y - b * .7, z + h), (x + a * .7, y + b * .7, z + h + .08))
    if tank: x, y = rg.uniform(-.28, .28, 2) * (w, d); wd = flat_("tank", "#6b4a33"); [K.box(st_, (x + a - .1, y + b - .1, z), (x + a + .1, y + b + .1, z + 2.6)) for a in (-1, 1) for b in (-1, 1)]; spin((x, y, z + 2.6), [(0, 0), (1.7, 0), (1.7, 3.), (0, 4.1)], wd, 16)
WALLS = ("#a4553c", "#b58a63", "#8c8f93", "#7a5347", "#c2ab86", "#5f7382", "#9a7f8a", "#6f7f6a")
def low(i):   # shops with flats over them
    rg = np.random.default_rng(100 + i); K = Kit(); w, d, h = rg.uniform(14.5, 17), rg.uniform(13.5, 16), 4.2 + 3.4 * rg.integers(1, 5); m = skin_(f"low{i % 8}", WALLS[i % 8], (2.6, 3.1, 2.2, 3.6)[i % 4], 3.4, (.24, .30, .26, .34)[i % 4], .30, k=1.4); K.box(m, (-w / 2, -d / 2, -4), (w / 2, d / 2, h)); co = flat_("edge", "#cdbfa6")
    K.box(co, (-w / 2 - .35, -d / 2 - .35, h - .5), (w / 2 + .35, d / 2 + .35, h - .1)); K.box(co, (-w / 2 - .2, -d / 2 - .2, 4.0), (w / 2 + .2, d / 2 + .2, 4.35))
    for s, L in ((-1, w), (1, w)):
        for x in np.arange(-L / 2 + 1.5, L / 2 - 2, 6.5):   # a roof of cloth over each shop
            c = flat_(f"cloth{int(rg.integers(0, 5))}", ("#b23a2e", "#2f6f73", "#d9a441", "#3d5a92", "#e6ddcc")[int(rg.integers(0, 5))]); K.box(c, (x, s * d / 2, 3.2), (x + 4.4, s * (d / 2 + 1.7), 3.4))
    if i % 3 == 0: K.box(lamp_(f"sign{i % 4}", ("#ff4f6d", "#3fe0d0", "#ffb03a", "#8a7bff")[i % 4], 2.6), (w / 2 + .1, -d / 2 - 1.5, 5), (w / 2 + .5, -d / 2 - .1, h - .8))
    if i % 2: [K.box(steel(), (-w / 2 - 1.3, -2, z), (-w / 2, 2, z + .12)) or K.box(steel(), (-w / 2 - 1.3, -2, z + 1.), (-w / 2 - 1.22, 2, z + 1.08)) for z in np.arange(4.4, h - 2, 3.4)]
    roof(K, w, d, h, rg, i % 2 == 0); K.done()
def mid(i):   # flats with balconies
    rg = np.random.default_rng(200 + i); K = Kit(); w, d, n_ = rg.uniform(15, 17.5), rg.uniform(14, 17), int(rg.integers(8, 17)); h = 4.2 + 3.3 * n_; m = skin_(f"mid{i % 6}", ("#b9a58c", "#8a5a48", "#9aa3a8", "#c9b9a2", "#6d5a55", "#a88f6e")[i % 6], 3., 3.3, (.30, .22, .38)[i % 3], .30, k=1.4); K.box(m, (-w / 2, -d / 2, -4), (w / 2, d / 2, h)); sl = flat_("slab", "#d6cdbf")
    for f in range(1, n_):
        z = 4.2 + 3.3 * f
        for s in (-1, 1):
            for x in ((-w * .28, w * .28) if i % 2 else (0,)): b = w * (.15 if i % 2 else .36); K.box(sl, (x - b, s * d / 2, z - .12), (x + b, s * (d / 2 + 1.5), z + .1)); K.box(steel(), (x - b, s * (d / 2 + 1.42), z + .1), (x + b, s * (d / 2 + 1.5), z + 1.1))
        i % 3 == 0 and K.box(sl, (-w / 2 - .15, -d / 2 - .15, z - .1), (w / 2 + .15, d / 2 + .15, z + .12))
    roof(K, w, d, h, rg); K.done()
def glassy(i):   # a glass tower: thin lines of steel, dark machine floors, a crown
    rg = np.random.default_rng(300 + i); K = Kit(); w, d = rg.uniform(24, 30), rg.uniform(22, 28); h = (92, 128, 74, 150)[i % 4]; m = skin_(f"glass{i % 4}", ("#9fb0ba", "#4f5a63", "#b79f7f", "#6f8792")[i % 4], 2., 3.8, .46, .44, ("#1d3b4a", "#161f2b", "#3a2f22", "#1c3f3f")[i % 4], .60, 1.1, metal=.8); st_ = steel(); dk = flat_("dark", "#1b1d20")
    K.box(skin_("pod", "#a89c8c", 4., 4.5, .42, .36), (-w / 2 - 4, -d / 2 - 4, -4), (w / 2 + 4, d / 2 + 4, 10)); roof(K, w + 8, d + 8, 10, rg, False); z = 10.; W, D = w, d
    for part, q in enumerate((.55, .28, .17) if i % 2 else (.7, .3)):
        z1 = z + (h - 10) * q; K.box(m, (-W / 2, -D / 2, z), (W / 2, D / 2, z1)); K.box(dk, (-W / 2 - .3, -D / 2 - .3, z1 - 3.4), (W / 2 + .3, D / 2 + .3, z1 - .4))
        for x in np.linspace(-W / 2, W / 2, 9): [K.box(st_, (x - .16, s * D / 2, z), (x + .16, s * (D / 2 + .55), z1 + 1.4)) for s in (-1, 1)]
        for y in np.linspace(-D / 2, D / 2, 8): [K.box(st_, (s * W / 2, y - .16, z), (s * (W / 2 + .55), y + .16, z1 + 1.4)) for s in (-1, 1)]
        z = z1; W0, D0 = W, D; W *= .76; D *= .78
    roof(K, W0, D0, z, rg, False)
    if i % 4 == 0: spin((0, 0, z + 3), [(0, 0), (6.5, 0), (7.5, .8), (7.5, 1.1), (0, 1.1)], dk, 28)
    else: K.box(st_, (-.35, -.35, z), (.35, .35, z + h * .22)); K.box(lamp_("red", "#ff2a1a", 9.), (-.7, -.7, z + h * .22), (.7, .7, z + h * .22 + 1.4))
    K.done()
def deco(i):   # a stepped tower of stone with a golden top
    rg = np.random.default_rng(400 + i); K = Kit(); m = skin_(f"deco{i % 3}", ("#c0a078", "#a88e7c", "#8f9aa0")[i % 3], 2.4, 3.7, .24, .36, dark=.5, k=1.5); w = 30.; z = -4.; h = (118, 96, 170)[i % 3]; co = flat_("edge", "#cdbfa6"); gd = flat_("goldtop", "#c8923a", .35, .9)
    for q, s in ((.30, 1.), (.24, .80), (.20, .62), (.16, .44), (.10, .28)):
        a = w * s / 2; z1 = z + h * q; K.box(m, (-a, -a, z), (a, a, z1)); [K.box(co, (x - .4, t_ * a - .1 * t_, z), (x + .4, t_ * (a + .6), z1 + 1.5)) or K.box(co, (t_ * a - .1 * t_, x - .4, z), (t_ * (a + .6), x + .4, z1 + 1.5)) for x in np.linspace(-a, a, max(3, int(a / 1.8))) for t_ in (-1, 1)]; K.box(co, (-a - .5, -a - .5, z1 - .8), (a + .5, a + .5, z1)); z = z1
    spin((0, 0, z), [(w * .15, 0), (w * .13, 4), (w * .08, 8), (w * .035, 13), (.25, 17), (.12, h * .24)], gd, 8); K.box(lamp_("crown", "#ffb347", 3.), (-w * .15, -w * .15, z - .5), (w * .15, w * .15, z + .6)); K.done()
def roundt(i):   # a round tower of glass rings
    K = Kit(); h = (104, 82)[i % 2]; R = 13.; m = skin_("round", "#aab3b5", 2.2, 3.7, .46, .42, "#1b3845", .5, 1.2, R=R); spin((0, 0, -4), [(R, 0), (R, h)], m, 48); sl = flat_("slab", "#d6cdbf"); [spin((0, 0, z), [(R - .2, 0), (R + 1.3 * (1 + .5 * math.sin(z * .07)), 0), (R + 1.3 * (1 + .5 * math.sin(z * .07)), .35), (R - .2, .35)], sl, 48) for z in np.arange(4, h - 6, 3.7)]; spin((0, 0, h - 4), [(0, 0), (R + 2.4, 0), (R + 2.4, 1.), (R * .6, 1.), (R * .6, 5), (0, 5)], sl, 48); K.box(steel(), (-.3, -.3, h), (.3, .3, h + 18)); K.done()
def twist(i):   # every floor is turned a little
    K = Kit(); m = skin_("twist", "#8fa0aa", 2.6, 3.7, .45, .42, "#19323f", .55, 1.2, shop=False, R=12.); sl = flat_("slab", "#d6cdbf"); K.box(skin_("pod", "#a89c8c", 4., 4.5, .42, .36), (-16, -16, -4), (16, 16, 6))
    for f in range(38): a = f * .046; z = 6 + f * 3.7; s = 11.5 - f * .06; K.box(m, (-s, -s, z), (s, s, z + 3.4), a); K.box(sl, (-s - .8, -s - .8, z + 3.35), (s + .8, s + .8, z + 3.7), a)
    K.done()
def frame_(i):   # a building site with a crane
    K = Kit(); co = flat_("concrete", "#a39a8e"); yl = flat_("craney", "#e0a01c", .5); st_ = steel(); H_ = 14
    for f in range(H_): z = f * 3.8; K.box(co, (-13, -11, z), (13, 11, z + .4)); [K.box(co, (x - .4, y - .4, z), (x + .4, y + .4, z + 3.8)) for x in (-12, -4, 4, 12) for y in (-10, 0, 10) if f < H_ - 1 or (x + y) % 3]
    K.box(co, (-4, -3, 0), (4, 3, H_ * 3.8 + 4)); [K.box(flat_("net", "#3f7a5a", .9), (-13.4, -11.4, z), (13.4, -11.2, z + 3.4)) for z in np.arange(4, 34, 3.8)]; X, Y, T_ = 17., 6., 82.
    for z in np.arange(0, T_, 2.2): [K.box(yl, (X + a - .1, Y + b - .1, z), (X + a + .1, Y + b + .1, z + 2.2)) for a in (-1, 1) for b in (-1, 1)]; K.box(yl, (X - 1, Y - 1.08, z), (X + 1, Y - .95, z + .16)); K.box(yl, (X - 1.08, Y - 1, z + 1.1), (X - .95, Y + 1, z + 1.26)); K.box(yl, (X - 1, Y + .95, z), (X + 1, Y + 1.08, z + .16)); K.box(yl, (X + .95, Y - 1, z + 1.1), (X + 1.08, Y + 1, z + 1.26))
    for x in np.arange(-46, 17, 2.): K.box(yl, (X + x, Y - .9, T_), (X + x + 2, Y - .7, T_ + .2)); K.box(yl, (X + x, Y + .7, T_), (X + x + 2, Y + .9, T_ + .2)); K.box(yl, (X + x, Y - .1, T_ + 1.8), (X + x + 2, Y + .1, T_ + 2.)); K.box(yl, (X + x, Y - .8, T_), (X + x + .15, Y + .8, T_ + .15)); K.box(yl, (X + x, Y - .08, T_), (X + x + .15, Y + .08, T_ + 1.9))
    K.box(co, (X + 11, Y - 1.3, T_ - 3), (X + 16, Y + 1.3, T_)); K.box(yl, (X - .9, Y - .9, T_), (X + .9, Y + .9, T_ + 9)); K.box(st_, (X - 30, Y - .06, T_ - 34), (X - 29.9, Y + .06, T_)); K.box(st_, (X - 33, Y - .5, T_ - 35), (X - 27, Y + .5, T_ - 34)); K.box(lamp_("red", "#ff2a1a", 9.), (X - .5, Y - .5, T_ + 9), (X + .5, Y + .5, T_ + 10)); K.done()
def needle(i):   # the highest tower: a thin neck, two round decks and a long needle
    co = flat_("white", "#d9d2c6", .5); gl = skin_("deck", "#d9d2c6", 1.6, 3.4, .45, .40, "#1c3a48", .15, 2., shop=False, R=15.)
    spin((0, 0, -4), [(13, 0), (9, 14), (5.6, 44), (4.0, 90), (3.6, 150), (3.4, 190)], co, 32); spin((0, 0, 138), [(3.4, 0), (11, 7), (15, 10), (15, 17), (11.5, 20), (9, 24), (3.4, 27)], gl, 48); [spin((0, 0, z), [(3, 0), (r, 0), (r, .7), (3, .7)], co, 48) for z, r in ((147.6, 16.4), (154.4, 16.4), (161.5, 10))]; spin((0, 0, 186), [(1.7, 0), (1.3, 22), (.5, 42), (.1, 62)], steel(), 14); spin((0, 0, 248), [(0, 0), (.9, .9), (0, 1.8)], lamp_("red", "#ff2a1a", 9.), 10); [cyl((14 * math.sin(a), 14 * math.cos(a), -3), (4.6 * math.sin(a), 4.6 * math.cos(a), 60), 1.4, co, .7, 12) for a in (0, TAU / 3, 2 * TAU / 3)]
def arena(i):   # a place for games: a bowl with a white roof ring and strong lamps
    co = flat_("concrete", "#a39a8e"); wh = flat_("white", "#d9d2c6", .5); spin((0, 0, -3), [(19, 3.2), (25, 6), (34, 17), (36, 17), (37.5, 3), (37.5, 0)], co, 64); spin((0, 0, 14), [(22, 5.5), (37, 2.6), (39.5, 0), (39.5, .8), (37, 3.4), (22, 6.2)], wh, 64); spin((0, 0, .4), [(0, 0), (19, 0)], flat_("grass", "#5d8a3c", .95), 48); spin((0, 0, 18.6), [(21.6, 0), (22.6, 0), (22.6, .8), (21.6, .8), (21.6, 0)], lamp_("arena", "#fff0d0", 4.), 64); K = Kit()
    for k in range(32): a = TAU * k / 32; c, s = math.cos(a), math.sin(a); cyl((38 * c, 38 * s, -2), (39 * c, 39 * s, 15), .5, wh, .35, 8)
    K.done()
def wheel(i):   # a big wheel with small cabins
    st_ = flat_("wheelw", "#e8e1d4", .4, .3); R = 30.; c = Vector((0, 0, R + 6)); ring_ = lambda r, y: sweepc([(r * math.cos(a), y, c.z + r * math.sin(a)) for a in np.linspace(0, TAU, 97)], .28, st_)
    for y in (-1.6, 1.6): ring_(R, y); ring_(R - 2.4, y); [cyl((0, y, c.z), (R * math.cos(a), y, c.z + R * math.sin(a)), .13, st_, seg=6) for a in np.linspace(0, TAU, 24, endpoint=False)]; [cyl((s * 15, y * 4, -2), (0, y, c.z), .8, st_, .5, 12) for s in (-1, 1)]
    for k in range(24): a = TAU * k / 24; at = (R * math.cos(a) * 1.04, 0, c.z + R * math.sin(a) * 1.04); spin((at[0], 0, at[2] - 1.7), [(0, 0), (1.2, .2), (1.5, 1.2), (1.2, 2.4), (0, 2.7)], lamp_(f"cab{k % 3}", ("#ff5a4a", "#ffd04a", "#4ad0e0")[k % 3], 1.6), 12)
    cyl((0, -2.6, c.z), (0, 2.6, c.z), 1.5, st_, seg=20)
def sweepc(P, r, m, k=6):   # a thin pipe along points
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, (0, 1, 0)); A /= np.maximum(np.linalg.norm(A, axis=1), 1e-6)[:, None]; B = np.cross(T, A); Q = np.concatenate([P[:, None] + r * (A[:, None] * math.cos(a) + B[:, None] * math.sin(a)) for a in np.linspace(0, TAU, k, endpoint=False)], 1).reshape(-1, 3); mesh("pipe", Q, F=[(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(P) - 1) for i in range(k)], mat=m, smooth=True)
def house(i):   # a small house with a roof, a door light and a garage
    rg = np.random.default_rng(500 + i); K = Kit(); w, d, h = rg.uniform(7, 9), rg.uniform(6.5, 8), rg.choice((3.2, 6.0)); m = skin_(f"home{i % 4}", ("#d8c7a8", "#b8876a", "#a9b3ad", "#d9d3c8")[i % 4], 3., 3., .22, .24, dark=.35, k=1.6, shop=False); K.box(m, (-w / 2, -d / 2, -3), (w / 2, d / 2, h)); K.box(m, (w / 2, -d / 2 + .6, -3), (w / 2 + 3.6, d / 2 - 1, 2.7)); K.box(flat_("roof", "#5a534c", .95), (w / 2, -d / 2 + .4, 2.7), (w / 2 + 3.8, d / 2 - .8, 2.95)); K.done(); r = flat_(f"tile{i % 3}", ("#8a3f2a", "#5b4a44", "#a0573a")[i % 3], .85); e = .7; t = h + rg.uniform(1.8, 2.8)
    mesh("gable", [(-w / 2 - e, -d / 2 - e, h - .1), (w / 2 + e, -d / 2 - e, h - .1), (w / 2 + e, 0, t), (-w / 2 - e, 0, t), (-w / 2 - e, d / 2 + e, h - .1), (w / 2 + e, d / 2 + e, h - .1)], F=[(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4, 0)[:4] if False else (0, 4, 5, 1)], mat=r, smooth=False)
    mesh("gend", [(-w / 2, -d / 2, h - .1), (-w / 2, d / 2, h - .1), (-w / 2, 0, t - .15), (w / 2, -d / 2, h - .1), (w / 2, d / 2, h - .1), (w / 2, 0, t - .15)], F=[(0, 2, 1), (3, 4, 5)], mat=flat_("edge", "#cdbfa6"), smooth=False)
def treec(i):   # a tree of the town
    rg = np.random.default_rng(600 + i); h = rg.uniform(3.2, 5.); cyl((0, 0, -.6), (0, 0, h), .22, flat_("bark", "#5a4433", .95), .12, 8); lf = once("leafc", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=n.mix(n("TexNoise", Vector=n.pos(), Scale=1.6, Detail=6.).outputs[0], lin("#2f5a2a"), lin("#86a24a")), Roughness=.9, Normal=n("Bump", Strength=.8, Distance=.3, Height=n("TexNoise", Vector=n.obj(), Scale=2.6, Detail=5.).outputs[0]))))(N("leafc")))
    for k in range(6): r = rg.uniform(1.1, 1.8); x, y, z = rg.uniform(-1.1, 1.1), rg.uniform(-1.1, 1.1), h + rg.uniform(-.2, 1.7); spin((x, y, z - r), [(r * math.sin(a) * (1 + .12 * math.sin(a * 9)), r - r * math.cos(a)) for a in np.linspace(.05, math.pi - .05, 9)], lf, 12)
def palmc(i):   # a palm
    rg = np.random.default_rng(650 + i); h = rg.uniform(7, 10); bk = flat_("bark", "#5a4433", .95); lf = flat_("palm", "#4f7a35", .8); P = [(.9 * (q ** 2), 0, h * q - .5) for q in np.linspace(0, 1, 9)]; sweepc(P, .20, bk, 8); top = np.array(P[-1]); V_ = []; F = []
    for k in range(13):
        a = TAU * k / 13 + rg.uniform(-.15, .15); L = rg.uniform(2.6, 3.6); u = np.array((math.cos(a), math.sin(a), 0)); s = np.array((-math.sin(a), math.cos(a), 0)); b = len(V_)
        for q in np.linspace(0, 1, 7): c = top + u * L * q + np.array((0, 0, 1.1 * math.sin(q * 2.2) - 1.9 * q * q)); w = .42 * math.sin(math.pi * min(1, q * .9 + .12)); V_ += [c - s * w - (0, 0, w * .5), c, c + s * w - (0, 0, w * .5)]
        F += [(b + j * 3 + e, b + j * 3 + e + 1, b + j * 3 + e + 4, b + j * 3 + e + 3) for j in range(6) for e in (0, 1)]
    mesh("fronds", V_, F=F, mat=lf, smooth=True)
CARS = ("#c23b2e", "#e8e4da", "#23272d", "#3b6ea5", "#d8a52e", "#7d8488")
def car(i):   # a car. Its front looks to +y
    m = once(f"carp{i}", lambda: (lambda n: n.end(n("BsdfPrincipled", Base_Color=lin(CARS[i]), Roughness=.3, Metallic=.2, Coat_Weight=.8)))(N(f"carp{i}"))); gl = flat_("carglass", "#10161c", .1); K = Kit(); L = 4.5 + .4 * (i % 2); K.box(m, (-.95, -L / 2, .35), (.95, L / 2, .95)); K.box(gl, (-.82, -L * .30, .95), (.82, L * .18, 1.45)); K.box(m, (-.80, -L * .26, 1.45), (.80, L * .12, 1.52)); [K.box(gl, (s * .98 - .12, y - .34, 0), (s * .98 + .02 * s, y + .34, .68)) for s in (-1, 1) for y in (-L * .3, L * .3)]
    hd_ = once("headl", lambda: (lambda n: n.end(n("Emission", Color=(1., .9, .7, 1), Strength=5.)))(N("headl"))); tl = once("taill", lambda: (lambda n: n.end(n("Emission", Color=(1., .05, .02, 1), Strength=3.)))(N("taill"))); [K.box(hd_, (s * .7 - .2, L / 2, .58), (s * .7 + .2, L / 2 + .04, .80)) or K.box(tl, (s * .7 - .2, -L / 2 - .04, .60), (s * .7 + .2, -L / 2, .80)) for s in (-1, 1)]; K.done()
def ground(r0):   # streets with lines and crossings, pavements, yards and green places; it ends in the sand
    def f():
        n = N("streets"); p = n.pos(); x, y, _ = n.xyz(p); M = n.math; u = M("DIVIDE", M("SUBTRACT", x, r0), PX); v = M("DIVIDE", M("SUBTRACT", y, Y0), PY); far_ = lambda q, L: M("MULTIPLY", M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("ADD", q, .5)), .5)), L); a, b = far_(u, PX), far_(v, PY)
        st_ = M("MAXIMUM", n.rng(a, SW + .05, SW - .05), n.rng(b, SW + .05, SW - .05)); walk = M("MAXIMUM", n.rng(a, SW + 2.2, SW + 2.1), n.rng(b, SW + 2.2, SW + 2.1)); big = n("TexNoise", Vector=n.scale(p, .05), Scale=1., Detail=8.).outputs[0]; fine = n("TexNoise", Vector=n.scale(p, .9), Scale=1., Detail=6.).outputs[0]
        cell = n("CombineXYZ", X=M("FLOOR", u), Y=M("FLOOR", v)).outputs[0]; gr = M("GREATER_THAN", n("TexWhiteNoise", {"noise_dimensions": "3D"}, Vector=n("VectorMath", {"operation": "ADD"}, i0=cell, i1=(3.3, 7.1, .5)).outputs[0]).outputs[0], .62); yard = n.mix(fine, lin("#8f8069"), lin("#b8a788")); grass = n.mix(n.rng(fine, .3, .7), lin("#4d6b2e"), lin("#8b9a4a")); c = n.mix(M("MULTIPLY", gr, n.rng(big, .38, .46)), yard, grass)
        c = n.mix(walk, c, n.mix(fine, lin("#a89f92"), lin("#c5bcae"))); c = n.mix(st_, c, n.mix(n.rng(big, .3, .7), lin("#2c2c30"), lin("#46444a"))); out = lambda q: n.rng(q, SW + 1.4, SW + 1.6); dash = lambda q: M("GREATER_THAN", M("FRACT", M("DIVIDE", q, 7.)), .5); line = M("MAXIMUM", M("MULTIPLY", M("MULTIPLY", n.rng(a, .22, .16), dash(y)), out(b)), M("MULTIPLY", M("MULTIPLY", n.rng(b, .22, .16), dash(x)), out(a)))
        zeb = lambda q, w, z_: M("MULTIPLY", M("MULTIPLY", n.rng(q, SW - .4, SW - .6), M("GREATER_THAN", M("FRACT", M("DIVIDE", z_, 1.4)), .5)), M("MULTIPLY", n.rng(w, SW + 1.4, SW + 1.6), n.rng(w, SW + 4.6, SW + 4.4))); c = n.mix(M("MULTIPLY", M("MAXIMUM", line, M("MAXIMUM", zeb(a, b, x), zeb(b, a, y))), .8), c, lin("#e9e2cf"))
        lamp = lambda q, z_: M("MULTIPLY", n.rng(M("ABSOLUTE", M("SUBTRACT", q, SW)), 6.5, 0.), n.rng(M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("DIVIDE", z_, 16.)), .5)), .42, .02)); li = M("MULTIPLY", M("MULTIPLY", M("MAXIMUM", lamp(a, y), lamp(b, x)), gate(n)), .55); q = lambda w, m_, r: M("POWER", M("ABSOLUTE", M("DIVIDE", M("SUBTRACT", w, m_), r)), 2.4); e = M("ADD", M("ADD", q(x, r0, 366.), q(y, 800., 216.)), M("MULTIPLY", M("SUBTRACT", big, .5), .55))
        return n.end(n("MixShader", i0=n.rng(e, 1.02, .94), i1=n("BsdfTransparent"), i2=n("BsdfPrincipled", Base_Color=c, Roughness=n.rng(st_, 0., 1., .9, .6), Emission_Color=n.mix(.55, c, (1., .55, .20, 1)), Emission_Strength=li)))
    nx, ny = 190, 110; X, Y = np.meshgrid(np.linspace(r0 - 385, r0 + 385, nx), np.linspace(575, 1022, ny)); i0 = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); mesh("streets", np.stack([X, Y, gz(X, Y) + .45], -1).reshape(-1, 3), F=np.stack([i0, i0 + 1, i0 + nx + 1, i0 + nx], 1), mat=once("streets", f), smooth=True)
def city():
    rg = np.random.default_rng(21); r0 = float(road(720)); ground(r0); Z = lambda x, y: float(gz(x, y)) + .45; S = lambda f, i, x, y, rz=0., s=1.: copy(shape(f"c3{f.__name__}{i}", lambda: f(i)), (x, y, Z(x, y)), rz, s, name="ctower"); special = {(-1, 3): (needle, 0), (0, 2): (deco, 2), (1, 4): (twist, 0), (-2, 4): (glassy, 3), (-2, 2): (deco, 0), (1, 2): (glassy, 1), (0, 4): (glassy, 0), (-3, 3): (roundt, 0), (2, 3): (frame_, 0), (-1, 5): (deco, 1), (0, 5): (roundt, 1), (2, 5): (glassy, 2), (0, 3): (glassy, 1), (-1, 1): (glassy, 2), (-3, 5): (glassy, 0), (1, 3): (deco, 1)}
    for ix in range(-7, 7):
        for iy in range(8):
            x, y = r0 + (ix + .5) * PX, Y0 + (iy + .5) * PY; q = math.hypot((ix + .5) / 6.6, (iy - 3.4) / 4.3)
            if q > 1.02 or (ix, iy) in ((4, 1), (5, 1), (4, 2), (5, 2)): continue
            turn = 90 * int(rg.integers(0, 4)); kind = rg.random(); T_ = lambda k, r=16.: [S((treec, palmc)[int(rg.random() < .35)], int(rg.integers(0, 4)), x + rg.uniform(-r, r), y + rg.uniform(-r, r), rg.uniform(0, 360), rg.uniform(.8, 1.4)) for _ in range(k)]
            if (ix, iy) in special: f, i = special[ix, iy]; S(f, i, x, y, 0 if f is frame_ else turn); [S(treec, int(k % 4), x + a * 17, y + b * 16, 0, 1.) for k, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1), (0, 1)))]; continue
            if (ix, iy) == (-5, 2): S(wheel, 0, x, y, 12); T_(10); continue
            if kind < .07 and q > .35: T_(26); S(low, 1, x + 8, y + 7, turn, .5); continue
            if q > .80: [S(house, int(rg.integers(0, 8)), x + a * 12.4, y + b * 9, 180 * (b > 0) + rg.uniform(-4, 4)) for a in (-1, 0, 1) for b in (-1, 1) if rg.random() > .08]; T_(7, 18); continue
            for a in (-1, 1):
                for b in (-1, 1): f = mid if rg.random() < 1.05 - 1.15 * q else low; S(f, int(rg.integers(0, 8)), x + a * 9.1, y + b * 8.7, 90 * int(rg.integers(0, 2)) * 2)
            for k in range(8): s = (-1, 1)[k % 2]; S(treec, k % 4, x + (k // 2 - 1.5) * 11, y + s * (PY / 2 - SW - 1.2), 0, .75)
    S(arena, 0, r0 + 5 * PX, Y0 + 2 * PY); [S(treec, k % 4, r0 + 5 * PX + 43 * math.cos(k * .42), Y0 + 2 * PY + 41 * math.sin(k * .42), 0, 1.) for k in range(15)]
    for k in range(-7, 8):   # cars, on the right side of the street
        for j in range(11):
            y = Y0 + rg.uniform(.1, 7.9) * PY; s = (-1, 1)[j % 2]
            if math.hypot(k / 6.9, ((y - Y0) / PY - 3.9) / 4.4) < 1: S(car, int(rg.integers(0, 6)), r0 + k * PX + s * rg.choice((1.9, 4.6)), y, 0 if s > 0 else 180)
    for k in range(0, 9):
        for j in range(18):
            x = r0 + rg.uniform(-7, 7) * PX; s = (-1, 1)[j % 2]
            if math.hypot((x - r0) / PX / 6.9, (k - 3.9) / 4.4) < 1: S(car, int(rg.integers(0, 6)), x, Y0 + k * PY + s * rg.choice((1.9, 4.6)), 90 if s > 0 else -90)
