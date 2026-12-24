"""Are there a few thick bright vessels among many thin dim ones? Upper tails of the ridge measure by scale, and how long the strongest ridges run."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
from haze_get import get, C
from grain_mid import middle
np.set_printoptions(linewidth=230,suppress=True)
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<48)&(xx<48); edge=np.minimum.reduce([yy,xx,299-yy,299-xx])
def ridge(d,s):
    H=[nd.gaussian_filter(d,s,order=o) for o in ((2,0),(1,1),(0,2))]; return np.maximum(-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2,0)*s*s
def row(p):
    d=get(p).astype(float); m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; a=(rim>30)&~CORNER&(edge>=6); d=d/d[a].mean(); o={}
    # each pixel's ridge only at the crest: compare crests, not areas
    for s in (1.0,1.5,2.0,2.8):
        r=ridge(d,s); crest=skeletonize(r>np.percentile(r[a],70))&a; v=r[crest]; o[f"crest sigma {s}: 50 80 90 95 98 99.5 over mean"]=[np.percentile(v,q)/v.mean() for q in (50,80,90,95,98,99.5)]+[v.std()/v.mean()]
    # hysteresis: strong ridges at sigma 1.8 and their lengths
    r=ridge(d,1.8); n=r[a].std(); 
    for k in (4.0,5.0):
        t=r[a].mean()*k; lab,c=nd.label(r>t*.55,np.ones((3,3))); keep=np.unique(lab[(r>t)&a]); keep=keep[keep>0]; g=np.isin(lab,keep)&a; sk=skeletonize(g); L=np.bincount(lab[sk],minlength=c+1)[keep]*10.; o[f"strong ridges x{k}: mm a mm2, longest um, weighted length"]=[L.sum()/1000/(a.sum()*1e-4),L.max() if len(L) else 0,(L**2).sum()/max(L.sum(),1)]
    return o
P={n:row(C+f"/controls_deep/{n}.png") for n in ("sacconi","singer","terheyden","zheng")}; G={}
for g in sys.argv[1:]: f,e=g.split(":"); G[f.split("/")[1][:9]]=[row(f.replace("*",x)) for x in e.split(",")]
for q in P["sacconi"]:
    print(q); [print("   ",n.ljust(10),np.round(r[q],2)) for n,r in P.items()]
    for n,v in G.items(): b=np.array([r[q] for r in v]); print("    "+n.ljust(10),np.round(b.mean(0),2),"sd",np.round(b.std(0,ddof=1),2))
