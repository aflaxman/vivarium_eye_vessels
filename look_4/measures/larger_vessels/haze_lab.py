"""One acquisition an eye by the package with the veil form (tree_d89), the numbers of today and no veil, kept as it stands before the display of the deep slab, so that a haze can be laid on it in no time: python haze_lab.py keep IN OUT EYES WORKER WORKERS"""
import os, sys, pickle, dataclasses
SRC="/dev/shm/look2/tree_d89/src"; os.environ["LOOK2_SRC"]=SRC; L="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0]=[L,SRC,"/dev/shm/look2"]
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
def camera():
    from vivarium_eye_vessels.octa import presets
    assert presets.__file__.startswith(SRC); return presets.preset("plex_3mm_matched",removal_loss=.5,removal_loss_power=1.0,removal_veil=0.0)
def keep(net,seed,cam=None):
    from whole_camera import scene_of, acquire, Acquisition
    from vivarium_eye_vessels.octa import compose
    cam=cam or camera(); got={}; old_p,old_g=acquire.processed,compose.grey_of_removal
    def p(picture,display,processing,pitch,veil=None):
        got.setdefault("calls",[]).append((np.array(picture),display,processing,pitch)); return old_p(picture,display,processing,pitch,veil)
    def g(above,share,unit,power=1.0,*rest): got["a"]=np.minimum(np.asarray(above)/unit,1.0); return old_g(above,share,unit,power,*rest)
    acquire.processed,compose.grey_of_removal=p,g
    try: shot=acquire.acquire(scene_of(net,cam),seed,Acquisition(),slabs=("superficial","deep"))
    finally: acquire.processed,compose.grey_of_removal=old_p,old_g
    c=[x for x in got["calls"]]; deep=[x for x in c if x[1].local_background==cam.removal_background]; assert len(deep)==1,len(deep); d=cam.display
    return dict(deep=deep[0],a=got["a"],white=shot.record["white"],black=d.black,gamma=d.gamma,levels=d.levels,pixels=cam.export_pixels,jpeg=d.jpeg_quality,sup=shot.images["superficial"],image=shot.images["deep"])
def field(seed,shape,sigma_px,k=0):
    z=nd.gaussian_filter(np.random.default_rng([int(seed),77,k]).standard_normal((shape[0]+80,shape[1]+80)),sigma_px)[40:-40,40:-40]; return (z-z.mean())/z.std()
def haze(kept,eye,h1=0.,s1=35.,p1=10.,h2=0.,s2=50.,z0=1.,flat=0.,grain=0.,by_flow=0.,pw=1.,h3=0.,s3=50.,h4=0.,s4=45.,c3=60.,c4=20.,h5=0.,s5=55.,u5=.4,h6=0.,s6=45.,z6=1.2,hold=2.):
    pic,disp,proc,pitch=kept["deep"]; a=kept["a"]; v=np.zeros(pic.shape)
    if h1: v=v+h1*nd.gaussian_filter(a**p1,s1/pitch,mode="nearest")
    if h2: b=np.maximum(field(eye,pic.shape,s2/pitch)-z0,0.)**pw; b=b*(1+by_flow*(nd.gaussian_filter(a,s2/pitch,mode="nearest")/max(a.mean(),1e-9)-1)); v=v+h2*np.maximum(b,0)
    if h3 or h4: H=np.load(f"/dev/shm/look2/lab/col_{eye}.npy")
    if h3: v=v+h3*nd.gaussian_filter(np.minimum(H[0]/c3,1.),s3/pitch,mode="nearest")
    if h4: v=v+h4*nd.gaussian_filter(np.minimum(H[1]/c4,1.),s4/pitch,mode="nearest")
    if h5:
        q=np.load(f"/dev/shm/look2/lab/feet_{eye}.npz"); w=np.exp(u5*np.random.default_rng([int(eye),5]).standard_normal(len(q["x"]))); yy,xx=np.mgrid[:pic.shape[0],:pic.shape[1]]
        for a,b,c in zip(q["y"],q["x"],w): v=v+h5*c*np.exp(-((yy-a)**2+(xx-b)**2)/(2*(s5/pitch)**2))
    if h6: g=nd.gaussian_filter(np.asarray(pic,float),s6/pitch,mode="nearest"); n=pic.shape[0]; v=v+h6*np.maximum(g/np.median(np.r_[g[:n//6].ravel(),g[-n//6:].ravel()])-z6,0.)
    if flat: v=v+flat
    if grain: v=v*(1+grain*field(eye+5000,pic.shape,.8))
    m=nd.gaussian_filter(np.asarray(pic,float),60./pitch,mode="nearest"); n=pic.shape[0]; q=np.r_[m[:n//6].ravel(),m[-n//6:].ravel()]; v=v*np.clip(m/np.median(q),0.,1.)**hold   # none where the slab holds next to no blood
    return np.maximum(v,0.)
def shown(kept,veil=None,grey=None,most=None,own=None,loss=None):
    from whole_camera import acquire
    from numbers14 import as_print
    pic,disp,proc,pitch=kept["deep"]
    if grey is not None or loss is not None:
        a=kept["a"]; core=pic-.1*a**5.77; g=grey or (.1,5.77)
        if loss is not None: core=core*(1-loss[0]*a**loss[1])/(1-.5*a)
        pic=np.maximum(core,0.)+g[0]*a**g[1]
    if most is not None: disp=dataclasses.replace(disp,background_most=float(most))
    if own is not None: disp=dataclasses.replace(disp,local_background=tuple(own))
    r=acquire.processed(pic,disp,proc,pitch,veil); e=acquire.exported(acquire.grey_levels(r,kept["black"],kept["white"],kept["gamma"],kept["levels"]),kept["pixels"],kept["jpeg"]); return e,as_print(e)
if __name__=="__main__" and sys.argv[1]=="keep":
    src,out,eyes,w,n=Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4].split(","),int(sys.argv[5]),int(sys.argv[6]); out.mkdir(exist_ok=True)
    for i,e in enumerate(eyes):
        if i%n!=w: continue
        k=keep(pickle.load(open(src/f"pk_{e}.pkl","rb")),7000+int(e)); assert np.array_equal(shown(k)[0],k["image"]),e; pickle.dump(k,open(out/f"lab_{e}.pkl","wb"),protocol=4); print(e,flush=True)
