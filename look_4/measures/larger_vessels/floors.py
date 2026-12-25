"""How local percentiles of a deep picture vary over the field together: windows of 110 um, percentiles 10 30 50 70 90, over the mean of the field; spread of each map (after a Gaussian of 30 um), their correlations with the 30th, and how far the floor's variation reaches (correlation at 100, 200, 300, 400 um). python floors.py NAME=DEEP ..."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); G={}
def one(d):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>200)&(E>=8); g=d/d[f].mean(); w=f.astype(float); foot=np.hypot(*np.mgrid[-5:6,-5:6])<=5.5; M=[]
    for q in (10,30,50,70,90): a=nd.percentile_filter(g,q,footprint=foot); M.append(nd.gaussian_filter(a*w,3.)/np.maximum(nd.gaussian_filter(w,3.),.2))
    v=[a[f].std() for a in M]+[a[f].mean() for a in M]+[np.corrcoef(M[1][f],a[f])[0,1] for a in (M[2],M[3],M[4])]; F=M[1]-M[1][f].mean()
    for k in (10,20,30,40):
        c=[]
        for ax in (0,1): b=np.roll(F,k,ax); u=f&np.roll(f,k,ax); c.append(np.corrcoef(F[u],b[u])[0,1])
        v.append(np.mean(c))
    # the floor with what is left when the local density of ridges is taken out
    H=[nd.gaussian_filter(g,1.0,order=o) for o in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; from skimage.morphology import thin; on=thin(l>.09).astype(float); D=nd.gaussian_filter(on*w,5.)/np.maximum(nd.gaussian_filter(w,5.),.2); v+=[np.corrcoef(F[f],D[f])[0,1],D[f].std()/D[f].mean()]; return v
print("spread of the local 10 30 50 70 90% | their means | floor with the 50 70 90% | floor with itself at 100 200 300 400 um | floor with the density of ridges, spread of that density")
for a in sys.argv[1:]: q,p=a.split("="); v=one(get(p)); G.setdefault(q.rsplit("_",1)[0],[]).append(v); print(f"{q:18s} "+" ".join(f"{x:.3f}" for x in v[:5])+" | "+" ".join(f"{x:.2f}" for x in v[5:10])+" | "+" ".join(f"{x:.2f}" for x in v[10:13])+" | "+" ".join(f"{x:5.2f}" for x in v[13:17])+" | "+" ".join(f"{x:5.2f}" for x in v[17:]))
for q,v in G.items(): v=np.mean(v,0); print(f"mean {q:13s} "+" ".join(f"{x:.3f}" for x in v[:5])+" | "+" ".join(f"{x:.2f}" for x in v[5:10])+" | "+" ".join(f"{x:.2f}" for x in v[10:13])+" | "+" ".join(f"{x:5.2f}" for x in v[13:17])+" | "+" ".join(f"{x:5.2f}" for x in v[17:]))
