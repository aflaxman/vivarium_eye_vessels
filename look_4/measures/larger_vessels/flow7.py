"""Lumens of the deep bed by the flow that a kept network would carry: a trial. flows(base, eye, a, lo, hi, turns) -> factor of every segment"""
import sys,os,json,hashlib,pickle,numpy as np
sys.path[:0]=["/dev/shm/look2"]
from vivarium_eye_vessels.retina import hemo
import warnings
def solve_flow(nd,sg,r):
    a,b=sg.a.to_numpy(),sg.b.to_numpy(); X=nd[["x","y","depth"]].to_numpy(); L=np.linalg.norm(X[a]-X[b],axis=1); role,kind=sg.role.to_numpy(),sg.kind.to_numpy()
    g=hemo.conductance(np.maximum(r,1.2e-3),L,.35)*hemo.MMHG; n=len(nd); fixed=np.zeros(n,bool); val=np.zeros(n)
    drawn=role==0
    for k,v in ((1,45.),(2,18.)):
        m=drawn&(kind==k)&(r>.006); fixed[a[m]]=fixed[b[m]]=True; val[a[m]]=v; val[b[m]]=v
    if not fixed.any(): raise SystemExit("no drawn vessel")
    p,ok=hemo.solve(n,a,b,g,np.zeros(n),fixed,val); q=np.where(ok[a]&ok[b],g*(p[a]-p[b]),0.); return np.nan_to_num(q),L
def factor(nd,sg,a_,lo,hi,turns=1,beds=(3,)):
    """The factor of the lumen of every capillary of the beds: its flow over the median flow of its bed to a power, held between lo and hi, times what keeps the mean lumen by length."""
    r0=sg.radius.to_numpy().copy(); bed,role=sg.bed.to_numpy(),sg.role.to_numpy(); f=np.ones(len(r0)); r=r0.copy()
    m2=(bed==2)&(role==7); r[m2]=np.median(r0[(bed==3)&(role==7)])
    base=r.copy()
    for t in range(turns):
        with np.errstate(all="ignore"): q,L=solve_flow(nd,sg,base*f)
        for k in beds:
            m=(bed==k)&(role==7); v=np.abs(q[m]); md=np.average(v,weights=L[m]) if False else np.median(v[v>0]); g=np.clip((np.maximum(v,1e-30)/md)**a_,lo,hi); g/=np.average(g,weights=L[m]); f[m]=g
    return f,q,L
_kept={}
def of(net,eye,base,a_,lo,hi,turns):
    k=hashlib.sha1(json.dumps([base,str(eye),a_,lo,hi,turns]).encode()).hexdigest()[:16]; p=f"/dev/shm/look2/flows/{k}.npy"
    if k in _kept: return _kept[k]
    if os.path.exists(p): f=np.load(p)
    else:
        f,_,_=factor(net[0],net[1],a_,lo,hi,int(turns)); np.save(p+f".{os.getpid()}.npy",f); os.replace(p+f".{os.getpid()}.npy",p)
    if len(_kept)>8: _kept.clear()
    _kept[k]=f; return f
if __name__=="__main__":
    import time
    n=pickle.load(open(sys.argv[1],"rb")); t=time.time()
    for turns in (1,3):
        f,q,L=factor(n[0],n[1],.25,.5,1.8,turns); bed,role=n[1].bed.to_numpy(),n[1].role.to_numpy(); m=(bed==3)&(role==7); v=np.abs(q[m]); print(turns,round(time.time()-t,1),"s; flows over the median at 5,25,50,75,95,99 %:",np.round(np.percentile(v,[5,25,50,75,95,99])/np.median(v),2),"factor",np.round(np.percentile(f[m],[5,25,50,75,95,99]),2))
