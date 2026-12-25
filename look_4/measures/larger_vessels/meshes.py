"""Closed dark meshes, bright islands and straight runs of a deep (or upper) picture, without a level: the mean rise of the picture (mean of the field = 1) when dark basins of less than so many px (100 um2) that lines close in are filled, the mean fall when bright islands of less than so many px are taken away, and the mean of what stands along a straight run of so many px in some direction, each in two rings about the dark middle: python meshes.py up|deep NAME=PATTERN ..."""
import sys, glob; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import area_closing, area_opening
from haze_where import get
from haze_fit import pairs
from stars_now import yy, xx, middle, CORNER
A=(10,20,40,80,160,320); I=(6,12,25,50,100,200); L=(5,9,13,19,27); RING=((0,300),(300,1300))
def runs(q,n):
    o=np.zeros_like(q)
    for a in np.arange(16)*np.pi/16:
        r=np.arange(n)-(n-1)/2; y,x=np.round(r*np.sin(a)).astype(int),np.round(r*np.cos(a)).astype(int); k=np.zeros((n,n),bool); k[y+(n-1)//2,x+(n-1)//2]=True; o=np.maximum(o,nd.grey_opening(q,footprint=k))
    return o
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; f=(o>0)&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=8)&~CORNER; g=nd.gaussian_filter(d/d[f&(o>150)].mean(),.8); q=np.uint16(np.clip(g*400,0,6e4)); C=[area_closing(q,a,2)/400.-q/400. for a in A]; O=[q/400.-area_opening(q,a,2)/400. for a in I]; S=[runs(q,n)/400. for n in L]; out=[]
    for a,b in RING: w=f&(o>a)&(o<=b); out+=[c[w].mean()/g[w].mean() for c in C]+[c[w].mean()/g[w].mean() for c in O]+[s[w].mean()/g[w].mean() for s in S]
    return np.array(out)
if __name__=="__main__":
    k=1 if sys.argv[1]=="deep" else 0; V={"published":[row(get(p[k])) for p in pairs.values()]}
    for a in sys.argv[2:]: n,p=a.split("="); V[n]=[row(get(f)) for f in sorted(glob.glob(p))]
    H=[f"closed {a}" for a in A]+[f"islands {a}" for a in I]+[f"runs {a}" for a in L]; n=len(H); P=np.array(V["published"]); sd=np.maximum(P.std(0,ddof=1),.02*np.abs(P.mean(0)))
    for j,(a,b) in enumerate(RING):
        print(f"{a}-{b} um from the rim".ljust(24),*[x.rjust(14) for x in V])
        for i,h in enumerate(H): c=j*n+i; print("  "+h.ljust(12),f"({P[:,c].min():.3f}-{P[:,c].max():.3f})",*[f"{np.mean(v,0)[c]:7.3f} {(np.mean(v,0)[c]-P[:,c].mean())/sd[c]:+5.1f}" for v in V.values()])
