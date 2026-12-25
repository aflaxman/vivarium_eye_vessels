"""How evenly lines are spaced and how much they bend: (a) the pair correlation of ridge pixels across the lines (within 35 degrees of the normal, lines within 30 degrees of each other) by their distance, 1 = chance; (b) the gaps to the next line on a cross cut: mean and spread over the mean, share below 25 um and above 70 um; (c) the turn between chords of 30 and 60 um along followed lines (degrees): python spacing.py NAME=PATTERN ..."""
import sys, glob, os, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from haze_get import get, C
from stars_now import tensor, yy, xx, middle, CORNER
from bed_knows import ridges
import follow
B=np.arange(10,161,10)
def row(d,seed=1,n=1500):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(o>150)&(E>=8)&~CORNER; g=d/d[f].mean(); l,t=tensor(g); s=nd.gaussian_filter(g,.8); vx,vy=-np.sin(t),np.cos(t); up=nd.map_coordinates(s,[yy+vy,xx+vx],order=1); dn=nd.map_coordinates(s,[yy-vy,xx-vx],order=1); R=f&(s>=up)&(s>dn)&(l>np.median(l[f])); y,x=np.nonzero(R); r=np.random.default_rng(seed); i=r.permutation(len(y))[:n]; T=t[y,x]
    # (b) from every sampled ridge pixel along its normal on both sides to the next ridge
    gaps=[]
    on=nd.maximum_filter(R,footprint=np.ones((2,2)))
    for sg in (1,-1):
        yy0,xx0=y[i].astype(float),x[i].astype(float); hit=np.full(len(i),np.nan)
        for k in np.arange(1.6,16.,.25):
            py,px=yy0+sg*k*np.cos(T[i]),xx0-sg*k*np.sin(T[i]); q=nd.map_coordinates(R.astype(float),[py,px],order=0,mode="constant"); inside=nd.map_coordinates(f.astype(float),[py,px],order=0,mode="constant")>0; new=np.isnan(hit)&(q>0)&inside; hit[new]=k*10
        gaps.append(hit)
    q=np.concatenate(gaps); q=q[~np.isnan(q)]
    # (a)
    from scipy.spatial import cKDTree
    A=cKDTree(np.c_[y,x]); near=A.query_ball_point(np.c_[y[i],x[i]],B[-1]/10.); I=np.repeat(np.arange(len(i)),[len(q_) for q_ in near]); J=np.concatenate([np.asarray(q_,int) for q_ in near]); dy,dx=(y[i][I]-y[J]).astype(np.float32),(x[i][I]-x[J]).astype(np.float32); D=np.hypot(dy,dx)*10; w=np.arctan2(dy,dx); Ti,Tj=T[i][I],T[J]; off=np.abs(np.angle(np.exp(2j*(w-Ti-np.pi/2)))/2)<np.radians(35); par=np.abs(np.angle(np.exp(2j*(Ti-Tj)))/2)<np.radians(30); h=np.histogram(D[off&par],B)[0]; ar=np.pi*(B[1:]**2-B[:-1]**2)*(70/180.)*1e-6; dens=len(y)/(f.sum()*1e-4); g2=h/(len(i)*dens*ar*(60/180.))
    # (c)
    RR,l2,t2=ridges(g); ff=RR&(o>200)&(E>6)&~CORNER; y2,x2=np.nonzero(ff); v=nd.gaussian_filter(g,.6)[ff]; k=v>np.percentile(v,60); a,Y,X=follow.walk(nd.gaussian_filter(g,.6),l2,t2,y2[k].astype(float),x2[k].astype(float),t2[ff][k]); turn=[]
    ok=(a[:,:13]>.5*np.median(v)).all(1)
    for c in (3,6):
        p=lambda s: (Y[s][ok],X[s][ok]); a0,a1,a2=p(0),p(c),p(2*c); u=np.arctan2(a1[0]-a0[0],a1[1]-a0[1]); w2=np.arctan2(a2[0]-a1[0],a2[1]-a1[1]); turn.append(np.degrees(np.abs(np.angle(np.exp(1j*(w2-u))))).mean())
    chord=np.hypot(Y[12][ok]-Y[0][ok],X[12][ok]-X[0][ok])*10/120.
    return np.r_[g2,q.mean(),q.std()/q.mean(),(q<27).mean(),(q>70).mean(),turn,chord.mean(),dens/100]
def of(p): return row(get(p))
if __name__=="__main__":
    with Pool(int(os.environ.get("WORKERS","3"))) as pool:
        P=np.array(pool.map(of,[C+f"/controls_deep/{q}.png" for q in ("sacconi","singer","terheyden","zheng")])); V={"published":P}
        for a in sys.argv[1:]: n,p=a.split("="); V[n]=np.array(pool.map(of,sorted(glob.glob(p))))
    print("pair correlation across, by distance".ljust(14)," ".join(f"{b:4d}" for b in B[:-1])); 
    for n,v in V.items(): print(n.ljust(14)," ".join(f"{x:4.2f}" for x in v.mean(0)[:len(B)-1]))
    print("  sd published"," ".join(f"{x:4.2f}" for x in P.std(0,ddof=1)[:len(B)-1]))
    print("gap mean, spread/mean, share below 27, above 70 | turn between chords of 30, 60 um | chord over way 120 um | ridge pixels a mm2/100")
    for n,v in V.items(): z=v.mean(0)[len(B)-1:]; e=v.std(0,ddof=1)[len(B)-1:]; print(n.ljust(14),f"{z[0]:5.1f} {z[1]:.3f} {z[2]:.3f} {z[3]:.3f} | {z[4]:5.1f} {z[5]:5.1f} | {z[6]:.3f} | {z[7]:.2f}   sd {e[0]:.1f} {e[1]:.3f} {e[2]:.3f} {e[3]:.3f} | {e[4]:.1f} {e[5]:.1f} | {e[6]:.3f} | {e[7]:.2f}")
