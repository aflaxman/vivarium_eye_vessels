"""The runs of the ridges by where they lie from the rim of the dark middle: how many a mm2 by length, their brightness over the mean of the outer field, and how they lie to the rim. python rim_runs.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); Z=((-150,-80),(-80,0),(0,60),(60,150),(150,300),(300,500),(500,900))
def row(d,level=70):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; i=nd.distance_transform_edt(m)*um; r=np.where(m,-i,o); edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>400)&(edge>=6); w=d[f].mean(); g=nd.gaussian_filter(d,.8)/w; sg=nd.gaussian_filter(r,4.); gy,gx=np.gradient(sg); rad=np.arctan2(gy,gx)
    H=[nd.gaussian_filter(d,1.0,order=q) for q in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; on=thin(l>np.percentile(l[f],level)); n=nd.convolve(on.astype(int),np.ones((3,3)),mode="constant")*on; seg=on&(n<=3); lab,c=nd.label(seg,np.ones((3,3))); ids=np.arange(1,c+1)
    L=nd.sum(seg,lab,ids)*10; M=nd.mean(g,lab,ids); R=nd.mean(r,lab,ids); ok=nd.mean((~CORNER)&(edge>=6),lab,ids)>.5; Y,X=nd.mean(yy,lab,ids),nd.mean(xx,lab,ids); a=nd.mean((yy-Y[np.maximum(lab,1)-1])**2,lab,ids); b=nd.mean((yy-Y[np.maximum(lab,1)-1])*(xx-X[np.maximum(lab,1)-1]),lab,ids); e=nd.mean((xx-X[np.maximum(lab,1)-1])**2,lab,ids); t=.5*np.arctan2(2*b,e-a); C2=-np.cos(2*(t-nd.mean(rad,lab,ids))); out=[]
    for lo,hi in Z:
        k=ok&(R>lo)&(R<=hi); A=((~CORNER)&(edge>=6)&(r>lo)&(r<=hi)).sum()*1e-4
        out+=[(L[k]*1e-3).sum()/A,(k&(L>=30)&(L<100)).sum()/A,(k&(L>=100)).sum()/A,(np.average(M[k],weights=L[k]) if k.sum() else np.nan),np.percentile(M[k&(L>=30)],90) if (k&(L>=30)).sum()>5 else np.nan,np.average(C2[k&(L>=50)],weights=L[k&(L>=50)]) if (k&(L>=50)).sum()>3 else np.nan]
    return out
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("mean",list(np.nanmean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); v=[row(get(p.replace("*",x))) for x in e.split(",")]; R.append((q,list(np.nanmean(v,0)))); R.append(("  sd",list(np.nanstd(v,0))))
    for j,t in enumerate(("length of ridges, mm a mm2","runs of 30-100 um a mm2","runs of 100 um and more","brightness","brightest tenth","along the rim (1) or across (-1)")):
        print(t); print(" "*12+" ".join(f"{a}..{b}".rjust(9) for a,b in Z)); [print("  "+q.ljust(10)+" ".join(f"{r[6*i+j]:9.2f}" for i in range(len(Z)))) for q,r in R]
