"""The numbers between which the look lies: python asked_now.py NAME=PATTERN ... (deep pictures)"""
import sys, glob, os, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from multiprocessing import Pool
import order, ridge_dist, runs_now, lead, scatter
from haze_get import get, C
H=["along 50","along 80","along 110","along 150","along 200","across 50","across 80","across 110","lead 48","rim lead 48","across 540","s1 135 rim","height 10","height 25","height 50","height 75","height 90","height 95","a mm2 .3-.6","a mm2 .6-1","a mm2 2+","side 10","side 50","side 90","sd runs 30","sd runs 60","sd runs 100","sd runs 160","beside sd","length+bright"]
def of(p):
    d=get(p); o=order.row(d); r=ridge_dist.row(d); q=runs_now.row(d); s=scatter.stats(scatter.grey(p)); n=len(order.R); h=dict(zip(ridge_dist.H,r))
    return [*o[:5],*o[n:n+3],s["field lead 48"],s["rim lead 48"],s["field s2 48>540 across"],s["rim s1 135"],*[h[f"height {x}"] for x in (10,25,50,75,90,95)],h["a mm2 h .3-.6"],h["a mm2 h .6-1"],h["a mm2 h 2+"],*[h[f"side {x}"] for x in (10,50,90)],q[2],q[6],q[10],q[14],q[16],q[17]]
if __name__=="__main__":
    with Pool(int(os.environ.get("WORKERS","1"))) as pool:
        P=np.array(pool.map(of,[C+f"/controls_deep/{n}.png" for n in ("sacconi","singer","terheyden","zheng")])); V={a.split("=")[0]:np.array(pool.map(of,sorted(glob.glob(a.split("=")[1])))) for a in sys.argv[1:]}
    m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.03*np.abs(P.mean(0))); print(" "*16+"published (least-most)      "+" ".join(n.rjust(13) for n in V))
    for i,h in enumerate(H): print(h.ljust(16)+f"{m[i]:7.3f} ({P[:,i].min():7.3f}-{P[:,i].max():7.3f}) "+" ".join(f"{np.nanmean(v[:,i]):8.3f} {(np.nanmean(v[:,i])-m[i])/sd[i]:+4.1f}" for v in V.values()))
    print("root mean square of z".ljust(44)+" ".join(f"{np.sqrt(np.mean(((np.nanmean(v,0)-m)/sd)**2)):13.2f}" for v in V.values()))
