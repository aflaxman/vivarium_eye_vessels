"""Mean profile across the ridges of the outer field, by the height of the ridge (fifths), and how the brightness of neighbours and along a line goes together: python widths_now.py NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); O=np.arange(-6,6.01,.5)
def row(d,lo=400):
    d=d.astype(float); m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(rim>lo)&(edge>=9); w=d[f].mean()
    H=[nd.gaussian_filter(d,1.0,order=o) for o in ((2,0),(1,1),(0,2))]; r=np.sqrt((H[0]-H[2])**2+4*H[1]**2); l=-(H[0]+H[2]-r)/2; on=thin(l>np.percentile(l[f],70))&f
    # normal: direction of the largest negative second derivative
    t=.5*np.arctan2(2*H[1],H[0]-H[2]); ny,nx=np.cos(t),np.sin(t)   # axis of the largest eigenvalue
    curv=lambda ny,nx: H[0]*ny**2+2*H[1]*ny*nx+H[2]*nx**2
    sw=curv(ny,nx)>curv(-nx,ny); ny,nx=np.where(sw,-nx,ny),np.where(sw,ny,nx)
    y,x=np.nonzero(on); P=np.array([nd.map_coordinates(d,[y+o*ny[y,x],x+o*nx[y,x]],order=1,mode="nearest") for o in O])/w; c=P[len(O)//2]; q=np.argsort(np.argsort(c))*5//len(c); out=[]
    for k in (0,2,4):
        p=P[:,q==k].mean(1); p=.5*(p+p[::-1]); top,base=p.max(),p.min(); h=len(O)//2; half=(top+base)/2; g=np.interp(-half,-p[h:],O[h:]) if False else None
        s=p[h:]; j=np.argmax(s<half); wid=2*(O[h:][j-1]+(s[j-1]-half)/(s[j-1]-s[j])*.5) if j>0 else np.nan; far=np.argmin(p[h:]); out+=[top,base,wid*10,O[h:][far]*10]
    # correlation of the height with that of the ridge 40 um away along the line, and with the neighbours aside
    g=nd.gaussian_filter(d,.8); G=np.where(on,g,np.nan); val=g[y,x]
    along=[np.corrcoef(val,nd.map_coordinates(nd.maximum_filter(np.where(on,g,0),3),[y+s*o*nx[y,x]*-1,x+s*o*ny[y,x]],order=0))[0,1] for o in (4,8) for s in (1,)]
    ti=nd.gaussian_filter((g/w-1)**2,12); lm=nd.gaussian_filter(g/w,12); out+=[*along, lm[f].std(), (np.sqrt(np.maximum(ti,0)))[f].std()]
    return out
if __name__=="__main__":
    print(" "*12+"lowest fifth: top floor width far | middle fifth | highest fifth | along 40 80 um | local mean sd, local contrast sd")
    s=lambda r: " | ".join(" ".join(f"{v:5.2f}" if i%4<2 else f"{v:5.1f}" for i,v in enumerate(r[j:j+4])) for j in (0,4,8))+" | "+" ".join(f"{v:5.2f}" for v in r[12:14])+" | "+" ".join(f"{v:5.3f}" for v in r[14:])
    for n in ("sacconi","singer","terheyden","zheng"): print(n.ljust(12)+s(row(get(C+f"/controls_deep/{n}.png"))))
    for a in sys.argv[1:]: n,p=a.split(":"); print(n.ljust(12)+s(np.array([row(get(p.replace("*",e))) for e in ("2001","2005","6001")]).mean(0)))
