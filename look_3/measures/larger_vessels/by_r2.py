"""What changes from the rim to the corners in a deep picture: more numbers by ring than deep_more.by_r has."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); B=((0,120),(120,300),(300,500),(500,750),(750,1100))
def rings_of(d):
    m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); return [(~CORNER)&(rim>a)&(rim<=b)&(edge>=5) for a,b in B]
def row(d):
    R=rings_of(d); a=np.any(R,0); s1=nd.gaussian_filter(d,1.0); s2=nd.gaussian_filter(d,2.0); s3=nd.gaussian_filter(d,3.0); s6=nd.gaussian_filter(d,6.0); out={}
    f=s1-s2; g=s2-s6
    H=[nd.gaussian_filter(d,1.5,order=o) for o in ((2,0),(1,1),(0,2))]; ridge=np.maximum(-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2,0); blob=np.maximum(-(H[0]+H[2]+np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2,0)
    t=np.percentile(s1[a],85); bright=s1>t; far=nd.distance_transform_edt(~bright)*10; lab,n=nd.label(bright,np.ones((3,3))); sk=skeletonize(bright); L=np.bincount(lab[sk],minlength=n+1)*10.; Lm=L[lab]
    out["share bright"]=[bright[k].mean() for k in R]; out["far 90"]=[np.percentile(far[k],90) for k in R]; out["far 98"]=[np.percentile(far[k],98) for k in R]
    out["length of a bright piece (weighted)"]=[np.average(Lm[k&sk]) if (k&sk).any() else np.nan for k in R]
    out["bright pieces a mm2"]=[len(np.unique(lab[k&bright]))/(k.sum()*1e-4) for k in R]
    out["skew fine"]=[((f[k]-f[k].mean())**3).mean()/f[k].std()**3 for k in R]; out["skew mid"]=[((g[k]-g[k].mean())**3).mean()/g[k].std()**3 for k in R]
    out["sd fine"]=[f[k].std()/f[a].std() for k in R]; out["sd mid"]=[g[k].std()/g[a].std() for k in R]
    out["mean"]=[d[k].mean()/d[a].mean() for k in R]; out["99"]=[np.percentile(s1[k],99)/np.percentile(s1[a],99) for k in R]; out["50"]=[np.percentile(s1[k],50)/np.percentile(s1[a],50) for k in R]; out["20"]=[np.percentile(s1[k],20)/np.percentile(s1[a],50) for k in R]
    out["ridge"]=[ridge[k].mean()/ridge[a].mean() for k in R]; out["blob over ridge"]=[blob[k].mean()/ridge[k].mean() for k in R]
    return out
if __name__=="__main__":
    np.set_printoptions(linewidth=220,suppress=True)
    P={n:row(get(C+f"/controls_deep/{n}.png")) for n in ("sacconi","singer","terheyden","zheng","kawai") if __import__("os").path.exists(C+f"/controls_deep/{n}.png")}
    G={}
    for g in sys.argv[1:]:
        f,e=g.split(":"); G[f.split("/")[1][:9]]=[row(get(f.replace("*",x))) for x in e.split(",")]
    print("distance from the rim, um:",B)
    for q in next(iter(P.values())):
        a=np.array([r[q] for r in P.values()]); print(q); print("   prints ",np.round(a.mean(0),2),"sd",np.round(a.std(0,ddof=1),2),"  first two",np.round(a[0],2),np.round(a[1],2))
        for n,v in G.items(): b=np.array([r[q] for r in v]); print("   "+n.ljust(8),np.round(b.mean(0),2),"sd",np.round(b.std(0,ddof=1),2))
