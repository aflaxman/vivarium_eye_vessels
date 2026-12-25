"""How far lines go on, how bright the hubs' centres are and how brightness varies between and within lines, for finished pictures: python lines_of.py NAME=FOLDER ...   (FOLDER with pk_EYE.png and pk_EYE_deep.png)"""
import os, sys, glob, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from multiprocessing import Pool
import beads, follow, hub_core, runs_of, scatter
from haze_get import get
scatter.REF=beads.grey(beads.SPEC["greys"])
def one(a):
    s,d=a; b=beads.row(beads.g(d)); f=follow.row(get(d)); h=hub_core.row(get(s),get(d)); r=runs_of.row(get(d)); return np.r_[b[0],b[2],b[3],b[9],b[11],f[0],f[6],f[12],f[18],f[8],f[20],h[0],h[1],h[7],r[6],r[10],r[7],r[11],b[12]]
H=["change 10","change 30","change 50","on 80","on 200","far 20-50","far 50-80","far 80-95","far 95+","300 mid","300 top","core/crest","disc/crest","core/near","between 60","between 100","within 60","within 100","spread"]
if __name__=="__main__":
    from haze_fit import pairs
    C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
    with Pool(int(os.environ.get("WORKERS","2"))) as pool:
        P=np.array(pool.map(one,[p for p in pairs.values()])); R={}
        for a in sys.argv[1:]: n,d=a.split("="); F=sorted(glob.glob(d+"/pk_*_deep.png")); R[n]=np.array(pool.map(one,[(f.replace("_deep",""),f) for f in F]))
    m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.03*np.abs(P.mean(0))); print(" "*12+"published (least-most)       "+" ".join(n.rjust(13) for n in R))
    for i,h in enumerate(H): print(h.ljust(12)+f"{m[i]:7.3f} ({P[:,i].min():.3f}-{P[:,i].max():.3f}) "+" ".join(f"{v[:,i].mean():8.3f} {(v[:,i].mean()-m[i])/sd[i]:+4.1f}" for v in R.values()))
    print("mean of |z|".ljust(34)+" ".join(f"{np.abs((v.mean(0)-m)/sd).mean():13.2f}" for v in R.values()), {k:len(v) for k,v in R.items()})
