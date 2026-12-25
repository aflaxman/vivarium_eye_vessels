import sys,numpy as np; from sheaves import *
def tails(a):
    z,w=field(a); m=np.abs(z)+1e-9; out=[]
    for s in (6,10,15):
        ww=nd.gaussian_filter(np.where(w,m,0.),s)+1e-9; r=nd.gaussian_filter(np.where(w,z.real,0.),s); i=nd.gaussian_filter(np.where(w,z.imag,0.),s); k=np.hypot(r,i)/ww; out+=list(np.percentile(k[w],[50,90,98]))
    return out
print("%-24s"%"coherence in a window of"+"   sd 60 um: 50 90 98 %     100 um              150 um")
for f in [C+x+".png" for x in ("sacconi","singer","terheyden","zheng","kawai")]+sys.argv[1:]: print("%-24s"%f.split("/")[-1].replace("_deep.png","")+" ".join("%6.2f"%v for v in tails(load(f))))
