"""How ordered the lines of a deep picture are from place to place (outer field): percentiles of the evenness of directions over 150, 250 and 400 um, plain and turned towards the nearest centre of a fan (order about a point); the junctions and ends of the ridges a mm of ridge at two levels; and how unlike the brightness of neighbouring ridges is. python order_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
from stars_now import tensor, CORNER, xx, yy
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>300)&(E>=8); w=d[f].mean(); g=nd.gaussian_filter(d,.8)/w; l,t=tensor(d/w,1.0); o=[]
    for S in (150,250,400):
        k=S/10/2.35; a,b,n=(nd.gaussian_filter(q,k) for q in (l*np.cos(2*t),l*np.sin(2*t),l)); co=np.hypot(a,b)/np.maximum(n,1e-9); f2=f&(E>=S/20); o+=list(np.percentile(co[f2],(50,75,90,97)))
    H=[nd.gaussian_filter(d/w,1.0,order=q) for q in ((2,0),(1,1),(0,2))]; s=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2
    for lev in (.10,.25):
        on=thin(s>lev)&f; n=nd.convolve(on.astype(int),np.ones((3,3)),mode="constant")-1; J=on&(n>=3); lab,j=nd.label(J,np.ones((3,3))); e=(on&(n==1)).sum(); L=on.sum()*.01; seg=on&~nd.binary_dilation(J,np.ones((3,3))); lb,c=nd.label(seg,np.ones((3,3))); z=nd.sum(seg,lb,np.arange(1,c+1))*10; o+=[L/(f.sum()*1e-4),j/L,e/L,np.average(z,weights=z)]
    on=thin(s>.05)&f; y,x=np.nonzero(on); th=t[y,x]; v0=g[y,x]; best=[]
    for side in (-1,1):
        V=np.stack([nd.map_coordinates(np.where(on,g,0),[y+side*q*np.cos(th),x-side*q*np.sin(th)],order=0) for q in np.arange(2.5,8,.5)]); hit=V>0; first=np.where(hit.any(0),V[np.argmax(hit,0),np.arange(len(y))],np.nan); best.append(np.abs(np.log(first/v0)))
    o+=[np.nanmedian(np.concatenate(best)),np.log(v0).std()]
    return o
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("prints",list(np.mean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.mean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    print("evenness of directions, percentiles 50 75 90 97 over 150 um | 250 um | 400 um || ridges > .10: mm a mm2, junctions a mm, ends a mm, mean run um | > .25 the same || neighbours' brightness apart, spread")
    for q,r in R: print(q.ljust(10)+" | ".join(" ".join(f"{v:.3f}" for v in r[4*i:4*i+4]) for i in range(3))+" || "+" | ".join(f"{r[12+4*i]:5.1f} {r[13+4*i]:5.2f} {r[14+4*i]:5.2f} {r[15+4*i]:5.0f}" for i in range(2))+f" || {r[20]:.3f} {r[21]:.3f}")
