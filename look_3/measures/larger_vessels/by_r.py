"""The deep picture by the distance to the centre of its dark middle: mean level, 97th percentile, spread at fine (10-25 um) against coarse (25-60 um) detail; each over the value of the whole."""
import sys; sys.argv, F = sys.argv[:1], sys.argv[1:]
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
yy,xx=np.mgrid[:300,:300]; B=((650,850),(850,1050),(1050,1300),(1300,1600),(1600,2100))
def row(p):
    d=get(p); s=nd.gaussian_filter(d,4.); c=s[90:210,90:210]; m=s<np.percentile(c,12); lab,n=nd.label(m); k=np.bincount(lab[90:210,90:210].ravel()); k[0]=0; cy,cx=nd.center_of_mass(lab==k.argmax()); r=10*np.hypot(yy-cy,xx-cx); ok=~((yy<45)&(xx<45)); a=ok&(r>600)
    fine=(d-nd.gaussian_filter(d,1.2))**2; mid=(nd.gaussian_filter(d,1.2)-nd.gaussian_filter(d,3.))**2; o=[]
    for lo,hi in B:
        k=ok&(r>=lo)&(r<hi); o.append([d[k].mean()/d[a].mean(),np.percentile(d[k],97)/np.percentile(d[a],97),np.sqrt(mid[k].mean()/mid[a].mean()),np.sqrt(fine[k].mean()/mid[k].mean())])
    return np.array(o)
def show(n,o): print(n.ljust(12)," | ".join(" ".join("%.2f"%v for v in o[:,j]) for j in range(4)))
print("from the middle",B,"um: mean level | 97th percentile | spread at 25-60 um | fine over middle detail"); R=[row(C+f"/controls_deep/{n}.png") for n in ("sacconi","singer","terheyden","zheng")]
for n,o in zip(("sacconi","singer","terheyden","zheng"),R): show(n,o)
show("PRINTS",np.mean(R,0))
for g in F:
    f,only=(g.split(":")+[None])[:2]; V={}
    for p in sorted(Path(f).glob("*_deep.png")):
        n,e=p.stem.replace("_deep","").rsplit("_",1)
        if only and n!=only: continue
        V.setdefault(n,[]).append(row(str(p)))
    for n,o in V.items(): show(n,np.mean(o,0))
