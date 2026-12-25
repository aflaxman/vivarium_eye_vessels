"""What the deep picture shows where the superficial one shows the inside of a wide vessel (above 0.62 of its 99.5th percentile under a Gaussian of 15 um), by how far from its edge: percentiles over the mean of the deep picture, and the spread of its fine structure (26 to 60 um) over that elsewhere"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_where import get, C, middle, yy, xx, CORNER
S=C+"/controls_19/"; R=C+"/look10_reader_kit/real/"
pairs={"sacconi":(R+"real_1.png",C+"/controls_deep/sacconi.png"),"singer":(R+"real_2.png",C+"/controls_deep/singer.png"),"terheyden":(S+"terheyden.png",C+"/controls_deep/terheyden.png"),"zheng":(S+"zheng.png",C+"/controls_deep/zheng.png")}
def row(s,d):
    d=np.asarray(d,float); s=np.asarray(s,float); m,um=middle(d/255.); r=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(~m)&(r>150)&(E>=8)
    g=d/d[f].mean(); b=nd.gaussian_filter(g,.9)-nd.gaussian_filter(g,2.6); t=nd.gaussian_filter(s/np.percentile(s[f],99.5),1.5); w=(t>.62)&f; deep=nd.distance_transform_edt(nd.gaussian_filter(s/np.percentile(s[f],99.5),1.5)>.45)*um
    out=[]
    for q in (w,w&(deep>=25),f&(t<.15)):
        out+= [q.sum()*1e-4,*np.percentile(g[q],(20,50,80,95)),b[q].std()/b[f&(t<.3)].std()] if q.sum()>60 else [q.sum()*1e-4]+[np.nan]*5
    return out
fam={"published":list(pairs.values())}
for a in sys.argv[1:]: n,p,e=a.split(":"); fam[n]=[(p.replace("*",x)+".png",p.replace("*",x)+"_deep.png") for x in e.split(",")]
print(" "*16+"inside wide vessels: mm2, 20 50 80 95 %, fine | their middles | away from vessels")
for n,ps in fam.items():
    V=np.array([row(get(a),get(b)) for a,b in ps]); 
    for t,h in (("least",np.nanmin),("mean",np.nanmean),("most",np.nanmax)): v=h(V,0); print(f"{n:10s}{t:6s}"+" | ".join(" ".join(f"{x:5.2f}" for x in v[i:i+6]) for i in (0,6,12)))
