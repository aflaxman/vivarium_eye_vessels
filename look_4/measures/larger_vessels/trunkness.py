"""Whether the gathering places of a deep picture are points or small trees: for the 8 strongest, the longest bright stretch through them (a ridge followed both ways from the place while it stays above .75 of its brightness at the place), its mean brightness over that of the lines about it (50 to 200 um off), and how unequal the arms are: python trunkness.py NAME=PATTERN ..."""
import sys, glob, os, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from haze_where import get, maps
from haze_fit import pairs
from stars_now import tensor, score, yy, xx
import follow
from bed_knows import ridges
src=open("/dev/shm/look2/blobs.py").read(); exec(src[src.index("def tops"):src.index("def row")])
def row(a,n=8):
    s,d=get(a[0]),get(a[1]); f=maps(s,d)[0]; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=f&(E>=25); g=np.asarray(d,float); q=g/g[f].mean(); l,t=tensor(q); st=score(l,t,20,160); ay,ax=tops(np.where(f,st,-9),f,n,60); g1=nd.gaussian_filter(q,.8); R,l2,t2=ridges(q); lev=np.median(g1[R&f]); out=[]
    for y,x in zip(ay,ax):
        # the brightest ridge pixel within 50 um is where the tree is entered; the walk goes both ways along it
        D=np.hypot(yy-y,xx-x); w=R&(D<=5.); 
        if not w.any(): continue
        yk,xk=np.nonzero(w); v=nd.uniform_filter(g1,3)[yk,xk]; best=None
        for i in np.argsort(-v)[:6]:
            y0,x0=yk[i].astype(float),xk[i].astype(float); th=t2[yk[i],xk[i]]; prof=[]
            for sg in (0,np.pi): p,_,_=follow.walk(g1,l2,t2,np.array([y0]),np.array([x0]),np.array([th+sg])); prof.append(p[0])
            b0=np.mean([prof[0][:3].mean(),prof[1][:3].mean()]); lens=[]; tot=[]
            for p in prof:
                sm=nd.uniform_filter1d(p,3); low=np.nonzero(sm<max(.75*b0,1.15*lev))[0]; k=low[0] if len(low) else len(p); lens.append(k); tot.append(p[:max(k,1)])
            L=sum(lens)*10; m=np.concatenate(tot).mean()/lev
            if best is None or L*m>best[0]*best[1]: best=(L,m)
        ring=R&(D>5)&(D<=20); h=g1[ring]/lev; out.append([best[0],best[1],np.percentile(h,95),np.percentile(h,50),np.percentile(h,95)/np.percentile(h,50)])
    o=np.array(out); o=o[np.argsort(-o[:,0]*o[:,1])]; return np.r_[o[:3].mean(0),o.mean(0)]
if __name__=="__main__":
    print("strongest three: length um of the bright stretch, its brightness | lines within 50-200 um: 95 %, 50 %, ratio || the same for all eight"); s=lambda v:f"{v[0]:5.0f} {v[1]:.2f} | {v[2]:.2f} {v[3]:.2f} {v[4]:.2f} || {v[5]:5.0f} {v[6]:.2f} | {v[7]:.2f} {v[8]:.2f} {v[9]:.2f}"
    with Pool(int(os.environ.get("WORKERS","1"))) as pool:
        P=np.array(pool.map(row,list(pairs.values()))); [print(k.ljust(12),s(v)) for k,v in zip(pairs,P)]; print("published".ljust(12),s(P.mean(0)))
        for a in sys.argv[1:]: n,p=a.split("="); F=sorted(glob.glob(p)); V=np.array(pool.map(row,[(f.replace("_deep",""),f) for f in F])); print(n.ljust(12),s(V.mean(0))); print("  sd".ljust(12),s(V.std(0,ddof=1)))
