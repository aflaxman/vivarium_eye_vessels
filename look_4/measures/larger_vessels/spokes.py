"""How many lines cross rings about the six strongest gathering places of a deep picture (local maxima along the ring above the mean of the field), how bright and how even they are, and the brightness of the ring: python spokes.py NAME=PATTERN ..."""
import sys, glob; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_where import get, maps
from haze_fit import pairs
from stars_now import tensor, score, yy, xx, middle
src=open("/dev/shm/look2/blobs.py").read(); exec(src[src.index("def tops"):src.index("def row")])
RR=(25,40,60,80,110,150,200)
def row(s,d,n=6):
    d=np.asarray(d,float); m,um=middle(d/255.); f=maps(s,d)[0]&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=24); g=d/d[f].mean(); l,t=tensor(g); st=score(l,t,20,160); a,b=tops(np.where(f,st,-9),f,n,30); sm=nd.gaussian_filter(g,.7); out=[]
    for y,x in zip(a,b):
        # the middle of the place: the brightest of a bell of 30 um within 30 um
        q=nd.gaussian_filter(g,2.)[int(y)-3:int(y)+4,int(x)-3:int(x)+4]; j=np.unravel_index(q.argmax(),q.shape); y,x=y-3+j[0],x-3+j[1]; o=[]
        for r in RR:
            k=max(16,int(2*np.pi*r/5)); th=np.arange(k)*2*np.pi/k; v=nd.map_coordinates(sm,[y+r/10*np.sin(th),x+r/10*np.cos(th)],order=1); p=(v>np.roll(v,1))&(v>=np.roll(v,-1))&(v>1.0); o.append([p.sum(),v[p].mean() if p.any() else np.nan,v[p].std()/v[p].mean() if p.sum()>2 else np.nan,v.mean()])
        out.append(o)
    return np.nanmean(out,0)
if __name__=="__main__":
    V={n:[row(get(a),get(b))] for n,(a,b) in pairs.items()}; V["published"]=[v[0] for v in V.values()]
    for a in sys.argv[1:]: n,p=a.split("="); V[n]=[row(get(f.replace("_deep","")),get(f)) for f in sorted(glob.glob(p))]
    for i,h in enumerate(("lines across the ring","brightness of them","their spread over their mean","mean of the ring")):
        print(h.ljust(30)," ".join(f"{r:5d}" for r in RR),"um")
        for n,v in V.items(): print("  "+n.ljust(28)," ".join(f"{x:5.2f}" for x in np.nanmean(v,0)[:,i]))
