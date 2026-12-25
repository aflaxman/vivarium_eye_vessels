"""How the outer field of a deep picture changes from place to place: windows of a Gaussian of 60, 100 and 160 um. Of the local mean, of the local spread over the local mean, of the share of black, of the share of fine detail: the spread between places over the mean; and how they go together. python patch_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def local(v,k,s):
    w=nd.gaussian_filter(k.astype(float),s,mode="constant"); return nd.gaussian_filter(np.where(k,v,0.),s,mode="constant")/np.maximum(w,1e-9), w
def row(d,lo=350):
    d=np.asarray(d,float); m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; k=(~CORNER)&(rim>lo); w=d[k].mean(); d=d/w; out=[]
    fine=d-nd.gaussian_filter(d,1.0); mid=nd.gaussian_filter(d,1.0)-nd.gaussian_filter(d,3.0)
    for um_ in (60,100,160):
        s=um_/10.; a,wt=local(d,k,s); b,_=local(d*d,k,s); sd=np.sqrt(np.maximum(b-a*a,0)); bl,_=local((d*w<=1).astype(float),k,s); fi,_=local(fine**2,k,s); mi,_=local(mid**2,k,s); fs=np.sqrt(fi/np.maximum(mi,1e-9)); ok=k&(wt>.6)
        A,S,B,F=a[ok],(sd/a)[ok],bl[ok],fs[ok]
        out+=[A.std()/A.mean(),S.std()/S.mean(),B.mean(),B.std(),F.mean(),F.std()/F.mean(),np.corrcoef(A,S)[0,1],np.corrcoef(A,F)[0,1],np.percentile(A,5),np.percentile(A,95)]
    return out
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("mean",list(np.nanmean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); v=[row(get(p.replace("*",x))) for x in e.split(",")]; R.append((q,list(np.nanmean(v,0)))); R.append(("  sd",list(np.nanstd(v,0))))
    print(" "*12+"  ".join(t.rjust(7) for t in ("mean cv","sprd cv","black","blk sd","fine","fine cv","r a,s","r a,f","p5","p95")))
    for j,t in enumerate((60,100,160)):
        print(f"window {t} um"); [print("  "+q.ljust(10)+"  ".join(f"{v:7.3f}" for v in r[j*10:j*10+10])) for q,r in R]
