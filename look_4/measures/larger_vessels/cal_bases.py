import sys,json,time; sys.path[:0]=["/dev/shm/look2"]
from cal import *
import cal
E=(2001,2005,6001)
def length(a):
    base,eye,fill=a; n=cal._net(base,eye,fill); nd_,sg,meta,_=n; cx,cy=meta["field"]["centre"]; x,y=nd_.x.to_numpy(),nd_.y.to_numpy(); a_,b_=sg.a.to_numpy(),sg.b.to_numpy(); L=np.hypot(x[a_]-x[b_],y[a_]-y[b_]); mx,my=.5*(x[a_]+x[b_]),.5*(y[a_]+y[b_]); k=(np.hypot(mx,my)>1.0)&(np.abs(mx-cx)<1.5)&(np.abs(my-cy)<1.5); g=np.stack(np.meshgrid(np.linspace(cx-1.5,cx+1.5,301),np.linspace(cy-1.5,cy+1.5,301))); A=(np.hypot(*g)>1.0).mean()*9; return [L[k&(sg.bed.to_numpy()==b)].sum()/A for b in (1,2,3)]
if __name__=="__main__":
    q=json.load(open("/dev/shm/look2/f28.json"))["Q3c"]; s={**{f"shape.{k}":v for k,v in q["shape"].items()},**q["cam"],"speckle_corr":.65,"overlap_b":.65,"cap":1.6}; old={**s,"shape.middle":1.,"shape.clot":0.,"shape.risers":.6,"slabs.deep.top":["ZEISS_IPL",-24.],"noise.1.top":["ZEISS_IPL",-24.]}; bg={"display.local_background":[.76,12.]}
    f=lambda to,lu=.6: {"fill":{"to":to,"lumen":lu}}
    V={"C3":("C3",{**s,**bg}),"C1":("C1",{**s,**bg}),"E1":("E1",{**s,**bg}),"A1":("A1",{**s,**bg}),"A3":("A3",{**s,**bg}),"pk+f25":("pk",{**old,**bg,**f(25.)}),"pk+f30":("pk",{**old,**bg,**f(30.)}),"M1+f25":("M1",{**old,**bg,**f(25.)}),"M1+f28":("M1",{**old,**bg,**f(28.)}),"M2+f25":("M2",{**old,**bg,**f(25.)}),"M2+f28":("M2",{**old,**bg,**f(28.)}),"M1+f28b":("M1",{**old,**bg,**f(28.,.75)}),"M2+f28b":("M2",{**old,**bg,**f(28.,.75)}),"C3+f30":("C3",{**s,**bg,**f(30.)})}
    with ProcessPoolExecutor(4) as pool:
        T=Target(pool)
        for n,(b,x) in V.items():
            z=T.z(list(pool.map(cal._job,[(x,b,e) for e in E]))); l=np.mean(list(pool.map(length,[(b,e,x.get("fill") or {}) for e in E])),0); o=np.argsort(-np.abs(np.where(T.deep,z,0)))[:6]; print(f"{n:9s} deep {rms(z[T.deep]):.3f} upper {rms(z[~T.deep]):.3f}  mm/mm2 superficial {l[0]:.1f} middle {l[1]:.1f} deep {l[2]:.1f} |", "; ".join(f"{T.names[k][5:]} {z[k]:.1f}" for k in o),flush=True)
