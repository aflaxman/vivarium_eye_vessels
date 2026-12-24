"""Across the rim of the dark middle in steps of 40 um, inside (below 0) and outside: how much ridge there is, how bright the brightest are, and how many ridges stand there; deep pictures (or upper, with 'up')."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from haze_get import get, C
from grain_mid import middle
np.set_printoptions(linewidth=230,suppress=True)
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); S=[-220,-180,-140,-100,-60,-20,20,60,100,140,180,220,260,300,360,440]
def row(p):
    d=get(p)/255.; m,um=middle(d); t=np.where(m,-nd.distance_transform_edt(m),nd.distance_transform_edt(~m))*um; w=np.percentile(d,99.5); s=nd.gaussian_filter(d,.8); o={}; far=(t>300)&~CORNER
    H=[nd.gaussian_filter(d,1.3,order=x) for x in ((2,0),(1,1),(0,2))]; r=np.maximum(-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2,0); r0=r[far].mean(); q95=np.percentile(r[far],95); q80=np.percentile(r[far],80)
    ks=[(t>a)&(t<=b)&~CORNER for a,b in zip(S[:-1],S[1:])]
    o["ridge"]=[r[k].mean()/r0 for k in ks]; o["share above the 80th"]=[(r[k]>q80).mean()/.2 for k in ks]; o["share above the 95th"]=[(r[k]>q95).mean()/.05 for k in ks]
    o["half-bright over bright"]=[((r[k]>q80*.45)&(r[k]<=q80)).mean()/max((r[k]>q80).mean(),1e-6)/ (((r[far]>q80*.45)&(r[far]<=q80)).mean()/.2) for k in ks]
    th=0.5*np.arctan2(2*H[1],H[2]-H[0])+np.pi/2; gy,gx=np.gradient(nd.gaussian_filter(t,4.0)); rad=np.arctan2(gy,gx); o["across the rim (cos 2a)"]=[(r[k]*np.cos(2*(th[k]-rad[k]))).sum()/r[k].sum() for k in ks]
    return o
if __name__=="__main__":
    P={n:row(C+f"/controls_deep/{n}.png") for n in ("sacconi","singer","terheyden","zheng")}; G={}
    for g in sys.argv[1:]: f,e=g.split(":"); G[f.split("/")[1][:9]]=[row(f.replace("*",x)) for x in e.split(",")]
    print("um from the rim".ljust(14),"  ".join(f"{a:4d}" for a in S))
    for q in P["sacconi"]:
        print(q); a=np.array([r[q] for r in P.values()]); [print("   ",n.ljust(10),np.round(r[q],2)) for n,r in P.items()]; print("    prints    ",np.round(a.mean(0),2))
        for n,v in G.items(): b=np.array([r[q] for r in v]); print("    "+n.ljust(10),np.round(b.mean(0),2))
