"""Second-order structure about the local direction (outer field): the mean product of the picture with itself at offsets along (u) and across (v) the local direction, over its variance; and how the strength of the direction and of the lines is laid out.  python oriented_now.py NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def ranked(d,f):
    r=np.zeros_like(d); v=d[f]; o=np.argsort(np.argsort(v+np.random.default_rng(1).uniform(0,.5,len(v)))); from scipy.special import ndtri; r[f]=ndtri((o+.5)/len(v)); return r
def row(d,lo=400,sig=2.5):
    d=d.astype(float); m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(rim>lo)&(edge>=0); inn=f&(edge>=14); z=nd.gaussian_filter(d,.6); z=(z-z[f].mean())/z[f].std(); z=np.where(f,z,0)
    gy,gx=nd.gaussian_filter(d,1,order=(1,0)),nd.gaussian_filter(d,1,order=(0,1)); w=lambda q: nd.gaussian_filter(q,sig); a,b,c=w(gx*gx),w(gy*gy),w(gx*gy); t=.5*np.arctan2(2*c,a-b); coh=np.sqrt((a-b)**2+4*c*c)/(a+b+1e-9); ux,uy=-np.sin(t),np.cos(t); vx,vy=np.cos(t),np.sin(t)
    y,x=np.nonzero(inn); out=[]; val=z[y,x]
    get_=lambda u,v: nd.map_coordinates(z,[y+u*uy[y,x]+v*vy[y,x],x+u*ux[y,x]+v*vx[y,x]],order=1)
    along=[np.mean([ (val*get_(s*q,0)).mean() for s in (1,-1)]) for q in (1,2,3,4,6,8,10,13)]; across=[np.mean([(val*get_(0,s*q)).mean() for s in (1,-1)]) for q in (1,2,3,4,5,6,8,10,13)]
    # pairs of lines: the same after moving 5 px across, along by q: do neighbours run together
    side=[np.mean([(val*get_(s*q,p*4.5)).mean() for s in (1,-1) for p in (1,-1)]) for q in (0,4,8,12)]
    big=[coh[inn].mean()]
    for s2 in (4,7,12): ca,cb,cc=(nd.gaussian_filter(q,s2) for q in (gx*gx,gy*gy,gx*gy)); big.append((np.sqrt((ca-cb)**2+4*cc*cc)/(ca+cb))[inn].mean())
    return along+across+side+big
if __name__=="__main__":
    names=["u%d"%q for q in (10,20,30,40,60,80,100,130)]+["v%d"%q for q in (10,20,30,40,50,60,80,100,130)]+["s0","s40","s80","s120"]+["c25","c40","c70","c120"]
    R=[(n,row(get(C+f"/controls_deep/{n}.png"))) for n in ("sacconi","singer","terheyden","zheng")]; P=np.array([r for _,r in R]); P3=P[:3]
    G=[(a.split(":")[0],np.array([row(get(a.split(":")[1].replace("*",e))) for e in ("2001","2005","6001")])) for a in sys.argv[1:]]
    print("".ljust(8)+" ".join(n.rjust(5) for n in names))
    for n,r in R: print(n[:7].ljust(8)+" ".join(f"{100*v:5.0f}" for v in r))
    print("mean of 4".ljust(8)[:8]+" ".join(f"{100*v:5.0f}" for v in P.mean(0)))
    for n,r in G: print(n.ljust(8)+" ".join(f"{100*v:5.0f}" for v in r.mean(0)))
