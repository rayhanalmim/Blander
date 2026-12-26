"""Loads the free (CC0) scanned models from Poly Haven. python hiccup/get_models.py folder 1k name name ..."""
import json,sys,os,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
D,R=sys.argv[1:3]
def get(url): return u.urlopen(u.Request(url,headers={"User-Agent":"film-tool"}),timeout=60).read()
def one(n):
    try:
        d=f"{D}/{n}"
        if os.path.exists(d+"/ok"): return n,'have'
        f=json.loads(get("https://api.polyhaven.com/files/"+n))["gltf"][R]["gltf"]; os.makedirs(d,exist_ok=True); s=0
        for p,q in [(f"{n}.gltf",f)]+list(f["include"].items()):
            p=os.path.normpath(os.path.join(d,p)); assert p.startswith(d); os.makedirs(os.path.dirname(p),exist_ok=True); b=get(q["url"]); s+=len(b); open(p,"wb").write(b)
        open(d+"/ok","w"); return n,s//1024
    except Exception as e: return n,repr(e)[:90]
with T(6) as p:
    for r in p.map(one,sys.argv[3:]): print(*r)
