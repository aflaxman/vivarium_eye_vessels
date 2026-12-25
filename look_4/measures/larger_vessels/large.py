"""Power of a deep picture at large wavelengths, over the square of the mean of the field: the field outside 200 um from the rim, without the corner; windows of Hann tapers. Bands 100 to 1200 um. The part that follows the superficial picture: coherence with it in the same bands. python large.py NAME=SUP|DEEP ..."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); B=((100,140),(140,200),(200,280),(280,400),(400,600),(600,1000))
def field(d): m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); return (~CORNER)&(r>200)&(E>=8)
def bands(sup,deep):
    f=field(np.asarray(deep,float)); w=nd.gaussian_filter(nd.binary_erosion(f,iterations=6).astype(float),5.)*f; F=[]
    for a in (deep,sup):
        a=np.asarray(a,float); g=a/a[f].mean(); z=g-1; z=z-(z*w).sum()/w.sum(); x=np.fft.fft2(np.pad(z*w,150)); F.append(x)
    n=600; fy,fx=np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n),indexing="ij"); wl=10./np.maximum(np.hypot(fy,fx),1e-9); norm=(w**2).sum()*n*n; out=[]
    for lo,hi in B:
        k=(wl>=lo)&(wl<hi); p=(abs(F[0][k])**2).sum()/norm; q=(abs(F[1][k])**2).sum()/norm; c=(F[0][k]*np.conj(F[1][k])).sum().real/norm; out+=[p,c/np.sqrt(p*q)]
    return np.array(out)
if __name__=="__main__":
    print("spread (root of power, of the mean) by band "+" ".join(f"{a}-{b}" for a,b in B)+" | goes with the superficial picture (r) in the same bands"); G={}
    for a in sys.argv[1:]: q,p=a.split("="); s,d=p.split("|"); v=bands(np.nan_to_num(get(s)),get(d)); G.setdefault(q.split("_")[0],[]).append(v); print(f"{q:14s} "+" ".join(f"{np.sqrt(x):.3f}" for x in v[::2])+" | "+" ".join(f"{x:5.2f}" for x in v[1::2]))
    for q,v in G.items(): v=np.mean(v,0); print(f"mean {q:9s} "+" ".join(f"{np.sqrt(x):.3f}" for x in v[::2])+" | "+" ".join(f"{x:5.2f}" for x in v[1::2]))
