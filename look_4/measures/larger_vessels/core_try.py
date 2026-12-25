"""What makes the centre of a gathering place bright: kept networks with the rising venule or the first part of the arms thinner: python core_try.py EYES WORKER WORKERS HOW;HOW"""
import sys, pickle, json, os; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, cam_lab2, net_mod; from whole_camera import scene_of
from PIL import Image
import hub_core
from haze_get import get
SHOW=dict(feet=(.021,90.),background=(.831,14.),loss=.47,grey=.065,grey_rise=80.,noise=(.0155,0.,.012),corr=(.74,.56))
def net_of(net,e,how):
    nodes,seg,meta,grid=net_mod.modified(net,{"mid_gain":.75,"deep_patch":[0.,.4,1.6,1.3,1.3]},e); seg=seg.copy(); role,bed=seg["role"].to_numpy(),seg["bed"].to_numpy(); r=seg["radius"].to_numpy(float).copy(); X=nodes[["x","y"]].to_numpy(float); a,b=seg["a"].to_numpy(),seg["b"].to_numpy(); m=(X[a]+X[b])/2
    crown=(bed==3)&(role==3); rise=(role==5)
    # feet: nodes where a rising venule meets a crown
    at=np.intersect1d(np.r_[a[crown],b[crown]],np.r_[a[rise],b[rise]]); F=X[at]; d=np.full(len(seg),9.); 
    from scipy.spatial import cKDTree
    d=cKDTree(F).query(m)[0]
    for w in how.split(","):
        w=w.split()
        if w[0]=="rise": r[rise&(d<.03)]*=float(w[1])
        if w[0]=="arms": near=crown&(d<.05); r[near]*=1-(1-float(w[1]))*np.exp(-(d[near]/.03)**2)
    seg["radius"]=np.maximum(r,2e-5).astype(seg["radius"].dtype); return (nodes,seg,meta,grid),len(F)
if __name__=="__main__":
    T="/dev/shm/look2/ct"; os.makedirs(T,exist_ok=True); jobs=[(e,h) for e in sys.argv[1].split(",") for h in sys.argv[4].split(";")]; w,n=int(sys.argv[2]),int(sys.argv[3])
    for i,(e,h) in enumerate(jobs):
        if i%n!=w: continue
        net=pickle.load(open(f"/dev/shm/look2/c1/C1_{e}.pkl","rb")); q,c=net_of(net,e,h); k=cam_lab2.keep(q,7000+int(e)); k["gain"]*=1.3**-1.05; show=dict(SHOW)
        if "nofeet" in h: show["feet"]=(1e-9,90.)
        _,b=cam_lab2.shown(k,**show); p=f"{T}/{h.replace(' ','_')}_{e}_deep.png"; Image.fromarray(b).save(p); print(json.dumps([h,e,c,[round(float(x),3) for x in hub_core.row(k["sup"] if k["sup"].shape==(300,300) else np.asarray(cam_lab2.presets and __import__('numbers14').as_print(k["sup"])),b)]]),flush=True)
