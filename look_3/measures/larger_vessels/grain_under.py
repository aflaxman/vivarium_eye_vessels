"""Inside the dark middle of the deep picture: its grain by the brightness of the upper picture at the same place, and by the distance to upper vessels."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from deep_more import PAIRS
np.set_printoptions(linewidth=220,suppress=True)
yy,xx=np.mgrid[:300,:300]; OK=(np.hypot(yy-150,xx-150)>75)&~((yy<45)&(xx<45))
def row(u,d):
    m,um=middle(d/255.); t=nd.distance_transform_edt(m)*um; w=np.percentile(d,99.5); U=u/np.percentile(u[OK],99.5); s=nd.gaussian_filter(d,.8)/w; Us=nd.gaussian_filter(U,1.0); e=t>30; o={}
    ks=[e&(Us>a)&(Us<=b) for a,b in ((-1,.04),(.04,.08),(.08,.15),(.15,.3),(.3,2))]; o["n"]=[k.sum() for k in ks]
    o["black"]=[(d[k]<=1).mean() if k.sum()>60 else np.nan for k in ks]
    for q in (50,80,97): o[f"p{q}"]=[np.percentile(s[k],q) if k.sum()>60 else np.nan for k in ks]
    # smooth level of the upper picture over 50 um: is there a bed above?
    V=nd.gaussian_filter(U,5.0); V=V/np.median(V[OK]); ks=[e&(V>a)&(V<=b) for a,b in ((-1,.3),(.3,.5),(.5,.8),(.8,3))]; o["bed above: n"]=[k.sum() for k in ks]; o["bed above: black"]=[(d[k]<=1).mean() if k.sum()>100 else np.nan for k in ks]
    for q in (50,80,97): o[f"bed above: p{q}"]=[np.percentile(s[k],q) if k.sum()>100 else np.nan for k in ks]
    # patches: spread of the grain's local level (80 um windows) beyond chance
    a=np.abs(d/w-nd.gaussian_filter(d/w,2.0)); l=nd.gaussian_filter(a*e,5.0)/np.maximum(nd.gaussian_filter(e.astype(float),5.0),1e-3); k=t>60; o["local level: sd over mean, 5th, 95th over median"]=[l[k].std()/l[k].mean(),np.percentile(l[k],5)/np.median(l[k]),np.percentile(l[k],95)/np.median(l[k])]
    return o
P={n:row(get(C+u),get(C+d)) for n,(u,d) in PAIRS.items()}; G={}
for g in sys.argv[1:]: f,e=g.split(":"); G[f.split("/")[1][:9]]=[row(get(f.replace("*",x)),get(f.replace("*",x+"_deep"))) for x in e.split(",")]
for q in P["sacconi"]:
    print(q); [print("   ",n.ljust(10),np.round(r[q],3)) for n,r in P.items()]
    for n,v in G.items(): b=np.array([r[q] for r in v],float); print("    "+n.ljust(10),np.round(np.nanmean(b,0),3))
