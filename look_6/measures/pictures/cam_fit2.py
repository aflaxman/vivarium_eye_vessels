"""Rules of the removal and noises against the published pairs, on scans taken apart by cam_lab2: python cam_fit2.py CANDIDATES.json OUT.json EYES LAB [WORKERS]   (haze_fit3's 51 numbers and 21 more: the copy of the upper vessels inside the dark middle, its mean grey and its grain by the distance from the rim, and the strength of the lines about gathering points)"""
import sys, json, pickle, os
sys.path[:0]=["SCRATCH/agents/pictures/scripts"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
from haze_fit3 import stats as stats3, N as N3, W as W3, pairs, get
as_print=None
import grain_deep, ghost_mid, stars_now, psd
from lean import middle, CORNER, E
from scipy import ndimage as nd
def middle_of(s,d):
    d=np.asarray(d,float); s=np.asarray(s,float); m,um=middle(d/255.); r=nd.distance_transform_edt(m)*um; f=r>60; field=~m&(~CORNER)&(E>=6)&(nd.distance_transform_edt(~m)*um>150); g=d/d[field].mean(); u=nd.gaussian_filter(s,.8)/np.percentile(s[field],99); fine=lambda a: nd.gaussian_filter(a,.8)-nd.gaussian_filter(a,4.); lit=f&(nd.gaussian_filter(u,3)>.1)
    c=np.corrcoef(fine(g)[lit],fine(s)[lit])[0,1] if lit.sum()>300 else np.nan; hi,lo=f&(u>.3),f&(u<.08); q=g[hi].mean()-g[lo].mean() if min(hi.sum(),lo.sum())>40 else np.nan; b=nd.gaussian_filter(g,.6)-nd.gaussian_filter(g,2.6); o=[c,q]
    for x in (g,b):
        for a,z in grain_deep.B: w=(r>a)&(r<=z); o.append(np.nan if w.sum()<60 else x[w].mean() if x is g else x[w].std())
    k=stars_now.row(d)["bright"]; return np.r_[o,k[:4]/k[7:].mean()]
N=N3+["ghost corr","ghost grey",*(f"in mean {a}" for a,_ in grain_deep.B),*(f"in grain {a}" for a,_ in grain_deep.B),*(f"star {a}" for a in (20,50,80,120)),*(f"{w} {h} {a}" for w in ("field","middle") for h in ("rows","cols") for a in psd.P[:8])]; W=np.r_[W3,2.,2.,[.7]*6,[.7]*6,[1.]*4,*[[0.,.6,.6,.6,.6,.6,.6,.6]]*4]
def stats(s,d): z=psd.row(d); return np.r_[stats3(s,d),middle_of(s,d),*(100*z[i,j,:8] for i in (0,1) for j in (1,2))]
K,U={},{}
def one(a):
    lab,e,c=a
    if (lab,e) not in K: K[lab,e]=pickle.load(open(f"SCRATCH/agents/pictures/scripts/{lab}/{e}.pkl","rb")); U[lab,e]=as_print(K[lab,e]["sup"])
    return stats(U[lab,e],cam_lab2.shown(K[lab,e],**{k:tuple(x) if isinstance(x,list) else x for k,x in c.items()})[1])
def published(): return np.array([stats(get(a),get(b)) for a,b in pairs.values()])
def scale(P): m=P.mean(0); return m,np.maximum(P.std(0,ddof=1),.05*np.abs(m)+.01)
def misfit(v,m,sd): z=np.clip((np.nanmean(v,0)-m)/sd,-4,4); return float(np.sqrt((W*z**2).sum()/W.sum())),z
if __name__=="__main__":
    cands,out,eyes,lab=json.load(open(sys.argv[1])),sys.argv[2],sys.argv[3].split(","),sys.argv[4]; w=int(sys.argv[5]) if len(sys.argv)>5 else 3; P=published(); m,sd=scale(P); res={"names":N,"published":P.tolist()}
    with Pool(w) as pool:
        for n,c in cands.items(): v=np.array(pool.map(one,[(lab,e,c) for e in eyes],chunksize=1)); L,z=misfit(v,m,sd); res[n]={"c":c,"loss":L,"mean":np.nanmean(v,0).tolist(),"z":z.tolist()}; print(f"{L:6.3f} {n:6s} {c}  worst "+", ".join(f"{N[i]} {z[i]:+.1f}" for i in np.argsort(-np.abs(z)*np.sqrt(W))[:8]),flush=True); json.dump(res,open(out,"w"))
