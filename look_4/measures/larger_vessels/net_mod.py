"""Kept networks with other lumens of the two deeper beds, photographed with a rule of cam_lab: python net_mod.py VARIANTS.json CAMERA OUT_PREFIX EYES WORKER WORKERS   (VARIANTS {name: {"mid_patch": [sd, short, long, least, most], "mid_edge": [mm, fade], "mid_gain": f, "deep_patch": [...], "net": PATTERN}}; CAMERA a name in cf3.json)"""
import sys, json, pickle, time; sys.path[:0]=["/dev/shm/look2"]
import cam_lab, numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
from numbers14 import as_print
def noise(seed,x,y,short,long):
    r=np.random.default_rng(seed); n=48; w=np.exp(r.uniform(np.log(short),np.log(long),n)); t=r.uniform(0,2*np.pi,n); p=r.uniform(0,2*np.pi,n); z=np.zeros(len(x))
    for i in range(n): z+=np.cos(2*np.pi*(x*np.cos(t[i])+y*np.sin(t[i]))/w[i]+p[i])
    return z*np.sqrt(2/n)
def modified(net,v,e):
    nodes,seg,meta,grid=net; seg=seg.copy(); X=nodes[["x","y"]].to_numpy(float); m=(X[seg["a"].to_numpy()]+X[seg["b"].to_numpy()])/2; role,bed=seg["role"].to_numpy(),seg["bed"].to_numpy(); r=seg["radius"].to_numpy(float).copy(); L2=(bed==2)&((role==7)|(role==9)); L3=(bed==3)&((role==7)|(role==9)|(role==3)); keep=np.ones(len(seg),bool)
    if "mid_gain" in v: r[L2]*=v["mid_gain"]
    if "mid_patch" in v: s,a,b,lo,hi=v["mid_patch"]; r[L2]*=np.clip(np.exp(s*noise([int(e),2],m[L2,0],m[L2,1],a,b)),lo,hi)
    if "deep_patch" in v: s,a,b,lo,hi=v["deep_patch"]; r[L3]*=np.clip(np.exp(s*noise([int(e),3],m[L3,0],m[L3,1],a,b)),lo,hi)
    if "mid_edge" in v:
        mm,fade=v["mid_edge"]; ends=X[np.unique(np.r_[seg["a"].to_numpy()[L3],seg["b"].to_numpy()[L3]])]; cx,cy=0.,0.; n=400; g=np.zeros((n,n),bool); q=np.floor((ends+2.)/.01).astype(int); q=q[((q>=0)&(q<n)).all(1)]; g[q[:,1],q[:,0]]=True; full=nd.binary_closing(g,iterations=8); lab,_=nd.label(~full); hole=lab==lab[200,200]; d=nd.distance_transform_edt(~hole)*.01; p=np.clip(np.floor((m[L2]+2.)/.01).astype(int),0,n-1); r[L2]*=np.clip((d[p[:,1],p[:,0]]-mm)/fade,0.02,1.)
    seg["radius"]=np.maximum(r,2e-5).astype(seg["radius"].dtype); return nodes,seg,meta,grid
if __name__=="__main__":
    V,C=json.load(open(sys.argv[1])),json.load(open("/dev/shm/look2/cf3.json"))[sys.argv[2]]; C={a:tuple(b) if isinstance(b,list) else b for a,b in C.items()}; eyes=sys.argv[4].split(","); w,n=int(sys.argv[5]),int(sys.argv[6]); jobs=[(e,k) for e in eyes for k in V]
    for i,(e,k) in enumerate(jobs):
        if i%n!=w: continue
        f=Path(sys.argv[3]+k); f.mkdir(exist_ok=True)
        if (f/f"pk_{e}_deep.png").exists(): continue
        t=time.time(); v=dict(V[k]); net=pickle.load(open(v.pop("net","/dev/shm/look2/c1/C1_*.pkl").replace("*",e),"rb")); kept=cam_lab.keep(modified(net,v,e) if v else net,7000+int(e)); a,b=cam_lab.shown(kept,**C); Image.fromarray(a).save(f/f"pk_{e}_deep.export.png"); Image.fromarray(b).save(f/f"pk_{e}_deep.png"); Image.fromarray(kept["sup"]).save(f/f"pk_{e}.export.png"); Image.fromarray(as_print(kept["sup"])).save(f/f"pk_{e}.png"); print(k,e,round(time.time()-t),"s",flush=True)
