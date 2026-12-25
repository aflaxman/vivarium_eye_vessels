"""The mean profile across the brightest ridges of the outer field, over the mean of the field, at 0 5 10 ... 80 um; all of them, and those farther than 60 um from a meeting of ridges: python flank_now.py NAME:PATTERN ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); O=np.arange(-8,8.01,.5)
def row(d,lo=400,top=.8):
    d=d.astype(float); m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(rim>lo)&(edge>=11); w=d[f].mean()
    H=[nd.gaussian_filter(d,1.0,order=o) for o in ((2,0),(1,1),(0,2))]; r=np.sqrt((H[0]-H[2])**2+4*H[1]**2); l=-(H[0]+H[2]-r)/2; on=thin(l>np.percentile(l[f],70)); n=nd.convolve(on.astype(int),np.ones((3,3)),mode="constant")*on; meet=on&(n>3); away=nd.distance_transform_edt(~meet)*10
    t=.5*np.arctan2(2*H[1],H[0]-H[2]); ny,nx=np.cos(t),np.sin(t); curv=lambda a,b: H[0]*a**2+2*H[1]*a*b+H[2]*b**2; sw=curv(ny,nx)>curv(-nx,ny); ny,nx=np.where(sw,-nx,ny),np.where(sw,ny,nx)
    y,x=np.nonzero(on&f); P=np.array([nd.map_coordinates(d,[y+o*ny[y,x],x+o*nx[y,x]],order=1,mode="nearest") for o in O])/w; c=nd.gaussian_filter(d,.8)[y,x]; hi=c>np.quantile(c,top); out=[]
    for k in (hi, hi&(away[y,x]>40), (~hi)&(c>np.quantile(c,.4))):
        p=P[:,k].mean(1); p=.5*(p+p[::-1])[len(O)//2:]; out+=[*p[::2],k.mean()]
    return out
if __name__=="__main__":
    print("across, um:  "+" ".join(f"{v:5d}" for v in range(0,81,10))+"  share")
    R=[(n,row(get(C+f"/controls_deep/{n}.png"))) for n in ("sacconi","singer","terheyden","zheng")]+[(a.split(":")[0],np.array([row(get(a.split(":")[1].replace("*",e))) for e in ("2001","2005","6001")]).mean(0)) for a in sys.argv[1:]]
    for j,t in enumerate(("brightest fifth","brightest fifth, 40 um and more from a meeting","second and third fifth")):
        print(t); [print("  "+n.ljust(11)+" ".join(f"{v:5.2f}" for v in r[j*10:j*10+10])) for n,r in R]
