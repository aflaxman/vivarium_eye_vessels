"""The lines of the outer field of a deep picture by their brightness: mm of ridge a mm2 in classes of brightness over the mean of the field, the share of the variance by wavelength, and the greys (percentiles over the mean), beyond 300 um from the rim. python tiers_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); K=(.1,.2,.3,.45,.65,.9,1.3,1.8,2.5,9.); B=(20,28,40,56,80,113,160,226,320,640); Q=(5,10,25,50,75,90,95,99)
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>300)&(E>=6); w=d[f].mean(); g=nd.gaussian_filter(d,.8)/w
    H=[nd.gaussian_filter(d,1.0,order=q) for q in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; on=thin(l>.02*w); lab,c=nd.label(on,np.ones((3,3))); L=nd.sum(on,lab,np.arange(c+1)); on&=L[lab]>=3; A=f.sum()*1e-4
    a=[(on&f&(g>p)&(g<=q)).sum()*.01/A for p,q in zip(K[:-1],K[1:])]
    x=np.where(f,d/w-1,0.)*nd.gaussian_filter(nd.binary_erosion(f,iterations=4).astype(float),3); F=np.abs(np.fft.fft2(x))**2; fr=np.hypot(*np.meshgrid(np.fft.fftfreq(300,.01),np.fft.fftfreq(300,.01),indexing="ij"))*1e-3; wl=1/np.maximum(fr,1e-9); tot=F[(wl>=B[0])&(wl<B[-1])].sum(); s=[F[(wl>=p)&(wl<q)].sum()/tot for p,q in zip(B[:-1],B[1:])]
    v=d[f]/w; return a+[sum(a)]+s+[v.std()]+list(np.percentile(v,Q))
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("prints",list(np.mean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.mean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    n=len(K)-1; b=len(B)-1
    print("mm of ridge a mm2 by brightness, from".ljust(12)); print(" "*12+" ".join(f"{v:6.2f}" for v in K[:-1])+"    all"); [print(q.ljust(12)+" ".join(f"{v:6.2f}" for v in r[:n+1])) for q,r in R]
    print("share of the variance by wavelength (um), from; and the spread"); print(" "*12+" ".join(f"{v:6d}" for v in B[:-1])+"     sd"); [print(q.ljust(12)+" ".join(f"{v:6.3f}" for v in r[n+1:n+1+b])+f" {r[n+1+b]:6.3f}") for q,r in R]
    print("greys, percentiles over the mean"); print(" "*12+" ".join(f"{v:6d}" for v in Q)); [print(q.ljust(12)+" ".join(f"{v:6.2f}" for v in r[n+2+b:])) for q,r in R]
