"""How a line keeps its brightness along its course: ridges of the deep picture followed step by step along their direction; the mean square difference of the brightness (mean of the line = 1) at 10 to 200 um along it, and the share of ridge points whose line goes on so far: python beads.py up|deep NAME=PATTERN ..."""
import sys, glob; from scatter_up import *
import scatter
from scipy.ndimage import map_coordinates as mc
def ridges(d):
    g=nd.gaussian_filter(d,1.0); gy,gx=np.gradient(g); gyy,gyx=np.gradient(gy); gxy,gxx=np.gradient(gx); t=np.sqrt(((gxx-gyy)/2)**2+gxy**2); l=(gxx+gyy)/2-t; ang=.5*np.arctan2(2*gxy,gxx-gyy); # eigenvector of largest eigenvalue is along the line
    e=(gxx+gyy)/2+t; ay=np.where(True,np.sin(ang),0); ax=np.cos(ang); return g,-l,np.stack([ax,ay])   # direction with the greatest second derivative = along
def row(p):
    d=scatter.at_the_tissue(p,scatter.REF).astype(float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); base=(~CORNER)&(E>=22)&(r>=60); g,s,(ax,ay)=ridges(d); nx,ny=-ay,ax
    yy0,xx0=np.mgrid[:300,:300]; up=mc(s,[yy0+ny,xx0+nx],order=1); dn=mc(s,[yy0-ny,xx0-nx],order=1); R=base&(s>up)&(s>=dn)&(s>np.percentile(s[base],72)); y,x=np.nonzero(R); y,x=y.astype(float),x.astype(float); v0=mc(g,[y,x],order=1); dirx,diry=ax[R],ay[R]; D=[]; go=[]; alive=np.ones(len(y),bool); prof=[v0]
    for k in range(20):
        ny_,nx_=y+diry,x+dirx; best=None   # a step of 10 um, then back to the ridge
        cx,cy=-diry,dirx; off=np.array([-1.,-.5,0.,.5,1.]); val=np.stack([mc(g,[ny_+o*cy,nx_+o*cx],order=1,mode="nearest") for o in off]); j=val.argmax(0); y,x=ny_+off[j]*cy,nx_+off[j]*cx; a=mc(ax,[np.clip(y,0,299),np.clip(x,0,299)],order=0,mode="nearest"); b=mc(ay,[np.clip(y,0,299),np.clip(x,0,299)],order=0,mode="nearest"); sg=np.sign(a*dirx+b*diry); sg[sg==0]=1; a,b=a*sg,b*sg; w=.5; qx,qy=(1-w)*dirx+w*a,(1-w)*diry+w*b; n=np.hypot(qx,qy)+1e-9; dirx,diry=qx/n,qy/n; prof.append(val.max(0))
    P=np.array(prof); mean=P[:3].mean(0); mu=v0.mean(); low=np.percentile(g[base],30)
    for k in (1,2,3,5,8,12,20): D.append(np.mean((P[k]-P[0])**2)/np.var(v0)); 
    for k in (3,5,8,12,20): go.append(np.mean((P[1:k+1]>low+.35*(v0-low)).all(0)))
    return np.array(D+go+[np.std(v0)/mu,R.sum()/base.sum()])
if __name__=="__main__":
    real=UP if sys.argv[1]=="up" else REAL; f=lambda v:" ".join(f"{x:.3f}" for x in v[:7])+" | "+" ".join(f"{x:.3f}" for x in v[7:12])+" | "+" ".join(f"{x:.3f}" for x in v[12:])
    if sys.argv[1]!="up": scatter.REF=grey(SPEC["greys"])
    print("difference along a line at 10 20 30 50 80 120 200 um | share that goes on 30 50 80 120 200 um | spread of brightness of the ridges, share of ridge points"); P=np.array([row(g(b)) for b in real.values()])
    for k,v in zip(real,P): print(f"{k:11s}",f(v))
    print(f"{'published':11s}",f(P.mean(0)))
    for a in sys.argv[2:]:
        n0,p=a.split("="); V=np.array([row(g(x)) for x in sorted(glob.glob(p)) if "export" not in x and (("deep" in x)==(sys.argv[1]=="deep"))]); print(f"{n0:11s}",f(V.mean(0)),len(V)); print(f"{'  spread':11s}",f(V.std(0)))
