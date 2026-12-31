from common import *
from scipy import ndimage as ndi
def ridge(a,s=1.5):
    # strength of a bright line: minus the smaller eigenvalue of the Hessian, clipped at 0
    gxx=ndi.gaussian_filter(a,s,order=(0,2)); gyy=ndi.gaussian_filter(a,s,order=(2,0)); gxy=ndi.gaussian_filter(a,s,order=(1,1))
    t=np.sqrt(((gxx-gyy)/2)**2+gxy**2); m=(gxx+gyy)/2
    return np.clip(-(m-t),0,None)*s*s, 0.5*np.arctan2(2*gxy,gxx-gyy)
def middle(a):
    """mask of the dark middle: the place without lines about the centre"""
    r,_=ridge(a,1.5)
    e=ndi.gaussian_filter(r,6,mode='reflect')
    yy,xx=np.mgrid[:300,:300]; c=np.hypot(yy-149.5,xx-149.5)
    ref=np.median(e[c>90])
    lab,n=ndi.label(e<0.55*ref)
    best=0;bi=0
    w=np.exp(-(c/30)**2)
    for i in range(1,n+1):
        s=(w*(lab==i)).sum()
        if s>best: best=s;bi=i
    m=ndi.binary_fill_holes(lab==bi)
    m=ndi.binary_opening(m,iterations=8)
    lab,n=ndi.label(m)
    if n>1:
        s=ndi.sum(w,lab,range(1,n+1)); m=lab==(1+int(np.argmax(s)))
    return m
def equiv(m):
    ys,xs=np.nonzero(m)
    return ys.mean(),xs.mean(),np.sqrt(m.sum()/np.pi)
