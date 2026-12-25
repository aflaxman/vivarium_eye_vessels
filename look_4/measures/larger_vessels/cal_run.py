"""Gauss-Newton on the settings of camera and lumens: python cal_run.py BASE START.json OUT_FOLDER ROUNDS [NAMES,]   Every round measures how each setting moves the features of both layers (three eyes, the same seeds), solves for the change that brings them nearest to the prints with a leash, takes the best of a few leashes by true pictures, and writes the settings."""
import sys,json,time; sys.path[:0]=["/dev/shm/look2"]
from cal import *
import cal
E=(2001,2005,6001)
#        name: step, least, most
P={"beam_fwhm_um":(.8,9,18),"overlap_b":(.08,.3,.95),"speckle_corr":(.08,.3,.95),"speckle_cv":(.04,.2,.7),"looks_max":(1.5,5,25),"tail_weight":(.08,.2,1.),"smooth_px":(.05,.3,.9),"display.white":(.012,.2,.34),"display.local_background.0":(.04,.5,.9),"display.local_background.1":(1.2,6,18),"display.background_wide.0":(.05,0,.4),"display.background_most":(.05,.5,1.),"gaps.looks":(.06,.3,1.),"gaps.power":(.2,.8,3.),"gaps.left":(.05,0,.5),"gaps.soft":(.1,.2,1.5),"gaps.width_px":(.1,.5,2.),"motion.drift_um":(.4,0,4),
"noise.0.scale":(.003,.01,.05),"noise.0.offset":(.004,-.01,.07),"noise.0.corr_fast_px":(.08,.3,1.6),"noise.0.corr_slow_px":(.08,.3,1.6),"noise.0.scale_per_um":(.004,0,.08),
"top":(5,-60,-12),"slabs.deep.gain":(.05,.6,1.4),"noise.1.scale":(.003,.005,.05),"noise.1.offset":(.004,-.03,.04),"noise.1.corr_fast_px":(.08,.3,1.6),"noise.1.corr_slow_px":(.08,.3,1.6),"noise.1.scale_per_um":(.004,0,.08),"removal_loss":(.08,.2,1.),"removal_grey":(.03,0,.3),
"shape.arms":(.08,.5,1.4),"cap":(.2,.9,3.),"shape.middle":(.08,.3,1.3),"shape.deep":(.06,.7,1.4),"spread":(.15,.2,1.8),"shape.bend":(1.5,0,12),"shape.beads":(.08,0,.8),"shape.clot":(.15,0,.9),"shape.feeders":(.12,.3,1.2),"shape.risers":(.12,.3,1.2),"shape.lines_bend":(.8,0,5),"shape.lines_beads":(.06,0,.4)}
HOLD=tuple(filter(None,(sys.argv[5] if len(sys.argv)>5 else "").split(",")))
def settings(x):
    s={}; 
    for k,v in x.items():
        if k=="top": s["slabs.deep.top"]=["ZEISS_IPL",v]; s["noise.1.top"]=["ZEISS_IPL",v]
        elif k.startswith("display.local_background."): s.setdefault("display.local_background",[0,0])[int(k[-1])]=v
        elif k.startswith("display.background_wide."): s["display.background_wide"]=[v,82.4]
        else: s[k]=v
    s["shape.bend_um"]=x.get("shape.bend_um",80.); s["shape.beads_um"]=x.get("shape.beads_um",60.); s["shape.clot_um"]=45.; return s
def held(k,v): st,a,b=P[k]; return float(min(max(v,a),b))
if __name__=="__main__":
    base,start,out,rounds=sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3],int(sys.argv[4]); os.makedirs(out,exist_ok=True); names=[k for k in P if k not in HOLD]; x={k:float(start[k]) for k in P}; fill=start.get("fill")
    def full(y): s=settings(y); s.update({"fill":fill} if fill else {}); return s
    with ProcessPoolExecutor(4) as pool:
        T=Target(pool); W=np.where(T.deep,1.,float(os.environ.get("UPPER_WEIGHT",".7"))); lib=np.array([not n.endswith("mean grey") for n in T.names]); 
        def many(ys): r=list(pool.map(cal._job,[(full(y),base,e) for y in ys for e in E],chunksize=1)); return [T.z(r[3*i:3*i+3]) for i in range(len(ys))]
        def loss(z): h=np.abs(z); h=np.where(h<3,h**2,6*h-9); return float((W*h).mean())
        z0=many([x])[0]; print("start",round(loss(z0),4),"deep",round(rms(z0[T.deep]),3),"upper",round(rms(z0[~T.deep]),3),flush=True)
        for turn in range(rounds):
            t=time.time(); ys=[]
            for k in names: st=P[k][0]; v=held(k,x[k]+st); v=v if abs(v-x[k])>.4*st else held(k,x[k]-st); ys.append({**x,k:v})
            Z=many(ys); J=np.stack([(z-z0)/((y[k]-x[k])/P[k][0]) for z,y,k in zip(Z,ys,names)],1); w=np.sqrt(W*np.where(np.abs(z0)>3,3/np.abs(z0),1.)); cand=[]; info=[]
            for lam in (3.,10.,30.,100.):
                A=J*w[:,None]; H=A.T@A+lam*np.eye(len(names)); d=-np.linalg.solve(H,A.T@(w*z0)); 
                for scale in (1.,.6): y=dict(x); [y.__setitem__(k,held(k,x[k]+scale*d[i]*P[k][0])) for i,k in enumerate(names)]; cand.append(y); info.append((lam,scale))
            C=many(cand); L=[loss(z) for z in C]; b=int(np.argmin(L)); print(f"round {turn+1}: "+" ".join(f"{i}:{l:.3f}" for i,l in zip(info,L)),round(time.time()-t),"s",flush=True)
            single=[loss(z) for z in Z]; 
            if min(L)>=loss(z0) and min(single)>=loss(z0): print("no better"); break
            if min(single)<min(L): b=int(np.argmin(single)); x,z0=ys[b],Z[b]
            else: x,z0=cand[b],C[b]
            json.dump({**x,**({"fill":fill} if fill else {})},open(f"{out}/round_{turn+1}.json","w"),indent=1); print("  now",round(loss(z0),4),"deep",round(rms(z0[T.deep]),3),"upper",round(rms(z0[~T.deep]),3)); print("  "+", ".join(f"{k} {v:.4g}" for k,v in x.items())); o=np.argsort(-np.abs(z0))[:12]; print("  far:","; ".join(f"{T.names[k]} {z0[k]:.1f}" for k in o),flush=True)
