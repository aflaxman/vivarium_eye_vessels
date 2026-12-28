"""haze_lab.py with a rougher grey under the vessels above and with scans of less noise: python haze_lab2.py keep FACTOR EYES   -> lab_n{FACTOR}/lab_EYE.pkl"""
import sys, pickle, dataclasses; sys.path[:0]=["SCRATCH/agents/pictures/scripts"]
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import haze_lab
from haze_lab import haze, field
def shown(kept,veil,grey,loss,rough=0.,eye=0,size=.7,held=0.):
    from whole_camera import acquire
    from numbers14 import as_print
    pic,disp,proc,pitch=kept["deep"]; a=kept["a"]; core=(pic-.1*a**5.77)*(1-loss[0]*a**loss[1])/(1-.5*a); g=grey[0]*a**grey[1]
    if rough: g=g*np.maximum(1+rough*field(eye+9000,pic.shape,size),0.)
    if held: m=nd.gaussian_filter(np.maximum(core,0.),60./pitch,mode="nearest"); n=pic.shape[0]; q=np.r_[m[:n//6].ravel(),m[-n//6:].ravel()]; g=g*np.clip(m/np.median(q),0.,1.)**held
    r=acquire.processed(np.maximum(core,0.)+g,disp,proc,pitch,veil); e=acquire.exported(acquire.grey_levels(r,kept["black"],kept["white"],kept["gamma"],kept["levels"]),kept["pixels"],kept["jpeg"]); return e,as_print(e)
if __name__=="__main__" and sys.argv[1]=="keep":
    f=float(sys.argv[2]); out=Path(f"SCRATCH/agents/pictures/scripts/lab_n{sys.argv[2]}"); out.mkdir(exist_ok=True); cam=haze_lab.camera(); n0,n1=cam.noise; cam=dataclasses.replace(cam,noise=(n0,dataclasses.replace(n1,scale=n1.scale*f,offset=n1.offset*f)))
    for e in sys.argv[3].split(","): pickle.dump(haze_lab.keep(pickle.load(open(f"SCRATCH/agents/pictures/scripts/pk5/pk_{e}.pkl","rb")),7000+int(e),cam),open(out/f"lab_{e}.pkl","wb"),protocol=4); print(e,flush=True)
