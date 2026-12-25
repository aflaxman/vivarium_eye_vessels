"""How many of the bright lines of a deep picture lie on a line of the superficial one that runs the same way: the share of its ridge pixels (by thirds of their brightness, and the brightest twentieth) within 10 um and 20 degrees of a ridge of the superficial picture above a level, over the share when the superficial picture is shifted by .1 to .3 mm: python ghosts.py NAME:PREFIX:EYES"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, warnings
warnings.filterwarnings("ignore")
from scipy import ndimage as nd
from haze_where import get, C, yy, xx, CORNER, middle
from bed_knows import ridges
S=C+"/controls_19/"; R=C+"/look10_reader_kit/real/"
pairs={"sacconi":(R+"real_1.png",C+"/controls_deep/sacconi.png"),"singer":(R+"real_2.png",C+"/controls_deep/singer.png"),"terheyden":(S+"terheyden.png",C+"/controls_deep/terheyden.png"),"zheng":(S+"zheng.png",C+"/controls_deep/zheng.png")}
def row(s,d):
    d=np.asarray(d,float); s=np.asarray(s,float); m,um=middle(d/255.); r=nd.distance_transform_edt(~m)*um; f=(~CORNER)&(r>100)&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=6); D,ld,td=ridges(d/d[f].mean()); U,lu,tu=ridges(s/s[f].mean()); gd=nd.gaussian_filter(d,.6); gu=nd.gaussian_filter(s,.6); q=np.percentile(gd[D&f],(33,67,95)); out=[]
    for lev in (50,85):
        Q=U&(gu>np.percentile(gu[U&f],lev))
        def share(dy,dx):
            V=np.roll(Q,(dy,dx),(0,1)); T=np.roll(tu,(dy,dx),(0,1)); dist,(iy,ix)=nd.distance_transform_edt(~V,return_indices=True); ok=(dist<=1.0)&(np.abs(np.cos(td-T[iy,ix]))>np.cos(np.radians(20))); g=D&f
            return np.array([ok[g&a].mean() for a in (gd<q[0],(gd>=q[0])&(gd<q[1]),(gd>=q[1])&(gd<q[2]),gd>=q[2])])
        h=share(0,0); c=np.mean([share(a,b) for a,b in ((13,0),(-13,0),(0,13),(0,-13),(19,17),(-19,17),(17,-23),(-23,-19))],0); out+=[*(h-c),]
    return out
fam={n:[p] for n,p in pairs.items()}; fam["published"]=list(pairs.values())
for a in sys.argv[1:]: n,p,e=a.split(":"); fam[n]=[(p.replace("*",x)+".png",p.replace("*",x)+"_deep.png") for x in e.split(",")]
print("share of the deep lines on a superficial line, less chance; upper lines above their median | above their 85th percentile; each: faint, middling, bright third, the brightest twentieth")
for n,ps in fam.items(): v=np.mean([row(get(a),get(b)) for a,b in ps],0); print(f"{n:11s}"+" ".join(f"{x:7.4f}" for x in v[:4])+" | "+" ".join(f"{x:7.4f}" for x in v[4:]))
