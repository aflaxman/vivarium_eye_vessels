"""How many branches of a crown cross circles about its foot, and how many lines of the deep bed besides, and how wide they are: python arms.py NET..."""
import sys,pickle; import numpy as np
from scipy.spatial import cKDTree
for f in sys.argv[1:]:
    nd,sg,meta,grid=pickle.load(open(f,"rb")); cx,cy=meta["field"]["centre"]; x,y=nd.x.to_numpy(),nd.y.to_numpy(); a,b=sg.a.to_numpy(),sg.b.to_numpy(); bed,role,r=sg.bed.to_numpy(),sg.role.to_numpy(),sg.radius.to_numpy(); crown=(bed==3)&(role==3); line=(bed==3)&(role==7); up=(role==5)|(role==6); ends=np.unique(np.r_[a[up],b[up]]); on=np.zeros(len(x),bool); on[a[crown]]=on[b[crown]]=True; feet=ends[on[ends]]; feet=feet[(abs(x[feet]-cx)<1.3)&(abs(y[feet]-cy)<1.3)&(np.hypot(x[feet],y[feet])>.75)]
    cap=np.median(r[line]); T=[]
    for c in feet:
        da,db=np.hypot(x[a]-x[c],y[a]-y[c]),np.hypot(x[b]-x[c],y[b]-y[c]); row=[]
        for R in (.04,.07,.1,.15,.2,.3): k=(np.minimum(da,db)<=R)&(np.maximum(da,db)>R); row+=[(k&crown).sum(),(k&line).sum(),r[k&crown].mean()/cap if (k&crown).any() else np.nan]
        T.append(row)
    T=np.array(T,float); print(f"{f:22s} feet {len(feet)} a mm2 {len(feet)/ (2.6**2-np.pi*.75**2):.2f} | "+" | ".join(f"{R:.2f} mm: arms {np.nanmean(T[:,3*i]):.1f} (10,50,90%: {np.percentile(T[:,3*i],10):.0f},{np.percentile(T[:,3*i],50):.0f},{np.percentile(T[:,3*i],90):.0f}) lines {T[:,3*i+1].mean():.1f} lumen {np.nanmean(T[:,3*i+2]):.2f}" for i,R in enumerate((.04,.07,.1,.15,.2,.3))))
