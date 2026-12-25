"""How wide the bright lines of a deep picture are: for ridge places by class of brightness (smoothed over 80 um along the line) the full width at half height of the mean cross profile over the local ground, and the mm a mm2 of lines whose own width over a stretch of 100 um is above 34 um and whose brightness is above 1.6 times the mean. python thick_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); T=np.arange(-5,5.01,.25)
def row(d,also=False):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>150)&(E>=9); w=d[f&(r>300)].mean(); g=d/w
    H=[nd.gaussian_filter(g,1.2,order=q) for q in ((2,0),(1,1),(0,2))]; tr=np.sqrt((H[0]-H[2])**2+4*H[1]**2); l=-(H[0]+H[2]-tr)/2; th=.5*np.arctan2(2*H[1],H[2]-H[0]) # direction of the greatest curvature
    n=np.stack([np.sin(th),np.cos(th)]) # across (y,x)
    # the eigenvector of the most negative curvature
    a=H[2]*np.cos(th)**2+2*H[1]*np.sin(th)*np.cos(th)+H[0]*np.sin(th)**2; b=H[2]*np.sin(th)**2-2*H[1]*np.sin(th)*np.cos(th)+H[0]*np.cos(th)**2; sw=a>b; n=np.where(sw,np.stack([np.cos(th),-np.sin(th)]),n); t=np.stack([-n[1],n[0]])
    s=nd.gaussian_filter(g,.8); up=[nd.map_coordinates(l,[yy+q*n[0],xx+q*n[1]],order=1,mode="nearest") for q in (-1,1)]; ridge=(l>.12)&(l>=up[0])&(l>=up[1])&f; j,i=np.nonzero(ridge); N=n[:,j,i]; Tn=t[:,j,i]
    prof=np.zeros((len(j),len(T))); br=np.zeros(len(j))
    for u in np.linspace(-5,5,11):
        y0,x0=j+u*Tn[0],i+u*Tn[1]; br+=nd.map_coordinates(s,[y0,x0],order=1,mode="nearest")/11
        for k,q in enumerate(T): prof[:,k]+=nd.map_coordinates(g,[y0+q*N[0],x0+q*N[1]],order=1,mode="nearest")/11
    def width(p):
        c=len(T)//2; top=p[...,c-2:c+3].max(-1); lo=np.minimum(p[...,:c].min(-1),1e9); lo2=p[...,c+1:].min(-1); half=(top+.5*(lo+lo2))/2; right=np.argmax(p[...,c:]<half[...,None],-1); left=np.argmax(p[...,c::-1]<half[...,None],-1); right=np.where((p[...,c:]<half[...,None]).any(-1),right,len(T)-1-c); left=np.where((p[...,c::-1]<half[...,None]).any(-1),left,c); return (right+left)*.25*10
    W=width(prof); A=f.sum()*1e-4; K=(.6,1.,1.4,1.8,2.3,9.); out=[]
    for a_,b_ in zip(K,K[1:]): q=(br>a_)&(br<=b_); out+=[float(np.median(W[q])) if q.sum()>10 else np.nan,float(q.sum()*.01/A)]
    for lim in (30.,35.,40.): out.append(float(((W>lim)&(br>1.5)).sum()*.01/A))
    return (out,(j,i,W,br)) if also else out
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R.append(("prints",list(np.nanmean([x[1] for x in R],0))))
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.nanmean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    print("width um (mm a mm2) by brightness over 100 um along the line: .6-1 | 1-1.4 | 1.4-1.8 | 1.8-2.3 | 2.3+ || mm a mm2 wider than 30, 35, 40 um and brighter than 1.5")
    for q,v in R: print(f"{q:12s} "+" | ".join(f"{v[2*k]:5.1f} ({v[2*k+1]:5.2f})" for k in range(5))+" || "+" ".join(f"{x:5.2f}" for x in v[10:]))
