"""One scan of a kept network taken apart, with the calibre above and the parts of the static noise, so that rules of the removal by calibre and other noises can be tried: python cam_lab2.py keep VARIANTS.json NAME OUT EYES WORKER WORKERS   (VARIANTS as in net_mod.py)"""
import os, sys, pickle, json, time
WT="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; os.environ["LOOK2_SRC"]=WT; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p",WT,"/dev/shm/look2"]
import dataclasses
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from vivarium_eye_vessels.octa import presets, compose, acquire
from vivarium_eye_vessels.octa.randomise import Acquisition
def keep(net,seed,cam=None):
    from whole_camera import scene_of
    cam=cam or presets.PRESETS["plex_3mm_matched"]; got={}; raw=[]; olds=(compose.composed,compose.lost_to_removal,acquire.processed,acquire.merged)
    def c(flow,tail,noise,rule,residue,unit,lost=None):
        if rule.removal: got.update(flow=flow/unit,tail=tail/unit,noise=noise/unit,gain=rule.gain,unit=unit)
        return olds[0](flow,tail,noise,rule,residue,unit,lost)
    def l(above,loss,unit): got["above"]=np.asarray(above)/unit; return olds[1](above,loss,unit)
    def p(picture,display,processing,pitch,grey=None):
        if display.local_background==cam.removal_background: got.update(display=display,processing=processing,pitch=pitch)
        return olds[2](picture,display,processing,pitch,grey)
    def g(volumes,smooth): r=olds[3](volumes,smooth); raw.append((np.array(volumes[0]),r)); return r
    compose.composed,compose.lost_to_removal,acquire.processed,acquire.merged=c,l,p,g
    try: sc=scene_of(net,cam); shot=acquire.acquire(sc,seed,Acquisition(),slabs=("superficial","deep"))
    finally: compose.composed,compose.lost_to_removal,acquire.processed,acquire.merged=olds
    got["tail_weight"]=cam.tail_weight
    for n in ("flow","above","tail"): got["raw "+n]=next(a for a,r in raw if np.array_equal(r/got["unit"],got[n]))/got["unit"]
    got["white1"]=compose.generator(seed,"noise",0,1).standard_normal((sc.grid.a_scans,)*2); got["corr"]=(cam.noise[1].corr_slow_px,cam.noise[1].corr_fast_px); got["smooth"]=cam.smooth_px
    d=cam.display; got["cal"]=compose._widest_at_a_scans(sc.grid,compose._calibre_above(sc,"deep"),None)
    fields=compose.zone_fields(sc,seed); one=dataclasses.replace(cam.noise[1],scale=1.0,offset=0.0,scale_per_um=0.0); none=dataclasses.replace(cam.noise[0],scale=0.0,offset=0.0); alone=lambda a,b: compose.static_noise(dataclasses.replace(sc,preset=dataclasses.replace(cam,noise=(a,b))),fields,"deep",1.0,1.0,1.0)
    got["q1"]=alone(none,one); got["zone0"]=alone(cam.noise[0],dataclasses.replace(one,scale=0.0)); z=sc.zones[1]; s=sc.slabs["deep"]; inner=compose._inner_surface(sc); a,b=compose._tissue_between(s.top_um,s.bottom_um,inner); t,u=compose._tissue_between(z.top_um,z.bottom_um,inner); got["held"]=np.clip(np.minimum(b,u)-np.maximum(a,t),0,None); got["top"]=a-inner
    got.update(feet=np.array(s.feet),white=shot.record["white"],black=d.black,gamma=d.gamma,levels=d.levels,pixels=cam.export_pixels,jpeg=d.jpeg_quality,sup=shot.images["superficial"],deep=shot.images["deep"]); return {k:(v.astype(np.float32) if isinstance(v,np.ndarray) and v.dtype==np.float64 else v) for k,v in got.items()}
def feet_map(k,um):
    n=k["flow"].shape[0]; at=(np.arange(n)+.5)*4+32; o=np.zeros((n,n))
    for c,r in k["feet"]: o+=np.exp(-((at[:,None]-r)**2+(at[None,:]-c)**2)/(2*(um/2.5)**2))
    return o
def nearest_foot(k,um):
    n=k["flow"].shape[0]; at=(np.arange(n)+.5)*4+32; o=np.zeros((n,n))
    for c,r in k["feet"]: o=np.maximum(o,np.exp(-((at[:,None]-r)**2+(at[None,:]-c)**2)/(2*(um/2.5)**2)))
    return o
def weight(cal,rise): return np.ones_like(cal,dtype=float) if not rise else np.expm1(-cal/rise)/np.expm1(-35./rise)
def shown(k,loss=.62,loss_rise=0.,grey=.088,grey_rise=0.,grey_power=1.,grey_from=0.,feet=(.021,90.),noise=(.0105,.00344,.02),residue=0.,residue_rise=0.,background=None,white=1.,corr=None,smooth=None,mix="max",more=(0.,0.,.7,.2),deep_smooth=None,sub=None,feet_noise=(0.,90.),patchy=(0.,90.),fade=(0.,.7),gain=1.):
    """grey x (above x weight of the calibre)^power; the loss by the same kind of weight; noise (scale, offset, more a um)"""
    from numbers14 import as_print
    soft=lambda n: k[n].astype(float) if smooth is None else nd.gaussian_filter(k["raw "+n].astype(float),smooth,mode="nearest")
    if corr is None: q1=k["q1"]
    else: q1=nd.gaussian_filter(k["white1"].astype(float),(corr[1],corr[0]),mode="wrap"); q1=q1/q1.std()
    A=soft("above"); cal=k["cal"].astype(float); F=soft("flow"); F=F*gain; T=k["tail"].astype(float)*weight(cal,residue_rise); near=1.+feet_noise[0]*nearest_foot(k,feet_noise[1]) if feet_noise[0] else 1.; near=near*np.exp(patchy[0]*(lambda z: z/z.std())(nd.gaussian_filter(np.random.default_rng(int(1e6*float(k["white1"][0,1]))%2**32).standard_normal(k["flow"].shape),patchy[1]/10.,mode="wrap"))) if patchy[0] else near; N=np.maximum(k["zone0"],(noise[1]+noise[0]*(1+noise[2]*k["held"])*q1)*near); N=np.maximum(N,0.)
    if deep_smooth is not None: F=nd.gaussian_filter(k["raw flow"].astype(float),deep_smooth,mode="nearest")*gain
    if more[1]: z=nd.gaussian_filter(np.random.default_rng(int(1e6*float(k["white1"][0,0]))%2**32).standard_normal(F.shape),(more[3],more[2]),mode="wrap"); z/=z.std(); F=F*np.maximum(1+more[1]*z,0.)
    if fade[0]: c=np.unravel_index(k["top"].argmin(),k["top"].shape); yy,xx=np.mgrid[:F.shape[0],:F.shape[1]]; d=np.maximum(np.hypot(yy-c[0],xx-c[1])/100.-.5,0.); F=F*(1.+.4*fade[0]-fade[0]*(1.-np.exp(-(d/fade[1])**2)))
    own=F*(1-loss*np.minimum(A*np.minimum(weight(cal,loss_rise),1.),1.)); pic=np.maximum.reduce([k["gain"]*own*(own>residue*T),residue*T,N]) if mix=="max" else k["gain"]*own+N if mix=="sum" else np.sqrt((k["gain"]*own)**2+N**2)
    if sub is not None:   # the removal subtracts: (tail at 35 um, its rise with the calibre, share of the upper picture that is taken away)
        A2=k["tail"].astype(float) if smooth is None else nd.gaussian_filter(k["raw tail"].astype(float),smooth,mode="nearest"); A2=A2/k["tail_weight"]
        pic=np.maximum(k["gain"]*F+sub[0]*weight(cal,sub[1])*A2-sub[2]*A,N); grey=0.
    if more[0]: z=nd.gaussian_filter(np.random.default_rng(int(1e6*float(k["white1"][0,0]))%2**32).standard_normal(F.shape),(more[3],more[2]),mode="wrap"); z/=z.std(); pic=np.maximum(pic+more[0]*z,0.)
    pic=pic+grey*np.maximum(A*weight(cal,grey_rise)-grey_from,0.)**grey_power; veil=feet[0]*feet_map(k,feet[1]) if feet[0] else None; disp=k["display"] if background is None else dataclasses.replace(k["display"],local_background=background)
    r=acquire.processed(pic,disp,k["processing"],k["pitch"],veil); e=acquire.exported(acquire.grey_levels(r,k["black"],k["white"]*white,k["gamma"],k["levels"]),k["pixels"],k["jpeg"]); return e,as_print(e)
if __name__=="__main__" and sys.argv[1]=="keep":
    from net_mod import modified
    V=json.load(open(sys.argv[2])); name,out,eyes,w,n=sys.argv[3],Path(sys.argv[4]),sys.argv[5].split(","),int(sys.argv[6]),int(sys.argv[7]); out.mkdir(exist_ok=True)
    for i,e in enumerate(eyes):
        if i%n!=w: continue
        t=time.time(); v=dict(V[name]); net=pickle.load(open(v.pop("net","/dev/shm/look2/c1/C1_*.pkl").replace("*",e),"rb")); k=keep(modified(net,v,e) if v else net,7000+int(e)); again,_=shown(k); same=np.abs(again.astype(int)-k["deep"].astype(int)); pickle.dump(k,open(out/f"{e}.pkl","wb"),protocol=4); print(e,round(time.time()-t,1),"most apart",same.max(),"mean",round(float(same.mean()),4),flush=True)
