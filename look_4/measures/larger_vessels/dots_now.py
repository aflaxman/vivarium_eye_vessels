"""Local maxima of the outer field by their height over the mean, a mm2; and how grey the ground is away from the ridges: python dots_now.py NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); E=(0.1,.35,.6,.9,1.3,1.8,2.5,3.5,20)
def row(d,lo=400):
    d=d.astype(float); m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(rim>lo)&(edge>=4); w=d[f].mean(); g=nd.gaussian_filter(d,.6)/w
    top=(g==nd.maximum_filter(g,3))&f; h=g[top]; low=(g==nd.minimum_filter(g,3))&f; n=np.histogram(h,E)[0]/(f.sum()*1e-4)
    q=np.percentile(g[f],[5,15,25,35,50,65,80,90,97]); far=nd.distance_transform_edt(g<1.0)*10
    # empty places: circles without anything above 0.6 of the mean
    dark=nd.distance_transform_edt(g<.6)*10; pk=(dark==nd.maximum_filter(dark,5))&f
    return [*n,n.sum(),*q,*[(dark[pk]>r).sum()/(f.sum()*1e-4) for r in (20,30,40)]]
if __name__=="__main__":
    print("maxima a mm2 by height over the mean:"); print(" "*10+" ".join(f"{a:.2g}-{b:.2g}".rjust(8) for a,b in zip(E[:-1],E[1:]))+"    all | 5 15 25 35 50 65 80 90 97 % | empty circles over 20 30 40 um a mm2")
    s=lambda r: " ".join(f"{v:8.0f}" for v in r[:9])+" | "+" ".join(f"{v:4.2f}" for v in r[9:18])+" | "+" ".join(f"{v:4.0f}" for v in r[18:])
    R=[(n,row(get(C+f"/controls_deep/{n}.png"))) for n in ("sacconi","singer","terheyden","zheng")]
    for n,r in R: print(n.ljust(10)+s(r))
    print("mean".ljust(10)+s(np.mean([r for _,r in R],0)))
    for a in sys.argv[1:]: n,p=a.split(":"); print(n.ljust(10)+s(np.mean([row(get(p.replace("*",e))) for e in ("2001","2005","6001")],0)))
