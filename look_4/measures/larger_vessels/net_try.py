"""Deep pictures of changed networks under the camera with the grey at the rising venules: python net_try.py SETTINGS.json OUT_PREFIX EYES WORKER WORKERS   (SETTINGS {name: {"net": {...}, "haze": {...}}})"""
import os, sys, json, pickle, time; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from pathlib import Path
from PIL import Image
import haze_lab
def changed(net,c,eye):
    nodes,seg,meta,grid=net; seg=seg.copy(); role,bed,r=seg["role"].to_numpy(),seg["bed"].to_numpy(),seg["radius"].to_numpy(float).copy(); keep=np.ones(len(seg),bool); L3=(bed==3)&(role==7); A3=(bed==3)&(role==3); L2=(bed==2)&(role==7); m=np.median(r[L3])
    if "even3" in c: p,g=c["even3"]; r[L3]=g*m*(r[L3]/m)**p
    if "arms" in c: p,g=c["arms"]; r[A3]=g*m*(r[A3]/m)**p
    if "gain2" in c: r[L2]*=c["gain2"]
    if "even2" in c: p,g=c["even2"]; q=np.median(r[L2]); r[L2]=g*q*(r[L2]/q)**p
    if c.get("drop2"): keep&=~L2
    if "cap3" in c: r[L3]=np.minimum(r[L3],c["cap3"]*m); r[A3]=np.minimum(r[A3],c["cap3"]*m)
    seg["radius"]=r.astype(seg["radius"].dtype)
    if not keep.all(): seg=seg[keep].reset_index(drop=True)
    return nodes,seg,meta,grid
if __name__=="__main__":
    S,out,eyes,w,n=json.load(open(sys.argv[1])),sys.argv[2],sys.argv[3].split(","),int(sys.argv[4]),int(sys.argv[5]); jobs=[(k,e) for e in eyes for k in S]
    for i,(k,e) in enumerate(jobs):
        if i%n!=w: continue
        t=time.time(); f=Path(f"{out}{k}"); f.mkdir(exist_ok=True); net=changed(pickle.load(open(f"/dev/shm/look2/pk5/pk_{e}.pkl","rb")),S[k].get("net",{}),e); kept=haze_lab.keep(net,7000+int(e)); q=dict(S[k].get("haze",{})); g,mo,ow,lo=(q.pop(z,None) for z in ("grey","most","own","loss")); a,b=haze_lab.shown(kept,haze_lab.haze(kept,int(e),**q),g,mo,ow,lo); Image.fromarray(a).save(f/f"pk_{e}_deep.export.png"); Image.fromarray(b).save(f/f"pk_{e}_deep.png"); print(k,e,round(time.time()-t),"s",flush=True)
