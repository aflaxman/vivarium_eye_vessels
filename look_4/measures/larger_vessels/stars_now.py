"""The gathering points of a deep picture: where lines run towards one point, how many there are, how strongly the lines about them run towards them by distance, and how bright these lines are. python stars_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from scipy.signal import fftconvolve
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); R=((20,50),(50,80),(80,120),(120,160),(160,200),(200,250),(250,300),(300,360),(360,450))
def tensor(d,s=1.2):
    H=[nd.gaussian_filter(d,s,order=q) for q in ((2,0),(1,1),(0,2))]; r=np.sqrt((H[0]-H[2])**2+4*H[1]**2); l=np.maximum(-(H[0]+H[2]-r)/2,0); t=.5*np.arctan2(2*H[1],H[2]-H[0]); vx,vy=np.cos(t),np.sin(t); b1=H[2]*vx**2+2*H[1]*vx*vy+H[0]*vy**2; b2=H[2]*vy**2-2*H[1]*vx*vy+H[0]*vx**2; t=np.where(b1<=b2,t+np.pi/2,t); return l,t   # strength; direction of the line (from +x to +y)
def score(l,t,a,b):
    n=int(np.ceil(b/10)); v,u=np.mgrid[-n:n+1,-n:n+1]; r=np.hypot(v,u)*10; k=((r>=a)&(r<b)).astype(float); th=np.arctan2(v,u); num=fftconvolve(l*np.cos(2*t),(k*np.cos(2*th))[::-1,::-1],"same")+fftconvolve(l*np.sin(2*t),(k*np.sin(2*th))[::-1,::-1],"same"); den=fftconvolve(l,k,"same"); return num/np.maximum(den,1e-9)   # mean of cos 2(line - way to the point)
def row(d,least=.30,apart=22):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(o>60)&(E>8)&~CORNER; w=d[(o>300)&~CORNER].mean(); d=d/w; l,t=tensor(d); s=score(l*(o>0),t,20,160); s=np.where(f,s,-1); top=(s==nd.maximum_filter(s,2*apart+1))&(s>least); y,x=np.nonzero(top); area=f.sum()*1e-4
    order=np.argsort(-s[y,x]); y,x=y[order],x[order]; P=np.array([[score_at(l,t,o,a,x0,y0) for a in R] for y0,x0 in zip(y,x)]).reshape(len(y),len(R),2); c=nd.gaussian_filter(d,2.0); q=s[f]
    return dict(a=len(y)/area,strong=(s[y,x]>.42).sum()/area,mean=s[y,x].mean(),along=np.nanmean(P[:,:,0],0),bright=np.nanmean(P[:,:,1],0),centre=np.mean([c[max(0,a-3):a+4,max(0,b-3):b+4].max() for a,b in zip(y,x)]),sd=np.percentile(q,(50,75,90,95,99)))
def score_at(l,t,o,ab,x0,y0):
    dy,dx=yy-y0,xx-x0; r=np.hypot(dy,dx)*10; k=(r>=ab[0])&(r<ab[1])&(o>0)&~CORNER; th=np.arctan2(dy,dx); L=l[k]; return (L*np.cos(2*(t[k]-th[k]))).sum()/max(L.sum(),1e-9), L.mean()
if __name__=="__main__":
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"))]) for q in ("sacconi","singer","terheyden","zheng")]
    for a in sys.argv[1:]: q,p,e=a.split(":"); V.append((q,[row(get(p.replace("*",x))) for x in e.split(",")]))
    print("            points a mm2 (all, strong)  mean score  brightness at the point | percentiles of the score 50 75 90 95 99")
    for q,v in V: print(q.ljust(11)+f"{np.mean([r['a'] for r in v]):6.2f} {np.mean([r['strong'] for r in v]):6.2f} {np.mean([r['mean'] for r in v]):8.3f} {np.mean([r['centre'] for r in v]):8.2f}   | "+" ".join(f"{z:6.3f}" for z in np.mean([r['sd'] for r in v],0)))
    print("lines towards the point (1 all, 0 by chance), by distance\n            "+" ".join(f"{a}-{b}".rjust(8) for a,b in R)); [print(q.ljust(11)+" ".join(f"{z:8.3f}" for z in np.mean([r['along'] for r in v],0))) for q,v in V]
    print("strength of the lines, by distance"); [print(q.ljust(11)+" ".join(f"{z:8.3f}" for z in np.mean([r['bright'] for r in v],0))) for q,v in V]
