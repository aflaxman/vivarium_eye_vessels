"""The grain of the dark middle of superficial pictures by the distance to its rim (the outermost place that no vessel reaches): mean and spread over the mean of the tissue. python grain_rim.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from mid_sup import g, N, mid
sys.path.insert(0,"/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles")
from greys2 import outside
Z=((0,30),(30,60),(60,100),(100,150),(150,220),(220,400))
def row(d):
    # the middle: what a circle of 30 um that touches no bright line can reach from the centre
    t=d[outside((d*255).astype(np.uint8))].mean(); s=nd.gaussian_filter(d,1.2); wall=s>0.62*np.percentile(s,75)
    free=nd.distance_transform_edt(~wall)>=3.; lab,n=nd.label(free); m0=mid(d); k=np.bincount(lab[m0&(lab>0)]).argmax(); m=nd.binary_dilation(lab==k,iterations=3)&~wall
    m=nd.binary_fill_holes(m); r=nd.distance_transform_edt(m)*10
    out=[m.sum()*1e-4]
    for a,b in Z:
        q=(r>a)&(r<=b); out+=[d[q].mean()/t,d[q].std()/t] if q.sum()>40 else [np.nan,np.nan]
    return out
fam={"published":[N+"look10_reader_kit/real/real_1.png",N+"look10_reader_kit/real/real_2.png",N+"controls_19/terheyden.png",N+"controls_19/zheng.png"]}
for a in sys.argv[1:]:
    n,p,e=a.split(":"); fam[n]=[p.replace("*",x) for x in e.split(",")]
print(" "*18+"mm2 | mean over the tissue's: "+" ".join(f"{a}-{b}" for a,b in Z)+" | spread")
for n,fs in fam.items():
    R=np.array([row(g(f)) for f in fs])
    if n=="published":
        for f,v in zip(("sacconi","singer","terheyden","zheng"),R): print(f"  {f:14s}{v[0]:5.2f} | "+" ".join(f"{x:5.3f}" for x in v[1::2])+" | "+" ".join(f"{x:5.3f}" for x in v[2::2]))
    v=np.nanmean(R,0); print(f"{n:16s}{v[0]:5.2f} | "+" ".join(f"{x:5.3f}" for x in v[1::2])+" | "+" ".join(f"{x:5.3f}" for x in v[2::2]))
