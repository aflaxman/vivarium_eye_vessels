"""How far a line of a deep picture can be followed: from every ridge pixel of a class of brightness a walker goes along the line in steps of 10 um, at each step to the brightest of the ways within 35 degrees; how bright it is after 50 to 300 um (over the mean of the field), and how far it gets before two steps in a row lie below a level: python follow.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np, warnings
warnings.filterwarnings("ignore")
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from bed_knows import ridges
from stars_now import CORNER, yy, xx
STEPS=40
def walk(g,l,t,y,x,th):
    """g along the way of walkers from (y,x) in the direction th"""
    n=len(y); out=np.zeros((n,STEPS+1)); out[:,0]=nd.map_coordinates(g,[y,x],order=1,mode="nearest"); A=np.radians(np.array([-35,-23,-12,0,12,23,35])); y,x,th=y.copy(),x.copy(),th.copy(); Y=[y.copy()]; X=[x.copy()]
    for k in range(STEPS):
        a=th[:,None]+A[None]; ny,nx=y[:,None]+np.sin(a),x[:,None]+np.cos(a); v=nd.map_coordinates(l,[ny,nx],order=1,mode="constant")-.12*np.abs(A)[None]*l.std(); i=v.argmax(1); r=np.arange(n); y,x,th=ny[r,i],nx[r,i],.6*th+.4*a[r,i]+0; out[:,k+1]=nd.map_coordinates(g,[y,x],order=1,mode="constant"); Y.append(y.copy()); X.append(x.copy())
    return out,np.array(Y),np.array(X)
def row(d,seed=0):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); w=d[(o>300)&~CORNER].mean(); g=nd.gaussian_filter(d/w,.6); R,l,t=ridges(d/w); f=R&(o>250)&(E>5)&~CORNER; y,x=np.nonzero(f); v=g[f]; q=np.percentile(v,(20,50,80,95)); res=[]
    for lo,hi in ((q[0],q[1]),(q[1],q[2]),(q[2],q[3]),(q[3],1e9)):
        k=(v>=lo)&(v<hi); a,Y,X=walk(g,l,t,y[k].astype(float),x[k].astype(float),t[f][k]); b,_,_=walk(g,l,t,y[k].astype(float),x[k].astype(float),t[f][k]+np.pi)
        dark=.62*np.median(v); low=lambda z:(z[:,1:]<dark)&(np.roll(z[:,1:],-1,1)<dark); far=lambda z:np.where(low(z)[:,:-1].any(1),low(z)[:,:-1].argmax(1),STEPS)*10
        L=far(a)+far(b); res+=[np.median(L),np.percentile(L,80),(L>=300).mean(),*(np.r_[a[:,s],b[:,s]].mean()/np.r_[a[:,0]].mean() for s in (5,10,20))]
    return np.array(res)
if __name__=="__main__":
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"))]) for q in ("sacconi","singer","terheyden","zheng")]; V.append(("published",[v[0] for _,v in V]))
    for a in sys.argv[1:]: q,p,e=a.split(":"); V.append((q,[row(get(p.replace("*",x))) for x in e.split(",")]))
    print("classes of brightness at the start: 20-50, 50-80, 80-95, above 95 %; each: length median, 80 %, share of 300 um and more, brightness after 50, 100, 200 um over that at the start")
    for q,v in V: z=np.mean(v,0); print(q.ljust(11)+" | ".join(f"{z[i]:4.0f} {z[i+1]:4.0f} {z[i+2]:4.2f} "+" ".join(f"{u:4.2f}" for u in z[i+3:i+6]) for i in (0,6,12,18)))
