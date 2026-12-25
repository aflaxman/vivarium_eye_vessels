"""The haze of deep pictures: spread over the outer field of the local floor (30th percentile over 90 um), of the local contrast over the mean, how both go with the superficial picture under Gaussians of 40, 80 and 150 um, and the share of the field that is hazy (floor above .25 of the mean of the field in a patch of 60 um and contrast below its 30th percentile): python haze_now.py NAME:PREFIX:EYES"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, warnings
warnings.filterwarnings("ignore")
from haze_where import maps, corr, get, C
S=C+"/controls_19/"; R=C+"/look10_reader_kit/real/"
pairs={"sacconi":(R+"real_1.png",C+"/controls_deep/sacconi.png"),"singer":(R+"real_2.png",C+"/controls_deep/singer.png"),"terheyden":(S+"terheyden.png",C+"/controls_deep/terheyden.png"),"zheng":(S+"zheng.png",C+"/controls_deep/zheng.png")}
def row(s,d):
    f,r,cm,c,m,fl,Z=maps(s,d); k=sorted(Z)
    return [fl[f].mean(),fl[f].std(),np.percentile(fl[f],95),cm[f].std()/cm[f].mean(),m[f].std()/m[f].mean(),*(corr(fl,Z[q],f) for q in k[1:]),*(corr(cm,Z[q],f) for q in k[1:]),corr(cm,fl,f),((fl>.16)&(cm<.8*np.median(cm[f])))[f].mean()]
fam={n:[p] for n,p in pairs.items()}; fam["published"]=list(pairs.values())
for a in sys.argv[1:]: n,p,e=a.split(":"); fam[n]=[(p.replace("*",x)+".png",p.replace("*",x)+"_deep.png") for x in e.split(",")]
print(" "*11+" floor: mean  spread  95 % | spread of contrast/mean, of the mean | floor with the upper picture at 40 80 150 um | contrast with it | contrast with floor | hazy share")
for n,ps in fam.items():
    v=np.mean([row(get(a),get(b)) for a,b in ps],0); print(f"{n:11s}"+" ".join(f"{x:6.3f}" for x in v[:3])+" | "+" ".join(f"{x:6.3f}" for x in v[3:5])+" | "+" ".join(f"{x:6.3f}" for x in v[5:8])+" | "+" ".join(f"{x:6.3f}" for x in v[8:11])+" | "+f"{v[11]:6.3f} | {v[12]:6.3f}")
