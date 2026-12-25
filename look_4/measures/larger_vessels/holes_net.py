"""The empty circles of the deep bed in the network itself: peaks of the distance to the nearest vessel (um) a mm2, for the deep bed, for the intermediate bed and for both. python holes_net.py EYES"""
import pickle, sys, numpy as np
from scipy import ndimage as nd
P=2.5; S=(20,25,30,35,40,45,50,60,75)
def drawn(x0,y0,x1,y1,n):
    m=np.zeros((n,n),bool); L=np.hypot(x1-x0,y1-y0); c=int(np.ceil(L.max()/.5))+1
    for t in np.linspace(0,1,c): i=np.round(x0+t*(x1-x0)).astype(int); j=np.round(y0+t*(y1-y0)).astype(int); k=(i>=0)&(j>=0)&(i<n)&(j<n); m[j[k],i[k]]=True
    return m
def one(net,beds):
    nd_,sg,meta,_=net; cx,cy=meta["field"]["centre"]; h=1500.; n=int(2*h/P); s=sg[sg.bed.isin(beds)]; x,y=(nd_.x.to_numpy()-cx)*1e3+h,(nd_.y.to_numpy()-cy)*1e3+h; a,b=s.a.to_numpy(),s.b.to_numpy(); m=drawn(x[a]/P,y[a]/P,x[b]/P,y[b]/P,n); r=nd.distance_transform_edt(~m)*P; rf=np.hypot(*np.meshgrid((np.arange(n)+.5)*P-h+cy*1e3,(np.arange(n)+.5)*P-h+cx*1e3,indexing="ij")); f=rf>1100
    pk=(r==nd.maximum_filter(r,9))&f; A=f.sum()*P*P*1e-6; L=np.hypot(x[a]-x[b],y[a]-y[b]); mx,my=((x[a]+x[b])/2/P).astype(int),((y[a]+y[b])/2/P).astype(int); k=(mx>=0)&(my>=0)&(mx<n)&(my<n); k[k]=f[my[k],mx[k]]
    return [L[k].sum()*1e-3/A]+[(pk&(r>=q)).sum()/A for q in S]+[r[f].mean(),np.percentile(r[f],95),np.percentile(r[f],99)]
if __name__=="__main__":
    print("beds            mm a mm2 | circles a mm2 of radius >= "+" ".join(f"{q:5d}" for q in S)+" | mean distance, 95th, 99th")
    R={}
    for e in sys.argv[2].split(","):
        net=pickle.load(open(sys.argv[1]+f"{e}.pkl","rb"))
        for q,b in (("deep",[3]),("middle",[2]),("both",[2,3])): R.setdefault(q,[]).append(one(net,b))
    for q,v in R.items(): v=np.mean(v,0); print(q.ljust(14)+f"{v[0]:8.2f}  |                            "+" ".join(f"{z:5.1f}" for z in v[1:10])+" | "+" ".join(f"{z:5.1f}" for z in v[10:]))
