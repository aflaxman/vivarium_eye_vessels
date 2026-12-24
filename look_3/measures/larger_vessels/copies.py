"""Do fine upper vessels leave faint copies in the deep picture? Correlation and slope of the fine structure of both pictures, by shift; in the dark middle under an upper bed, and over the deep bed."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from deep_more import PAIRS
np.set_printoptions(linewidth=220,suppress=True)
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<48)&(xx<48); edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); OK=(np.hypot(yy-150,xx-150)>75)&~CORNER
def corr(a,b,k): x,y=a[k]-a[k].mean(),b[k]-b[k].mean(); return (x*y).mean()/np.sqrt((x*x).mean()*(y*y).mean()),(x*y).mean()/(x*x).mean()
def row(u,d):
    m,um=middle(d/255.); t=nd.distance_transform_edt(m)*um; rim=nd.distance_transform_edt(~m)*um; U=u/np.percentile(u[OK],99.5); D=d/np.percentile(d,99.5); V=nd.gaussian_filter(U,5.0); V=V/np.median(V[OK]); f=lambda q: nd.gaussian_filter(q,.7)-nd.gaussian_filter(q,2.5); a,b=f(U),f(D); o={}
    for n,k in (("in the dark middle under a bed",(t>25)&(V>.5)),("in the dark middle, none above",(t>25)&(V<.35)),("over the deep bed, 0-300 um from the rim",(rim>20)&(rim<300)&~CORNER&(edge>8)),("farther out",(rim>=300)&~CORNER&(edge>8))):
        best=max(((corr(np.roll(a,(i,j),(0,1)),b,k)[0],i,j) for i in range(-4,5) for j in range(-4,5)),key=lambda q:q[0]); far=[corr(np.roll(a,(i,j),(0,1)),b,k)[0] for i,j in ((9,0),(-9,0),(0,9),(0,-9),(7,7),(-7,7),(12,4),(-4,12))]
        r0,s0=corr(a,b,k); s=corr(np.roll(a,best[1:],(0,1)),b,k)[1]; o[n]=[r0,s0,best[0],best[1],best[2],s,np.std(far)]
    return o
if __name__=="__main__":
    P={n:row(get(C+u),get(C+d)) for n,(u,d) in PAIRS.items()}; G={}
    for g in sys.argv[1:]: f,e=g.split(":"); G[f.split("/")[1][:9]]=[row(get(f.replace("*",x)),get(f.replace("*",x+"_deep"))) for x in e.split(",")]
    print("corr at 0, slope at 0, best corr within 4 px, its shift down and right, slope there, spread of corr at far shifts")
    for q in P["sacconi"]:
        print(q); [print("   ",n.ljust(10),np.round(r[q],3)) for n,r in P.items()]
        for n,v in G.items(): b=np.array([r[q] for r in v],float); print("    "+n.ljust(10),np.round(np.nanmean(b,0),3))
