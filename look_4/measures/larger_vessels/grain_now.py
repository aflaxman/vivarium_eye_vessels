"""Grain and size of the dark middle, by distance inward from its rim, over the mean of the net: python grain_now.py NAME:FOLDER/PATTERN_*_deep.png ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def row(d):
    m,um=middle(d/255.); inside=nd.distance_transform_edt(m)*um; out=(~CORNER)&(nd.distance_transform_edt(~m)*um>400); w=d[out].mean(); r=[2*np.sqrt(m.sum()*1e-4/np.pi)]
    # width and height of the middle
    ys,xs=np.nonzero(m); r+=[(xs.max()-xs.min())*.01,(ys.max()-ys.min())*.01]
    for a,b in ((0,80),(80,200),(200,900)):
        k=m&(inside>a)&(inside<=b); v=d[k]/w; r+=[v.mean(),v.std(),np.percentile(v,95)]
    return r
if __name__=="__main__":
    print(" "*12+"  mm across  wide  high | 0-80 um: mean sd p95 | 80-200 | 200+")
    f=lambda r: " ".join(f"{v:5.2f}" for v in r[:3])+" | "+" | ".join(" ".join(f"{v:5.2f}" for v in r[i:i+3]) for i in (3,6,9))
    for n in ("sacconi","singer","terheyden","zheng"): print(n.ljust(12),f(row(get(C+f"/controls_deep/{n}.png"))))
    for a in sys.argv[1:]: n,p=a.split(":"); print(n.ljust(12),f(np.array([row(get(p.replace("*",e))) for e in ("2001","2005","6001")]).mean(0)))
