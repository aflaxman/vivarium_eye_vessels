import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
from skimage.measure import label, regionprops
H='/dev/shm/d/hunt/'
PX=0.01  # mm a pixel
S8=np.ones((3,3),int)
def path(kind,n,layer='deep'): return f'{H}{kind}/{n:02d}_{layer}.png'
def load(p): return np.array(Image.open(p)).astype(float)
def middle(a):
    """the dark middle: the piece about the centre where the mean grey over 0.1 mm lies below half of the median of the picture's outer part"""
    g=nd.gaussian_filter(a,1.0); s=nd.gaussian_filter(np.maximum(g-nd.gaussian_filter(a,10),0),7)
    yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; r=np.hypot(yy-a.shape[0]/2,xx-a.shape[1]/2)
    ref=np.median(s[r>80]); low=s<0.45*ref
    lab,n=nd.label(low); c=lab[(r<60)&low]
    if c.size==0: return np.zeros(a.shape,bool)
    k=np.bincount(c)[1:].argmax()+1
    return nd.binary_fill_holes(nd.binary_opening(lab==k,iterations=4))
def tissue(a,away=5,edge=4):
    m=middle(a); d=nd.distance_transform_edt(~m) if m.any() else np.full(a.shape,999.)
    t=(d>away); e=np.zeros(a.shape,bool); e[edge:-edge,edge:-edge]=True
    return t&e, d
def auc(real,made):
    r=np.asarray(real,float); m=np.asarray(made,float)
    r=r[np.isfinite(r)]; m=m[np.isfinite(m)]
    return ((m[:,None]>r[None,:]).mean()+0.5*(m[:,None]==r[None,:]).mean())
def neigh(sk):
    k=np.ones((3,3),int); k[1,1]=0
    return nd.convolve(sk.astype(int),k,mode='constant')*sk
def crossing(sk):
    """number of 0-1 changes around a pixel (true branches), so that a stair is no joint"""
    p=np.pad(sk.astype(int),1); r=[p[:-2,1:-1],p[:-2,2:],p[1:-1,2:],p[2:,2:],p[2:,1:-1],p[2:,:-2],p[1:-1,:-2],p[:-2,:-2]]
    c=sum(((r[i]==0)&(r[(i+1)%8]==1)).astype(int) for i in range(8))
    return c*sk
