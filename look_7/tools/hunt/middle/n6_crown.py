"""Length of strong lines a square mm in the belt 0 to 0.3 mm outside the outline (without arms) over that 0.6 to 1.0 mm outside.
Strong: more than 1.8 times the mean strength of all centre lines 0.5 to 0.8 mm outside, in chains (above 0.8 times) of 50 um or more."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
Y,X=np.mgrid[:300,:300]   # 10 um a pixel; row 0 on top
def load(p):
    a=np.asarray(Image.open(p)); return (a[...,0] if a.ndim==3 else a).astype(float)
def outline(a):
    """The dark middle: the picture smoothed with a Gaussian of sd 60 um, cut half way between the grey of the centre
    (mean within 150 um of the darkest place, smoothed 120 um, near the picture's centre) and the grey 0.8..1.4 mm from it."""
    g=ndi.gaussian_filter(a,6.0,mode='reflect'); g8=ndi.gaussian_filter(a,12,mode='reflect'); r=np.hypot(Y-149.5,X-149.5)
    m=np.where(r<45,g8,1e9); cy,cx=np.unravel_index(np.argmin(m),m.shape); rc=np.hypot(Y-cy,X-cx)
    c=a[rc<15].mean(); o=a[(rc>80)&(rc<140)].mean(); lab,n=ndi.label(g<c+0.5*(o-c)); l=lab[cy,cx]
    if l==0: return None
    f=ndi.binary_opening(ndi.binary_fill_holes(lab==l),iterations=5); lab,n=ndi.label(f)
    return lab==lab[cy,cx] if lab[cy,cx] else None
def body_of(g,r=20):
    """The dark middle without its arms: opened with a disc of 0.2 mm radius."""
    d0=ndi.distance_transform_edt(g); return ndi.distance_transform_edt(~(d0>r))<r
def signed(f):
    """Distance from the outline in px: above 0 outside, below 0 inside."""
    return np.where(f,-(ndi.distance_transform_edt(f)-0.5),ndi.distance_transform_edt(~f)-0.5)
def ridge(a,s=1.3):
    """Strength of a bright ridge (minus the smaller eigenvalue of the Hessian at 13 um, times s^2) and its centre lines."""
    g=lambda o: ndi.gaussian_filter(a,s,order=o,mode='reflect')
    yy,xx,xy=g((2,0))*s*s,g((0,2))*s*s,g((1,1))*s*s
    L=np.sqrt(((yy-xx)/2)**2+xy**2)-(yy+xx)/2; th=0.5*np.arctan2(2*xy,xx-yy)+np.pi/2; nx,ny=np.cos(th),np.sin(th)
    f=lambda k: ndi.map_coordinates(L,[Y+k*ny,X+k*nx],order=1,mode='nearest')
    return np.maximum(L,0),(L>0)&(L>=f(1))&(L>f(-1))
def lines(c,L,t,n):
    """Centre lines stronger than t in connected chains of at least n px."""
    lab,k=ndi.label(c&(L>t),np.ones((3,3))); ln=np.bincount(lab.ravel()); ln[0]=0; return ln[lab]>=n
def number(p):
    a=load(p); g=outline(a); ds=signed(g); d=signed(body_of(g)); L,c=ridge(a); u=L[c&(ds>=50)&(ds<80)].mean(); s=lines(c,L,0.8*u,5)&(L>1.8*u)
    r,f=(d>=0)&(d<30),(d>=60)&(d<100); return ((s&r).sum()/r.sum()/((s&f).sum()/f.sum()),)

if __name__=='__main__':
    for p in sys.argv[1:]: print(p,*(f'{v:.4f}' for v in number(p)))
