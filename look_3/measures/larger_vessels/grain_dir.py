"""Which way the grain of the dark middle lies, how fine it is, and its strength in the middle against the ring before the rim."""
import sys, numpy as np
from scipy import ndimage as ni
sys.path.insert(0,'/dev/shm/look2')
from grain_mid import load, middle
def rows(path):
    a=load(path); m,um=middle(a); d=ni.distance_transform_edt(m)*um
    white=np.percentile(a,99.5)
    s=ni.gaussian_filter(a,5/um)
    gy,gx=ni.sobel(s,0),ni.sobel(s,1)
    e=d>110
    lie=(gy[e]**2).mean()/((gy[e]**2).mean()+(gx[e]**2).mean())           # 0.5 = no direction; above: dashes lie along the rows
    # orientation of single grains: components above the 88th percentile of the inner part
    t=np.percentile(s[e],88); lab,k=ni.label((s>t)&e,np.ones((3,3)))
    L=[]
    for i,sl in enumerate(ni.find_objects(lab),1):
        yy,xx=np.nonzero(lab[sl]==i)
        if len(yy)*um*um<120: continue
        c=np.cov(np.vstack([xx,yy])*um+1e-6*np.arange(2)[:,None]) if len(yy)>2 else None
        if c is None: continue
        w,v=np.linalg.eigh(c); L.append((4*np.sqrt(max(w[1],0)),4*np.sqrt(max(w[0],0)),abs(np.degrees(np.arctan2(v[1,1],v[0,1]))),len(yy)*um*um))
    L=np.array(L); ang=np.where(L[:,2]>90,180-L[:,2],L[:,2]); long=L[:,0]>1.5*L[:,1]
    flat=(ang[long]<30).mean(); steep=(ang[long]>60).mean()
    rob=lambda q: np.percentile(a[q],80)-np.percentile(a[q],20)
    ring=[(d>lo)&(d<=hi) for lo,hi in ((15,60),(60,110),(110,180),(180,280),(280,420),(420,900))]
    lev=[np.percentile(a[q],80)/white if q.sum()>300 else np.nan for q in ring]
    return lie,flat,steep,np.median(L[:,0]),np.median(L[:,1]),len(L)/(e.sum()*um*um/1e6),lev,d.max()
print("picture".ljust(12),"share down  flat steep  length width um  grains a mm2 | 80th percentile by distance 15-60 60-110 110-180 180-280 280-420 420+ | deepest")
for p in sys.argv[1:]:
    try: r=rows(p)
    except Exception as x: print(p.split("/")[-1][:12],"no middle"); continue
    print(p.split("/")[-1][:12].ljust(12),"%.3f     %.2f %.2f   %.1f %.1f   %5.0f |"%r[:6]," ".join("%.3f"%v for v in r[6]),"| %.0f"%r[7])
