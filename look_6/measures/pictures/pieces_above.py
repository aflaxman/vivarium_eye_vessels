"""Do the faint pieces inside the rim of the dark middle of a deep picture lie on vessels of the picture above? The mean of the upper picture (over its mean in that zone) on the ridges of the deep one, zone -150 to -10 um, beside the same ridges moved by 40 to 90 um. python pieces_above.py [NAME:UP:DEEP:EYES ...]"""
import sys; sys.path[:0]=["SCRATCH/agents/pictures/scripts"]
from es import *  # noqa: F401,F403
from skimage.morphology import thin
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; COR=(yy<45)&(xx<45)
def row(u,d,lo=-150,hi=-10,level=70):
    u,d=np.asarray(u,float),np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; i=nd.distance_transform_edt(m)*um; r=np.where(m,-i,o); edge=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~COR)&(r>400)&(edge>=6)
    H=[nd.gaussian_filter(d,1.0,order=q) for q in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; on=thin(l>np.percentile(l[f],level)); lab,c=nd.label(on,np.ones((3,3))); L=nd.sum(on,lab,np.arange(c+1)); on&=L[lab]>=3
    z=(r>lo)&(r<hi)&~COR; k=on&z; s=nd.gaussian_filter(u,1.0); base=s[z].mean(); at=s[k].mean()/base; moved=[]
    for a in range(0,360,30):
        for q in (4,6,9):
            y,x=np.nonzero(k); y2,x2=np.round(y+q*np.sin(np.radians(a))).astype(int),np.round(x+q*np.cos(np.radians(a))).astype(int); ok=(y2>=0)&(y2<300)&(x2>=0)&(x2<300); y2,x2=y2[ok],x2[ok]; w=z[y2,x2]; moved.append(s[y2[w],x2[w]].mean()/base if w.sum()>5 else np.nan)
    return k.sum(),at,np.nanmean(moved),np.nanstd(moved)
if __name__=="__main__":
    print("ridge pixels, upper brightness on them over the zone's mean, the same moved (mean, sd over 36 moves)")
    for lo,hi in ((-150,-10),(100,400)):
        print(f"zone {lo} to {hi} um")
        for n,(a,b) in PAIRS.items(): print("  "+n.ljust(11)+" ".join(f"{v:7.3f}" for v in row(get(C+a),get(C+b),lo,hi)))
        for t in sys.argv[1:]:
            n,u,d,e=t.split(":"); print("  "+n.ljust(11)+" ".join(f"{v:7.3f}" for v in np.nanmean([row(get(u.replace("*",x)),get(d.replace("*",x)),lo,hi) for x in e.split(",")],0)))
