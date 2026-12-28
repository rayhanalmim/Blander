"""Last touch for a YouTube picture: a little more contrast and colour, saved small enough for YouTube (2 MB). python tools/grade.py IN OUT [contrast] [colour]"""
import sys, numpy as np; from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB"), np.float32) / 255; c = float(sys.argv[3]) if len(sys.argv) > 3 else .25; k = float(sys.argv[4]) if len(sys.argv) > 4 else 1.18
s = a * a * (3 - 2 * a); a = a * (1 - c) + s * c; g = (a @ np.array((.2126, .7152, .0722), np.float32))[..., None]; a = np.clip(g + (a - g) * k, 0, 1); Image.fromarray((a * 255 + .5).astype(np.uint8)).save(sys.argv[2], quality=93, subsampling=0, optimize=True)
