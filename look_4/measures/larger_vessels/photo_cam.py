"""Kept networks photographed by the package as WT holds it with other numbers of the camera: python photo_cam.py CAMS.json OUT_PREFIX EYES WORKER WORKERS   (CAMS {name: {"net": {..as in net_mod..}, "smooth": [across rows, along rows], "grey_rise": um, "loss_rise": um, "grey_power": p, "noise.1.scale": .., "removal_loss": ..}})"""
import os, sys, json, pickle, time, dataclasses
WT="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; os.environ["LOOK2_SRC"]=WT; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p",WT,"/dev/shm/look2"]
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from vivarium_eye_vessels.octa import presets, acquire, compose
from vivarium_eye_vessels.octa.randomise import Acquisition
assert presets.__file__.startswith(WT), presets.__file__
OLD=(acquire.merged,compose.lost_to_removal,compose.grey_of_removal)
def camera(c,base="plex_3mm_matched"):
    d=presets.PRESETS[base]
    for k,v in c.items():
        if k in ("net","smooth","grey_rise","loss_rise","grey_power","seed"): continue
        v=tuple(v) if isinstance(v,list) else v; p=k.split(".")
        if len(p)==1: d=dataclasses.replace(d,**{k:v})
        elif p[0]=="noise": z=list(d.noise); z[int(p[1])]=dataclasses.replace(z[int(p[1])],**{p[2]:v}); d=dataclasses.replace(d,noise=tuple(z))
        elif p[0]=="slabs": s=dict(d.slabs); s[p[1]]=dataclasses.replace(s[p[1]],**{p[2]:v}); d=dataclasses.replace(d,slabs=s)
        else: d=dataclasses.replace(d,**{p[0]:dataclasses.replace(getattr(d,p[0]),**{p[1]:v})})
    return d
def shot(net,c,seed):
    from whole_camera import scene_of
    cam=camera(c); sc=scene_of(net,cam); s=c.get("smooth"); w=lambda rise: 1. if not rise else np.expm1(-compose._widest_at_a_scans(sc.grid,compose._calibre_above(sc,"deep"),None).astype(float)/rise)/np.expm1(-35./rise)
    if s:
        def m(volumes,smooth): a=sum(np.asarray(v,float) for v in volumes)/len(volumes); return nd.gaussian_filter(a,tuple(s),mode="nearest")
        acquire.merged=m
    lr,gr,gp=c.get("loss_rise",0),c.get("grey_rise",0),c.get("grey_power",1.); wl,wg=w(lr),w(gr)
    compose.lost_to_removal=lambda above,loss,unit: loss*np.minimum(above/unit*np.minimum(wl,1.),1.)
    compose.grey_of_removal=lambda above,grey,unit: grey*(above/unit*wg)**gp
    try: return acquire.acquire(sc,seed,Acquisition(),slabs=("superficial","deep"))
    finally: acquire.merged,compose.lost_to_removal,compose.grey_of_removal=OLD
def network_of(c,e):
    from net_mod import modified
    v=dict(c.get("net",{"mid_gain":.75})); net=pickle.load(open(v.pop("net","/dev/shm/look2/c1/C1_*.pkl").replace("*",e),"rb")); return modified(net,v,e) if v else net
if __name__=="__main__":
    from numbers14 import as_print
    V=json.load(open(sys.argv[1])); eyes=sys.argv[3].split(","); w,n=int(sys.argv[4]),int(sys.argv[5])
    for i,(e,k) in enumerate([(e,k) for e in eyes for k in V]):
        if i%n!=w: continue
        f=Path(sys.argv[2]+k); f.mkdir(exist_ok=True)
        if (f/f"pk_{e}_deep.png").exists(): continue
        t=time.time(); s=shot(network_of(V[k],e),V[k],7000+int(e))
        for q,x in (("superficial",""),("deep","_deep")): a=s.images[q]; Image.fromarray(a).save(f/f"pk_{e}{x}.export.png"); Image.fromarray(as_print(a)).save(f/f"pk_{e}{x}.png")
        print(k,e,round(time.time()-t),"s",flush=True)
