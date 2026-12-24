"""What goes with the hazy patches of a deep picture (local contrast and local mean at 120 and 240 um): the upper picture's local mean and contrast, the distance to the centre, the height and the width of the field"""
import sys, numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from deep_more import PAIRS
yy,xx=np.mgrid[:300,:300]; OK=(np.hypot(yy-150,xx-150)>75)&~((yy<45)&(xx<45))
def loc(q,s):
    w=nd.gaussian_filter(OK.astype(float),s); f=lambda a: nd.gaussian_filter(np.where(OK,a,0.),s)/np.maximum(w,1e-6); m=np.maximum(f(q),1.); v=np.sqrt(np.maximum(f(q**2)-m**2,1e-6)); return np.log(m),np.log(v/m),OK&(w>.6)
def row(u,d):
    o=[]
    for s in (12.,24.):
        q=np.minimum(d,np.percentile(d[OK],97)); p=np.minimum(u,np.percentile(u[OK],97)); m,c,k=loc(q,s); mu,cu,_=loc(p,s); r=np.hypot(yy-150,xx-150); t=lambda a,b: np.corrcoef(a[k],b[k])[0,1]
        # finest detail: share of 10-20 um detail in the local spread
        f=loc((d-nd.gaussian_filter(d,1.2))**2+1,s)[0]-loc((nd.gaussian_filter(d,1.2)-nd.gaussian_filter(d,3.))**2+1,s)[0]
        o+=[c[k].std(),m[k].std(),f[k].std(),t(c,mu),t(c,cu),t(m,mu),t(c,r),t(c,yy.astype(float)),t(c,xx.astype(float))]
    return o
print("at 120 um, then at 240 um: spread of contrast, of mean, of the share of finest detail | contrast with: upper mean, upper contrast; mean with upper mean; contrast with radius, height, width")
P={n:(C+u,C+d) for n,(u,d) in PAIRS.items()}
for g in sys.argv[1:]:
    f,k=g.split(":")
    for e in (123,125,127,129): P[f"{k} {e}"]=(f"{f}/{k}_{e}.png",f"{f}/{k}_{e}_deep.png")
for n,(u,d) in P.items():
    o=row(get(u),get(d)); print(n.ljust(11)," || ".join("%.3f %.3f %.3f | "%tuple(o[i:i+3])+" ".join("%+.2f"%v for v in o[i+3:i+9]) for i in (0,9)))
