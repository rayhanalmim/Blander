"""The Short of film 3, 19.7 seconds, tall.   python shadow/short.py OUT WIDTH HEIGHT SAMPLES FPS [GPU or -] [part/parts]   draws (it can stop and go on)
   python shadow/short.py OUT WIDTH HEIGHT SAMPLES FPS film OUT.mp4   joins pictures, voice and words (no new voice: all sound is cut from shadow/story.mp3)"""
import sys, os, subprocess, glob, re, tempfile
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); OUT, WI, HE, SM, FPS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); X = sys.argv[6:]
CUT = [(.50, 11.75), (200.55, 209.0)]   # the parts of the film (seconds)
LEN = sum(b - a for a, b in CUT)
def film(t):   # second of the Short -> second of the film
    for a, b in CUT:
        if t < b - a: return a + t
        t -= b - a
    return CUT[-1][1] - .01
T = ["%.4f" % (film(i / FPS) + 1e-4) for i in range(int(LEN * FPS))]
def words():   # the words of the captions, 3 or 4 at a time, at the time of the Short
    L = []; off = 0
    for a, b in CUT:
        for q in open(f"{R}/captions/shadow-king.srt", encoding="utf8").read().strip().split("\n\n"):
            l = q.split("\n"); s = lambda x: sum(float(v) * k for v, k in zip(x.replace(",", ".").split(":"), (3600, 60, 1))); p, e = [s(x) for x in l[1].split(" --> ")]; w = " ".join(l[2:]).split()
            if p < a - .05 or e > b + .05: continue
            n = max(1, round(len(w) / 3)); G = [w[len(w) * i // n:len(w) * (i + 1) // n] for i in range(n)]; c = sum(len(" ".join(g)) + 1 for g in G); u = p
            for g in G: d = (e - p) * (len(" ".join(g)) + 1) / c; L.append((u - a + off, u + d - a + off, " ".join(g))); u += d
        off += b - a
    return L
if X and X[0] == "film":
    from PIL import Image, ImageDraw, ImageFont
    W = words(); f = ImageFont.truetype(glob.glob(f"{R}/toon/fonts/fredoka*")[0], int(WI * .115)); d0 = tempfile.mkdtemp(dir=OUT); k = WI / 1080
    for i, t in enumerate(T):
        im = Image.open(f"{OUT}/pics/{round(float(t) * 24):06d}.jpg").convert("RGB"); s = next((w for a, b, w in W if a <= i / FPS < b + .08), None)
        if s:
            d = ImageDraw.Draw(im); w = s.split(); L = [s] if d.textlength(s, font=f) < WI * .88 else [" ".join(w[:(len(w) + 1) // 2]), " ".join(w[(len(w) + 1) // 2:])]
            for j, l in enumerate(L): d.text((WI / 2, HE * .70 + (j - (len(L) - 1) / 2) * WI * .132), l, font=f, anchor="mm", fill="#ffffff", stroke_width=int(12 * k), stroke_fill="#0b0a18")
        im.save(f"{d0}/{i:05d}.jpg", quality=95)
    fc = "".join(f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}];" for i, (a, b) in enumerate(CUT)) + f"[a0]afade=t=in:d=0.03,afade=t=out:st={CUT[0][1] - CUT[0][0] - .12:.3f}:d=0.12[b0];[a1]afade=t=in:d=0.05,afade=t=out:st={CUT[1][1] - CUT[1][0] - .5:.3f}:d=0.5[b1];[b0][b1]concat=n=2:v=0:a=1,loudnorm=I=-14:TP=-1.5[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{d0}/%05d.jpg", "-i", f"{H}/story.mp3", "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", X[1]], check=True); [os.remove(p) for p in glob.glob(d0 + "/*")]; os.rmdir(d0); print("done", X[1], round(LEN, 2), "s"); sys.exit()
if X and X[0] == "words": print(LEN, *words(), sep="\n"); sys.exit()
os.makedirs(OUT, exist_ok=True); need = [t for t in T if not os.path.exists(f"{OUT}/dump/{t}.json")]
for i in range(0, len(need), 60): subprocess.run(["node", "cine/dump.js", "../shadow/short", os.path.abspath(OUT) + "/dump", *need[i:i + 60]], cwd=R, check=True)
subprocess.run([sys.executable, f"{H}/film.py", f"{OUT}/dump", f"{OUT}/pics", str(WI), str(HE), str(SM), X[1] if len(X) > 1 else "0/1", X[0] if X else "-"], check=True)
