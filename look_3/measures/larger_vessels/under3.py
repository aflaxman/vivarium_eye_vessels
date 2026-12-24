"""Quantiles of the deep picture (over its own mean) by the brightness of the upper one at the place"""
import sys; sys.argv, F = sys.argv[:1], sys.argv[1:]
from pathlib import Path
import numpy as np
exec(open('/dev/shm/look2/under.py').read().split("def row")[0])
Q=(20,40,60,80,90,97)
def row(up,deep):
    u,d=get(up),get(deep); u=u/np.percentile(u[OK],99.5); d=d/d[OK].mean(); o=[]
    for a,b in zip(E[:-1],E[1:]): k=OK&(u>a)&(u<=b); o.append([np.percentile(d[k],q) if k.sum()>60 else np.nan for q in Q])
    return o
pairs={"sacconi":("/look10_reader_kit/real/real_1.png","/controls_deep/sacconi.png"),"singer":("/look10_reader_kit/real/real_2.png","/controls_deep/singer.png"),"terheyden":("/controls_19/terheyden.png","/controls_deep/terheyden.png"),"zheng":("/controls_19/zheng.png","/controls_deep/zheng.png")}
def show(n,o):
    o=np.array(o); print(n); [print(f"   {q:3d}th  "+" ".join("%5.2f"%v for v in o[:,i])) for i,q in enumerate(Q)]
print("brightness above up to",E[1:]); R={n:row(C+u,C+d) for n,(u,d) in pairs.items()}; show("PRINTS, mean of three (without zheng)",np.nanmean([R[n] for n in ("sacconi","singer","terheyden")],0)); show("zheng",R["zheng"])
for g in F:
    f,only=(g.split(":")+[None])[:2]; V={}
    for p in sorted(Path(f).glob("*_deep.png")):
        n,e=p.stem.replace("_deep","").rsplit("_",1)
        if only and n!=only: continue
        V.setdefault(n,[]).append(row(str(p.with_name(f"{n}_{e}.png")),str(p)))
    for n,o in V.items(): show(n,np.nanmean(np.array(o),0))
