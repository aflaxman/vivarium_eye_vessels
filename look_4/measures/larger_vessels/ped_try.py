"""Settings with the noise on a pedestal: texture, grain of the middle, and the greys. python ped_try.py SETTINGS.json   (name -> changes of cal3's last round)"""
import sys,json; A=sys.argv; sys.argv=[A[0],"P3","/dev/null","/tmp/x","0"]; sys.path[:0]=["/dev/shm/look2"]
from cal import *
import cal
from PIL import Image
OUT="/dev/shm/look2/ped"; os.makedirs(OUT,exist_ok=True)
def job(a):
    from cal_run2 import settings
    n,ch,e=a; p=f"{OUT}/{n}_{e}_deep.png"
    x=json.load(open("/dev/shm/look2/cal3_P3/round_3.json")); x.pop("fill",None); shared={k:ch.pop(k) for k in list(ch) if k.startswith("_")}; x.update(ch); s=settings(x); s.update({k[1:]:v for k,v in shared.items()})
    d=picture(s,"P3",e,only_deep=True); Image.fromarray(d).save(p); return p
def look(a):
    from tex_lib import one
    from grain_lines import patch, feats, bank, surrogate
    from middle_grain2 import row
    import warnings; warnings.filterwarnings("ignore")
    p=a; v=one(p); g=row(np.asarray(Image.open(p),float)); h,k,R=patch(p); B=bank(100); f=lambda z: feats(np.where(k,z-z[k].mean(),0.),k,B); rng=np.random.default_rng(3); u=f(h); S=np.array([f(surrogate(h,k,rng)) for _ in range(8)]); z=(u-S.mean(0))/S.std(0,ddof=1); return v,g[0],[u[3],z[3],z[9]],g[1]
if __name__=="__main__":
    V=json.load(open(A[1])); E=(2001,2005,6001)
    from tex_lib import spread
    with ProcessPoolExecutor(4) as pool:
        N,mr,s=spread(); P=list(pool.map(job,[(n,dict(ch),e) for n,ch in V.items() for e in E])); L=list(pool.map(look,P))
    print("texture | middle: greys 25 50 75 90 95 99 | hangs together 10 20 rows, cols | direct, less surrogates 26, 36 | bed by distance -150..700 brightness | far")
    for i,n in enumerate(V):
        q=L[3*i:3*i+3]; X=np.array([[r[0][k] for k in N] for r in q]).mean(0); z=(X-mr)/s; m=np.mean([r[1] for r in q],0); u=np.mean([r[2] for r in q],0); b=np.mean([r[3] for r in q],0); o=np.argsort(-np.abs(z))[:5]; print(f"{n:5s} {np.sqrt((np.clip(z,-4,4)**2).mean()):.3f} | "+" ".join(f"{x:.2f}" for x in m[:6])+" | "+" ".join(f"{x:.2f}" for x in m[7:11])+f" | {u[0]:.3f} {u[1]:5.1f} {u[2]:5.1f} | "+" ".join(f"{b[2*k+1]:.2f}" for k in range(9))+" | "+"; ".join(f"{N[k]} {z[k]:.1f}" for k in o),flush=True)
