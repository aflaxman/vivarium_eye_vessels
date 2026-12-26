"""The deep picture of kept scans (cam_lab2.keep) under new rules of the removal, and what is asked of it.
Rules (all on top of the package's camera):
  copy   = grey x a x C,  C = min(1, G(F, near_um) / near_at): the copy goes with the flow that the slab itself shows about the place (near_at 0: C = 1)
  noise  = max(N x (1 + rough x min(a,1)) - eat x min(a,1), 0): the removal eats of the noise and leaves it rougher
  wide   = a second background: share, sigma um
Asked: the 45 numbers of the pairs, the light table (out_above.py), the slopes of the fine structure (corr_above.py) and the ring (ring.py).
python lab4.py keep NETS OUT EYES W N | python lab4.py try CANDS.json OUT.json KEPT EYES"""
import sys, os, json, glob, pickle, time, warnings; warnings.filterwarnings("ignore")
A=sys.argv[1:]; sys.argv=sys.argv[:1]; sys.path[:0]=["/dev/shm/look2"]
import dataclasses
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C as CL
from lean import middle, CORNER, E
S=CL+"/controls_19/"; Q=CL+"/look10_reader_kit/real/"; CD=CL+"/controls_deep/"
PAIRS={"sacconi":(Q+"real_1.png",CD+"sacconi.png"),"singer":(Q+"real_2.png",CD+"singer.png"),"terheyden":(S+"terheyden.png",CD+"terheyden.png"),"zheng":(S+"zheng.png",CD+"zheng.png")}
DIST=((-300,-150),(-150,-20),(0,100),(100,200),(200,400),(400,700),(700,1100)); LIGHT=((0,.12),(.12,.25),(.25,.45),(.45,.7),(.7,9)); RING=((20,60),(60,100),(100,150),(150,200),(200,300),(300,400),(400,600))
def asked(s,d):
    """every number but the 45: (table 4 x 7 x 5, slopes 2 x 7, ring 4 x 7)"""
    s=np.asarray(s,float); d=np.asarray(d,float); m,um=middle(d/255.); r=nd.distance_transform_edt(~m)*um-nd.distance_transform_edt(m)*um; ok=(~CORNER)&(E>=6); f=~m&ok&(r>150); g=d/d[f].mean(); u=s/np.percentile(s[~CORNER],98); l=nd.gaussian_filter(u,.6)
    T=np.full((4,len(DIST),len(LIGHT)),np.nan)
    for i,(a,b) in enumerate(DIST):
        for j,(p,q) in enumerate(LIGHT):
            v=(r>a)&(r<=b)&ok&(l>=p)&(l<q)
            if v.sum()>=40: T[:,i,j]=(g[v]<=.02).mean(),g[v].mean(),np.median(g[v]),np.percentile(g[v],98)
    K=[]
    for a,b in ((.6,1.5),(1.5,3.5)):
        x=nd.gaussian_filter(u,a)-nd.gaussian_filter(u,b); y=nd.gaussian_filter(g,a)-nd.gaussian_filter(g,b)
        for p,q in DIST: v=(r>p)&(r<=q)&ok; z=x[v]-x[v].mean(); K.append((z*(y[v]-y[v].mean())).sum()/(z*z).sum())
    b=nd.gaussian_filter(g,.6)-nd.gaussian_filter(g,2.6); inn=nd.distance_transform_edt(m)*um; R=[]
    for a,z in RING: w=(inn>a)&(inn<=z)&ok; R.append([np.nan]*4 if w.sum()<80 else [g[w].mean(),b[w].std(),np.percentile(g[w],98),(g[w]<=.02).mean()])
    return dict(table=T,slopes=np.array(K),ring=np.array(R).T)
if A and A[0] in ("try","keep","show","table"):
    os.environ.setdefault("LOOK2_SRC","/dev/shm/look2/src_eca9"); sys.path[:0]=[os.environ["LOOK2_SRC"]]
    from vivarium_eye_vessels.octa import presets, compose, acquire
    import cam_lab2 as L2
    from numbers14 import as_print
    CAM=presets.PRESETS["plex_3mm_matched"]
def feet_map(k,um):
    n=k["flow"].shape[0]; at=(np.arange(n)+.5)*4+32; c,r=np.meshgrid(at,at); c,r=c+k["shift"][...,0],r-k["shift"][...,1]; o=np.zeros((n,n))
    for x,y in k["feet"]: o+=np.exp(-((r-y)**2+(c-x)**2)/(2*(um/2.5)**2))
    return o
def softened(N,soft):
    """the noise of the outer zone, held at 0, averaged after that: soft = (px,) over a Gaussian; soft = (along, across, mix) the largest over twelve directions of its means along a short line, mixed with itself"""
    if len(soft)==1: return nd.gaussian_filter(N,soft[0],mode="nearest")
    a,c,m=soft; n0,n1=N.shape; Q=np.pad(N,20,mode="reflect"); FX,FY=np.meshgrid(np.fft.rfftfreq(Q.shape[1]),np.fft.fftfreq(Q.shape[0])); F=np.fft.rfft2(Q); best=None
    for w in np.pi*np.arange(12)/12:
        u,v=FX*np.cos(w)+FY*np.sin(w),-FX*np.sin(w)+FY*np.cos(w); q=np.fft.irfft2(F*np.exp(-2*np.pi**2*((a*u)**2+(c*v)**2)),s=Q.shape); best=q if best is None else np.maximum(best,q)
    return np.maximum((1-m)*N+m*best[20:20+n0,20:20+n1],0.)
def shown(k,grey=None,loss=None,rise=None,near=(0.,50.),rough=0.,eat=0.,noise=(1.,1.),wide=(0.,150.),feet=None,keep_feet=None,local=None,gain=1.,power=0.,sat=1.,most=None,soft=None):
    grey=CAM.removal_grey if grey is None else grey; loss=CAM.removal_loss if loss is None else loss; rise=CAM.tail_by_calibre_um if rise is None else rise; feet=CAM.foot_grey if feet is None else feet
    F=k["flow"].astype(float); a=k["above"].astype(float); n1=CAM.noise[1]; q1=k["q1"].astype(float); N=np.maximum(k["zone0"],noise[1]*n1.offset+noise[0]*n1.scale*(1+n1.scale_per_um*k["held"])*q1); N=np.maximum(N,0.)*(np.clip(k.get("held0",k["held"]).astype(float),10.,None)/78.)**-power; low=np.minimum(a/sat,1.)
    N=np.maximum(N*(1+rough*low)-eat*low,0.); N=softened(N,soft) if soft else N; pic=np.maximum(gain*k["gain"]*F*(1-loss*low),N); c=grey*nd.gaussian_filter(k["raw above"].astype(float)*L2.weight(k["cal"].astype(float),rise),k["smooth"],mode="nearest")
    if near[0]>0: c=c*np.minimum(1.,nd.gaussian_filter(F,near[1]/10.,mode="nearest")/near[0])
    pic=pic+c; kk=k if keep_feet is None else {**k,"feet":k["feet"][keep_feet]}; veil=feet[0]*feet_map(kk,feet[1]) if feet[0] else None; disp=k["display"]
    if wide[0]: disp=dataclasses.replace(disp,background_wide=wide)
    if local is not None: disp=dataclasses.replace(disp,local_background=local)
    if most is not None: disp=dataclasses.replace(disp,background_most=most)
    r=acquire.processed(pic,disp,k["processing"],k["pitch"],veil); e=acquire.exported(acquire.grey_levels(r,k["black"],k["white"],k["gamma"],k["levels"]),k["pixels"],k["jpeg"]); return e,as_print(e)
def loss_of(M,P):
    """how far the mean of the model's pictures lies from the published mean, in the spread of the four (at least .04 of the mean and .01), by group"""
    o={}
    for n in ("table","slopes","ring"):
        p=np.array([q[n] for q in P]); m=np.nanmean(p,0); sd=np.maximum(np.nanstd(p,0,ddof=1),.04*np.abs(m)+.01); v=np.nanmean([q[n] for q in M],0); z=np.clip((v-m)/sd,-4,4)
        if n=="table":
            for i,name in ((slice(0,2),"inside"),(slice(2,3),"rim"),(slice(3,7),"outside")): o[name]=float(np.sqrt(np.nanmean(z[:,i]**2)))
        else: o[n]=float(np.sqrt(np.nanmean(z**2)))
    return o
if __name__=="__main__" and A and A[0]=="keep":
    nets,out,eyes,w,n=A[1],A[2],A[3].split(","),int(A[4]),int(A[5]); os.makedirs(out,exist_ok=True)
    for i,e in enumerate(eyes):
        if i%n!=w: continue
        t=time.time(); k=L2.keep(pickle.load(open(nets.replace("*",e),"rb")),7000+int(e)); again,_=shown(k); d=np.abs(again.astype(int)-k["deep"].astype(int)); pickle.dump(k,open(f"{out}/{e}.pkl","wb"),protocol=4); print(e,round(time.time()-t,1),"most apart",d.max(),"mean",round(float(d.mean()),4),flush=True)
if __name__=="__main__" and A and A[0]=="try":
    import cam_fit2 as f
    V,out,kept,eyes=json.load(open(A[1])),A[2],A[3],A[4].split(","); K={e:pickle.load(open(f"{kept}/{e}.pkl","rb")) for e in eyes}; P=[asked(get(a),get(b)) for a,b in PAIRS.values()]; P45=f.published(); m,sd=f.scale(P45); U={e:np.asarray(as_print(K[e]["sup"]),float) for e in eyes}; res={}
    for n,v in V.items():
        M,z=[],[]
        for e in eyes: _,p=shown(K[e],**v); M.append(asked(U[e],p)); z.append(f.stats(U[e],np.asarray(p,float)))
        o=loss_of(M,P); y=(np.nanmean(z,0)-m)/sd; o["pairs45"]=float(np.sqrt(np.nanmean(np.clip(y,-4,4)**2))); o["all"]=float(np.sqrt(np.mean([o[g]**2 for g in ("inside","rim","outside","slopes","ring","pairs45")]))); res[n]=dict(v=v,**o); print(n.ljust(14)," ".join(f"{g} {o[g]:.2f}" for g in ("all","inside","rim","outside","slopes","ring","pairs45")),v,flush=True); json.dump(res,open(out,"w"))
if __name__=="__main__" and A and A[0]=="table":   # python lab4.py table KEPT EYES JSON : the tables of one variant beside the published ones
    kept,eyes,v=A[1],A[2].split(","),json.loads(A[3]); P=[asked(get(a),get(b)) for a,b in PAIRS.values()]; M=[]
    for e in eyes: k=pickle.load(open(f"{kept}/{e}.pkl","rb")); _,p=shown(k,**v); M.append(asked(np.asarray(as_print(k["sup"]),float),p))
    f=lambda x,w=6,d=3:" ".join(f"{v:{w}.{d}f}" for v in x)
    for q,h in enumerate(("black","mean","median","p98")):
        print(h)
        for i,(a,b) in enumerate(DIST):
            p=np.nanmean([o["table"][q,i] for o in P],0); s=np.maximum(np.nanstd([o["table"][q,i] for o in P],0,ddof=1),.04*np.abs(p)+.01); m=np.nanmean([o["table"][q,i] for o in M],0); print(f"  {a:5d}..{b:<5d} published {f(p)} | here {f(m)} | z {f((m-p)/s,5,1)}")
    print("slopes",f(np.mean([o["slopes"] for o in P],0),6,2),"\n  here",f(np.mean([o["slopes"] for o in M],0),6,2))
    for q,h in enumerate(("mean","fine","p98","black")): print("ring",h.ljust(6),f(np.nanmean([o["ring"][q] for o in P],0)),"| here",f(np.nanmean([o["ring"][q] for o in M],0)))
