"""What a faint copy of the superficial export in the deep export would do, tried on finished exports (300 px) of the package: python copy_try.py FORM:a[:q] ...   FORM max | add ; both by the grey level of the upper picture to the power q"""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import copy_now, dark_now, holes_where
from haze_get import get, C
from numbers14 import as_print
EYES=[168,169,170,171,172,173,174,175,176]; D="/dev/shm/look2/pk2/pk_"
def mixed(d,u,form,a,q):
    d,u=np.asarray(d,float),np.asarray(u,float); s=a*255*(u/255)**q
    r=np.maximum(d,s) if form=="max" else d+s*(1-d/255); return np.clip(np.rint(r),0,255).astype(np.uint8)
def one(j):
    w,e=j; d,u=get(f"{D}{e}_deep.export.png"),get(f"{D}{e}.export.png"); p,q=w.split(":")[0],[float(x) for x in w.split(":")[1:]]; x=as_print(mixed(d,u,p,q[0],q[1] if len(q)>1 else 1.)) if p!="none" else as_print(np.asarray(d)); y=as_print(np.asarray(u)); return w,copy_now.row(x,y),dark_now.row(x),holes_where.row(x,y)
def shown(n,v):
    a,b,c=(np.nanmean([r[i] for r in v],0) for i in (0,1,2)); print(n.ljust(14)+f"{a[0]:7.3f} {a[3]:6.3f} | "+" ".join(f"{z:.3f}" for z in a[6:24:3])+" | "+" ".join(f"{z:.2f}" for z in a[7:25:3])+f" | {b[0]:.3f} {b[1]:.3f} | {b[12]:5.1f} {b[13]:5.1f} {b[14]:5.1f} | {c[0]:.2f} "+" ".join(f"{z:5.1f}" for z in c[3:7]),flush=True)
if __name__=="__main__":
    print("              corr  dim   | dark share by the upper level 0 .15 .4 .8 1.3 2.0      | median of the deep one there       | <.15  <.3   | dark circles 16 20 25   | upper at holes, holes by level .4 .8 1.3 2")
    U={"sacconi":C+"/look10_reader_kit/real/real_1.png","singer":C+"/look10_reader_kit/real/real_2.png","terheyden":C+"/controls_19/terheyden.png","zheng":C+"/controls_19/zheng.png"}; P=[]
    for q in U: d,u=get(C+f"/controls_deep/{q}.png"),get(U[q]); P.append((copy_now.row(d,u),dark_now.row(d),holes_where.row(d,u)))
    shown("published",P); W=sys.argv[1:]
    with ProcessPoolExecutor(1) as pool: R=list(pool.map(one,[(w,e) for w in W for e in EYES]))
    for w in W: shown(w,[r[1:] for r in R if r[0]==w])
