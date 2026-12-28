"""Where the bright and long lines of a deep picture lie: by the distance from the rim (um) the density of the brightest 5 % and 2 % of the pixels of the tissue (1: as in the whole), the 97th percentile, the share of mid greys (between .35 and 1.0 of the mean), the fine structure, and the density of runs of 90 and 190 um that stay above 1.3 times the mean; also in the direction of the disc and by quadrants: python belt.py up|deep NAME=PATTERN ..."""
import sys, glob; sys.path[:0]=["SCRATCH/agents/pictures/scripts"]
import numpy as np
from scipy import ndimage as nd
from haze_where import get
from haze_fit import pairs
from stars_now import yy, xx, middle, CORNER
from meshes import runs
BI=[(0,120),(120,240),(240,400),(400,600),(600,850),(850,1300)]
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); f=(r>0)&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=6)&~CORNER; g=nd.gaussian_filter(d/d[f].mean(),.7); q5,q2=np.percentile(g[f],(95,98)); a=runs(g,9),runs(g,19); o=[]
    for p,c in BI: w=f&(r>=p)&(r<c); o.append([(g[w]>q5).mean()/.05,(g[w]>q2).mean()/.02,np.percentile(g[w],97),((g[w]>.35)&(g[w]<1.)).mean(),(g-nd.gaussian_filter(g,2.))[w].std()/g[w].mean(),(a[0][w]>1.3).mean()/(a[0][f]>1.3).mean(),(a[1][w]>1.3).mean()/max((a[1][f]>1.3).mean(),1e-6)])
    return np.array(o)
if __name__=="__main__":
    k=1 if sys.argv[1]=="deep" else 0; V={n:[row(get(p[k]))] for n,p in pairs.items()}; V["published"]=[v[0] for v in V.values()]
    for a in sys.argv[2:]: n,p=a.split("="); V[n]=[row(get(f)) for f in sorted(glob.glob(p))]
    for i,h in enumerate(("brightest 5 %","brightest 2 %","97th percentile","mid greys","fine structure","runs of 90 um","runs of 190 um")):
        print(h.ljust(16)," ".join(f"{a}-{b}".rjust(8) for a,b in BI))
        for n,v in V.items(): z=np.array(v)[:,:,i]; print("  "+n.ljust(14)," ".join(f"{x:8.2f}" for x in z.mean(0))+("   sd "+" ".join(f"{x:.2f}" for x in z.std(0,ddof=1)) if len(v)>1 else ""))
