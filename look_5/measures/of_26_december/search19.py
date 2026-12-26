"""A search over the camera of the deep picture on kept scans: python search5.py KEPT EYES OUT.json GENERATIONS POPULATION WORKERS SEED [FIXED.json]
Every generation draws settings about a centre, scores each by lab4 (the light table, the slopes, the ring, the 95 numbers of the pairs) and moves the centre to the best quarter."""
import sys, json, pickle, time, os, warnings; warnings.filterwarnings("ignore")
kept,eyes,out,gens,pop,workers,seed=sys.argv[1],sys.argv[2].split(","),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7]); FIXED=json.load(open(sys.argv[8])) if len(sys.argv)>8 else {}
sys.argv=["lab4.py","show"]; sys.path[:0]=["/dev/shm/look2"]; OUT6=out
import numpy as np
import lab4, cam_fit2 as f
from lab4 import asked, loss_of, PAIRS, get, as_print
from lab8 import shown8 as shown, grain, misfit6
from multiprocessing import Pool
import tiers_now, patch_now, chains, centre_law, centre_deep, under_wide, clusters, deep_lines, mink, strokes
MI=[i for i,h in enumerate(mink.H) if 'holes' not in h or ' p50' in h or ' p60' in h]; MZ={z:[j for j,i in enumerate(MI) if mink.H[i].startswith(z)] for z in mink.ZONES}   # the shapes at thresholds of the ranks, by zone
EACH=[0,1,2,4,5,6,7,8,9,15,17,18,20,21]   # deep_lines: mm of line, joints, free ends, spread between lines, p10, p50, p90, unevenness along a line at two scales, ground median, black share and p90, long lines, turn
IX=[i for i in range(30) if i%5]+list(range(30,42))   # the 50th, 75th, 90th and 97th percentile by ring, the waves of the centre, its black, skew and peaks
#        name        start  spread  low   high   log
SPACE=[("grey",.080,.03,.0,.30),("loss",.486,.08,.0,.8),("rise",89.,25.,5.,300.),("near0",.12,.07,.0,.6),("near1",74.,20.,15.,150.),("eat",.036,.014,.0,.10),("rough",.87,.35,.0,3.),
       ("nscale",1.6,.15,.2,5.),("noffset",.45,4.,-40.,4.),("local0",.70,.08,.2,1.),("local1",13.1,3.,5.,40.),("wide0",.10,.05,.0,.4),("wide1",105.,25.,40.,250.),("gain",1.08,.05,.5,1.5),("feet0",.012,.008,.0,.08),("smooth",.571,.05,.0,.80),("slow",.45,.10,.0,.9),("fast",.60,.10,.0,1.),("more",.05,.08,.0,2.),("power",.0,.25,-1.5,1.2),("sat",1.,.15,.15,1.5),("patch0",.035,.012,.0,.15),("patch1",85.,20.,30.,220.),("rows",.01,.008,.0,.08),("halo0",.08,.06,.0,.8),("halo1",45.,15.,12.,150.),("soft",0.,.12,.0,1.2)]
names=[s[0] for s in SPACE]; start=np.array([s[1] for s in SPACE]); spread=np.array([s[2] for s in SPACE]); low=np.array([s[3] for s in SPACE]); high=np.array([s[4] for s in SPACE])
for k,v in json.loads(os.environ.get("START","{}")).items(): start[names.index(k)]=v
if os.environ.get("FROM"): _f=json.load(open(os.environ["FROM"])); [start.__setitem__(names.index(k),v) for k,v in zip(_f["names"],_f["x"])]; [start.__setitem__(names.index(k),v) for k,v in json.loads(os.environ.get("START","{}")).items()]
spread=spread*float(os.environ.get("SPREAD","1"))
for k,v in FIXED.items(): i=names.index(k); start[i]=v; spread[i]=0.; low[i]=min(low[i],v); high[i]=max(high[i],v)
def as_v(x):
    d=dict(zip(names,x)); return dict(grey=d["grey"],loss=d["loss"],rise=d["rise"],near=(d["near0"],d["near1"]),eat=d["eat"],rough=d["rough"],noise=(d["nscale"],d["noffset"]),local=(d["local0"],d["local1"]),wide=(UX["wide0"],UX["wide1"]),most=UX["most"],gain=d["gain"],feet=(d["feet0"],90.),smooth=d["smooth"],law=(d["slow"],d["fast"],d["more"]),power=d["power"],sat=d["sat"],patch=(d["patch0"],d["patch1"]),rows=d["rows"],halo=(d["halo0"],d["halo1"]),soft=(d["soft"],) if d["soft"]>.02 else None)
UX=json.load(open(os.environ["DISPLAY_X"]))["x"]
def displayed(k):
    """a kept scan under the display of the upper camera: its white, black and gamma, its wide background and the level at which the background is held"""
    k["white"]=.261*UX["white"]; k["black"]=UX["black"]*k["white"]; k["gamma"]=UX["gamma"]; return k
K={}
def more(p):
    r=np.array(tiers_now.row(p),float); q=np.array(patch_now.row(p),float)
    try: c=chains.one(p)[:8]
    except Exception: c=np.full(8,np.nan)
    return dict(tiers=r[:9],spectrum=np.r_[np.log(r[10:19]),r[19]],greys=r[22:28],patch=q[[10,11,12,13,14,15]],chains=c,centre=np.array(centre_law.row(p),float)[IX],raw=np.array(centre_deep.row(p),float)[:36],clusters=np.array(clusters.row(p),float),each=np.array(deep_lines.row(p),float)[EACH],mink=mink.row(p)[MI],strokes=strokes.of_print(p))
def work(a):
    x,e=a
    if e not in K: k=displayed(pickle.load(open(f"{kept}/{e}.pkl","rb"))); K[e]=(k,np.asarray(get(os.environ.get("UPPER","/dev/shm/look2/pk14")+f"/pk_{e}.png"),float))
    k,u=K[e]; _,p=shown(k,**as_v(x)); p=np.asarray(p,float); m=more(p); m["under"]=np.array(under_wide.row(u,p),float)[:41]; return asked(u,p),f.stats(u,p),float(p.mean()),float((p>=250).mean()),grain(p),m
P=[asked(get(a),get(b)) for a,b in PAIRS.values()]; PG=[grain(get(b)) for a,b in PAIRS.values()]; P95=f.published(); m95,sd95=f.scale(P95); REAL=[np.asarray(get(b),float) for a,b in PAIRS.values()]; PM=[dict(more(r),under=np.array(under_wide.row(get(q),r),float)[:41]) for (q,_),r in zip(PAIRS.values(),REAL)]; FL=dict(tiers=.12,spectrum=.06,greys=.05,patch=.05,chains=.05,centre=.08,raw=.08,under=.06,clusters=.08,each=.04,strokes=.02); bright=np.array([[r.mean(),(r>=250).mean()] for r in REAL]); print("published mean grey",bright[:,0].round(1),"white",bright[:,1].round(4),flush=True)
LEVEL=[float(v) for v in os.environ.get("LEVEL","36.6,4.").split(",")]
def score(rows):
    o=loss_of([r[0] for r in rows],P); o["n95"]=f.misfit(np.array([r[1] for r in rows]),m95,sd95)[0]; g=np.mean([r[2] for r in rows]); o["grain"],o["course"]=misfit6([r[4] for r in rows],PG); 
    for k in FL:
        a=np.array([x[k] for x in PM]); m=a.mean(0); s=np.maximum(a.std(0,ddof=1),FL[k] if k=="spectrum" else np.where([h.startswith("likeness") for h in clusters.H],.06,.08*np.abs(m)) if k=="clusters" else FL[k]*np.abs(m)); o[k]=float(np.sqrt(np.mean(np.clip((np.nanmean([r[5][k] for r in rows],0)-m)/s,-4,4)**2)))
    a=np.array([x["mink"] for x in PM]); mm=a.mean(0); zz=np.clip((np.nanmean([r[5]["mink"] for r in rows],0)-mm)/np.maximum(a.std(0,ddof=1),.04*np.abs(mm)+1e-6),-5,5)
    for z,ix in MZ.items(): o["shape "+z]=float(np.sqrt(np.mean(zz[ix]**2)))
    o["level"]=abs(g-LEVEL[0])/LEVEL[1]; o["grey level"]=g; o["white"]=float(np.mean([r[3] for r in rows]))
    w=dict(dict(inside=1.5,rim=1.,outside=1.,slopes=1.,ring=1.,n95=2.,level=.5,grain=2.,course=1.,spectrum=2.,tiers=1.,greys=1.5,patch=1.,chains=1.,centre=1.,raw=3.,under=3.,clusters=2.,each=3.,strokes=3.,**{"shape middle":3.,"shape rim":2.,"shape field":3.}),**json.loads(os.environ.get("W","{}"))); o["all"]=float(np.sqrt(sum(w[k]*min(o[k],4.)**2 for k in w)/sum(w.values()))); return o
if __name__=="__main__":
    rng=np.random.default_rng(seed); c,s=start.copy(),spread.copy(); log=[]; best=None
    with Pool(workers) as pool:
        for g in range(gens):
            X=[np.clip(c+s*rng.standard_normal(len(c)),low,high) for _ in range(pop)]; X[0]=c.copy()
            if best is not None: X[1]=best[1]
            R=pool.map(work,[(x,e) for x in X for e in eyes],chunksize=1); S=[score(R[i*len(eyes):(i+1)*len(eyes)]) for i in range(pop)]; order=np.argsort([o["all"] for o in S]); top=[X[i] for i in order[:max(pop//4,3)]]
            if best is None or S[order[0]]["all"]<best[0]: best=(S[order[0]]["all"],X[order[0]].copy(),S[order[0]])
            c=.35*c+.65*np.mean(top,0); s=np.maximum(.75*s+.35*np.std(top,0),.08*spread)
            log.append(dict(best=best[0],v=as_v(best[1]),s=best[2],centre=c.tolist())); json.dump(dict(names=names,log=log,x=best[1].tolist(),v=as_v(best[1])),open(out,"w"),default=float)
            print(g,"centre",round(S[0]["all"],3),"best",round(best[0],3)," ".join(f"{k} {best[2][k]:.2f}" for k in ("inside","rim","outside","slopes","ring","n95","grain","course","spectrum","tiers","greys","patch","chains","centre","raw","under","clusters","each","strokes","shape middle","shape rim","shape field","grey level")),flush=True)
    print(json.dumps(as_v(best[1]),default=float))
