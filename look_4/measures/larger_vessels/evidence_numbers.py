"""The numbers that the evidence of the deep slab's camera cites, of the four published pairs and of a folder of finished pictures: python evidence_numbers.py FOLDER"""
import sys, glob, json; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
import cam_fit2 as f
P=f.published(); m,sd=f.scale(P); d=sys.argv[1]; F=sorted(glob.glob(d+"/pk_*_deep.png")); V=np.array([f.stats(f.get(p.replace("_deep","")),np.asarray(f.get(p),float)) for p in F]); i={n:k for k,n in enumerate(f.N)}; s=lambda v: " ".join(f"{x:.2f}" for x in v)
for g in ("p97 step","p40 step"): k=[i[f"{g}{j}"] for j in range(1,8)]; print(g,"published",s(P[:,k].mean(0)),"| mine",s(np.nanmean(V[:,k],0)))
for g in ("middle grain","middle mean","ghost corr","hub 0-40","hub 40-80","hub 80-120"): k=i[g]; print(g,f"published {P[:,k].mean():.3f} ({P[:,k].min():.3f} to {P[:,k].max():.3f}) | mine {np.nanmean(V[:,k]):.3f} ({np.nanmin(V[:,k]):.3f} to {np.nanmax(V[:,k]):.3f})")
n=len(f.N3); z=(np.nanmean(V,0)-m)/sd; o=np.argsort(-np.abs(z[:n])); print("the first",n,"numbers: greatest",[(f.N[j],round(float(z[j]),1)) for j in o[:8]],"mean of |z|",round(float(np.nanmean(np.abs(z[:n]))),2)); print("pictures",len(F))
