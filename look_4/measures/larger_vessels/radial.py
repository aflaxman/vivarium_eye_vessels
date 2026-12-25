"""The brightness of a picture by the distance from its middle of the frame (um) and by quadrant: 97th percentile and mean of the tissue over that of the whole, away from the dark middle (> 200 um from its rim): python radial.py NAME=PATTERN(up)|PATTERN(deep) ..."""
import sys, glob; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_where import get
from haze_fit import pairs
from stars_now import yy, xx, middle, CORNER
B=[(600,900),(900,1200),(1200,1500),(1500,1900)]
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; f=(o>200)&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=6)&~CORNER; r=np.hypot(yy-149.5,xx-149.5)*10; g=d/d[f].mean(); a=[np.percentile(g[f&(r>=p)&(r<q)],97)/np.percentile(g[f],97) for p,q in B]; b=[g[f&(r>=p)&(r<q)].mean() for p,q in B]; h=[g[f&w&(r>800)].mean() for w in (yy<100,yy>200,xx<100,xx>200)]; return np.array(a+b+h)
print("97th percentile by the distance from the middle of the frame",B,"| mean | mean above, below, left, right")
for n,(a,b) in pairs.items(): print(n.ljust(10),"up  "," ".join(f"{x:.2f}" for x in row(get(a))),"\n".ljust(11),"deep"," ".join(f"{x:.2f}" for x in row(get(b))))
for q in sys.argv[1:]:
    n,p=q.split("="); u,d=p.split("|")
    for h,z in (("up  ",u),("deep",d)): v=np.array([row(get(f)) for f in sorted(glob.glob(z))]); print(n.ljust(10),h," ".join(f"{x:.2f}" for x in v.mean(0)))
