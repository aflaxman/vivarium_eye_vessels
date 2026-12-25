"""Rules of the removal against the published pairs, on scans taken apart: python cam_fit.py CANDIDATES.json OUT.json EYES [LAB]"""
import sys, json, pickle, os
import cam_lab
import numpy as np
from PIL import Image
sys.path[:0]=["/dev/shm/look2"]
from haze_fit3 import stats, N, W, pairs, get
from numbers14 import as_print
if __name__=="__main__":
    cands,out,eyes=json.load(open(sys.argv[1])),sys.argv[2],sys.argv[3].split(","); lab=sys.argv[4] if len(sys.argv)>4 else "labC"; P=np.array([stats(get(a),get(b)) for a,b in pairs.values()]); m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.04*np.abs(P.mean(0))+.01); res={"names":N,"published":P.tolist()}; K={e:pickle.load(open(f"/dev/shm/look2/{lab}/{e}.pkl","rb")) for e in eyes}; U={e:as_print(K[e]["sup"]) for e in eyes}
    for n,c in cands.items():
        v=np.array([stats(U[e],cam_lab.shown(K[e],**{k:tuple(x) if isinstance(x,list) else x for k,x in c.items()})[1]) for e in eyes]); z=np.clip((np.nanmean(v,0)-m)/sd,-4,4); L=float(np.sqrt((W*z**2).sum()/W.sum())); res[n]={"c":c,"loss":L,"mean":np.nanmean(v,0).tolist(),"z":z.tolist()}; print(f"{L:6.3f} {n:6s} {c}  worst "+", ".join(f"{N[i]} {z[i]:+.1f}" for i in np.argsort(-np.abs(z)*np.sqrt(W))[:6]),flush=True); json.dump(res,open(out,"w"))
