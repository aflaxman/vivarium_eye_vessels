"""Shapes of the specks of the grain: extent along the rows and down the columns (um) of the pieces above a percentile, weighted by area; share that is long along a row or down a column; how strong the grain is in patches of 100 um. python shapes_now.py NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); ins=nd.distance_transform_edt(m)*um; k=m&(ins>110); out=[]
    for q in (70,80,90):
        t=np.percentile(d[k],q); lab,n=nd.label((d>t)&k,np.ones((3,3))); sl=nd.find_objects(lab); a=np.bincount(lab.ravel())[1:]; w=np.array([s[1].stop-s[1].start for s in sl]); h=np.array([s[0].stop-s[0].start for s in sl]); big=a>=4; out+=[10*np.average(w[big],weights=a[big]),10*np.average(h[big],weights=a[big]),np.average((w>=1.8*h)[big],weights=a[big]),np.average((h>=1.8*w)[big],weights=a[big])]
    z=np.where(k,d,0); s=nd.uniform_filter(z,10)/np.maximum(nd.uniform_filter(k.astype(float),10),1e-9); kk=nd.uniform_filter(k.astype(float),10)>.99; out+=[s[kk].std()/s[kk].mean()]
    # rows: mean of a row (over the middle) against its neighbours: spread and correlation with the next row
    r=np.array([d[i][k[i]].mean() if k[i].sum()>40 else np.nan for i in range(300)]); r=r[~np.isnan(r)]; r=r-nd.gaussian_filter1d(r,4); c=np.array([d[:,j][k[:,j]].mean() if k[:,j].sum()>40 else np.nan for j in range(300)]); c=c[~np.isnan(c)]; c=c-nd.gaussian_filter1d(c,4); out+=[r.std()/d[k].mean(),(r[1:]*r[:-1]).mean()/r.var(),c.std()/d[k].mean(),(c[1:]*c[:-1]).mean()/c.var()]
    return out
if __name__=="__main__":
    print(" "*11+"above p70: wide high, long along rows, down columns | p80 | p90 | patches | rows: spread, next | columns")
    s=lambda r:" | ".join(f"{r[i]:5.1f} {r[i+1]:5.1f} {r[i+2]:4.2f} {r[i+3]:4.2f}" for i in (0,4,8))+f" | {r[12]:4.2f} | {r[13]:5.3f} {r[14]:5.2f} | {r[15]:5.3f} {r[16]:5.2f}"
    R=[(n,row(get(C+f"/controls_deep/{n}.png"))) for n in ("sacconi","singer","terheyden","zheng")]
    for n,r in R: print(n.ljust(11)+s(r))
    print("mean".ljust(11)+s(np.mean([r for _,r in R],0)))
    for a in sys.argv[1:]: n,p=a.split(":"); print(n.ljust(11)+s(np.mean([row(get(p.replace("*",e))) for e in ("2001","2005","6001")],0)))
