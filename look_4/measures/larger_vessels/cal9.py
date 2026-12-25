"""As cal4.py with the camera of camera2.py (the deep slab's own background and its haze) and the superficial picture as the upper layer really has it. python cal5.py BASE START.json OUT ROUNDS [HELD,]"""
import sys,json,time; sys.path[:0]=["/dev/shm/look2"]
from cal import *
import cal, warnings, cal4
from scipy import ndimage
from cal4 import Goal, all_of, more, print_job, WEIGHT
warnings.filterwarnings("ignore")
E=(2001,2005,6001)
P={"own.0":(.03,.5,1.),"own.1":(1.2,6,24),"top":(4,-60,-12),"slabs.deep.gain":(.05,.5,1.6),"noise.1.scale":(.002,.002,.05),"noise.1.offset":(.01,-.03,.2),"noise.1.corr_fast_px":(.08,.3,1.6),"noise.1.corr_slow_px":(.08,.3,1.6),"noise.1.scale_per_um":(.004,0,.08),"removal_loss":(.08,.2,1.),"removal_loss_power":(.4,.5,6.),"removal_grey":(.03,.0001,.5),"removal_grey_power":(1.,.5,12.),"removal_residue":(.02,0,.2),"lower":(.01,0.,.1),"veil":(.1,0.,3.),"halo.0":(.01,0.,.3),"halo.1":(8.,15.,120.),"halo.2":(.5,.5,6.),"haze.0":(.02,.0001,.6),"haze.1":(15.,20.,200.),"haze.2":(1.,.5,12.),"haze.3":(.1,0.,3.),"patch.0":(.03,0.,.6),"patch.1":(.15,0.,1.),"patch.2":(15.,20.,150.),"patch.3":(4.,8.,40.),"arm.sd":(.1,0.,1.),"arm.clot":(.1,0.,.9),"arm.um":(10.,20.,150.),"mid.patch":(.1,0.,1.2),"mid.top":(.1,0.,1.),"mid.wave":(60.,100.,800.),"shape.arms":(.08,.5,1.6),"shape.middle":(.08,.3,1.6),"shape.deep":(.06,.7,1.4)}
FIXED={"shape.feeders":1.,"shape.risers":1.,"shape.bend":0.,"shape.beads":0.,"shape.clot":0.,"shape.lines_bend":0.,"shape.lines_beads":0.,"shape.bend_um":80.,"shape.beads_um":60.,"shape.clot_um":45.}
UP=2.
SHARED={"overlap_b":.7,"speckle_corr":.7,"slabs.superficial.bottom":["IPL_INL",UP],"noise.0.bottom":["IPL_INL",UP]}
def settings(x):
    s=dict(SHARED); s.update(FIXED)
    for k,v in x.items():
        if k=="top": s["slabs.deep.top"]=["ZEISS_IPL",v]; s["noise.1.top"]=["ZEISS_IPL",v]
        else: s[k]=v
    return s
def held(k,v): st,a,b=P[k]; return float(min(max(v,a),b))
def picture5(s,base,eye,slabs=("superficial","deep"),seed=None):
    from shape_lib import shaped; from camera3 import pictures3; from numbers14 import as_print
    s=dict(s); fill=s.pop("fill",{}); net=cal._net(base,eye,fill); fl=s.pop("flow",None); pd=s.pop("patch3",None); ps=s.pop("patch_seed",0)
    if fl:
        import flow7; f=flow7.of(net,eye,base,*fl); g=net[1].copy(); g["radius"]=g.radius.to_numpy()*f; net=(net[0],g,net[2],net[3])
    rc=s.pop("recap",None); rh=s.pop("reach",None); dr=s.pop("drain",None)
    if dr:
        import drain7; g=net[1].copy(); g["radius"]=g.radius.to_numpy()*drain7.factor(net,*dr); net=(net[0],g,net[2],net[3])
    if rh:
        import reach7; g=net[1].copy(); g["radius"]=g.radius.to_numpy()*reach7.taps(net,int(eye),*rh)[0]; net=(net[0],g,net[2],net[3])
    if rc: net=(net[0],recap(net,int(eye),*rc),net[2],net[3])
    if pd: g=patched(net,int(eye)+500000,pd[0],pd[1],pd[2],bed=3); net=(net[0],g,net[2],net[3])
    shape={k[6:]:s.pop(k) for k in list(s) if k.startswith("shape.")}; asd,clot,cum=s.pop("arm.sd",0.),s.pop("arm.clot",0.),s.pop("arm.um",45.); mt=s.pop("mid.top",1.); mp,mw,sc=s.pop("mid.patch",0.),s.pop("mid.wave",300.),s.pop("cap",None); q=shaped((net[0],net[1].copy(),net[2],net[3]),zlib.crc32(f"{eye}".encode()),**shape)
    if sc:
        g=q[1]; r=g.radius.to_numpy().copy(); bed,role=g.bed.to_numpy(),g.role.to_numpy(); first=net[2].get("first_filler",len(g)); md=np.median(net[1].radius.to_numpy()[(bed==3)&(role==7)&(np.arange(len(g))<first)]); k=(bed==3)&(role==3); r[k]=np.minimum(r[k],sc*md); g["radius"]=r
    if asd or clot: q=(q[0],by_arm(q,int(eye),asd,clot,cum),q[2],q[3])
    if mp: q=(q[0],patched(q,int(eye)+int(ps),mp,mw,mt),q[2],q[3])
    p=pictures3(q,s,seed or 7000+int(eye),slabs); return [as_print(p[n]) for n in slabs]
def by_arm(q,eye,sd,clot,um):
    """Every arm of a crown wider or narrower by a factor of its own, and the arms thinner near the foot."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    nd_,sg,meta,_=q; sg=sg.copy(); a,b=sg.a.to_numpy(),sg.b.to_numpy(); bed,role=sg.bed.to_numpy(),sg.role.to_numpy(); k=np.flatnonzero((bed==3)&(role==3)); up=(role==5)|(role==6); ends=np.unique(np.r_[a[up],b[up]]); on=np.zeros(len(nd_),bool); on[a[k]]=on[b[k]]=True; foot=np.zeros(len(nd_),bool); foot[ends[on[ends]]]=True; r=sg.radius.to_numpy().copy(); X=np.c_[nd_.x.to_numpy(),nd_.y.to_numpy()]
    if sd:
        inner=~(foot[a[k]]|foot[b[k]]); n=len(nd_); _,lab=connected_components(coo_matrix((np.ones(inner.sum()),(a[k][inner],b[k][inner])),shape=(n,n)),directed=False); other=np.where(foot[a[k]],b[k],a[k]); arm=lab[other]; g=np.random.default_rng([eye,55]).normal(size=n); r[k]*=np.exp(np.clip(sd*g[arm],-2*sd,1.2*sd))
    if clot: far=cKDTree(X[foot]).query(.5*(X[a[k]]+X[b[k]]))[0]*1e3; r[k]*=1-clot*np.exp(-(far/um)**2)
    sg["radius"]=r; return sg
def recap(net,eye,sd,lo,hi,times=1.):
    """The package's patches of the intermediate bed (parameters in the description of the network) with other numbers: the lumens over the old factor times the new."""
    from vivarium_eye_vessels.retina import tissue
    nd_,sg,meta,_=net; p=meta["parameters"]["fields"]; w=tissue.waves(tissue.seed_key(int(meta["seed"])),tissue.STREAMS["patch"],tuple(p["middle_patch_lengths"]),component=4); a,b=sg.a.to_numpy(),sg.b.to_numpy(); x,y=nd_.x.to_numpy(),nd_.y.to_numpy(); k=np.flatnonzero(sg.bed.to_numpy()==2); n=np.clip(tissue.noise(np.stack([.5*(x[a[k]]+x[b[k]]),.5*(y[a[k]]+y[b[k]])],-1),w),-2,2); old=np.clip(np.exp(p["middle_patch_sd"]*n),*p["middle_patch_lumens"]); new=np.clip(np.exp(sd*n),lo,hi); g=sg.copy(); r=g.radius.to_numpy().copy(); r[k]*=times*new/old; g["radius"]=r; return g
def patched(q,eye,sd,wave,top=1.,step=10.,bed=2):
    from scipy import ndimage as nd
    nd_,sg,meta,_=q; sg=sg.copy(); cx,cy=meta["field"]["centre"]; h=1700.; n=int(2*h/step); f=nd.gaussian_filter(np.random.default_rng([eye,91]).normal(size=(n,n)),wave/4.4/step,mode="wrap"); f/=f.std(); x,y=(nd_.x.to_numpy()-cx)*1e3+h,(nd_.y.to_numpy()-cy)*1e3+h; A,B=sg.a.to_numpy(),sg.b.to_numpy(); v=nd.map_coordinates(f,[.5*(y[A]+y[B])/step,.5*(x[A]+x[B])/step],order=1,mode="nearest"); r=sg.radius.to_numpy().copy(); k=sg.bed.to_numpy()==bed; r[k]*=np.exp(np.clip(sd*v[k],-1.5,top)); sg["radius"]=r; return sg
from radial import prof
WEIGHT9={"mid ":3.,"line ":1.5,"haze ":2.5,"rim ":2.,"out ":2.5,"deep":1.}
def out_of(deep):
    """How the outer field goes: the mean grey, its spread and the bright share by the distance from the middle, and bright clumps."""
    d=np.asarray(deep,float); q=prof(d); a={f"out {n} {k}":float(q[i][k]) for i,n in enumerate(("mean","spread","bright")) for k in (0,3,4,5,6)}
    b=ndimage.gaussian_filter(d,2.); m=np.median(b)+1e-6; e=np.zeros((300,300),bool); e[30:-30,30:-30]=True
    for u in (1.8,2.1): a[f"out clump {u} in"]=float(np.sqrt(np.mean(b[e]>u*m))); a[f"out clump {u} out"]=float(np.sqrt(np.mean(b[~e]>u*m)))
    return a
def job(a):
    s,base,eye=a; k=hashlib.sha1(json.dumps(["nine",s,base,str(eye)],sort_keys=True).encode()).hexdigest()[:20]; f=f"{KEPT}/{k}.json"
    if os.path.exists(f): return json.load(open(f))
    p=picture5(s,base,eye); v=all_of(*p); v.update(out_of(p[1])); json.dump(v,open(f+f".{os.getpid()}","w")); os.replace(f+f".{os.getpid()}",f); return v
def print_job9(a):
    from haze_get import get
    v=dict(print_job(a)); v.update(out_of(get(a[1]))); return v
class Goal(Goal):
    def __init__(self,pool):
        r=list(pool.map(print_job9,[(UPPER[q],DEEP[q]) for q in UPPER])); p=list(pool.map(print_job9,[(f"/dev/shm/look2/pk2/pk_{e}.png",f"/dev/shm/look2/pk2/pk_{e}_deep.png") for e in (127,168,169,170,171,172,173,174,175,176)])); self.names=list(r[0]); X=lambda v: np.array([[q[n] for n in self.names] for q in v]); R,S=X(r),X(p); self.X,self.R=X,R; self.mean=np.nanmean(R,0); self.s=np.maximum(np.sqrt((np.nanvar(R,0,ddof=1)*3+np.nanvar(S,0,ddof=1)*9)/12),1e-6); self.W=np.array([next(w for k,w in WEIGHT9.items() if n.startswith(k)) for n in self.names])
    def by(self,z): return " ".join(f"{k.strip()} {np.sqrt((np.clip(z[[n.startswith(k) for n in self.names]],-4,4)**2).mean()):.2f}" for k in WEIGHT9)
def main():
    base,start,out,rounds=sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3],int(sys.argv[4]); hold=(sys.argv[5] if len(sys.argv)>5 else "").split(","); os.makedirs(out,exist_ok=True); names=[k for k in P if k not in hold]; x={k:float(start[k]) for k in P}; extra={k:v for k,v in start.items() if k not in P}
    if base not in cal.BASES: cal.BASES[base]=base
    with ProcessPoolExecutor(4) as pool:
        G=Goal(pool)
        def many(ys): r=list(pool.map(job,[(settings({**y,**extra}),base,e) for y in ys for e in E],chunksize=1)); return [G.z(r[3*i:3*i+3]) for i in range(len(ys))]
        z0=many([x])[0]; print("start",round(G.loss(z0),3),G.by(z0),flush=True)
        for turn in range(rounds):
            t=time.time(); ys=[]
            for k in names: st=P[k][0]; v=held(k,x[k]+st); v=v if abs(v-x[k])>.4*st else held(k,x[k]-st); ys.append({**x,k:v})
            Z=many(ys); J=np.stack([(z-z0)/((y[k]-x[k])/P[k][0]) for z,y,k in zip(Z,ys,names)],1); w=np.sqrt(G.W/G.W.mean()*np.where(np.abs(z0)>3,3/np.maximum(np.abs(z0),1e-9),1.)); cand,info=[],[]
            for lam in (1.,4.,15.,50.):
                A=J*w[:,None]; d=-np.linalg.solve(A.T@A+lam*np.eye(len(names)),A.T@(w*z0))
                for scale in (1.,.5): y=dict(x); [y.__setitem__(k,held(k,x[k]+scale*float(np.clip(d[i],-4,4))*P[k][0])) for i,k in enumerate(names)]; cand.append(y); info.append((lam,scale))
            C=many(cand); L=[G.loss(z) for z in C]; single=[G.loss(z) for z in Z]; b=int(np.argmin(L)); print(f"round {turn+1}: "+" ".join(f"{i}:{l:.3f}" for i,l in zip(info,L)),"| singles "+", ".join(f"{names[i]} {single[i]:.3f}" for i in np.argsort(single)[:4]),round(time.time()-t),"s",flush=True)
            if min(L)>=G.loss(z0) and min(single)>=G.loss(z0): print("no better"); break
            if min(single)<min(L): b=int(np.argmin(single)); x,z0=ys[b],Z[b]
            else: x,z0=cand[b],C[b]
            json.dump(x,open(f"{out}/round_{turn+1}.json","w"),indent=1); print("  now",round(G.loss(z0),3),G.by(z0)); print("  "+", ".join(f"{k} {v:.4g}" for k,v in x.items())); o=np.argsort(-np.abs(z0)*np.sqrt(G.W))[:18]; print("  far:","; ".join(f"{G.names[k]} {z0[k]:.1f}" for k in o),flush=True)
if __name__=="__main__": main()
