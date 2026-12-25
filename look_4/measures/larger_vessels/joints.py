"""How the lines of a deep picture join: the skeleton of what stands above a level that leaves so many mm of skeleton a mm2 (8, 14, 20), outside .2 mm from the dark middle: ends and joints a mm of it, the median length between two of them, the share of its length in stretches of 100 um and more and of 200 um and more, closed cells a mm2: python joints.py NAME:PATTERN:EYES"""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np, warnings
warnings.filterwarnings("ignore")
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
from haze_get import get, C
from grain_mid import middle
from stars_now import CORNER, yy, xx
K=np.ones((3,3)); LEN=(8,14,20)
def at(g,f,level):
    b=(g>level); b=remove_small_objects(b,12); s=skeletonize(b); return s&f, b
def length(s):
    o=(s[:,1:]&s[:,:-1]).sum()+(s[1:]&s[:-1]).sum(); d=(s[1:,1:]&s[:-1,:-1]&~(s[1:,:-1]|s[:-1,1:])).sum()+(s[1:,:-1]&s[:-1,1:]&~(s[1:,1:]|s[:-1,:-1])).sum(); return (o+1.414*d)*.01
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; f=(o>200)&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=5)&~CORNER; area=f.sum()*1e-4; z=np.kron(d,np.ones((2,2))); g=nd.gaussian_filter(nd.zoom(d,2,order=3),1.4); F=np.kron(f,np.ones((2,2),bool)); g=g/g[F].mean(); out=[]
    for L in LEN:
        lo,hi=.2,5.
        for _ in range(12):
            mid=.5*(lo+hi); s,b=at(g,F,mid); q=length(s)*.5/area
            if q>L: lo=mid
            else: hi=mid
        n=nd.convolve(s.astype(int),K,mode="constant")*s-s; ends=(n==1); joint=(n>=3); jl,jn=nd.label(joint,K); parts=s&~nd.binary_dilation(joint,K); pl,pn=nd.label(parts,K); size=np.array([length(pl[a]==i+1)*.5*1000 for i,a in enumerate(nd.find_objects(pl))]); size=size[size>10]; mm=length(s)*.5; holes=nd.label(~b&F)[1]
        out+=[ends.sum()/mm,jn/mm,np.median(size),size[size>=100].sum()/size.sum(),size[size>=200].sum()/size.sum(),holes/area]
    return np.array(out)
if __name__=="__main__":
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"))]) for q in ("sacconi","singer","terheyden","zheng")]; V.append(("published",[v[0] for _,v in V]))
    for a in sys.argv[1:]: q,p,e=a.split(":"); V.append((q,[row(get(p.replace("*",x))) for x in e.split(",")]))
    print("at 8, 14, 20 mm of skeleton a mm2: ends a mm, joints a mm, median stretch um, share in stretches >=100, >=200 um, closed cells a mm2")
    for q,v in V: z=np.mean(v,0); print(q.ljust(11)+" | ".join(" ".join(f"{u:5.2f}" for u in z[i:i+2])+f" {z[i+2]:4.0f} "+" ".join(f"{u:4.2f}" for u in z[i+3:i+5])+f" {z[i+5]:4.0f}" for i in (0,6,12)))
