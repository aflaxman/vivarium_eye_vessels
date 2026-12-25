"""Is the excess of horizontal structure the scan's or the vessels'? Pictures of the fields and of the same fields turned by 90 degrees (the layers are not turned). python turned.py SETTINGS OUT"""
import sys,json; A=sys.argv; sys.argv=[A[0],"P4","/dev/null","/tmp/x","0"]; sys.path[:0]=["/dev/shm/look2"]
from cal import *
import cal
from PIL import Image
def job(a):
    e,t,x,out=a
    from cal4 import settings
    from whole_camera import camera_of,pictures; from numbers14 import as_print
    s=settings(x); s={k:v for k,v in s.items() if not k.startswith("shape.") and k not in ("cap","spread")}; nd_,sg,meta,grid=cal._net("P4",e,{}); nd_=nd_.copy(); cx,cy=meta["field"]["centre"]; X,Y=nd_.x.to_numpy()-cx,nd_.y.to_numpy()-cy
    if t: nd_["x"],nd_["y"]=cx-Y,cy+X
    p=pictures((nd_,sg,meta,grid),camera_of(s),7000+e); n="T" if t else "S"; Image.fromarray(as_print(p["superficial"])).save(f"{out}/{n}_{e}_superficial.png"); Image.fromarray(as_print(p["deep"])).save(f"{out}/{n}_{e}_deep.png"); return e
if __name__=="__main__":
    os.makedirs(A[2],exist_ok=True); x=json.load(open(A[1]))
    with ProcessPoolExecutor(3) as pool: print(list(pool.map(job,[(e,t,x,A[2]) for e in (2001,2005,6001) for t in (0,1)])))
