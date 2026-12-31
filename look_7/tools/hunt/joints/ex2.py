from parallel_beside import *
from base import path
B=60
def maps(a):
    t=tissue(a,5,3); y,x,an=ridges(flat(a),0.8,0.11,t); P=cKDTree(np.c_[y,x]).query_pairs(10,output_type='ndarray'); i,j=np.r_[P,P[:,::-1]].T; dy=-(y[j]-y[i]); dx=x[j]-x[i]; c,s=np.cos(an[i]),np.sin(an[i]); al=np.abs(dx*c+dy*s); ac=np.abs(-dx*s+dy*c); dt=np.degrees(np.abs(an[j]-an[i])); dt=np.minimum(dt,180-dt)
    k=(dt<=30)&(al<=4)&(ac>=5.5)&(ac<=8); m=np.zeros(a.shape); np.add.at(m,(np.clip(np.round(y[i[k]]).astype(int),0,299),np.clip(np.round(x[i[k]]).astype(int),0,299)),1); n=np.zeros(a.shape); np.add.at(n,(np.clip(np.round(y).astype(int),0,299),np.clip(np.round(x).astype(int),0,299)),1)
    q=(dt>=60)&(np.hypot(al,ac)<=6); w=np.zeros(a.shape); np.add.at(w,(np.clip(np.round(y[i[q]]).astype(int),0,299),np.clip(np.round(x[i[q]]).astype(int),0,299)),1)
    f=nd.uniform_filter(t*1.0,B)>.97; u=nd.uniform_filter; return np.where(f,u(m,B)/u(n,B).clip(1e-6),0),np.where(f,u(w,B)/u(n,B).clip(1e-6),0)
for kind,ns in (('real',(9,20,28)),('made',(10,20,8))):
    for n in ns:
        A_,C_=maps(load(path(kind,n))); i=np.unravel_index(A_.argmax(),A_.shape); j=np.unravel_index(C_.argmax(),C_.shape); print(kind,n,'0.6 mm box with most parallel neighbours: centre x,y',int(i[1]),int(i[0]),'%.1f a piece'%A_.max(),'; most crosswise: x,y',int(j[1]),int(j[0]),'%.1f a piece'%C_.max())
