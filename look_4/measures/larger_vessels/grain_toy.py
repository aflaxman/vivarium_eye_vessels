"""The grain by itself: normal noise with the correlation and the background correction of the camera, as a print; how line-like it is against its surrogates. python grain_toy.py"""
import sys; sys.argv=["x"]; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from grain_lines import bank, feats, surrogate
from numbers14 import as_print
B=bank(100); yy,xx=np.mgrid[:100,:100]; k=np.hypot(yy-50,xx-50)<=46
def pic(rng,cf,cs,a,s,off=-.010,sc=.037,white=.261,post=0.,most=.8,fine=1):
    n=300*fine; x=rng.standard_normal((n,n)); x=nd.gaussian_filter(x,(cs*fine,cf*fine),mode="wrap"); x/=x.std(); x=x[fine//2::fine,fine//2::fine] if fine>1 else x
    v=np.maximum(off+sc*x+.03,0) if False else off+sc*x; v=np.maximum(v,0.) if clipfirst else v
    v=np.maximum(v-a*nd.gaussian_filter(np.minimum(v,most),s),0.); v=nd.gaussian_filter(v,post) if post else v; return as_print(np.round(255*np.clip(v/white,0,1)).astype(np.uint8))[100:200,100:200].astype(float)
clipfirst=True
print("corr fast slow, background share sigma px, smoothing after | greys 50 75 90 95 99 | one direction (26) less its surrogates' in their spreads, goes on 30 beside 30 (36) | correlation at 10, 20 um")
for cf,cs,a,s,post,first in ((.64,.55,.82,1.39,0,True),(.64,.55,.82,1.39,0,False),(.8,.8,.82,1.39,0,True),(1.,1.,.82,1.39,0,True),(1.2,1.2,.82,1.39,0,True),(1.,1.,.9,2.,0,True),(.64,.55,.694,.961,0,True),(.8,.62,.694,.961,0,True),(1.,1.,.694,.961,0,True),(.64,.55,.82,1.39,.5,True),(.64,.55,.82,1.39,.7,True),(.8,.8,.95,1.6,.5,True)):
    clipfirst=first; R=[]
    for q in range(5):
        rng=np.random.default_rng(q); h=pic(rng,cf,cs,a,s,post=post); f=lambda z: feats(np.where(k,z-z[k].mean(),0.),k,B); v=f(h); S=np.array([f(surrogate(h,k,rng)) for _ in range(6)]); z=(v-S.mean(0))/S.std(0,ddof=1); g=h[k]; c=lambda i: float(np.corrcoef(h[:,:-i].ravel(),h[:,i:].ravel())[0,1]); R.append([*(np.percentile(g,p)/60. for p in (50,75,90,95,99)),z[3],z[9],v[3],v[6],v[8],c(1),c(2)])
    R=np.mean(R,0); print(f"{cf:.2f} {cs:.2f} {a:.2f} {s:.2f} {post:.1f} {'cut' if first else 'not cut'} | "+" ".join(f"{x:.2f}" for x in R[:5])+f" | {R[5]:5.1f} {R[6]:5.1f} direct {R[7]:.3f} along {R[8]:.2f} beside {R[9]:.2f} | {R[10]:.2f} {R[11]:.2f}")
