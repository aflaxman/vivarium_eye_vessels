"""What the arms of the gathering places are, in deep pictures: round each of the six strongest places of make_rank_hubs.py the crests of the picture on circles of 40 to 200 um: how many cross a circle, how bright they are over the crests of the field, how they turn against the way to the point, and how dark it is between them. python arms_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from stars_now import CORNER, xx, yy
from make_rank_hubs import places
R=(30,50,70,90,120,150,190)
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; f=(o>300)&~CORNER; w=d[f].mean(); g=nd.gaussian_filter(d,.8)/w; H=[nd.gaussian_filter(d/w,1.,order=q) for q in ((2,0),(1,1),(0,2))]; r=np.sqrt((H[0]-H[2])**2+4*H[1]**2); l=-(H[0]+H[2]-r)/2; level=np.percentile(l[f],70); up=3; G=nd.zoom(g,up,order=1); L=nd.zoom(l,up,order=1); base=g[(l>level)&f].mean(); out=[]
    for y,x,_ in places(d.astype(np.uint8)):
        one=[]
        for a in R:
            n=int(2*np.pi*a/2.5); t=np.arange(n)*2*np.pi/n; p=np.array([(y+.5)*up-.5+a/10*up*np.sin(t),(x+.5)*up-.5+a/10*up*np.cos(t)]); v=nd.map_coordinates(G,p,order=1); h=nd.map_coordinates(L,p,order=1); s=nd.gaussian_filter1d(v,1.2,mode="wrap"); top=(s>=np.roll(s,1))&(s>np.roll(s,-1))&(h>level); low=(s<=np.roll(s,1))&(s<np.roll(s,-1)); k=v[top]
            one+=[top.sum()/(2*np.pi*a)*1000, k.mean()/base if len(k) else np.nan, np.sort(k)[-3:].mean()/base if len(k)>2 else np.nan, v[low].mean() if low.sum() else np.nan, (v<.15).mean()]
        out.append(one)
    return np.nanmean(out,0).reshape(len(R),5)
if __name__=="__main__":
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"))]) for q in ("sacconi","singer","terheyden","zheng")]; V.append(("published",[r for _,v in V for r in v]))
    for a in sys.argv[1:]: q,p,e=a.split(":"); V.append((q,[row(get(p.replace("*",x))) for x in e.split(",")]))
    for j,n in enumerate(("crests that cross the circle, a mm of it","their brightness over the crests of the field","that of the three brightest","brightness of the lows between","share darker than .15 of the field")):
        print(n.ljust(48)+"".join(f"{a:8d}" for a in R)); [print("   "+q.ljust(45)+"".join(f"{z:8.3f}" for z in np.nanmean([r[:,j] for r in v],0))) for q,v in V]
