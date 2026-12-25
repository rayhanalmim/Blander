"""python3 tools/motionqa.py film.mp4 [fps]   finds pictures that stand still, single odd frames and blank frames"""
import sys, subprocess, numpy as np
W, H = 160, 90; f = sys.argv[1]; fps = float(sys.argv[2]) if len(sys.argv) > 2 else 24
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W}:{H}:flags=area', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(-1, H, W).astype(float)
d = np.abs(np.diff(x, axis=0)).mean((1, 2)); cuts = [i + 1 for i in range(len(d)) if d[i] > 18 and d[i] > 3 * np.median(d[max(0, i - 6):i + 7])]; print(len(x), 'frames, cuts at', [round(c / fps, 2) for c in cuts])
run = 0
for i, v in enumerate(list(d) + [99]):
    if v < .10: run += 1
    else:
        if run >= fps * .5: print(f'STILL picture {(i - run) / fps:.2f}-{i / fps:.2f} s')
        run = 0
for i in range(1, len(x) - 1):
    a, b, c = np.abs(x[i] - x[i - 1]).mean(), np.abs(x[i] - x[i + 1]).mean(), np.abs(x[i + 1] - x[i - 1]).mean()
    if min(a, b) > 6 and c < .35 * min(a, b): print(f'ODD frame at {i / fps:.2f} s')
for i, y in enumerate(x):
    if y.std() < 2: print(f'BLANK at {i / fps:.2f} s'); 
