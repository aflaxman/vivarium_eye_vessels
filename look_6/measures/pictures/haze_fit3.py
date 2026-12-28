"""haze_fit2.py with the copy of the upper picture's fine structure among what is compared: python haze_fit3.py CANDIDATES.json OUT.json EYES [LAB]"""
import sys, json, pickle, os; sys.path[:0]=["SCRATCH/agents/pictures/scripts"]
import numpy as np
from haze_fit import stats as stats0, N as N0, W as W0, pairs, get
import haze_lab2
from scipy import ndimage as nd
from haze_where import maps, CORNER, middle
fine=lambda a,s=4.: nd.gaussian_filter(a,.8)-nd.gaussian_filter(a,s)
yy,xx=np.mgrid[:300,:300]; E=np.minimum.reduce([yy,xx,299-yy,299-xx])
def copy(s,d):
    d=np.asarray(d,float); s=np.asarray(s,float); m,um=middle(d/255.); f=~m&(~CORNER)&(E>=8)&(nd.distance_transform_edt(~m)*um>200); g=d/d[f].mean(); u=s/np.percentile(s[f],99); a,b=fine(g),fine(u); w=nd.gaussian_filter(np.minimum(u,1.),2.); q=np.percentile(w[f],(33,67)); c=lambda k: np.corrcoef(a[k],b[k])[0,1]; k=np.cov(a[f],b[f]); r=nd.distance_transform_edt(m)*um; i=r>150
    return np.array([c(f),c(f&(w<q[0])),c(f&(w>=q[1])),k[0,1]/k[1,1],g[i].mean(),fine(g,2.6)[i].std()])
N=N0+["copy all","copy dark","copy bright","copy slope","middle mean","middle grain"]; W=np.r_[W0,[2.,1.,1.5,1.5,1.,1.]]
def stats(s,d): return np.r_[stats0(s,np.asarray(d,float)),copy(s,d)]
if __name__=="__main__":
    cands,out,eyes=json.load(open(sys.argv[1])),sys.argv[2],sys.argv[3].split(","); P=np.array([stats(get(a),get(b)) for a,b in pairs.values()]); m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.04*np.abs(P.mean(0))+.01); res={"names":N,"published":P.tolist()}; U={e:get(f"SCRATCH/agents/pictures/scripts/pk5p/pk_{e}.png") for e in eyes}; K={}
    for n,c in cands.items():
        c=dict(c); f,grey,loss,rough,held=c.pop("noise"),c.pop("grey"),c.pop("loss"),c.pop("rough",0.),c.pop("held",0.); v=[]
        for e in eyes:
            if (f,e) not in K: K[f,e]=pickle.load(open(("SCRATCH/agents/pictures/scripts/lab" if f=="1" else f"SCRATCH/agents/pictures/scripts/lab_n{f}")+f"/lab_{e}.pkl","rb"))
            k=K[f,e]; v.append(stats(U[e],np.asarray(haze_lab2.shown(k,haze_lab2.haze(k,int(e),**c),grey,loss,rough,int(e),held=held)[1],float)))
        v=np.array(v); z=np.clip((np.nanmean(v,0)-m)/sd,-4,4); L=float(np.sqrt((W*z**2).sum()/W.sum())); res[n]={"c":cands[n],"loss":L,"mean":np.nanmean(v,0).tolist(),"z":z.tolist()}; print(f"{L:6.3f} {n:6s} {cands[n]}  worst "+", ".join(f"{N[i]} {z[i]:+.1f}" for i in np.argsort(-np.abs(z)*np.sqrt(W))[:6]),flush=True)
        json.dump(res,open(out,"w"))
