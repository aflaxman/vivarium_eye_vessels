"""The deep picture by the brightness of the upper one at the same place: mean level, spread and the 90th percentile, over those of the whole."""
import numpy as np, sys, warnings; warnings.filterwarnings("ignore")
from scipy import ndimage as nd
from haze_get import get, C
yy,xx=np.mgrid[:300,:300]; OK=(np.hypot(yy-150,xx-150)>75)&~((yy<45)&(xx<45))
E=[-.01,.05,.15,.3,.45,.6,.8,1.01]
def row(up,deep,blur=0.):
    u,d=get(up),get(deep); u=nd.gaussian_filter(u,blur) if blur else u; t=np.percentile(u[OK],99.5); u=u/t; m,p=d[OK].mean(),np.percentile(d[OK],90); o=[]
    for a,b in zip(E[:-1],E[1:]):
        k=OK&(u>a)&(u<=b); o.append((k.sum()/OK.sum(), d[k].mean()/m if k.sum()>60 else np.nan, np.percentile(d[k],90)/p if k.sum()>60 else np.nan))
    return o
P={"sacconi":(C+"/look10_reader_kit/real/real_1.png",C+"/controls_deep/sacconi.png"),"singer":(C+"/look10_reader_kit/real/real_2.png",C+"/controls_deep/singer.png"),"terheyden":(C+"/controls_19/terheyden.png",C+"/controls_deep/terheyden.png"),"zheng":(C+"/controls_19/zheng.png",C+"/controls_deep/zheng.png"),**{f"mine {e}":(f"fin/fin_{e}.png",f"fin/fin_{e}_deep.png") for e in range(123,132)}}
for blur in (0.,2.5):
    print("the upper picture blurred by",10*blur,"um; its brightness",E[1:],": mean of the deep picture | its 90th percentile (1 = of the whole)")
    for n,(u,d) in P.items(): o=row(u,d,blur); print(n.ljust(10)," ".join("%.2f"%v[1] for v in o),"|"," ".join("%.2f"%v[2] for v in o),"|"," ".join("%.2f"%v[0] for v in o))
