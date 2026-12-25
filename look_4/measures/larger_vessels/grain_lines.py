"""Whether the grain inside the dark middle has lines in it: with oriented filters of 26, 36 and 52 um, how the strength of a direction goes on along itself (30, 60 um) and beside itself (30 um), how much one direction there is at a place, and how directions 30 and 90 degrees apart go together; the same for a surrogate with the same spectrum and the same greys but random phases (ten each). python grain_lines.py NAME=PICTURE ..."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
O=6
def bank(n,W=(26.,36.,52.)):
    fy,fx=np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n),indexing="ij"); fr=np.hypot(fy,fx); fa=np.arctan2(fy,fx); B=[]
    for w in W:
        rad=np.exp(-.5*(np.log(np.maximum(fr,1e-9)*w/10.)/.30)**2); rad[0,0]=0
        for o in range(O): d=np.angle(np.exp(1j*(fa-np.pi*o/O))); B.append(rad*np.exp(-.5*(d/np.radians(17.))**2))
    return B
def feats(g,f,B):
    F=np.fft.fft2(g); c=[np.abs(np.fft.ifft2(F*b)) for b in B]; at=lambda a,dy,dx: nd.shift(a,(-dy,-dx),order=1,mode="constant"); corr=lambda a,b,k: float(np.corrcoef(a[k],b[k])[0,1]); out=[]
    for s in range(len(B)//O):
        M=c[s*O:(s+1)*O]; S=np.sqrt(sum(m**2 for m in M)); al,al2,ac=[],[],[]
        for o in range(O):
            a=np.pi*o/O; ny,nx=np.sin(a),np.cos(a); ty,tx=np.cos(a),-np.sin(a); er=nd.binary_erosion(f,iterations=6); al.append(corr(M[o],at(M[o],ty*3,tx*3),er)); al2.append(corr(M[o],at(M[o],ty*6,tx*6),er)); ac.append(corr(M[o],at(M[o],ny*3,nx*3),er))
        q=np.sqrt(np.abs(sum(M[o]**2*np.exp(2j*np.pi*o/O) for o in range(O))))/np.maximum(S,1e-9); out+=[np.mean(al),np.mean(al2),np.mean(ac),float((q*S)[f].sum()/S[f].sum()),np.mean([corr(M[o],M[(o+1)%O],f) for o in range(O)]),np.mean([corr(M[o],M[(o+3)%O],f) for o in range(O)])]
    return np.array(out)
def patch(p): return patch_of(np.asarray(get(p),float))
def patch_of(d):
    m,um=middle(d/255.); r=nd.distance_transform_edt(m); y,x=np.unravel_index(r.argmax(),r.shape); R=int(min(r.max()-5,46)); yy,xx=np.mgrid[:300,:300]; f=np.hypot(yy-y,xx-x)<=R; a=slice(max(y-50,0),min(y+50,300)),slice(max(x-50,0),min(x+50,300)); g=d[a]; k=f[a]; h=np.zeros((100,100)); kk=np.zeros((100,100),bool); h[:g.shape[0],:g.shape[1]]=g; kk[:g.shape[0],:g.shape[1]]=k; return h,kk,R
def surrogate(h,k,rng):
    # iterated amplitude adjusted: the greys of the patch, its spectrum, random phases
    v=np.sort(h[k]); z=np.where(k,h,0.); A=np.abs(np.fft.fft2(np.where(k,h-h[k].mean(),0.))); x=np.zeros_like(h); x[k]=rng.permutation(h[k])
    for _ in range(40):
        F=np.fft.fft2(np.where(k,x-x[k].mean(),0.)); y=np.real(np.fft.ifft2(A*np.exp(1j*np.angle(F)))); q=np.zeros_like(h); o=np.argsort(np.argsort(y[k])); q[k]=v[o]; x=q
    return x
if __name__=="__main__":
    B=bank(100); print("filters of 26, 36, 52 um: goes on 30, 60 um, beside 30 um, one direction, with 30 deg, with 90 deg; second line: the same less that of its surrogates, in their spreads"); rng=np.random.default_rng(1)
    for a in sys.argv[1:]:
        q,p=a.split("="); h,k,R=patch(p); f=lambda z: feats(np.where(k,z-z[k].mean(),0.),k,B); v=f(h); s=np.array([f(surrogate(h,k,rng)) for _ in range(12)]); z=(v-s.mean(0))/s.std(0,ddof=1); print(f"{q:12s} "+" | ".join(" ".join(f"{x:5.2f}" for x in v[6*i:6*i+6]) for i in range(3))+f"  R {R}"); print(" "*13+" | ".join(" ".join(f"{x:5.1f}" for x in z[6*i:6*i+6]) for i in range(3)))
