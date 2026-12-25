import json,sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from tex_lib import distances
T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"
place={39:dict(V4=2.17,V5=2.33,V3=2.67,V2=2.83,V6=5.42,V1=5.58),40:dict(V5=1.75,V4=1.75,R9=4.,R8=4.25,R5=4.42,R7=4.83),41:dict(V5=2.,V4=2.08,J5=2.92,J1=4.33,J3=4.58,J2=5.08),42:dict(V5=2.75,Q3c=3.17,Q1c=3.17,Q2c=3.33,J5c=4.,J5=4.58),44:dict(V5=1.,Q3c=2.33,E1=2.67,E2=4.,G8=5.,G10=6.)}
allv={}
for n in place:
    s=json.load(open(f"{T}/spec_rank_{n}.json")); e=s["eyes"]["2001"]
    for v,p in e.items(): allv[f"{n}:{v}"]=p.replace("2001_deep","*_deep")
N,Z=distances(allv); from scipy.stats import spearmanr
for clip in (99.,6.,4.,3.):
    row=[]
    for n,of in place.items(): d=[np.sqrt((np.clip(Z[f"{n}:{v}"],-clip,clip)**2).mean()) for v in of]; row.append((n,round(spearmanr(d,list(of.values()))[0],2)))
    print("clip",clip,row)
for n,of in place.items(): print(n," ".join(f"{v} {of[v]:.2f}/{np.sqrt((np.clip(Z[f'{n}:{v}'],-4,4)**2).mean()):.2f}" for v in of))
# which features go with the places, within rankings
P=np.concatenate([np.array(list(of.values()))-np.mean(list(of.values())) for of in place.values()]); A=np.concatenate([np.abs(np.array([Z[f"{n}:{v}"] for v in of]))-np.abs(np.array([Z[f"{n}:{v}"] for v in of])).mean(0) for n,of in place.items()]); c=np.array([np.corrcoef(P,A[:,k])[0,1] if A[:,k].std()>.15 else 0. for k in range(A.shape[1])]); o=np.argsort(-c); print("features whose distance goes with a worse place:"); print("; ".join(f"{N[k]} {c[k]:.2f}" for k in o[:40]))
np.savez("/dev/shm/look2/tex_check.npz",N=np.array(N),c=c)
