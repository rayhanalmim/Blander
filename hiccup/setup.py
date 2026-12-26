"""Everything film 2 needs, into one folder (about 4 GB). python hiccup/setup.py FOLDER      Can be stopped and started again.
Afterwards set HIC_DATA=FOLDER and use hiccup/make.py."""
import sys, os, subprocess, shutil
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.abspath(sys.argv[1]); os.makedirs(D + "/sky", exist_ok=True); names = open(H + "/models.txt").read().split(); bad = []
def run(*a): return subprocess.call([sys.executable, *a])
run(H + "/get_models.py", D + "/ph", "1k", *names)
miss = [n for n in names if not os.path.exists(f"{D}/ph/{n}/ok")]
if miss: bad.append(f"models missing: {miss}")
run(H + "/get_people.py", D)
for n, w in (("galaxy", 3000), ("hole", 2560)):
    f = f"{D}/sky/{n}.npy"
    if not os.path.exists(f): run(H + "/sky.py", n, f"{D}/sky/new_{n}.png", str(w)); t = f"{D}/sky/new_{n}.npy"; os.path.exists(t) and os.replace(t, f)
    if not os.path.exists(f): bad.append(n + " picture missing")
if not os.path.exists(D + "/mpfb.zip") or not os.path.isdir(D + "/bcfg/extensions/.user/user_default/mpfb/data/skins"): bad.append("people missing")
for t in ("node", "ffmpeg"):
    if not shutil.which(t): bad.append(t + " is not installed")
print("NOT READY: " + "; ".join(bad) + ". Start me again." if bad else "READY. Now set HIC_DATA=" + D); sys.exit(bool(bad))
