"""Writes troy/ground.js: the height of the land for the shots (python troy/ground.py)."""
import sys, os; ME = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(ME, "..", q)) for q in ("cine", "hiccup", "shadow", "pyramid", "troy")]
from land5 import *; import json
s = 6; X = np.arange(-560, 561, s); Y = np.arange(-560, 461, s); x, y = np.meshgrid(X, Y); z = np.round(gz5(x, y) * 100).astype(int)
# a fine map round the city, on the same lines as the mesh of the land (land5.landmesh), so a giant shoe meets the real ground
F = np.arange(-150, 151, 2); H = np.arange(-330, 61, 2); u, v = np.meshgrid(F, H); w = np.round(gz5(u, v) * 100).astype(int); sq = np.hypot((u - AG[0]) / 24.6, (v - AG[1]) / 16.6) < 1; w = np.where(sq, np.maximum(w, 283), w)
open(ME + "/ground.js", "w").write("// made by ground.py: height of the land in centimetres\nexport const GZ = { x0: %d, y0: %d, s: %d, nx: %d, ny: %d, z: %s };\nexport const GF = { x0: %d, y0: %d, s: 2, nx: %d, ny: %d, z: %s };\n" % (X[0], Y[0], s, len(X), len(Y), json.dumps(z.ravel().tolist(), separators=(",", ":")), F[0], H[0], len(F), len(H), json.dumps(w.ravel().tolist(), separators=(",", ":"))))
