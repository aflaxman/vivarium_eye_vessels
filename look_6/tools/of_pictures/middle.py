"""middle.py PICTURE... : the grain of the dark middle of prints of 300 pixels, by the distance from its rim (um): mean grey, spread, and the correlation of neighbours along the rows and the columns."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
BANDS=[(0,30),(30,60),(60,100),(100,150),(150,200),(200,300),(300,600)]
def middle(im, w=5.0, share=0.42):
    """the dark middle: where the picture under a bell of w pixels is below a share of its level far from the middle"""
    s=nd.gaussian_filter(im.astype(float), w); n=im.shape[0]
    yy,xx=np.mgrid[:n,:n]; far=np.hypot(yy-n/2,xx-n/2)>0.36*n
    low=s<share*np.median(s[far]); lab,k=nd.label(low)
    c=lab[n//2-15:n//2+15,n//2-15:n//2+15]; c=c[c>0]
    if not len(c): return None
    m=lab==np.bincount(c).argmax(); return nd.binary_fill_holes(m)
out=[]
for p in sys.argv[1:]:
    im=np.asarray(Image.open(p).convert("L")).astype(float); m=middle(im)
    if m is None: print(p,"no middle"); continue
    d=nd.distance_transform_edt(m)*3000/im.shape[0]; row=[]
    for a,b in BANDS:
        q=(d>a)&(d<=b); row.append((im[q].mean() if q.sum()>40 else np.nan, im[q].std() if q.sum()>40 else np.nan, np.mean(im[q]>40) if q.sum()>40 else np.nan))
    q=d>150; e=nd.binary_erosion(q,iterations=2); z=im-im[q].mean()
    r=[ (z*np.roll(z,k,a))[e].mean()/(z**2)[e].mean() for a in (1,0) for k in (1,2,3)]
    print(p.split("/")[-1][:26].ljust(27),"area %.2f"%(m.sum()*(3/im.shape[0])**2)," mean/sd by distance:"," ".join("%4.1f/%4.1f"%x[:2] for x in row)," corr along rows",np.round(r[:3],2),"columns",np.round(r[3:],2)); out.append(([x[0] for x in row],[x[1] for x in row],r))
