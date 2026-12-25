"""Where the dark holes of a deep picture lie against the superficial picture of the same scan: brightness of the upper picture (over its mean outside the dark middle) at the holes of 20 um radius and more, against that at places taken at random; and holes a mm2 by the brightness above. python holes_where.py NAME:DEEP_PATTERN:UPPER_PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from stars_now import CORNER, xx, yy
Q=(0,.4,.8,1.3,2.0,9.)
def row(d,u):
    d,u=np.asarray(d,float),np.asarray(u,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(o>250)&~CORNER&(E>5); g=nd.gaussian_filter(d,.8)/d[f].mean(); v=nd.gaussian_filter(u,2.)/u[f].mean()
    big=nd.zoom(g,3,order=1)<.35; r=nd.distance_transform_edt(big)*10/3; F=nd.zoom(f.astype(float),3,order=0)>.5; V=nd.zoom(v,3,order=1); p=(r==nd.maximum_filter(r,9))&F&(r>=20); at=V[p]; al=V[F]
    return [at.mean()/al.mean(), at.size/(F.sum()/900*1e-2)]+[((at>=a)&(at<b)).sum()/max(((al>=a)&(al<b)).sum()/900*1e-2,1e-9) for a,b in zip(Q[:-1],Q[1:])]+[((al>=a)&(al<b)).mean() for a,b in zip(Q[:-1],Q[1:])]
if __name__=="__main__":
    U={"sacconi":C+"/look10_reader_kit/real/real_1.png","singer":C+"/look10_reader_kit/real/real_2.png","terheyden":C+"/controls_19/terheyden.png","zheng":C+"/controls_19/zheng.png"}
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"),get(U[q]))]) for q in U]; V.append(("published",[r for _,v in V for r in v]))
    for a in sys.argv[1:]: q,p,s,e=a.split(":"); V.append((q,[row(get(p.replace("*",x)),get(s.replace("*",x))) for x in e.split(",")]))
    print("            upper at holes / all | holes a mm2 | holes a mm2 where the upper picture (smoothed) is "+" ".join(f"{a}-{b}" for a,b in zip(Q[:-1],Q[1:]))+" | share of the field")
    for q,v in V: r=np.nanmean(v,0); print(q.ljust(12)+f"{r[0]:8.2f} {r[1]:18.1f}     | "+" ".join(f"{z:7.1f}" for z in r[2:7])+"  | "+" ".join(f"{z:5.2f}" for z in r[7:]))
