"""closed dark cells a square millimetre: pieces of the darker 65 percent of the tissue (picture smoothed by 10 um, over its mean about the place) that are shut in by brighter pixels all round
call: python -B closed_cells.py PATH_deep.png [PATH_deep.png ...]   -> one row a picture: path, number
picture: 300 x 300 pixels of 10 um, 8-bit grey, rows = fast direction x"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
S8=np.ones((3,3),int)
def load(p): return np.array(Image.open(p)).astype(float)
def middle(a):
    """the dark middle: piece about the centre where the excess over the local mean, spread over 70 um, lies below 0.45 of its median farther out than 0.8 mm"""
    g=nd.gaussian_filter(a,1.0); s=nd.gaussian_filter(np.maximum(g-nd.gaussian_filter(a,10),0),7)
    yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; r=np.hypot(yy-a.shape[0]/2,xx-a.shape[1]/2)
    low=s<0.45*np.median(s[r>80]); lab,n=nd.label(low); c=lab[(r<60)&low]
    if c.size==0: return np.zeros(a.shape,bool)
    return nd.binary_fill_holes(nd.binary_opening(lab==np.bincount(c)[1:].argmax()+1,iterations=4))
def tissue(a,away=5,edge=4):
    """all farther than `away` pixels from the dark middle and `edge` from the border of the picture"""
    m=middle(a); d=nd.distance_transform_edt(~m) if m.any() else np.full(a.shape,999.); e=np.zeros(a.shape,bool); e[edge:-edge,edge:-edge]=True
    return (d>away)&e
def number(a):
    t=tissue(a); g=nd.gaussian_filter(a,1.0); g=g/np.maximum(nd.gaussian_filter(a,12),4); dk=(g<=np.percentile(g[t],65))&t; lab,n=nd.label(dk)
    ok=np.ones(n+1,bool); ok[0]=False; ok[np.unique(lab[nd.binary_dilation(~t)&dk])]=False; return ok.sum()/(t.sum()*1e-4)
if __name__=='__main__':
    for p in sys.argv[1:]: print(p,'%.4f'%number(load(p)))
