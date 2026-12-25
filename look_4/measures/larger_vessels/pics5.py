"""Pictures of settings with the camera of camera2.py: python pics5.py VERSIONS.json OUT EYES PROCESSES   (name -> {"base", "x": file or settings, "set": {...}})"""
import sys,json; A=list(sys.argv); sys.path[:0]=["/dev/shm/look2"]
import cal5
from cal5 import *
from PIL import Image
def one(a):
    v,d,e,out=a; x=d["x"]; x=json.load(open(x)) if isinstance(x,str) else dict(x); x.update(d.get("set",{})); s=settings({k:float(q) for k,q in x.items() if k in P}); s.update(d.get("camera",{})); b=d["base"]
    if b not in cal.BASES: cal.BASES[b]=b
    p=picture5(s,b,int(e),seed=d.get("seed")); [Image.fromarray(q).save(f"{out}/{v}_{e}_{n}.png") for q,n in zip(p,("superficial","deep"))]; return f"{v} {e}"
if __name__=="__main__":
    V=json.load(open(A[1])); os.makedirs(A[2],exist_ok=True)
    with ProcessPoolExecutor(int(A[4])) as pool: print(", ".join(pool.map(one,[(v,d,e,A[2]) for v,d in V.items() for e in A[3].split(",")])))
