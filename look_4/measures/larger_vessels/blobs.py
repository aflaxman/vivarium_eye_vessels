"""Where the hazy blobs of a deep picture lie: the 8 highest maxima of the local floor (at least .25 mm apart), how high they are, and there: the star score (20 to 160 um), the mean of the deep picture under 30 um, the superficial picture under 30 and 60 um as its rank over the field, the contrast; and the floor at the 6 strongest stars, as a rank: python blobs.py NAME:PREFIX:EYES"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, warnings
warnings.filterwarnings("ignore")
from scipy import ndimage as nd
from haze_where import maps, get, C, yy, xx, CORNER
from stars_now import tensor, score
S=C+"/controls_19/"; R=C+"/look10_reader_kit/real/"
pairs={"sacconi":(R+"real_1.png",C+"/controls_deep/sacconi.png"),"singer":(R+"real_2.png",C+"/controls_deep/singer.png"),"terheyden":(S+"terheyden.png",C+"/controls_deep/terheyden.png"),"zheng":(S+"zheng.png",C+"/controls_deep/zheng.png")}
def tops(z,f,n,apart):
    z=np.where(f,z,-9); out=[]
    while len(out)<n:
        a,b=np.unravel_index(z.argmax(),z.shape)
        if z[a,b]<=-9: break
        out.append((a,b)); z=np.where(np.hypot(yy-a,xx-b)<apart,-9,z)
    return np.array(out).T
def row(s,d):
    f,r,cm,c,m,fl,Z=maps(s,d); f=f&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=12); rank=lambda z: (lambda o: (lambda v: np.searchsorted(o,v)/len(o)))(np.sort(z[f])); g=np.asarray(d,float); g=g/g[f].mean(); l,t=tensor(g); st=score(l,t,20,160); u=np.asarray(s,float); u3,u6=nd.gaussian_filter(u,3),nd.gaussian_filter(u,6); mg=nd.gaussian_filter(g,3)
    y,x=tops(fl,f,8,25); a,b=tops(np.where(f,st,-9),f,6,45)
    return [np.sort(fl[y,x])[::-1][:3].mean(),fl[y,x].mean(),rank(st)(st[y,x]).mean(),mg[y,x].mean(),rank(u3)(u3[y,x]).mean(),rank(u6)(u6[y,x]).mean(),(cm[y,x]/np.median(cm[f])).mean(),rank(fl)(fl[a,b]).mean(),rank(mg)(mg[a,b]).mean(),fl[a,b].mean()]
fam={n:[p] for n,p in pairs.items()}; fam["published"]=list(pairs.values())
for a in sys.argv[1:]: n,p,e=a.split(":"); fam[n]=[(p.replace("*",x)+".png",p.replace("*",x)+"_deep.png") for x in e.split(",")]
print(" "*11+" floor of the 3 highest, of 8 | there: star rank, deep mean, upper picture rank 30 um, 60 um, contrast | at the stars: rank of the floor, of the mean, the floor")
for n,ps in fam.items(): v=np.mean([row(get(a),get(b)) for a,b in ps],0); print(f"{n:11s}"+" ".join(f"{x:6.3f}" for x in v[:2])+" | "+" ".join(f"{x:6.3f}" for x in v[2:7])+" | "+" ".join(f"{x:6.3f}" for x in v[7:]))
