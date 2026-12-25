"""A residue of the removal that is uneven from place to place: python patchy.py KEPT X.json 'RES:SD:UM[:SUB]' ... [out=FOLDER] [eyes=...]   RES x h of the tail is left, h lognormal of mean 1 with SD, smooth over UM; SUB x a V taken off everything but the slab's own flow"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import es
from es import *  # noqa: F401,F403
from fast import _a, as_print
import parts_now as PN, pieces_above as PA, rim_runs as RR
from multiprocessing import Pool
T=["in0-80 ridge 2.2 elong","in0-80 ridge 2.2 along rim","in0-80 p97","in0-80 p90","in0-80 p75","in0-80 p50","in0-80 black","in0-80 band 1.0 sd","in0-80 band 2.2 sd","in0-80 coh 0.7","in80+ black","in80+ mean","in80+ p97","in80+ band 2.2 sd","in80+ coh 1.0","in80+ coh 1.0 sd","in80+ band 0.7 skew","rim0-150 ridge 0.7 top","rim0-150 p50","rim0-150 coh 0.7","rim0-150 band 3.2 sd","outer p50","outer p97","outer black","outer coh 1.0","outer band 4.7 sd"]
def hills(shape,um,pitch,sd,seed):
    if sd<=0: return np.ones(shape)
    g=nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape),um/pitch,mode="wrap"); g/=g.std(); return np.exp(sd*g-.5*sd*sd)
def picture3(k,x,preset,unit,pitch,res,sd,um,sub,seed):
    A=np.minimum(k["above"]/unit,1.0); lost=1.0-x["loss"]*A**x["loss_pow"]; g=x["n1_g"]; scale=x["n1_30"]/(1+30*g); noise=np.maximum(x["n1_off"]+scale*(1.0+g*k["held"])*k["q"],0.0)*unit*lost; flow=k["flow"]*lost
    left=res*hills(A.shape,um,pitch,sd,seed)*k["tail"]; own=np.where(flow>x["residue"]*k["tail"],x["gain"]*flow,0.0); shown=np.maximum(own,np.maximum(np.maximum(left,noise)-sub*unit*A,0.0))
    if x["veil"]>0: shown=shown+x["veil"]*unit*A**x["veil_pow"]
    d=preset.display; p=_a.processed(shown/unit,d,1.0,pitch); return as_print(_a.exported(_a.grey_levels(p,d.black,_a.white_of_shot(d,d.black,None),d.gamma,d.levels),preset.export_pixels,d.jpeg_quality))
if __name__=="__main__":
    A_=[q for q in sys.argv[1:] if "=" not in q]; O={q.split("=")[0]:q.split("=")[1] for q in sys.argv[1:] if "=" in q}
    x0=json.loads(Path(A_[1]).read_text()); [x0.setdefault(n,v) for n,v in (("loss_pow",1.0),("grain",0.0),("veil_cv",0.0),("veil_pow",1.0))]; cam=camera_of({**BASE,**places(x0)}); K=load(A_[0],O.get("eyes","2001,2005,6001").split(",")); V=A_[2:]
    def one(j):
        s=list(map(float,V[j].split(":"))); s+=[0.0]*(4-len(s)); R,P=[],[]
        for e,k in K.items():
            p=picture3(k,x0,cam,k["unit"],k["pitch"],*s,7000+int(e))
            if "out" in O: Path(O["out"]).mkdir(exist_ok=True); Image.fromarray(p).save(Path(O["out"])/f"H{j}_{e}_deep.png"); Image.fromarray(k["up"].astype(np.uint8)).save(Path(O["out"])/f"H{j}_{e}.png")
            r=PN.stats(np.asarray(p,float)); q=RR.row(p); R.append([r[t] for t in T]+[q[0],q[6],q[1],q[7],q[9]]); P.append(PA.row(k["up"],p)[:2])
        return np.concatenate([np.nanmean(R,0),np.nanmean(P,0)])
    TT=T+["ridges -150..-80 mm a mm2","ridges -80..0","runs -150..-80 a mm2","runs -80..0","bright -80..0","pieces inside, px","upper on them"]
    from PIL import Image
    D=[]
    for n,(u,d) in PAIRS.items():
        uu,dd=get(C+u),get(C+d); r=PN.stats(np.asarray(dd,float)); q=RR.row(dd); D.append([r[t] for t in T]+[q[0],q[6],q[1],q[7],q[9],*PA.row(uu,dd)[:2]])
    D=np.array(D)
    with Pool(2) as p: M=np.array(p.map(one,range(len(V)),chunksize=1))
    print(" "*27+"lowest highest | "+" ".join(a.rjust(13) for a in V))
    for j,t in enumerate(TT): lo,hi=D[:,j].min(),D[:,j].max(); print(t.ljust(27)+f"{lo:6.3f} {hi:6.3f} | "+" ".join((f"{m[j]:7.3f}"+("  in" if lo<=m[j]<=hi else "    ")).rjust(13) for m in M))
