"""The strengths of the gathering places of a deep picture by rank (stars_now.score at 20 to 160 um), how far each lies from its nearest and from the rim, and how one-sided it is (|mean of the unit vectors of its spokes, weighted by what each has|): python star_ranks.py NAME=PATTERN ..."""
import sys, glob; sys.path[:0]=["SCRATCH/agents/pictures/scripts"]
import numpy as np
from scipy import ndimage as nd
from haze_where import get, maps
from haze_fit import pairs
from stars_now import tensor, score, yy, xx, middle
src=open("SCRATCH/agents/pictures/scripts/blobs.py").read(); exec(src[src.index("def tops"):src.index("def row")])
N=12
def row(s,d):
    m,_u=middle(np.asarray(d,float)/255.); f=maps(s,d)[0]; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=f&(E>=16); g=np.asarray(d,float); q=g/g[f].mean(); l,t=tensor(q); st=score(l,t,20,160); a,b=tops(np.where(f,st,-9),f,N,25); a,b=np.asarray(a,int),np.asarray(b,int); v=st[a,b]; D=np.hypot(a[:,None]-a[None],b[:,None]-b[None])*10; np.fill_diagonal(D,9e9); rim=nd.distance_transform_edt(~m)*10; one=[]
    for y,x in zip(a,b):
        dy,dx=yy-y,xx-x; R=np.hypot(dy,dx)*10; w=(R>40)&(R<160); th=np.arctan2(dy,dx); al=l*np.maximum(np.cos(2*(t-th)),0)*w; k=np.array([al[w&(np.abs((th-u+np.pi)%(2*np.pi)-np.pi)<np.pi/12)].sum() for u in np.arange(12)*np.pi/6]); one.append(np.abs((k*np.exp(1j*np.arange(12)*np.pi/6)).sum())/k.sum())
    return np.r_[v,D.min(1)[:6].mean(),D.min(1).mean(),rim[a,b][:6].mean(),np.mean(one[:6]),np.mean(one), f.sum()*1e-4]
if __name__=="__main__":
    V={"published":[row(get(a),get(b)) for a,b in pairs.values()]}
    for a in sys.argv[1:]: n,p=a.split("="); V[n]=[row(get(f.replace("_deep","")),get(f)) for f in sorted(glob.glob(p))]
    print("strength by rank 1..12 | nearest (um) of the first 6, of all | from the rim, first 6 | one-sided first 6, all | mm2")
    for n,v in V.items():
        z=np.mean(v,0); s=np.std(v,0,ddof=1); print(n.ljust(10)," ".join(f"{x:5.2f}" for x in z[:N]),"|"," ".join(f"{x:5.0f}" for x in z[N:N+3]),"|"," ".join(f"{x:.3f}" for x in z[N+3:N+5]),"|",f"{z[-1]:.1f}"); print("   spread "," ".join(f"{x:5.2f}" for x in s[:N]),"|"," ".join(f"{x:5.0f}" for x in s[N:N+3]),"|"," ".join(f"{x:.3f}" for x in s[N+3:N+5]))
