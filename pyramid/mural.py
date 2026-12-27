"""Painted walls for film 4, all drawn by us: big pictures that tell the story of the film (the man who carries stones, the cat, the snake under the pyramid, the sand clock), bands of colour, columns of our own signs.
Each picture is made twice: colours, and what is cut into the stone. wall(kind, w, h, seed) returns the two files."""
import os, math, tempfile, numpy as np
from PIL import Image, ImageDraw, ImageFilter
TMP = tempfile.mkdtemp(); TAU = 2 * math.pi
RED, OCH, BLU, TUR, GOL, WHI, BLK, GRN = (158, 52, 30), (214, 142, 58), (26, 62, 122), (28, 138, 140), (232, 170, 52), (244, 228, 196), (38, 24, 18), (84, 118, 58)
class Pen:   # draws in the colour picture and in the height picture at the same time. Units: u goes 0..W, v goes 0..H from the top
    def __init__(s, w, h, px): s.k = px / w; s.c = Image.new("RGBA", (px, int(px * h / w)), (0, 0, 0, 0)); s.h = Image.new("L", s.c.size, 0); s.a, s.b = ImageDraw.Draw(s.c), ImageDraw.Draw(s.h)
    def P(s, L): return [(x * s.k, y * s.k) for x, y in L]
    def poly(s, L, col, line=BLK, w=.02): L = s.P(L); s.a.polygon(L, fill=(*col, 255)); s.b.polygon(L, fill=150); s.ln(L + L[:1], line, w)
    def ln(s, L, col, w): W = max(1, int(w * s.k)); s.a.line(L, fill=(*col, 255), width=W, joint="curve"); s.b.line(L, fill=255, width=W, joint="curve")
    def line(s, L, col=BLK, w=.03): s.ln(s.P(L), col, w)
    def ell(s, x, y, r, col, r2=None, line=BLK, w=.02): r2 = r2 or r; q = [(x - r) * s.k, (y - r2) * s.k, (x + r) * s.k, (y + r2) * s.k]; W = max(1, int(w * s.k)); s.a.ellipse(q, fill=(*col, 255) if col else None, outline=(*line, 255), width=W); s.b.ellipse(q, fill=150 if col else None, outline=255, width=W)
    def rect(s, x0, y0, x1, y1, col, line=BLK, w=.02): s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, line, w)
def limbs(p, L, w, col): p.line(L, BLK, w + .035); p.line(L, col, w); [p.ell(x, y, w / 2, col, line=col) for x, y in L]
def worker(p, x, y, s, f=1, pose="carry", seed=0):   # a man with wild hair and a red tie: it is he, on all the walls. Nobody notices
    q = lambda a, b: (x + f * a * s, y - b * s); w = .085 * s; sk = WHI; st = (24, 24, 32); a = .10 * math.sin(seed * 2.1)
    limbs(p, [q(-.05, .80), q(-.20 - a, .42), q(-.30, 0), q(-.18, 0)], w, st); limbs(p, [q(.05, .80), q(.22 + a, .44), q(.14, 0), q(.28, 0)], w, st); p.poly([q(-.16, 1.42), q(.16, 1.42), q(.12, .78), q(-.12, .78)], st, BLK, .012 * s); p.poly([q(-.05, 1.42), q(.07, 1.42), q(.01, 1.15)], WHI, WHI, .01 * s); p.poly([q(.01, 1.42), q(.04, 1.36), q(.01, 1.12), q(-.02, 1.36)], RED, RED, .01 * s)
    if pose == "carry": limbs(p, [q(-.14, 1.36), q(-.28, 1.62), q(-.14, 1.98)], w * .85, st); limbs(p, [q(.14, 1.36), q(.30, 1.62), q(.16, 1.98)], w * .85, st); b = .40; p.poly([q(-b, 2.0), q(b, 2.0), q(b, 2.42), q(-b, 2.42)], OCH, BLK, .02 * s); p.line([q(-b, 2.2), q(b * .2, 2.22)], RED, .012 * s)
    if pose == "push": limbs(p, [q(.12, 1.32), q(.40, 1.22), q(.62, 1.30)], w * .85, st); limbs(p, [q(.10, 1.25), q(.38, 1.05), q(.62, 1.10)], w * .85, st)
    if pose == "read": limbs(p, [q(.12, 1.32), q(.30, 1.10), q(.42, 1.32)], w * .85, st); p.rect(*sorted((q(.36, 0)[0], q(.62, 0)[0]))[:1], q(0, 1.62)[1], sorted((q(.36, 0)[0], q(.62, 0)[0]))[1], q(0, 1.28)[1], WHI, BLK, .015 * s)
    if pose == "wave": limbs(p, [q(.12, 1.34), q(.36, 1.52), q(.40, 1.90)], w * .85, st); limbs(p, [q(-.12, 1.34), q(-.26, 1.10), q(-.18, .85)], w * .85, st)
    p.ell(*q(.03, 1.64), .20 * s, sk, .21 * s, BLK, .015 * s); p.poly([q(-.20, 1.62), q(-.20, 1.84), q(-.02, 1.92), q(.20, 1.86), q(.36, 1.96), q(.26, 1.74), q(.10, 1.76)], BLK, BLK, .01 * s); p.ell(*q(.12, 1.63), .028 * s, BLK, .045 * s)
def cat_(p, x, y, s, f=1, col=OCH, sit=True, collar=TUR):   # a proud cat from the side
    q = lambda a, b: (x + f * a * s, y - b * s)
    if sit: L = [(-.42, 0), (-.50, .30), (-.36, .68), (-.10, 1.02), (.02, 1.22), (.02, 1.52), (.10, 1.74), (.18, 1.56), (.30, 1.56), (.40, 1.72), (.44, 1.48), (.56, 1.32), (.42, 1.18), (.34, 1.05), (.36, .60), (.40, 0)]; p.poly([q(*e) for e in L], col, BLK, .035 * s); p.line([q(-.42, .05), q(-.80, .10), q(-.86, .46), q(-.72, .60)], BLK, .11 * s); p.line([q(-.42, .05), q(-.80, .10), q(-.86, .46), q(-.72, .60)], col, .075 * s); p.line([q(.02, 1.20), q(.36, 1.06)], collar, .10 * s); p.ell(*q(.36, 1.42), .035 * s, WHI); [p.line([q(-.40 + .1 * i, .35 + .13 * i), q(-.18 + .08 * i, .28 + .12 * i)], RED, .03 * s) for i in range(4)]
    else: L = [(-1.05, 0), (-1.05, .42), (-.80, .60), (-.10, .56), (.12, .80), (.10, 1.12), (.20, 1.34), (.28, 1.16), (.42, 1.16), (.52, 1.32), (.56, 1.06), (.68, .92), (.52, .78), (.46, .40), (1.15, .22), (1.15, 0)]; p.poly([q(*e) for e in L], col, BLK, .035 * s); p.line([q(.12, .78), q(.46, .66)], collar, .10 * s); p.ell(*q(.48, 1.02), .035 * s, WHI); p.line([q(-1.0, .1), q(-1.30, .3), q(-1.25, .62)], col, .08 * s); [p.line([q(-.85 + .17 * i, .55), q(-.80 + .17 * i, .30)], RED, .03 * s) for i in range(5)]
def sun_(p, x, y, r, wings=0, face=True):
    if wings:
        for f in (-1, 1): [p.poly([(x + f * r * .8, y - r * .55 + .30 * r * i), (x + f * (wings - .32 * i * r), y - r * .75 + .34 * r * i), (x + f * (wings - .50 * r - .32 * i * r), y - r * .30 + .34 * r * i), (x + f * r * .8, y - r * .25 + .30 * r * i)], (TUR, GOL, BLU, RED)[i], BLK, .03 * r) for i in range(4)]
    else: [p.poly([(x + r * 1.25 * math.cos(a - .10), y + r * 1.25 * math.sin(a - .10)), (x + r * 1.75 * math.cos(a), y + r * 1.75 * math.sin(a)), (x + r * 1.25 * math.cos(a + .10), y + r * 1.25 * math.sin(a + .10))], GOL, BLK, .02 * r) for a in np.arange(16) * TAU / 16]
    p.ell(x, y, r, GOL, line=BLK, w=.06 * r); face and (p.line([(x + r * .5 * math.sin(a), y + r * .5 * math.cos(a)) for a in np.linspace(-1, 1, 12)], RED, .08 * r), p.ell(x - r * .3, y - r * .2, r * .07, RED), p.ell(x + r * .3, y - r * .2, r * .07, RED))
def snake_(p, x, y, L, a, n, w, col=RED):
    P = [(x + L * u, y + a * math.sin(u * TAU * n) * (1 - .3 * u)) for u in np.linspace(0, 1, 60)]; p.line(P, BLK, w * 1.4); p.line(P, col, w); [p.line([P[i], (P[i][0] + .01, P[i][1] + w * .3)], GOL, w * .35) for i in range(2, 56, 3)]; hx, hy = P[-1]; p.ell(hx, hy, w * 1.3, col, w * .8, BLK, w * .15); p.ell(hx + w * .5, hy - w * .2, w * .22, GOL)
def clock_(p, x, y, s): p.poly([(x - s * .55, y), (x + s * .55, y), (x, y - s * .8)], OCH, BLK, .03 * s); p.poly([(x - s * .55, y - s * 1.6), (x + s * .55, y - s * 1.6), (x, y - s * .8)], WHI, BLK, .03 * s); p.poly([(x - s * .25, y - s * 1.15), (x + s * .25, y - s * 1.15), (x, y - s * .8)], GOL, BLK, .015 * s); p.poly([(x - s * .40, y - .03 * s), (x + s * .40, y - .03 * s), (x, y - s * .45)], GOL, BLK, .015 * s); p.line([(x, y - s * .8), (x, y - s * .4)], GOL, .03 * s)
def pyr_(p, x, y, s, open_=False):
    p.poly([(x - s, y), (x + s, y), (x, y - s * 1.2)], OCH, BLK, .03 * s); [p.line([(x - s * (1 - i / 8), y - s * 1.2 * i / 8), (x + s * (1 - i / 8), y - s * 1.2 * i / 8)], RED, .012 * s) for i in range(1, 8)]; p.poly([(x - s * .16, y - s * 1.0), (x + s * .16, y - s * 1.0), (x, y - s * 1.2)], GOL, BLK, .02 * s)
def boat_(p, x, y, s, f=1):
    q = lambda a, b: (x + f * a * s, y - b * s); p.poly([q(-1.2, .55), q(-.9, .12), q(-.4, 0), (q(.5, 0)), q(.95, .15), q(1.25, .7), q(1.05, .30), q(.5, .22), q(-.5, .22), q(-1.0, .30)], OCH, BLK, .03 * s); p.line([q(0, .2), q(0, 1.7)], BLK, .05 * s); p.poly([q(.05, 1.65), q(.95, .85), q(.05, .45)], WHI, BLK, .025 * s); [p.line([q(.06, 1.35 - .3 * i), q(.38 + .2 * i, 1.35 - .3 * i)], RED, .025 * s) for i in range(3)]; [p.line([(x + s * (u - 1.4) * 1.0, y + s * (.10 + .05 * math.sin(u * 12 + j)) + j * .1 * s) for u in np.linspace(0, 2.8, 40)], TUR if j % 2 else BLU, .035 * s) for j in range(3)]
def boy_(p, x, y, s, f=1):   # the small king with the big mask
    q = lambda a, b: (x + f * a * s, y - b * s); p.poly([q(-.16, 0), q(.16, 0), q(.13, .78), q(-.13, .78)], WHI, BLK, .02 * s); p.poly([q(-.42, .70), q(-.34, 1.18), q(0, 1.36), q(.34, 1.18), q(.42, .70), q(.24, .74), q(-.24, .74)], BLU, BLK, .025 * s); [p.line([q(e * .38, .78), q(e * .26, 1.18)], GOL, .05 * s) for e in (-1, -.5, .5, 1)]; p.ell(*q(0, .98), .19 * s, GOL, .22 * s, BLK, .02 * s); [p.ell(*q(e, 1.02), .03 * s, BLK) for e in (-.08, .08)]
def plant(p, x, y, s, k=0):
    p.line([(x, y), (x, y - s)], GRN, .05 * s); [p.poly([(x, y - s), (x + s * .30 * math.sin(a) - .05 * s, y - s - s * .32 * math.cos(a)), (x + s * .30 * math.sin(a) + .05 * s, y - s - s * .34 * math.cos(a))], (TUR, WHI, RED)[k % 3], BLK, .012 * s) for a in np.linspace(-1.1, 1.1, 7)]
def glyph(p, k, x, y, s, c=BLK):   # one of our own signs, thin and small
    L = lambda *q, w=.10: p.line([(x + a * s, y + b * s) for a, b in q], c, w * s); E = lambda a, b, r, f=None: p.ell(x + a * s, y + b * s, r * s, f, line=c, w=.09 * s); k = k % 14
    if k == 0: E(.5, .5, .30, GOL); E(.5, .5, .06, c)
    if k == 1: L((.1, .85), (.5, .15), (.9, .85), (.1, .85))
    if k == 2: [L(*[(.05 + .9 * u, .3 + .2 * j + .07 * math.sin(u * 19)) for u in np.linspace(0, 1, 16)]) for j in range(3)]
    if k == 3: L((.25, .1), (.75, .1), (.5, .5), (.75, .9), (.25, .9), (.5, .5), (.25, .1))
    if k == 4: L((.1, .5), (.3, .3), (.7, .3), (.95, .5), (.7, .68), (.3, .68), (.1, .5)); E(.5, .5, .12, c)
    if k == 5: L((.5, .95), (.5, .35)); E(.5, .22, .14, RED)
    if k == 6: L((.15, .9), (.15, .4), (.4, .4), (.4, .15), (.85, .15), (.85, .9), (.15, .9))
    if k == 7: L((.1, .75), (.35, .75), (.5, .4), (.65, .75), (.9, .75)); E(.5, .25, .08)
    if k == 8: L((.2, .9), (.2, .5), (.3, .2), (.42, .42), (.58, .42), (.7, .2), (.8, .5), (.8, .9)); E(.5, .62, .05, c)
    if k == 9: L((.05, .6), (.3, .8), (.7, .8), (.95, .6), (.05, .6)); L((.5, .6), (.5, .1), (.8, .5))
    if k == 10: [L((.2 + .2 * i, .15), (.2 + .2 * i, .85)) for i in range(4)]
    if k == 11: L((.5, .1), (.62, .4), (.92, .42), (.68, .6), (.78, .9), (.5, .72), (.22, .9), (.32, .6), (.08, .42), (.38, .4), (.5, .1), w=.07)
    if k == 12: L(*[(.5 + .38 * (1 - u) * math.cos(u * 14), .5 + .38 * (1 - u) * math.sin(u * 14)) for u in np.linspace(0, .95, 40)])
    if k == 13: L((.1, .9), (.9, .9)); L((.3, .9), (.3, .2), (.7, .2), (.7, .9)); L((.3, .5), (.7, .5))
def frieze(p, x0, x1, y, h, k=0):   # a coloured band
    n = max(1, round((x1 - x0) / h)); w = (x1 - x0) / n; p.rect(x0, y, x1, y + h, (OCH, WHI, BLU)[k % 3], BLK, h * .06)
    for i in range(n):
        a = x0 + i * w
        if k % 3 == 0: c = (BLU, TUR, RED)[i % 3]; p.poly([(a + w * .12, y + h * .94), (a + w * .12, y + h * .35), (a + w * .5, y + h * .08), (a + w * .88, y + h * .35), (a + w * .88, y + h * .94)], c, BLK, h * .05)
        if k % 3 == 1: p.poly([(a, y + h), (a + w * .5, y), (a + w, y + h)], (RED, BLU)[i % 2], BLK, h * .04)
        if k % 3 == 2: p.ell(a + w / 2, y + h / 2, h * .32, GOL, line=BLK, w=h * .05); p.ell(a + w / 2, y + h / 2, h * .12, RED, line=BLK, w=h * .03)
def text_(p, x0, y0, x1, y1, s, rg, vert=True):   # columns or rows of small signs between lines
    nx, ny = max(1, int((x1 - x0) / s)), max(1, int((y1 - y0) / s)); w, h = (x1 - x0) / nx, (y1 - y0) / ny; p.rect(x0, y0, x1, y1, (236, 210, 160), BLK, .012); [p.line([(x0 + i * w, y0), (x0 + i * w, y1)], (150, 96, 50), .012) for i in range(1, nx)] if vert else [p.line([(x0, y0 + j * h), (x1, y0 + j * h)], (150, 96, 50), .012) for j in range(1, ny)]; [glyph(p, int(rg.integers(0, 14)), x0 + i * w + w * .14, y0 + j * h + h * .12, min(w, h) * .74, (BLK, BLU, RED, (70, 40, 24))[int(rg.integers(0, 4))]) for i in range(nx) for j in range(ny)]
def man_(p, x, y, s, f=1, pose="carry", seed=0):   # people of the old city, for the pictures that are older than he is
    q = lambda a, b: (x + f * a * s, y - b * s); w = .085 * s; sk = (150, 74, 40); limbs(p, [q(-.05, .80), q(-.22, .42), q(-.28, 0), q(-.14, 0)], w, sk); limbs(p, [q(.05, .80), q(.22, .44), q(.16, 0), q(.30, 0)], w, sk); p.poly([q(-.17, 1.42), q(.17, 1.42), q(.12, .88), q(-.12, .88)], sk, BLK, .012 * s); p.poly([q(-.14, .92), q(.14, .92), q(.24, .46), q(-.18, .46)], WHI, BLK, .012 * s); p.line([q(-.13, 1.36), q(.13, 1.36)], TUR, .07 * s)
    if pose == "carry": limbs(p, [q(-.14, 1.36), q(-.28, 1.62), q(-.14, 1.95)], w * .85, sk); limbs(p, [q(.14, 1.36), q(.30, 1.62), q(.16, 1.95)], w * .85, sk); p.poly([q(-.26, 1.95), q(.26, 1.95), q(.18, 2.35), q(-.18, 2.35)], (TUR, RED, GOL)[seed % 3], BLK, .02 * s)
    else: limbs(p, [q(.12, 1.34), q(.40, 1.48), q(.55, 1.80)], w * .85, sk); limbs(p, [q(.08, 1.30), q(.40, 1.30), q(.62, 1.56)], w * .85, sk)
    p.ell(*q(.03, 1.62), .16 * s, sk, .18 * s, BLK, .015 * s); p.poly([q(-.18, 1.40), q(-.18, 1.80), q(.02, 1.86), q(.14, 1.76), q(-.02, 1.68), q(-.04, 1.40)], BLK, BLK, .01 * s); p.ell(*q(.10, 1.64), .025 * s, WHI, .025 * s)
def bird_(p, x, y, s, f=1, c=WHI): q = lambda a, b: (x + f * a * s, y - b * s); [p.line([q(a, .62), q(a + .04, 0), q(a + .16, 0)], RED, .04 * s) for a in (-.08, .06)]; p.poly([q(-.55, .62), q(-.30, .82), q(.12, .92), q(.26, .74), q(.10, .58), q(-.20, .54)], c, BLK, .03 * s); p.poly([q(-.62, .52), q(-.30, .80), q(-.02, .80), q(-.26, .60)], BLU, BLK, .02 * s); p.line([q(.20, .80), q(.36, 1.02), q(.26, 1.24), q(.36, 1.36)], BLK, .11 * s); p.line([q(.20, .80), q(.36, 1.02), q(.26, 1.24), q(.36, 1.36)], c, .07 * s); p.line([q(.36, 1.36), q(.58, 1.30), q(.68, 1.16)], BLK, .045 * s)
def finish(p, name, wear=.35, seed=0, nz=14):   # old paint: worn, with small holes
    rg = np.random.default_rng(seed + 50); w, h = p.c.size; no = sum(np.asarray(Image.fromarray((rg.random((max(2, int(h / w * nz * 2 ** i)), nz * 2 ** i)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 * .5 ** (i * .7) for i in range(5)); no = (no - no.min()) / (no.max() - no.min()); a = np.asarray(p.c, np.float32).copy(); m = np.clip((no - wear + .10) / .16, 0, 1); a[..., 3] *= .25 + .75 * m; a[..., :3] *= (.82 + .30 * no)[..., None]; f = os.path.join(TMP, name); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f + "_c.png"); p.h.filter(ImageFilter.GaussianBlur(1.2)).save(f + "_h.png"); return f + "_c.png", f + "_h.png"
def scene(p, k, x0, y0, x1, y1, rg):   # one big picture between two lines. The ground is y1
    w, h = x1 - x0, y1 - y0; cx = (x0 + x1) / 2; g = y1 - h * .06; p.rect(x0, g, x1, y1, OCH, BLK, .02)
    if k == 0:   # they all carry stones to the pyramid. It is always the same man
        pyr_(p, x1 - h * .85, g, h * .62); n = max(1, int((w - h * 1.7) / (h * .62))); [worker(p, x0 + h * .42 + i * (w - h * 1.7) / n, g, h * .32, 1, "carry", i) for i in range(n)]; sun_(p, x1 - h * .85, y0 + h * .10, h * .055, 0, False)
    if k == 1: cat_(p, cx, g, h * .62, 1, OCH, False); [worker(p, x0 + h * .25 + i * h * .42, g, h * .20, 1, "wave", i) for i in range(int((w / 2 - h * .8) / (h * .42)) + 1)]; [worker(p, x1 - h * .25 - i * h * .42, g, h * .20, -1, "wave", i) for i in range(int((w / 2 - h * .8) / (h * .42)) + 1)]; sun_(p, cx - h * .25, y0 + h * .17, h * .10)
    if k == 2: snake_(p, x0 + h * .2, g - h * .28, w * .55, h * .16, 2.5, h * .11, (70, 34, 24)); pyr_(p, x1 - h * .62, g, h * .52); boy_(p, x1 - h * .62, g, h * .34, -1); [p.poly([(x0 + h * (.3 + .5 * i), y0 + h * .10), (x0 + h * (.36 + .5 * i), y0 + h * .22), (x0 + h * (.24 + .5 * i), y0 + h * .22)], GOL, BLK, .015 * h) for i in range(int(w / h * 1.1))]
    if k == 3: clock_(p, cx, g, h * .54); boy_(p, cx - h * .75, g, h * .42, 1); worker(p, cx + h * .75, g, h * .33, -1, "read"); [plant(p, x, g, h * .42, i) for i, x in enumerate((x0 + h * .2, x1 - h * .2))]
    if k == 4: boat_(p, cx, g - h * .16, h * .46, 1); [plant(p, x0 + h * .12 + i * h * .22, g, h * (.35 + .08 * (i % 2)), i) for i in range(max(1, int((w - h * 1.7) / 2 / (h * .22))))]; [plant(p, x1 - h * .12 - i * h * .22, g, h * (.35 + .08 * (i % 2)), i) for i in range(max(1, int((w - h * 1.7) / 2 / (h * .22))))]
    if k == 5: n = max(1, int(w / (h * .62))); [cat_(p, x0 + (i + .5) * w / n, g, h * .46, 1 if i < n / 2 else -1, (OCH, BLK, WHI)[i % 3], True, (TUR, RED, BLU)[i % 3]) for i in range(n)]
    if k == 6: sun_(p, cx, y0 + h * .40, h * .24, min(w * .46, h * 1.6), False); [plant(p, cx + e * h * q, g, h * .26, int(q * 3)) for e in (-1, 1) for q in (.5, .9, 1.3) if h * q < w / 2 - .1 * h]
    if k == 7: worker(p, cx, g, h * .36, 1, "push"); p.rect(cx + h * .24, g - h * .42, cx + h * .72, g, OCH, BLK, .02 * h); [plant(p, x0 + h * .2, g, h * .4, 1), plant(p, x1 - h * .2, g, h * .4, 2)]
    if k == 8: m = max(1, int((w / 2 - h * .5) / (h * .42))); boy_(p, cx, g - h * .12, h * .56); p.rect(cx - h * .34, g - h * .12, cx + h * .34, g, GOL, BLK, .02 * h); [man_(p, cx + e * (h * .72 + i * h * .42), g, h * .32, -e, "carry", i) for e in (-1, 1) for i in range(m)]; sun_(p, cx, y0 + h * .14, h * .08, h * .5, False)
    if k == 9: n = max(1, int(w / (h * .72))); [bird_(p, x0 + (i + .5) * w / n, g, h * .52, 1, (WHI, OCH)[i % 2]) for i in range(n)]; [plant(p, x0 + i * w / n + h * .04, g, h * (.62 + .1 * (i % 2)), i) for i in range(n + 1)]
    if k == 10: n = max(1, int(w / (h * .46))); [man_(p, x0 + (i + .5) * w / n, g, h * .34, 1, "carry" if i % 2 else "up", i) for i in range(n)]
def wall(w=12., h=9., seed=0, px=2048, rows=3, order=None, name="wall"):   # a whole wall: bands, big pictures, columns of signs
    f = os.path.join(TMP, f"{name}{w}_{h}_{seed}_{rows}")
    if os.path.exists(f + "_h.png"): return f + "_c.png", f + "_h.png"
    rg = np.random.default_rng(seed); p = Pen(w, h, px); b = h * .035; y = 0.; frieze(p, 0, w, 0, b * 1.6, 0); y = b * 1.6; H = (h - b * 1.6 - b * 1.4) / rows; O = list(order or rg.permutation([0, 1, 2, 3, 4, 5, 6, 7])); q = 0
    for r in range(rows):
        y1 = y + H; hh = H - b; x = 0.; parts = []
        while x < w - .01: a = min(w - x, hh * rg.uniform(1.5, 2.4)); a = w - x if w - x - a < hh * .9 else a; parts.append((x, a)); x += a
        for x, a in parts: t = min(.16 * a, hh * .34); text_(p, x + .02, y + .03, x + t, y + hh - .02, hh * .145, rg); scene(p, O[q % len(O)], x + t + .04, y + .03, x + a - .03, y + hh - .02, rg); q += 1
        frieze(p, 0, w, y + hh, b, 1 + r % 2); y = y1
    frieze(p, 0, w, h - b * 1.4, b * 1.4, 0); return finish(p, os.path.basename(f), .36, seed)
def column(w=8.5, h=13.4, seed=0, px=1400):   # paint for one round column, unrolled: leaves, bands, pictures, leaves
    f = os.path.join(TMP, f"col{seed}")
    if os.path.exists(f + "_h.png"): return f + "_c.png", f + "_h.png"
    rg = np.random.default_rng(seed); p = Pen(w, h, px); n = 12; a = w / n
    for i in range(n): x = i * a; p.poly([(x, 1.9), (x + a * .5, .05), (x + a, 1.9)], (TUR, BLU)[i % 2], BLK, .03); p.poly([(x + a * .22, 1.9), (x + a * .5, .75), (x + a * .78, 1.9)], (WHI, GOL)[i % 2], BLK, .02); p.poly([(x, h - .02), (x + a * .5, h - 1.7), (x + a, h - .02)], (GRN, TUR)[i % 2], BLK, .03); p.poly([(x + a * .25, h - .02), (x + a * .5, h - 1.05), (x + a * .75, h - .02)], (OCH, RED)[i % 2], BLK, .02)
    y = 1.95
    for k, H in ((2, .42), (0, .5), (1, .34)): frieze(p, 0, w, y, H, k); y += H
    O = ([(3, 2.0), (5, 1.75), (4, 1.95)], [(5, 1.75), (0, 2.1), (1, 1.9)], [(9, 1.9), (10, 1.9), (6, 1.9)], [(8, 2.0), (4, 1.9), (10, 1.9)])[seed % 4]
    for j, (k, H) in enumerate(O): scene(p, k, 0, y, w, y + H, rg); y += H; text_(p, 0, y, w, y + .36, .36, rg, False); y += .36
    r = h - 1.75 - y; r > .2 and (frieze(p, 0, w, y, min(r, .5), 1), r > .75 and frieze(p, 0, w, y + .5, r - .5, 2)); return finish(p, f"col{seed}", .32, seed, 10)
def ceiling(px=1024):   # night-blue ceiling with golden stars
    f = os.path.join(TMP, "ceil")
    if os.path.exists(f + "_h.png"): return f + "_c.png", f + "_h.png"
    p = Pen(8, 8, px); p.rect(0, 0, 8, 8, (18, 40, 104), (18, 40, 104), .01)
    for i in range(8):
        for j in range(8): x, y = i + .5 + .0 * j, j + .5; p.poly([(x + (.34 if q % 2 == 0 else .10) * math.sin(q * TAU / 10), y - (.34 if q % 2 == 0 else .10) * math.cos(q * TAU / 10)) for q in range(10)], GOL, GOL, .01); p.ell(x, y, .06, RED, line=RED)
    return finish(p, "ceil", .22, 3, 6)
if __name__ == "__main__":
    import sys; a = Image.new("RGB", (1500, 1650), (222, 188, 136)); q = Image.open(wall(16, 9, 1)[0]).resize((1000, 562)); a.paste(q, (0, 0), q); q = Image.open(wall(16, 9, 2)[0]).resize((1000, 562)); a.paste(q, (0, 570), q); q = Image.open(column(seed=0)[0]).resize((480, 757)); a.paste(q, (1010, 0), q); q = Image.open(column(seed=1)[0]).resize((480, 757)); a.paste(q, (1010, 765), q); q = Image.open(ceiling()[0]).resize((500, 500)); a.paste(q, (0, 1140), q); a.save(sys.argv[1])
