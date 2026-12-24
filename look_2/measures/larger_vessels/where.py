import pickle, numpy as np
for e in ("12","6001","2008"):
    a=pickle.load(open(f"/dev/shm/look2/nets/v1_as-it-is_{e}.pkl","rb")); b=pickle.load(open(f"/dev/shm/look2/nets/v3_free36_{e}.pkl","rb"))
    nd,s,_,_=b; xy=nd[["x","y"]].to_numpy(); A,B=xy[s["a"]],xy[s["b"]]; long=np.hypot(*(B-A).T); m=.5*(A+B)
    art=(s["kind"]==1)&(2000*s["radius"]>=26)&(s["role"]<=1)
    best=[]
    for x in np.arange(-1.45,0.66,0.1):
        for y in np.arange(1.45,-0.66,-0.1):
            i=(m[:,0]>x)&(m[:,0]<x+.8)&(m[:,1]<y)&(m[:,1]>y-.8)&art
            if np.hypot(x+.4,y-.4)>0.75: best.append((long[i].sum(),round(x,2),round(y,2),int(round((x+1.5)*100)),int(round((1.5-y)*100))))
    print(e,sorted(best)[-4:])
