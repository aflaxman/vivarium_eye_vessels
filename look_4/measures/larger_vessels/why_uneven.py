"""Where the coarse unevenness of the deep pictures comes from: the same kept network with parts of it or of the camera taken out. python why_uneven.py OUT EYES PROCESSES"""
import os, sys, json, pickle, time
os.environ["LOOK2_SRC"]=os.environ.get("LOOK2_SRC","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"); L="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0]=[L,os.environ["LOOK2_SRC"],"/dev/shm/look2"]
from whole_camera import camera_of, pictures
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
O,EYES,W=Path(sys.argv[1]),sys.argv[2].split(","),int(sys.argv[3])
def drop(net,keep): nd,sg,m,g=net; return nd,sg[keep(sg)].reset_index(drop=True),m,g
def even(net): nd,sg,m,g=net; sg=sg.copy(); k=(sg.bed==3)&(sg.role==7); sg.loc[k,"radius"]=float(sg.radius[k].median()); return nd,sg,m,g
def thin_crowns(net): nd,sg,m,g=net; sg=sg.copy(); k=(sg.bed==3)&(sg.role!=7); sg.loc[k,"radius"]=float(sg.radius[(sg.bed==3)&(sg.role==7)].median()); return nd,sg,m,g
V={"as_is":({},None),"no_loss":({"removal_loss":0.0,"removal_grey":0.0},None),"no_middle":({},lambda n:drop(n,lambda s:s.bed!=2)),"no_deep":({},lambda n:drop(n,lambda s:s.bed!=3)),"even":({},even),"thin_crowns":({},thin_crowns),"no_loss_even_no_middle":({"removal_loss":0.0,"removal_grey":0.0},lambda n:drop(thin_crowns(even(n)),lambda s:s.bed!=2))}
def eye(e):
    from numbers14 import as_print
    net=pickle.load(open(f"/dev/shm/look2/pk2/pk_{e}.pkl","rb"))
    for v,(s,f) in V.items():
        if (O/f"{v}_{e}_deep.png").exists(): continue
        p=pictures(f(net) if f else net,camera_of(s),7000+int(e),slabs=("superficial","deep")); Image.fromarray(as_print(p["deep"])).save(O/f"{v}_{e}_deep.png")
    return e
if __name__=="__main__":
    O.mkdir(exist_ok=True,parents=True); t=time.time()
    with ProcessPoolExecutor(W) as pool: print(list(pool.map(eye,EYES)),round(time.time()-t),"s")
