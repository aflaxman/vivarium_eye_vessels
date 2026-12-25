"""The bright lines of a deep picture: walkers go 150 um either way along the line from the ridge pixels of the brightest 5 % (and of the 50 to 80 % class): chord over arc of the 300 um, how even the brightness is along them (sd over mean, after a bell of 20 um), how high the mean of the way is over the mean of the ridges, the share of ways that stay above 1.3 of it, and the turn of the way over 50 um; and how many separate lines there are, a mm2, of at least 300 um that stay above 1.3 times the mean brightness of the ridges but for 30 um: python wires.py NAME:PATTERN:EYES"""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np, warnings
warnings.filterwarnings("ignore")
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from bed_knows import ridges
from follow import walk
from stars_now import CORNER, yy, xx
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); w=d[(o>300)&~CORNER].mean(); g=nd.gaussian_filter(d/w,.6); R,l,t=ridges(d/w); f=R&(o>200)&(E>=17)&~CORNER; y,x=np.nonzero(f); v=g[f]; q=np.percentile(v,(50,80,95)); mean=v.mean(); out=[]
    for lo,hi in ((q[2],1e9),(q[0],q[1])):
        k=(v>=lo)&(v<hi); a,Ya,Xa=walk(g,l,t,y[k].astype(float),x[k].astype(float),t[f][k]); b,Yb,Xb=walk(g,l,t,y[k].astype(float),x[k].astype(float),t[f][k]+np.pi)
        G=np.c_[b[:,15:0:-1],a[:,:16]]; Y=np.r_[Yb[15:0:-1],Ya[:16]].T; X=np.r_[Xb[15:0:-1],Xa[:16]].T; s=nd.gaussian_filter1d(G,1.0,axis=1); chord=np.hypot(Y[:,-1]-Y[:,0],X[:,-1]-X[:,0])/30.; way=np.arctan2(Y[:,5:]-Y[:,:-5],X[:,5:]-X[:,:-5]); turn=np.degrees(np.abs((way[:,5:]-way[:,:-5]+np.pi)%(2*np.pi)-np.pi)).mean()
        out+=[chord.mean(),(chord>.93).mean(),np.median(s.std(1)/s.mean(1)),np.percentile(s.std(1)/s.mean(1),20),np.median(s.mean(1))/mean,(s.min(1)>1.0*mean).mean(),((s.min(1)>1.0*mean)&(chord>.93)).mean(),turn]
    return np.array(out)
if __name__=="__main__":
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"))]) for q in ("sacconi","singer","terheyden","zheng")]; V.append(("published",[v[0] for _,v in V]))
    for a in sys.argv[1:]: q,p,e=a.split(":"); V.append((q,[row(get(p.replace("*",x))) for x in e.split(",")]))
    print("from the brightest 5 %: chord/arc, share straight (>.93), unevenness median, its 20 %, mean brightness of the way, share that never falls below the mean, that and straight, turn deg | the same from the 50-80 % class")
    for q,v in V: z=np.mean(v,0); print(q.ljust(11)+" ".join(f"{u:6.3f}" for u in z[:8])+" | "+" ".join(f"{u:6.3f}" for u in z[8:]))
