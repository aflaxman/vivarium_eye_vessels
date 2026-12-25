"""Long bright unbroken strokes of a deep picture: through every ridge place the best arc of a length L (straight or bent with a radius of 0.15, 0.3 or 0.6 mm), and the 20th percentile of the brightness along it over the mean of the field; mm of ridge a mm2 on such arcs above a level, beyond 200 um from the rim. And how much a second such arc lies beside it. python strokes_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); LS=(100,150,200,300); T=(1.0,1.4,1.8); ANG=np.arange(0,np.pi,np.pi/24); CUR=(0.,1/600.,-1/600.,1/300.,-1/300.,1/150.,-1/150.)
def arcs(g,y,x,L):
    s=np.arange(-L/2,L/2+1,8.); best=np.full(len(y),-1.); which=np.zeros(len(y)); 
    for c in CUR:
        lx,ly=(s,0*s) if c==0 else (np.sin(s*c)/c,(1-np.cos(s*c))/c)
        for a in ANG:
            ox,oy=(lx*np.cos(a)-ly*np.sin(a))/10,(lx*np.sin(a)+ly*np.cos(a))/10; v=nd.map_coordinates(g,[(y[:,None]+oy[None]).ravel(),(x[:,None]+ox[None]).ravel()],order=1,mode="constant").reshape(len(y),len(s)); q=np.percentile(v,20,axis=1); m=q>best; best=np.where(m,q,best); which=np.where(m,a,which)
    return best,which
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>200)&(E>=8); w=d[f&(r>300)].mean(); g=nd.gaussian_filter(d,.8)/w
    H=[nd.gaussian_filter(d,1.0,order=q) for q in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; on=thin(l>.05*w)&f&(g>.8); y,x=np.nonzero(on); A=f.sum()*1e-4; out=[]
    for L in LS:
        b,a=arcs(g,y.astype(float),x.astype(float),L); out+=[(b>t).sum()*.01/A for t in T]
        if L==150: k=b>1.4; cv=[]; 
    return out
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("prints",list(np.mean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); v=[row(get(p.replace("*",x))) for x in e.split(",")]; R.append((q,list(np.mean(v,0))))
    print("length, um    "+" | ".join(f"{L}".center(17) for L in LS)); print("level         "+" | ".join(" ".join(f"{t:5.1f}" for t in T) for _ in LS))
    for q,r in R: print(q.ljust(14)+" | ".join(" ".join(f"{v:5.2f}" for v in r[3*i:3*i+3]) for i in range(len(LS))))
