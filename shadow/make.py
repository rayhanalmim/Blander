# Makes the whole of film 3, place by place. Stop it any time (Ctrl+C) and start it again: finished pictures are kept.
#   python shadow/make.py out_folder width height samples fps [GPU: OPTIX or CUDA, - for none] [from_second to_second]      two can run side by side
#   python shadow/make.py out_folder width height samples fps film out.mp4 [end_second]      puts pictures and sound together
#   needs: python hiccup/setup.py FOLDER once, then HIC_DATA=FOLDER; node with playwright (chromium); ffmpeg
import sys, os, json, subprocess, shutil, time
FILM = os.environ.get("MAKE_FILM", "shadow"); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HERE = os.path.join(ROOT, FILM); os.chdir(ROOT); A = sys.argv[1:]; OUT, W, H, SM, FPS = os.path.abspath(A[0]), int(A[1]), int(A[2]), int(A[3]), int(A[4]); LIST = [s for s in json.load(open(HERE + "/shots.json")) if s[0] < 900]; END = {"shadow": 498.0, "pyramid": 546.6, "troy": 597.0}[FILM]
if (d := os.environ.get("HIC_DATA")):   # the folder of hiccup/setup.py
    for k, v in (("HIC_MODELS", "ph"), ("HIC_MPFB", "mpfb.zip"), ("HIC_SKY", "sky"), ("BLENDER_USER_RESOURCES", "bcfg")): os.environ.setdefault(k, os.path.join(os.path.abspath(d), v))
os.environ.setdefault("MALLOC_ARENA_MAX", "2")
assert FPS <= 24, "24 pictures a second is the most: the names of the pictures count in 24ths"
os.makedirs(OUT, exist_ok=True); tm = lambda i: round(i / FPS + 1e-4, 4); name = lambda i: f"{OUT}/{round(tm(i) * 24):06d}.jpg"; has = lambda i: os.path.exists(name(i))
if len(A) > 5 and A[5] == "film":
    n = round((float(A[7]) if len(A) > 7 else END) * FPS); miss = [i for i in range(n) if not has(i)]
    if miss: print(f"{len(miss)} pictures are still missing, first at {miss[0] / FPS:.2f} s"); sys.exit(1)
    with open(OUT + "/list.txt", "w") as f: f.writelines(f"file '{os.path.basename(name(i))}'\nduration {1 / FPS}\n" for i in range(n))
    sys.exit(subprocess.call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", OUT + "/list.txt", "-i", FILM + "/story.mp3", "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-crf", "17" if H > 700 else "21", "-preset", "slow", "-c:a", "aac", "-b:a", "192k", "-t", str(n / FPS), "-movflags", "+faststart", A[6]]))
gpu = A[5] if len(A) > 5 else "-"; lo, hi = (float(A[6]), float(A[7])) if len(A) > 7 else (0, END); BIG = int(os.environ.get("HIC_CHUNK", 160)); os.environ.setdefault("CINE_MORE", "160")
WORK, by = [], {}
for i in range(round(END * FPS)): p = next((s[2] for s in LIST if s[0] <= tm(i) < s[1]), LIST[-1][2]); by.setdefault(p, []).append(i)
for p, L in by.items(): WORK += [(f"{p}{k // BIG}", L[k:k + BIG]) for k in range(0, len(L), BIG)]
for v, keep in (("HIC_ONLY", True), ("HIC_SKIP", False)):   # e.g. HIC_ONLY=lstreet,lcity for one worker and HIC_SKIP=lstreet,lcity for the other: the big places never load twice
    if os.environ.get(v): WORK = [w for w in WORK if (w[0].rstrip("0123456789") in os.environ[v].split(",")) == keep]
PICK = {round(float(x) * FPS) for x in os.environ["HIC_PICK"].split(",")} if os.environ.get("HIC_PICK") else None   # only these seconds, to look at single pictures
todo = lambda L: [i for i in L if lo <= tm(i) < hi and not has(i) and (PICK is None or i in PICK)]; t0 = time.time(); done = bad = 0; nxt = {}
def lock_(k): return f"{OUT}/{k}.lock"
def take(k):
    f = lock_(k)
    if os.path.exists(f) and time.time() - os.path.getmtime(f) > 90: os.remove(f)   # left over from a stop
    try: os.close(os.open(f, os.O_CREAT | os.O_EXCL)); return True
    except FileExistsError: return False   # another worker is on it
def dump(k, m): t = f"{OUT}/tmp_{k}"; shutil.rmtree(t, ignore_errors=True); return subprocess.Popen(["node", "cine/dump.js", f"../{FILM}/scenes", t, *[str(tm(i)) for i in m]], stdout=open(f"{OUT}/{k}.log", "a"), stderr=subprocess.STDOUT)
def wait(p, *ks):
    while p.poll() is None: time.sleep(.5); [os.path.exists(lock_(k)) and os.utime(lock_(k)) for k in ks]
    return p.returncode
def free(k): shutil.rmtree(f"{OUT}/tmp_{k}", ignore_errors=True); os.path.exists(lock_(k)) and os.remove(lock_(k))
def claim(skip=()):
    for k, L in WORK:
        if k not in skip and (m := todo(L)) and take(k): return k, m, dump(k, m)
cur = None; tried = set(); p = None
try:
    cur = claim()
    while cur:
        k, m, d = cur; log = f"{OUT}/{k}.log"; tried.add(k); r = wait(d, k); nx = claim(tried); r2 = 75
        while r == 0 and r2 == 75: p = subprocess.Popen([sys.executable, "-u", "shadow/film.py", f"{OUT}/tmp_{k}", OUT, str(W), str(H), str(SM), "0/1", gpu], stdout=open(log, "a"), stderr=subprocess.STDOUT); r2 = wait(p, k, *([nx[0]] if nx else []))
        left = len([i for i in m if not has(i)]); done += len(m) - left; free(k); rest = sum(len(todo(L)) for _, L in WORK); s = (time.time() - t0) / max(1, done)
        print(f"{k}: {'ok' if not left else str(left) + ' pictures FAILED, see ' + log} | {s:.1f} s for a picture | {rest} pictures left, about {rest * s / 3600:.1f} hours", flush=True); bad = bad + 1 if left else 0
        if bad == 3: print("Three parts in a row failed, so I stop. The end of the last report:\n" + open(log, errors="ignore").read()[-1200:]); break
        cur = nx; nx = None
except KeyboardInterrupt:
    print("Stopped. Start it again to go on.")
    for q in (p, *[c[2] for c in (cur, nx) if c]):
        if q and q.poll() is None: q.terminate(); q.wait()
for c in (cur, locals().get("nx")): c and free(c[0])
