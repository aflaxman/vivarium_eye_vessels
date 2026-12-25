"""The grain by the distance to the nearest bright vessel of the deep picture (inside the dark middle): is there a dark ring?"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from deep_more import PAIRS
np.set_printoptions(linewidth=200,suppress=True)
def row(d):
    m,um=middle(d/255.); H=[nd.gaussian_filter(d,1.2,order=x) for x in ((2,0),(1,1),(0,2))]; r=np.maximum(-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2,0); out=nd.distance_transform_edt(~m)*um>80; t=np.percentile(r[out],70); lab,n=nd.label(r>t*.6,np.ones((3,3))); s=nd.sum(np.ones_like(d),lab,np.arange(1,n+1)); mx=nd.maximum(r,lab,np.arange(1,n+1)); keep=np.isin(lab,1+np.flatnonzero((s>=9)&(mx>t))); far=nd.distance_transform_edt(~keep)*um; w=np.percentile(d,99.5); g=nd.gaussian_filter(d,.8)/w; q=m&(nd.distance_transform_edt(m)*um>5)
    ks=[q&(far>a)&(far<=b) for a,b in ((25,45),(45,70),(70,110),(110,170),(170,260),(260,600))]; return [np.percentile(g[k],80) if k.sum()>80 else np.nan for k in ks]+[(d[k]<=1).mean() if k.sum()>80 else np.nan for k in ks]+[k.sum() for k in ks]
print("80th percentile of the grain at 25-45 45-70 70-110 110-170 170-260 260+ um from the nearest vessel | black share | pixels")
for n,(u,d) in PAIRS.items(): print(n.ljust(10),np.round(row(get(C+d)),3))
for a in sys.argv[1:]: f,e=a.split(":"); print(f.split("/")[-1][:8].ljust(10),np.round(np.nanmean([row(get(f.replace("*",x))) for x in e.split(",")],0),3))
