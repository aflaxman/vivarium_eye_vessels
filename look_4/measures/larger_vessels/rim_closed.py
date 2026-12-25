"""How the net ends at the dark middle of a deep picture: a mm of the rim, the free ends of lines and the joints within 100 um outside it and 60 um inside it (skeleton at 14 mm a mm2), closed cells that touch the band, the share of the rim that a line follows (a ridge pixel whose line runs within 30 degrees of the rim, 0 to 60 um outside), and how bright those lines are over the mean of the ridges: python rim_closed.py NAME=PATTERN ..."""
import sys, glob; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_where import get
from haze_fit import pairs
from stars_now import tensor, yy, xx, middle, CORNER
from joints import at, length, K
def row(d,L=14):
    d=np.asarray(d,float); m,um=middle(d/255.); big=lambda a: np.kron(a,np.ones((2,2),bool)); o2=nd.distance_transform_edt(~big(m))*um/2; i2=nd.distance_transform_edt(big(m))*um/2; f=(nd.distance_transform_edt(~m)*um>200)&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=5)&~CORNER; F=big(f); area=f.sum()*1e-4; g=nd.gaussian_filter(nd.zoom(d,2,order=3),1.4); g=g/g[F].mean(); lo,hi=.2,5.
    for _ in range(12):
        mid=.5*(lo+hi); s,b=at(g,F,mid); q=length(s)*.5/area; lo,hi=(mid,hi) if q>L else (lo,mid)
    allf=big((np.minimum.reduce([yy,xx,299-yy,299-xx])>=5)&~CORNER); s,b=at(g,allf,mid); n=nd.convolve(s.astype(int),K,mode="constant")*s-s; ends,joint=(n==1),(n>=3); rim=m&~nd.binary_erosion(m,K); per=rim.sum()*1.1*um*1e-3; band=(o2>0)&(o2<=100); inside=(i2>0)&(i2<=60); jl=nd.label(joint&band,K)[1]; hol,_=nd.label(~b&allf); touch=len(set(np.unique(hol[band&~b]))-{0}); 
    l,t=tensor(d/d[f].mean()); sm=nd.gaussian_filter(d/d[f].mean(),.8); vx,vy=-np.sin(t),np.cos(t); up=nd.map_coordinates(sm,[yy+vy,xx+vx],order=1); dn=nd.map_coordinates(sm,[yy-vy,xx-vx],order=1); R=(sm>=up)&(sm>dn)&(l>np.median(l[f])); dist=nd.gaussian_filter(nd.distance_transform_edt(~m)-nd.distance_transform_edt(m),2.); gy,gx=np.gradient(dist); tr=np.arctan2(gx,-gy); along=R&(np.cos(2*(t-tr))>.5); out=nd.distance_transform_edt(~m)*um; near=along&(out<=60)&(out>0); y,x=np.nonzero(rim); cover=[(near&(np.hypot(yy-a,xx-c)*um<=60)).any() for a,c in zip(y[::2],x[::2])]; mean=sm[R&f].mean(); allr=R&(out<=60)&(out>0)
    return np.array([ends[band].sum()/per,jl/per,ends[inside].sum()/per,touch/per,np.mean(cover),sm[near].mean()/mean,sm[allr].mean()/mean,near.sum()/max(allr.sum(),1),per])
if __name__=="__main__":
    V={"published":[row(get(p[1])) for p in pairs.values()]}
    for a in sys.argv[1:]: n,p=a.split("="); V[n]=[row(get(f)) for f in sorted(glob.glob(p))]
    print("a mm of rim: ends outside, joints outside, ends inside, cells that touch | share of the rim a line follows, brightness of those lines, of all lines there, share of ridges along the rim | rim mm")
    for n,v in V.items(): z=np.array(v); print(n.ljust(10)," ".join(f"{x:6.2f}" for x in z.mean(0)),"  sd"," ".join(f"{x:5.2f}" for x in z.std(0,ddof=1)))
