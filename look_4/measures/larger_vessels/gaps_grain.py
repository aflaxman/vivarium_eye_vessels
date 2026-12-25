"""What lies in the gaps between the lines of a deep picture: over tissue 200 um and more outside the rim, at places 20 um and more from every strong ridge: their share of the area, mean grey, spread, 90th percentile, the fine structure (1 to 3 px) and its skewness, all over the mean of the tissue; and the same of the dark middle: python gaps_grain.py NAME=PATTERN ..."""
import sys, glob, os, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from haze_get import get, C
from stars_now import tensor, yy, xx, middle, CORNER
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; r=nd.distance_transform_edt(m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(o>200)&(E>=6)&~CORNER; g=d/d[f].mean(); out=[]
    l,t=tensor(g); s=nd.gaussian_filter(g,.8); vx,vy=-np.sin(t),np.cos(t); up=nd.map_coordinates(s,[yy+vy,xx+vx],order=1); dn=nd.map_coordinates(s,[yy-vy,xx-vx],order=1); R=(s>=up)&(s>dn); lev=np.median(s[R&f])
    fine=nd.gaussian_filter(g,.45)-nd.gaussian_filter(g,1.6)
    for q in (.6,1.0):   # ridges of at least so much of the median ridge count as lines
        far=nd.distance_transform_edt(~(R&(s>q*lev)))*10>=20; k=f&far; v=g[k]; w=fine[k]; out+=[k.sum()/f.sum(),v.mean(),v.std(),np.percentile(v,90),w.std()]
    k=(r>150); v=g[k]; w=fine[k]; out+=[v.mean(),v.std(),np.percentile(v,90),w.std()]
    # weak ridges: share of the ridge length that is weaker than .5 and .35 of the median, and where they lie
    h=s[R&f]/lev; out+=[(h<.6).mean(),(h<.4).mean(),(h>1.6).mean(),(h>2.2).mean(),(R&f).sum()/(f.sum()*1e-4)/100]
    return np.array(out)
def of(p): return row(get(p))
H=["gap area .6","mean","sd","90 %","fine","gap area 1","mean","sd","90 %","fine","middle mean","sd","90 %","fine","ridges <.6","<.4",">1.6",">2.2","ridges"]
if __name__=="__main__":
    with Pool(int(os.environ.get("WORKERS","1"))) as pool:
        P=np.array(pool.map(of,[C+f"/controls_deep/{q}.png" for q in ("sacconi","singer","terheyden","zheng")])); V={}
        for a in sys.argv[1:]: n,p=a.split("="); V[n]=np.array(pool.map(of,sorted(glob.glob(p))))
    m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.02*np.abs(P.mean(0))); print(" "*12+"published (least-most)       "+" ".join(n.rjust(13) for n in V))
    for i,h in enumerate(H): print(h.ljust(12)+f"{m[i]:7.3f} ({P[:,i].min():.3f}-{P[:,i].max():.3f}) "+" ".join(f"{v[:,i].mean():8.3f} {(v[:,i].mean()-m[i])/sd[i]:+4.1f}" for v in V.values()))
