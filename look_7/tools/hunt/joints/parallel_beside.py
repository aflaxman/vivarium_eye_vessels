"""parallel line pieces (within 30 degrees) 55 to 80 um to the side of a line piece (at most 40 um along), over the number expected by chance at the same density
call: python -B parallel_beside.py PATH_deep.png [PATH_deep.png ...]   -> one row a picture: path, number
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
from scipy.spatial import cKDTree
def ridges(a,s,frac,t):
    """crest points: second derivative across the line most negative, maximum across within the pixel; the strongest `frac` of the tissue pixels; y, x, direction 0..pi (x right, y up)"""
    f=lambda o: nd.gaussian_filter(a,s,order=o)
    gyy,gxx,gxy,gy,gx=f((2,0)),f((0,2)),f((1,1)),f((1,0)),f((0,1)); l=(gxx+gyy)/2-np.sqrt(((gxx-gyy)/2)**2+gxy**2)
    nx=gxy; ny=l-gxx; z=np.abs(gxy)<1e-9; nx=np.where(z,(gxx<=gyy)*1.0,nx); ny=np.where(z,(gxx>gyy)*1.0,ny); n=np.hypot(nx,ny); nx=nx/n; ny=ny/n
    with np.errstate(all='ignore'): off=-(gx*nx+gy*ny)/l
    ok=(l<0)&(np.abs(off*nx)<=0.5)&(np.abs(off*ny)<=0.5); k=int(round(frac*t.sum())); v=np.sort(-l[ok&t])[::-1]; m=ok&(-l>=v[min(k,len(v)-1)])
    y,x=np.nonzero(m); an=np.arctan2(nx[m],ny[m])%np.pi; y=y+off[m]*ny[m]; x=x+off[m]*nx[m]
    q=t[np.clip(np.round(y).astype(int),0,299),np.clip(np.round(x).astype(int),0,299)]; return y[q],x[q],an[q]
def pairs(y,x,an,R):
    P=cKDTree(np.c_[y,x]).query_pairs(R,output_type='ndarray'); i,j=np.r_[P,P[:,::-1]].T; dy=-(y[j]-y[i]); dx=x[j]-x[i]; c,s=np.cos(an[i]),np.sin(an[i])
    dt=np.abs(an[j]-an[i]); return np.abs(dx*c+dy*s),np.abs(-dx*s+dy*c),np.degrees(np.minimum(dt,np.pi-dt))
def flat(a): return a/np.maximum(nd.gaussian_filter(a,15),5)
def number(a):
    t=tissue(a,5,3); y,x,an=ridges(flat(a),0.8,0.11,t); al,ac,dt=pairs(y,x,an,10); n=len(y)
    return ((dt<=30)&(al<=4)&(ac>=5.5)&(ac<=8)).sum()/(n*(n/t.sum())*8*2.5*2/3)
if __name__=='__main__':
    for p in sys.argv[1:]: print(p,'%.4f'%number(load(p)))
