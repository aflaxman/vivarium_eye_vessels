"""How the pieces of the beds lie: mean of cos 2a over their length (1: all along x, -1: all along y) by bed and role, beyond 0.9 mm from the fovea; and by sector. python ways.py NET..."""
import sys,pickle; import numpy as np
R={}
for f in sys.argv[1:]:
    nd,sg,meta,grid=pickle.load(open(f,"rb")); cx,cy=meta["field"]["centre"]; x,y=(nd.x.to_numpy()-cx),(nd.y.to_numpy()-cy); a,b=sg.a.to_numpy(),sg.b.to_numpy(); dx,dy=x[b]-x[a],y[b]-y[a]; L=np.hypot(dx,dy); mx,my=.5*(x[a]+x[b]),.5*(y[a]+y[b]); r=np.hypot(mx+cx,my+cy); k0=(np.maximum(abs(mx),abs(my))<1.45)&(r>.9)&(L>0); c=(dx**2-dy**2)/np.maximum(L,1e-12); bed,role=sg.bed.to_numpy(),sg.role.to_numpy(); row=[]
    for q,m in (("sup lines",(bed==1)&(role==7)),("mid lines",(bed==2)&(role==7)),("deep lines",(bed==3)&(role==7)),("crowns",(bed==3)&(role==3)),("drawn",(role==0))):
        k=k0&m; row.append(c[k].sum()/max(L[k].sum(),1e-9))
        if q=="deep lines":
            side=abs(mx+cx)>abs(my+cy); row+=[c[k&side].sum()/L[k&side].sum(),c[k&~side].sum()/L[k&~side].sum()]
    R[f]=row; print(f"{f.split('/')[-1]:18s} "+" ".join(f"{v:6.3f}" for v in row))
v=np.array(list(R.values())); print("columns: superficial lines, middle lines, deep lines (all, left and right of the fovea, above and below), crowns, drawn vessels"); print("mean               "+" ".join(f"{q:6.3f}" for q in v.mean(0))); print("sd                 "+" ".join(f"{q:6.3f}" for q in v.std(0,ddof=1)))
