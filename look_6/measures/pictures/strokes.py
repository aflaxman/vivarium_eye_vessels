"""how long and thin the grain of the deep dark middle is: pieces above a rank of the grey (after a threefold enlargement), their length over width, their area, and how one-directional the neighbourhood is: strokes.py PK_FOLDER EYES [FIT.json ...]"""
import sys, json; A=sys.argv[1:]; sys.path[:0]=["SCRATCH/agents/pictures/scripts"]; sys.argv=["lab4.py","show"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage import measure
from haze_get import get   # (lab4, which loads the package, is left out: it gave the pairs and get alone)
from pictures import PAIRS as _P; PAIRS=_P['published']
from lean import middle
def axes(L,n):
    """area, length and width (axes of the ellipse of the same second moments, as skimage's regionprops has them) of the pieces 1..n of a picture of labels"""
    y,x=np.nonzero(L); l=L[y,x]-1; c=lambda v: np.bincount(l,v,n); a=c(None).astype(float); mx,my=c(x)/a,c(y)/a; xx,yy,xy=c(x*x*1.)/a-mx**2+1/12,c(y*y*1.)/a-my**2+1/12,c(x*y*1.)/a-mx*my; m=(xx+yy)/2; d=np.sqrt(((xx-yy)/2)**2+xy**2); return a,4*np.sqrt(m+d),4*np.sqrt(np.maximum(m-d,0))
def strokes(p,w,ranks=(70,80,90)):
    q=nd.zoom(p,3,order=3); W=nd.zoom(w.astype(float),3,order=0)>.5; o=[]
    for r in ranks:
        t=np.percentile(q[W],r); L,n=nd.label((q>t)&W); a,ml,mi=axes(L,n); ok=a>=9; a,ml,mi=a[ok]/9.,ml[ok]/3.,np.maximum(mi[ok],1.)/3.
        o+=[len(a)/(w.sum()*1e-4),np.average(ml/mi),np.percentile(ml,90),np.average(ml,weights=a),(a[ml>5].sum())/a.sum()]
    gy,gx=nd.gaussian_filter(p,.7,order=(1,0)),nd.gaussian_filter(p,.7,order=(0,1)); J=[nd.gaussian_filter(g,1.5) for g in (gx*gx,gy*gy,gx*gy)]; c=np.sqrt((J[0]-J[1])**2+4*J[2]**2)/(J[0]+J[1]+1e-6); o+=[np.average(c[w],weights=(J[0]+J[1])[w])]
    return np.array(o)
NAMES=[f"{n}{r}" for r in (70,80,90) for n in ("n/mm2 ","l/w ","l90 ","l by area ","share>50um ")]+["one-directional"]
def of_print(p,edge=120):
    m,um=middle(p/255.); w=m&(nd.distance_transform_edt(m)*10>edge); return strokes(p,w)
if __name__=="__main__":
    P=np.array([of_print(np.asarray(get(b),float)) for a,b in PAIRS.values()]); C=[("published",P)]
    if A: C.append((A[0],np.array([of_print(np.asarray(Image.open(f"{A[0]}/pk_{e}_deep.png").convert("L"),float)) for e in A[1].split(",")])))
    for f in A[2:]:
        import subprocess; sys.argv=["grain_fit2.py","x","1","1","1","{}"]; import grain_fit2 as g; v=json.load(open(f))[0]["v"]; v={**{"along":1.,"across":0.,"mix":0.},**v}; C.append((f,np.array([strokes(g.simulate(v,s),g.W) for s in (1,2,3)])))
    print(" "*20+"".join(f"{n[:22]:>26}" for n,_ in C))
    for i,n in enumerate(NAMES): print(f"{n:20}"+"".join(f"{c[:,i].mean():16.2f} ({c[:,i].min():.2f}-{c[:,i].max():.2f})"[:26].rjust(26) for _,c in C))
