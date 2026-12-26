# Makes the whole film, shot by shot. Stop it any time (Ctrl+C) and start it again: finished pictures are kept.
#   python cine/make.py out_folder width height samples fps [GPU: OPTIX or CUDA, - for none] [from_second to_second]      two or three can run side by side
#   python cine/make.py out_folder width height samples fps film out.mp4      puts pictures and sound together
import sys, os, json, subprocess, shutil, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); os.chdir(ROOT); A = sys.argv[1:]; OUT, W, H, SM, FPS = A[0], int(A[1]), int(A[2]), int(A[3]), int(A[4]); LIST = json.load(open(os.path.join(HERE, "shots.json"))); END = 493.0; LIST[-1][1] = END   # the sound ends here
os.makedirs(OUT, exist_ok=True); name = lambda i: f"{OUT}/{round((i / FPS + 1e-4) * 24):06d}.jpg"; todo = lambda a, b: [i for i in range(round(a * FPS), round(b * FPS)) if not os.path.exists(name(i))]
if len(A) > 5 and A[5] == "film":
    n = round((float(A[7]) if len(A) > 7 else END) * FPS); miss = [i for i in range(n) if not os.path.exists(name(i))]
    if miss: print(f"{len(miss)} pictures are still missing, first at {miss[0] / FPS:.2f} s"); sys.exit(1)
    with open(OUT + "/list.txt", "w") as f: f.writelines(f"file '{os.path.basename(name(i))}'\nduration {1 / FPS}\n" for i in range(n))
    sys.exit(subprocess.call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", OUT + "/list.txt", "-i", "sound/deleted-day.mp3", "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", A[6]]))
gpu = A[5] if len(A) > 5 else "-"; lo, hi = (float(A[6]), float(A[7])) if len(A) > 7 else (0, END)
L = [(k, a, b) for k, (a, b) in enumerate(LIST) if b > lo and a < hi]; t0 = time.time(); done = bad = 0; os.environ.setdefault("CINE_MORE", "60"); os.environ.setdefault("CINE_SIZE", "83")   # the 3D picture is made at 83 % and enlarged: a third less work, no visible loss. Words stay in full size
def run(cmd, log, lock):   # a step of the work; shows the others that this shot is taken
    p = subprocess.Popen(cmd, stdout=open(log, "a"), stderr=subprocess.STDOUT)
    try:
        while p.poll() is None: time.sleep(.5); os.path.exists(lock) and os.utime(lock)
        return p.returncode
    except KeyboardInterrupt: p.terminate(); p.wait(); raise
for k, a, b in L:
    lock = f"{OUT}/shot{k}.lock"; tmp = f"{OUT}/tmp{k}"; log = f"{OUT}/shot{k}.log"; m = todo(a, b)
    if not m: continue
    if os.path.exists(lock) and time.time() - os.path.getmtime(lock) > 60: os.remove(lock)   # left over from a stop
    try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
    except FileExistsError: continue   # another worker is on it
    try:
        shutil.rmtree(tmp, ignore_errors=True); os.path.exists(log) and os.remove(log); r = run(["node", "cine/dump.js", "all", tmp, "range", str(a), str(b), str(FPS)], log, lock)
        if r == 0:
            r = 75
            while r == 75: r = run([sys.executable, "-u", "cine/film.py", tmp, OUT, str(W), str(H), str(SM), "0/1", gpu], log, lock)
    except KeyboardInterrupt: shutil.rmtree(tmp, ignore_errors=True); os.path.exists(lock) and os.remove(lock); print("Stopped. Start it again to go on."); sys.exit(0)
    shutil.rmtree(tmp, ignore_errors=True); os.path.exists(lock) and os.remove(lock); left = len(todo(a, b)); done += len(m) - left; s = (time.time() - t0) / max(1, done); left = max(left, 0); rest = sum(len(todo(x, y)) for _, x, y in L)
    print(f"shot {k + 1} of {len(LIST)}: {'ok' if not left else str(left) + ' pictures FAILED, see ' + OUT + '/shot' + str(k) + '.log'} | {s:.1f} s for a picture | {rest} pictures left", flush=True)
    bad = bad + 1 if left else 0
    if bad == 3: print("Three shots in a row failed, so I stop. The end of the last report:\n" + open(log, errors="ignore").read()[-1200:]); sys.exit(1)
