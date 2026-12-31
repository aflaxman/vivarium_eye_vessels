from rows_over_columns import *
from base import path
v={}
for l in open('half1_rows_over_columns.txt'): p,x=l.split(); v[p]=float(x)
for kind,ns in (('real',range(1,35)),('made',range(1,25))):
    m=np.mean([x for p,x in v.items() if f'/{kind}/' in p]); n=min(ns,key=lambda n:abs(v[path(kind,n)]-m)); a=load(path(kind,n)); t=tissue(a,5,3); y,x,an=ridges(flat(a),1.7,0.065,t); s=np.abs(np.sin(an))
    out=[]
    for nm,q in (('upper third',y<100),('middle third',(y>=100)&(y<200)),('lower third',y>=200)): h=((s<np.sin(np.pi/8))&q).sum(); c=((s>np.cos(np.pi/8))&q).sum(); out.append((nm,int(h),int(c),round(h/c,2)))
    print(kind,'picture nearest its mean:',n,round(v[path(kind,n)],3),out)
