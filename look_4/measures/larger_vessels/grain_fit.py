"""The grain of the dark middle of deep pictures under noises of cam_lab2: its likeness at 1, 2 and 3 pixels along rows, columns and the two diagonals, its spread (sd over mean), skewness, and how long its bright specks are over how wide (moments of the specks above the 90th percentile), and the share of them that lie within 30 degrees of the rows: python grain_fit.py RULES.json EYES LAB"""
import sys, json, pickle; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, cam_lab2
from scipy import ndimage as nd
from haze_fit import pairs
from haze_where import get
from stars_now import middle
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); r=nd.distance_transform_edt(m)*um; w=r>110; b=d-nd.gaussian_filter(d,4.); x=np.where(w,b-b[w].mean(),0.); c=lambda dy,dx: (x*np.roll(x,(dy,dx),(0,1)))[w&np.roll(w,(dy,dx),(0,1))].mean()/(x[w]**2).mean(); o=[c(0,1),c(1,0),(c(1,1)+c(1,-1))/2,c(0,2),c(2,0),c(0,3),c(3,0)]; v=d[w]; o+=[v.std()/v.mean(),((v-v.mean())**3).mean()/v.std()**3]
    z=nd.zoom(d,3,order=3); W=np.kron(w,np.ones((3,3),bool)); z=nd.gaussian_filter(z,1.); t=np.percentile(z[W],88); L,n=nd.label((z>t)&W); A=[];T=[]
    for i,s in enumerate(nd.find_objects(L)):
        y,x_=np.nonzero(L[s]==i+1)
        if len(y)<12: continue
        C=np.cov(np.stack([x_,y]))+np.eye(2)/12; e,V=np.linalg.eigh(C); A.append(np.sqrt(e[1]/e[0])); T.append(np.degrees(np.arctan2(V[1,1],V[0,1]))%180)
    A,T=np.array(A),np.array(T); T=np.minimum(T,180-T); k=A>1.3; return np.array(o+[np.median(A),(T[k]<30).mean(),(T[k]>60).mean(),len(A)/(w.sum()*1e-4)])
H="1col 1row 1dia 2col 2row 3col 3row sd/m skew long flat<30 up>60 a_mm2".split()
if __name__=="__main__":
    P=np.array([row(get(p[1])) for p in pairs.values()]); print(" ".ljust(16)," ".join(h.rjust(7) for h in H)); print("published".ljust(16)," ".join(f"{x:7.2f}" for x in P.mean(0))); print("  least".ljust(16)," ".join(f"{x:7.2f}" for x in P.min(0))); print("  most".ljust(16)," ".join(f"{x:7.2f}" for x in P.max(0)))
    V=json.load(open(sys.argv[1])); K=[pickle.load(open(f"/dev/shm/look2/{sys.argv[3]}/{e}.pkl","rb")) for e in sys.argv[2].split(",")]
    for n,c in V.items(): c={k:tuple(x) if isinstance(x,list) else x for k,x in c.items()}; print(n.ljust(16)," ".join(f"{x:7.2f}" for x in np.mean([row(cam_lab2.shown(k,**c)[1]) for k in K],0)),flush=True)
