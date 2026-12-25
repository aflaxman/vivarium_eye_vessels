"""As cal_run2.py, with the grain of the dark middle, the haze and the bed about the rim among the features: python cal4.py BASE START.json OUT ROUNDS [HELD,]"""
import sys,json,time; sys.path[:0]=["/dev/shm/look2"]
from cal import *
import cal, warnings
warnings.filterwarnings("ignore")
E=(2001,2005,6001)
P={"display.local_background.0":(.03,.5,1.),"display.local_background.1":(1.2,6,24),"top":(4,-60,-12),"slabs.deep.gain":(.05,.5,1.6),"noise.1.scale":(.002,.002,.05),"noise.1.offset":(.01,-.03,.2),"noise.1.corr_fast_px":(.08,.3,1.6),"noise.1.corr_slow_px":(.08,.3,1.6),"noise.1.scale_per_um":(.004,0,.08),"removal_loss":(.08,.2,1.),"removal_loss_power":(.4,.5,6.),"removal_grey":(.03,0,.5),"removal_grey_power":(1.,.5,12.),"removal_residue":(.02,0,.2),"shape.arms":(.08,.5,1.6),"shape.middle":(.08,.3,1.6),"shape.deep":(.06,.7,1.4)}
FIXED={"shape.feeders":1.,"shape.risers":1.,"shape.bend":0.,"shape.beads":0.,"shape.clot":0.,"shape.lines_bend":0.,"shape.lines_beads":0.,"shape.bend_um":80.,"shape.beads_um":60.,"shape.clot_um":45.,"cap":None,"spread":1.}
SHARED={"beam_fwhm_um":12.3,"overlap_b":.7,"speckle_corr":.7,"speckle_cv":.395,"looks_max":12.,"tail_weight":.61,"smooth_px":.571,"display.white":.261,"display.background_most":.8,"gaps.looks":.578,"gaps.power":1.63,"gaps.left":.0293,"gaps.soft":.6,"gaps.width_px":.965,"motion.drift_um":1.7,"display.background_wide":[0.,82.4]}
def settings(x):
    s=dict(SHARED); s.update({k:v for k,v in FIXED.items() if v is not None})
    for k,v in x.items():
        if k=="top": s["slabs.deep.top"]=["ZEISS_IPL",v]; s["noise.1.top"]=["ZEISS_IPL",v]
        elif k.startswith("display.local_background."): s.setdefault("display.local_background",[0,0])[int(k[-1])]=v
        else: s[k]=v
    return s
def held(k,v): st,a,b=P[k]; return float(min(max(v,a),b))
GREY,LINE,HAZE,RIM="mid ","line ","haze ","rim "
def more(sup,deep):
    from middle_grain2 import row; from haze_where import maps, corr; from grain_lines import patch_of, feats, bank
    v,p=row(np.asarray(deep,float)); a={f"mid grey {q}":x for q,x in zip((25,50,75,90,95,99),v[:6])}; a.update({f"mid hangs {q}":x for q,x in zip(("10 rows","10 cols","20 rows","20 cols"),v[7:11])}); a.update({f"mid area {q}":x for q,x in zip((".02",".1",".3"),v[-3:])})
    for k,q in enumerate((-150,-60,0,60,120,200,300,450,700)): a[f"rim ridge {q}"]=p[2*k]; a[f"rim bright {q}"]=p[2*k+1]
    h,k,R=patch_of(np.asarray(deep,float)); u=feats(np.where(k,h-h[k].mean(),0.),k,bank(100)); a.update({f"line {w} {q}":u[6*i+j] for i,w in enumerate((26,36,52)) for j,q in enumerate(("along 30","along 60","beside 30","direct","30 deg","90 deg"))})
    f,r,cm,c,m,fl,S=maps(sup,deep); a.update({"haze spread contrast/mean":cm[f].std()/cm[f].mean(),"haze spread contrast":c[f].std()/c[f].mean(),"haze spread mean":m[f].std()/m[f].mean(),"haze spread floor":fl[f].std(),"haze floor":fl[f].mean()})
    for K in S: a[f"haze floor with above {K}"]=corr(fl,S[K],f); a[f"haze contrast with above {K}"]=corr(cm,S[K],f); a[f"haze mean with above {K}"]=corr(m,S[K],f)
    return {q:float(x) for q,x in a.items()}
def all_of(sup,deep):
    from tex_now import feats; from scipy import ndimage as nd; from grain_mid import middle
    d=np.asarray(deep,float); a={"deep "+k:v for k,v in feats(d).items()}; yy,xx=np.mgrid[:300,:300]; m,um=middle(d/255.); f=(nd.distance_transform_edt(~m)*um>300)&~((yy<45)&(xx<45)); w=d[f]
    for q in (25,50,75,90,95,99): a[f"deep grey {q}"]=float(np.percentile(w,q)/w.mean())
    a["deep black"]=float((w<8).mean()); a.update(more(sup,deep)); return a
def job(a):
    s,base,eye=a; k=hashlib.sha1(json.dumps(["four",s,base,str(eye)],sort_keys=True).encode()).hexdigest()[:20]; f=f"{KEPT}/{k}.json"
    if os.path.exists(f): return json.load(open(f))
    v=all_of(*picture(s,base,eye)); json.dump(v,open(f+f".{os.getpid()}","w")); os.replace(f+f".{os.getpid()}",f); return v
def print_job(a):
    from haze_get import get
    sup,deep=a; k=hashlib.sha1(("four"+sup+deep).encode()).hexdigest()[:20]; f=f"{KEPT}/print_{k}.json"
    if os.path.exists(f): return json.load(open(f))
    v=all_of(np.nan_to_num(get(sup)),get(deep)); json.dump(v,open(f,"w")); return v
WEIGHT={"mid ":3.,"line ":1.5,"haze ":2.5,"rim ":2.,"deep":1.}
class Goal:
    def __init__(self,pool):
        r=list(pool.map(print_job,[(UPPER[q],DEEP[q]) for q in UPPER])); p=list(pool.map(print_job,[(f"/dev/shm/look2/pk2/pk_{e}.png",f"/dev/shm/look2/pk2/pk_{e}_deep.png") for e in (127,168,169,170,171,172,173,174,175,176)])); self.names=list(r[0]); X=lambda v: np.array([[q[n] for n in self.names] for q in v]); R,S=X(r),X(p); self.X,self.R=X,R; self.mean=np.nanmean(R,0); self.s=np.maximum(np.sqrt((np.nanvar(R,0,ddof=1)*3+np.nanvar(S,0,ddof=1)*9)/12),1e-6); self.W=np.array([next(w for k,w in WEIGHT.items() if n.startswith(k)) for n in self.names])
    def z(self,v): return np.nan_to_num((self.X(v).mean(0)-self.mean)/self.s)
    def loss(self,z): h=np.abs(z); h=np.where(h<3,h**2,6*h-9); return float((self.W*h).sum()/self.W.sum())
    def by(self,z): return " ".join(f"{k.strip()} {np.sqrt((np.clip(z[[n.startswith(k) for n in self.names]],-4,4)**2).mean()):.2f}" for k in WEIGHT)
if __name__=="__main__":
    base,start,out,rounds=sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3],int(sys.argv[4]); hold=(sys.argv[5] if len(sys.argv)>5 else "").split(","); os.makedirs(out,exist_ok=True); names=[k for k in P if k not in hold]; x={k:float(start[k]) for k in P}
    if base not in cal.BASES: cal.BASES[base]=base
    with ProcessPoolExecutor(4) as pool:
        G=Goal(pool)
        for q,r in zip(UPPER,G.R): i=list(UPPER).index(q); z=np.nan_to_num((r-np.nanmean(np.delete(G.R,i,0),0))/G.s); print(f"{q} against the others: {G.by(z)}")
        def many(ys): r=list(pool.map(job,[(settings(y),base,e) for y in ys for e in E],chunksize=1)); return [G.z(r[3*i:3*i+3]) for i in range(len(ys))]
        z0=many([x])[0]; print("start",round(G.loss(z0),3),G.by(z0),flush=True)
        for turn in range(rounds):
            t=time.time(); ys=[]
            for k in names: st=P[k][0]; v=held(k,x[k]+st); v=v if abs(v-x[k])>.4*st else held(k,x[k]-st); ys.append({**x,k:v})
            Z=many(ys); J=np.stack([(z-z0)/((y[k]-x[k])/P[k][0]) for z,y,k in zip(Z,ys,names)],1); w=np.sqrt(G.W/G.W.mean()*np.where(np.abs(z0)>3,3/np.maximum(np.abs(z0),1e-9),1.)); cand,info=[],[]
            for lam in (1.,4.,15.,50.):
                A=J*w[:,None]; d=-np.linalg.solve(A.T@A+lam*np.eye(len(names)),A.T@(w*z0))
                for scale in (1.,.5): y=dict(x); [y.__setitem__(k,held(k,x[k]+scale*float(np.clip(d[i],-4,4))*P[k][0])) for i,k in enumerate(names)]; cand.append(y); info.append((lam,scale))
            C=many(cand); L=[G.loss(z) for z in C]; single=[G.loss(z) for z in Z]; b=int(np.argmin(L)); print(f"round {turn+1}: "+" ".join(f"{i}:{l:.3f}" for i,l in zip(info,L)),f"best single {names[int(np.argmin(single))]} {min(single):.3f}",round(time.time()-t),"s",flush=True)
            if min(L)>=G.loss(z0) and min(single)>=G.loss(z0): print("no better"); break
            if min(single)<min(L): b=int(np.argmin(single)); x,z0=ys[b],Z[b]
            else: x,z0=cand[b],C[b]
            json.dump(x,open(f"{out}/round_{turn+1}.json","w"),indent=1); print("  now",round(G.loss(z0),3),G.by(z0)); print("  "+", ".join(f"{k} {v:.4g}" for k,v in x.items())); o=np.argsort(-np.abs(z0)*np.sqrt(G.W))[:16]; print("  far:","; ".join(f"{G.names[k]} {z0[k]:.1f}" for k in o),flush=True)
