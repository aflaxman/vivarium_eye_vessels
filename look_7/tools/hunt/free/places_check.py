import sys, importlib.util; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from head_part import *
R='/dev/shm/d/hunt'
def mod(n):
    s=importlib.util.spec_from_file_location(n,f'{R}/work_free/{n}.py'); q=importlib.util.module_from_spec(s); s.loader.exec_module(q); return q
n1,n3,n4,n5,n6,n7=[mod(n) for n in ('n1_ghost','n3_cells','n4_grain','n5_ring','n6_haze','n7_gaps')]
def g(k,i): p=f'{R}/{k}/{i:02d}_deep.png'; a=read(p); return p,a,outline(a)
print('grain: run ratio inside a window of 85 px')
for k,i,x,y in (('real',22,205,30),('real',8,205,30),('real',14,205,205),('made',14,205,30),('made',11,205,205),('made',20,205,30)):
    p,a,d=g(k,i); w=a[y:y+85,x:x+85]; B=w<=np.percentile(a[d>.1],30); hx=(B[:,1:]&B[:,:-1]).sum()/B[:,:-1].sum(); hy=(B[1:]&B[:-1]).sum()/B[:-1].sum(); print(k,i,(x,y),round((1-hy)/(1-hx),3))
print('ring: contrast near the middle over beyond 1 mm; mean grey and spread in small windows')
for k,i,x,y,w,h in (('real',4,205,140,45,35),('real',29,0,0,1,1),('made',1,50,130,30,40),('made',2,0,0,1,1)):
    p,a,d=g(k,i); z=a[y:y+h,x:x+w]; print(k,i,'number',round(n5.value(a,d),3),'window',(x,y,w,h),'mean %.1f spread %.1f; outer mean %.1f spread %.1f; distance %.2f..%.2f'%(z.mean(),z.std(),a[d>1].mean(),a[d>1].std(),d[y:y+h,x:x+w].min(),d[y:y+h,x:x+w].max()))
print('haze: windows of the band')
for k,i,x,y,w,h in (('real',11,112,276,70,9),('made',11,112,255,40,30),('real',15,190,262,90,16)):
    p,a,d=g(k,i); z=a[y:y+h,x:x+w]; u=read(p.replace('_deep','_upper'))[y:y+h,x:x+w]; o=d>.15; print(k,i,(x,y,w,h),'mean/outer %.2f spread/outer %.2f black share %.2f (outer %.2f) upper mean %.0f'%(z.mean()/a[o].mean(),z.std()/a[o].std(),(z<=2).mean(),(a[o]<=2).mean(),u.mean()))
print('ghost: single lines of the upper picture, windows of 48 px')
for k,i,x,y in (('made',6,234,20),('made',16,226,211),('real',22,45,207),('real',6,19,225)):
    p,a,d=g(k,i); u=read(p.replace('_deep','_upper')); e=np.full(a.shape,-1.); e[y:y+48,x:x+48]=9.; print(k,i,(x,y),round(n1.value(a,u,e),3))
