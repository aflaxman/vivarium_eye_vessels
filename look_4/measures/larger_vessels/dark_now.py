"""How dark the gaps of a deep picture are, over the whole outer field and by the distance from the gathering places: shares below levels of the smoothed picture over the mean of the field, and how large the dark patches are. python dark_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from stars_now import CORNER, xx, yy
from make_rank_hubs import places
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(o>250)&~CORNER&(E>5); w=d[(o>300)&~CORNER].mean(); g=nd.gaussian_filter(d,.8)/w; h=np.full(d.shape,1e9)
    for y,x,_ in places(d.astype(np.uint8)): h=np.minimum(h,np.hypot(yy-y,xx-x)*10)
    out=[]
    for z in (f,f&(h>60)&(h<=130),f&(h>130)&(h<=220),f&(h>300)): out+=[(g[z]<.15).mean(),(g[z]<.3).mean(),np.percentile(g[z],50)]
    big=nd.zoom(g,3,order=1)<.35; r=nd.distance_transform_edt(big)*10/3; F=nd.zoom(f.astype(float),3,order=0)>.5; H=nd.zoom(np.minimum(h,1e4),3,order=1); peaks=(r==nd.maximum_filter(r,9))&F
    for z in (F,F&(H<200),F&(H>300)): out+=[(peaks&z&(r>=a)).sum()/(z.sum()/900*1e-2) for a in (16,20,25)]
    return out
if __name__=="__main__":
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"))]) for q in ("sacconi","singer","terheyden","zheng")]; V.append(("published",[r for _,v in V for r in v]))
    for a in sys.argv[1:]: q,p,e=a.split(":"); V.append((q,[row(get(p.replace("*",x))) for x in e.split(",")]))
    print("              whole field          | 60-130 um of a hub     | 130-220 um             | beyond 300 um          || dark circles of 16 20 25 um a mm2: field | within 200 um of a hub | beyond 300")
    for q,v in V: r=np.nanmean(v,0); print(q.ljust(11)+" | ".join(" ".join(f"{z:6.3f}" for z in r[i:i+3]) for i in (0,3,6,9))+"  || "+" | ".join(" ".join(f"{z:6.1f}" for z in r[i:i+3]) for i in (12,15,18)))
