"""lines of 160 um or more without any joint (both ends free), wholly in the tissue, a square millimetre
call: python -B alone_lines.py PATH_deep.png [PATH_deep.png ...]   -> one row a picture: path, number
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
from skimage.morphology import skeletonize
def crossing(sk):
    p=np.pad(sk.astype(int),1); r=[p[:-2,1:-1],p[:-2,2:],p[1:-1,2:],p[2:,2:],p[2:,1:-1],p[2:,:-2],p[1:-1,:-2],p[:-2,:-2]]
    return sum(((r[i]==0)&(r[(i+1)%8]==1)).astype(int) for i in range(8))*sk
def prune(sk,L):
    """cut free twigs shorter than L pixels, once"""
    sk=sk.copy(); c=crossing(sk); jd=nd.binary_dilation(c>=3,S8)&sk; seg=sk&~jd; lab,n=nd.label(seg,S8)
    if n==0: return sk
    size=np.bincount(lab.ravel(),minlength=n+1); end=np.bincount(lab[(c==1)&seg].ravel(),minlength=n+1)>0
    touch=np.zeros(n+1,bool); touch[np.unique(lab[(nd.grey_dilation(np.where(jd,1,0),footprint=S8)>0)&seg])]=True
    kill=end&touch&(size<L); kill[0]=False; sk[kill[lab]]=False; return skeletonize(sk)
def lines(a,t,sg=0.7,share=34,L=4):
    """middle lines of the brightest `share` percent of the tissue (picture smoothed by sg pixels, over its mean about the place, sigma 120 um), twigs below L pixels cut, pieces below 6 pixels left out"""
    g=nd.gaussian_filter(a,sg); g=g/np.maximum(nd.gaussian_filter(a,12),4); sk=prune(skeletonize(g>np.percentile(g[t],100-share)),L)
    lab,n=nd.label(sk,S8); sz=np.bincount(lab.ravel(),minlength=n+1); k=sz>=6; k[0]=False; return k[lab]
def number(a):
    t=tissue(a); sk=lines(a,t); lab,n=nd.label(sk,S8); sz=np.bincount(lab.ravel(),minlength=n+1); j=np.bincount(lab[crossing(sk)>=3],minlength=n+1)>0
    ins=np.asarray(nd.minimum(t.astype(int),lab,range(n+1)))>0; k=(~j)&ins&(sz>=16); k[0]=False; return k.sum()/(t.sum()*1e-4)
if __name__=='__main__':
    for p in sys.argv[1:]: print(p,'%.4f'%number(load(p)))
