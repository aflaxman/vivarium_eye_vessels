"""A removal of projections that subtracts: python sub_try.py KEPT X.json 'SUB:RES:OFF:SCALE' ... [out=FOLDER]   SUB x a (V) is taken off, RES x a x noise of its own (V) is added before nothing falls below 0; OFF, SCALE: offset of the static noise and a factor of its scale"""
import sys; sys.path[:0]=["/dev/shm/look2"]
from es import *  # noqa: F401,F403
from fast import _a, as_print
import under_caps as U, ring_now as R, oriented_now as O
from PIL import Image
def picture(k,x,preset,unit,pitch,sub,res,seed):
    A=np.minimum(k["above"]/unit,1.0); lost=1.0-x["loss"]*A**x["loss_pow"]; g=x["n1_g"]; scale=x["n1_30"]/(1+30*g); noise=np.maximum(x["n1_off"]+scale*(1.0+g*k["held"])*k["q"],0.0)*unit*lost; flow=k["flow"]*lost
    left=x["residue"]*k["tail"]; shown=np.maximum(np.maximum(np.where(flow>left,x["gain"]*flow,0.0),left),noise)
    if sub>0 or res>0: shown=np.maximum(shown-sub*unit*A+res*unit*A*k["z2"],0.0)
    if x["veil"]>0: shown=shown+x["veil"]*unit*A**x["veil_pow"]
    d=preset.display; p=_a.processed(shown/unit,d,1.0,pitch); return as_print(_a.exported(_a.grey_levels(p,d.black,_a.white_of_shot(d,d.black,None),d.gamma,d.levels),preset.export_pixels,d.jpeg_quality))
if __name__=="__main__":
    x0=json.loads(Path(sys.argv[2]).read_text()); [x0.setdefault(n,v) for n,v in (("loss_pow",1.0),("grain",0.0),("veil_cv",0.0),("veil_pow",1.0))]; cam=camera_of({**BASE,**places(x0)}); K=load(sys.argv[1],["2001","2005","6001"]); out=next((Path(q[4:]) for q in sys.argv[3:] if q[:4]=="out="),None)
    P=[(get(C+a),get(C+b)) for n,(a,b) in PAIRS.items()]
    def told(name,UD):
        u=np.nanmean([U.row(a,b) for a,b in UD],0); r=np.nanmean([R.row(b) for a,b in UD],0); g=np.mean([[b[OK].mean(),(b[OK]<=1).mean(),*[np.percentile(b[OK],q) for q in (40,80,95)]] for a,b in ((a,np.asarray(b,float)) for a,b in UD)],0); o=np.mean([O.row(np.asarray(b,float)) for a,b in UD],0)
        print(name.ljust(22)+"ring/hole mean "+" ".join(f"{v:4.2f}" for v in u[2:4])+" black "+" ".join(f"{v:4.2f}" for v in u[4:6])+" | by fifths mean "+" ".join(f"{v:4.2f}" for v in u[6:11])+" black "+" ".join(f"{v:4.2f}" for v in u[11:16])+" | black in "+" ".join(f"{r[5*i]:4.2f}" for i in (0,1,2,4,6))+" spread "+" ".join(f"{r[5*i+4]:4.2f}" for i in (0,1,2,4,6))+" | net "+" ".join(f"{v:5.2f}" if v<1 else f"{v:4.0f}" for v in g)+" | v20 v30 "+" ".join(f"{100*o[i]:3.0f}" for i in (9,10)),flush=True)
    told("prints",P)
    for i,a in enumerate(q for q in sys.argv[3:] if q[:4]!="out="):
        s=list(map(float,a.split(":")))+[x0["n1_off"],1.0][len(a.split(":"))-2:]; x={**x0,"n1_off":s[2],"n1_30":x0["n1_30"]*s[3]}; UD=[]
        for e,k in K.items():
            p=picture(k,x,cam,k["unit"],k["pitch"],s[0],s[1],int(e)); UD.append((k["up"],p))
            if out: out.mkdir(exist_ok=True); Image.fromarray(p).save(out/f"X{i}_{e}_deep.png")
        told(a,UD)
