"""How many branches variants of the crowns have at distances from the foot: python crown_count.py VARIANTS.json  (names of parameters crown_*)"""
import sys,json; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"]
import numpy as np
from vivarium_eye_vessels.retina import crowns, tissue
g=np.random.default_rng(4); n=9; X,Y=np.meshgrid(np.arange(n)*.62,np.arange(n)*.62); X=(X+g.uniform(-.12,.12,X.shape)).ravel(); Y=(Y+g.uniform(-.12,.12,Y.shape)).ravel(); names=tissue.hash_u64(np.uint64(77),1,np.arange(len(X))); inner=(X>.5)&(Y>.5)&(X<X.max()-.5)&(Y<Y.max()-.5)
V=json.load(open(sys.argv[1]))
print("branches at 0.04 0.07 0.10 0.15 0.20 0.30 mm (mean; 10 and 90 %)  | lumens there | mm of crown a foot")
for q,v in V.items():
    rule=crowns.Rule(**{k[6:]:tuple(x) if isinstance(x,list) else x for k,x in v.items() if k.startswith("crown_") and k!="crown_venule"}); c=crowns.grow(names,X,Y,lambda x,y: np.ones(np.shape(x),bool),.0069,rule); p=c.parent; k=p>=0; d=np.hypot(c.x-X[c.foot],c.y-Y[c.foot]); a,b=d[p[k]],d[k]; f=c.foot[k]; L=np.hypot(c.x[k]-c.x[p[k]],c.y[k]-c.y[p[k]]); out,lum=[],[]
    for R in (.04,.07,.1,.15,.2,.3): m=(np.minimum(a,b)<=R)&(np.maximum(a,b)>R); cnt=np.bincount(f[m],minlength=len(X))[inner]; out.append(f"{cnt.mean():.1f} ({np.percentile(cnt,10):.0f}-{np.percentile(cnt,90):.0f})"); lum.append(f"{c.lumen[k][m].mean()/.0069:.2f}")
    print(f"{q:8s} "+"  ".join(out)+" | "+" ".join(lum)+f" | {np.bincount(f,L,len(X))[inner].mean():.2f}")
