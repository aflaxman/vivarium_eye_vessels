"""How strongly fine lines share a direction at a place (scatter.py's lead, 40 um about it) and how their energy changes over 540 um, by wavelength: python lead.py NAME=PATTERN ...  (PATTERN of deep pictures)"""
import sys, glob, os, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from multiprocessing import Pool
import scatter
from scatter import stats, REAL, C, grey
W=["field lead 48","field lead 67","rim lead 48","rim lead 67","field s2 48>540 across","field s2 67>540 across","field s2 48>95 along","rim s1 135","rim s1 67"]
def of(p): s=stats(grey(p)); return [s[k] for k in W]
if __name__=="__main__":
    with Pool(int(os.environ.get("WORKERS","1"))) as pool:
        P=np.array(pool.map(of,list(REAL.values()))); V={}
        for a in sys.argv[1:]: n,p=a.split("="); V[n]=np.array(pool.map(of,sorted(glob.glob(p))))
    m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.02*np.abs(P.mean(0))); print(" "*24+"published (least-most)     "+" ".join(n.rjust(12) for n in V))
    for i,h in enumerate(W): print(h.ljust(24)+f"{m[i]:.3f} ({P[:,i].min():.3f}-{P[:,i].max():.3f})     "+" ".join(f"{v[:,i].mean():7.3f} {(v[:,i].mean()-m[i])/sd[i]:+4.1f}" for v in V.values()))
