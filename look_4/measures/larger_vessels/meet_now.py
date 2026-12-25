"""How bright the ridges are where they meet against elsewhere: python meet_now.py NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def row(d,lo=400):
    d=d.astype(float); m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(rim>lo)&(edge>=11); g=nd.gaussian_filter(d,.8); w=d[f].mean()
    H=[nd.gaussian_filter(d,1.0,order=o) for o in ((2,0),(1,1),(0,2))]; r=np.sqrt((H[0]-H[2])**2+4*H[1]**2); l=-(H[0]+H[2]-r)/2; on=thin(l>np.percentile(l[f],70)); n=nd.convolve(on.astype(int),np.ones((3,3)),mode="constant")*on; meet=on&(n>3); away=nd.distance_transform_edt(~meet)*10; ends=on&(n==2); e=nd.distance_transform_edt(~ends)*10
    k=on&f; out=[g[k&(away<=a1)&(away>a0)].mean()/w for a0,a1 in ((-1,5),(5,15),(15,30),(30,60),(60,500))]; out+=[g[k&(e<=a1)&(e>a0)].mean()/w for a0,a1 in ((-1,5),(5,15),(15,30),(30,60),(60,500))]
    lab,c=nd.label(meet&f,np.ones((3,3))); lab2,c2=nd.label(ends&f,np.ones((3,3))); out+=[c/(f.sum()*1e-4),c2/(f.sum()*1e-4)]
    return out
if __name__=="__main__":
    print(" "*12+"brightness by distance from a meeting 0 10 20 45 60+ | from an end | meetings and ends a mm2")
    s=lambda r: " ".join(f"{v:5.2f}" for v in r[:5])+" | "+" ".join(f"{v:5.2f}" for v in r[5:10])+" | "+" ".join(f"{v:5.0f}" for v in r[10:])
    for n in ("sacconi","singer","terheyden","zheng"): print(n.ljust(12)+s(row(get(C+f"/controls_deep/{n}.png"))))
    for a in sys.argv[1:]: n,p=a.split(":"); print(n.ljust(12)+s(np.array([row(get(p.replace("*",e))) for e in ("2001","2005","6001")]).mean(0)))
