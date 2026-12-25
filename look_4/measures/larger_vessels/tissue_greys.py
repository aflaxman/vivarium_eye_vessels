"""The greys of the tissue of superficial pictures outside the dark centre, and of the centre over them"""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"]
import numpy as np
from mid_sup import g, N, mid, row
from greys2 import outside
fam={"published":[N+"look10_reader_kit/real/real_1.png",N+"look10_reader_kit/real/real_2.png",N+"controls_19/terheyden.png",N+"controls_19/zheng.png",N+"controls_19/kawai_234um_scale.png"]}
for a in sys.argv[1:]:
    n,p,e=a.split(":"); fam[n]=[p.replace("*",x) for x in e.split(",")]
Q=(20,40,60,80,90,97)
print(f"{'':16s} mean  black white  "+" ".join(f"{q:4d}%" for q in Q)+"  centre: mean  sd  95 % ; sd over the median of the tissue, over its mean")
for n,fs in fam.items():
    R=[]
    for f in fs:
        d=g(f)
        try: o=outside((d*255).astype(np.uint8))
        except Exception: continue
        v=d[o]; c=row(d) if d.shape==(300,300) else [np.nan]*8
        R.append([v.mean(),(v<.004).mean(),(v>.99).mean(),*np.percentile(v,Q),c[1],c[2],c[3],c[2]/np.median(v),c[2]/v.mean()])
    R=np.array(R)
    for t,h in (("least",np.nanmin),("mean",np.nanmean),("most",np.nanmax)): print(f"{n:10s}{t:6s}"+" ".join(f"{x:5.3f}" for x in h(R,0)))
