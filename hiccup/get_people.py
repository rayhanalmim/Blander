"""Loads the tool that builds people (MPFB, GPL, only used as a tool) and the CC0 clothes, hair and skins for it. python hiccup/get_people.py folder
Makes folder/mpfb.zip and folder/bcfg. Only packs that are marked CC0 are on the list. Can be started again: what is there is kept."""
import os, sys, io, zipfile, urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
D = os.path.abspath(sys.argv[1]); os.makedirs(D, exist_ok=True); B = "https://files.makehumancommunity.org/"; DATA = os.path.join(D, "bcfg/extensions/.user/user_default/mpfb/data"); os.makedirs(DATA, exist_ok=True); os.makedirs(D + "/zips", exist_ok=True)
PACKS = {"makehuman_system_assets": "asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip", "faceunits01": "functional/faceunits01.zip", **{p: f"asset_packs/{p}/{p}_cc0.zip" for p in "skins01 skins02 shirts01 pants01 hair01 shoes01 suits02 hats01 hats02 dress01".split()}}
def get(url, f):
    if not os.path.exists(f):
        with u.urlopen(u.Request(url, headers={"User-Agent": "film-tool"}), timeout=120) as r, open(f + ".part", "wb") as o:
            while b := r.read(1 << 20): o.write(b)
        os.replace(f + ".part", f)
    return f
def out(z, to):   # only inside the folder
    for n in z.namelist(): assert os.path.abspath(os.path.join(to, n)).startswith(os.path.abspath(to)), n
    z.extractall(to)
def one(p):
    try: out(zipfile.ZipFile(get(B + PACKS[p], f"{D}/zips/{p}.zip")), DATA); return p, "ok"
    except Exception as e: return p, repr(e)[:120]
if not os.path.exists(D + "/mpfb.zip"):
    z = zipfile.ZipFile(get("https://codeload.github.com/makehumancommunity/mpfb2/zip/refs/heads/master", D + "/zips/mpfb2.zip"))
    with zipfile.ZipFile(D + "/mpfb.part", "w", zipfile.ZIP_DEFLATED) as o: [o.writestr(n.split("/src/mpfb/", 1)[1], z.read(n)) for n in z.namelist() if "/src/mpfb/" in n and not n.endswith("/")]
    os.replace(D + "/mpfb.part", D + "/mpfb.zip"); print("tool ok")
with T(4) as t: [print(*r, flush=True) for r in t.map(one, PACKS)]
