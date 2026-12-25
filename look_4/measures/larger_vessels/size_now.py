"""Width, height, area of the dark middle of deep pictures, and how full the 1.5 mm square about it is: python size_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); y,x=np.nonzero(m); cy,cx=nd.center_of_mass(m); a,b=int(np.clip(round(cy)-75,0,150)),int(np.clip(round(cx)-75,0,150)); s=m[a:a+150,b:b+150]; H=[nd.gaussian_filter(d,1.0,order=q) for q in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; o=nd.distance_transform_edt(~m)*um; f=o>400; on=(l>np.percentile(l[f],70))&~m; q=on[a:a+150,b:b+150]
    return (x.max()-x.min()+1)*um/1000,(y.max()-y.min()+1)*um/1000,m.sum()*um*um*1e-6,1-s.mean(),q.mean(),q.sum()/max((~s).sum(),1)
if __name__=="__main__":
    print("width  height  area mm2 | share of the square outside the middle, share that is line, lines in what is outside")
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("mean",np.mean([r for _,r in R],0))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); v=[row(get(p.replace("*",x))) for x in e.split(",")]; R.append((q,np.mean(v,0)))
    for q,r in R: print(q.ljust(11)+" ".join(f"{z:6.3f}" for z in r))
