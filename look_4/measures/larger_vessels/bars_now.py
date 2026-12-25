"""Hard bright bars by direction in a deep picture: straight stretches of 60, 80 and 120 um along which the smoothed brightness stays above 2.2 times the mean of the field (its 10th percentile), a mm2 (each counted once), along the rows, along the columns and on the two diagonals. python bars_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); LS=(60,80,120)
def row(d,at=2.2):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>150)&(E>=8); w=d[f&(r>300)].mean(); g=nd.gaussian_filter(d,.6)/w; A=f.sum()*1e-4; out=[]
    for L in LS:
        n=int(L/10)+1
        for ang in (0,90,45,135):
            best=None
            for da in (-15,-7.5,0,7.5,15):
                t=np.radians(ang+da); s=(np.arange(n)-(n-1)/2); V=np.stack([nd.shift(g,(-q*np.sin(t),-q*np.cos(t)),order=1,mode="constant") for q in s]); p=np.percentile(V,10,axis=0); best=p if best is None else np.maximum(best,p)
            on=(best>at)&f; lab,c=nd.label(nd.binary_dilation(on,iterations=1)); out.append(c/A)
    return out
if __name__=="__main__":
    import os
    if os.environ.get("UP"): U={"sacconi":C+"/look10_reader_kit/real/real_1.png","singer":C+"/look10_reader_kit/real/real_2.png","terheyden":C+"/controls_19/terheyden.png","zheng":C+"/controls_19/zheng.png","kawai":"/dev/shm/look2/t79/kawai_300.png"}; R=[(q,row(get(f))) for q,f in U.items()]
    else: R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]
    R+=[("prints",list(np.mean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.mean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    print("bars a mm2 of        "+" | ".join(f"{L} um: rows cols diag diag" for L in LS)); [print(q.ljust(12)+" | ".join(" ".join(f"{v:6.2f}" for v in r[4*i:4*i+4]) for i in range(3))) for q,r in R]
