"""The grain of the deep dark middle where fine vessels of the upper layer lie above it, and where none do. python under_caps.py NAME:UP_PATTERN:DEEP_PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from deep_more import PAIRS
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def row(u,d):
    u,d=np.asarray(u,float),np.asarray(d,float); md,um=middle(d/255.); mu,um2=middle(u/255.); ins=nd.distance_transform_edt(md)*um; out=nd.distance_transform_edt(~mu)*um2; w=d[(~md)&(nd.distance_transform_edt(~md)*um>400)&~CORNER].mean()
    ring=(ins>40)&(out>40); hole=mu&(nd.distance_transform_edt(mu)*um2>60)&(ins>40); s=nd.gaussian_filter(u,.7); r=[ring.sum()*1e-4,hole.sum()*1e-4,d[ring].mean()/w,d[hole].mean()/w,(d[ring]<=1).mean(),(d[hole]<=1).mean()]
    if ring.sum()>800:
        q=np.quantile(s[ring],[.2,.4,.6,.8]); g=np.digitize(s,q); r+=[d[ring&(g==i)].mean()/w for i in range(5)]+[(d[ring&(g==i)]<=1).mean() for i in range(5)]
        a,b=s[ring]-s[ring].mean(),d[ring]-d[ring].mean(); r+=[(a*b).mean()/a.std()/b.std()]
    else: r+=[np.nan]*11
    return r
if __name__=="__main__":
    f=lambda r:" ".join(f"{v:5.2f}" for v in r[:2])+" | "+" ".join(f"{v:5.2f}" for v in r[2:6])+" | "+" ".join(f"{v:5.2f}" for v in r[6:11])+" | "+" ".join(f"{v:5.2f}" for v in r[11:16])+f" | {r[16]:5.2f}"
    print(" "*11+"mm2 ring, hole | mean ring, hole, black ring, hole | mean by fifths of the brightness above | black by the same | correlation")
    P=[(n,row(get(C+a),get(C+b))) for n,(a,b) in PAIRS.items()]; [print(n.ljust(11)+f(r)) for n,r in P]; print("mean".ljust(11)+f(np.nanmean([r for _,r in P],0)))
    for a in sys.argv[1:]: n,p,q,e=a.split(":"); print(n.ljust(11)+f(np.nanmean([row(get(p.replace("*",x)),get(q.replace("*",x))) for x in e.split(",")],0)))
