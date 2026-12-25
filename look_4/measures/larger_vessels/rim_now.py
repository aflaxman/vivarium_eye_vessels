"""The rim of the dark middle: by distance from its outline (um; below 0 inside): mean grey over the net, mm of ridges a mm2, their height, and how they stand to the outline (0 along it, 90 towards the centre). python rim_now.py NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); B=(-200,-120,-60,-20,20,60,100,150,220,300,400,550)
def row(d):
    d=d.astype(float); m,um=middle(d/255.); s=np.where(m,-nd.distance_transform_edt(m),nd.distance_transform_edt(~m))*um; ok=~CORNER&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=5); w=d[ok&(s>400)].mean(); g=nd.gaussian_filter(d,.8)/w
    H=[nd.gaussian_filter(d,1.2,order=o) for o in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; t=.5*np.arctan2(2*H[1],H[2]-H[0]); on=thin(l>np.percentile(l[ok&(s>400)],70)); S=nd.gaussian_filter(s,3); gy,gx=np.gradient(S); out=[]
    a=np.degrees(np.arccos(np.clip(np.abs((np.cos(t)*gx+np.sin(t)*gy)/np.maximum(np.hypot(gx,gy),1e-9)),0,1)))  # line direction (cos t, sin t) against the normal: 0 = radial
    for lo,hi in zip(B[:-1],B[1:]):
        k=ok&(s>lo)&(s<=hi); r=k&on; out+=[d[k].mean()/w,r.sum()*.01/(k.sum()*1e-4)*1.1,g[r].mean() if r.sum()>5 else np.nan,90-a[r].mean() if r.sum()>5 else np.nan]
    # outline: how rough, um: sd of the radius about a smooth ellipse-like curve (harmonics 0 to 2), and its longest free stretch
    y,x=np.nonzero(m^nd.binary_erosion(m)); cy,cx=y.mean(),x.mean(); th=np.arctan2(y-cy,x-cx); r=np.hypot(y-cy,x-cx)*um; o=np.argsort(th); th,r=th[o],r[o]; q=np.linspace(-np.pi,np.pi,181)[:-1]; R=np.interp(q,np.r_[th-2*np.pi,th,th+2*np.pi],np.r_[r,r,r]); F=np.fft.rfft(R)/180; out+=[2*abs(F[2])/R.mean(),np.sqrt(2*(np.abs(F[3:8])**2).sum()),np.sqrt(2*(np.abs(F[8:30])**2).sum())]
    return out
if __name__=="__main__":
    names=[f"{a}..{b}" for a,b in zip(B[:-1],B[1:])]; n=len(names)
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("mean",list(np.mean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p=a.split(":"); R.append((q,list(np.nanmean([row(get(p.replace("*",e))) for e in ("2001","2005","6001")],0))))
    for j,t in enumerate(("mean grey","mm of ridges a mm2","height of the ridges","angle: 0 along the rim, 90 towards the centre (45 = none)")):
        print(t); print(" "*10+" ".join(v.rjust(8) for v in names)); [print("  "+q.ljust(10)+" ".join(f"{r[4*i+j]:8.2f}" for i in range(n))) for q,r in R]
    print("outline: share of the oval, waves of 3 to 7 a round (um), of 8 to 29 (um)"); [print("  "+q.ljust(10)+" ".join(f"{v:6.2f}" for v in r[4*n:])) for q,r in R]
