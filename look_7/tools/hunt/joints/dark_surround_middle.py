"""correlation of the grey (over its mean about the place) with the grey 30 um up or down and 30 um to the side, inside the dark middle, 60 um away from its outline
call: python -B dark_surround_middle.py PATH_deep.png [PATH_deep.png ...]   -> one row a picture: path, number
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
def ac(f,m,dy,dx):
    """correlation of f with itself moved by dy rows and dx columns, over places where both lie in m"""
    H,W=f.shape; A=(slice(max(0,dy),H+min(0,dy)),slice(max(0,dx),W+min(0,dx))); B=(slice(max(0,-dy),H+min(0,-dy)),slice(max(0,-dx),W+min(0,-dx)))
    k=m[A]&m[B]; mu=f[m].mean(); return ((f[A][k]-mu)*(f[B][k]-mu)).mean()/f[m].var()
def number(a):
    m=nd.binary_erosion(middle(a),iterations=6); f=a/np.maximum(nd.gaussian_filter(a,12),4); return (ac(f,m,3,3)+ac(f,m,3,-3))/2 if m.sum()>1500 else float('nan')
if __name__=='__main__':
    for p in sys.argv[1:]: print(p,'%.4f'%number(load(p)))
