"""Kinds of haze against the published pairs: python haze_fit.py CANDIDATES.json OUT.json EYES WORKERS"""
import sys, json, pickle, os
sys.path[:0]=["SCRATCH/agents/pictures/scripts"]
import numpy as np, warnings
warnings.filterwarnings("ignore")
from multiprocessing import Pool
import haze_lab
def part(f):
    """the functions of a script without what it does when it runs"""
    s=open("SCRATCH/agents/pictures/scripts/"+f).read().split("\n"); s="\n".join(l for l in s if not l.startswith(("fam","for ","print","    v=","    V=","    if n=="))); n={"__name__":"part","__file__":f}; exec(compile(s,f,"exec"),n); return n
_h,_b,_u,_s=(part(f+".py") for f in ("haze_now","blobs","under_wide","seven_steps")); _q=part("blob_hub.py"); hub=_q["row"]; hz,pairs,bl,uw,ss=_h["row"],_h["pairs"],_b["row"],_u["row"],_s["row"]
from haze_where import get
def stats(s,d):
    h,b,u,v=hz(s,d),bl(s,d),uw(s,d),ss(s,d)
    w=hub(s,d)
    return np.array([*w[4:7],*h[:3],h[3],*h[5:8],*h[8:11],h[12],b[0],b[1],b[4],b[5],b[6],b[7],u[1],u[2],u[3],u[4],u[5],*v[:7],*v[14:21]])
N=["hub 0-40","hub 40-80","hub 80-120","floor mean","floor spread","floor 95","spread contrast","floor~up40","floor~up80","floor~up150","contr~up40","contr~up80","contr~up150","hazy share","top3","top8","up rank30 at blobs","up rank60","contrast at blobs","floor rank at stars","wide20","wide50","wide80","wide95","wide fine",*(f"p97 step{i}" for i in range(1,8)),*(f"p40 step{i}" for i in range(1,8))]
W=np.array([1.5,1.5,1.5,1,1,1,1,1,1,1,.5,.5,.5,1,1,1,1,1,1,.5,1,1,1,1,1,*[.6]*7,*[.6]*7])
def one(a):
    e,c=a; c=dict(c); grey=c.pop("grey",None); most,own,loss=c.pop("most",None),c.pop("own",None),c.pop("loss",None); k=pickle.load(open(f"SCRATCH/agents/pictures/scripts/lab/lab_{e}.pkl","rb")); _,p=haze_lab.shown(k,haze_lab.haze(k,int(e),**c),grey,most,own,loss); return stats(get(f"SCRATCH/agents/pictures/scripts/pk5p/pk_{e}.png"),np.asarray(p,float))
if __name__=="__main__":
    cands,out,eyes,w=json.load(open(sys.argv[1])),sys.argv[2],sys.argv[3].split(","),int(sys.argv[4]); P=np.array([stats(get(a),get(b)) for a,b in pairs.values()]); m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.04*np.abs(P.mean(0))+.01); res={"names":N,"published":P.tolist()}
    with Pool(w) as pool:
        for n,c in cands.items():
            v=np.array(pool.map(one,[(e,c) for e in eyes])); z=np.clip((np.nanmean(v,0)-m)/sd,-4,4); loss=float(np.sqrt((W*z**2).sum()/W.sum())); res[n]={"c":c,"loss":loss,"mean":np.nanmean(v,0).tolist(),"z":z.tolist()}; print(f"{loss:6.3f} {n:8s} {c}  worst "+", ".join(f"{N[i]} {z[i]:+.1f}" for i in np.argsort(-np.abs(z)*np.sqrt(W))[:6]),flush=True)
    json.dump(res,open(out,"w"))
