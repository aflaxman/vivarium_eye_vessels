"""The 51 numbers of haze_fit3.py for finished pictures with their own upper pictures: python stats3_of.py NAME=FOLDER ..."""
import sys, os; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
from haze_fit3 import stats, N, W, pairs, get
P=np.array([stats(get(a),get(b)) for a,b in pairs.values()]); m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.04*np.abs(P.mean(0))+.01); R={}
for a in sys.argv[1:]:
    n,f=a.split("="); R[n]=np.array([stats(get(f"{f}/pk_{e}.png"),np.asarray(get(f"{f}/pk_{e}_deep.png"),float)) for e in range(177,240) if os.path.exists(f"{f}/pk_{e}_deep.png")])
z={k:(np.nanmean(v,0)-m)/sd for k,v in R.items()}
print(f"{'':20s} published (least-most)   ",*[f"{k:>14s}" for k in R])
for i in np.argsort(-np.max([np.abs(x) for x in z.values()],0)): print(f"{N[i]:20s} {m[i]:6.3f} ({P[:,i].min():.3f}-{P[:,i].max():.3f})",*[f"{np.nanmean(v[:,i]):7.3f} {z[k][i]:+5.1f}" for k,v in R.items()])
print("misfit",{k:round(float(np.sqrt((W*np.clip(x,-4,4)**2).sum()/W.sum())),3) for k,x in z.items()},{k:len(v) for k,v in R.items()})
