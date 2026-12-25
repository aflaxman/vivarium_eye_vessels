"""All ridges of a deep picture, the faint ones too: how many a mm2, how high they stand over the ground 20 to 30 um beside them (over the mean of the tissue), and how wide they are; and how high the ground is: python ridge_dist.py NAME=PATTERN ..."""
import sys, glob, os, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from stars_now import yy, xx, CORNER, middle
from bed_knows import ridges
Q=(5,10,25,50,75,90,95,99)
def row(d,near=60,far=9999):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; f=(o>near)&(o<far)&~CORNER&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=6); g=d/d[f].mean(); R,l,t=ridges(g,.9); R&=f; n=t+np.pi/2; s=nd.gaussian_filter(g,.5); y,x=np.nonzero(R); c=s[y,x]
    prof=np.array([[nd.map_coordinates(s,[y+z*q*np.sin(n[y,x]),x+z*q*np.cos(n[y,x])],order=1) for q in (1,1.5,2,2.5,3)] for z in (1,-1)])   # 2 x 5 x n
    ground=np.minimum(prof[0].min(0),prof[1].min(0)); side=np.maximum(prof[0].min(0),prof[1].min(0)); h=c-side; a=f.sum()*1e-4; half=(prof[:,0]-side)/np.maximum(h,1e-3); w=half.mean(0)
    k=h>.05
    return np.r_[k.sum()/a, np.percentile(h[k],Q), np.percentile(c[k],Q), np.percentile(side[k],(10,50,90)), [np.median(w[k&(h>p)&(h<=q)]) for p,q in ((.05,.5),(.5,1.),(1.,1.5),(1.5,9))], np.corrcoef(h[k],side[k])[0,1], [((h>p)&(h<=q)).sum()/a for p,q in ((.05,.3),(.3,.6),(.6,1.),(1.,1.5),(1.5,2.),(2.,9))]]
H=["ridge pixels a mm2"]+[f"height {q}" for q in Q]+[f"crest {q}" for q in Q]+[f"side {q}" for q in (10,50,90)]+[f"width h {q}" for q in ("<.5","<1","<1.5","more")]+["height with side"]+[f"a mm2 h {q}" for q in (".05-.3",".3-.6",".6-1","1-1.5","1.5-2","2+")]
if __name__=="__main__":
    P=np.array([row(get(C+f"/controls_deep/{n}.png")) for n in ("sacconi","singer","terheyden","zheng")]); V={a.split("=")[0]:np.array([row(get(f)) for f in sorted(glob.glob(a.split("=")[1]))]) for a in sys.argv[1:]}
    m,sd=P.mean(0),np.maximum(P.std(0,ddof=1),.02*np.abs(P.mean(0))); print(" "*22+"published (least-most)      "+" ".join(n.rjust(13) for n in V))
    for i,h in enumerate(H): print(h.ljust(22)+f"{m[i]:7.3f} ({P[:,i].min():7.3f}-{P[:,i].max():7.3f}) "+" ".join(f"{v[:,i].mean():8.3f} {(v[:,i].mean()-m[i])/sd[i]:+4.1f}" for v in V.values()))
