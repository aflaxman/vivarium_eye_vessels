"""A search over the rules of cam_lab2 by the misfit of cam_fit2: python cam_search.py START.json NAME OUT.json EYES LAB MINUTES SEED [WORKERS]   (what START gives is where it begins; every number of BOX moves)"""
import sys, json, time
sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from multiprocessing import Pool
import cam_fit2 as f
BOX=dict(loss=(.1,1.),loss_rise=(5.,300.),grey=(.005,.2),grey_rise=(5.,300.),grey_power=(.8,3.),f0=(.004,.05),f1=(40.,140.),n0=(.004,.03),n1=(.0005,.02),n2=(.0,.06),b0=(.5,1.),b1=(9.,24.),c0=(.3,1.),c1=(.2,.9),s0=(.3,.65),s1=(.45,.85),m1=(.02,.5),g0=(.2,1.2),g1=(.05,.7))
def rule(p): return dict(loss=p["loss"],loss_rise=p["loss_rise"],grey=p["grey"],grey_rise=p["grey_rise"],grey_power=p["grey_power"],feet=(p["f0"],p["f1"]),noise=(p["n0"],p["n1"],p["n2"]),background=(p["b0"],p["b1"]),corr=(p["c0"],p["c1"]),smooth=(p["s0"],p["s1"]) if p["s0"] else None,more=(0.,p["m1"],p["g0"],p["g1"]))
if __name__=="__main__":
    start,name,out,eyes,lab,minutes,seed=sys.argv[1:8]; w=int(sys.argv[8]) if len(sys.argv)>8 else 3; eyes=eyes.split(","); p=json.load(open(start))[name]; fixed=p.pop("fixed",[]); P=f.published(); m,sd=f.scale(P); r=np.random.default_rng(int(seed)); T=time.time(); s={k:.18 for k in BOX}; log=[]; keys=[k for k in BOX if k not in fixed]
    with Pool(w) as pool:
        def value(L): v=pool.map(f.one,[(lab,e,rule(q)) for q in L for e in eyes],chunksize=1); return [f.misfit(np.array(v[i*len(eyes):(i+1)*len(eyes)]),m,sd) for i in range(len(L))]
        (best,z),=value([p]); print(f"start {best:.3f}",flush=True); size=1.
        while time.time()-T<60*float(minutes):
            L=[]
            for _ in range(3):
                q=dict(p); move=[k for k in keys if r.random()<.35] or [keys[r.integers(len(keys))]]
                for k in move: lo,hi=BOX[k]; q[k]=float(np.clip(np.exp(np.log(max(q[k],1e-4))+size*.25*r.normal()),lo,hi)) if k!="n2" else float(np.clip(q[k]+size*.004*r.normal(),lo,hi))
                L.append(q)
            R=value(L); i=int(np.argmin([a for a,_ in R])); log.append((R[i][0],L[i]))
            if R[i][0]<best: best,z=R[i]; p=L[i]; size=min(size*1.3,1.6); print(f"{best:.3f} {round(time.time()-T)} s "+" ".join(f"{k} {v:.4g}" for k,v in p.items())+" | "+", ".join(f"{f.N[j]} {z[j]:+.1f}" for j in np.argsort(-np.abs(z)*np.sqrt(f.W))[:7]),flush=True); json.dump({"best":best,"p":p,"rule":rule(p),"z":dict(zip(f.N,map(float,z)))},open(out,"w"))
            else: size=max(size*.94,.25)
