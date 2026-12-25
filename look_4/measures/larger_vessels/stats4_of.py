"""The 72 numbers of cam_fit2.py for finished pictures with their own upper pictures: python stats4_of.py [-a] NAME=FOLDER ...  (-a: all numbers, else the 26 most apart)"""
import sys, os; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
import cam_fit2 as f
P=f.published(); m,sd=f.scale(P); R={}; A=[a for a in sys.argv[1:] if a!="-a"]
for a in A: n,d=a.split("="); R[n]=np.array([f.stats(f.get(f"{d}/pk_{e}.png"),np.asarray(f.get(f"{d}/pk_{e}_deep.png"),float)) for e in range(177,260) if os.path.exists(f"{d}/pk_{e}_deep.png")])
z={k:(np.nanmean(v,0)-m)/sd for k,v in R.items()}; o=np.argsort(-np.max([np.abs(x) for x in z.values()],0)); print(f"{'':20s} published (least-most)   ",*[f"{k:>14s}" for k in R])
for i in (o if "-a" in sys.argv else o[:26]): print(f"{f.N[i]:20s} {m[i]:6.3f} ({P[:,i].min():.3f}-{P[:,i].max():.3f})",*[f"{np.nanmean(v[:,i]):7.3f} {z[k][i]:+5.1f}" for k,v in R.items()])
print("misfit",{k:round(f.misfit(v,m,sd)[0],3) for k,v in R.items()},{k:len(v) for k,v in R.items()})
