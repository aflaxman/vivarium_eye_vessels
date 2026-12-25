"""How far the brightest lines of a deep picture run along the rim of its dark middle, by distance outside the rim: the mean of cos 2(angle to the rim's tangent), 1 along it, -1 across it, weighted by the strength of the line; at two widths. python along_rim.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); B=(0,60,120,200,300,450,600,800,1100)
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; i=nd.distance_transform_edt(m)*um; sg=nd.gaussian_filter(np.where(m,-i,o),4.0); gy,gx=np.gradient(sg); rad=np.arctan2(gy,gx); out=[]
    for s in (1.2,2.4):
        H=[nd.gaussian_filter(d,s,order=q) for q in ((2,0),(1,1),(0,2))]; r=np.sqrt((H[0]-H[2])**2+4*H[1]**2); l1=np.maximum(-(H[0]+H[2]-r)/2,0); across=.5*np.arctan2(2*H[1],H[2]-H[0])+np.pi/2  # angle of the direction of greatest bending
        ny,nx=np.sin(across),np.cos(across); bend=H[0]*ny**2+2*H[1]*ny*nx+H[2]*nx**2; other=H[0]*nx**2-2*H[1]*ny*nx+H[2]*ny**2; across=np.where(bend<=other,across,across+np.pi/2)
        t=np.percentile(l1[(o>0)&~CORNER],80); w=np.where(l1>t,l1,0); c=np.cos(2*(across-rad))
        for a,b in zip(B[:-1],B[1:]):
            k=(o>a)&(o<=b)&~CORNER&(E>5); out.append((w[k]*c[k]).sum()/w[k].sum())
    k=(o>300)&~CORNER&(E>5); H=[nd.gaussian_filter(d,1.2,order=q) for q in ((2,0),(0,2))]; out.append((H[0][k]**2).mean()/((H[0][k]**2).mean()+(H[1][k]**2).mean())); return out
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("mean",list(np.nanmean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); v=[row(get(p.replace("*",x))) for x in e.split(",")]; R.append((q,list(np.nanmean(v,0)))); R.append(("  sd",list(np.nanstd(v,0))))
    n=len(B)-1; h=" ".join(f"{a}-{b}".rjust(8) for a,b in zip(B[:-1],B[1:]))
    for j,t in enumerate(("fine","wider")):
        print(t.ljust(12)+h); [print("  "+q.ljust(10)+" ".join(f"{v:8.3f}" for v in r[j*n:j*n+n])) for q,r in R]
    print("share of the bending that is up-down (.5 = no direction of the scan): "+"  ".join(f"{q} {r[-1]:.3f}" for q,r in R))
