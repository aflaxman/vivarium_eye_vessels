"""Bright vessels that run side by side at 30 to 60 um in a deep picture: for every bright ridge place (over 1.6 times the mean) the direction there, and whether another bright ridge lies 30 to 60 um beside it whose direction is the same to 20 degrees, over a run of 80, 120 and 160 um; mm of such ridge a mm2, in the whole outer field and within 200 um of a gathering point. And how even the directions are over 100, 150 and 200 um (coherence of the structure tensor, weighted by strength). python twins_now.py NAME:PATTERN:EYES ..."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
from stars_now import tensor, CORNER, xx, yy
from make_rank_hubs import places
def row(raw,bright=1.6):
    d=np.asarray(raw,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>250)&(E>=8); w=d[f&(r>300)].mean(); g=nd.gaussian_filter(d,.8)/w; l,t=tensor(d/w,1.0)
    H=[nd.gaussian_filter(d/w,1.0,order=q) for q in ((2,0),(1,1),(0,2))]; s=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; on=thin(s>.05)&f&(g>bright); y,x=np.nonzero(on); th=t[y,x]; A=f.sum()*1e-4; hub=np.zeros(d.shape,bool)
    for a,b,_ in places(np.asarray(raw).astype(np.uint8)): hub|=np.hypot(yy-a,xx-b)<20
    out=[]
    for L in (80,120,160):
        u=np.arange(-L/2,L/2+1,10.)/10; twin=np.zeros(len(y),bool)
        for side in (-1,1):
            best=np.zeros(len(y))
            for away in (3.,4.,5.,6.):
                py,px=y+side*away*np.cos(th),x-side*away*np.sin(th); v=nd.map_coordinates(g,[(py[:,None]+u*np.sin(th)[:,None]).ravel(),(px[:,None]+u*np.cos(th)[:,None]).ravel()],order=1).reshape(len(y),-1); own=nd.map_coordinates(g,[(y[:,None]+u*np.sin(th)[:,None]).ravel(),(x[:,None]+u*np.cos(th)[:,None]).ravel()],order=1).reshape(len(y),-1); mid=nd.map_coordinates(g,[(y[:,None]+side*away/2*np.cos(th)[:,None]+u*np.sin(th)[:,None]).ravel(),(x[:,None]-side*away/2*np.sin(th)[:,None]+u*np.cos(th)[:,None]).ravel()],order=1).reshape(len(y),-1)
                k=(np.percentile(v,25,axis=1)>1.2)&(np.percentile(own,25,axis=1)>1.2)&(np.median(mid,axis=1)<.75*np.minimum(np.median(v,axis=1),np.median(own,axis=1))); twin|=k
        out+=[twin.sum()*.01/A,(twin&hub[y,x]).sum()*.01/((hub&f).sum()*1e-4)]
    c=[]
    for S in (100,150,200):
        k=S/10/2.35; a,b,n=(nd.gaussian_filter(q,k) for q in (l*np.cos(2*t),l*np.sin(2*t),l)); co=np.hypot(a,b)/np.maximum(n,1e-9); c+=[np.average(co[f],weights=n[f])]
    return out+c
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("prints",list(np.mean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.mean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    print("bright twins over  80 um: field, hubs | 120 um       | 160 um       || evenness of directions over 100 150 200 um"); [print(q.ljust(14)+" | ".join(f"{r[2*i]:6.2f} {r[2*i+1]:6.2f}" for i in range(3))+"  || "+" ".join(f"{v:.3f}" for v in r[6:])) for q,r in R]
