"""How far the direction of a line is that of the lines about it: the mean of cos 2(difference of the directions), weighted by the strengths of both, at a distance along the line, across it and on the diagonal: python order.py NAME=PATTERN ...  (deep pictures; places over 60 um from the rim, and apart: within 400 um of it, farther out)"""
import sys, glob, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from stars_now import tensor, yy, xx, CORNER, middle
R=(50,80,110,150,200,250,300,400,500,650,800)
def row(d,s=1.2,near=None):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; f=(o>60)&~CORNER&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=4)
    if near=="rim": g=f&(o<400)
    elif near=="far": g=f&(o>=400)
    else: g=f
    l,t=tensor(d/d[f].mean(),s); l=np.minimum(l,np.percentile(l[f],97)); L=l*f; u,v=L*np.cos(2*t),L*np.sin(2*t); y,x=np.nonzero(g&(l>np.percentile(l[f],60))); c,q=np.cos(t[y,x]),np.sin(t[y,x]); w=l[y,x]; c2,q2=np.cos(2*t[y,x]),np.sin(2*t[y,x]); out=[]
    for a in (0,90,45):
        ca,sa=np.cos(np.deg2rad(a)),np.sin(np.deg2rad(a)); dx,dy=c*ca-q*sa,q*ca+c*sa
        for r in R:
            num=den=0.
            for z in ((1,-1) if a!=45 else (1,-1)):
                at=[y+z*dy*r/10,x+z*dx*r/10]; U,V,W=(nd.map_coordinates(k,at,order=1,cval=0.) for k in (u,v,L)); num+=(w*(U*c2+V*q2)).sum(); den+=(w*W).sum()
            out.append(num/max(den,1e-9))
    return np.array(out)
if __name__=="__main__":
    zone=None; A=[a for a in sys.argv[1:] if "=" in a]
    import os
    for zone in ((None,"rim","far") if not os.environ.get("ONE") else (None,)):
        P=np.array([row(get(C+f"/controls_deep/{n}.png"),near=zone) for n in ("sacconi","singer","terheyden","zheng")]); V=[(a.split("=")[0],np.array([row(get(f),near=zone) for f in sorted(glob.glob(a.split("=")[1]))])) for a in A]; n=len(R)
        for j,w in enumerate(("along","across","diagonal")[:int(os.environ.get("ROWS","3"))]):
            k=slice(j*n,(j+1)*n); print((str(zone or "all")+" "+w).ljust(16)+" ".join(f"{r}".rjust(6) for r in R)); print("published".ljust(16)+" ".join(f"{z:6.3f}" for z in P.mean(0)[k])); print("  least".ljust(16)+" ".join(f"{z:6.3f}" for z in P.min(0)[k])); print("  most".ljust(16)+" ".join(f"{z:6.3f}" for z in P.max(0)[k]))
            for q,v in V: print(q.ljust(16)+" ".join(f"{z:6.3f}" for z in v.mean(0)[k]))
