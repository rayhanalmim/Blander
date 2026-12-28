"""Big yellow words on a finished picture:  python tools/words.py IN OUT "LINE 1|LINE 2" size middle_x middle_y [turn in degrees]   (size and places for a picture 1080 wide)"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
IN, OUT, T, Z, X, Y = sys.argv[1], sys.argv[2], sys.argv[3].split("|"), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]); TURN = float(sys.argv[7]) if len(sys.argv) > 7 else 4.
P = Image.open(IN).convert("RGB"); k = P.width / 1080 * 2; W, H = P.width * 2, P.height * 2; f = ImageFont.truetype(sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../toon/fonts/fredoka*")))[0], int(Z * k))
L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); pos = [(X * k, (Y + (i - (len(T) - 1) / 2) * Z * .98) * k) for i in range(len(T))]
for col, w, off in (("#07061a", .125, .045), ("#ffffff", .095, 0), ("#17142b", .055, 0)):
    for t, (x, y) in zip(T, pos): d.text((x + off * Z * k * .7, y + off * Z * k), t, font=f, anchor="mm", fill=col, stroke_width=int(w * Z * k), stroke_fill=col)
for t, (x, y) in zip(T, pos):   # the yellow of a letter runs from light to orange
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).text((x, y), t, font=f, anchor="mm", fill=255); b = m.getbbox(); g = Image.new("RGB", (1, 256)); A, B, C = (255, 240, 106), (255, 210, 31), (255, 157, 0)
    for i in range(256): u = i / 255; p, q, v = (A, B, u * 2) if u < .5 else (B, C, u * 2 - 1); g.putpixel((0, i), tuple(int(a + (c - a) * v) for a, c in zip(p, q)))
    G = Image.new("RGB", (W, H)); G.paste(g.resize((W, b[3] - b[1])), (0, b[1])); L.paste(G, (0, 0), m)
L = L.rotate(TURN, Image.BICUBIC, center=(X * k, Y * k)).resize(P.size, Image.LANCZOS); P.paste(L, (0, 0), L); P.save(OUT, quality=94, subsampling=0)
