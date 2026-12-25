"""The numbers of haze_fit.py for finished pictures: python stats_of.py NAME=DEEP_PATTERN ...   (the upper picture is that of pk5p, or of the same folder where NAME ends with +)"""
import sys, glob, os; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
from haze_fit import stats, N, pairs, W
from haze_where import get
P=np.array([stats(get(a),get(b)) for a,b in pairs.values()]); m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.04*np.abs(P.mean(0))+.01); R={"published":P}
for a in sys.argv[1:]:
    n,p=a.split("="); V=[]
    for e in range(186,195):
        f=p.replace("*",str(e))
        if not os.path.exists(f): continue
        s=f.replace("_deep","") if n.endswith("+") else f"/dev/shm/look2/pk5p/pk_{e}.png"; V.append(stats(get(s),np.asarray(get(f),float)))
    R[n]=np.array(V)
print(f"{'':22s}",*[f"{k[:12]:>12s}" for k in R])
for i,n in enumerate(N): print(f"{n:22s}",*[f"{np.nanmean(v[:,i]):12.3f}" for v in R.values()])
print("loss",{k:round(float(np.sqrt((W*np.clip((np.nanmean(v,0)-m)/sd,-4,4)**2).sum()/W.sum())),3) for k,v in R.items()})
