"""How unequal the lines of a deep picture are: heights of its ridges (local maxima across a line) in the outer field, over their median; and how long the bright and the faint ones run."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize, thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def ridges(d,s=.8):
    g=nd.gaussian_filter(d.astype(float),s); H=[nd.gaussian_filter(d.astype(float),1.0,order=o) for o in ((2,0),(1,1),(0,2))]
    l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; return g, l
def row(d,lo=400,hi=2000):
    m,um=middle(d/255.); rim=nd.distance_transform_edt(~m)*um; edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(rim>lo)&(rim<=hi)&(edge>=5)
    g,l=ridges(d); on=thin(l>np.percentile(l[f],70)); k=on&f; h=g[k]; q=np.percentile(h,[5,10,25,50,75,90,95,99]); mean=d[f].mean()
    out=[*(q/q[3]), q[3]/mean, k.sum()*.01/(f.sum()*1e-4)]
    # runs: connected pieces of the thinned ridges, cut at junctions, their mean height and length
    n=nd.convolve(on.astype(int),np.ones((3,3)),mode="constant")*on; seg=on&(n<=3); lab,c=nd.label(seg,np.ones((3,3))); ids=np.arange(1,c+1); L=nd.sum(seg,lab,ids)*10; M=nd.mean(g,lab,ids); inside=nd.mean(f,lab,ids)>.5; L,M=L[inside],M[inside]; t=np.percentile(M,[50,80])
    out+= [np.average(L[M<=t[0]],weights=L[M<=t[0]]), np.average(L[M>t[1]],weights=L[M>t[1]]), (g[f]<.35*mean).mean(), g[f&~nd.binary_dilation(on)].mean()/mean]
    # how the height changes along a run: sd of g within a run over its mean, weighted by length
    sd=nd.standard_deviation(g,lab,ids)[inside]; long_=L>=60; out+=[np.average(sd[long_]/M[long_],weights=L[long_])]
    return out
NAMES=["h5","h10","h25","h50","h75","h90","h95","h99","median/mean","mm a mm2","run faint","run bright","share dark","gap grey","sd along"]
if __name__=="__main__":
    np.set_printoptions(linewidth=220,suppress=True); print(" "*12+" ".join(n[:7].rjust(7) for n in NAMES))
    for n in ("sacconi","singer","terheyden","zheng"): print(n.ljust(12)+" ".join(f"{v:7.2f}" for v in row(get(C+f"/controls_deep/{n}.png"))))
    for g in sys.argv[1:]:
        f,e=g.split(":"); r=np.array([row(get(f.replace("*",x))) for x in e.split(",")]); print(f.split("/")[1][:11].ljust(12)+" ".join(f"{v:7.2f}" for v in r.mean(0)))
