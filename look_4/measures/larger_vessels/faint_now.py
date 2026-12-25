"""How bright the lines of a deep picture are by where they lie from the rim of the dark middle: mm of ridge a mm2 in classes of brightness (over the mean of the outer field), all ridges above the 40th percentile of the outer field. python faint_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); Z=((-200,-120),(-120,-50),(-50,0),(0,50),(50,120),(120,250),(300,900)); K=(.2,.45,.8,1.3,2.0,9.)
def row(d,level=40):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-nd.distance_transform_edt(m)*um,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>400)&(E>=6); w=d[f].mean(); g=nd.gaussian_filter(d,.8)/w
    H=[nd.gaussian_filter(d,1.0,order=q) for q in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; on=thin(l>np.percentile(l[f],level)); lab,c=nd.label(on,np.ones((3,3))); L=nd.sum(on,lab,np.arange(c+1)); on&=L[lab]>=3; out=[]
    for a,b in Z:
        k=(~CORNER)&(E>=6)&(r>a)&(r<=b); A=k.sum()*1e-4; out+=[(on&k&(g>p)&(g<=q)).sum()*.01/A for p,q in zip(K[:-1],K[1:])]
    return out
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("mean",list(np.mean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.mean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    n=len(K)-1
    print(" "*12+" | ".join(f"{a}..{b}".center(6*n-1) for a,b in Z)); print(" "*12+" | ".join(" ".join(f"{v:5.2f}" for v in K[:-1]) for _ in Z)+"   (from)")
    for q,r in R: print(q.ljust(12)+" | ".join(" ".join(f"{v:5.2f}" for v in r[n*i:n*i+n]) for i in range(len(Z))))
