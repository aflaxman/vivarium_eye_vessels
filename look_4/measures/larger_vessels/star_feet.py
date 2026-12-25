import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from haze_where import get, maps
from stars_now import tensor, score, yy, xx
src=open("/dev/shm/look2/blobs.py").read(); exec(src[src.index("def tops"):src.index("def row")])
D,F=[],[]
for e in range(186,195):
    q=np.load(f"/dev/shm/look2/lab/feet_{e}.npz"); d=np.asarray(get(f"/dev/shm/look2/pk5p/pk_{e}_deep.png"),float); f,r,cm,c,m,fl,Z=maps(get(f"/dev/shm/look2/pk5p/pk_{e}.png"),d); f=f&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=12); g=d/d[f].mean(); l,t=tensor(g); st=score(l,t,20,160); a,b=tops(np.where(f,st,-9),f,10,35); D.append(10*np.min(np.hypot(a[:,None]-q["y"],b[:,None]-q["x"]),1)); near=10*np.min(np.hypot(yy[...,None]-q["y"],xx[...,None]-q["x"]),2); F.append([fl[f&(near>=u)&(near<v)].mean()/fl[f].mean() for u,v in ((0,40),(40,80),(80,120),(120,200))])
D=np.array(D); print("distance of the ten strongest stars to the nearest foot, um: quartiles",np.percentile(D,(25,50,75)).round(),"of the three strongest",np.percentile(D[:,:3],(25,50,75)).round()); print("floor over the field's by the distance from a FOOT (0-40 40-80 80-120 120-200):",np.mean(F,0).round(3))
