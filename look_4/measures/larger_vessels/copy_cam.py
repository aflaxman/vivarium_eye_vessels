"""The same counts as copy_try.py on pictures that the package's instrument makes of kept networks with other numbers of its camera: python copy_cam.py VARIANTS.json OUT EYE,EYE NETS_PREFIX PROCESSES   (VARIANTS: name -> {place in the preset: value}); pictures stay in OUT"""
import os, sys, json, pickle, time
os.environ["LOOK2_SRC"]=os.environ.get("LOOK2_SRC","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"); L="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0]=[L,os.environ["LOOK2_SRC"],"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"]
from whole_camera import camera_of, pictures
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
V,O,EYES,N,W=json.load(open(sys.argv[1])),Path(sys.argv[2]),sys.argv[3].split(","),sys.argv[4],int(sys.argv[5])
def eye(e):
    from numbers14 import as_print
    import copy_now, dark_now, holes_where
    out=[]; net=None
    for v,s in V.items():
        f=O/f"{v}_{e}.json"
        if f.exists(): out.append((v,json.load(open(f)))); continue
        if net is None: net=pickle.load(open(f"{N}{e}.pkl","rb"))
        p=pictures(net,camera_of(s),7000+int(e)); d,u=as_print(p["deep"]),as_print(p["superficial"]); Image.fromarray(d).save(O/f"{v}_{e}_deep.png"); Image.fromarray(p["deep"]).save(O/f"{v}_{e}_deep.export.png"); Image.fromarray(u).save(O/f"{v}_{e}.png")
        r=[[float(z) for z in q] for q in (copy_now.row(d,u),dark_now.row(d),holes_where.row(d,u))]; json.dump(r,open(f,"w")); out.append((v,r))
    return out
if __name__=="__main__":
    from copy_try import shown, get, C
    import copy_now, dark_now, holes_where
    O.mkdir(exist_ok=True,parents=True); print("              corr  dim   | dark share by the upper level 0 .15 .4 .8 1.3 2.0      | median of the deep one there       | <.15  <.3   | dark circles 16 20 25   | upper at holes, holes by level .4 .8 1.3 2")
    U={"sacconi":C+"/look10_reader_kit/real/real_1.png","singer":C+"/look10_reader_kit/real/real_2.png","terheyden":C+"/controls_19/terheyden.png","zheng":C+"/controls_19/zheng.png"}; P=[]
    for q in U: d,u=get(C+f"/controls_deep/{q}.png"),get(U[q]); P.append((copy_now.row(d,u),dark_now.row(d),holes_where.row(d,u))); shown("  "+q,P[-1:])
    shown("published",P); t=time.time()
    with ProcessPoolExecutor(W) as pool: R=[x for q in pool.map(eye,EYES) for x in q]
    for v in V: shown(v,[r for n,r in R if n==v])
    print(round(time.time()-t),"s")
