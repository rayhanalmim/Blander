"""Draws the AREA 51 warning sign of the YouTube picture (shadow/art/area51.jpg). Our own drawing, not a copy of a real sign. Letters: Inter (SIL Open Font License). python shadow/sign6.py"""
import os, sys, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1200, 1200; Y, K = (255, 172, 0), (16, 14, 14); im = Image.new("RGB", (W, H), Y); d = ImageDraw.Draw(im); f = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
for y0 in (0, H - 150):
    for i in range(-3, 14): x = i * 130 + (0 if y0 else 40); d.polygon([(x, y0 + 150), (x + 65, y0 + 150), (x + 215, y0), (x + 150, y0)], fill=K)
d.rectangle((0, 150, W, 172), fill=K); d.rectangle((0, H - 172, W, H - 150), fill=K); d.rectangle((0, 0, W - 1, H - 1), outline=K, width=30)
def word(t, h, y):   # as wide as the sign, h high
    q = ImageFont.truetype(f, 700); b = q.getbbox(t); m = Image.new("L", (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(m).text((-b[0], -b[1]), t, font=q, fill=255); m = m.resize((1010 if t != "51" else 960, h), 3); im.paste(K, ((W - m.width) // 2, y), m)
word("AREA", 235, 222); word("51", 495, 500)
a = np.asarray(im, np.float32); r = np.random.default_rng(3); n = np.asarray(Image.fromarray((r.random((75, 75)) * 255).astype(np.uint8)).resize((W, H), 3), np.float32) / 255; n2 = np.asarray(Image.fromarray((r.random((300, 300)) * 255).astype(np.uint8)).resize((W, H), 3), np.float32) / 255; g = np.clip((n * .6 + n2 * .4 - .60) / .12, 0, 1)[..., None]; a = a * (1 - .55 * g) + np.array((74, 44, 26)) * .55 * g; a = a * (.90 + .16 * n[..., None])
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
for _ in range(46): x, y = r.integers(0, W, 2); l = r.integers(20, 130); t = r.uniform(-.5, .5) - .6; d.line((x, y, x + l * np.cos(t), y + l * np.sin(t)), fill=(196, 172, 120), width=int(r.integers(1, 4)))
im.save(os.path.dirname(os.path.abspath(__file__)) + "/art/area51.jpg", quality=90)
