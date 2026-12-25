"""The grain of the dark middle by distance inside its rim (um): share of black pixels, its median and 75th, 90th percentile over the mean of the net. python ring_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); B=(0,40,80,120,170,230,300,420,900)
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); ins=nd.distance_transform_edt(m)*um; w=d[(~m)&(nd.distance_transform_edt(~m)*um>400)&~CORNER].mean(); s=nd.uniform_filter(d,3); out=[]
    for a,b in zip(B[:-1],B[1:]):
        k=m&(ins>a)&(ins<=b); out+=[(d[k]<=1).mean(),np.percentile(s[k],25)/w,np.percentile(s[k],50)/w,np.percentile(s[k],75)/w,d[k].std()/w] if k.sum()>150 else [np.nan]*5
    return out
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("mean",list(np.nanmean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.nanmean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    n=len(B)-1; h=" ".join(f"{a}-{b}".rjust(8) for a,b in zip(B[:-1],B[1:]))
    for j,t in enumerate(("share of black","25 % of the mean of 3 x 3","50 %","75 %","spread")):
        print(t.ljust(12)+h); [print("  "+q.ljust(10)+" ".join(f"{r[5*i+j]:8.3f}" for i in range(n))) for q,r in R]
