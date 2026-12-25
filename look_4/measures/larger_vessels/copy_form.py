"""In which form the superficial picture is left in the deep one: percentiles of the deep picture by the level of the superficial one there, inside the deep dark middle (where the deep bed has nothing) and outside it: python copy_form.py NAME:DEEP:UPPER:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from stars_now import CORNER, xx, yy
Q=(0,.15,.4,.8,1.3,2.0,9.); P=(10,25,50,75,90,97)
def row(d,u):
    d,u=np.asarray(d,float),np.asarray(u,float); m,um=middle(d/255.); i=nd.distance_transform_edt(m)*um; o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(o>250)&~CORNER&(E>5); w=d[f].mean(); v=nd.gaussian_filter(u,.8); v/=v[f].mean(); z=m&(i>50); G=d/w
    out=[]
    for k in (z,f):
        for a,b in zip(Q[:-1],Q[1:]):
            s=k&(v>=a)&(v<b); out+=list(np.percentile(G[s],P))+[(d[s]<=1).mean(),s.sum()/k.sum()] if s.sum()>40 else [np.nan]*8
    H=G-nd.gaussian_filter(np.where(z,G,0),3)/np.maximum(nd.gaussian_filter(z.astype(float),3),1e-6); V=v-nd.gaussian_filter(np.where(z,v,0),3)/np.maximum(nd.gaussian_filter(z.astype(float),3),1e-6); c=lambda dy,dx: np.corrcoef(H[z],np.roll(V,(dy,dx),(0,1))[z])[0,1]; S=[c(int(round(9*np.sin(t))),int(round(9*np.cos(t)))) for t in np.arange(12)*np.pi/6]
    s1=nd.gaussian_filter(np.where(z,G,0),1.5); c2=np.corrcoef(s1[z],nd.gaussian_filter(v,1.5)[z])[0,1]
    return out+[c(0,0),np.mean(S),np.std(S),c2]
if __name__=="__main__":
    U={"sacconi":C+"/look10_reader_kit/real/real_1.png","singer":C+"/look10_reader_kit/real/real_2.png","terheyden":C+"/controls_19/terheyden.png","zheng":C+"/controls_19/zheng.png"}
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"),get(U[q]))]) for q in U]; V.append(("published",[r for _,v in V for r in v]))
    for a in sys.argv[1:]: q,p,s,e=a.split(":"); V.append((q,[row(get(p.replace("*",x)),get(s.replace("*",x))) for x in e.split(",")]))
    n=len(Q)-1
    for j,t in enumerate(("INSIDE the deep dark middle","outside, 0.25 mm and more from it")):
        print(t+": percentiles 10 25 50 75 90 97 of the deep picture over the mean of its field, black share, share of the area; by the level of the upper picture")
        for i in range(n):
            print(f"  upper {Q[i]}-{Q[i+1]}")
            for q,v in V: r=np.nanmean([x[8*(j*n+i):8*(j*n+i)+8] for x in v],0); print("     "+q.ljust(11)+" ".join(f"{z:6.3f}" for z in r))
    print("inside: fine correlation of the two (here; by chance, its spread), and of both smoothed by 15 um"); [print("     "+q.ljust(11)+" ".join(f"{z:6.3f}" for z in np.nanmean([x[-4:] for x in v],0))) for q,v in V]
