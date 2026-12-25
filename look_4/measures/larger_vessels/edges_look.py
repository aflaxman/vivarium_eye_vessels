import sys, pickle, json, numpy as np
sys.path[:0]=["/dev/shm/look2/src_x"]
from vivarium_eye_vessels.retina import interchange as I
for e in ("2001","2005","6001"):
    net=pickle.load(open(f"/dev/shm/look2/dn20/F3_{e}.pkl","rb")); n,s=net[0],net[1]
    if e=="2001": print(type(net),len(net),list(s.columns)[:14],list(n.columns)[:8]); print(I.ROLES)
    a,b=s[s.columns[0]].to_numpy(),s[s.columns[1]].to_numpy()
    x=.5*(n.x.to_numpy()[a]+n.x.to_numpy()[b]); y=.5*(n.y.to_numpy()[a]+n.y.to_numpy()[b]); r=np.hypot(x,y); th=np.degrees(np.arctan2(y,x)); bed=s["bed"].to_numpy() if "bed" in s else s["layer"].to_numpy()
    out=[]
    for B in (1,2,3):
        q=[]
        for t in range(-180,180,30):
            k=(bed==B)&(th>=t)&(th<t+30)&(r<1.4); q.append(np.percentile(r[k],1.0) if k.sum()>50 else np.nan)
        out.append(q)
    print(e); [print(" bed",B," ".join(f"{v:5.2f}" for v in q)," mean",round(np.nanmean(q),3)) for B,q in zip((1,2,3),out)]
