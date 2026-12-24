"""Where bright loops close in deep pictures: holes of the picture above a level, by their size and the distance to the nearest gathering place and to the rim."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from whorls import whorls
yy,xx=np.mgrid[:300,:300]; ok=~((yy<45)&(xx<45))
def row(p):
    d=get(p); m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; q=nd.gaussian_filter(d,1.0); q=q/np.percentile(q[ok&(rim>0)],99.5); S=whorls(np.asarray(d,np.uint8))[1]; top=(nd.maximum_filter(S,size=25)==S)&(S>.30); hub=nd.distance_transform_edt(~top)*10; out=[]
    for t in (.25,.35,.45):
        lab,n=nd.label(~(q>t)); size=nd.sum(np.ones_like(q),lab,np.arange(1,n+1))*1e-4; idx=np.arange(1,n+1)[(size<0.03)&(size>0.0004)]; c=np.array(nd.center_of_mass(np.ones_like(q),lab,idx)).reshape(-1,2).astype(int); 
        if not len(c): out+=[0,np.nan,np.nan,np.nan]; continue
        k=ok[c[:,0],c[:,1]]&(rim[c[:,0],c[:,1]]>0); c=c[k]; a=size[idx-1][k]; area=(ok&(rim>0)).sum()*1e-4
        out+=[len(c)/area, float(np.median(a)*1e6) if len(a) else np.nan, float((hub[c[:,0],c[:,1]]<120).mean()) if len(c) else np.nan, float((rim[c[:,0],c[:,1]]<200).mean()) if len(c) else np.nan]
    share=float((hub[ok&(rim>0)]<120).mean()); near=float((rim[ok&(rim>0)]<200).mean()); return out+[share,near]
print("above .25, .35, .45 of the brightest: holes a mm2, median um2, share within 120 um of a gathering place, share within 200 um of the rim | those shares of the ground")
for n in ("sacconi","singer","terheyden","zheng"): print(n.ljust(10),np.round(row(C+f"/controls_deep/{n}.png"),2))
for g in sys.argv[1:]:
    f,e=g.split(":"); print(g[:30].ljust(10),np.round(np.nanmean([row(f.replace("*",x)) for x in e.split(",")],0),2))
