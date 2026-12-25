"""Statistics of the texture of the outer field of deep pictures brought to one distribution of greys: oriented band-pass filters (wavelengths 26 to 160 um, 6 directions); how strong, how sparse, how directions go together at a place, how a line goes on along and beside itself, straight and curved, how the strength changes from patch to patch. Prints the features in which versions lie farthest from the prints, in units of the spread between eyes. python tex_now.py OUT.npz NAME:PATTERN:EYES ..."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from greys2 import at_the_tissue
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); W=(26.,36.,52.,76.,110.,160.); O=6; PAD=60
REF=np.clip(np.rint(get(C+"/controls_deep/terheyden.png")),0,255).astype(np.uint8)
n=300+2*PAD; fy,fx=np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n),indexing="ij"); fr=np.hypot(fy,fx); fa=np.arctan2(fy,fx)
def bank():
    B=[]
    for w in W:
        rad=np.exp(-.5*(np.log(np.maximum(fr,1e-9)*w/10.)/.30)**2); rad[0,0]=0
        for o in range(O):
            a=np.pi*o/O; d=np.angle(np.exp(1j*(fa-a))); B.append(rad*np.exp(-.5*(d/np.radians(17.))**2))
    return B
B=bank()
def feats(d):
    d=at_the_tissue(np.clip(np.rint(d),0,255).astype(np.uint8),REF).astype(float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>300)&(E>=8); g=d/d[f].mean()-1; F=np.fft.fft2(np.pad(g,PAD,mode="reflect")); c=[np.fft.ifft2(F*b)[PAD:-PAD,PAD:-PAD] for b in B]; out={}
    def at(a,dy,dx): return nd.shift(a,(-dy,-dx),order=1,mode="nearest")
    corr=lambda a,b,k: float(np.corrcoef(a[k],b[k])[0,1])
    prev=None
    for s,w in enumerate(W):
        M=[np.abs(c[s*O+o]) for o in range(O)]; e=np.array([(q[f]**2).mean() for q in M]); tot=e.sum(); out[f"strength {w:.0f}"]=np.log(tot); out[f"rows over columns {w:.0f}"]=np.log(e[3]/e[0]); out[f"sparse {w:.0f}"]=np.log(np.mean([(q[f]**4).mean()/(q[f]**2).mean()**2 for q in M]))
        for k in (1,2,3): out[f"with {30*k} deg {w:.0f}"]=np.mean([corr(M[o],M[(o+k)%O],f) for o in range(O)])
        for lag in (30,60,100,150,220):
            al,ac,cv=[],[],[]
            for o in range(O):
                a=np.pi*o/O; ny_,nx_=np.sin(a),np.cos(a); ty,tx=np.cos(a),-np.sin(a); L=lag/10.; k=f&(np.abs(at(f.astype(float),ty*L,tx*L)-1)<.01); k2=f&(np.abs(at(f.astype(float),ny_*L,nx_*L)-1)<.01)
                al.append(corr(M[o],at(M[o],ty*L,tx*L),k)); ac.append(corr(M[o],at(M[o],ny_*L,nx_*L),k2)); cv.append(corr(M[o],at(M[(o+1)%O],ty*L,tx*L),k))
            out[f"goes on {lag} um, {w:.0f}"]=np.mean(al); out[f"beside {lag} um, {w:.0f}"]=np.mean(ac); out[f"turns 30 deg in {lag} um, {w:.0f}"]=np.mean(cv)
        S=np.sqrt(sum(q**2 for q in M)); 
        for size in (80,150,300): h=nd.gaussian_filter(S*f,size/20.)/np.maximum(nd.gaussian_filter(f.astype(float),size/20.),.3); out[f"patches of {size} um, {w:.0f}"]=float(np.std(h[f])/np.mean(h[f]))
        q2=np.sqrt(np.abs(sum(M[o]**2*np.exp(2j*np.pi*o/O) for o in range(O))))/np.maximum(S,1e-9); out[f"one direction at a place {w:.0f}"]=float((q2*S)[f].sum()/S[f].sum())
        if prev is not None:
            out[f"with the wider scale {w:.0f}"]=np.mean([corr(prev[0][o],M[o],f) for o in range(O)]); ph=[np.mean(np.real(prev[1][o]*np.conj(prev[1][o])**0*np.exp(1j*0)*prev[1][o]/np.maximum(np.abs(prev[1][o])**2,1e-9))[f]*prev[0][o][f])/prev[0][o][f].mean() for o in range(O)]; out[f"line not edge {W[s-1]:.0f}"]=float(np.mean(ph))
        prev=(M,[c[s*O+o] for o in range(O)])
    for size in (100,200,300): h=nd.gaussian_filter(g*f,size/20.)/np.maximum(nd.gaussian_filter(f.astype(float),size/20.),.3); out[f"mean from patch to patch {size}"]=float(h[f].std())
    # skewness of the band-passed picture without direction
    for s,w in enumerate(W): b=sum(np.real(c[s*O+o]) for o in range(O)); out[f"skew {w:.0f}"]=float(((b[f]-b[f].mean())**3).mean()/b[f].std()**3); out[f"kurtosis {w:.0f}"]=float(((b[f]-b[f].mean())**4).mean()/b[f].std()**4)
    return out
if __name__=="__main__":
    out=sys.argv[1]; R={}
    R["real"]=[feats(get(C+f"/controls_deep/{q}.png")) for q in ("sacconi","singer","terheyden","zheng")]
    for a in sys.argv[2:]: q,p,e=a.split(":"); R[q]=[feats(get(p.replace("*",x))) for x in e.split(",")]
    N=list(R["real"][0]); X={k:np.array([[v[n_] for n_ in N] for v in R[k]]) for k in R}; np.savez(out,names=np.array(N),**X)
    s=np.sqrt(np.mean([X[k].var(0,ddof=1) for k in X],0)); mr=X["real"].mean(0); K=[k for k in X if k!="real"]; Z={k:(X[k].mean(0)-mr)/s for k in K}
    print("spread of the four real eyes about their mean and the versions' distance from it, in units of the common spread"); tot={k:float(np.sqrt((Z[k]**2).mean())) for k in K}; print("root mean square of all",{k:round(v,2) for k,v in tot.items()})
    o=np.argsort(-np.abs(np.mean([Z[k] for k in K],0)))
    print(f"{'feature':38s} {'real':>8s} {'spread':>7s} "+" ".join(f"{k:>7s}" for k in K))
    for i in o[:46]: print(f"{N[i]:38s} {mr[i]:8.3f} {s[i]:7.3f} "+" ".join(f"{Z[k][i]:7.1f}" for k in K))
