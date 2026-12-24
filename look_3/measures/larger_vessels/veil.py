"""The ground between fine vessels of the deep picture under bright places of the upper one: low percentiles, and the sharpness there."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from deep_more import PAIRS
np.set_printoptions(linewidth=230,suppress=True)
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); OK=(np.hypot(yy-150,xx-150)>75)&~CORNER; E=(-.01,.05,.15,.3,.45,.6,.8,1.01)
def row(u,d):
    u=nd.gaussian_filter(u/np.percentile(u[OK],99.5),0.0); w=d[OK].mean(); o={}; s1=nd.gaussian_filter(d,1.0); fine=np.abs(s1-nd.gaussian_filter(d,2.0)); mid=np.abs(nd.gaussian_filter(d,2.0)-nd.gaussian_filter(d,4.0)); wide=nd.gaussian_filter(d,3.0)
    ks=[OK&(u>a)&(u<=b) for a,b in zip(E[:-1],E[1:])]
    o["black share"]=[(d[k]<=1).mean() for k in ks]
    for q in (20,40,60,97): o[f"{q}th / mean"]=[np.percentile(d[k],q)/w for k in ks]
    o["mean"]=[d[k].mean()/w for k in ks]; o["fine over mean"]=[fine[k].mean()/d[k].mean() for k in ks]
    # wide vessels of the upper picture alone: smoothed over 30 um
    U=nd.gaussian_filter(u,1.8); U=U/np.percentile(U[OK],99.5); kk=[OK&(U>a)&(U<=b) for a,b in ((0,.15),(.15,.3),(.3,.5),(.5,.75),(.75,1.2))]
    o["wide: mean"]=[d[k].mean()/w for k in kk]; o["wide: 20th"]=[np.percentile(d[k],20)/w for k in kk]; o["wide: 40th"]=[np.percentile(d[k],40)/w for k in kk]; o["wide: 97th"]=[np.percentile(d[k],97)/w for k in kk]; o["wide: black"]=[(d[k]<=1).mean() for k in kk]
    return o
P={n:row(get(C+u),get(C+d)) for n,(u,d) in PAIRS.items()}; G={}
for g in sys.argv[1:]: f,e=g.split(":"); G[f.split("/")[1][:9]]=[row(get(f.replace("*",x)),get(f.replace("*",x+"_deep"))) for x in e.split(",")]
for q in P["sacconi"]:
    print(q); a=np.array([r[q] for r in P.values()]); [print("   ",n.ljust(10),np.round(r[q],2)) for n,r in P.items()]
    for n,v in G.items(): b=np.array([r[q] for r in v]); print("    "+n.ljust(10),np.round(b.mean(0),2),"sd",np.round(b.std(0,ddof=1),2))
