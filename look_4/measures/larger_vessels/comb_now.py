"""How ridges bend and how they lie beside each other (outer field): python comb_now.py NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def row(d,lo=400,level=70):
    d=d.astype(float); m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(rim>lo)&(edge>=8)
    H=[nd.gaussian_filter(d,1.2,order=o) for o in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; on=thin(l>np.percentile(l[f],level)); n=nd.convolve(on.astype(int),np.ones((3,3)),mode="constant")*on; seg=on&(n<=3)
    t=.5*np.arctan2(2*H[1],H[2]-H[0]); # direction across: largest curvature; line direction = t (angle of the line to x)
    # sign: for a horizontal line H[0] (yy) is large negative -> H2-H0>0 -> t=0
    lab,c=nd.label(seg,np.ones((3,3))); y,x=np.nonzero(seg); idx=-np.ones(d.shape,int); idx[y,x]=np.arange(len(y)); I,J,W=[],[],[]
    for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
        q=idx[np.clip(y+dy,0,299),np.clip(x+dx,0,299)]; k=(q>=0)&(lab[y,x]==lab[np.clip(y+dy,0,299),np.clip(x+dx,0,299)]); I+=list(np.nonzero(k)[0]); J+=list(q[k]); W+=[np.hypot(dy,dx)]*k.sum()
    G=coo_matrix((W,(I,J)),shape=(len(y),len(y))).tocsr(); ins=f[y,x]; src=np.nonzero(ins)[0]; rng=np.random.default_rng(3); src=rng.choice(src,min(1500,len(src)),replace=False); D=dijkstra(G,directed=False,indices=src,limit=13); th=t[y,x]; out=[]
    dif=lambda a,b: np.degrees(np.abs((a-b+np.pi/2)%np.pi-np.pi/2))
    for a,b in ((2.5,3.5),(5.5,6.5),(8.5,9.5),(11.5,12.5)):
        i,j=np.nonzero((D>=a)&(D<b)); out+=[dif(th[src[i]],th[j]).mean()]
    # chord over arc at 60 and 120 um
    for a,b in ((5.5,6.5),(11.5,12.5)):
        i,j=np.nonzero((D>=a)&(D<b)); s=src[i]; out+=[(np.hypot(y[s]-y[j],x[s]-x[j])/D[i,j]).mean()]
    # beside: the nearest ridge on either side between 25 and 75 um
    y1,x1=np.nonzero(on&f); T=t[y1,x1]; ny,nx=np.cos(T),-np.sin(T)   # across the line (line dir (cos t, sin t) in x,y)
    side=[]
    for s in (1,-1):
        best=np.full(len(y1),np.nan); ang=np.full(len(y1),np.nan)
        for q in np.arange(2.5,8.1,.5):
            Y=np.clip(np.rint(y1+s*q*ny).astype(int),0,299); X=np.clip(np.rint(x1+s*q*nx).astype(int),0,299); hit=np.isnan(best)&on[Y,X]; best[hit]=q; ang[hit]=dif(T[hit],t[Y,X][hit])
        side.append((best,ang))
    (b1,a1),(b2,a2)=side; both=~np.isnan(b1)&~np.isnan(b2); out+=[both.mean(),(both&(a1<15)&(a2<15)).mean(),(both&(a1<15)&(a2<15)&(np.abs(b1-b2)<=1)).mean(),np.nanmean(np.r_[a1,a2]),np.nanmean(np.r_[b1,b2])*10,np.nanstd(np.r_[b1,b2])*10]
    return out
if __name__=="__main__":
    print(" "*10+"turn after 30 60 90 120 um | chord over arc 60 120 | a ridge on both sides, both within 15 deg, and as far | angle to neighbours, their distance, its sd")
    s=lambda r: " ".join(f"{v:5.1f}" for v in r[:4])+" | "+" ".join(f"{v:5.3f}" for v in r[4:6])+" | "+" ".join(f"{v:5.3f}" for v in r[6:9])+" | "+" ".join(f"{v:5.1f}" for v in r[9:])
    R=[(n,row(get(C+f"/controls_deep/{n}.png"))) for n in ("sacconi","singer","terheyden","zheng")]
    for n,r in R: print(n.ljust(10)+s(r))
    print("mean".ljust(10)+s(np.mean([r for _,r in R],0)))
    for a in sys.argv[1:]: n,p=a.split(":"); print(n.ljust(10)+s(np.mean([row(get(p.replace("*",e))) for e in ("2001","2005","6001")],0)))
