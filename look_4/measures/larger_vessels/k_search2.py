"""A search over the few numbers of the deep slab's camera that a new bed moves, the shape of its grain held: python k_search.py START.json NAME OUT.json EYES LAB MINUTES SEED [WORKERS]"""
import sys, json, time
sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from multiprocessing import Pool
import cam_fit2 as f
BOX=dict(gain=(.6,1.4),loss=(.2,.95),grey=(.02,.2),rise=(20.,250.),f0=(.005,.05),n0=(.006,.02),n1=(.0,.008),n2=(.0,.04),b0=(.6,1.))
def rule(p): return dict(gain=p["gain"],loss=p["loss"],grey=p["grey"],grey_rise=p["rise"],feet=(p["f0"],90.),noise=(p["n0"],p["n1"],p["n2"]),background=(p["b0"],14.))
if __name__=="__main__":
    start,name,out,eyes,lab,minutes,seed=sys.argv[1:8]; w=int(sys.argv[8]) if len(sys.argv)>8 else 3; eyes=eyes.split(","); p=json.load(open(start))[name]; fixed=p.pop("fixed",[]); P=f.published(); m,sd=f.scale(P); r=np.random.default_rng(int(seed)); T=time.time(); keys=[k for k in BOX if k not in fixed]
    with Pool(w) as pool:
        def value(L): v=pool.map(f.one,[(lab,e,rule(q)) for q in L for e in eyes],chunksize=1); return [f.misfit(np.array(v[i*len(eyes):(i+1)*len(eyes)]),m,sd) for i in range(len(L))]
        (best,z),=value([p]); print(f"start {best:.3f}",flush=True); size=1.
        while time.time()-T<60*float(minutes):
            L=[]
            for _ in range(3):
                q=dict(p); move=[k for k in keys if r.random()<.3] or [keys[r.integers(len(keys))]]
                for k in move: lo,hi=BOX[k]; q[k]=float(np.clip(q[k]+size*.05*r.normal(),lo,hi)) if k=="fa" else float(np.clip(q[k]+size*(.004 if k=="n2" else .001)*r.normal(),lo,hi)) if k in ("n2","n1") else float(np.clip(np.exp(np.log(max(q[k],1e-4))+size*.2*r.normal()),lo,hi))
                L.append(q)
            R=value(L); i=int(np.argmin([a for a,_ in R]))
            if R[i][0]<best: best,z=R[i]; p=L[i]; size=min(size*1.3,1.6); print(f"{best:.3f} {round(time.time()-T)} s "+" ".join(f"{k} {v:.4g}" for k,v in p.items())+" | "+", ".join(f"{f.N[j]} {z[j]:+.1f}" for j in np.argsort(-np.abs(z)*np.sqrt(f.W))[:7]),flush=True); json.dump({"best":best,"p":p,"rule":rule(p),"z":dict(zip(f.N,map(float,z)))},open(out,"w"))
            else: size=max(size*.94,.25)
