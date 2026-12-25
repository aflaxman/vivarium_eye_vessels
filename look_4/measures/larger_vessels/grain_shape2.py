"""The grain of the dark middle: likeness at 1 to 6 px along the rows, the columns and the diagonals, spread over mean, skewness, and the specks of the brightest 20 %: how many a mm2, their area, length and width (um), and how far the holes between are joined (Euler number a mm2 at 20 % and at 40 %): python grain_shape2.py NAME=PATTERN ... ; grain(d) gives the numbers of a picture"""
import sys, glob, os, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from skimage.measure import label, regionprops, euler_number
from haze_get import get, C
from stars_now import middle
def grain(d,inside=150):
    d=np.asarray(d,float); m,um=middle(d/255.); r=nd.distance_transform_edt(m)*um; k=r>inside; g=d.copy(); mu=g[k].mean(); z=np.where(k,g-mu,0.); v=(z[k]**2).mean(); w=k.astype(float); o=[]
    for dy,dx in [(0,1),(0,2),(0,3),(0,4),(0,5),(0,6),(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(1,1),(2,2),(3,3)]:
        a=z[:300-dy,:300-dx]*z[dy:,dx:]; b=w[:300-dy,:300-dx]*w[dy:,dx:]; c=0.
        if dy and dx: a2=z[dy:,:300-dx]*z[:300-dy,dx:]; b2=w[dy:,:300-dx]*w[:300-dy,dx:]; o.append((a.sum()+a2.sum())/(b.sum()+b2.sum())/v)
        else: o.append(a.sum()/b.sum()/v)
    x=g[k]; o+=[x.std()/mu,((x-mu)**3).mean()/x.std()**3]; big=nd.zoom(np.where(k,g,0.),3,order=1); K=nd.zoom(k.astype(float),3,order=0)>.5; big=nd.gaussian_filter(big,1.); area=K.sum()*(10/3.)**2*1e-6
    for q in (80,60):
        B=(big>np.percentile(big[K],q))&K
        if q==80:
            P=[p for p in regionprops(label(B,connectivity=2)) if p.area>=20]; o+=[len(P)/area,np.mean([p.area for p in P])*(10/3.)**2,np.mean([p.major_axis_length for p in P])*10/3.,np.mean([p.minor_axis_length for p in P])*10/3.]
        o.append(euler_number(B,connectivity=2)/area)
    return np.array(o)
H=["row 1","row 2","row 3","row 4","row 5","row 6","col 1","col 2","col 3","col 4","col 5","col 6","diag 1","diag 2","diag 3","sd/mean","skewness","specks a mm2","area um2","length um","width um","euler 20 %","euler 40 %"]
if __name__=="__main__":
    P=np.array([grain(get(C+f"/controls_deep/{q}.png")) for q in ("sacconi","singer","terheyden","zheng")]); V={}
    for a in sys.argv[1:]: n,p=a.split("="); V[n]=np.array([grain(get(f)) for f in sorted(glob.glob(p))])
    print(" "*13+" sacconi  singer terheyd   zheng |    mean | "+" ".join(n.rjust(8) for n in V))
    for i,h in enumerate(H): print(h.ljust(13)+" ".join(f"{x:7.3f}" if abs(x)<100 else f"{x:7.0f}" for x in P[:,i])+f" | {P[:,i].mean():7.3f} | "+" ".join(f"{v[:,i].mean():8.3f}" if abs(v[:,i].mean())<100 else f"{v[:,i].mean():8.0f}" for v in V.values()))
