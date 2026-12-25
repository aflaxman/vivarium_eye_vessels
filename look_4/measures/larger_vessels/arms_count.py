"""How many lines cross circles about the strongest gathering points of a deep picture, those that run within 35 degrees of the way to the point (radial) and all, how far apart, and how bright the radial ones are over the mean of the field: python arms_count.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np, warnings
warnings.filterwarnings("ignore")
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from stars_now import tensor, score, CORNER, yy, xx
RR=(50,80,110,150,200); TOP=6
def row(d,least=.0,apart=45):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(o>200)&(E>=22)&~nd.binary_dilation(CORNER,iterations=22); w=d[(o>300)&~CORNER].mean(); g=d/w; l,t=tensor(g); s=np.where(f,score(l*(o>0),t,20,160),-1); P=[]
    while len(P)<TOP and s.max()>least:
        a,b=np.unravel_index(s.argmax(),s.shape); c=nd.gaussian_filter(g,2.0)[a-4:a+5,b-4:b+5]; q=np.unravel_index(c.argmax(),c.shape); P.append((a-4+q[0],b-4+q[1])); s=np.where(np.hypot(yy-a,xx-b)<apart,-1,s)
    out=np.zeros((len(RR),5)); n=0
    for y0,x0 in P:
        for j,r in enumerate(RR):
            k=max(int(2*np.pi*r/3),60); th=np.arange(k)*2*np.pi/k; y,x=y0+r/10*np.sin(th),x0+r/10*np.cos(th); v=nd.map_coordinates(l,[y,x],order=1,mode="nearest"); u=nd.map_coordinates(nd.gaussian_filter(g,.6),[y,x],order=1,mode="nearest")
            tt=t[np.clip(np.rint(y).astype(int),0,299),np.clip(np.rint(x).astype(int),0,299)]; rad=np.abs(np.cos(tt-th))>np.cos(np.radians(35)); vs=nd.gaussian_filter1d(v,1.0,mode="wrap"); peak=(vs>=np.roll(vs,1))&(vs>np.roll(vs,-1))&(vs>.25*np.percentile(l[o>300],97)); out[j]+=[(peak&rad).sum(),peak.sum(),u[peak&rad].sum(),u[peak&~rad].sum(),(peak&~rad).sum()]
        n+=1
    return np.c_[out[:,0]/n,out[:,1]/n,out[:,2]/np.maximum(out[:,0],1),out[:,3]/np.maximum(out[:,4],1)]
if __name__=="__main__":
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"))]) for q in ("sacconi","singer","terheyden","zheng")]; V.append(("published",[v[0] for _,v in V]))
    for a in sys.argv[1:]: q,p,e=a.split(":"); V.append((q,[row(get(p.replace("*",x))) for x in e.split(",")]))
    heads=("radial arms on a circle","all lines on it","brightness of the radial ones","of the others"); print(" "*11+" | ".join(h.ljust(34) for h in heads)); print(" "*11+" | ".join(" ".join(f"{r:6d}" for r in RR) for _ in heads))
    for q,v in V: z=np.mean(v,0); print(q.ljust(11)+" | ".join(" ".join(f"{u:6.2f}" for u in z[:,i]) for i in range(4)))
