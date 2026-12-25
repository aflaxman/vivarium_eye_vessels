"""The brightness about the strongest gathering places, from the centre outwards: the brightest pixel within 20 um, the mean of the disc of 15 um, the mean of the ring maxima (the crest of the lines) at 30 to 150 um, all over the crest level of the lines of the whole tissue (the median of the ridge pixels), and the share of places whose centre is brighter than every line within 150 um: python hub_core.py NAME=PATTERN ..."""
import sys, glob, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_where import get, maps
from haze_fit import pairs
from stars_now import tensor, score, yy, xx, CORNER, middle
from bed_knows import ridges
src=open("/dev/shm/look2/blobs.py").read(); exec(src[src.index("def tops"):src.index("def row")])
from scipy.ndimage import map_coordinates as mc
def row(s,d,n=8):
    f,r,cm,c,m,fl,_=maps(s,d); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=f&(E>=18); g=np.asarray(d,float); q=g/g[f].mean(); l,t=tensor(q); st=score(l,t,20,160); a,b=tops(np.where(f,st,-9),f,n,60); R,_,_=ridges(q); g1=nd.gaussian_filter(q,.6); crest=np.median(g1[R&f]); hi=np.percentile(g1[R&f],95); out=[]
    for y,x in zip(a,b):
        d2=np.hypot(yy-y,xx-x); core=g1[d2<=2.].max(); disc=g1[d2<=1.5].mean(); ring=[]
        for u in (3,5,8,11,15):
            th=np.linspace(0,2*np.pi,72,endpoint=False); v=mc(g1,[y+u*np.sin(th),x+u*np.cos(th)],order=1); pk=v[(v>np.roll(v,1))&(v>=np.roll(v,-1))&(v>crest*.6)]; ring.append(pk.mean() if len(pk) else np.nan)
        near=g1[(d2>3)&(d2<=15)]; out.append([core/crest,disc/crest,*(np.array(ring)/crest),core/np.percentile(near,99),core/hi])
    return np.nanmean(out,0)
if __name__=="__main__":
    print(" "*16+"core  disc | crest of the lines at 30 50 80 110 150 um | core over the brightest 1 % within 150 um, over the 95th percentile of lines")
    s=lambda v:" ".join(f"{x:5.2f}" for x in v[:2])+" | "+" ".join(f"{x:5.2f}" for x in v[2:7])+" | "+" ".join(f"{x:5.2f}" for x in v[7:])
    P=np.array([row(get(p[0]),get(p[1])) for p in pairs.values()]); [print(k.ljust(14),s(v)) for k,v in zip(pairs,P)]; print("published".ljust(14),s(P.mean(0)),"\n"+"  sd".ljust(14),s(P.std(0,ddof=1)))
    for a in sys.argv[1:]:
        n,p=a.split("="); V=np.array([row(get(f.replace("_deep","")),get(f)) for f in sorted(glob.glob(p))]); print(n.ljust(14),s(V.mean(0)),"\n"+"  sd".ljust(14),s(V.std(0,ddof=1)))
