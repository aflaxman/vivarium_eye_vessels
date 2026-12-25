"""One scan of a kept network taken apart before its deep slab is composed, so that other rules of the removal can be tried in no time: flow, tail, noise, what lies above, the feet: python cam_lab.py keep PATTERN OUT EYES WORKER WORKERS"""
import os, sys, pickle, json, time
WT="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; os.environ["LOOK2_SRC"]=WT; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p",WT,"/dev/shm/look2"]
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from vivarium_eye_vessels.octa import presets, compose, acquire
from vivarium_eye_vessels.octa.randomise import Acquisition
def scene(net,cam):
    from whole_camera import scene_of
    return scene_of(net,cam)
def keep(net,seed,cam=None):
    cam=cam or presets.preset("plex_3mm_matched",foot_grey=(.03,80.0)); got={}; old_c,old_l,old_p=compose.composed,compose.lost_to_removal,acquire.processed
    def c(flow,tail,noise,rule,residue,unit,lost=None):
        if rule.removal: got.update(flow=flow/unit,tail=tail/unit,noise=noise/unit,gain=rule.gain,unit=unit)
        return old_c(flow,tail,noise,rule,residue,unit,lost)
    def l(above,loss,unit,power=1.0): got["a"]=np.minimum(np.asarray(above)/unit,1.0); got["above"]=np.asarray(above)/unit; return old_l(above,loss,unit,power)
    def p(picture,display,processing,pitch,grey=None):
        if display.local_background==cam.removal_background: got.update(display=display,processing=processing,pitch=pitch)
        return old_p(picture,display,processing,pitch,grey)
    compose.composed,compose.lost_to_removal,acquire.processed=c,l,p
    try: sc=scene(net,cam); shot=acquire.acquire(sc,seed,Acquisition(),slabs=("superficial","deep"))
    finally: compose.composed,compose.lost_to_removal,acquire.processed=old_c,old_l,old_p
    d=cam.display; got.update(G=np.asarray(compose.grey_at_feet(sc,"deep"))/.03,feet=np.array(sc.slabs["deep"].feet),white=shot.record["white"],black=d.black,gamma=d.gamma,levels=d.levels,pixels=cam.export_pixels,jpeg=d.jpeg_quality,sup=shot.images["superficial"]); got={k:(v.astype(np.float32) if isinstance(v,np.ndarray) and v.dtype==np.float64 else v) for k,v in got.items()}; return got
def feet_map(k,um):
    n=k["flow"].shape[0]; at=(np.arange(n)+.5)*4+32; o=np.zeros((n,n))
    for c,r in k["feet"]: o+=np.exp(-((at[:,None]-r)**2+(at[None,:]-c)**2)/(2*(um/2.5)**2))
    return o
def shown(k,loss=(.5,1.),noise_loss=None,residue=.112,grey=(0.,1.),by_noise=(0.,1.),feet=(0.,80.),feet_noise=(0.,80.),noise=1.,background=None,white=1.):
    """loss (amount, power) of the flow, noise_loss the same of the noise (None: as the flow); grey (V, power) smooth; by_noise (k, power): the noise is so much stronger under a vessel above; feet (V, um) smooth, laid on after the backgrounds; feet_noise (k, um): the noise is so much stronger about a foot"""
    import dataclasses
    from numbers14 import as_print
    a=k["a"].astype(float); lf=1-loss[0]*a**loss[1]; nl=loss if noise_loss is None else noise_loss; ln=1-nl[0]*a**nl[1]; F=k["flow"].astype(float); T=k["tail"].astype(float); N=k["noise"].astype(float)*noise*ln
    if by_noise[0]: N=N*(1+by_noise[0]*a**by_noise[1])
    if feet_noise[0]: N=N*(1+feet_noise[0]*np.minimum(feet_map(k,feet_noise[1]),1.5))
    own=k["gain"]*F*lf*(F>residue*T); pic=np.maximum.reduce([own,residue*T,N])+grey[0]*(a if len(grey)<3 else np.minimum(k['above'].astype(float),grey[2]))**grey[1]; veil=feet[0]*feet_map(k,feet[1]) if feet[0] else None; disp=k["display"] if background is None else dataclasses.replace(k["display"],local_background=background)
    r=acquire.processed(pic,disp,k["processing"],k["pitch"],veil); e=acquire.exported(acquire.grey_levels(r,k["black"],k["white"]*white,k["gamma"],k["levels"]),k["pixels"],k["jpeg"]); return e,as_print(e)
if __name__=="__main__" and sys.argv[1]=="keep":
    pat,out,eyes,w,n=sys.argv[2],Path(sys.argv[3]),sys.argv[4].split(","),int(sys.argv[5]),int(sys.argv[6]); out.mkdir(exist_ok=True)
    for i,e in enumerate(eyes):
        if i%n!=w: continue
        t=time.time(); pickle.dump(keep(pickle.load(open(pat.replace("*",e),"rb")),7000+int(e)),open(out/f"{e}.pkl","wb"),protocol=4); print(e,round(time.time()-t,1),flush=True)
if __name__=="__main__" and sys.argv[1]=="keepmod":
    def changed(net,c,e):
        nodes,seg,meta,grid=net; seg=seg.copy(); L2=((seg["bed"]==2)&seg["role"].isin((7,9))).to_numpy()
        if c.get("drop2"): seg=seg[~L2].reset_index(drop=True)
        elif "gain2" in c: r=seg["radius"].to_numpy(float).copy(); r[L2]*=c["gain2"]; seg["radius"]=r
        return nodes,seg,meta,grid
    pat,out,eyes,w,n,c=sys.argv[2],Path(sys.argv[3]),sys.argv[4].split(","),int(sys.argv[5]),int(sys.argv[6]),json.loads(sys.argv[7]); out.mkdir(exist_ok=True)
    for i,e in enumerate(eyes):
        if i%n!=w: continue
        pickle.dump(keep(changed(pickle.load(open(pat.replace("*",e),"rb")),c,e),7000+int(e)),open(out/f"{e}.pkl","wb"),protocol=4); print(e,flush=True)
