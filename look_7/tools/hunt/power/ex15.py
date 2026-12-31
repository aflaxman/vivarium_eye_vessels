"""what would mend: tone shoulder for n2, n3; row jitter for n6, n7; taking the superficial picture away for n1; where the points of the middle lie"""
import numpy as np
import n1_imprint as n1, n2_tail as n2, n3_beads as n3, n4_points as n4, n6_along_x as n6, n7_row_shift as n7
from scipy import ndimage as ndi
R=lambda i:'/dev/shm/d/hunt/real/%02d'%i; M=lambda i:'/dev/shm/d/hunt/made/%02d'%i
rng=np.random.default_rng(0); n=300
res={}
def put(k,v): res.setdefault(k,[]).append(v)
for i in range(1,25,2):
    a=n1.load(M(i)+'_deep.png'); u=n1.load(M(i)+'_upper.png'); d=n1.distance(a); w=n1.frame(a,12)&(d>10); m=a[w].mean()
    for s in (1,.9,.8,.7,.6):
        b=np.where(a>3.06*m,3.06*m+s*(a-3.06*m),a); put('tone: what lies above 3.06 means times %.1f -> n2, n3'%s,(n2.number(b),n3.number(b)))
    for sg in (0,.1,.15,.2,.25,.3):
        sh=rng.normal(0,sg,n); b=np.array([np.interp(np.arange(n)+q,np.arange(n),r) for q,r in zip(sh,a)]) if sg else a
        put('each row shifted by %.2f px rms -> n7, n6'%sg,(n7.number(b),n6.number(b)))
    us=ndi.gaussian_filter(u,1)
    for k in (0,.05,.1,.15,.2): put('deep less %.2f of the superficial, not below 0, up to its 70th percentile -> n1, black share'%k,(n1.number(np.clip(a-k*np.minimum(us,np.percentile(us,70)),0,None),u),(np.clip(a-k*np.minimum(us,np.percentile(us,70)),0,None)[w]<.5).mean()))
for k,v in res.items(): print('%-100s %.3f  %.3f'%(k,*np.mean(v,0)))
for nm,F,N in (('real',R,34),('made',M,24)):
    T=[];U=[]
    for i in range(1,N+1):
        a=n1.load(F(i)+'_deep.png'); d=n1.distance(a); c=d<-10; mc=a[c].mean(); pts=(a-np.maximum(np.roll(a,1,1),np.roll(a,-1,1))>2.5*mc)
        T.append([ (pts&(d<hi)&(d>=lo)).sum()/max(((d<hi)&(d>=lo)).sum()*1e-4,1e-3) for lo,hi in ((-20,-10),(-35,-20),(-99,-35))]+[(pts&c).sum()/(c.sum()*1e-4)])
        w=n1.frame(a,12)&(d>10); v=a[w]/a[w].mean(); U.append([(v>t).mean()*1e4 for t in (4,5,5.5,6)])
    print(nm,'points per mm2 at 0.1-0.2, 0.2-0.35, >0.35 mm inside, all:',np.mean(T,0).round(2),' pixels per mm2 above 4, 5, 5.5, 6 means outside:',np.mean(U,0).round(1))
