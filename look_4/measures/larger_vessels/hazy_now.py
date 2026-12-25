"""Hazy places of a deep picture (outer field, beyond 250 um from the rim): in round windows of 120 and 200 um the contrast of the fine structure (spread of what a filter of 25 to 80 um keeps, over the mean of the window) and the floor (20th percentile over the mean of the window): their percentiles over the field, the share of windows of little contrast that are not dark, and how those lie to the upper picture. python hazy_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def disc(um): k=int(um/20); v,u=np.mgrid[-k:k+1,-k:k+1]; return np.hypot(u,v)<=um/20
def row(d,up=None):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>250); w=d[f].mean(); d=d/w; o=[]
    for W in (120,200):
        k=disc(W); f2=f&(E>=W/20)&(nd.distance_transform_edt(~CORNER)>W/20); n=k.sum(); mean=nd.convolve(d,k/n); band=nd.gaussian_filter(d,.7)-nd.gaussian_filter(d,2.6); sd=np.sqrt(np.maximum(nd.convolve(band**2,k/n)-nd.convolve(band,k/n)**2,0))/np.maximum(mean,.05); lo=nd.percentile_filter(nd.gaussian_filter(d,.7),25,footprint=k)/np.maximum(mean,.05)
        o+=list(np.percentile(sd[f2],(2,5,10,25,50)))+list(np.percentile(lo[f2],(50,75,90,95,98)))+[((sd<.42)&(mean>.7)&f2).sum()/f2.sum(),((lo>.42)&f2).sum()/f2.sum()]
    return o
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("prints",list(np.mean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.mean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    for i,W in enumerate((120,200)):
        print(f"windows of {W} um: contrast, percentiles 2 5 10 25 50 | floor 50 75 90 95 98 | share of little contrast not dark, of high floor"); [print(q.ljust(10)+" ".join(f"{v:.3f}" for v in r[12*i:12*i+5])+" | "+" ".join(f"{v:.3f}" for v in r[12*i+5:12*i+10])+" | "+" ".join(f"{v:.3f}" for v in r[12*i+10:12*i+12])) for q,r in R]
