"""Inside the bands under wide upper vessels: percentiles of the deep picture over its mean, its fine structure, and how much vessel can still be followed there."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from deep_more import PAIRS
np.set_printoptions(linewidth=220,suppress=True)
yy,xx=np.mgrid[:300,:300]; OK=(np.hypot(yy-150,xx-150)>75)&~((yy<45)&(xx<45))
def row(u,d):
    U=nd.gaussian_filter(np.minimum(u/np.percentile(u[OK],99.5),1.0),1.5); w=d[OK].mean(); k=OK&(U>.62); o=OK&(U<.25); f=nd.gaussian_filter(d,.7)-nd.gaussian_filter(d,2.0); m=nd.gaussian_filter(d,2.0)-nd.gaussian_filter(d,4.5)
    H=[nd.gaussian_filter(d,1.2,order=x) for x in ((2,0),(1,1),(0,2))]; r=np.maximum(-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2,0)
    s=nd.gaussian_filter(np.abs(f),2.0); q=np.percentile(s[o],20)
    return [k.sum()]+[np.percentile(d[k],p)/w for p in (5,20,40,60,80,95)]+[f[k].std()/f[o].std(),m[k].std()/m[o].std(),r[k].mean()/r[o].mean(),(s[k]<q*.5).mean(),(d[k]<=1).mean()]
if __name__=="__main__":
    print("pixels | 5 20 40 60 80 95th over mean | fine, mid, ridges against outside | share flat | share black"); P=[]
    for n,(u,d) in PAIRS.items(): r=row(get(C+u),get(C+d)); P.append(r); print(n.ljust(10),np.round(r,2))
    for g in sys.argv[1:]: f,e=g.split(":"); b=np.array([row(get(f.replace("*",x)),get(f.replace("*",x+"_deep"))) for x in e.split(",")]); print(f.split("/")[-1][:9].ljust(10),np.round(b.mean(0),2))
