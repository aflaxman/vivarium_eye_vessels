"""More of why_uneven.py, on filled networks: python why2.py OUT EYES PROCESSES"""
import os, sys, pickle, time, zlib
sys.argv_=sys.argv[:]; O_,E_,W_=sys.argv[1],sys.argv[2],sys.argv[3]; sys.argv=["fill_try.py","/dev/shm/look2/f2.json",O_,E_,"pk2/pk_",W_]
import runpy
G=runpy.run_path("/dev/shm/look2/fill_try.py",run_name="as_module"); filled,camera_of,pictures=G["filled"],G["camera_of"],G["pictures"]
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
O=Path(O_)
def shuffled(net):
    nd,sg,m,g=net; sg=sg.copy(); k=(sg.bed==3)&(sg.role==7); s,i=np.unique(sg.strand[k].to_numpy(),return_inverse=True); r=sg.radius[k].to_numpy(); mean=np.bincount(i,r)/np.bincount(i); f=np.random.default_rng(3).permutation(mean)/mean; sg.loc[k,"radius"]=r*f[i]; return nd,sg,m,g
def scaled(net,by):
    nd,sg,m,g=net; sg=sg.copy(); k=(sg.bed==3)&(sg.role==7); r=sg.radius[k].to_numpy(); md=np.median(r); sg.loc[k,"radius"]=md*(r/md)**by; return nd,sg,m,g
def thin_crowns(net):
    nd,sg,m,g=net; sg=sg.copy(); k=(sg.bed==3)&(sg.role!=7); sg.loc[k,"radius"]=float(sg.radius[(sg.bed==3)&(sg.role==7)].median()); return nd,sg,m,g
def no_middle(net): nd,sg,m,g=net; return nd,sg[sg.bed!=2].reset_index(drop=True),m,g
V={"P20":({},None),"shuffled":({},shuffled),"half_sd":({},lambda n:scaled(n,.5)),"thin_crowns":({},thin_crowns),"no_loss":({"removal_loss":0.0,"removal_grey":0.0},None),"no_gaps":({"gaps":None},None),"no_middle":({},no_middle),"no_noise":({"noise.0.scale":0.,"noise.0.offset":0.,"noise.0.scale_per_um":0.,"noise.1.scale":0.,"noise.1.offset":0.,"noise.1.scale_per_um":0.},None),"all":({"removal_loss":0.0,"removal_grey":0.0},lambda n:thin_crowns(scaled(shuffled(n),.5)))}
def eye(e):
    from numbers14 import as_print
    net,_,_=filled(pickle.load(open(f"/dev/shm/look2/pk2/pk_{e}.pkl","rb")),seed=zlib.crc32(e.encode()),to=20.,lumen=.5)
    for v,(s,f) in V.items():
        if (O/f"{v}_{e}_deep.png").exists(): continue
        try: p=pictures(f(net) if f else net,camera_of(s),7000+int(e),slabs=("superficial","deep"))
        except Exception as x: print(v,repr(x)[:200]); continue
        Image.fromarray(as_print(p["deep"])).save(O/f"{v}_{e}_deep.png")
    return e
if __name__=="__main__":
    O.mkdir(exist_ok=True,parents=True); t=time.time()
    for e in E_.split(","): eye(e)
    print(round(time.time()-t),"s")
