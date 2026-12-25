"""The grain inside the dark middle of deep pictures (60 um and more inside its rim) and the bed about it. Greys over the mean of the outer field: percentiles; spread; how the grain hangs together (correlation at 10, 20, 30 um along rows and columns); its power by wavelength over its variance; how pointed it is (kurtosis of the band 20 to 40 and 40 to 80 um); peaks a mm2 above 0.25 and 0.5 of the mean and how round they are (length of the connected patch over 0.2). And by distance from the rim: mm of ridge a mm2 and brightness. python middle_grain.py NAME:PATTERN:EYES ..."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from skimage.measure import regionprops, label
from haze_get import get, C
from grain_mid import middle
from greys2 import at_the_tissue
REF=np.clip(np.rint(get(C+"/controls_deep/terheyden.png")),0,255).astype(np.uint8)
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def row(d):
    d=at_the_tissue(np.clip(np.rint(np.asarray(d,float)),0,255).astype(np.uint8),REF).astype(float); m,um=middle(d/255.); r=np.where(m,-nd.distance_transform_edt(m)*um,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>300)&(E>=8); mean=d[f].mean(); g=d/mean; i=(r<-60)&(~CORNER); v=g[i]; out=[float(np.percentile(v,q)) for q in (25,50,75,90,95,99)]+[float(v.std())]; z=np.where(i,g-v.mean(),0.); W=i.astype(float)
    for k in (1,2,3):
        for ax in (1,0): a=np.roll(z,k,ax); w=W*np.roll(W,k,ax); out.append(float((z*a*w).sum()/w.sum()/v.var()))
    B=[nd.gaussian_filter(z,a)-nd.gaussian_filter(z,b) for a,b in ((.6,1.2),(1.2,2.4))]; out+=[float(b[i].var()/v.var()) for b in B]+[float(((b[i]-b[i].mean())**4).mean()/b[i].var()**2) for b in B]
    s=nd.gaussian_filter(g,.5); pk=(s==nd.maximum_filter(s,3))&i; A=i.sum()*1e-4; out+=[float((pk&(s>t)).sum()/A) for t in (.15,.3,.5)]
    L=label((s>.2)&i,connectivity=2); P=[(q.area,q.axis_major_length*10) for q in regionprops(L) if q.area>=2]; out+=[float(np.mean([p[1] for p in P])) if P else 0.,float(np.percentile([p[1] for p in P],90)) if P else 0.]
    for th in (.1,.2,.4):
        L2=label((s>th)&i,connectivity=2); Q=[q for q in regionprops(L2) if q.area>=3]; n=max(len(Q),1); out+=[len(Q)/A,float(np.mean([q.axis_minor_length/max(q.axis_major_length,1e-6) for q in Q])) if Q else 0.,float(sum(q.axis_major_length<4 for q in Q)/n)]
    out+=[float((g[i]>t).mean()) for t in (.02,.1,.3)]
    H=[nd.gaussian_filter(g,1.0,order=q) for q in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; on=thin(l>.09); prof=[]
    for a,b in ((-150,-60),(-60,0),(0,60),(60,120),(120,200),(200,300),(300,450),(450,700),(700,2000)): k=(r>=a)&(r<b)&(~CORNER)&(E>=8); prof+=[float((on&k).sum()*.01*1.12/(k.sum()*1e-4)),float(g[k].mean())]
    return out,prof
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R.append(("prints",tuple(np.mean([x[1][k] for x in R],0) for k in (0,1))))
    for a in sys.argv[1:]: q,p,e=a.split(":"); v=[row(get(p.replace("*",x))) for x in e.split(",")]; R.append((q,tuple(np.mean([x[k] for x in v],0) for k in (0,1))))
    print("greys 25 50 75 90 95 99, spread | hangs together at 10 20 30 um (rows cols) | power 20-40, 40-80; pointed | peaks a mm2 > .15 .3 .5 | length of patches um, 90%")
    for q,(v,p) in R: print(f"{q:10s} "+" ".join(f"{x:.2f}" for x in v[:7])+" | "+" ".join(f"{x:5.2f}" for x in v[7:13])+" | "+" ".join(f"{x:.2f}" for x in v[13:17])+" | "+" ".join(f"{x:4.0f}" for x in v[17:20])+" | "+" ".join(f"{x:4.0f}" for x in v[20:22])+"\n            patches above .1 .2 .4: a mm2, round, short: "+" | ".join(f"{v[22+3*k]:4.0f} {v[23+3*k]:.2f} {v[24+3*k]:.2f}" for k in range(3))+" | area above .02 .1 .3: "+" ".join(f"{x:.2f}" for x in v[31:]))
    print("by distance from the rim (um): ridge mm a mm2 / brightness:  -150  -60  0  60  120  200  300  450  700")
    for q,(v,p) in R: print(f"{q:10s} "+" ".join(f"{p[2*k]:5.1f}/{p[2*k+1]:.2f}" for k in range(9)))
