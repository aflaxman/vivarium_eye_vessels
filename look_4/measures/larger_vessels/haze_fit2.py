"""haze_fit.py with haze_lab2.py: python haze_fit2.py CANDIDATES.json OUT.json EYES"""
import sys, json, pickle, os; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from haze_fit import stats, N, W, pairs, get
import haze_lab2
if __name__=="__main__":
    cands,out,eyes=json.load(open(sys.argv[1])),sys.argv[2],sys.argv[3].split(","); P=np.array([stats(get(a),get(b)) for a,b in pairs.values()]); m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.04*np.abs(P.mean(0))+.01); res={"names":N,"published":P.tolist()}; U={e:get(f"/dev/shm/look2/pk5p/pk_{e}.png") for e in eyes}; K={}
    for n,c in cands.items():
        c=dict(c); f,grey,loss,rough,held=c.pop("noise"),c.pop("grey"),c.pop("loss"),c.pop("rough",0.),c.pop("held",0.); v=[]
        for e in eyes:
            if (f,e) not in K: K[f,e]=pickle.load(open(("/dev/shm/look2/lab" if f=="1" else f"/dev/shm/look2/lab_n{f}")+f"/lab_{e}.pkl","rb"))
            k=K[f,e]; v.append(stats(U[e],np.asarray(haze_lab2.shown(k,haze_lab2.haze(k,int(e),**c),grey,loss,rough,int(e),held=held)[1],float)))
        v=np.array(v); z=np.clip((np.nanmean(v,0)-m)/sd,-4,4); L=float(np.sqrt((W*z**2).sum()/W.sum())); res[n]={"c":cands[n],"loss":L,"mean":np.nanmean(v,0).tolist(),"z":z.tolist()}; print(f"{L:6.3f} {n:6s} {cands[n]}  worst "+", ".join(f"{N[i]} {z[i]:+.1f}" for i in np.argsort(-np.abs(z)*np.sqrt(W))[:5]),flush=True)
    json.dump(res,open(out,"w"))
