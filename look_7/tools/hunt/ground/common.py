import os, sys
os.environ.setdefault("OMP_NUM_THREADS","1")
import numpy as np
from PIL import Image
D='/dev/shm/d/hunt'
REAL1=list(range(1,35)); MADE1=list(range(1,25))
def path(kind,n,layer='deep'): return f'{D}/{kind}/{n:02d}_{layer}.png'
def load(kind,n,layer='deep'):
    a=np.asarray(Image.open(path(kind,n,layer)))
    if a.ndim==3: a=a[...,0]
    return a.astype(float)
def auc(real,made):
    r=np.asarray(real,float); m=np.asarray(made,float)
    r=r[np.isfinite(r)]; m=m[np.isfinite(m)]
    d=m[:,None]-r[None,:]
    return ((d>0).sum()+0.5*(d==0).sum())/d.size
def show(name,r,m):
    r=np.asarray(r,float); m=np.asarray(m,float)
    # two sets of made: unknown split; show first 12 / last 12 also
    print(f'{name:46s} real {np.nanmean(r):9.4g} sd {np.nanstd(r,ddof=1):8.3g}  made {np.nanmean(m):9.4g} sd {np.nanstd(m,ddof=1):8.3g}  AUC {auc(r,m):.3f}   odd {auc(r,m[::2]):.2f} even {auc(r,m[1::2]):.2f} h1 {auc(r,m[:len(m)//2]):.2f} h2 {auc(r,m[len(m)//2:]):.2f}')
