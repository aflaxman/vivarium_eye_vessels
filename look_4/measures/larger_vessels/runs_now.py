"""Spread of the brightness between the runs of the ridges and within them, by the length of the run (outer field, over 400 um from the rim): python runs_now.py NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def row(d,lo=400,level=70):
    d=d.astype(float); m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(rim>lo)&(edge>=6); g=nd.gaussian_filter(d,.8); w=d[f].mean(); g=g/w
    H=[nd.gaussian_filter(d,1.0,order=o) for o in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; on=thin(l>np.percentile(l[f],level)); n=nd.convolve(on.astype(int),np.ones((3,3)),mode="constant")*on; seg=on&(n<=3); lab,c=nd.label(seg,np.ones((3,3))); ids=np.arange(1,c+1); L=nd.sum(seg,lab,ids)*10; M=nd.mean(g,lab,ids); S=nd.standard_deviation(g,lab,ids); I=nd.mean(f,lab,ids)>.5; L,M,S=L[I],M[I],S[I]; out=[]
    for a,b in ((30,60),(60,100),(100,160),(160,600)):
        k=(L>=a)&(L<b); out+=[k.sum()/(f.sum()*1e-4),M[k].mean(),M[k].std(),S[k].mean()]
    # neighbours: for each run of 60 um or more, its mean over that of the ridges 30 to 60 um beside it
    near=nd.gaussian_filter(np.where(on,g,0),3)/np.maximum(nd.gaussian_filter(on.astype(float),3),1e-3); r=nd.mean(g/near,lab,ids)[I]; k=L>=60; out+=[r[k].std(),np.corrcoef(L[L>=30],M[L>=30])[0,1]]
    return out
if __name__=="__main__":
    print(" "*12+"runs of 30-60 um: a mm2, mean, sd between, sd within | 60-100 | 100-160 | 160+ | beside its neighbours sd, length and brightness")
    s=lambda r: " | ".join(f"{r[j]:4.0f} "+" ".join(f"{v:5.2f}" for v in r[j+1:j+4]) for j in (0,4,8,12))+" | "+" ".join(f"{v:5.3f}" for v in r[16:])
    for n in ("sacconi","singer","terheyden","zheng"): print(n.ljust(12)+s(row(get(C+f"/controls_deep/{n}.png"))))
    for a in sys.argv[1:]: n,p=a.split(":"); print(n.ljust(12)+s(np.array([row(get(p.replace("*",e))) for e in ("2001","2005","6001")]).mean(0)))
