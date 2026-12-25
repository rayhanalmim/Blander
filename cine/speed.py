# How long would the whole film take on this computer? Draws two pictures of eight kinds of places in full size and counts. Changes nothing else.
#   python cine/speed.py [OPTIX or CUDA, - for no card] [width height samples]
import sys, os, re, json, subprocess, shutil, time
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.dirname(HERE)); A = sys.argv[1:]; GPU = A[0] if A else "OPTIX"; W, H, SM = (A[1:4] if len(A) > 3 else ("1920", "1080", "32"))
PLACES = {"storm": [2.85, 129.9], "camp": [7.65, 177.8], "day": [30.97], "room": [122.0, 198.2], "cave": [257.0], "night": [167.99], "evening": [435.94]}; SECONDS = {"camp": 82.6, "day": 65.6, "room": 148.5, "evening": 39.9, "night": 26.7, "storm": 80.8, "cave": 47.0}   # how much of the film is in each place
TMP, OUT = "film/frames/speed-data", "film/frames/speed"; shutil.rmtree(TMP, ignore_errors=True); shutil.rmtree(OUT, ignore_errors=True)
def frames(t): i = round(t * 24); return [f"{(i + k) / 24 + 1e-4:.4f}" for k in (0, 1)]
T = [x for L in PLACES.values() for t in L for x in frames(t)]; print("1 of 2: reading the scenes ...", flush=True)
if subprocess.call(["node", "cine/dump.js", "all", TMP, *T]): sys.exit("The scenes could not be read (is playwright installed?)")
print("2 of 2: drawing", len(T), "pictures ...", flush=True); os.makedirs(OUT, exist_ok=True); log = OUT + "/log.txt"; p = subprocess.Popen([sys.executable, "-u", "cine/film.py", TMP, OUT, W, H, SM, "0/1", GPU], stdout=open(log, "w"), stderr=subprocess.STDOUT); top = 0; seen = 0
R = lambda: [(float(a), float(b), float(c)) for a, b, c in re.findall(r"^([\d.]+) shot \d+ \w+ set ([\d.]+)s, light ([\d.]+)s", open(log, errors="ignore").read(), re.M)]
while p.poll() is None:
    time.sleep(1)
    try: top = max(top, int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split()[0]))
    except Exception: pass
    for r in R()[seen:]: seen += 1; print(f"  picture {seen} of {len(T)}: {r[1] + r[2]:.1f} s", flush=True)
r = R()
if p.returncode or len(r) < len(T): print(open(log, errors="ignore").read()[-1500:]); sys.exit("It did not finish. Send me the lines above.")
tot = 0; print("\nRESULT", W, "x", H, SM, "samples", GPU)
for k, L in PLACES.items():
    s = [b + c for t in L for a, b, c in r if abs(a - float(frames(t)[1])) < .011]; m = sum(s) / len(s); tot += m * SECONDS[k] * 24; print(f"  {k:8s} {m:6.1f} s for a picture")   # the second picture of each place: the first one also builds the place
print(f"  WHOLE FILM: about {tot / 3600:.0f} hours" + (f", most card memory used: {top} MB" if top else "")); print("  The pictures are in", OUT); shutil.rmtree(TMP, ignore_errors=True)
