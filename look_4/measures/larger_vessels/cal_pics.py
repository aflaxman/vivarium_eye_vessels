"""Pictures of settings: python cal_pics.py VERSIONS.json OUT EYES PROCESSES   (VERSIONS: name -> {"base": prefix of nets or a name of cal.BASES, "x": settings as cal_run.py keeps them (or a file with them), "set": {changes}, "fill": {...}})"""
import sys,json; A=sys.argv; sys.argv=[A[0],"C3","/dev/null","/tmp/x","0"]; sys.path[:0]=["/dev/shm/look2"]
from cal import *
import cal
from PIL import Image
def job(a):
    v,d,e,out=a
    from cal_run import settings,P
    from pathlib import Path
    O=Path(out); 
    if (O/f"{v}_{e}_deep.png").exists(): return f"{v} {e} there"
    x=d["x"]; x=json.load(open(x)) if isinstance(x,str) else dict(x); fill=x.pop("fill",None); x.update(d.get("set",{})); s=settings(x)
    if d.get("fill",fill): s["fill"]=d.get("fill",fill)
    if d.get("up") is not None: s["slabs.superficial.bottom"]=["IPL_INL",d["up"]]; s["noise.0.bottom"]=["IPL_INL",d["up"]]
    b=d["base"]
    if b not in cal.BASES: cal.BASES[b]=b
    sup,deep=picture(s,b,e); Image.fromarray(sup).save(O/f"{v}_{e}_superficial.png"); Image.fromarray(deep).save(O/f"{v}_{e}_deep.png"); return f"{v} {e}"
if __name__=="__main__":
    V=json.load(open(A[1])); os.makedirs(A[2],exist_ok=True)
    with ProcessPoolExecutor(int(A[4])) as pool: print(", ".join(pool.map(job,[(v,d,e,A[2]) for v,d in V.items() for e in A[3].split(",")])))
