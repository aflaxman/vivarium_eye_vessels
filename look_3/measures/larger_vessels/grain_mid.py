"""The grain of the dark middle: level and spread by the distance to its rim, its length along the rows and the columns."""
import sys, numpy as np
from skimage import io
from scipy import ndimage as ni
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
def load(p):
    a=io.imread(p).astype(float)
    if a.ndim==3: a=a[...,:3].mean(-1)
    return a/255.
def middle(a):
    um=3000./a.shape[0]
    g=ni.gaussian_filter(a,22/um)            # vessels about 22 um away count
    n=a.shape[0]; c=slice(int(n*.33),int(n*.67))
    lo=np.percentile(g[c,c],3); hi=np.median(g)
    m=g<lo+.38*(hi-lo)
    lab,k=ni.label(m)
    cen=lab[c,c]; ids=np.bincount(cen[cen>0]); w=ids.argmax()
    m=ni.binary_fill_holes(lab==w)
    m=ni.binary_opening(m,iterations=max(1,int(40/um)))
    lab,k=ni.label(m); w=np.bincount(lab[lab>0]).argmax(); m=lab==w
    return m,um
def corr(a,m,um,axis,lag_um):
    lag=lag_um/um; h=a-ni.gaussian_filter(a,40/um)
    b=ni.shift(h,(lag,0) if axis==0 else (0,lag),order=1,mode='nearest')
    mb=ni.shift(m.astype(float),(lag,0) if axis==0 else (0,lag),order=1)>.99
    s=m&mb; x=h[s]-h[s].mean(); y=b[s]-b[s].mean()
    return (x*y).mean()/np.sqrt((x*x).mean()*(y*y).mean())
def rows(p):
    a=load(p); m,um=middle(a); d=ni.distance_transform_edt(m)*um
    white=np.percentile(a,99.5)
    area=m.sum()*um*um/1e6
    out=[area]
    for lo,hi in ((0,40),(40,80),(80,140),(140,220),(220,320),(320,900)):
        s=(d>lo)&(d<=hi); out.append((a[s].mean()/white, a[s].std()/white) if s.sum()>200 else (np.nan,np.nan))
    e=d>90
    out.append([corr(a,e,um,0,l) for l in (12,20,30)]+[corr(a,e,um,1,l) for l in (12,20,30)])
    return out
if __name__=="__main__":
    print("picture".ljust(16),"area  level by distance to the rim 0-40 40-80 80-140 140-220 220-320 320+ | spread the same | corr down 12 20 30, across 12 20 30")
    for p in sys.argv[1:]:
        name,path=p.split("=",1) if "=" in p else (p.split("/")[-1][:14],p)
        r=rows(path); print(name.ljust(16),"%.2f"%r[0]," ".join("%.3f"%v[0] for v in r[1:7]),"|"," ".join("%.3f"%v[1] for v in r[1:7]),"|"," ".join("%.2f"%v for v in r[7]))
