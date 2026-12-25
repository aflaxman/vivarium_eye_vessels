"""Rings that vessels wider than capillaries close in superficial pictures: holes of the mask of what is bright under a Gaussian of 15 um, skeletonised, away from the dark centre: number a mm2 by size, and ends a mm of vessel. python rings_mid.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
from mid_sup import g, N
def row(d,level):
    s=nd.gaussian_filter(d,1.5); s=s/np.percentile(s,97); w=s>level; w=remove_small_objects(w,max_size=60); k=skeletonize(w); lab,n=nd.label(k,np.ones((3,3))); size=np.bincount(lab.ravel()); k&=size[lab]>=25
    # branches shorter than 60 um go
    for _ in range(3):
        nb=nd.convolve(k.astype(int),np.ones((3,3)),mode="constant")-1; ends=k&(nb==1); path=ends.copy(); reach=ends.copy()
        for _ in range(5): reach=nd.binary_dilation(reach,np.ones((3,3)))&k&((nb<=2)|reach)
        junction=k&(nb>=3); lb,c=nd.label(reach&~junction,np.ones((3,3))); sz=np.bincount(lb.ravel()); near=nd.binary_dilation(junction,np.ones((3,3)),iterations=2); touches=np.unique(lb[near&(lb>0)]); hasend=np.unique(lb[ends&(lb>0)])
        cut=[i for i in np.intersect1d(touches,hasend) if sz[i]<6]; k&=~np.isin(lb,cut); k=skeletonize(k)
    holes,c=nd.label(~k,structure=[[0,1,0],[1,1,1],[0,1,0]]); area=np.bincount(holes.ravel())*1e-4; border=np.unique(np.r_[holes[0],holes[-1],holes[:,0],holes[:,-1]]); centre=holes[140:160,140:160]; middle=np.bincount(centre[centre>0]).argmax() if (centre>0).any() else -1
    a=[area[i] for i in range(1,c+1) if i not in border and i!=middle]; a=np.array(a) if a else np.zeros(0); nb=nd.convolve(k.astype(int),np.ones((3,3)),mode="constant")-1; mm=k.sum()*.0112; ends=(k&(nb==1)).sum()
    return [mm/9,((a>=.004)&(a<.02)).sum()/9,((a>=.02)&(a<.08)).sum()/9,((a>=.08)&(a<.6)).sum()/9,a[(a>=.02)].sum()/9,ends/mm]
fam={"published":[N+"look10_reader_kit/real/real_1.png",N+"look10_reader_kit/real/real_2.png",N+"controls_19/terheyden.png",N+"controls_19/zheng.png","/dev/shm/look2/t79/kawai_300.png"]}
for a in sys.argv[1:]:
    n,p,e=a.split(":"); fam[n]=[p.replace("*",x) for x in e.split(",")]
for level in (.42,.5,.56):
    print(f"level {level}: mm a mm2 | rings a mm2 of .004-.02, .02-.08, .08-.6 mm2 | share of the field inside rings of .02 and more | ends a mm")
    for n,fs in fam.items():
        R=np.array([row(g(f),level) for f in fs]); print(f"  {n:11s}"+" ".join(f"{x:6.3f}" for x in R.mean(0))+"   least "+" ".join(f"{x:5.2f}" for x in R.min(0))+"   most "+" ".join(f"{x:5.2f}" for x in R.max(0)))
