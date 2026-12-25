"""What breaks the lines of a deep picture: one kept network photographed without one thing at a time, and how far lines go on: python why_broken.py EYES WORKER WORKERS"""
import sys, pickle, json, dataclasses, copy; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, cam_lab2, net_mod
from vivarium_eye_vessels.octa import presets
import scatter
from PIL import Image
import beads, follow
from haze_get import get
scatter.REF=beads.grey(beads.SPEC["greys"])
CAM=presets.PRESETS["plex_3mm_matched"]; R4=json.load(open("/dev/shm/look2/lp2.json")) if False else None
SHOW=dict(feet=(.021,90.),background=(.831,14.),loss=.47,grey=.065,grey_rise=80.,noise=(.0155,0.,.012),corr=(.74,.56))
def nets(net,e,how):
    if how=="even": 
        nodes,seg,meta,grid=net_mod.modified(net,{"mid_gain":.75},e); seg=seg.copy(); role,bed=seg["role"].to_numpy(),seg["bed"].to_numpy(); r=seg["radius"].to_numpy(float).copy(); m=(bed==3)&(role==7); r[m]=np.median(r[m]); seg["radius"]=r.astype(seg["radius"].dtype); return nodes,seg,meta,grid
    if how.startswith("wider"): f=float(how.split()[1]); return net_mod.modified(net,{"mid_gain":.75*(f if "all" in how else 1.),"deep_patch":[0.,.4,1.6,f,f]},e)
    if how=="no middle bed": return net_mod.modified(net,{"mid_gain":.05},e)
    return net_mod.modified(net,{"mid_gain":.75},e)
def cam(how):
    if how=="no gaps": return dataclasses.replace(CAM,gaps=None)
    if how=="no speckle": return dataclasses.replace(CAM,speckle_cv=0.001)
    if how=="half speckle": return dataclasses.replace(CAM,speckle_cv=CAM.speckle_cv/2)
    c=CAM
    for w in how.split(","):
        w=w.split()
        if w[0]=="speckle": c=dataclasses.replace(c,speckle_cv=CAM.speckle_cv*float(w[1]))
        if w[0]=="looks": c=dataclasses.replace(c,gaps=dataclasses.replace(c.gaps,looks=c.gaps.looks/float(w[1])))
        if w[0]=="left": c=dataclasses.replace(c,gaps=dataclasses.replace(c.gaps,left=float(w[1])))
    return c
def show(how):
    s=dict(SHOW)
    if how=="no noise": s["noise"]=(1e-6,0.,0.)
    if how=="deep smooth .8": s["deep_smooth"]=.8
    if how=="no loss": s["loss"]=0.
    if how=="no grey": s["grey"]=1e-9
    if how=="no background": s["background"]=(0.,14.)
    return s
eyes=sys.argv[1].split(","); w,n=int(sys.argv[2]),int(sys.argv[3]); T="/dev/shm/look2/wb"; import os; os.makedirs(T,exist_ok=True)
HOW=sys.argv[4].split(";"); jobs=[(e,h) for e in eyes for h in HOW]; kept={}
for i,(e,h) in enumerate(jobs):
    if i%n!=w: continue
    net=pickle.load(open(f"/dev/shm/look2/c1/C1_{e}.pkl","rb")); k=cam_lab2.keep(nets(net,e,h),7000+int(e),cam(h)); k['gain']=k['gain']*(float(h.split()[1])**-1.05 if h.startswith('wider') and 'same' not in h else 1.); _,b=cam_lab2.shown(k,**show(h)); p=f"{T}/{h.replace(' ','_')}_{e}_deep.png"; Image.fromarray(b).save(p); a=beads.row(beads.g(p)); f=follow.row(get(p)); print(json.dumps([h,e,[round(float(x),4) for x in a],[round(float(x),4) for x in f]]),flush=True)
